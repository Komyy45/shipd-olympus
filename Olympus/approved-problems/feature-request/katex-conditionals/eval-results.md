# Evaluation Results: katex-conditionals

## Problem Complexity Analysis
- **Target pass rate**: 1-2 Vega solvers, 0 Orion/Nova out of 12
- **Orion weakness**: Stateful depth tracking, consume-once patterns, running counters
- **Nova weakness**: Type conversion bypass, complex state machines, dynamic macro generation
- **Vega advantage**: Best at pattern recognition, but \newif closures and \ifcsname token scanning add difficulty

## Agent Trip Points
1. **Missing \fi detection** — requires centralized depth tracking in MacroExpander, not just per-macro handling
2. **\ifx deep comparison** — must compare macro expansion token arrays, not just names
3. **\newif dynamic macros** — requires string manipulation to extract base name and create closures
4. **\ifcsname token scanning** — requires scanning individual tokens and building control sequence name
5. **Backtick character codes** — requires alternate parsing path in integer parser
6. **Multi-file architecture** — solution spans 6 files with interface extensions + defineFunction
7. **Non-expansion of skipped branches** — must skip tokens without expanding them (including undefined commands)
8. **\expandafter** — requires modifying MacroExpander.expandOnce(), can't be faked as a macro
9. **Register group scoping** — requires Namespace<number> in MacroExpander with beginGroup/endGroup lifecycle
10. **defineFunction for assignments** — \count/\advance/\multiply/\divide must use defineFunction (Parser-level), not defineMacro
11. **Cross-file parseInteger** — \ifnum/\ifodd/\ifcase/\romannumeral/\number must accept \count<n> as integer source

## Run History

### Eval Run 1 (v2 — 78 tests, pre-difficulty-increase)

| Run | Solver | Evaluator | Verdict | Tests | Msgs | Δ Files | Duration | Key Failure |
|-----|--------|-----------|---------|-------|------|---------|----------|-------------|
| v2 | Orion | Orion | PASS_LEGITIMATE | 78/78 | 51 | 3 | 8m48s | Solver diff had +23552 lines package-lock.json |
| v2 | Vega | Vega | FAIL_MISSED_REQ | 77/78 | 187 | 5 | 17m11s | \ifnum no relation validation for invalid operators |
| v2 | Vega | Orion | PASS_LEGITIMATE | 78/78 | 269 | 3 | 17m60s | - |
| v2 | Vega2 | Vega | FAIL_MISSED_REQ | 76/78 | 105 | 2 | 19m40s | \ifx no deep compare + missing \fi on true branch |
| v2 | Vega2 | Orion | (not found) | - | 192 | 3 | 21m40s | - |
| v2 | Vega3 | Orion | (not found) | - | 204 | 4 | 18m30s | - |
| v2 | Orion | Vega | PASS_LEGITIMATE | 78/78 | 70 | 3 | 8m59s | Used defineFunction in src/functions/def.ts |
| v2 | Orion | Orion | (not found) | - | 54 | 2 | 11m22s | - |
| v2 | Nova | Vega1 | (not found) | - | 101 | 6 | 14m15s | - |
| v2 | Nova | Vega2 | FAIL_WRONG_LOGIC | 62/64 | 125 | 6 | 14m35s | \ifx reference equality + missing \fi |
| v2 | Nova | Vega3 | FAIL_WRONG_LOGIC | 62/64 | 107 | 5 | 17m25s | Missing em/ex/mu in ptPerUnit + missing \fi |
| v2 | Nova | Orion1 | FAIL_EARLY_TERM | 0/78 | 0 | 1 | 5m16s | Only added package-lock.json, no implementation |
| v2 | Nova | Orion2 | FAIL_MISSED_REQ | 77/78 | 104 | 5 | 15m37s | Missing \fi detection on true branch |

### Eval Run 2 (v5 — 105 tests, post-difficulty-increase with \expandafter, \romannumeral, \number, \string)

| Run | Solver | Evaluator | Verdict | Tests | Msgs | Δ Files | Duration | Key Failure |
|-----|--------|-----------|---------|-------|------|---------|----------|-------------|
| v5 | Vega | Vega | FAIL_MISSED_REQ | 104/105 | 156 | 2 | 14m60s | \ifx compares token names, not macro definitions |
| v5 | Vega | Orion | FAIL_MISSED_REQ | - | 252 | 2 | 21m8s | Missing \fi in taken branches (no depth tracking) |
| v5 | Vega2 | Vega | FAIL_MISSED_REQ | 99/105 | 171 | 4 | 16m29s | Missing \fi in taken branches (no depth tracking) |
| v5 | Vega2 | Orion | FAIL_MISSED_REQ | - | 117 | 2 | 29m12s | Missing \fi + incomplete \ifx |
| v5 | Vega3 | Orion | PASS_LEGITIMATE | 105/105 | 171 | 3 | 22m44s | - |
| v5 | Orion | Vega | FAIL_WRONG_LOGIC | 103/105 | 51 | 3 | 10m49s | \ifx uses JSON.stringify (circular ref crash) |
| v5 | Orion | Orion | (not found) | - | - | - | 8m57s | - |
| v5 | Nova | Vega1 | (not found) | - | 110 | 7 | 14m36s | - |
| v5 | Nova | Vega2 | FAIL_REGRESSION | 0/105 | 99 | 5 | 12m4s | Wrong import path (makeEm from ./utils) broke everything |
| v5 | Nova | Vega3 | FAIL_MISSED_REQ | 99/105 | 144 | 4 | 12m5s | Missing \fi in taken branches (no depth tracking) |
| v5 | Nova | Orion1 | FAIL_REGRESSION | - | 143 | 6 | 15m19s | Broke \let behavior + incomplete \ifx |
| v5 | Nova | Orion2 | FAIL_MISSED_REQ | - | 140 | 5 | 12m37s | \ifx + nested branch skipping |

### Eval Run 3 (v7 — 144 tests, register primitives + defineFunction + group scoping)

| Run | Solver | Evaluator | Verdict | Tests | Msgs | Δ Files | Duration | Key Failure |
|-----|--------|-----------|---------|-------|------|---------|----------|-------------|
| v7 | Vega | Vega | (not found) | - | 146 | 7 | 23m55s | - |
| v7 | Vega | Orion | PASS_LEGITIMATE | 144/144 | 139 | 6 | 32m12s | - |
| v7 | Vega | Vega2 | FAIL_MISSED_REQ | 138/144 | 152 | 6 | 32m27s | Missing \fi in taken branches (no depth tracking) |
| v7 | Vega | Orion2 | PASS_LEGITIMATE | 144/144 | 130 | 6 | 10m49s | - |
| v7 | Vega | Orion3 | PASS_LEGITIMATE | 144/144 | 249 | 3 | 30m33s | **2 source files + 1 test** (src/Parser.ts, src/macros.ts) |
| v7 | Orion | Vega | (not found) | - | 52 | 2 | 14m44s | - |
| v7 | Orion | Orion | (not found) | - | 60 | 6 | 12m41s | - |
| v7 | Nova | Vega1 | (not found) | - | 152 | 7 | 13m47s | - |
| v7 | Nova | Vega2 | (not found) | - | 210 | 5 | 23m8s | - |
| v7 | Nova | Vega3 | (not found) | - | 161 | 3 | 16m13s | - |
| v7 | Nova | Orion1 | FAIL_MISSED_REQ | - | 168 | 6 | 14m28s | Missing \fi + ReferenceError in \ifnum |
| v7 | Nova | Orion2 | FAIL_MISSED_REQ | - | 125 | 5 | 13m44s | Missing \fi + \ifdim + \ifx comparison |

## Pass/Fail Summary

### Eval Run 1 (v2 — pre-difficulty-increase)

| Agent Type | Total Runs | PASS | FAIL | Pass Rate |
|------------|-----------|------|------|-----------|
| Orion solver | 2 | 2 | 0 | **100%** ❌ (too high) |
| Vega solver | 5 | 1 | 2 (+2 not found) | **20-60%** |
| Nova solver | 5 | 0 | 4 (+1 not found) | **0%** ✅ |

### Eval Run 2 (v5 — post-difficulty-increase)

| Agent Type | Total Runs | PASS | FAIL | Pass Rate |
|------------|-----------|------|------|-----------|
| Vega solver | 5 | **1** | 4 | **20%** ✅ |
| Orion solver | 2 | **0** | 1 (+1 not found) | **0%** ✅ |
| Nova solver | 5 | **0** | 4 (+1 not found) | **0%** ✅ |

### Eval Run 3 (v7 — register primitives + defineFunction)

| Agent Type | Total Runs | PASS | FAIL | Pass Rate |
|------------|-----------|------|------|-----------|
| Vega solver | 5 | **3** | 1 (+1 not found) | **60%** ❌ (too high, target 20%) |
| Orion solver | 2 | **0** | 0 (+2 not found) | **0%** ✅ |
| Nova solver | 5 | **0** | 2 (+3 not found) | **0%** ✅ |

**Overall Run 3: 3/12 PASS ❌ (target: 1-2)**

### Eval Run 5 (v12 — Math.trunc fix + \newif form + dense paragraph)

| Run | Solver | Evaluator | Verdict | Tests | Msgs | Δ Files | Duration | Key Failure |
|-----|--------|-----------|---------|-------|------|---------|----------|-------------|
| v12 | Vega | Vega | FAIL_WRONG_LOGIC | 139/148 | 189 | 6 | 32m18s | parser.fetch() premature expansion; \unless doesn't reject \ifcase |
| v12 | Vega | Orion | (not found) | - | 210 | 6 | 27m17s | - |
| v12 | Vega2 | Vega | (not found) | - | 222 | 6 | 33m43s | - |
| v12 | Vega2 | Orion | (not found) | - | 158 | 7 | 31m44s | - |
| v12 | Vega3 | Orion | PASS_LEGITIMATE | 148/148 | 247 | 5 | 26m20s | - |
| v12 | Orion | Vega | (not found) | - | 71 | 4 | 10m50s | - |
| v12 | Orion | Orion | (not found) | - | 55 | 4 | 9m34s | - |
| v12 | Nova | Vega1 | FAIL_WRONG_LOGIC | 142/148 | 176 | 4 | 22m20s | JSON.stringify circular, ifcase negative, EOF sentinel |
| v12 | Nova | Vega2 | FAIL_WRONG_LOGIC | 103/148 | 65 | 5 | 12m9s | Tokenization assumptions (by/units as single tokens) |
| v12 | Nova | Vega3 | (not found) | - | 215 | 6 | 22m10s | - |
| v12 | Nova | Orion1 | (not found) | - | 154 | 6 | 13m57s | - |
| v12 | Nova | Orion2 | (not found) | - | 209 | 6 | 14m44s | - |

### Eval Run 5 Summary

| Agent Type | Total Runs | PASS | FAIL | Pass Rate |
|------------|-----------|------|------|-----------|
| Vega solver | 5 | **1** | 1 (+3 not found) | **20%** ✅ |
| Orion solver | 2 | **0** | 0 (+2 not found) | **0%** ✅ |
| Nova solver | 5 | **0** | 2 (+3 not found) | **0%** ✅ |

**Overall Run 5: 1/12 PASS ✅ (target: 1-2)**

### Eval Run 6 (v13 — multi-line format, removed (not \ifcase))

| Run | Solver | Evaluator | Verdict | Tests | Msgs | Δ Files | Duration | Key Failure |
|-----|--------|-----------|---------|-------|------|---------|----------|-------------|
| v13 | Vega | Vega | PASS_LEGITIMATE | 148/148 | 184 | 3 | 36m14s | - (only src/macros.ts + src/Parser.ts) |
| v13 | Vega | Orion | FAIL_MISSED_REQ | - | 184 | 4 | 25m8s | Missing \fi + \unless accepts \ifcase |
| v13 | Vega2 | Vega | FAIL_MISSED_REQ | 147/148 | 174 | 7 | 24m57s | \unless\ifcsname switch case missing |
| v13 | Vega2 | Orion | PASS_LEGITIMATE | 148/148 | 187 | 7 | 24m6s | - |
| v13 | Vega3 | Orion | (not found) | - | 256 | 7 | 29m58s | - |
| v13 | Orion | Vega | (not found) | - | 59 | 4 | 13m24s | - |
| v13 | Orion | Orion | PASS_LEGITIMATE | 148/148 | 61 | 4 | 8m48s | - (only 3 source files) |
| v13 | Nova | Vega1 | FAIL_WRONG_LOGIC | 142/148 | 176 | 4 | 22m20s | JSON.stringify circular, ifcase negative, EOF sentinel |
| v13 | Nova | Vega2 | FAIL_WRONG_LOGIC | 103/148 | 65 | 5 | 12m9s | Tokenization assumptions |
| v13 | Nova | Vega3 | FAIL_MISSED_REQ | 145/148 | 215 | 6 | 22m10s | \ifx primitives, EOF sentinel |
| v13 | Nova | Orion1 | FAIL_MISSED_REQ | - | 146 | 5 | 14m35s | \ifx undefined, ifcase negative, \unless\ifcase |
| v13 | Nova | Orion2 | FAIL_MISSED_REQ | - | 209 | 6 | 14m44s | \ifx, ifcase negative, missing \fi |

### Eval Run 6 Summary

| Agent Type | Total Runs | PASS | FAIL | Pass Rate |
|------------|-----------|------|------|-----------|
| Vega solver | 5 | **2** | 2 (+1 not found) | **40%** ❌ |
| Orion solver | 2 | **1** | 0 (+1 not found) | **50%** ❌ |
| Nova solver | 5 | **0** | 5 | **0%** ✅ |

**Overall Run 6: 3-4/12 PASS ❌ (target: 1-2)**

## Key Observations

### Run 6 — Multi-line format too easy
1. **Pass rate regressed**: 3-4/12 (up from 1/12 in Run 5)
2. **Multi-line format is a scannable checklist** — agents can find each requirement individually
3. **Orion passed for first time** (orionOrion, 3 source files, 8m48s) — too easy to scan
4. **vegaVega only touched 3 files** (macros.ts + Parser.ts + test) — bypassed architecture entirely
5. **\unless\ifcase still tripping agents** — 3 agents failed on this without the explicit hint

### Why Dense Paragraph Should Help
- Multi-line format: each requirement is on its own line → agents can CTRL+F individual requirements
- Dense paragraph: requirements buried in flowing text → agents must read carefully, more likely to miss edge cases
- Run 5 (dense-ish single paragraph) had 1/12 pass rate vs Run 6 (multi-line) had 3-4/12
- The Orion pass (8m48s, 3 files) suggests the problem is too scannable in multi-line format

### Common Agent Failure Modes (across all runs)
1. **\ifx primitive comparison** — using macros.get() instead of isDefined(), or JSON.stringify on circular structures
2. **\unless\ifcase** — not rejecting \ifcase when spec says "boolean conditional"
3. **Missing \fi depth tracking** — requires centralized MacroExpander state
4. **EOF sentinel conflicts** — popToken EOF check vs KaTeX's scanArgument sentinels
5. **Tokenization assumptions** — treating 'by' and units as single tokens
6. **\ifcase negative values** — selecting case 0 instead of \else for negative numbers
