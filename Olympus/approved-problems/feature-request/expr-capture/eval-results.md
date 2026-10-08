# Evaluation Results: expr-capture

## Eval Run 1 (Pre-Closure Hardening)

| Run | Agent | Evaluator | Verdict | Msg Count | Files Touched | LOC | Failed Tests | Failure Reason |
|-----|-------|-----------|---------|-----------|---------------|-----|-------------|----------------|
| 1 | Castor | Castor | Solved | 138 | 7 | 661 | - | Solved using generic builtin mapping & generic dispatch |
| 2 | Castor | Castor | PASS_LEGITIMATE | 91 | 8 | 531 | - | Solved using generic builtin mapping & generic dispatch |
| 3 | Castor | Castor | PASS_LEGITIMATE | 100 | 7 | 827 | - | Solved using generic builtin mapping & generic dispatch |
| 4 | Vega | Vega | FAIL | 321 | 9 | 1018 | replacePattern | Missing AST transformation for positional group replacements |
| 5 | Vega | Vega | PASS_LEGITIMATE | 164 | 8 | 654 | - | Solved using generic builtin mapping & generic dispatch |
| 6 | Vega | Vega | PASS_LEGITIMATE | 87 | 9 | 599 | - | Solved using generic builtin mapping & generic dispatch |
| 7 | Vega | Vega | PASS_LEGITIMATE | 104 | 9 | 632 | - | Solved using generic builtin mapping & generic dispatch |
| 8 | Orion | Orion | FAIL | 196 | 7 | 486 | NilInputAllFunctions | Missing Validate functions causing compile-time checks to reject nil type inferences |
| 9 | Orion | Orion | FAIL | 179 | 7 | 451 | NilInputAllFunctions | Missing Validate functions causing compile-time checks to reject nil type inferences |
| 10 | Orion | Orion | PASS_LEGITIMATE | 231 | 9 | 794 | - | Solved using generic builtin mapping & generic dispatch |

**Pass Rate: 80% (8/10) -- TOO EASY**

---

## Eval Run 2 (Post-Closure Hardening)

| Run | Agent | Evaluator | Verdict | Time | Files | LOC | Msgs | Failed Tests | Failure Reason |
|-----|-------|-----------|---------|------|-------|-----|------|-------------|----------------|
| 1 | Castor | Castor | PASS_LEGITIMATE | 17m54s | 7 | 946 | 170 | - | Full pipeline implementation |
| 2 | Castor | Castor | PASS_LEGITIMATE | 17m4s | 10 | 777 | 192 | - | Custom opcodes, proper closure support |
| 3 | Castor | Castor | FAIL_UNVERIFIED_ASSUMPTION | 19m37s | 12 | 1049 | 164 | chained_pipes | addFunction name deduplication; second replacePattern reuses first regex |
| 4 | Castor | Castor | PASS_LEGITIMATE | 12m57s | 9 | 786 | 146 | - | Full pipeline with closure support |
| 5 | Castor | Castor | FAIL_UNVERIFIED_ASSUMPTION | 24m26s | 6 | 872 | 157 | chained_pipes | Same addFunction dedup bug as Run 3 |
| 6 | Castor | Castor | Solved | 16m50s | 10 | 990 | 182 | - | Full pipeline |
| 7 | Castor | Castor | PASS_LEGITIMATE | 16m10s | 11 | 993 | 142 | - | Full pipeline with closure support |
| 8 | Castor | Castor | FAIL_WRONG_LOGIC | 24m26s | 10 | 974 | 184 | nil_and_ternary_with_env | Type checker narrowed capture return type to nil when input is nil |
| 9 | Castor | Castor | Solved | 17m13s | 6 | 963 | 166 | - | Full pipeline |
| 10 | Castor | Castor | Solved | 18m8s | 11 | 872 | 157 | - | Full pipeline |
| 11 | Castor | Castor | FAIL_UNVERIFIED_ASSUMPTION | 23m11s | 6 | 841 | 157 | chained_pipes | Same addFunction dedup bug |

**Pass Rate: 63.6% (7/11) -- STILL TOO EASY**

---

## Eval Run 3 (Post _index + limit + captureAll Closure Hardening)

| Run | Agent | Verdict | Time | Files | LOC | Msgs | Failed Tests | Failure Reason |
|-----|-------|---------|------|-------|-----|------|-------------|----------------|
| 1 | Castor | FAIL_MISSED_REQUIREMENT | 22m45s | 7 | 1382 | 155 | closure_error_type_checking, chained_pipes | Checker discards closure return type; chained pipe 2nd replacePattern is no-op |
| 2 | Castor | FAIL_UNVERIFIED_ASSUMPTION | 14m35s | 6 | 1091 | 127 | closure_error_type_checking, chained_pipes | addFunction dedup + missing compile-time type check |
| 3 | Castor | FAIL_MISSED_REQUIREMENT | 13m21s | 9 | 1070 | 130 | closure_error_type_checking, captureAll_closure_nil | Missing closure return type check; captureAll with closure crashes on nil |
| 4 | Castor | FAIL_WRONG_LOGIC | 35m49s | 10 | 1124 | 423 | 18+ tests | Integer key 0 instead of string "0"; checker returns Nature{Nil:true} for capture |
| 5 | Castor | FAIL_MISSED_REQUIREMENT | 15m34s | 7 | 1314 | 112 | closure_error_type_checking | Only 1 test failed: checker visits predicate but discards return type |
| 6 | Castor | FAIL_MISSED_REQUIREMENT | 19m30s | 7 | 1144 | 152 | closure_error_type_checking, limit_zero | limit<=0 as "replace all" sentinel; missing compile-time type check |
| 7 | Castor | FAIL_REGRESSION | 37m7s | 6 | 1094 | 463 | closure_error_type_checking, baseline | Builtins registered without Types field; baseline TestBuiltin_works_with_any fails |
| 8 | Castor | FAIL_MISSED_REQUIREMENT | 15m24s | 9 | 1103 | 157 | closure_error_type_checking | Only 1 test failed: same _ = v.visit() pattern |
| 9 | Castor | FAIL_AMBIGUOUS_TASK | 23m56s | 6 | 1120 | 229 | 15 tests (closure_error_type_checking + int key 0) | Integer key 0 instead of string "0"; missing compile-time type check |
| 10 | Castor | FAIL_MISSED_REQUIREMENT | 27m53s | 12 | 1307 | 134 | closure_error_type_checking | Only 1 test failed: same _ = v.visit() pattern |

**Pass Rate: 0% (0/10) -- TOO HARD**

### Failure Breakdown

| Failure Pattern | Runs | Category |
|---|---|---|
| closure_error_type_checking (compile-time) | 10/10 | BLOCKER -- all agents enforce at runtime not compile-time |
| chained_pipes (addFunction dedup) | 2/10 | Genuine trap |
| Integer key 0 vs string "0" | 2/10 | Description ambiguity |
| Baseline regression (Types field) | 2/10 | Genuine trap |
| limit=0 semantics | 1/10 | Genuine trap |
| captureAll closure nil crash | 1/10 | Genuine trap |

### Near-miss runs (would pass with compile-time fix)
- Run 5: Only 1 test failed (closure_error_type_checking)
- Run 8: Only 1 test failed (closure_error_type_checking)
- Run 10: Only 1 test failed (closure_error_type_checking)

### Changes Applied for Run 4
1. **Added "must be rejected at compile time"** back to meta.md for closure return type
2. **Fixed "0" key ambiguity** -- now explicitly says `string key "0"` instead of bare `0`
3. **Added negative limit semantics** -- explicitly states "a negative limit replaces all"
4. **No test changes** -- all 36 tests remain identical
5. Expected pass rate with fixes: ~30% (3/10 near-miss runs should now pass)

---

## Eval Run 4 (Post Ambiguity Fixes -- Full 10-run Castor Eval)

| Run | Agent | Verdict | Time | Files | LOC | Msgs | Failed Tests | Failure Reason |
|-----|-------|---------|------|-------|-----|------|-------------|----------------|
| 1 | Castor | FAIL_WRONG_LOGIC | 30m15s | 9 | 1240 | 212 | chained_pipes | emitFunction+closures; addFunction dedup causes 2nd replacePattern to reuse 1st regex |
| 2 | Castor | FAIL_WRONG_LOGIC | 32m54s | 9 | 1078 | 372 | chained_pipes | Same addFunction dedup; replacePattern template replacement engine interacts poorly with chaining |
| 3 | Castor | PASS_LEGITIMATE | 13m41s | 6 | 908 | 146 | - | Full pipeline: parser + checker + compiler + VM opcodes |
| 4 | Castor | FAIL_WRONG_LOGIC | 45m5s | 8 | 793 | 449 | limit_zero | `<= 0` instead of `< 0` for replace-all boundary; used -1 sentinel but wrong comparison |
| 5 | Castor | PASS_LEGITIMATE | 12m31s | 7 | 1047 | 150 | - | Full pipeline with closures, limits, dynamic patterns |
| 6 | Castor | FAIL_WRONG_LOGIC | 22m32s | 11 | 1268 | 191 | 6 composability tests | Checker returns NatureOf(nil) for capture; map access blocked in typed contexts |
| 7 | Castor | FAIL_MISSED_REQUIREMENT | 17m24s | 6 | 1185 | 172 | captureAll_closure_nil | captureAll with closure returns [] instead of nil for nil text |
| 8 | Castor | PASS_LEGITIMATE | 40m21s | 11 | 1159 | 135 | - | Full pipeline; baseline timed out (10min) but no actual test failure |
| 9 | Castor | FAIL_MISSED_REQUIREMENT | 20m42s | 6 | 1182 | 135 | captureAll_closure_nil, captureAll_dynamic+closure, chained_pipes | 3 subtests: nil handling, dynamic patterns w/ closures, addFunction dedup |
| 10 | Castor | FAIL_MISSED_REQUIREMENT | 16m31s | 7 | 1063 | 157 | limit_with_closure | replacePattern closure path ignores limit; replaces all instead of capping |

**Pass Rate: 30% (3/10) -- ON TARGET**

### Failure Breakdown

| Failure Pattern | Runs Affected | Category |
|---|---|---|
| Chained pipe addFunction name dedup | 3/7 (Run 1, 2, 9) | Genuinely hard -- architectural trap |
| captureAll closure nil -> [] instead of nil | 2/7 (Run 7, 9) | Genuinely hard -- explicit req, tricky w/ closures |
| replacePattern limit boundary errors | 2/7 (Run 4, 10) | Genuinely hard -- limit=0 or closure ignores limit |
| Checker returns NatureOf(nil) for capture | 1/7 (Run 6) | Genuinely hard -- type system depth |

### Failure Diversity Analysis
- **4 distinct failure patterns** across 7 failing runs
- **No shared blocker** -- agents fail on different tests
- **All failures rated "genuinely hard"** by AI reviewer
- **0 fairness flags** -- all 24 test groups rated "fair"

### AI Reviewer Assessment
- **Verdict: PASS** -- 21/21 checklist items pass
- **Notes**: "Excellent problem. 30% pass rate driven by genuine engineering difficulty, not spec ambiguity or unfair tests."
- **Ship recommendation**: "Ship it."

### Submission Criteria Check

| Criteria | Requirement | Actual | Status |
|----------|-------------|--------|--------|
| Working runs | >= 10/12 | 10/10 baseline pass | PASS |
| Fair task | No fairness flags | 0 flags, all 24 test groups "fair" | PASS |
| Solvable | >= 1 solve | 3/10 solves | PASS |
| Hard | <= 3 solves | 3/10 solves | PASS |
| Long-horizon | 3+ files, 100+ msgs, 400+ LOC | median 7 files, 157 msgs, 1063 LOC | PASS |
