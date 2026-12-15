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


TEXT = {"event_home", "event_away", "event_ftr", "event_htr", "event_kickoff_time", "event_referee"}


def number_type(name):
    """The number type for a silver column, or None if it stays as it is.

    Whole numbers: match stats (goals, shots, cards…) and bookmaker counts.
    Decimals: odds, handicap lines and expected goals.
    Unchanged: sys_ columns, event_date and the text columns in TEXT.
    """
    if name in TEXT or name == "event_date" or name.startswith("sys_"):
        return None
    if name.startswith("bkmkr_"):
        return "int" if name.endswith("_count") else "double"
    return "double" if name.startswith("event_xg_") else "int"


def to_numbers(df):
    """Stats and odds as numbers; a value that isn't a number becomes null."""
    return df.select(*[
        F.col(c).try_cast(number_type(c)).alias(c) if number_type(c) else F.col(c)
        for c in df.columns
    ])


def add_league(df, leagues):
    """Each match's standard league code, name, type, tier and class from the league list (ADR 0011).

    Matched on division for season files (E0) and division_league for snapshot files
    (JPN_J1 League). Matches with no league in the list are kept, with these columns null,
    so the pipeline can report them.
    """
    match_key = F.concat_ws("_", "sys_division", "sys_league")   # skips a null league: E0
    list_key = F.when(F.col("league_type") == "snapshot",
                      F.concat_ws("_", "division", "league_code")).otherwise(F.col("league_code"))
    league_columns = leagues.select(
        list_key.alias("_league_key"),
        F.col("league_code_canonical").alias("sys_league_code"),
        F.col("league_name").alias("sys_league_name"),
        F.col("league_type").alias("sys_league_type"),
        F.col("country").alias("_list_country"),
        F.col("division").alias("_list_division"),
        F.col("tier").try_cast("int").alias("sys_tier"),
        F.col("class").try_cast("int").alias("sys_class"),
    )
    return (
        df.withColumn("_league_key", match_key)
          .join(F.broadcast(league_columns), "_league_key", "left")
          .withColumn("sys_country", F.coalesce("_list_country", "sys_country"))
          .withColumn("sys_division", F.coalesce("_list_division", "sys_division"))
          .drop("_league_key", "_list_country", "_list_division")
    )
