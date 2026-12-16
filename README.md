# leviathan

Leviathan ingests all football match data from football-data.co.uk, for every country, division and season. It lands source files unchanged, loads them into bronze, and conforms them in silver, using canonical division codes and a consistent column naming grammar. It refreshes weekly and incrementally. Every row traces to its source file, and reruns are idempotent. Leviathan does no analysis. Analysis happens downstream, in serena and aisha, which read leviathan's silver tables.

## Landing

Weekly copy of every file on football-data.co.uk, saved unchanged (ADR 0003).

Files: `/Volumes/leviathan/landing/files/football-data/<site path>/<file stem>/<date>/<file>`

- `mmz4281/2627/E0/2026-11-28/E0.csv` main leagues, one file per division per season
- `new/ARG/2026-11-28/ARG.csv` extra leagues, one file per country, all seasons
- `mmz4281` and `new` are the site's own folder names.
- A new dated copy only when a file changed.

Table: `leviathan.landing.manifest`, one row per file per run

- status: new · changed · unchanged · missing (missing recorded once)
- columns: run_date, url, source_page, status, sha256, size_bytes, landed_path

Code: `src/leviathan/landing/` (`discovery.py` finds files, `manifest.py` lands and records)

## Bronze

Every row of every landed file, unchanged, as text (ADR 0004).

Table: `leviathan.bronze.matches`, one row per source row

- record: map of the file's own column names to text values, e.g. `record['HomeTeam']`
- lineage: url, landed_path, run_date, encoding, row_no
- a changed file's rows are replaced; history stays in landing

Table: `leviathan.bronze.matches_quarantine`, rows with more fields than their header (raw_line, reason)

Table: `leviathan.bronze.flags`, one row per changed file per run (ADR 0006)

- each changed file compared with its previous copy in landing, using the compare function
- columns: run_date, url, landed_path, previous_path, header_changed, new_matches, edited_results, removed_rows

Code: `src/leviathan/bronze/load.py` (loads rows), `src/leviathan/bronze/flags.py` (compares versions)

## Silver

One row per match, with fixed column names and formats for every league (ADR 0009).
Built by the Lakeflow pipeline `leviathan-silver` (ADR 0005), after bronze in the weekly job.

Table: `leviathan.silver.matches`, one row per match

- columns named sys_, event_, bkmkr_ (ADR 0010), e.g. event_goals_home, bkmkr_bet365_ftr_closing_home
- season is the year it ends; dates are dates; goals, stats and odds are numbers
- lineage: sys_url, sys_run_date, sys_row_no
- sys_division follows the league list: league name for season files (Premier League),
  file code for snapshot files (JPN); use sys_league_code to identify a league
- checks: has_date (row dropped), has_teams, has_result, known_league (counted, kept)

Table: `leviathan.silver.leagues`, the league list from `config/dim_leagues.csv` (ADR 0011)

Code: `src/leviathan/silver/columns.py` (names), `transform.py` (steps), `pipeline.py` (tables)

## Weekly job

Job `leviathan-landing` (Tue 07:00): landing → bronze → silver.
Job and pipeline are defined in `databricks.yml` (ADR 0008); deploy with `databricks bundle deploy -p leviathan`.

## Monitoring

Dashboard `leviathan runs` (Databricks → Dashboards; definition in `dashboards/`), on SQL warehouse `leviathan-warehouse`.
Shows the latest run, files per run by status, bronze rows per load date, files changed in the latest run, and quarantined rows.

## Tests

Run `pytest` from the repo root.
Covers functions that need no internet or Databricks; `run()` is checked by running it in Databricks.
Silver tests need PySpark and Java; without them they're skipped.
