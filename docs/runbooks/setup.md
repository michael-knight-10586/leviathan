# Runbook: Setup from scratch

Builds everything leviathan needs, in order. Names are the ones in use; change them consistently if you copy the project.

## 1. Azure (portal)
1. Resource group `leviathan-rg`, region UK South.
2. Storage account `leviathanlake`, hierarchical namespace on (Data Lake Gen2); containers `landing` and `tables`.
3. Access connector for Azure Databricks `leviathan-connector`; on `leviathanlake` give it the role Storage Blob Data Contributor.
4. Azure Databricks workspace `leviathan-ws`, Premium, serverless.

## 2. Unity Catalog (workspace → Catalog)
1. Storage credential `leviathan-credential`, using the access connector's resource ID.
2. External locations, both using `leviathan-credential`:
   - `leviathan-landing` → `abfss://landing@leviathanlake.dfs.core.windows.net/`
   - `leviathan-tables` → `abfss://tables@leviathanlake.dfs.core.windows.net/`
3. Catalog `leviathan`, storage on `leviathan-tables`; schemas `landing`, `bronze`, `silver`.
4. Volume `leviathan.landing.files`, external, on `leviathan-landing` (folder `files`).

## 3. Laptop
```
git clone https://github.com/michael-knight-10586/leviathan.git
winget install Databricks.DatabricksCLI
databricks auth login --host https://<workspace URL> --profile leviathan
```
The workspace URL is the browser address up to `.azuredatabricks.net`, and goes in `databricks.yml` under `targets: prod: workspace: host`.

## 4. Deploy
From the repo on main:
```
databricks bundle validate -p leviathan
databricks bundle deploy -p leviathan
```
Creates the job `leviathan-landing` (landing → bronze → silver, Tue 07:00) and the pipeline `leviathan-silver`.

## 5. First run
```
databricks bundle run leviathan_landing -p leviathan
```
First run: every file is new (about 700); landing takes about 5 minutes, then bronze and silver.

## 6. Monitoring
1. SQL warehouse `leviathan-warehouse`: serverless, 2X-Small, auto stop 10 minutes.
2. Dashboards → Import → `dashboards/leviathan runs.lvdash.json`; set its warehouse to `leviathan-warehouse`.
