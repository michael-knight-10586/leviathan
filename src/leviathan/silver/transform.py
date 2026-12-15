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


def _year(yy):
    """Two-digit year as a four-digit one: 50–99 → 19yy, 00–49 → 20yy."""
    yy = yy.try_cast("int")
    return F.when(yy >= 50, 1900 + yy).otherwise(2000 + yy)


def add_division_season_date(df):
    """sys_division from the file name; sys_season as the year it ends; event_date as a date.

    Season files (…/mmz4281/2627/E0.csv): division E0, season from the path, 2627 → 2027.
    Snapshot files (…/new/JPN.csv): division JPN, season from the Season column,
    2025/2026 → 2026, 2026 → 2026.
    Dates are dd/mm/yy (yy read as above) or dd/mm/yyyy; anything else becomes null.
    """
    season_code = F.regexp_extract("sys_url", r"/mmz4281/(\d{4})/", 1)
    from_column = F.element_at(F.split("sys_season", "/"), -1).try_cast("int")

    day, month, year = (F.get(F.split("event_date", "/"), i) for i in range(3))
    year = F.when(F.length(year) == 2, _year(year)).otherwise(year.try_cast("int"))

    return (
        df.withColumn("sys_division", F.regexp_extract("sys_url", r"/([^/]+)\.csv$", 1))
          .withColumn("sys_season",
                      F.when(season_code != "", _year(F.substring(season_code, 3, 2)))
                       .otherwise(from_column))
          .withColumn("event_date", F.try_to_date(
                      F.format_string("%04d-%s-%s", year, F.lpad(month, 2, "0"), F.lpad(day, 2, "0")),
                      "yyyy-MM-dd"))
    )
