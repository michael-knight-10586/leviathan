"""Silver steps: plain Spark functions, each taking and returning a DataFrame (ADR 0009)."""

from pyspark.sql import functions as F

from leviathan.silver.columns import COLUMNS


def from_bronze(bronze):
    """One column per silver name, taken from bronze's record map.

    Each silver column is the first of its source names that has a value in the row,
    so FTHG and HG both become event_goals_home. Empty or blank text becomes null.
    sys_url, sys_run_date and sys_row_no trace each row back to its file in bronze.
    """
    def value(source):
        text = F.trim(F.col("record")[source])
        return F.when(text != "", text)

    return bronze.select(
        F.col("url").alias("sys_url"),
        F.col("run_date").alias("sys_run_date"),
        F.col("row_no").alias("sys_row_no"),
        *[F.coalesce(*[value(s) for s in sources]).alias(name) for name, sources in COLUMNS.items()],
    )
