# knex-fts: Evaluation Results

## Run 1 -- 5 Nova + 2 Orion (2026-04-22, pre-fairness-fix)

| Agent | Verdict | Time | Msgs | Files | LOC | Failure Reason |
|-------|---------|------|------|-------|-----|----------------|
| Nova #1 | FAIL_TEST_MISMATCH | 15m3s | 231 | 9 | 406 | 10/13 casing (uppercase CONTAINS/SCORE), MySQL expansion syntax, Oracle alias format |
| Nova #2 | FAIL_MISSED_REQUIREMENT | 14m14s | 207 | 10 | 391 | 27/42 fail: uppercase keywords, PG language literal not binding, missing mode validation |
| Nova #3 | FAIL_MISSED_REQUIREMENT | 16m35s | 268 | 11 | 374 | 13/42 fail: mode validation missing MSSQL/SQLite, binding order, Oracle label as binding |
| Nova #4 | FAIL_REGRESSION | 14m1s | 224 | 10 | 361 | Changed 'analytic' to 'quitting' breaking 40 baseline + 7 new fail |
| Nova #5 | FAIL_MISSED_REQUIREMENT | 14m20s | 216 | 10 | 387 | 21/42 fail: PG language as literal, MSSQL/Oracle uppercase, expansion syntax |
| Orion #1 | FAIL_MISSED_REQUIREMENT | 11m36s | 76 | 12 | 593 | 9/42: MSSQL parens, SQLite mode validation, expansion, bm25 bindings |
| Orion #2 | FAIL_MISSED_REQUIREMENT | 11m20s | 79 | 12 | 707 | 4/42: expansion syntax, SQLite mode validation, bm25 column index, snippet literal |

### Pass Rate: 0/7 (0%) -- all unfair failures (uppercase casing, unspecified details)

---

## Run 2 -- 10 Nova + 2 Orion (2026-04-22, post-fairness-fix v2)

| Agent | Verdict | Time | Msgs | Files | LOC | Failed Tests | Failure Reason |
|-------|---------|------|------|-------|-----|-------------|----------------|
| Nova #1 | FAIL_MISSED_REQUIREMENT | 14m12s | 233 | 11 | 447 | 13/42 | MySQL spacing, WHERE 'and', Oracle alias, mode validation |
| Nova #2 | FAIL_UNVERIFIED_ASSUMPTION | 15m8s | 211 | 9 | 367 | 17/42 | PG binding reuse (10), mode validation (3), Oracle alias, normalization |
| Nova #3 | FAIL_MISSED_REQUIREMENT | 14m14s | 219 | 11 | 473 | 4/42 | MSSQL/SQLite mode validation, PG rank binding order, MSSQL columns() |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 16m22s | 215 | 11 | 429 | 5/42 | MySQL/MSSQL/SQLite mode validation, MSSQL binding order, normalization |
| Nova #5 | FAIL_WRONG_LOGIC | 16m60s | 261 | 11 | 366 | 17/42 | PG extra parens (11), mode validation (3), multi-col concat, MSSQL lang, Oracle alias |
| Nova #6 | FAIL_MISSED_REQUIREMENT | 14m53s | 245 | 11 | 438 | 13/42 | MySQL uppercase modes, WHERE 'and', Oracle parens, mode validation, Oracle alias |
| Nova #7 | FAIL_WRONG_LOGIC | 14m53s | 186 | 9 | 386 | 15/42 | PG binding reuse (13), SQLite mode, bm25 bindings, CRDB rank, normalization |
| Nova #8 | FAIL_MISSED_REQUIREMENT | 16m19s | 202 | 10 | 603 | 20/42 | MySQL spacing, mode validation, Oracle alias, PG normalization, MSSQL |
| Nova #9 | FAIL_MISSED_REQUIREMENT | 16m41s | 299 | 10 | 383 | 5/42 | MSSQL freetext mapping, mode validation MSSQL/SQLite/CRDB-rank, Oracle alias |
| Nova #10 | FAIL_MISSED_REQUIREMENT | 16m20s | 275 | 12 | 524 | 7/42 | Mode validation MySQL/MSSQL/SQLite/CRDB, CRDB error msg, normalization, Oracle alias |
| Orion #1 | FAIL_MISSED_REQUIREMENT | 9m5s | 57 | 12 | 692 | 10/42 | MySQL against() spacing (9), SQLite mode validation (1) |
| Orion #2 | FAIL_MISSED_REQUIREMENT | 12m41s | 94 | 12 | 765 | 1/42 | SQLite mode validation ONLY (41/42 pass!) |

### Pass Rate: 0/12 (0%) -- ALL FAIR failures, no unfairness detected

---

## Run 3 -- 10 Nova (2026-04-26, post-reviewer-changes + hints)

| Agent | Verdict | Time | Msgs | Files | LOC | Passed | Failed | Primary Failure |
|-------|---------|------|------|-------|-----|--------|--------|-----------------|
| Nova #1 | FAIL_MISSED_REQUIREMENT | 13m7s | 267 | 12 | 629 | 36/48 | 12 | MySQL `against (?)` space (10), PG rankNormalization literal (1), MSSQL columns() missing dispatch (1) |
| Nova #2 | FAIL_MISSED_REQUIREMENT | 11m22s | 205 | 11 | 468 | 37/48 | 11 | Uppercase MATCH/AGAINST/LANGUAGE (9), missing WHERE 'and' conjunction (2) |
| Nova #3 | FAIL_MISSED_REQUIREMENT | 15m51s | 467 | 12 | 590 | 42/48 | 6 | Uppercase IN BOOLEAN MODE / IN NATURAL LANGUAGE MODE / LANGUAGE (6) |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 11m19s | 156 | 11 | 550 | 42/48 | 6 | Uppercase MySQL mode suffixes (5), SQLite uppercase MATCH (1) |
| Nova #5 | FAIL_MISSED_REQUIREMENT | 14m2s | 279 | 11 | 461 | 26/48 | 22 | Uppercase AS/CAST/CASE/WHEN/CONTAINS/LANGUAGE (22), MySQL against space |
| Nova #6 | FAIL_TEST_MISMATCH | 12m8s | 208 | 10 | 374 | 31/48 | 17 | Extra parens, casing, spaces — evaluator flagged as undocumented |
| Nova #7 | FAIL_MISSED_REQUIREMENT | 11m25s | 232 | 12 | 677 | 35/48 | 13 | MySQL `match (col) against (?)` spaces (8), MSSQL uppercase (5) |
| Nova #8 | FAIL_UNDOCUMENTED_REQUIREMENT | 10m47s | 167 | 9 | 351 | 34/48 | 14 | PG language inlined as literal (13), MSSQL binding order (1) |
| Nova #9 | FAIL_MISSED_REQUIREMENT | 10m46s | 222 | 11 | 588 | 47/48 | 1 | fullTextSearchOptions nested `{ options: { mode } }` instead of flat `{ mode }` |
| Nova #10 | FAIL_MISSED_REQUIREMENT | 11m48s | 171 | 11 | 604 | 36/48 | 12 | MySQL `against (?)` space (8), MSSQL missing language keyword (2), PG rank no mode validation (1) |

### Pass Rate: 0/10 (0%)
### AI Reviewer Verdict: NEEDS_HINTS

### Run 3 Dominant Failure Modes
| Pattern | Runs Affected | Coverage |
|---------|--------------|----------|
| Uppercase SQL keywords (MATCH/AGAINST/CONTAINS/CAST/LANGUAGE) | 9/10 | Dominant |
| MySQL `against (?)` extra space | 4/10 | Major |
| PG language inlined as literal instead of bound `?` | 2/10 | Minor |
| Nested fullTextSearchOptions shape | 1/10 | Edge (47/48 run) |
| MSSQL columns() dispatch missing | 1/10 | Edge |

### Hints Added (post-Run 3)
1. "knex compiles all SQL in lowercase -- match the exact casing and spacing"
2. "note no space between `against` and `(`"
3. "`language` is always passed as a bound parameter (`?`), not inlined as a literal"
4. "`fullTextSearchOptions` is a flat object... e.g. `{ columns, query, mode }`"

---

## Run 4 -- 10 Nova (2026-04-26, hints removed by description reviewer then re-added)

**Context:** Description reviewer forced removal of lowercase/spacing hints (3 consecutive PASSes but kept flagging them as "inferable"). Eval run without those hints → 0/10 again. Eval reviewer returned NEEDS_HINTS, explicitly requesting the same hints back.

| Agent | Verdict | Time | Msgs | Files | LOC | Passed | Failed | Primary Failure |
|-------|---------|------|------|-------|-----|--------|--------|-----------------|
| Nova #1 | FAIL_MISSED_REQUIREMENT | 12m33s | 254 | 10 | 579 | 37/48 | 11 | MySQL `against (?)` space (10), PG rankNormalization literal (1) |
| Nova #2 | FAIL_MISSED_REQUIREMENT | 11m46s | 225 | 11 | 505 | 34/48 | 14 | Uppercase MATCH/AGAINST/CONTAINS/FREETEXT/CAST (12), PG normalization (1), MSSQL freetext '>0' (1) |
| Nova #3 | FAIL_MISSED_REQUIREMENT | 10m42s | 192 | 10 | 461 | 43/48 | 5 | MySQL/MSSQL unsupported mode not throwing (2), Oracle extra parens (3) |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 12m8s | 261 | 12 | 590 | 42/48 | 6 | PG/CRDB rankNormalization always appended + inlined (6) |
| Nova #5 | FAIL_WRONG_LOGIC | 10m41s | 170 | 9 | 348 | 40/48 | 8 | MSSQL single-col parens (3), Oracle outer parens (2), PG normalization (1), MSSQL columns() (1), MSSQL freetext (1) |
| Nova #6 | FAIL_MISSED_REQUIREMENT | 13m21s | 256 | 11 | 546 | 28/48 | 20 | MySQL spaces + PG ::regconfig cast (20) |
| Nova #7 | FAIL_WRONG_LOGIC | 11m50s | 243 | 12 | 467 | 34/48 | 14 | PG/CRDB language binding reuse (12), SQLite bm25 bindings (1), PG normalization (1) |
| Nova #8 | FAIL_MISSED_REQUIREMENT | 9m40s | 189 | 9 | 357 | 35/48 | 13 | Uppercase MATCH/AGAINST/CONTAINS/FREETEXT/CAST/CASE (13) |
| Nova #9 | FAIL_MISSED_REQUIREMENT | 10m22s | 227 | 10 | 527 | 37/48 | 11 | MySQL `against (?)` space (10), MSSQL binding order (1) |
| Nova #10 | FAIL_MISSED_REQUIREMENT | 10m54s | 276 | 10 | 389 | 26/48 | 22 | Uppercase AS/CAST/CASE/WHEN/CONTAINS/LANGUAGE/SCORE (22) |

### Pass Rate: 0/10 (0%)
### AI Reviewer Verdict: NEEDS_HINTS

### Run 4 Dominant Failure Modes
| Pattern | Runs Affected |
|---------|--------------|
| Uppercase SQL keywords | 4/10 |
| MySQL `against (?)` extra space | 3/10 |
| PG rankNormalization literal/unconditional | 5/10 |
| Oracle/MSSQL extra or missing parens | 3/10 |
| PG language binding reuse / ::regconfig | 2/10 |

### Hints Re-added (post-Run 4, per eval reviewer NEEDS_HINTS)
1. "Compiled SQL uses lowercase keywords with no whitespace between function names and opening parentheses -- match the exact fragments below (e.g. `match(`title`) against(?)`, not `MATCH (`title`) AGAINST (?)`)"
2. "All non-literal option values (`language`, `rankNormalization`) bind as `?`; only documented literals (Oracle label, SQLite snippet token-count `64`) are inlined"
3. "`rankNormalization` adds a bound normalization parameter (`?`)" (changed from "integer normalization parameter")

---

## Run 5 -- 8 Nova (2026-04-26, with hints re-added)

| Agent | Verdict | Time | Msgs | Files | LOC | Passed | Failed | Primary Failure |
|-------|---------|------|------|-------|-----|--------|--------|-----------------|
| Nova #1 | FAIL_WRONG_LOGIC | 13m4s | 353 | 13 | 541 | 34/48 | 14 | PG language binding cached (1 binding for 2 placeholders), PG rank no mode validation |
| Nova #2 | FAIL_WRONG_LOGIC | 10m53s | 244 | 9 | 349 | 34/48 | 14 | PG language binding cached + MSSQL binding order reversed |
| **Nova #3** | **PASS_LEGITIMATE** | **7m23s** | **163** | **9** | **385** | **48/48** | **0** | — |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 10m15s | 224 | 10 | 311 | 44/48 | 4 | SQLite mode rejection, PG normalization binding order, MSSQL columns() |
| Nova #5 | FAIL_WRONG_LOGIC | 11m24s | 195 | 11 | 475 | 33/48 | 15 | PG binding reuse + SQLite bm25 leaks bindings + MSSQL columns() |
| **Nova #6** | **PASS_LEGITIMATE** | **8m52s** | **222** | **10** | **438** | **48/48** | **0** | — |
| Nova #7 | FAIL_WRONG_LOGIC | 11m5s | 202 | 10 | 391 | 37/48 | 11 | WHERE bool missing AND, MSSQL binding order, PG normalization always appended, SQLite comma spacing |
| Nova #8 | FAIL_TEST_MISMATCH | 12m55s | 273 | 11 | 579 | 40/48 | 8 | PG outer parens (7) + MSSQL columns() (1) — **UNFAIR: PG WHERE format not shown in spec** |

### Pass Rate: 2/8 (25%) ✅
### Fairness Issue: Run #8 FAIL_TEST_MISMATCH — PG WHERE format not explicit in description

### Fix Applied
Added `fullTextSearch compiles to \`to_tsvector(?, column) @@ plainto_tsquery(?, ?)\` in the WHERE clause` to PG section of meta.md, eliminating the outer-parens ambiguity.

---

## Run 6 -- 2 Orion + 10 Nova (2026-04-28, post-reviewer-v3 + env fix)

| Agent | Verdict | Time | Msgs | Files | LOC | Passed | Failed | Primary Failure |
|-------|---------|------|------|-------|-----|--------|--------|-----------------|
| **Orion #1** | **PASS_LEGITIMATE** | **11m13s** | **80** | **12** | **621** | **48/48** | **0** | — |
| **Orion #2** | **PASS_LEGITIMATE** | **10m21s** | **74** | **12** | **585** | **48/48** | **0** | — |
| Nova #1 | FAIL_MISSED_REQUIREMENT | 18m3s | 194 | 9 | 413 | 47/48 | 1 | MSSQL columns() override missing fullTextRank dispatch |
| Nova #2 | FAIL_MISSED_REQUIREMENT | 15m51s | 242 | 11 | 520 | 42/48 | 6 | Mode validation missing for PG/MySQL/MSSQL/SQLite (only CockroachDB validated) |
| Nova #3 | FAIL_REGRESSION | 15m21s | 288 | 11 | 493 | 0/48 base fail | 2 base | SQLite patch overwrote whereILike method |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 12m10s | 143 | 9 | 368 | 47/48 | 1 | MSSQL columns() override missing fullTextRank dispatch |
| **Nova #5** | **PASS_LEGITIMATE** | **15m42s** | **333** | **10** | **352** | **48/48** | **0** | — |
| Nova #6 | FAIL_WRONG_LOGIC | 11m59s | 122 | 10 | 601 | 41/48 | 7 | Oracle undefined columnize_ (2), MSSQL single-col parens (4), MSSQL columns() (1) |
| Nova #7 | FAIL_MISSED_REQUIREMENT | 18m19s | 283 | 10 | 423 | 46/48 | 2 | Oracle label parameterized as ? instead of inlined literal |
| Nova #8 | FAIL_WRONG_LOGIC | 15m50s | 324 | 10 | 481 | 46/48 | 2 | PG mode validation masked by || fallback to plainto_tsquery |
| Nova #9 | FAIL_WRONG_LOGIC | 15m27s | 237 | 10 | 440 | 41/48 | 7 | MSSQL single-col parens (5), PG rank binding order (1), SQLite bm25 bindings (1) |
| Nova #10 | FAIL_MISSED_REQUIREMENT | 14m54s | 225 | 11 | 615 | 33/48 | 15 | fullTextRank conflated with fullTextSearch state (WHERE leak) + Oracle 'as' keyword |

### Pass Rate: 3/12 (25%) ✅
### All failures are FAIR — no unfairness flags

### Run 6 Failure Pattern Analysis

| Pattern | Runs Affected | Notes |
|---------|--------------|-------|
| MSSQL columns() override missing fullTextRank | 4/10 Nova | Agents update base QueryCompiler but miss MSSQL's parallel override |
| MSSQL single-col inner parens `(([col]))` | 3/10 Nova | Agents only add inner parens for multi-col; spec showed `contains((...), ?)` in rank only |
| Mode validation missing for ≥1 dialect | 2/10 Nova | Silent fallback instead of throw |
| Oracle label as binding instead of literal | 1/10 Nova | `label === 1 ? '1' : parameter(label)` instead of always inlining |
| PG mode validation masked by fallback | 1/10 Nova | `|| 'plainto_tsquery'` substitutes valid value before validation |
| fullTextRank/fullTextSearch state conflation | 1/10 Nova | Shared `_single.fullTextSearch` causes WHERE leak |
| SQLite whereILike overwritten by patch | 1/10 Nova | Regression from careless diffing |

### Reviewer v4 Fix (Manish)
Added explicit MSSQL search fragment `contains(([title]), ?)` to meta.md. This directly addresses the 3-run MSSQL inner-parens failure pattern where agents only inferred the parens from the ranking example.

---

## Run 7 -- 2 Orion + 10 Nova (2026-04-28, post-reviewer-v4 + MSSQL search fragment)

| Agent | Verdict | Time | Msgs | Files | LOC | Passed | Failed | Primary Failure |
|-------|---------|------|------|-------|-----|--------|--------|-----------------|
| **Orion #1** | **PASS_LEGITIMATE** | **10m3s** | **82** | **12** | **728** | **48/48** | **0** | -- |
| **Orion #2** | **PASS_LEGITIMATE** | **9m20s** | **91** | **12** | **670** | **48/48** | **0** | -- |
| **Nova #3** | **PASS_LEGITIMATE** | **11m29s** | **188** | **13** | **667** | **48/48** | **0** | -- |
| Nova #4 | FAIL_MISSED_REQUIREMENT | 17m23s | 218 | 11 | 385 | 47/48 | 1 | MSSQL mode validation silent fallback |
| **Nova #5** | **PASS_LEGITIMATE** | **11m34s** | **167** | **11** | **599** | **48/48** | **0** | -- |
| Nova #6 | FAIL_MISSED_REQUIREMENT | 10m48s | 168 | 10 | 439 | 45/48 | 3 | Oracle `as` keyword (2) + PG binding order (1) |
| **Nova #7** | **PASS_LEGITIMATE** | **13m36s** | **259** | **10** | **631** | **48/48** | **0** | -- |
| Nova #8 | FAIL_MISSED_REQUIREMENT | 13m12s | 244 | 11 | 614 | 42/48 | 6 | MSSQL mode (1) + Oracle `as` (2) + SQLite col idx (3) |
| Nova #9 | FAIL_MISSED_REQUIREMENT | 11m25s | 194 | 10 | 564 | 45/48 | 3 | Oracle `as` (2) + MSSQL columns() override (1) |
| **Nova #10** | **PASS_LEGITIMATE** | **12m24s** | **233** | **10** | **599** | **48/48** | **0** | -- |
| Nova #11 | FAIL_MISSED_REQUIREMENT | 12m38s | 211 | 10 | 396 | 46/48 | 2 | Oracle `as` keyword ONLY |
| Nova #12 | FAIL_WRONG_LOGIC | 11m30s | 199 | 11 | 542 | 45/48 | 3 | MSSQL binding order (2) + MSSQL columns() (1) |

### Pass Rate: 6/12 (50%) -- Nova 4/10 (40%), Orion 2/2 (100%)
### All failures are FAIR

### Run 7 Failure Pattern Analysis

| Pattern | Runs Affected | Notes |
|---------|--------------|-------|
| Oracle `as` keyword in SCORE alias | 4/10 Nova | Agents use `as` despite fragment showing none |
| MSSQL columns() override missing fullTextRank | 2/10 Nova | Agents wire base but miss MSSQL override |
| MSSQL mode validation | 2/10 Nova | Silent fallback instead of throw |
| PG binding order (normalization before lang) | 1/10 Nova | JS evaluation order bug |
| SQLite column index parameterized | 1/10 Nova | Bind 0 instead of inline literal |
| MSSQL binding order | 1/10 Nova | Language bound before query |

### Reviewer v5 Changes (Manish)
1. Added Oracle no-AS parenthetical: `(Oracle alias syntax uses no \`as\` keyword)`
2. Removed per-`?` binding sentence to compensate for pass rate increase
