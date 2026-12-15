"""Silver pipeline (Lakeflow Declarative Pipelines, ADR 0005): defines silver.leagues and silver.matches.

Databricks runs this file; it isn't imported by other code. The steps are in transform.py.
Paths come from the pipeline's settings in databricks.yml.
"""

import sys

from pyspark import pipelines as dp

sys.path.insert(0, spark.conf.get("leviathan.src_path"))  # noqa: F821 (spark is provided by the pipeline)

from leviathan.silver.transform import add_division_season_date, add_league, from_bronze, to_numbers  # noqa: E402


@dp.materialized_view(name="leagues", comment="League list from config/dim_leagues.csv (ADR 0011)")
def leagues():
    return spark.read.csv(spark.conf.get("leviathan.leagues_path"), header=True)  # noqa: F821


@dp.materialized_view(name="matches", comment="One row per match, fixed names and formats (ADR 0009, 0010)")
@dp.expect_or_drop("has_date", "event_date IS NOT NULL")
@dp.expect("has_teams", "event_home IS NOT NULL AND event_away IS NOT NULL")
@dp.expect("has_result", "event_goals_home IS NOT NULL AND event_goals_away IS NOT NULL")
@dp.expect("known_league", "sys_league_code IS NOT NULL")
def matches():
    bronze = spark.read.table("leviathan.bronze.matches")  # noqa: F821
    df = add_division_season_date(from_bronze(bronze))
    return add_league(to_numbers(df), spark.read.table("leagues"))  # noqa: F821
