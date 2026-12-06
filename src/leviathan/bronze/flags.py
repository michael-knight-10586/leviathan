"""Bronze flags: compare the previous and current version of a changed file."""

import csv
from datetime import date

from leviathan.bronze.load import decode, header_of, parse
from leviathan.landing.manifest import TABLE as MANIFEST

FLAGS = "leviathan.bronze.flags"


def compare(old_text, new_text):
    """Compare two versions of one file, row by row in file order.

    Rows are matched by position: the 1st row of the old file with the 1st of the new, and so on.
    Only columns present in both versions are compared, so an added column alone is not an edit.
    Returns a dict:
      header_changed: the list of column names differs
      new_matches:    rows beyond the end of the old file (expected)
      edited_results: rows at the same position whose values differ
      removed_rows:   rows the old file had beyond the end of the new file
    """
    old_header, new_header = _header(old_text), _header(new_text)
    old_rows = [record for _, record in parse(old_text)[0]]
    new_rows = [record for _, record in parse(new_text)[0]]
    shared = [name for name in new_header if name in old_header]

    edited = sum(
        1 for old, new in zip(old_rows, new_rows)
        if any(old.get(name) != new.get(name) for name in shared)
    )
    return {
        "header_changed": old_header != new_header,
        "new_matches": max(len(new_rows) - len(old_rows), 0),
        "edited_results": edited,
        "removed_rows": max(len(old_rows) - len(new_rows), 0),
    }


def _header(text):
    lines = text.splitlines()
    return header_of(next(csv.reader(lines[:1]), []))


def _create_table(spark):
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {FLAGS} (
            run_date       DATE,
            url            STRING,
            landed_path    STRING,
            previous_path  STRING,
            header_changed BOOLEAN,
            new_matches    INT,
            edited_results INT,
            removed_rows   INT
        )
    """)


def _changed_files(spark, run_date):
    """Files changed on run_date, each with the path of its last earlier saved copy."""
    day = run_date.isoformat()
    return spark.sql(f"""
        SELECT today.url, today.landed_path, previous.landed_path AS previous_path
        FROM {MANIFEST} AS today
        JOIN (
            SELECT url, landed_path,
                   ROW_NUMBER() OVER (PARTITION BY url ORDER BY run_date DESC) AS n
            FROM {MANIFEST}
            WHERE run_date < DATE'{day}' AND landed_path IS NOT NULL
        ) AS previous ON previous.url = today.url AND previous.n = 1
        WHERE today.run_date = DATE'{day}' AND today.status = 'changed'
        ORDER BY today.url
    """).collect()


def _read(path):
    with open(path, "rb") as fh:
        return decode(fh.read())[0]


def run(spark, run_date=None):
    """Compare every file changed on run_date with its previous copy; one row per file.

    Safe to rerun: the day's rows are deleted before new ones are added.
    """
    run_date = run_date or date.today()
    _create_table(spark)
    rows = []
    for f in _changed_files(spark, run_date):
        flags = compare(_read(f.previous_path), _read(f.landed_path))
        rows.append((run_date, f.url, f.landed_path, f.previous_path,
                     flags["header_changed"], flags["new_matches"],
                     flags["edited_results"], flags["removed_rows"]))

    spark.sql(f"DELETE FROM {FLAGS} WHERE run_date = DATE'{run_date.isoformat()}'")
    if rows:
        spark.createDataFrame(rows, spark.table(FLAGS).schema).write.mode("append").saveAsTable(FLAGS)

    return {
        "files": len(rows),
        "header_changed": sum(1 for r in rows if r[4]),
        "new_matches": sum(r[5] for r in rows),
        "edited_results": sum(r[6] for r in rows),
        "removed_rows": sum(r[7] for r in rows),
    }
