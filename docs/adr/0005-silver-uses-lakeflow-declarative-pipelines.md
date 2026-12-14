# 0005 Silver uses Lakeflow Declarative Pipelines

Status: Accepted, 2026-12-14

## Context
Landing and bronze run as a job: Python steps written in order (imperative).
Lakeflow Declarative Pipelines define each table by what it contains (declarative);
Databricks handles order, incremental updates, lineage and data quality rules (expectations).
Silver is mostly table-from-table transformation, which suits the declarative style.

## Decision
Build silver as a Lakeflow Declarative Pipeline, run after bronze in the weekly job.

## Consequences
Silver's data quality rules are written as expectations; landing and bronze stay plain Python.
