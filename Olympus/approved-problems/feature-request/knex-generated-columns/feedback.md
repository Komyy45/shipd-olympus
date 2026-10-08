# knex-generated-columns (Lateral Joins) — Feedback Tracker

## Status
**Current**: Hardened lateral joins (v3.4) — all reviewer warnings addressed, 39 tests, fully fair

## Problem Info
| Field | Value |
|-------|-------|
| Repository | knex/knex |
| Type | Feature Request (Lite) |
| Base Commit | 1ac0e6ef50ee53934de72ccd537e28be78727871 |
| Solution LOC | 106 insertions across 5 files |
| Test Count | 39 |
| Target Pass Rate | 10-35% |

## Issue Tracker

| # | Issue | Severity | Status | Resolution |
|---|-------|----------|--------|------------|
| 1 | 0.75 similarity to knex-explain | HIGH | Fixed (v2) | Added virtualAs/storedAs, TypeScript types |
| 2 | 0.741 similarity to SQLite generatedAs | HIGH | Fixed (v3) | Complete pivot to lateral joins |
| 3 | Error message mismatch (meta vs tests) | FAILED | Fixed (v3.1) | meta.md now specifies method-specific error messages |
| 4 | Missing leftJoinLateral for CRDB/Redshift | WARNING | Fixed (v3.1) | Added 2 tests |
| 5 | Unused Raw import | WARNING | Fixed (v3.1) | Removed |
| 6 | Description filler removal | HIGH | Fixed (v3.1) | Removed prescriptive sentences |
| 7 | Problem too easy (projected 40-60%) | HIGH | Fixed (v3.2) | Added 10 hardening tests (bindings, delete, clone, CTE) |
| 8 | Redshift missing `on true` assertion | WARNING | Fixed (v3.3) | Added assertions |
| 9 | BetterSQLite3 missing leftJoinLateral | WARNING | Fixed (v3.3) | Added test |
| 10 | Callback isolation not tested | WARNING | Fixed (v3.3) | Added isolation test |
| 11 | Description redundancy (binding tail, callback) | MEDIUM | Fixed (v3.4) | Trimmed per reviewer |
| 12 | Delete/clone/CTE tested but undocumented | FAIRNESS | Fixed (v3.4) | Added behavioral docs to meta.md |
| 13 | sqlite3 native binding not built for Node v24 | ENV FAIL | Fixed (v3.5) | Added `npm rebuild sqlite3` to Dockerfile (same as knex-fts) |
| 14 | Callback `this` binding not specified | WARNING | Fixed (v3.6) | Clarified `this` bound to fresh builder in meta.md |
| 15 | better-sqlite3 native binding missing (Node v24) | ENV FAIL | Fixed (v3.7) | Removed better-sqlite3 from tests (same compiler as sqlite3), added ENV DB to Dockerfile |

## Submission Stats
| Attempt | Date | Result | Pass Rate | Notes |
|---------|------|--------|-----------|-------|
| 1 | 2026-04-25 | SIMILAR (0.75) | — | generatedAs v1 flagged similar to knex-explain |
| 2 | 2026-04-27 | SIMILAR (0.741) | — | generatedAs v2 flagged similar to SQLite generatedAs |
| 3 | 2026-04-27 | ENV FAIL | — | sqlite3 native binding not built for Node v24.12.0 |
| 4 | 2026-04-28 | ENV FAIL | — | better-sqlite3 native binding still missing |
| 5 | 2026-04-28 | Pending | — | Removed better-sqlite3 from tests + added ENV DB to Dockerfile |

## Attempt History

### Attempt 1 — generatedAs v1 (2026-04-25)
- generatedAs modifier on column builder, 8 dialect column compilers
- **Result**: 0.75 similar to knex-explain

### Attempt 2 — generatedAs v2 (2026-04-27)
- Added virtualAs/storedAs, unsigned skip, TypeScript types
- **Result**: 0.741 similar to "SQLite: Add generatedAs() Column Builder API"

### Attempt 3 — Lateral Joins v3 (2026-04-27)
- Complete pivot to query builder join system
- v3.0: Core implementation (25 tests) — joinLateral, leftJoinLateral, MSSQL APPLY, SQLite throw
- v3.1: Reviewer fixes — error message alignment, coverage gaps, description cleanup
- v3.2: Hardening — binding propagation (5 tests), delete (2), clone (2), CTE (1) = 37 tests
- v3.3: Coverage fixes — BetterSQLite3 leftJoinLateral, Redshift on true, callback isolation = 39 tests
- v3.4: Description trimmed per reviewer + fairness audit — documented delete/clone/CTE behaviors

### Verification Results (v3.4)
- Base code: 0/39 failing ✅
- Solution: 39/39 passing ✅
- Base regression: 546/546 passing ✅
- JUnit XML: verified with exact platform invocation ✅

## Key Learnings
- Similarity checker compares CONCEPTS not code structure — generatedAs was blocked by existing submission
- MSSQL APPLY is the strongest agent trap — completely different SQL without ON clause
- Binding propagation is the nuclear trap — agents get SQL right but miss binding merge
- Must audit every test against description for fairness before submission
- Reviewer HIGH suggestions are blocking; MEDIUM/LOW are optional but improve quality
