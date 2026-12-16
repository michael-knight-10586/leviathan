# 0008 Jobs and pipelines defined in an Asset Bundle

Status: Accepted, 2026-12-14

## Context
Imperative pipeline: Python steps we write in order (landing, bronze).
Declarative pipeline: we define each table; Databricks runs it in order (silver, ADR 0005).
A job runs them on a schedule. leviathan-landing was made by clicking in the UI,
so it isn't in the repo and can't be rebuilt or reviewed.

## Decision
The job and the silver pipeline are defined as files in the repo (databricks.yml),
an Asset Bundle, and created or updated with the Databricks CLI: databricks bundle deploy.

## Consequences
Job and pipeline are versioned and reviewed like code; one deploy rebuilds them.
They can't be edited in the Databricks UI; changes go through databricks.yml and a deploy.
