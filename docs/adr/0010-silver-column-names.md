# 0010 Silver column names

Status: Accepted, 2026-12-15

## Context
Source column names are short codes that change between files (B365CH, PSCH, HG).
Silver needs names a new reader can understand without the source's notes.

## Decision
Every silver column is category_detail_detail…, in lower case:

sys_    what the row is about: sys_league, sys_season, sys_country
event_  what happened: event_<measure>_<home|away>, e.g. event_goals_home, event_shots_away
bkmkr_  odds: bkmkr_<bookmaker>_<market>_<timing>_<outcome>[_<summary>]
          market   ftr = match result, ah = Asian handicap, tg = total goals
          timing   opening = taken before the match, closing = at kick-off
          outcome  home, draw, away, over25, under25, line (handicap size), count (bookmakers)
          summary  avg or max across bookmakers; bookmaker is then "all"
        e.g. bkmkr_bet365_ftr_closing_home, bkmkr_all_tg_closing_over25_avg

The lookup from source names to silver names is src/leviathan/silver/columns.py.

## Consequences
Names are long but readable, and the same for every league and season.
A new source column needs a name built by these rules, and a record under ADR 0007.
