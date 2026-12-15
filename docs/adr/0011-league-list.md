# 0011 League list

Status: Accepted, 2026-12-15

## Context
Silver needs a standard code, name, country and tier for every league.
The source names leagues differently across file types.

## Decision
The list is config/dim_leagues.csv in the repo, loaded by the silver pipeline as a table.
Columns follow the source, so two mean different things by row type:

column                 season row (e.g. E0)       snapshot row (e.g. JPN)
league_code            file code: E0              League value: J1 League
division               league: Premier League     file code: JPN
league_code_canonical  E0                         JPN1      ← the code silver uses

Matches are matched on division, plus league for snapshot files (e.g. JPN_J1 League).

## Consequences
Every change to the list is a reviewed commit.
A league in the data but not in the list is reported, not dropped.
