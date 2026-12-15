from datetime import date

from leviathan.silver.transform import from_bronze


def bronze_rows(spark, *records):
    rows = [("u", date(2026, 12, 15), i, r) for i, r in enumerate(records, start=1)]
    return spark.createDataFrame(rows, "url string, run_date date, row_no int, record map<string,string>")


def test_source_names_become_one_silver_column(spark):
    df = from_bronze(bronze_rows(spark, {"FTHG": "2"}, {"HG": "3"}))
    assert [r.event_goals_home for r in df.collect()] == ["2", "3"]


def test_blank_values_become_null(spark):
    df = from_bronze(bronze_rows(spark, {"FTHG": " ", "HomeTeam": "Leeds"}))
    row = df.collect()[0]
    assert row.event_goals_home is None
    assert row.event_home == "Leeds"


def test_trace_columns_follow_the_grammar(spark):
    df = from_bronze(bronze_rows(spark, {"FTHG": "2"}))
    assert df.columns[:3] == ["sys_url", "sys_run_date", "sys_row_no"]


def test_division_season_date(spark):
    from leviathan.silver.transform import add_division_season_date

    rows = [
        ("https://www.football-data.co.uk/mmz4281/9394/E0.csv", None, "14/08/93"),
        ("https://www.football-data.co.uk/mmz4281/2627/E0.csv", None, "06/12/2026"),
        ("https://www.football-data.co.uk/new/JPN.csv", "2025/2026", "25/11/2026"),
        ("https://www.football-data.co.uk/new/USA.csv", "2026", "not a date"),
    ]
    df = add_division_season_date(
        spark.createDataFrame(rows, "sys_url string, sys_season string, event_date string"))
    got = [(r.sys_division, r.sys_season, r.event_date) for r in df.collect()]
    assert got == [
        ("E0", 1994, date(1993, 8, 14)),
        ("E0", 2027, date(2026, 12, 6)),
        ("JPN", 2026, date(2026, 11, 25)),
        ("USA", 2026, None),
    ]


def test_number_types():
    from leviathan.silver.transform import number_type

    assert number_type("event_goals_home") == "int"
    assert number_type("event_xg_home") == "double"
    assert number_type("bkmkr_bet365_ftr_closing_home") == "double"
    assert number_type("bkmkr_betbrain_ftr_opening_count") == "int"
    assert number_type("event_home") is None
    assert number_type("sys_season") is None


def test_to_numbers(spark):
    from leviathan.silver.transform import to_numbers

    df = spark.createDataFrame(
        [("2", "1.91", "Leeds"), ("n/a", "x", "Spurs")],
        "event_goals_home string, bkmkr_bet365_ftr_closing_home string, event_home string")
    rows = [tuple(r) for r in to_numbers(df).collect()]
    assert rows == [(2, 1.91, "Leeds"), (None, None, "Spurs")]


def test_add_league(spark):
    from leviathan.silver.transform import add_league

    leagues = spark.createDataFrame(
        [("E0", "England", "Premier League", "E0", "English Premier League", "season", "1", "1"),
         ("J1 League", "Japan", "JPN", "JPN1", "J1 League", "snapshot", "1", "4")],
        "league_code string, country string, division string, league_code_canonical string, "
        "league_name string, league_type string, tier string, class string")
    matches = spark.createDataFrame(
        [("E0", None, None), ("JPN", "J1 League", "Japan"), ("KOR", "K League 1", "Korea")],
        "sys_division string, sys_league string, sys_country string")
    got = sorted((r.sys_league_code or "", r.sys_division, r.sys_tier, r.sys_country)
                 for r in add_league(matches, leagues).collect())
    assert got == [
        ("", "KOR", None, "Korea"),              # not in the list: kept, reported later
        ("E0", "Premier League", 1, "England"),  # sys_division from the list, as in the archive
        ("JPN1", "JPN", 1, "Japan"),
    ]
