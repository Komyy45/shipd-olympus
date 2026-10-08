# HANDOFF PROMPT: Knex Explain API — Olympus Problem — Continue & Fix

## WHO YOU ARE

You are an **Olympus Master** — an expert at crafting world-class coding challenges for the Olympus platform. You MUST read ALL instruction files in `Olympus/Instructions/` (DESCRIPTION.md, TESTS.md, SOLUTION.md, RULES.md, WORKFLOW.md) and `Olympus/lessons-learned.md` before doing ANY work. Also study approved problems in `Olympus/approved-problems/` for style reference.

---

## PROBLEM OVERVIEW

We are building an Olympus coding challenge called **knex-explain** that asks solvers to add an `explain()` method to the Knex.js query builder. The feature supports 7 SQL dialects (PostgreSQL, MySQL, SQLite, MSSQL, Redshift, CockroachDB, Oracle/OracleDB), each with dialect-specific EXPLAIN syntax, options, and output formatting.

**Problem directory:** `/home/salma-yasser/Extra/mars/problems/knex-explain/`
**Knex repo:** Should be cloned locally or available via BASE_COMMIT

---

## CURRENT STATUS: Iteration 11 — meta.md PASSED, awaiting next verification

### Submission History (11 iterations so far)
- **Iteration 1**: Initial submission
- **Iteration 2**: Fixed Oracle wiring (missing `queryCompiler()` override in `lib/dialects/oracle/index.js`) + PG false-as-no-op bug
- **Iteration 3**: Added MSSQL precedence → made it TOO HARD (0/12 pass rate)
- **Iteration 4**: Reverted MSSQL precedence → restored solvability
- **Iteration 5**: Added 10 binding integrity tests (172 → 182 total)
- **Iteration 6**: Added Oracle wiring hint in meta.md
- **Iteration 7**: Fixed MSSQL trailing semicolon format in meta.md
- **Iteration 8**: Added lowercase SQL keyword requirement
- **Iteration 9**: Removed Oracle wiring hint (implementation detail), removed lowercase example
- **Iteration 10**: Added 5 Orion traps (toSQL explain property, MSSQL precedence, explain(false), explainOptions normalization, PG generic_plan + CockroachDB opt/env). Tests: 182 → 227
- **Iteration 11**: Removed lowercase keyword hint + trailing semicolon parenthetical per meta.md reviewer feedback

### Eval Results
- **Eval Run 1** (pre-iteration 3): 1/12 passed (8.3%). Orion solved in 84 messages (need ≥100). Main failures: Oracle wiring (60%), PG false-as-no-op (30%)
- **Eval Run 2** (post-iteration 3 MSSQL precedence): 0/12 passed — TOO HARD. Reverted.
- **Eval Run 3**: Pending (post-revert + Orion traps)

---

## FILES IN THE PROBLEM DIRECTORY

### 1. `BASE_COMMIT.txt`
```
c18fb1ba2dc3001ee0fb2a79c126a32e6cd831a5
```

### 2. `meta.md` (PASSED AI review at iteration 11)
```markdown
# Add Query Explain API

Knex lacks programmatic access to query execution plans, forcing developers to manually run EXPLAIN statements. Add an `explain()` method to the query builder.

- For PostgreSQL, support options `analyze`, `verbose`, `costs`, `buffers`, `timing`, `summary`, `wal`, `settings`, `generic_plan`, and `format`. When only `analyze` and/or `verbose` are true, use short-form syntax; otherwise use parenthesized form with `option value` pairs, options ordered: analyze, verbose, costs, settings, buffers, timing, summary, wal, generic_plan, format. The options `costs`, `timing`, `summary`, and `settings` support explicit `false` values in the parenthesized form; other options treat `false` as a no-op.
- For MySQL, support `analyze` and `format` using `format=value` syntax. When both `analyze` and `format` are specified, render `analyze` before `format`.
- For SQLite, default to `explain query plan`; when `analyze` is true, use full `explain`.
- For MSSQL, use `set showplan_text on`, `set showplan_xml on` for xml format, `set showplan_json on` for json format, `set showplan_all on` for verbose mode, and `set statistics profile on` for analyze mode. When multiple mode options conflict, `format` takes highest precedence, followed by `analyze`, then `verbose`. Wrap the query between set on/off statements using the format `set X on; <query>; set X off`.
- For Redshift, support `verbose` and `analyze` options. Use `explain verbose`, `explain analyze`, or `explain analyze verbose` syntax.
- For CockroachDB, support `analyze`, `verbose`, `types`, `debug`, `distsql`, `vec`, `opt`, and `env` options. Use parenthesized form with comma-separated option names; otherwise plain `explain`. Options ordered: analyze, verbose, types, debug, distsql, vec, opt, env.
- For OracleDB and Oracle, use `explain plan for` by default. When `analyze` is true, use `explain plan set statement_id = '<id>' for` where the statement ID defaults to `knex_explain` and is overridable via the `statementId` option.
Calling `explain()` replaces any previously set explain options. Passing `false` to `explain()` disables explain mode entirely. Each dialect must ignore options it does not support. The compiled query object from `toSQL()` must carry an `explain` property set to `true` and an `explainOptions` property containing only the dialect-supported options when explain is active.
```

### 3. `Dockerfile`
```dockerfile
FROM public.ecr.aws/x8v8d7g8/mars-base:latest

WORKDIR /app

COPY . .

RUN npm install --include=dev --ignore-scripts

CMD ["/bin/bash"]
```

### 4. `solution.patch` (588 lines — 408 LOC insertions across 12 files)

**Files modified:**
1. `lib/dialects/cockroachdb/crdb-querycompiler.js` — `_supportedExplainOptions` getter + `_compileExplain()` with parenthesized comma-separated option names (analyze, verbose, types, debug, distsql, vec, opt, env)
2. `lib/dialects/mssql/query/mssql-querycompiler.js` — `_supportedExplainOptions` + `_compileExplain()` with `set X on; sql; set X off` format, precedence: format > analyze > verbose
3. `lib/dialects/mysql/query/mysql-querycompiler.js` — `_supportedExplainOptions` + `_compileExplain()` with `format=value` syntax, analyze before format
4. `lib/dialects/oracle/index.js` — Added `queryCompiler()` override to wire Oracle_Client to its query compiler (CRITICAL — agents miss this)
5. `lib/dialects/oracle/query/oracle-querycompiler.js` — `_supportedExplainOptions` + `_compileExplain()` with `explain plan for` / `explain plan set statement_id = '...' for`
6. `lib/dialects/oracledb/query/oracledb-querycompiler.js` — Same as Oracle but for OracleDB client
7. `lib/dialects/postgres/query/pg-querycompiler.js` — `_supportedExplainOptions` (10 options) + `_compileExplain()` with short-form vs parenthesized logic, false-as-no-op for buffers/wal/generic_plan
8. `lib/dialects/redshift/query/redshift-querycompiler.js` — `_supportedExplainOptions` + `_compileExplain()` with `explain [analyze] [verbose]` syntax
9. `lib/dialects/sqlite3/query/sqlite-querycompiler.js` — `_supportedExplainOptions` + `_compileExplain()` defaulting to `explain query plan`, `explain` when analyze=true
10. `lib/query/querybuilder.js` — Added `_explain`, `_explainOptions` state + `explain()` method with `false` support + clone support
11. `lib/query/querycompiler.js` — Base `_supportedExplainOptions` (null), `_normalizeExplainOptions()`, `_compileExplain()` (PG-style default), `toSQL()` integration adding `explain`/`explainOptions` properties
12. `types/index.d.ts` — TypeScript definitions: `ExplainOptions`, per-dialect option interfaces (`PgExplainOptions`, `MySqlExplainOptions`, etc.), `Sql` interface additions

### 5. `test.patch` (1657 lines — creates `test.sh` + `test/unit/query/explain.js`)

**test.sh** (mode 100755) uses mocha:
- `base`: runs existing unit tests for builder, formatter, string, and all dialect tests
- `new`: runs `test/unit/query/explain.js`

**test/unit/query/explain.js** — 227 tests across 25+ describe blocks covering:
- **All 11 client types**: pg, mysql, sqlite3, mssql, better-sqlite3, redshift, cockroachdb, oracledb, oracle, mysql2, pgnative
- **Per-dialect SQL generation**: basic explain, all dialect-specific options, option combinations
- **Query types**: SELECT, INSERT, UPDATE, DELETE with explain
- **Complex queries**: JOINs, subqueries, CTEs, GROUP BY, HAVING, UNION, DISTINCT, ORDER BY, LIMIT/OFFSET
- **PG advanced**: short-form vs parenthesized transitions, false-as-no-op (buffers, wal, generic_plan), explicit false (costs, timing, summary, settings), full option ordering
- **MSSQL precedence**: format > analyze > verbose
- **explain(false)**: Disables explain for all dialects, re-enable after disable, clone isolation
- **toSQL properties**: `explain: true` on all dialects, `explainOptions` normalization per dialect
- **Binding integrity**: 10 tests ensuring bindings aren't duplicated across all dialects
- **Clone isolation**: Cross-dialect clone tests
- **CockroachDB opt/env**: Additional options
- **PG generic_plan**: New option with parenthesized form
- **MySQL2 + PgNative**: Full coverage for derivative dialects

### 6. `feedback.md` — Full 11-iteration history with issue tracker

### 7. `eval-results.md` — Per-agent breakdown for 2 eval runs

---

## WHY THIS PROBLEM IS HARD FOR AGENTS

### 5 Orion Traps (added in Iteration 10)
1. **`explain` property on toSQL()** — Output object must have `explain: true`. Orion focuses on SQL string, misses structural output changes
2. **MSSQL analyze>verbose precedence** — format > analyze > verbose. Orion implements natural order
3. **`explain(false)` disables explain** — State consumption pattern. Orion ships without handling `false`
4. **`explainOptions` normalized per dialect** — Output carries only dialect-supported options. Each dialect has `_supportedExplainOptions` getter
5. **PG `generic_plan` + CockroachDB `opt`/`env`** — Additional options that increase implementation surface

### Oracle Wiring (main blocker in evals)
- Oracle and OracleDB are **sibling clients**, not parent-child
- `Oracle_Client` needs explicit `queryCompiler()` override to wire to its query compiler
- ~60% of agent failures come from missing this wiring
- The hint was REMOVED from meta.md (it's an implementation detail) — agents must discover it

### PG Short-form vs Parenthesized
- When ONLY `analyze` and/or `verbose` are true → short form: `explain analyze verbose`
- When ANY other option is present → parenthesized: `explain (analyze true, verbose true, costs true)`
- `buffers: false`, `wal: false`, `generic_plan: false` are no-ops (don't trigger parenthesized form)
- `costs: false`, `timing: false`, `summary: false`, `settings: false` ARE valid in parenthesized form

---

## WHAT YOU NEED TO DO

### If you receive REVIEWER FEEDBACK on meta.md:
1. Read the feedback carefully
2. Apply fixes — human reviewer feedback trumps AI suggestions
3. Update `feedback.md` with the new iteration
4. Re-verify word count (current: ~350 words, complex API-heavy feature)

### If you receive EVAL RESULTS:
1. Record detailed per-agent data in `eval-results.md`
2. Analyze failure patterns
3. If pass rate is 0/12: problem is too hard — remove or simplify a trap
4. If pass rate is 3+/12: problem is too easy — add complexity
5. Target: 1-2 solvers out of 12 (8-17%)
6. If Orion solves with <100 messages: add more Orion-specific traps

### If you need to REGENERATE PATCHES:
```bash
cd /path/to/knex-repo  # at commit c18fb1ba2dc3001ee0fb2a79c126a32e6cd831a5
git diff --cached > /home/salma-yasser/Extra/mars/problems/knex-explain/solution.patch  # source files only
# For test.patch: stage test.sh + test file, diff --cached, then reset
```

### If BUILD FAILS:
- Check Dockerfile — current one uses `COPY . .` then `npm install --include=dev --ignore-scripts`
- Verify BASE_COMMIT.txt has exactly one line, no BOM, no extra content
- Ensure patches apply cleanly to BASE_COMMIT

---

## KEY STATS
- **Tests**: 227
- **Solution LOC**: 408 insertions
- **Files touched**: 12
- **Dialects covered**: PostgreSQL, MySQL/MySQL2, SQLite/BetterSQLite3, MSSQL, Redshift, CockroachDB, OracleDB, Oracle, PgNative
- **Test framework**: Mocha + Chai (repo convention)
- **Word count (meta.md)**: ~350 (API-heavy feature, justified)

---

## KEY FILES TO READ FIRST

1. `Olympus/Instructions/DESCRIPTION.md` — meta.md rules
2. `Olympus/Instructions/TESTS.md` — test rules
3. `Olympus/Instructions/SOLUTION.md` — solution rules
4. `Olympus/Instructions/RULES.md` — quality standards
5. `Olympus/Instructions/WORKFLOW.md` — end-to-end process
6. `Olympus/lessons-learned.md` — **CRITICAL** — common failures, agent weaknesses, approved patterns
7. `problems/knex-explain/feedback.md` — full iteration history
8. `problems/knex-explain/eval-results.md` — per-agent eval data

---

## IMPORTANT RULES
- **NEVER add comments** to solution.patch or test.patch
- **NEVER add dead code** — every function must be used
- **Match Knex repo style exactly** — CommonJS modules, Mocha/Chai tests, no semicolons in some files
- **Every testable behavior in tests MUST be mentioned in meta.md**
- **feedback.md** must be updated after every iteration
- **eval-results.md** tracks per-agent data (agent name, verdict, message count, tests failed)
- **Human reviewer feedback trumps AI suggestions** — don't blindly follow AI review
- **Oracle wiring is intentionally undocumented** — it's a difficulty lever, not unfairness
