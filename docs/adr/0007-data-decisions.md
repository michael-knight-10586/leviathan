# 0007 Data decisions

Status: Accepted, 2026-12-07

## Context
Source files have errors, e.g. duplicate or renamed columns.
The archive fixed them in code but didn't record why.

## Decision
Each data error gets a record in docs/adr/0007/, numbered 001, 002…
Fields: source, issue, url, action, reason.
Code that applies it points to the record, e.g. # ADR 0007/001.

## Consequences
Every data fix and its reason in one place.
A changed decision gets a new record, not an edit.
