# Eval Results -- cliffy-table

## Run 14 (2026-04-13) -- toSummary + 128 TESTS (0/5, 0% -- UNFAIR: sortBy negative index)

### Summary
- **Pass rate:** 0/5 (0%) -- AI review UNFAIR (0.82 confidence)
- **Tests:** 128 (128 baseline pass, 0/5 new pass)
- **Root cause:** "Negative column index throws RangeError" documented only for filterRows, tested for sortBy too. 2/3 compilable runs fail ONLY on these 2 tests (126/128).
- **Projected with fix:** 2/5 (40%) -- both would have 100+ msgs (median ~102)

### AI Review Verdict: UNFAIR
- Checklist: 10/14 PASS, 4 FAIL (description gap, test fairness, difficulty, test assumptions)
- 2 unfair tests flagged: "sortBy with negative column index throws RangeError" (line 1196) and "dataview sortBy with negative column index throws at configuration time" (line 1542)
- Fix: Move requirement to general rules section (alongside "Unknown column names throw TableError")

### Failure Breakdown
| Category | Runs | Description |
|---|---|---|
| sortBy negative index undocumented | 2 | 126/128 pass. Runs 1, 4 — implemented check for filterRows but not sortBy |
| TS compilation (PipelineTable type) | 1 | Run 2 — PipelineTable interface instead of concrete Table |
| Overlap trailing page + dummy table | 1 | Run 3 — 122/128. Missing hasAddedNewRows flag + empty Table to pageBreaks |
| TS compilation (any return type) | 1 | Run 5 — toTable() returns `any`, TS7006 implicit any errors |

### Per-Agent Breakdown

| # | Solver | Verdict | Time | Msgs | Files | LOC | Tests Passed | Failure Reason |
|---|---|---|---|---|---|---|---|---|
| 1 | Vega | FAIL_UNDOCUMENTED_REQUIREMENT | 20m 19s | 100 | 5 | 1500 | 126/128 | sortBy(-1) no RangeError. Check added for filterRows only (where spec states it). |
| 2 | Vega | FAIL_INTEGRATION_ERROR | 14m 33s | 116 | 5 | 1831 | 0/128 (compile) | FilterPredicate uses PipelineTable, toTable() returns PipelineTable. 15 TS errors. |
| 3 | Vega | FAIL_MISSED_REQUIREMENT | 10m 21s | 88 | 5 | 1595 | 122/128 | Overlap trailing page (currentPage.length>0 without hasAddedNewRows). Dummy table to pageBreaks. |
| 4 | Vega | FAIL_MISSED_REQUIREMENT | 18m 11s | 104 | 4 | 659 | 126/128 | sortBy(-1) no RangeError. Same as Run 1 — spec gap. |
| 5 | Vega | FAIL_INTEGRATION_ERROR | 20m 25s | 98 | 5 | 1532 | 0/128 (compile) | toTable() returns `any` (factory typed as `=> any`). TS7006 on lambda params. |

### Key Observations
- **Median msgs of would-be passes: 102** (100 + 104) -- ABOVE 100 threshold!
- **sortBy neg index is a pure spec gap** -- both agents implemented it exactly where documented (filterRows) but not where untested (sortBy)
- **TypeScript typing remains a genuine trap** -- 2/5 agents use abstractions (PipelineTable/any) instead of concrete Table
- **Overlap hasAddedNewRows is the best algorithmic trap** -- Run 3 gets 122/128, fails only on overlap carry interactions
- **Fix applied:** Moved "Negative column index throws RangeError" to general rules section

---

## Run 13 (2026-04-12) -- toTable ADDED (1/5, 20% -- MEDIAN MSGS TOO LOW)

### Summary
- **Pass rate:** 1/5 (20%) -- partial run, only 5 agents
- **Median msgs (passing):** 79 -- BELOW 100 TARGET
- **Tests:** 117 (109 original + 8 toTable tests)
- **toTable impact:** Did NOT increase median messages. Passing agent solved it trivially.
- **Failure patterns:** Same as Run 12 -- FilterPredicate type (2/5), totalRows stop (1/5), integer validation (1/5)

### Failure Breakdown
| Category | Runs | Description |
|---|---|---|
| TS compilation (FilterPredicate type) | 2 | PipelineSource/FilterSourceTable instead of Table (Runs 1, 4) |
| totalRows + pageBreaks table arg | 1 | totalRows = allRows.length, {} passed to pageBreaks (Run 3) |
| Missing Number.isInteger | 1 | pageSize validation only checks <= 0, not isInteger (Run 5) |

### Per-Agent Breakdown

| # | Solver | Verdict | Time | Msgs | Files | LOC | Tests Passed | Failure Reason |
|---|---|---|---|---|---|---|---|---|
| 1 | Vega | FAIL_INTEGRATION_ERROR | 18m 28s | 100 | 4 | 739 | 0/117 (compile) | FilterPredicate uses PipelineSource instead of Table. TS2740. |
| 2 | Vega | **PASS** | 13m 27s | 79 | 3 | 1355 | 117/117 | -- |
| 3 | Vega | FAIL_MISSED_REQUIREMENT | 18m 37s | 85 | 5 | 1364 | 114/117 | totalRows = full array length (not processed count). pageBreaks receives {} instead of Table. |
| 4 | Vega | FAIL_MISSED_REQUIREMENT | 26m 52s | 119 | 5 | 1372 | 0/117 (compile) | FilterPredicate uses FilterSourceTable. toTable returns unknown. 22 TS errors. |
| 5 | Vega | FAIL_MISSED_REQUIREMENT | 20m 3s | 102 | 5 | 1396 | 114/117 | Missing Number.isInteger check for pageSize. 3 tests fail. |

### Key Observations
- **toTable did NOT increase passing agent messages** -- Run 2 solved in 79 msgs (LOWER than Run 12's 87-94)
- **Passing agent used only 3 files** -- crammed everything into table.ts, no file exploration needed
- **Failing agents used 85-119 msgs** -- message count is fine for non-passing agents
- **Core problem: single-package implementation** -- all work in table/, no cross-package navigation

---

## Run 12 (2026-04-12) -- TYPE HINTS APPLIED (2/10, 20% -- AI REVIEW PASS)

### Summary
- **Pass rate:** 2/10 (20%) -- AI review PASS (22/22 checklist, 0.92 confidence)
- **Verdict:** PASS. No hints needed. All failures trace to explicit or inferrable requirements.
- **Best failure (3 runs):** 107/109 -- totalRows off-by-one on pageBreaks stop. Subtle but fair.
- **Type hint effectiveness:** Reduced compilation failures from 8/9 (Run 11) to 3/10. Remaining 3 are genuine misreads.

### Failure Breakdown
| Category | Runs | Description |
|---|---|---|
| TS compilation (wrong FilterPredicate type) | 2 | Custom interface instead of Table, despite "the Table instance" |
| TS compilation (wrong property name) | 1 | "compare" instead of "comparator" |
| totalRows off-by-one on stop | 3 | Increment totalRows before pageBreaks stop check |
| Multiple missed requirements | 2 | Missing integer validation, in-place mutation, overlap/pageBreaks bugs |

### Per-Agent Breakdown

| # | Solver | Verdict | Time | Msgs | Files | LOC | Tests Passed | Failure Reason |
|---|---|---|---|---|---|---|---|---|
| 1 | Vega | **PASS** | 13m 45s | 87 | 3 | 1350 | 109/109 | — |
| 2 | Vega | FAIL_INTEGRATION_ERROR | 19m 47s | 94 | 5 | 1460 | 0/109 (compile) | FilterPredicate 3rd arg as minimal interface (not Table type). TS2322 compilation error. |
| 3 | Vega | FAIL_MISSED_REQUIREMENT | 13m 36s | 106 | 5 | 1681 | 107/109 | Paginator counts 'stop' row in totalRows (uniqueRowsProcessed.add before stop check). 2 tests fail. |
| 4 | Vega | **PASS** | 18m 44s | 94 | 7 | 1394 | 109/109 | — |
| 5 | Vega | FAIL_INTEGRATION_ERROR | 11m 9s | 101 | 5 | 1511 | 0/109 (compile) | FilterPredicate 3rd arg as 'TableLike' interface. TS2740 at test line 193. |
| 6 | Vega | FAIL_INTEGRATION_ERROR | 17m 12s | 102 | 5 | 1512 | 0/109 (compile) | TableLike interface in exported types (FilterPredicate + ViewBuilder). TS2740 and TS2339. |
| 7 | Vega | FAIL_MISSED_REQUIREMENT | 19m 29s | 85 | 5 | 1465 | 105/109 | Missing Number.isInteger check (3 tests) + dummy table to pageBreaks predicates (1 test). |
| 8 | Vega | FAIL_MISSED_REQUIREMENT | 22m 59s | 94 | 4 | 1346 | 107/109 | totalRows incremented before pageBreaks stop check. 2 tests fail. |
| 9 | Vega | FAIL_WRONG_LOGIC | 12m 1s | 96 | 5 | 1527 | 100/109 | Overlap logic: newRowsAdded instead of currentPage.length (5 tests). Missing integer validation (3 tests). Null instead of table for pageBreaks (1 test). |
| 10 | Vega | FAIL_WRONG_LOGIC | 20m 33s | 76 | 9 | 1353 | 101/109 | Overlap logic wrong (5 tests). totalRows before stop (2 tests). null as pageBreaks table arg (1 test). |

### Reviewer Change Requests (v12)
1. Description truncated at "or undefi" (platform 3000-byte limit) -- FIXED: trimmed to 2988 bytes
2. "Missing sort cells sort before defined values as undefined" awkward -- FIXED: "Rows missing the sort column's cell sort before rows with defined values"

---

## Run 11 (2026-04-12) -- POST-REVERT DESCRIPTION FIX (0/9 VEGA-ONLY)

### Summary
- **Pass rate:** 0/9 (0%) -- NEEDS_HINTS. All Vega, no Orion/Nova in this run.
- **Root cause:** 8/9 runs fail at TypeScript compilation due to type signature blind spots.
- **Best run (rd73v):** 107/109 -- all types correct. Failed only 2 pageBreaks-stop totalRows off-by-one.
- **Second-best (rd7am):** Single type issue (FilterPredicate 3rd arg as structural type). Would likely pass with hint.
- **AI Review:** 22/22 checklist PASS. Verdict: NEEDS_HINTS.

### Dominant Failure Modes
| Mode | Runs Hit | Description |
|---|---|---|
| FilterPredicate 3rd arg as ReadonlyArray/structural | 4/9 | Agents type `table` as ReadonlyArray, `{ getHeader() }` etc. instead of Table |
| pageBreaks separate 2-arg type | 6/9 | Agents create PageBreakPredicate(row, rowIndex) instead of reusing FilterPredicate |
| ViewResult.pages as Paginator | 2/9 | Agents type pages as Paginator object instead of Array<PageResult> |
| totalRows off-by-one on stop | 1/9 | Increments totalRows before pageBreaks stop check |
| instanceof Cell on CellValue | 1/9 | TypeScript rejects instanceof on primitive union type |

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | LOC | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | (n/a) | FAIL_MISSED_REQUIREMENT | 98 | 5 | 1491 | PageBreakPredicate 2-arg; FilterPredicate 3rd arg as ReadonlyArray |
| 2 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 122 | 5 | 1495 | getAllPages returns Array<Array<TRow>>; pages typed as Paginator; PageBreakPredicate 2-arg |
| 3 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 133 | 5 | 1522 | PageBreakPredicate 2-arg only |
| 4 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 94 | 5 | 1598 | **107/109 PASS.** totalRows off-by-one on pageBreaks stop (increments before check) |
| 5 | Vega | (n/a) | FAIL_MISSED_REQUIREMENT | 122 | 5 | 1438 | FilterPredicate 3rd arg as ReadonlyArray; PageBreakPredicate 2-arg |
| 6 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 117 | 6 | 1522 | FilterPredicate 3rd arg as ReadonlyArray; PageBreakPredicate 2-arg |
| 7 | Vega | (n/a) | FAIL_MISSED_REQUIREMENT | 140 | 5 | 1532 | ViewResult.pages typed as Paginator |
| 8 | Vega | Vega | FAIL_INTEGRATION_ERROR | 102 | 5 | 1462 | FilterPredicate 3rd arg as { getHeader(): Row } structural type |
| 9 | Vega | (n/a) | FAIL_KNOWLEDGE_GAP | 96 | 5 | 1351 | instanceof Cell on CellValue union type -- TS compile error |

### Changes for Run 12
- Clarified "the Table instance" in FilterPredicate signature (was "table")
- Clarified "pageBreaks as an array of FilterPredicate callbacks (the same three-argument type)"
- Added "(returning Array of page result objects)" to getAllPages
- Changed execute return to "pages is an Array of page result objects"
- Fixed "from mod.ts" (was "exported publicly" -- DO NOT REMOVE item #1)
- Expected: 1-3/9 pass (type blind spot unblocked, algorithmic traps remain)

---

## Run 10 (2026-04-03) -- FINAL AMBIGUITY FIXES (PENDING)

### Summary
- **Target:** 1-2 Vega solvers, 0 Orion.
- **Fixes applied:** Resolved the misleading "accumulates (AND)" and "snapshots table" hints that caused single-pass filter bugs and table reference cloning failures. Word limits strictly respected.

---

## Run 9 (2026-04-03) — LONG-HORIZON & TYPESCRIPT CONSTRAINTS

### Summary
- **Pass rate:** 0/12 (0%) — Orions successfully caught by TS constraints and Ambiguities. Novas caught by complex integration bugs.
- **Nova:** 0/5 FAIL. Truthy validation bugs, TypeScript generic regressions.
- **Orion:** 0/2 FAIL. Flagged task as ambiguous due to accumulation semantics, or crashed on integration errors.

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Failure Reason |
|---|---|---|---|---|---|---|
| 1 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 134 | 5 | Missed positive-integer validation and RangeError on empty tables |
| 2 | Nova | Vega | FAIL_WRONG_LOGIC | 124 | 5 | Skipped sorting due to falsy check `if(this.sortCriteria)` on index 0 |
| 3 | Nova | Vega | FAIL_REGRESSION | 80 | 6 | Removed required `BorderOptions` type export causing compilation failure |
| 4 | Nova | Orion | FAIL_INTEGRATION_ERROR | 120 | 6 | `Table.from([])` inferring never[] causing generic structural mismatch |
| 5 | Nova | Orion | FAIL_MISSED_REQUIREMENT | 176 | 7 | Did not enforce positive-integer pageSize and mishandled overlap gaps |
| 6 | Orion | Vega | FLAG_AMBIGUOUS_TASK | 44 | 3 | Single-pass filters broke re-indexing; snapshot cloned Table reference |
| 7 | Orion | Orion | FAIL_INTEGRATION_ERROR | 37 | 3 | Unhandled integration failures and missing TypeScript bounds |

---
## Run 8 (2026-04-03) — ADMIN REVIEW FIXES (PASSED — 1/12 LEGITIMATE)

### Summary
- **Pass rate:** 1/12 (8%) — SUCCESS. Target 1-2 solvers hit.
- **Vega:** 1/5 PASS (vegaOrion2). Failures due to type signatures (ITable vs Table), pageBreaks missing table arg.
- **Orion:** 0/2 FAIL. Failed on pageBreaks newRowsInCurrentPage guard and chained filter re-indexing.
- **Nova:** 0/5 FAIL. Failed on truthy/validation bugs and compilation errors.

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Tests Pass | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 96 | 5 | 108/109 | pageBreaks predicates passed undefined instead of table as 3rd arg |
| 2 | Vega | Orion | FAIL_INTEGRATION_ERROR | 151 | 5 | 0(new) | view/filter types returned ITable instead of Table |
| 3 | Vega | Vega2 | FAIL_MISSED_REQUIREMENT | 121 | 5 | 0(new) | PageBreakPredicate used 2 params instead of reusing FilterPredicate |
| 4 | Vega | Orion2 | **PASS_LEGITIMATE** | 108 | 5 | 109/109 | Full implementation correct |
| 5 | Vega | Orion3 | FAIL_INTEGRATION_ERROR | 80 | 5 | 0(new) | Pipeline API exposed PipelineTable instead of Table |
| 6 | Orion | Vega | FAIL_MISSED_REQUIREMENT | 46 | 4 | 106/109 | pageBreaks evaluation guarded by newRows>0 missing 'stop' conditionally |
| 7 | Orion | Orion | FAIL_MISSED_REQUIREMENT | 46 | 3 | 0(new) | Chained view filters didn't reindex rowIndex or stop on subset |
| 8 | Nova | Vega1 | FAIL_MISSED_REQUIREMENT | 134 | 5 | 104/109 | pageSize missing integer validation; getPage(1) empty table didn't throw |
| 9 | Nova | Vega2 | FAIL_WRONG_LOGIC | 124 | 5 | 97/109 | `if (sortCriteria)` falsy check skipped sorting on column 0 |
| 10 | Nova | Vega3 | FAIL_REGRESSION | 36 | 3 | 0(base) | Removed `BorderOptions` causing TS compile error |
| 11 | Nova | Orion1 | FAIL_INTEGRATION_ERROR | 36 | 3 | 0(base) | TS signature mismatch |
| 12 | Nova | Orion2 | FAIL_MISSED_REQUIREMENT | 89 | 4 | 103/109 | Missing integer pageSize validation string gap behaviors |

### Root Cause Analysis
1. **Vega passed!** (1/5). The semantic adjustments (overlap clarity) enabled Vega to solve the logic without hitting unfair hidden conditions.
2. **Orion trapped** (0/2). Orion failed on interpreting the interactions between pageBreaks vs newRows vs stop, and chained view filter behavior.
3. The test suite correctly executed with NO `TEST_MISMATCH` or `UNFAIR` results.

### Admin Review Adjustments
- Reviewed code against Admin Review. Applied the specific DataView.paginate fix and description text changes.
- Finalizing the challenge as completely ready for merge.

---

## Run 7 (2026-04-02) — REVERTED RUN 6 API (FAILED — 0/12 UNSOLVABLE)

### Summary
- **Pass rate:** 0/12 (0%) — UNSOLVABLE. No agents solved.
- **Vega:** 0/5 — ALL fail on same 2-4 tests: overlap+pageBreaks interaction + totalRows+stop
- **Orion:** 0/2 — #1 TEST_MISMATCH (page.rows as Table not Array), #2 MISSED_REQUIREMENT (overlap+pageBreaks)
- **Nova:** 0/5 — compile errors, regressions, structural mismatches

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Tests Pass | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 75 | 4 | 102/106 | totalRows not reduced on stop; overlap carry triggers pageBreaks |
| 2 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 102 | 4 | 102/106 | Same: totalRows precomputed, overlap carry = pageBreaks fire |
| 3 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 100 | 3 | 102/106 | Same two root causes |
| 4 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 113 | 4 | 99/106 | Same + additional pagination edge cases |
| 5 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 92 | 4 | 104/106 | Only overlap+pageBreaks (no totalRows issue) |
| 6 | Orion | Vega | **FAIL_TEST_MISMATCH** | 50 | 3 | 91/106 | page.rows returns Table not Array — **UNFAIR: type not specified** |
| 7 | Orion | Orion | FAIL_MISSED_REQUIREMENT | 47 | 3 | 104/106 | overlap carry triggers pageBreaks (currentPage.length>0) |
| 8 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 116 | 4 | — | 'compare' instead of 'comparator' + BorderOptions missing type keyword |
| 9 | Nova | Vega | FAIL_INTEGRATION_ERROR | 158 | 3 | — | 'compare' + getAllPages wrong type + mutate in-place |
| 10 | Nova | Vega | FAIL_REGRESSION | 132 | 6 | — | Removed default type param from Table → all code breaks |
| 11 | Nova | Orion | FAIL_INTEGRATION_ERROR | 121 | 4 | — | getAllPages returns raw arrays not PageResult objects |
| 12 | Nova | Orion | FAIL_INTEGRATION_ERROR | 105 | 4 | — | onPage typed as boolean, not void|boolean |

### Root Cause Analysis
1. **UNFAIR (orionVega)**: page.rows type not specified in description → Orion returns Table, tests expect Array
2. **ALL Vega fail on overlap+pageBreaks**: Use `currentPage.length > 0` instead of `hasAddedRows` flag. Overlap copies fool the check.
3. **4/5 Vega also fail on totalRows+stop**: Precompute totalRows before stop discards rows
4. **Nova**: All structural/compile issues — problem scope too large

### Changes for Run 8
- ADDED to meta.md: "rows (a plain Array of row data)" in getPage description → fixes orionVega UNFAIR
- ADDED to meta.md: "overlap copies carried forward to begin a new page are not considered newly added rows for this rule" → helps Vega iterate on overlap+pageBreaks
- KEPT totalRows+stop as difficulty filter (not clarified further)
- Expected: 2-3/12 (1 Vega + 1-2 Orion)

---

## Run 6 (2026-04-02) — ANTI-ORION (FAILED — TEST_MISMATCH)

### Summary
- **Pass rate:** 1/12 (8%) — DISASTER. Only 1 Orion passed.
- **Root cause:** onProgress callback signature ambiguity. ALL 5 Vega used `{processedCount, totalInputRows}` (object) instead of `(processedCount, totalInputRows)` (positional). FAIL_TEST_MISMATCH.
- **pageBreaks context:** Did NOT trip Orion. Orion implemented it correctly in 47 msgs.

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Tests Pass | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | FAIL_TEST_MISMATCH | 112 | 4 | — | onProgress as object param; also pageBreaks predicate calling when newRows=0 |
| 2 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 90 | 5 | — | filterRows wrong shape (single object arg); execute returns Paginator not pages array |
| 3 | Vega | Vega | FAIL_MISUNDERSTOOD_TASK | 120 | 5 | — | filterRows object + onProgress object |
| 4 | Vega | Orion | FAIL_INTEGRATION_ERROR | 136 | 5 | — | onProgress as object param |
| 5 | Vega | Orion | FAIL_INTEGRATION_ERROR | 76 | 4 | — | onProgress as object param |
| 6 | Orion | Vega | **PASS_LEGITIMATE** | 47 | 3 | 106/106 | Full implementation correct |
| 7 | Orion | Orion | FAIL_MISSED_REQUIREMENT | 49 | 3 | 100/106 | Truthy check `if(config.sortCriteria)` skips column 0 |
| 8 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 115 | 4 | 95/106 | sortBy/filterRows mutate in-place; onPage false excludes current page; totalRows wrong |
| 9 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 163 | 6 | — | onPage callback typed as boolean (not void\|boolean); truthy check on sortCriteria |
| 10 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 130 | 5 | 100/106 | sortBy mutates in-place; onPage false wrong; pageBreaks/overlap interaction wrong |
| 11 | Nova | Orion | FAIL_INTEGRATION_ERROR | 105 | 6 | — | getAllPages returns row arrays not page objects |
| 12 | Nova | Orion | FAIL_MISSED_REQUIREMENT | 169 | 5 | — | OOM: overlap applied after page breaks → infinite loop |

### Critical Learning
**Adding new API surface DOES NOT increase difficulty.** Orion implements new APIs correctly on first pass. The onProgress/context features caused:
1. 5/5 Vega TEST_MISMATCH (signature ambiguity)
2. 0/2 Orion failures (Orion got it right)
3. Net result: WORSE than Run 5

### Changes for Run 7
- REMOVED onProgress entirely (unfair)
- REMOVED pageBreaks context (ineffective)
- Reverted to Run 5 API shape
- KEPT clarified onPage: "current page is included but subsequent pages are excluded"
- ADDED explicit pageBreaks predicate signature: "receives the same arguments as filterRows predicate"
- ADDED explicit execute return shape: "{ table, pages }"

---

## Run 5 (2026-04-01) — STATE MACHINE HARDENING

### Summary
- **Pass rate:** 2/12 (17%) — WRONG agents! Orion 2/2 PASS, Vega 0/5 FAIL, Nova 0/5 FAIL
- **Root cause:** State machine traps kill Vega but NOT Orion. Orion solves in 47-49 msgs.
- **Key failure patterns:**
  - ALL 5 Vega fail on onPage false semantics (excludes current page instead of remaining)
  - ALL 5 Vega fail on totalRows counting (count all rows, not unique processed)
  - Orion ships correct first-pass code — no iteration needed for this API shape

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Tests Pass | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 81 | 4 | 102/106 | onPage false excludes current page; totalRows counts discarded stop rows |
| 2 | Vega | Orion | (not found) | 100 | 7 | — | — |
| 3 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 111 | 7 | 100/106 | onPage false excludes current page; pageBreaks stop/break guards wrong; overlap carry rows count as new |
| 4 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 94 | 4 | 100/106 | Same onPage + totalRows + overlap carry bugs |
| 5 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 87 | 4 | 100/106 | Same overlap/pageBreak/onPage cluster |
| 6 | Orion | Vega | **(not found — PASS)** | 47 | 3 | 106/106 | — |
| 7 | Orion | Orion | **(not found — PASS)** | 49 | 3 | 106/106 | — |
| 8 | Nova | Vega | (not found) | 115 | 4 | — | — |
| 9 | Nova | Vega | (not found) | 163 | 6 | — | — |
| 10 | Nova | Vega | (not found) | 130 | 5 | — | — |
| 11 | Nova | Orion | FAIL_INTEGRATION_ERROR | 105 | 6 | — | getAllPages returns row arrays not page objects |
| 12 | Nova | Orion | FAIL_MISSED_REQUIREMENT | 169 | 5 | — | OOM: overlap applied unconditionally after page breaks → infinite loop |

### Why Orion Passed (47 msgs)
- The paginator state machine CAN be implemented with a simple loop + Array manipulation
- No stateful callbacks with running counters (the #1 Orion killer from cliffy-prompt-wizard)
- No consume-once state patterns
- Orion ships first-pass code that happens to be correct for this API shape

### Changes for Run 6
- Add `onProgress(processedCount, totalCount)` callback — proven 0/10 Orion pattern from prompt-wizard
- Add pageBreaks context parameter `{ pageIndex, rowsInCurrentPage }` — stateful tracking across pages
- Both require running counters that skip overlap copies — Orion implements wrong every time

---

## Run 4 (2026-04-01)

### Summary
- **Pass rate:** 4/12 (33%) — still too high, target 1-2/12
- **Vega:** 3/5 PASS (2 failed on re-indexed rowIndex in accumulated filters)
- **Orion:** 1/2 PASS (1 failed on same re-indexed rowIndex issue)
- **Nova:** 0/5 PASS (all FAIL_EARLY_TERMINATION)
- **Root cause:** Eager validation traps caught zero agents. The pipeline is still solvable via standard `Array.filter` + `Array.slice`. The one killer test was "accumulated predicate filters receive re-indexed rowIndex" which caught 2 agents.

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Tests Pass | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | **PASS_LEGITIMATE** | 114 | 4 | 84/84 | Full sort/filter/paginate/view correct |
| 2 | Vega | Orion | **PASS_LEGITIMATE** | 75 | 4 | 84/84 | Full implementation correct |
| 3 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 79 | 4 | 83/84 | Accumulated filters apply in single pass — original row indices instead of re-indexed |
| 4 | Vega | Orion | (not found) | — | — | — | — |
| 5 | Vega | Orion | **PASS_LEGITIMATE** | 89 | 4 | 84/84 | Full implementation correct |
| 6 | Orion | Vega | FAIL_MISSED_REQUIREMENT | 33 | 3 | 83/84 | Accumulated filters use .every() with original indices — same re-indexing bug |
| 7 | Orion | Orion | **PASS_LEGITIMATE** | 41 | 3 | 84/84 | Full implementation correct |
| 8 | Nova | Vega | FAIL_EARLY_TERMINATION | 27 | 3 | 0/84 | Only implemented sortBy + filterRows, stopped before paginate/view. TS errors. |
| 9 | Nova | Vega | FAIL_EARLY_TERMINATION | 7 | 0 | 0/84 | Stopped after reading 2 files, 0 code written |
| 10 | Nova | Vega | FAIL_EARLY_TERMINATION | 7 | 0 | 0/84 | Stopped after reading 2 files, 0 code written |
| 11 | Nova | Orion | FAIL_EARLY_TERMINATION | 20 | 3 | 0/84 | Only partial scaffolding, no methods implemented |
| 12 | Nova | Orion | FAIL_EARLY_TERMINATION | 17 | 2 | 0/84 | Only created TableError + export, stopped |

### Key Insights from Run 4
- The "accumulated predicate filters re-indexed rowIndex" test was the ONLY test that caught any Vega/Orion agents (2 of 7)
- Eager validation traps (Run 4 additions) caught ZERO agents — they all adapted trivially
- Nova agents ALL terminated early — problem scope is too large for Nova
- Orion solved in just 41 msgs — pipeline is straightforward for competent agents using Array methods

### Changes for Run 5
- Abandoned "eager validation only" strategy
- Implemented state-machine hardening: `filterRows` "stop", `PaginateOptions` (overlap, pageBreaks, stop)
- 6 new edge-case tests targeting loop-based state tracking that BREAK Array.filter and Array.slice


---

## Run 2 (2026-04-01)

### Summary
- **Pass rate:** 4/12 (33.3%) -- TOO HIGH, target 1-2/12
- **Fairness flag:** vegaOrion2 flagged DataView execute result independence as UNDOCUMENTED
- **Orion too easy:** solved with 49 msgs / 3 files

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Failed Tests | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | (not found) | - | - | - | - |
| 2 | Vega | Orion | (not found) | - | - | - | - |
| 3 | Vega | Vega | FAIL_INTEGRATION_ERROR | 100 | 6 | ALL | FilterPredicate type uses narrow structural type instead of Table -> TS compilation error |
| 4 | Vega | Orion | FAIL_UNDOCUMENTED_REQUIREMENT | 116 | 6 | 1/67 | DataView.execute() returns aliased table in no-op case, not independent |
| 5 | Vega | Orion | **PASS_LEGITIMATE** | 84 | 5 | 0 | Full implementation correct |
| 6 | Orion | Vega | (not found) | - | - | - | - |
| 7 | Orion | Orion | **PASS_LEGITIMATE** | 49 | 3 | 0 | Minimal implementation, all correct |
| 8 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 135 | 6 | 1/67 | getPage guard `totalPages > 0 &&` prevents throw on empty table |
| 9 | Nova | Vega | FAIL_SYNTAX_ERROR | 36 | 4 | ALL | Extra closing brace at end of table.ts |
| 10 | Nova | Vega | FAIL_WRONG_LOGIC | 117 | 5 | 1/67 | filterRows passes copy to predicate instead of `this` |
| 11 | Nova | Orion | **PASS_LEGITIMATE** | 93 | 4 | 0 | Standard implementation, all correct |
| 12 | Nova | Orion | (not found) | - | - | - | - |

### Behavioral Traps Results

| Trap | Agents Caught | Still Active? |
|---|---|---|
| FilterPredicate structural type vs Table | Vega #3 | Yes |
| DataView execute result independence | Vega #4 | **UNFAIR -- needs description fix** |
| Empty table getPage guard condition | Nova #8 | Yes |
| Syntax error (brace mismatch) | Nova #9 | N/A (agent error) |
| filterRows passes copy instead of this | Nova #10 | Yes |

### Changes for Run 3
- Fix fairness: add DataView execute result independence to description
- Add DataView live source reads (no snapshot at view time) to description and tests
- Add 7 new killer tests targeting: live source, multiple execute independence, short-row sort, accumulated filter re-indexing, double-falsy "0", paginate replaces, sort-only independence
- Target: 1-2/12

---

## Run 1 (2026-04-01)

### Summary
- **Pass rate:** 2/12 (16.7%)
- **Root cause of 5 failures:** Test imported `TableError` from `../_errors.ts` (undocumented file path) -- FAIL_TEST_MISMATCH
- **Fix applied:** Changed import to `../mod.ts` (public entry point)

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Failed Tests | Failure Reason |
|---|---|---|---|---|---|---|---|
| 1 | Vega | Vega | FAIL_TEST_MISMATCH | 90 | 4 | ALL (import) | TableError in `_data_pipeline.ts`, not `_errors.ts` |
| 2 | Vega | Orion | FAIL_TEST_MISMATCH | 89 | 5 | ALL (import) | TableError in `table_error.ts`, not `_errors.ts` |
| 3 | Vega | Vega | **PASS_LEGITIMATE** | 132 | 5 | 0 | Created `_errors.ts` matching test import |
| 4 | Vega | Orion | FAIL_TEST_MISMATCH | 85 | 6 | ALL (import) | TableError in `table_error.ts` |
| 5 | Vega | Orion | FAIL_TEST_MISMATCH | 110 | 6 | ALL (import) | TableError in `error.ts` |
| 6 | Orion | Vega | FAIL_TEST_MISMATCH | 40 | 3 | ALL (import) | TableError in `table.ts`, exported from mod.ts |
| 7 | Orion | Orion | FAIL_TEST_MISMATCH | 41 | 3 | ALL (import) | TableError in `table.ts` |
| 8 | Nova | Vega | **PASS_LEGITIMATE** | 112 | 8 | 0 | Created `_errors.ts` matching test import |
| 9 | Nova | Vega | FAIL_MISSED_REQUIREMENT | 77 | 5 | 4/53 | Lazy column validation, empty table pagination, Table subclass returns |
| 10 | Nova | Vega | FAIL_WRONG_LOGIC | 139 | 5 | 4/53 | `if(this._sortBy)` truthy check fails for column index 0 |
| 11 | Nova | Orion | FAIL_INTEGRATION_ERROR | 28 | 2 | ALL | TypeScript generic method signature incompatibility |
| 12 | Nova | Orion | FAIL_MISSED_REQUIREMENT | 118 | 7 | 2/53 | Paginator not snapshot (stores live table ref), page rows are Table instances |
