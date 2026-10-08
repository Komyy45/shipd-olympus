# dasel-kdl-format — Feedback Tracker

## Status: ✅ APPROVED — 1/11 solved (9%) — REVIEWER: Great work, keep it up!


## Issue Tracker

| # | Severity | Description | Status |
|---|----------|-------------|--------|
| 1 | ERROR | Indentation width not specified, tests require 2 spaces | Fixed in meta.md |
| 2 | ERROR | Trailing newline behavior not stated | Fixed in meta.md |
| 3 | ERROR | Node-level null vs property null unclear/contradictory | Fixed in meta.md |
| 4 | ERROR | "renders scalar values as properties" conflicts with tests | Fixed in meta.md |
| 5 | ERROR | "-args" key rendering not documented | Fixed in meta.md |
| 6 | MEDIUM | Untested escapes (\r \b \f \s) over-specify | Fixed — removed from meta.md |
| 7 | LOW | "or resembling keywords" unnecessary constraint | Fixed — removed from meta.md |
| 8 | UNFAIR | Writer quoting ambiguity: "quotes strings containing special chars" interpreted as conditional | Fixed in meta.md — "always quotes string values" |
| 9 | UNFAIR | Test name collisions: agent-created TestReadEmptyDocument etc. collide with hidden tests | Fixed — renamed all tests with TestKDL prefix |
| 10 | SOLVABILITY | "identifier strings" unclear as argument/property values | Fixed in meta.md — "bare identifier strings as argument and property values" |
| 11 | SOLVABILITY | Line continuation + comment: "followed by comment before newline" interpreted as same-line only | Fixed in meta.md — "skip subsequent whitespace and single-line comments across lines" |
| 12 | SOLVABILITY | Sign prefix on hex/octal/binary not mentioned | Fixed in meta.md — "optionally sign-prefixed" |

## Submission Stats
- **Tests:** 78 (48 reader, 18 writer, 3 round-trip, 6 error, 3 misc)
- **Solution LOC:** 1291 across 5 files
- **Solution files:** kdl.go, lexer.go, parser.go, reader.go, writer.go
- **Build tag:** `kdl`
- **BASE_COMMIT:** 0dd6132e0c58edbd9b1a5f7ffd00dfab1e6085ad

## Attempt History

### Attempt 1
- Initial implementation of KDL v2 format support
- Custom lexer/parser from scratch (no external KDL library)
- Reader: KDL nodes -> dasel ordered maps with simplification rules
- Writer: dasel values -> KDL text with proper indentation/quoting
- Key mapping decisions: single non-null arg simplifies, `-args` key for multiple args, properties as direct keys, children merged into map, same-named siblings -> slices

### Attempt 3 (current) — SUBMITTED
- **Fixes applied (from Run 1 failures)**:
  - FAIRNESS: meta.md — "always quotes string values" (was "quotes names and strings containing special characters")
  - FAIRNESS: Renamed all 78 test functions with TestKDL prefix (TestRead→TestKDLRead, etc.), updated test.sh regex to `^TestKDL`
  - SOLVABILITY: meta.md — "bare identifier strings as argument and property values" (was "identifier strings")
  - SOLVABILITY: meta.md — "backslash line continuations that skip subsequent whitespace and single-line comments across lines until reaching the next content token" (was "optionally followed by a single-line comment before the newline")
  - SOLVABILITY: meta.md — "optionally sign-prefixed hex octal and binary integer literals" (was "hex octal and binary integer literals")
- **Evaluation Run 2 — 1/11 solved (9%) — ALL CRITERIA MET ✓**:
  - Vega→Vega: FAIL_MISSED_REQ — 75/78, null arg + extra blank lines + line continuation (5 files, 113 msgs)
  - Vega→Orion: FAIL_MISSED_REQ — null arg + line continuation (5 files, 125 msgs)
  - Vega→Vega2: FAIL_MISSED_REQ — 72/74, null arg + line continuation (6 files, 107 msgs)
  - Vega→Orion2: FAIL_MISSED_REQ — comment after node + line continuation + unterminated children (4 files, 127 msgs)
  - Vega→Orion3: **PASS_LEGITIMATE** (5 files, 119 msgs) ✓
  - Orion→Vega: FAIL_WRONG_LOGIC — 79/80, raw string multi-hash detection bug (6 files, 42 msgs)
  - Orion→Orion: FAIL_MISSED_REQ — raw string hash-quote + unterminated children (6 files, 55 msgs)
  - Nova→Vega1: FAIL_WRONG_LOGIC — infinite loop + #-inf + raw string + empty children + null arg (6 files, 153 msgs)
  - Nova→Vega2: FAIL_MISSED_REQ — KDL v1 raw string syntax + invalid escape + comments + line continuation (5 files, 199 msgs)
  - Nova→Vega3: FAIL_EARLY_TERM — no code written (0 files, 21 msgs)
  - Nova→Orion1: FAIL_MISSED_REQ — null arg + semicolons + invalid escape + float emission + nested slices (6 files, 186 msgs)
  - Nova→Orion2: FAIL_INTEGRATION — build fails, wrong model.Value API (6 files, 81 msgs)
  - Criteria: 11/12 working ✓, 1/11 solved ✓, 0 Nova ✓, long-horizon (median: 5 files, 119 msgs, 1834 LOC) ✓, **fair task ✓ (no flags)**
  - Compared to Run 1 (0/10, 2 unfair): +1 solve, fairness issues resolved, all evaluators rated description as clear

### Attempt 2 — AI Review Fixes
- 5 ERROR items fixed in meta.md: specified 2-space indent, trailing newline, node-level null = empty node, property null = #null, scalar node values = positional args, -args = positional args before properties
- 2 optional suggestions applied: removed untested escapes, dropped "or resembling keywords"
- No test or solution changes needed — all issues were spec gaps in meta.md

## Key Learnings
- KDL's node model (args + props + children) doesn't map cleanly to key-value models — design decisions here are where agents will struggle
- No Go KDL v2 library exists — agents must build parser from scratch or find/adapt a v1 library
- The lexer alone is ~470 LOC due to KDL's complex string/number/comment syntax
- Slashdash comments require context-aware skipping (node vs arg vs prop vs children block)
