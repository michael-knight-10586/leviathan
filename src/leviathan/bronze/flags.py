"""Bronze flags: compare the previous and current version of a changed file."""

import csv

from leviathan.bronze.load import header_of, parse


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
