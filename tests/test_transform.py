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
