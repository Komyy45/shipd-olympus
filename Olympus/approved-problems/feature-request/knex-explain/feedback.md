# knex-explain Problem Feedback

## Status: Iterating

## Issue Tracker

| Issue | Status | Fix Applied |
|-------|--------|-------------|
| Oracle wiring missing | Fixed | Added `queryCompiler()` override in `lib/dialects/oracle/index.js` |
| PG false-as-no-op | Fixed | Treat `buffers: false`, `wal: false` as no-ops in short-form decision |
| Orion solves too quickly (84 msgs vs 100+) | Fixed | Added 5 Orion traps (see Iteration 10) |
| Test redundancy (PgNative, MySQL2, DML) | Fixed | Consolidated with testsql helper (Iteration 18) |
| Loose .contain() assertions | Fixed | Replaced with .equal() (Iteration 18) |
| PG explain duplicated in base compiler | Fixed | Removed, proper base fallback (Iteration 18) |
| OracleDB duplicating Oracle explain | Fixed | Removed, inherits from parent (Iteration 18) |
| Oracle statementId SQL injection | Fixed | Sanitized with quote escaping (Iteration 18) |

## Submission Stats
- **Tests**: 160
- **Solution LOC**: 403 insertions across 11 files
- **Files touched**: 11

## Iteration History

### Iteration 19 (Current)
**Goal**: Fix AI automated check failures (word count, test/problem alignment, test quality)

**Changes**:
1. Trimmed meta.md from 502→482 words (removed Oracle parenthetical, "independently compile" sentence)
2. Relaxed 6 type validation tests to `.throw(TypeError)` only (no message regex) — fixes AI alignment ERROR
3. Regenerated patches

**Eval Run 8 Results**: 0/12 passed. Oracle wiring is universal Vega blocker (143/160 consistently). Removing the Oracle parenthetical hint hurt — Run 7 had 1 Vega solve WITH it, Run 8 has 0 WITHOUT it.

**⚠️ Solvability concern**: Must restore Oracle parenthetical hint to enable 1-2 Vega solvers.

**Validation**: base 536/536 ✅, new 160/160 ✅

### Iteration 18
**Goal**: Address reviewer v3 feedback (Islaam Abdelwahid, 3/7)

**Changes**:
1. Rewrote `test/unit/query/explain.js` — 249→154 tests, adopted `testsql` helper pattern
2. Removed PG explain logic from base `querycompiler.js` (was copy-pasted from PG compiler)
3. Removed OracleDB `_compileExplain`/`_supportedExplainOptions` (inherits from Oracle)
4. Sanitized Oracle `statementId` against SQL injection
5. Simplified CockroachDB `_compileExplain` (filter loop)
6. Restored deleted comments in MSSQL/MySQL compilers
7. Added missing tests: CockroachDB no-args, MSSQL text format, Oracle statementId without analyze
8. Replaced all `.contain()` with `.equal()` assertions

**Validation**: base 536/536 ✅, new 154/154 ✅

### Iteration 17
**Goal**: Fix Oracle explainOptions FAIL_TEST_MISMATCH + address AI reviewer HIGH flag

**Eval Run 8 Results**: 3/12 passed (vegaVega, vegaOrion3, novaVega2). 1 FAIL_TEST_MISMATCH (orionOrion 248/249) — Oracle explainOptions includes computed default `statementId`. Also addressed AI reviewer HIGH flag on compiler wiring sentence.

**Changes**:
1. Clarified meta.md: "containing only the dialect-supported options" → "containing only the user-provided options filtered to those the dialect supports" — explicitly excludes computed defaults
2. Rephrased compiler wiring: "Each dialect defines its own query compiler; the client must instantiate..." → "Each dialect must independently compile its own explain queries." (behavioral, not architectural)

### Iteration 16
**Goal**: Fix FAIL_TEST_MISMATCH — error message regex too specific

**Eval Run 7 Results**: 1/12 passed (vegaOrion3 SOLVED — 198 msgs, 11 files). 2 FAIL_TEST_MISMATCH (orionVega 240/249, orionOrion 241/249) — agents used "Invalid" instead of "Unsupported".

**Changes**:
1. Changed 7 format error test regex from `/unsupported.*format/i` to match specific format VALUES (`/csv/`, `/html/`, `/xml/`, `/yaml/`, `/binary/`, `/tree/`) — accepts ANY error wording
2. Updated meta.md: "must throw a TypeError whose message includes the unsupported value"

### Iteration 15
**Goal**: Fix FAIL_TEST_MISMATCH + meta.md truncation + enable Vega Oracle wiring

**Eval Run 6 Results**: 0/9 passed. orionVega got 240/249 (FAIL_TEST_MISMATCH — 7 casing, 2 normalization). vegaOrion got 10 Oracle failures. novaVega3 got 180/182 (PG false still 2 away).

**Critical fixes**:
1. **Truncation fix**: Split long paragraph (line 13) into 3 shorter paragraphs so toSQL() requirements aren't truncated during delivery
2. **Regex casing fix**: Changed all 7 format error regex from `/Unsupported explain format/` to `/unsupported.*format/i` — prevents FAIL_TEST_MISMATCH
3. **Compiler wiring hint**: Added "Each dialect defines its own query compiler; the client for each dialect must instantiate the appropriate compiler." — directly addresses Vega's Oracle discovery failure
4. Removed "indicating the unsupported value" from TypeError req (was causing message content mismatch)

### Iteration 14
**Goal**: Block Orion (2/9 passed, 61+87 msgs), enable Vega (0/5 passed)

**Eval Run 5 Results**: 2/9 passed — BOTH Orion (61 and 87 msgs, median 74 < 100 threshold). 0/5 Vega (Oracle wiring + PG false-as-no-op). 0/5 Nova. Problem too easy for Orion.

**Changes**:
1. Added format validation with TypeError — PG (text/xml/json/yaml), MySQL (json/tree/traditional), MSSQL (text/xml/json). Invalid format throws TypeError. Dialects without format support silently ignore.
2. Clarified PG false-as-no-op: "must be fully disregarded -- including when selecting between short-form and parenthesized syntax"
3. Added 14 format validation tests (7 TypeError throws, 4 silent ignores, 3 case-insensitive)
4. Total tests: 235 → 249

### Iteration 13
**Goal**: Fix 0/12 pass rate -- Oracle hint failed, need stronger approach + Orion trap

**Eval Run 4 Results**: 0/12 passed AGAIN. Oracle hint "each an independent dialect client" still didn't work. Agents still don't wire Oracle_Client.queryCompiler().

**Changes**:
1. Split Oracle into TWO separate bullets (OracleDB + Oracle). "For Oracle (a separate client implementation from OracleDB, not sharing its query compilation)" -- forces agents to treat them independently
2. Added property-absence Orion trap: 6 tests using `to.not.have.property('explain')` after `explain(false)` -- catches agents who set `explain: false` instead of omitting
3. Added meta.md: "when explain is not active, these properties must not be present on the output object"
4. Added 2 generic_plan+format combo tests (reviewer gap)
5. Total tests: 227 → 235

### Iteration 12
**Goal**: Fix 0/12 pass rate — enable 1-2 Vega solvers

**Eval Run 3 Results**: 0/12 passed. Oracle wiring blocks ALL Vega/Orion. PG false-as-no-op blocks 60% of Vega additionally. novaVega3 got 180/182 (2 PG tests away from solving).

**Changes**:
1. Added strong Oracle structural hint: "each an independent dialect client that must compile its own explain SQL" -- behavioral but action-oriented
2. PG false-as-no-op kept ambiguous -- prevents Nova from solving (novaVega3 was 2 PG tests away)

### Iteration 10

**Goal**: Make Orion fail while keeping Vega solvable (1-2 solvers)

**Strategy**: Add 5 subtle Orion traps based on lessons-learned patterns:

1. **Trap: `explain` property on toSQL()** — Output object must have `explain: true` when explain is active. Orion focuses on SQL string, misses structural output changes.
2. **Trap: MSSQL analyze>verbose precedence** — When both `analyze` and `verbose` are set, `analyze` wins (format > analyze > verbose). Orion implements natural order.
3. **Trap: `explain(false)` disables explain** — State consumption pattern. Natural implementation always sets `_explain=true`. Orion ships without handling `false`.
4. **Trap: `explainOptions` normalized per dialect** — Output carries `explainOptions` with only dialect-supported options. Each dialect has `_supportedExplainOptions` getter. Orion sets raw options, tests fail on normalization.
5. **Trap: PG `generic_plan` + CockroachDB `opt`/`env` options** — Additional dialect-specific options that increase implementation surface.

**Changes**:
- Added `query.explain = true` in `toSQL()` output
- Added `query.explainOptions` with per-dialect normalization
- Changed MSSQL precedence: format > analyze > verbose
- Added `explain(false)` support in querybuilder.js
- Added `_supportedExplainOptions` getter to all 8 dialect compilers + base
- Added `_normalizeExplainOptions` method to base compiler
- Added PG `generic_plan` option
- Added CockroachDB `opt` and `env` options
- Expanded TypeScript with per-dialect interfaces + Sql interface updates
- Added 45 new tests (227 total, was 182)

### Iteration 11
**Goal**: Address reviewer feedback on meta.md (verdict: minor_suggestions — PASSED)

**Reviewer Feedback**:
- [MEDIUM] Remove "All SQL keywords in explain output must be lowercase." — Knex already generates lowercase; adds noise
- [LOW] Remove "(no trailing semicolon)" — Knex doesn't add trailing semicolons by default

**Fixes Applied**:
1. Removed lowercase keyword hint — strengthens Orion trap (agents must infer casing from repo style)
2. Removed "(no trailing semicolon)" parenthetical — reduces hand-holding

### Iteration 9
**Goal**: Fix reviewer feedback on meta.md

**Reviewer Feedback**:
- [HIGH] Remove "Ensure both Oracle client classes properly wire their query compilers" - implementation detail
- [LOW] Remove lowercase example parenthetical

**Fixes Applied**:
1. Removed Oracle wiring hint (implementation detail, not behavioral)
2. Removed "(e.g., `explain analyze`, not `EXPLAIN ANALYZE`)" example
3. Kept lowercase requirement: "All SQL keywords in explain output must be lowercase."

### Iteration 8
**Goal**: Make Orion fail, keep Vega as 1-2 solvers

**Strategy**: Add explicit lowercase SQL keyword requirement
- Orion moves fast → uses UPPERCASE → fails
- Vega reads carefully → follows convention → succeeds

### Iteration 7
**Goal**: Fix FAIL_TEST_MISMATCH for MSSQL trailing semicolon

**Fix**: Added exact format to meta.md: `set X on; <query>; set X off` (no trailing semicolon)

### Iteration 6
**Goal**: Help Vega agents solve by adding Oracle wiring hint

**Changes**:
1. Added explicit hint in meta.md: "Ensure both Oracle client classes properly wire their query compilers"
2. Changed "OracleDB and Oracle" to "OracleDB and Oracle clients" to emphasize client-level changes

### Iteration 5
**Goal**: Increase message count to ≥100 via stricter tests and binding verification

**Changes**:
1. Added 10 binding integrity tests across all dialects to catch duplicate binding bugs
2. Made all MSSQL tests use exact matching (`.to.equal()`) instead of `.to.contain()`
3. Total tests now 182 (was 172)

### Iteration 4
**Goal**: Restore solvability after Iteration 3 made it too hard

**Changes**:
1. Reverted MSSQL option precedence requirement from meta.md
2. Removed 5 MSSQL precedence tests
3. Reverted MSSQL solution to original precedence (format > verbose > analyze)

### Iteration 3 (Failed)
**Goal**: Increase message count for successful solvers (84 → 100+)

**Result**: 0/12 solved - TOO HARD

**Changes Applied**:
1. Added MSSQL option precedence requirement
2. Added 5 new MSSQL precedence tests

**Problem**: Made it unsolvable while Orion still used low messages (59, 71)

### Iteration 2
**Issues from eval**:
- Oracle (non-oracledb) wiring missing - agents add code to oracle-querycompiler but Oracle_Client doesn't have queryCompiler() method
- PostgreSQL false-valued options (buffers, wal) cause empty parentheses instead of being no-ops

**Fixes applied**:
- Added `queryCompiler()` method to `lib/dialects/oracle/index.js`
- Fixed PG `_compileExplain` to treat false-as-no-op options correctly

### Iteration 1
Initial submission with core functionality.

## Key Learnings
1. Oracle and OracleDB are sibling clients, not parent-child - Oracle client needs explicit `queryCompiler()` wiring
2. Adding documented precedence requirements increases complexity without being unfair
3. MSSQL option precedence adds another subtle requirement that agents must implement correctly
