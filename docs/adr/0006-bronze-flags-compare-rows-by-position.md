# 0006 Bronze flags compare rows by position

Status: Accepted, 2026-12-06

## Context
When a file changes, we want to know what changed inside it (ADR 0003).
Rows can't be matched by a key, because team names, dates and seasons are
written differently across leagues (ADR 0004).

## Decision
Each changed file is compared with its previous copy in landing, row 1 with row 1,
row 2 with row 2, and so on.
Each week the leviathan.bronze.flags table adds a row for each changed file, with four columns
found with our compare function: header changed, new matches, edited results, removed rows.

## Consequences
No key is needed, and rerunning gives the same result.
If the source reorders rows they will be flagged and we will need to see the data.
