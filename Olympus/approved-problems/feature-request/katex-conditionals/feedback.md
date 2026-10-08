# KaTeX Conditionals - Feedback Tracking

## Status: Revision 14 — Dense paragraph format per reviewer last resort

## Problem Info
- **Repository**: KaTeX
- **Type**: Feature Request
- **BASE_COMMIT**: 89bede495dc2c85e1c57ba627a18526f71d57396
- **Files Changed**: 6 (src/conditionals.ts [NEW], src/functions/count.ts [NEW], src/MacroExpander.ts, src/defineMacro.ts, src/functions.ts, src/macros.ts)
- **Tests**: 146 behavioral tests
- **Solution LOC**: 1013 additions, 6 files

## Issue Tracker

| # | Issue | Status | Fix Applied | Source |
|---|-------|--------|-------------|--------|
| 1 | Single-file solution | Fixed | Expanded to 6 files | Reviewer v1 |
| 2 | Agents solve in 2-3 files | Fixed | defineFunction + register architecture | Reviewer v2 |
| 3 | Agent creates test file | Noted | Cannot prevent — inherent agent behavior | Reviewer v2 |
| 4 | Error tests pass on base (7/144) | Fixed v8 | Added positive behavior guard before each `.toThrow(ParseError)` | Reviewer v3 |
| 5 | \unless missing \ifcase coverage | Fixed v8 | Added `\unless\ifcase` test with behavior guard | Reviewer v3 |
| 6 | \endcsname invalid everywhere | Kept as-is | Matches narrow spec reading; noted compatibility concern | Reviewer v3 |
| 7 | meta.md formatting (markdown escaping) | Fixed v8 | All TeX commands in backticks; angle brackets replaced with curly braces | Reviewer v3 |
| 8 | \ifx 'identical meanings' underdefined | Fixed v8 | "same replacement text and parameter structure" for macros, "same primitive" for primitives | Reviewer v3 |
| 9 | \unless + \ifcase spec gap | Fixed v8 | Changed "followed by a conditional" → "followed by a boolean conditional" | Reviewer v3 |
| 10 | AI review: repeated "optional by" | Fixed v8 | Consolidated into single mention covering \advance, \multiply, \divide | AI review |
| 11 | AI review: \ifdim syntax redundant | **Fixed v9 — REVERTED** | Originally removed \ifdim spec as "redundant". Agent failed 8 tests because \ifdim has NO spec. Restored with dimension/unit info. | AI review → Eval feedback |
| 12 | AI review: \ifx param-structure test | Fixed v8 | Added test: macros with different parameter counts → not equal | AI review |
| 13 | AI review: meta.md angle brackets swallowed | Fixed v9 | Replaced all `<placeholder>` with `{placeholder}` inside backticks | Reviewer comment |
| 14 | Eval: \ifdim marked "Ambiguous Task" | **Fixed v9** | Agent implemented \ifdim as integer comparison because spec said nothing. Added dimension comparison spec. | Eval Run 4 |
| 15 | AI review: brace placeholders misread as TeX syntax | **Fixed v10** | Rewrote meta.md removing ALL placeholder signatures. Now uses only behavioral descriptions. | AI review HIGH |
| 16 | Orion passes too easily | Fixed | Added \expandafter | Eval Run 1 |
| 17 | Missing \fi detection | Improved | MacroExpander depth tracking | Agent failure point |
| 18 | package-lock.json in solver diffs | Fixed | Dockerfile removes it | Eval Run 1 |
| 19 | Division: three-line conditional | **Fixed v11** | Replaced with `Math.trunc(current / divisor)` | Reviewer v4 |
| 20 | \newif form not explicit | **Fixed v12** | Added "takes a control sequence of the form `\if` followed by a name" | Reviewer v5 |
| 21 | Remove (not \ifcase) hint | **Fixed v13** | Removed parenthetical — forces agents to infer from "boolean conditional" | Reviewer guidance |
| 22 | Multi-line format too scannable | **Fixed v14** | Tightened to dense paragraph — Run 5 (dense) 1/12 vs Run 6 (multi-line) 3-4/12 | Reviewer last resort |

## Submission Stats
- **Attempt**: 14
- **Date**: 2026-03-28
- **Test Count**: 146
- **Solution Files**: 6
- **On base code**: 0/146 pass (all fail) ✅
- **On solution code**: 146/146 pass + 601/601 base pass ✅

## Attempt History

### Attempt 1 (v1) — REJECTED
- Single-file in src/macros.ts, 64 tests, 3/7 pass
- **Reviewer**: Solution patch is a single file update

### Attempt 2 (v2-v5) — REJECTED
- 4-file architecture, 105 tests, 1/12 pass (1 Vega, 0 Orion, 0 Nova)
- **Reviewer**: Agents still solving in 2 source files + creating test files

### Attempt 3 (v6-v7) — REJECTED
- Added register primitives, defineFunction architecture, 6 source files
- 144 tests, 3/12 pass (3 Vega — too high)
- **Reviewer v3**: 7 tests pass on base, \unless missing \ifcase, meta.md formatting, \ifx underdefined

### Attempt 4 (v8) — Submitted
- Fixed all reviewer v3 issues: behavior guards, \unless\ifcase, backticks, \ifx clarity
- Also fixed AI review: repeated "optional by", \ifx param-structure test
- 145 → 146 tests, 0/146 pass on base

### Attempt 5 (v9)
- Fixed meta.md angle brackets → curly braces (reviewer comment about `\` being ignored)
- **CRITICAL FIX**: Restored \ifdim specification that was incorrectly removed by AI review suggestion
  - Agent eval showed "Ambiguous Task" — 8/146 \ifdim failures because spec said nothing about dimensions

### Attempt 6 (v10 — current)
- **HIGH FIX**: Removed ALL brace-style placeholder signatures from meta.md
  - Curly braces `{number}`, `{value}`, etc. were misread as TeX brace syntax by AI review
  - Rewrote to use only behavioral descriptions without any pseudo-syntax
- Verified all reviewer v3 changes still intact: \ifx clarity, \unless boolean, backticks, \ifdim spec
- 146 tests, 1016 LOC, 6 source files

## Key Learnings
- **NEVER remove spec details based on AI "redundancy" suggestions** — \ifdim is NOT like \ifnum
- **NEVER use placeholder syntax** — both `<angle>` and `{curly}` cause markdown/TeX confusion. Use plain English behavioral descriptions instead.
- Error tests MUST include a positive behavior guard first
- `\ifx` must specify comparison semantics precisely: macro content equality vs primitive identity
- `defineFunction` vs `defineMacro` is the strongest architectural constraint for multi-file enforcement
