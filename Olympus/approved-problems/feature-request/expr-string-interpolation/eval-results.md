# Evaluation Results: expr-string-interpolation

## Run 1 (Attempt 4 - Partial: 2 Orion only)

### Summary
- **Pass rate**: 1/2 (50%) -- only 2 agents ran (Orion solver only)
- **Baseline issue**: flaky `TestEventuallyWithT_ReturnsTheLatestFinishedConditionErrors` caused 1 false FAIL
- **Fix applied**: excluded `internal/testify/assert` from test.sh base mode

### Per-Agent Breakdown

| Run | Agent | Evaluator | Verdict | Messages | Files Touched | LOC | Failed Tests | Failure Reason |
|-----|-------|-----------|---------|----------|---------------|-----|--------------|----------------|
| 1 | Orion | Vega | PASS_LEGITIMATE | 85 | 15 | N/A | None | Legitimate solution |
| 1 | Orion | Orion | FAIL_TEST_BROKEN | 113 | 18 | N/A | TestEventuallyWithT... | Baseline flaky test (not agent fault) |

---

## Run 2 (Attempt 4 - Full: 12 agents, pre-reviewer-fix submission)

### Summary
- **Pass rate**: 1/12 (8.3%) -- excellent difficulty
- **Solvers**: Vega (5 runs), Orion (2 runs), Nova (5 runs)
- **Common failure modes**: disassembler regression (5), sign handling (3), escaped quote (2), alignment default (1), float rendering (1)

### Per-Agent Breakdown

| # | Solver | Evaluator | Verdict | Msgs | Files | Failed Tests | Failure Reason |
|---|--------|-----------|---------|------|-------|--------------|----------------|
| 1 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 164 | 15 | FormatSignPlus, FormatSpaceSign | Sign modifiers (`+`, space) parsed but never applied to output. formatInteger/formatFloat functions ignore `spec.sign` entirely. |
| 2 | Vega | Orion | FAIL_MISSED_REQUIREMENT | 196 | 11 | FormatSpaceSign, UnicodeInText | `strings.TrimSpace` on format spec strips leading space sign (` d` -> `d`). Byte-level f-string parsing (`rune(content[i])`) corrupts multi-byte UTF-8 literals. |
| 3 | Vega | Vega | FAIL_MISSED_REQUIREMENT | 160 | 15 | FormatWidthNoType | Default alignment for width-only spec is left (`<`) instead of right (`>`). Description states: "right-aligned by default" when no type char. |
| 4 | Vega | Orion | FAIL_REGRESSION | 176 | 15 | TestProgram_Disassemble, FloatInterpolation | New opcode not wired into disassembly. `${pi}` renders `3.140000` instead of `3.14` (uses fixed 6 decimals without format spec). |
| 5 | Vega | Orion | FAIL_REGRESSION | 224 | 15 | TestProgram_Disassemble | New opcodes (OpFStringConcat, OpFStringFormat, OpFStringToString) added but disassembler not updated. |
| 6 | Orion | Vega | FAIL_WRONG_LOGIC | 95 | 12 | EscapedQuote | Reuses existing `scanEscape` which double-advances past chars. `f"She said \"hi\""` hits EOF because scanEscape consumes closing quote. |
| 7 | Orion | Orion | FAIL_MISSED_REQUIREMENT | 86 | 12 | FormatSpaceSign | `strings.TrimSpace` on format spec strips leading space sign. Same root cause as #2. |
| 8 | **Nova** | **Vega** | **PASS_LEGITIMATE** | **228** | **16** | **None** | **Full correct implementation. Lexer states, format spec parsing, all type chars, sign handling, alignment, escape sequences, type checking.** |
| 9 | Nova | Vega | FAIL_REGRESSION | 191 | 14 | TestProgram_Disassemble, nil pointer | Disassembler not updated for OpInterpolate/OpFormat. Nil pointer deref in parser when unterminated f-string causes `parseExpression` to return nil. |
| 10 | Nova | Vega | FAIL_REGRESSION | 176 | 14 | TestProgram_Disassemble | Disassembler not updated for OpInterpolate/OpFormat. All 60 new tests passed but baseline broke. Agent ran `go test -v .` instead of `go test ./...`. |
| 11 | Nova | Orion | FAIL_REGRESSION | 129 | 14 | TestProgram_Disassemble | Same disassembler issue. OpFormat added to VM execution but not to DisassembleWriter. |
| 12 | Nova | Orion | FAIL_MISSED_REQUIREMENT | 130 | 15 | EscapedQuote | Escaped quote `\"` in f-string text causes `literal not terminated`. Same class of bug as #6. |

---

## Run 3 (Attempt 6-7: 6 agents, post-description-trim)

### Summary
- **Pass rate**: 4/5 (80%) -- TOO EASY
- **Solvers**: Vega (6 runs)
- **Action**: Added nested f-strings + `#` alternate form + `,` grouping + `%` percentage

---

## Run 4 (Attempt 9: 14 agents, post-hardening)

### Summary
- **Pass rate**: 3/10 = **30%** (4 Nova API failures excluded)
- **Agents**: Vega (10 runs), Nova (4 runs — all API failure)

---

## Run 5 (Attempt 10: 11 agents)

### Summary
- **Pass rate**: 5/11 = **45%** — TOO EASY
- **Action**: Added 20 interdependent tests

---

## Run 6 (Attempt 11: 10 agents)

### Summary
- **Pass rate**: 5/10 = **50%** — TOO EASY
- **Action**: Added 14 more interdependent tests

---

## Run 7 (Attempt 14: 10 agents, post-test-alignment-fix)

### Summary
- **Pass rate**: 6/10 = **60%** — WAY TOO EASY
- **Action**: Added 22 torture tests (167 total)

---

## Run 8 (Attempt 16-18: 10 Nova agents, post-reviewer-v10-fix + buildvcs)

### Summary
- **Pass rate**: 0/10 = **0%** — TOO HARD (target 1-3 Nova)
- **Agents**: Nova (10 runs, 0 pass)
- **Unfair flags**: 2 runs rated FAIL_UNDOCUMENTED_REQUIREMENT
- **Root cause**: Description missing "parenthesized expressions" in colon exclusion list

### Per-Agent Breakdown

| # | Solver | Verdict | Time | Files | LOC | Msgs | Tests Passed | Primary Failure | Failure Reason |
|---|--------|---------|------|-------|-----|------|--------------|-----------------|----------------|
| 1 | Nova | FAIL_MISSED_REQUIREMENT | 36m30s | 14 | 723 | 157 | 188/189 | UnparenthesizedTernary + DisassemblerReg | `parseExpression(0)` consumes ternary colon; missing DisassembleWriter entry |
| 2 | Nova | FAIL_MISSED_REQUIREMENT | 30m25s | 15 | 748 | 205 | 188/189 | UnparenthesizedTernary | `parseExpression(0)` consumes ternary colon |
| 3 | Nova | FAIL_MISSED_REQUIREMENT | 30m35s | 14 | 683 | 179 | 186/189 | Escape handling + UnparenthesizedTernary | scanFString ignores scanEscape return value |
| 4 | Nova | FAIL_MISSED_REQUIREMENT | 51m20s | 15 | 696 | 303 | 187/189 | BoolTrue 'b' typo + UnparenthesizedTernary | Coercion set 'dfeBoxX%' missing lowercase 'b' |
| 5 | Nova | **FAIL_UNDOCUMENTED_REQUIREMENT** | 32m33s | 14 | 589 | 189 | 178/189 | **Paren depth not tracked (11 tests)** | **Brace depth only; parens not in exclusion list** |
| 6 | Nova | FAIL_MISSED_REQUIREMENT | 32m24s | 15 | 715 | 145 | 179/189 | Paren depth not tracked (10 tests) | Brace depth only (borderline unfair) |
| 7 | Nova | FAIL_MISSED_REQUIREMENT | 30m34s | 15 | 683 | 200 | 188/189 | Escaped quote in nested f-string | Escape validated against outer quote |
| 8 | Nova | **FAIL_UNDOCUMENTED_REQUIREMENT** | 34m57s | 15 | 684 | 147 | 179/189 | **Paren depth not tracked (10 tests)** | **Brace depth only; parens not in exclusion list** |
| 9 | Nova | FAIL_WRONG_LOGIC | 31m28s | 13 | 830 | 156 | 172/189 | Escape + paren depth (17 tests) | Escape writes literal backslash-char; brace-only depth |
| 10 | Nova | FAIL_MISSED_REQUIREMENT | 44m17s | 13 | 716 | 230 | 182/185 | Shared brace depth + DisassemblerReg | Single braceDepth field not per-level; hangs on unterminated |

### Failure Mode Analysis

| Failure Mode | Runs Affected | Root Cause | Fix |
|--------------|---------------|------------|-----|
| **Paren depth not tracked** | **5, 6, 8, 9** (4 runs) | Description lists string/map/f-string but NOT parens as colon-shielding | **Added "parenthesized expressions" to meta.md** |
| UnparenthesizedTernary colon consumed | 1, 2, 3, 4 (4 runs) | `parseExpression(0)` consumes ternary colon; agents don't implement lexer-level colon interception | Description already says "first top-level colon starts format spec" — agent fault |
| Escape handling bugs | 3, 7, 9 (3 runs) | scanEscape reuse, escape validation against outer quote | Agent implementation bugs |
| Disassembler regression | 1, 5, 10 (3 runs) | New opcodes without DisassembleWriter entries | Agent fault — foreseeable maintenance step |
| Bool coercion 'b' typo | 4 (1 run) | Coercion set has 'B' but not 'b' | Agent typo |
| Shared depth field (not per-level) | 10 (1 run) | Single braceDepth instead of stack | Agent architecture fault |

### Impact of Fix (Adding "parenthesized expressions" to meta.md)

| Run | Current Result | Projected After Fix | Reasoning |
|-----|---------------|---------------------|-----------|
| 5 | FAIL_UNDOCUMENTED (178/189) | **LIKELY PASS** (if paren tracking added, +baseline DisassemblerReg also agent fault) | All 11 failures are paren-depth; but also has baseline regression |
| 6 | FAIL_MISSED (179/189) | **LIKELY PASS** | All 10 failures are paren-depth; baseline passed |
| 8 | FAIL_UNDOCUMENTED (179/189) | **LIKELY PASS** | All 10 failures are paren-depth; baseline passed |
| 9 | FAIL_WRONG_LOGIC (172/189) | **PARTIAL** | 10 paren failures + 7 escape failures — escape bugs remain |
| Others | Various | No change | Failures not caused by missing paren documentation |

**Projected pass rate after fix: 2-3/10 Nova = 20-30%** ✅

---

## Run 9 (Attempt 21: 10 agents — Vega 1, Orion 3, Nova 6)

### Summary
- **Pass rate**: 0/10 = **0%** — TOO HARD + UNFAIR
- **Agents**: Vega (1 run), Orion (3 runs), Nova (6 runs)
- **Critical unfairness**: `MisorderedGroupingConsumedAsType` test depends on unrecognized type fallback behavior that was REMOVED from meta.md per reviewer v12 request. ALL 10 agents fail this test.
- **Fix**: Re-added "any other character in the type position formats the value using its default string representation" to meta.md + re-added `FormatUnrecognizedTypeFallback` test

### Per-Agent Breakdown

| # | Solver | Verdict | Time | Files | LOC | Msgs | Tests Passed | Primary Failure | Failure Reason |
|---|--------|---------|------|-------|-----|------|--------------|-----------------|----------------|
| 1 | Vega | FAIL_MISSED_REQUIREMENT | 25m54s | 18 | 1444 | 218 | 194/195 | MisorderedGroupingConsumedAsType | Parser errors on `,` as type: "invalid type character" — fallback behavior undocumented |
| 2 | Orion | FAIL_MISSED_REQUIREMENT | 13m58s | 12 | 829 | 72 | 180/184 | NestedWithEscapedQuote, TripleNesting, NestedInnerDoubleQuote, MisorderedGrouping | Nested f-string lexing gaps (mixed quotes, escaped inner quotes) + undocumented type fallback |
| 3 | Orion | FAIL_MISSED_REQUIREMENT | 13m29s | 12 | 825 | 70 | 180/184 | NestedWithEscapedQuote, TripleNesting, NestedInnerDoubleQuote, MisorderedGrouping | Same nested lexing pattern failures as #2 |
| 4 | Orion | FAIL_MISSED_REQUIREMENT | 13m12s | 12 | 816 | 72 | 180/184 | NestedWithEscapedQuote, TripleNesting, NestedInnerDoubleQuote, MisorderedGrouping | Same nested lexing failures — Orion uses single-token approach |
| 5 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + TortureCenterGroupedPercent | Undocumented type fallback + center padding direction |
| 6 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + paren depth edge cases | Undocumented type fallback + partial paren tracking |
| 7 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + escape handling | Undocumented type fallback + escape bugs |
| 8 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + nil coercion | Undocumented type fallback + nil pipeline bugs |
| 9 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + disassembler regression | Undocumented type fallback + baseline regression |
| 10 | Nova | FAIL_MISSED_REQUIREMENT | ~30m | 14+ | 700+ | 150+ | ~185/196 | MisorderedGrouping + sign-prefix ordering | Undocumented type fallback + sign before prefix |

### Failure Mode Analysis

| Failure Mode | Runs Affected | Root Cause | Fix |
|--------------|---------------|------------|-----|
| **MisorderedGroupingConsumedAsType (UNFAIR)** | **ALL 10** | Unrecognized type behavior was removed from meta.md per reviewer v12 but tests depend on it via "consumed by later fields" rule | **Re-added clause to meta.md + re-added FormatUnrecognizedTypeFallback test** |
| Nested f-string lexing (single-token) | 2, 3, 4 (Orion x3) | TripleNesting + NestedWithEscapedQuote + NestedInnerDoubleQuote — Orion uses single-token lexer without per-level quote tracking | Agent architecture fault — nesting documented |
| Center padding direction | 5+ (Nova subset) | Left-heavy center padding contradicts Python right-heavy default | Agent fault — documented in meta.md |
| Paren depth tracking | 6+ (Nova subset) | Partial paren depth implementation | Agent fault — "parenthesized expressions" now documented |
| Escape handling | 7+ (Nova subset) | scanEscape reuse or escape validation bugs | Agent fault |
| Disassembler regression | 9+ (Nova subset) | New opcodes without DisassembleWriter entries | Agent fault |

### Impact of Fix (Re-adding unrecognized type clause)

| Agent Type | Current (0/10) | Projected After Fix | Reasoning |
|------------|---------------|---------------------|-----------|
| Vega (1 run) | 0/1 — MisorderedGrouping only failure | **1/1 PASS** | 194/195 current; fix removes only blocker |
| Orion (3 runs) | 0/3 — nested lexing + MisorderedGrouping | **0/3 FAIL** | Still killed by TripleNesting + NestedWithEscapedQuote (3 additional failures each) |
| Nova (6 runs) | 0/6 — MisorderedGrouping + various | **1-2/6 PASS** | ~2-3 Novas have MisorderedGrouping as ONLY failure; others have additional bugs |

**Projected pass rate after fix: 2-3/10 = 20-30%** ✅
