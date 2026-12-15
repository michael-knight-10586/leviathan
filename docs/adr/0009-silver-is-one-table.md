# 0009 Silver is one table with fixed naming and formats

Status: Accepted, 2026-12-15

## Context
Bronze holds every source row as text, with the source's own column names,
which differ between leagues and seasons (e.g. FTHG and HG are both home goals).

## Decision
Silver is one table, leviathan.silver.matches, built in one step from bronze.
Column names follow ADR 0010. Season is the year it ends (2025/2026 → 2026). Dates are real dates.
Goals, stats and odds are numbers.
Each league gets a standard code from the league list (ADR 0011).

## Consequences
One table to read, with the same names and formats for every league.
No partly-cleaned table to inspect; each step is a tested function instead.
Projects reading silver (serena, aisha) use these formats, e.g. season = end year.
