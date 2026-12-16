# Runbook: Bronze

## Run (after landing, same day)
Runs as task run_bronze in the weekly job. Bronze alone, in a notebook on serverless
(uses the code from the last `databricks bundle deploy`):
   ```python
   import sys
   user = spark.sql("SELECT current_user()").first()[0]
   sys.path.insert(0, f"/Workspace/Users/{user}/.bundle/leviathan/prod/files/src")
   from leviathan.bronze import flags, load
   print(load.run(spark))
   print(flags.run(spark))
   ```
Loads only files landed that day (new or changed in the manifest). Prints progress per 50 files.
Then compares each changed file with its previous copy in landing, into `leviathan.bronze.flags`.

## Expected
Load: counts of files, rows, quarantined. In season: a few dozen files.
Flags: files compared, then totals of header_changed, new_matches, edited_results, removed_rows.
In season: new_matches > 0, the other three 0.

## If it stops
| Message | Meaning | Action |
|---|---|---|
| ModuleNotFoundError | Old code or stale session | `databricks bundle deploy -p leviathan`, then `%restart_python`, rerun |
| File not found on a landed_path | Landing incomplete | Rerun landing, then bronze |

Rerunning is always safe: each file's rows are replaced, and the day's flag rows are replaced.

## If quarantined > 0
Rows wider than their header. Inspect `leviathan.bronze.matches_quarantine`; silver decides how to use them.

## If header_changed, edited_results or removed_rows > 0
Find the file in `leviathan.bronze.flags` for that run_date; open its landed_path and previous_path and compare.
A large edited_results can mean the source reordered rows (ADR 0006).
