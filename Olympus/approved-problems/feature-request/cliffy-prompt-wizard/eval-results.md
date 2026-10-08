# cliffy-prompt-wizard Evaluation Results

## Run 5 — Attempt 9 (reviewer fixes, 49 tests)

**Overall: 3/12 solved (25%) — ALL CRITERIA MET ✓**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_WRONG_LOGIC | 131 | 4 | — | 38/49 before hang: _back w/o back:true → infinite retry loop (getInjectedValue keeps returning '_back') |
| 2 | Vega | Orion | **PASS** | 90 | 4 | — | — |
| 3 | Vega | Vega | **PASS** | 163 | 4 | — | — |
| 4 | Vega | Orion | FAIL_MISSED_REQ | 127 | 4 | — | _confirm state persists across iterations → infinite confirm-edit loop |
| 5 | Vega | Orion | **PASS** | 144 | 4 | — | — |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 44 | 4 | — | _cancel through prompt pipeline (Number can't parse) + confirm re-runs all subsequent prompts |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 41 | 4 | — | onProgress(executed, executed) instead of (current, total) + confirm loop |
| 8 | Nova | Vega | FAIL_MISSED_REQ | 26 | 2 | — | Bypass type conversion (strings not converted) + OOM from recursive crossValidate |
| 9 | Nova | Vega | FAIL_KNOWLEDGE_GAP | 19 | 2 | — | TS intersection type (&) collapses message/validate/transform to never → compile fail |
| 10 | Nova | Vega | FAIL_WRONG_LOGIC | 66 | 2 | — | Always overrides transform (bypasses Number/Confirm conversion) + section skip doesn't propagate |
| 11 | Nova | Orion | FAIL_MISSED_REQ | 71 | 2 | — | Bypass type conversion → hang in section+depends flow |
| 12 | Nova | Orion | FAIL_INTEGRATION | 65 | 4 | — | WizardCancelError\<T\> requires generic type arg → TS2314 compile fail |

### Per-Agent Summary
| Agent | Runs | Working | Solved | Rate | Msg Range |
|-------|------|---------|--------|------|-----------|
| Vega | 5 | 5 | 2 | 40% | 90-163 |
| Orion | 2 | 2 | 1 | 50% | 41-44 |
| Nova | 5 | 5 | 0 | 0% | 19-71 |

### Submission Criteria
| Criteria | Status |
|----------|--------|
| Enough working runs (≥10/12) | ✓ 12/12 |
| Fair task (no unfair flags) | ✓ No fairness issues |
| Solvable (≥1 solve) | ✓ 3/12 |
| Hard (≤3 solves, ≤1 Nova) | ✓ 3/12, 0 Nova |
| Long-horizon (median ≥3 files, ≥100 msgs, ≥400 LOC) | ✓ 4 files, 144 msgs, 1668 LOC |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| Type conversion bypass | 4 | #8, #10, #11 (Nova), #10 transform override |
| Confirm infinite loop | 3 | #4 (Vega), #6, #7 (Orion) |
| _back w/o back:true → infinite loop | 1 | #1 (Vega) |
| WizardCancelError generic type | 1 | #12 (Nova) |
| TS intersection type compile fail | 1 | #9 (Nova) |
| _cancel through prompt pipeline | 1 | #6 (Orion) |
| Progress total wrong | 1 | #7 (Orion) |

### Cross-Run Comparison (Run 4 → Run 5)
- Vega: 3/5 → 2/5 (one fewer solve, but different agents — still healthy)
- Orion: 0/2 → 1/2 (first Orion solve ever!)
- Nova: 0/3 working → 0/5 (all working now, still 0% solve)
- Fairness: no flags (same as Run 4)
- Confirm loop remains persistent Orion/Vega failure mode
- Type conversion bypass remains dominant Nova failure mode

---

## Run 4 — Attempt 8 (re-eval, 49 tests)

**Overall: 3/10 solved (30%) — PASSED ALL CRITERIA ✓✓ (2nd consecutive pass)**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_WRONG_LOGIC | 133 | 4 | — | (no eval details provided) |
| 2 | Vega | Orion | FAIL_MISSED_REQ | 111 | 4 | — | _back injected w/o back enabled → wizard hangs (stalls waiting for input) |
| 3 | Vega | Vega | **PASS** | 100 | 4 | — | — |
| 4 | Vega | Orion | **PASS** | 146 | 5 | — | — |
| 5 | Vega | Orion | **PASS** | 91 | 4 | — | — |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 53 | 4 | — | 48/49: progress total=current (1/1,2/2,3/3 instead of 1/3,2/3,3/3) |
| 7 | Orion | Orion | FAIL_INTEGRATION | 49 | 4 | — | WizardCancelError\<TResult\> requires generic → TS2314 compile fail |
| 8 | Nova | Vega | FAIL_KNOWLEDGE_GAP | 24 | 2 | — | TS compile fail: `public name`/`public message` in Error subclass (TS4115) |
| 9 | Nova | Vega | FAIL_WRONG_LOGIC | 71 | 3 | — | 37/49: unconditional _back check in executePrompt → infinite loop |
| 10 | Nova | Vega | FAIL_EARLY_TERM | 9 | 0 | — | Read 3 files, stopped, 0 code written |
| 11 | Nova | Orion | FAIL_EARLY_TERM | 0 | 0 | — | No agent steps at all, 0-byte solution |
| 12 | Nova | Orion | FAIL_MISSED_REQ | 51 | 3 | — | _retry not consumed on back revisit → infinite back loop |

### Per-Agent Summary
| Agent | Runs | Working | Solved | Rate | Msg Range |
|-------|------|---------|--------|------|-----------|
| Vega | 5 | 5 | 3 | 60% | 91-146 |
| Orion | 2 | 2 | 0 | 0% | 49-53 |
| Nova | 5 | 3 | 0 | 0% | 24-71 |

### Submission Criteria
| Criteria | Status |
|----------|--------|
| Enough working runs (≥10/12) | ✓ 10/12 (2 early term excluded) |
| Fair task (no unfair flags) | ✓ |
| Solvable (≥1 solve) | ✓ 3/10 |
| Hard (≤3 solves, ≤1 Nova) | ✓ 3/10, 0 Nova |
| Long-horizon (median ≥3 files, ≥100 msgs, ≥400 LOC) | ✓ 4 files, 100 msgs, 1403 LOC |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| _back handling w/o back enabled | 2 | #2 (Vega), #9 (Nova) |
| Progress current/total same value | 1 | #6 (Orion) |
| WizardCancelError generic type | 1 | #7 (Orion) |
| TS Error subclass property conflict | 1 | #8 (Nova) |
| _retry not consumed on back revisit | 1 | #12 (Nova) |
| Early termination | 2 | #10, #11 (Nova) |
| Unknown wrong logic | 1 | #1 (Vega, no details) |

### Cross-Run Comparison (Run 3 → Run 4)
- Vega: 3/5 → 3/5 (stable 60%)
- Orion: 0/2 → 0/2 (consistent failure patterns: progress + type issues)
- Nova: 0/5 → 0/3 working (2 early terminations added, still 0% solve)
- Same 3 Vega solves, same failure modes persist across runs
- **Problem is stable and ready for approval**

---

## Run 3 — Attempt 7 (goto→jump explicit + 2 harder tests, 49 tests)

**Overall: 3/12 solved (25%) — PASSED ALL CRITERIA ✓**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_WRONG_LOGIC | 96 | 4 | 1242 | 1/49: progress skip fires extra final onProgress call (3 vs 2) |
| 2 | Vega | Orion | **PASS** | 107 | 4 | 1215 | — |
| 3 | Vega | Vega | FAIL_WRONG_LOGIC | 90 | 4 | 975 | getInjectedValue no fallback → hang on back nav (33/49 before hang) |
| 4 | Vega | Orion | **PASS** | 103 | 4 | 1257 | — |
| 5 | Vega | Orion | **PASS** | 116 | 4 | 1574 | — |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 49 | 4 | 923 | _confirm infinite loop + progress total wrong |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 27 | 4 | 987 | back nav hang + progress total mismatch |
| 8 | Nova | Vega | FAIL_WRONG_LOGIC | 59 | 3 | 610 | back nav retry never advances → infinite loop |
| 9 | Nova | Vega | FAIL_WRONG_LOGIC | 89 | 3 | 782 | identity transform overrides type conversion → OOM |
| 10 | Nova | Vega | FAIL_WRONG_LOGIC | 54 | 2 | 692 | back nav breadcrumb pop prevents retry detection → hang |
| 11 | Nova | Orion | FAIL_MISSED_REQ | 75 | 3 | 644 | injection type conversion bypass → infinite crossValidate |
| 12 | Nova | Orion | FAIL_MISSED_REQ | 92 | 3 | 566 | injection type conversion bypass → infinite crossValidate |

### Per-Agent Summary
| Agent | Runs | Solved | Rate | Msg Range |
|-------|------|--------|------|-----------|
| Vega | 5 | 3 | 60% | 90-116 |
| Orion | 2 | 0 | 0% | 27-49 |
| Nova | 5 | 0 | 0% | 54-92 |

### Submission Criteria
| Criteria | Status |
|----------|--------|
| Enough working runs (≥10/12) | ✓ 12/12 |
| Fair task (no unfair flags) | ✓ |
| Solvable (≥1 solve) | ✓ 3/12 |
| Hard (≤3 solves, ≤1 Nova) | ✓ 3/12, 0 Nova |
| Long-horizon (median ≥3 files, ≥100 msgs, ≥400 LOC) | ✓ 4 files, 107 msgs, 1257 LOC |

---

## Run 2 — Attempt 6 (fairness fixes + 2 new tests, 47 tests)

**Overall: 0/12 solved (0%) — UNSOLVABLE**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_MISSED_REQ | 90 | 4 | 1237 | 1/47: goto doesn't emit 'jump' in onNavigate |
| 2 | Vega | Orion | FAIL_MISSED_REQ | 121 | 4 | 1418 | 1: goto doesn't emit 'jump' in onNavigate |
| 3 | Vega | Vega | FAIL_MISSED_REQ | 108 | 4 | 1290 | 2/47: repeat type conversion + goto 'jump' |
| 4 | Vega | Orion | FAIL_MISSED_REQ | 133 | 5 | 1404 | 1: goto doesn't emit 'jump' in onNavigate |
| 5 | Vega | Orion | FAIL_MISSED_REQ | 102 | 4 | 1166 | 1: goto doesn't emit 'jump' in onNavigate |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 43 | 4 | 1088 | back nav _retry hang + progress total wrong |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 49 | 4 | 1022 | progress reporting + confirm-decline restart |
| 8 | Nova | Vega | FAIL_WRONG_LOGIC | 48 | 4 | 682 | repeat injection visitCount bug → hang (9/47) |
| 9 | Nova | Vega | FAIL_MISSED_REQ | 92 | 4 | 784 | injection type conversion bypass → OOM |
| 10 | Nova | Vega | FAIL_WRONG_LOGIC | 63 | 2 | 540 | retry counter bug → hang on 2nd prompt |
| 11 | Nova | Orion | FAIL_MISSED_REQ | 45 | 3 | 643 | repeat/injected value handling + timeout |
| 12 | Nova | Orion | FAIL_MISSED_REQ | 96 | 5 | 603 | injection type conversion → OOM |

### Per-Agent Summary
| Agent | Runs | Solved | Rate | Msg Range |
|-------|------|--------|------|-----------|
| Vega | 5 | 0 | 0% | 90-133 |
| Orion | 2 | 0 | 0% | 43-49 |
| Nova | 5 | 0 | 0% | 45-96 |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| goto → jump direction not emitted | 5 | #1,#2,#3,#4,#5 (ALL Vega) |
| Injection type conversion bypass | 3 | #9,#11,#12 (Nova) |
| Retry counter/visitCount bugs | 2 | #8,#10 (Nova, WRONG_LOGIC) |
| Back nav _retry + progress total | 2 | #6,#7 (Orion) |
| Repeat type conversion | 1 | #3 (Vega, overlap w/ goto) |

---

## Run 1 — Attempt 5 (back nav + onNavigate + edge cases, 46 tests)

**Overall: 0/10 solved (0%) — UNSOLVABLE**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_WRONG_LOGIC | 104 | 4 | — | 2/46: repeat bypasses type conversion (Number returns strings), goto doesn't emit 'jump' direction |
| 2 | Vega | Orion | FAIL_MISSED_REQ | 119 | 4 | 1638 | 1: onNavigate not called with 'jump' for goto |
| 3 | Vega | Vega | FAIL_MISSED_REQ | 86 | 3 | — | 1/46: onNavigate not called with 'jump' for goto |
| 4 | Vega | Orion | FAIL_MISSED_REQ | 102 | 3 | 1142 | injection bypasses type coercion → hang in crossValidate |
| 5 | Vega | Orion | FAIL_INTEGRATION | 112 | 4 | — | onProgress as {current,total} object instead of (current,total) positional |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 45 | 4 | 801 | _confirm:false never consumed → infinite confirm loop |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 36 | 4 | 1029 | progress total wrong (executed,executed), back-nav hang |
| 8 | Nova | Vega | FAIL_TEST_MISMATCH | 54 | 3 | 683 | onConfirmRender signature: () => void vs (values) => void |
| 9 | Nova | Vega | FAIL_WRONG_LOGIC | 39 | 2 | — | injection bypasses type coercion → type mismatches + hang |
| 10 | Nova | Orion | FAIL_MISSED_REQ | 110 | 3 | 703 | injection bypasses type coercion → OOM |
| 11 | Nova | Vega | still running | — | — | — | — |
| 12 | Nova | Orion | still running | — | — | — | — |

### Per-Agent Summary
| Agent | Runs | Solved | Rate | Msg Range |
|-------|------|--------|------|-----------|
| Vega | 5 | 0 | 0% | 86-119 |
| Orion | 2 | 0 | 0% | 36-45 |
| Nova | 3 | 0 | 0% | 39-110 |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| goto → jump direction not connected | 3 | #1, #2, #3 |
| Injection bypasses type coercion | 4 | #1, #4, #9, #10 |
| onConfirmRender param not specified | 1 | #8 (TEST_MISMATCH = unfair) |
| onProgress signature ambiguous | 1 | #5 (INTEGRATION_ERROR) |
| _confirm not consumed | 1 | #6 |
| Progress total wrong | 1 | #7 |

### Required Fixes (description gaps)
1. **onConfirmRender receives accumulated values** — FAIL_TEST_MISMATCH is problem-side
2. **goto triggers jump navigation direction** — 3 agents missed this connection
3. **Injected values pass through prompt type conversion** — 4 agents bypassed prompt system
4. **onProgress(current, total) as positional params** — 1 agent used object form
5. **_confirm consumed after first use** — 1 agent infinite looped
