# Runbook: Silver

## Run (after bronze)
Runs as task run_silver in the weekly job. By hand, from the repo on main:
```
databricks bundle run leviathan_silver -p leviathan
```
or Jobs & Pipelines → leviathan-silver → Start.

## Expected
Pipeline page → matches → checks: has_date, has_teams, has_result a handful each; known_league 0.

## If known_league > 0
A league in the data isn't in the league list.
```python
display(spark.sql("""SELECT sys_division, sys_league, COUNT(*) FROM leviathan.silver.matches
                     WHERE sys_league_code IS NULL GROUP BY ALL"""))
```
Add or change its row in config/dim_leagues.csv, with a record under ADR 0007. Columns by row type:

| column | season row (e.g. E0) | snapshot row (e.g. JPN) |
|---|---|---|
| league_code | file code: E0 | League value from the data: J1 League |
| country | England | Japan |
| division | league name: Premier League | file code: JPN |
| league_code_canonical | standard code: E0 | standard code: JPN1 |
| league_name | English Premier League | J1 League |
| league_type | season | snapshot |
| tier | 1 = top division, 2 = second… | 1 |
| class | quality 1–4, 1 = elite | 4 |
| is_active, first_seen_date | not used by silver; TRUE and the date first added | |
| notes | free text | |

Then merge, `databricks bundle deploy -p leviathan`, and run the pipeline.

## If it stops
| Message | Meaning | Action |
|---|---|---|
| ModuleNotFoundError | src path setting wrong | Check leviathan.src_path in databricks.yml, deploy |
| Table or view not found: leviathan.bronze.matches | Bronze not loaded | Run landing and bronze first |

Rerunning is always safe: both tables are rebuilt from bronze and the league list.
