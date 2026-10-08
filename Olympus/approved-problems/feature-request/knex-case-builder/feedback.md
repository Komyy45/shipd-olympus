# Feedback — knex-case-builder

## Status: In Review

## Submission Stats
| Metric | Value |
|--------|-------|
| Attempts | 6 |
| Current Status | Fixed Oracle alias TEST_MISMATCH from round 2 eval |
| Pass Rate (Round 2) | 3/12 = 25% |

## Issue Tracker

| # | Issue | Status | Resolution |
|---|-------|--------|------------|
| 1-26 | (Previous rounds) | Fixed | See attempt history |
| 27 | [EVAL-R1] else(null) undocumented | Fixed | Added else(null) semantics to description |
| 28 | [EVAL-R2] Oracle alias TEST_MISMATCH | Fixed | Removed oracle/oracledb from alias assertions |

## Attempt History

### Attempts 1-4 — AI Reviewer Rounds
- Iteratively refined description and tests; final verdict: PASS

### Attempt 5 — Agent Eval Round 1 (10 Nova)
- 0/10 pass rate; fixed else(null) fairness issue

### Attempt 6 — Agent Eval Round 2 (2 Orion + 10 Nova)
- 3/12 pass rate (25%); Run 1 Orion flagged FAIL_TEST_MISMATCH on Oracle alias
- Fix: removed oracle/oracledb from cross-dialect alias assertions
- Oracle's `client.alias()` deliberately omits `as` — agents using this convention were unfairly penalized

## Key Learnings

- Oracle's `client.alias()` returns `first + ' ' + second` (no 'as') — don't test oracle alias format
- MSSQL `columns()` override is a legitimate 70% trap — agents miss it despite clear analytic precedent
- else(null) vs "no else" MUST be documented — agents universally use null as sentinel
- Cross-dialect tests should avoid dialect-specific conventions that have multiple valid implementations
