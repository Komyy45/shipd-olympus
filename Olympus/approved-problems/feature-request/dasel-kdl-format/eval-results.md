# dasel-kdl-format Evaluation Results

## Run 1 — Attempt 2 (initial eval, 78 tests)

**Overall: 0/10 solved (0%) — UNSOLVABLE + 2 UNFAIR FLAGS**

| # | Solver | Eval | Verdict | Msgs | Files | LOC | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----|-----------------------|
| 1 | Vega | Vega | FAIL_MISSED_REQ | 143 | 5 | — | 77/80: null arg simplification (non-null check), bare identifier args, line continuation+comment |
| 2 | Vega | Orion | FAIL_MISSED_REQ | 139 | 5 | — | semicolon in children, comment after node, line continuation+comment |
| 3 | Vega | Vega | FAIL_MISSED_REQ | 120 | 5 | — | 77/80: same 3 as #1 (null arg, bare identifiers, line continuation+comment) |
| 4 | Vega | Orion | **FAIL_TEST_BROKEN** | 145 | 6 | — | ⚠️ UNFAIR: agent test names collide with hidden test names → compile error |
| 5 | Vega | Orion | FAIL_MISSED_REQ | 141 | 5 | — | null arg, bare identifiers, signed hex (-0xff), comment after node, line continuation+comment |
| 6 | Orion | Vega | **FAIL_TEST_MISMATCH** | 32 | 5 | — | ⚠️ UNFAIR: writer outputs bare strings (description says "quotes strings containing special chars"), +42 positive int, line continuation+comment |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 44 | 5 | — | slashdash node suppression, line continuation+comment, writer quoting |
| 8 | Nova | Vega | FAIL_INTEGRATION | 105 | 6 | — | Compile errors: unused var, missing unicode import, unused sort import |
| 9 | Nova | Vega | FAIL_EARLY_TERM | 77 | 6 | — | Wrong model.Value API names (val.Int() vs IntValue()), ran out of turns |
| 10 | Nova | Vega | FAIL_INTEGRATION | 66 | 4 | — | Wrong model.Value API (MapValue vs GetMapKey), 1.0/0.0 for Inf (Go compile error) |
| 11 | Nova | Orion | FAIL_MISSED_REQ | 162 | 5 | — | null arg, negative hex, invalid escape rejection, comment after node, line continuation+comment |
| 12 | Nova | Orion | FAIL_EARLY_TERM | 9 | 0 | — | 0 bytes, no implementation |

### Per-Agent Summary
| Agent | Runs | Working | Solved | Rate | Msg Range |
|-------|------|---------|--------|------|-----------|
| Vega | 5 | 5 | 0 | 0% | 120-145 |
| Orion | 2 | 2 | 0 | 0% | 32-44 |
| Nova | 5 | 3 | 0 | 0% | 66-162 |

### Submission Criteria
| Criteria | Status |
|----------|--------|
| Enough working runs (≥10/12) | ✓ 10/12 (2 early term excluded) |
| Fair task (no unfair flags) | ✗ 2 unfair flags (#4 test collision, #6 writer quoting) |
| Solvable (≥1 solve) | ✗ 0/10 |
| Hard (≤3 solves, ≤1 Nova) | N/A |
| Long-horizon | N/A (no successful runs) |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| Line continuation + comment | 7 | #1, #2, #3, #5, #6, #7, #11 |
| Null arg simplification (non-null check) | 4 | #1, #3, #5, #11 |
| Bare identifier strings as args | 3 | #1, #3, #5 |
| Writer quoting ambiguity (⚠️ UNFAIR) | 2 | #6, #7 |
| Comment after node content | 2 | #2, #5 |
| Signed hex/octal/binary (-0xff) | 2 | #5, #11 |
| Test name collision (⚠️ UNFAIR) | 1 | #4 |
| Slashdash at document level | 1 | #7 |
| +42 positive integer prefix | 1 | #6 |
| Invalid escape rejection | 1 | #11 |
| Compile errors (Nova) | 2 | #8, #10 |
| Early termination (Nova) | 2 | #9, #12 |

### Unfairness Analysis
1. **Test name collision (#4)** — Agent created test functions (TestReadEmptyDocument, TestReadChildren, etc.) that collide with hidden test names in same Go package. Need unique test name prefixes.
2. **Writer quoting (#6)** — Description says "quotes names and strings containing special characters" which agent reasonably interpreted as conditional quoting. Tests expect ALL strings quoted. Need to clarify.

### Near-Miss Analysis
- Vega consistently gets 77/80 (96%) — only 3 tests away from passing
- Same 3 tests fail across multiple Vega runs: TestReadSingleNodeNullArg, TestReadIdentifierAsArg, TestReadLineContinuationWithComment
- All 3 are documented requirements but phrasing may need minor clarification for solvability

---

## Run 2 — Attempt 3 (after fairness + solvability fixes, 78 tests)

**Overall: 1/11 solved (9%) — ALL CRITERIA MET ✓ — SUBMITTED**

| # | Solver | Eval | Verdict | Msgs | Files | Failed Tests / Reason |
|---|--------|------|---------|------|-------|-----------------------|
| 1 | Vega | Vega | FAIL_MISSED_REQ | 113 | 5 | 75/78: null arg simplification, extra blank lines in writer output, line continuation not spanning comment lines |
| 2 | Vega | Orion | FAIL_MISSED_REQ | 125 | 5 | null arg handling, line continuation+comment |
| 3 | Vega | Vega | FAIL_MISSED_REQ | 107 | 6 | 72/74: null arg simplification, line continuation+comment |
| 4 | Vega | Orion | FAIL_MISSED_REQ | 127 | 4 | comment after node, line continuation+comment, unterminated children block error |
| 5 | Vega | Orion | **PASS_LEGITIMATE** | 119 | 5 | ✓ SOLVED — full KDL reader/writer with proper format registration |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 42 | 6 | 79/80: raw string multi-hash detection bug (peekAhead(1)=='"' fails for ##"..."##) |
| 7 | Orion | Orion | FAIL_MISSED_REQ | 55 | 6 | raw string hash-quote syntax, unterminated children block error |
| 8 | Nova | Vega | FAIL_WRONG_LOGIC | 153 | 6 | infinite loop on unterminated strings, #-inf parsing, raw string multi-hash, empty children=null, null arg |
| 9 | Nova | Vega | FAIL_MISSED_REQ | 199 | 5 | KDL v1 raw string syntax (r"..." not #"..."#), invalid escape accepted, inline comments, line continuation+comment |
| 10 | Nova | Vega | FAIL_EARLY_TERM | 21 | 0 | No code written — only created parsing/kdl directory, ran out of turns |
| 11 | Nova | Orion | FAIL_MISSED_REQ | 186 | 6 | null arg, semicolon in children, invalid escape, special float emission (#inf as +Inf.0), nested slice children |
| 12 | Nova | Orion | FAIL_INTEGRATION | 81 | 6 | Build fails: wrong model.Value API methods, missing unicode import |

### Per-Agent Summary
| Agent | Runs | Working | Solved | Rate | Msg Range |
|-------|------|---------|--------|------|-----------|
| Vega | 5 | 5 | 1 | 20% | 107-127 |
| Orion | 2 | 2 | 0 | 0% | 42-55 |
| Nova | 5 | 3 | 0 | 0% | 81-199 |

### Submission Criteria
| Criteria | Status |
|----------|--------|
| Enough working runs (≥10/12) | ✓ 11/12 (1 early term excluded) |
| Fair task (no unfair flags) | ✓ No fairness issues |
| Solvable (≥1 solve) | ✓ 1/11 solved |
| Hard (≤3 solves, ≤1 Nova) | ✓ 1/11 (9%), 0 Nova |
| Long-horizon | ✓ Median files: 5, msgs: 119, LOC: 1834 |

### Failure Categories
| Category | Count | Runs Affected |
|----------|-------|---------------|
| Line continuation + comment | 5 | #1, #2, #3, #4, #9 |
| Null arg simplification (non-null check) | 5 | #1, #2, #3, #8, #11 |
| Raw string (hash-quote / multi-hash) | 4 | #6, #7, #8, #9 |
| Invalid escape not rejected | 2 | #9, #11 |
| Unterminated children block error | 2 | #4, #7 |
| Extra blank lines in writer | 1 | #1 |
| Comment after node content | 1 | #4 |
| #-inf keyword parsing | 1 | #8 |
| Empty children block (Go nil vs null) | 1 | #8 |
| Special float emission (#inf) | 1 | #11 |
| Semicolon in children | 1 | #11 |
| Nested slice children | 1 | #11 |
| KDL v1 raw string syntax (r"...") | 1 | #9 |
| Compile errors (Nova) | 1 | #12 |
| Early termination (Nova) | 1 | #10 |

### Comparison: Run 1 → Run 2
| Metric | Run 1 | Run 2 | Change |
|--------|-------|-------|--------|
| Solved | 0/10 (0%) | 1/11 (9%) | +1 solve |
| Unfair flags | 2 | 0 | Fixed |
| Vega near-miss rate | 77/80 (96%) | 72-75/78 (92-96%) | Similar |
| Orion best | 0 passing | 79/80 (99%) near-miss | Improved |
| Nova working | 3/5 | 3/5 | Same |
| All criteria met | ✗ | ✓ | Fixed |

### Key Observations
- **Fairness fixes worked**: 0 unfair flags (was 2). Test name collision and writer quoting issues resolved.
- **Solvability improved**: 1 Vega solve (was 0). The clarified description enabled one agent to pass all 78 tests.
- **Line continuation + null arg remain hardest**: Despite explicit clarification, 5 agents still miss each. These are genuine difficulty, not fairness gaps — evaluators confirm requirements were "explicitly stated" and "clearly documented."
- **Raw strings are a new blocker for Orion/Nova**: Agents implement KDL v1 r-prefix syntax or have multi-hash detection bugs. This wasn't visible in Run 1 (Orion had other issues). Now it's a major differentiator.
- **All evaluators rated description as clear**: Every evaluation noted "description_clear: true" and "tests_deterministic: true". No ambiguity flags.
