# Runbook: Landing

## Run
Runs as task run_landing in the weekly job (Tue 07:00). The whole job by hand, from the repo on main:
```
databricks bundle run leviathan_landing -p leviathan
```
Landing alone, in a notebook on serverless (uses the code from the last `databricks bundle deploy`):
   ```python
   import sys
   user = spark.sql("SELECT current_user()").first()[0]
   sys.path.insert(0, f"/Workspace/Users/{user}/.bundle/leviathan/prod/files/src")
   from leviathan.landing.manifest import run
   print(run(spark))
   ```
Takes about 5 minutes; longer if the site is slow.

## Expected
Summary of counts: new / changed / unchanged / missing, plus pages_added / pages_removed.
First run: all new. In season: a few dozen changed, the rest unchanged.

## If it stops
| Message | Meaning | Action |
|---|---|---|
| "Found N files, last run had M" | Site may have been redesigned | Open data.php; check country links still say "Football Results" |
| Page or download error | Site down or throttling | Rerun later |
| Runs much longer than usual | Site throttling | Stop it, rerun later |

Rerunning is always safe: the same day's rows are replaced.

## If the summary shows
| Value | Meaning | Action |
|---|---|---|
| pages_added / pages_removed | Site added or dropped a country | Check by hand |
| missing > 0 | Files removed from the site | Last copy kept in landing |
