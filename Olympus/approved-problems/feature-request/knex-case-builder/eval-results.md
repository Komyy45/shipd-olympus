# Eval Results — knex-case-builder

## Agent Evaluation — Round 2 (12 runs: 2 Orion + 10 Nova)

| Run | Agent | Verdict | Tests | MSSQL? | else(null)? | Oracle alias? |
|-----|-------|---------|-------|--------|-------------|---------------|
| 1 | Orion | FAIL_TEST_MISMATCH ⚠️ | 30/32 | ✅ | ✅ | ❌ uses client.alias() |
| 2 | Orion | PASS ✅ | 32/32 | ✅ | ✅ | ✅ |
| 3 | Nova | FAIL_API | 0/32 | — | — | — (agent crashed) |
| 4 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 5 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 6 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 7 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 8 | Nova | PASS ✅ | 32/32 | ✅ | ✅ | ✅ |
| 9 | Nova | PASS ✅ | 32/32 | ✅ | ✅ | ✅ |
| 10 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 11 | Nova | FAIL_MISSED_REQ | 26/32 | ❌ | ✅ | ✅ |
| 12 | Nova | Unknown | — | — | — | — |

## Pass rate: 3/12 = 25% (excluding API failure: 3/11 = 27%)

## Fairness Issues Found & Fixed

### Round 1 Fix: else(null) undocumented requirement
- Added: "Calling else(value) must always emit an else clause regardless of value, including null"
- Result: No else(null) failures in round 2 ✅

### Round 2 Fix: Oracle alias TEST_MISMATCH
- Run 1 agent used `client.alias()` (correct Knex convention) which omits `as` for Oracle
- Our tests hardcoded `as "label"` for oracledb/oracle — penalizing correct convention usage
- Fix: Removed oracle/oracledb from cross-dialect alias assertions
- Tests still cover 9 other dialects (pg, pgnative, mysql, mysql2, sqlite3, better-sqlite3, mssql, redshift, cockroachdb)

## Failure Analysis

### MSSQL Override (FAIR — all evaluators confirm)
- 7/10 Nova agents missed MSSQL columns() override
- Pattern clearly visible via analytic precedent (commit 1ac0e6ef)
- All evaluators: "was_inferable_from_codebase: true", "agent_blame_unfair: false"
