# cliffy-command-aliases -- Feedback Tracker

## Status: ✅ APPROVED | Quality Score: 6/7

## Problem Summary
Command alias rewriting system for cliffy CLI framework — compound aliases, conditional resolution, recursive cycle detection, global alias propagation, help integration, expansion hooks, bidirectional conflict detection, useRawArgs interaction, multi-level inheritance.

## Submission Stats
- **Tests:** 51 tests in alias_rewriting_test.ts
- **Solution LOC:** 492 insertions across 6 files
- **Files touched:** command/alias.ts (new), command/command.ts, command/types.ts, command/_errors.ts, command/help/_help_generator.ts, command/mod.ts
- **meta.md:** 491 words
- **Bypass message:** "94 Messages very close to 100. Otherwise, Problem is complex enough and well described."

## Issue Tracker

| # | Issue | Status | Fix Applied | Attempt |
|---|-------|--------|-------------|---------|
| 1 | Fail mismatch: removeAlias return type undocumented | ✅ Fixed | Documented boolean return in meta.md | Pre-sub |
| 2 | Fail mismatch: getAlias return undefined undocumented | ✅ Fixed | Documented in meta.md | Pre-sub |
| 3 | Fail mismatch: hasRegisteredAlias vs command alias distinction | ✅ Fixed | Documented in meta.md | Pre-sub |
| 4 | Fail mismatch: clearRegisteredAliases local-only undocumented | ✅ Fixed | Documented in meta.md | Pre-sub |
| 5 | Fail mismatch: error types extend CommandError undocumented | ✅ Fixed | Documented in meta.md | Pre-sub |
| 6 | Fail mismatch: alias priority over default command undocumented | ✅ Fixed | Documented in meta.md | Pre-sub |
| 7 | Complexity too easy: estimated 60-80% solve rate | ✅ Fixed | Added 4 cross-cutting concerns | Pre-sub |
| 8 | LOC borderline at 402 | ✅ Fixed | Now 492 LOC across 6 files | Pre-sub |
| 9 | Description: title too long (12 words) | ✅ Fixed | Shortened to 6 words | Review |
| 10 | Description: paragraphs too dense | ✅ Fixed | Broke into shorter sentences | Review |
| 11 | Description: getLastAliasExpansion over-specified | ✅ Fixed | Described observable behavior | Review |
| 12 | Tests: try/catch instead of assertThrows (5 instances) | ✅ Fixed | Converted to assertThrows | Review |
| 13 | Tests: missing hidden-only aliases help test | ✅ Fixed | Added test | Review |
| 14 | Solution: dead code merge() and clearCallbacks() | ✅ Fixed | Removed both methods | Review |
| 15 | Alignment ERROR: error constructor signatures unspecified | ✅ Fixed | Added constructor params to meta.md | Eval-1 |
| 16 | Alignment ERROR: AliasDefinition type/shape unspecified | ✅ Fixed | Added exported type with fields | Eval-1 |
| 17 | Alignment ERROR: AliasRegistry.has()/size()/instanceof unspecified | ✅ Fixed | Documented in meta.md | Eval-1 |
| 18 | Alignment WARNING: error message formats unspecified | ✅ Fixed | Added message substrings to meta.md | Eval-1 |
| 19 | Alignment WARNING: cancellation depth/chain semantics unspecified | ✅ Fixed | Documented in meta.md | Eval-1 |
| 20 | Alignment WARNING: getLastAliasExpansion undefined cases unspecified | ✅ Fixed | Documented empty args/useRawArgs | Eval-1 |
| 21 | Quality WARNING: help tests don't verify expansion/description text | ✅ Fixed | Added content assertions | Eval-1 |
| 22 | Description MEDIUM: redundant multi-level qualifier | ✅ Fixed | Trimmed | Eval-1 |
| 23 | Description MEDIUM: redundant default command explanation | ✅ Fixed | Trimmed | Eval-1 |
| 24 | Description LOW: redundant "as if not registered" | ✅ Fixed | Trimmed | Eval-1 |
| 25 | Word count 512 (over 500 target) | ✅ Fixed | Trimmed to 488 | Eval-2 |
| 26 | Alignment WARNING: getLastAliasExpansion properties not named | ✅ Fixed | Named exact properties | Eval-2 |
| 27 | Alignment WARNING: addAlias options shape unspecified | ✅ Fixed | Added when/description/hidden | Eval-2 |
| 28 | Alignment WARNING: clearRegisteredAliases globals clarification | ✅ Fixed | Changed to "all global aliases" | Eval-2 |
| 29 | Description MEDIUM: conflict section redundancy | ✅ Fixed | Merged bidirectional clause | Eval-2 |
| 30 | Description LOW: undefined-return examples | ✅ Fixed | Removed examples | Eval-2 |
| 31 | AGENT FAIL: CommandError not exported from mod.ts (12/12 agents) | ✅ Fixed | Added CommandError to export list in meta.md | Eval-3 |
| 32 | AGENT FAIL: original typed as string not string[] (Nova agents) | ✅ Fixed | Specified string array types for original/expanded/chain | Eval-3 |
| 33 | [REV2] Empty expansion timing ambiguous -- agent could validate at parse time | ✅ Fixed | Changed to "Registering an alias with an empty expansion array throws" in meta.md | Attempt 5 |
| 34 | [REV2] AliasRegistry.validate() dead method -- never called, conflict check is inline in addAlias/globalAddAlias | ✅ Fixed | Removed validate() from alias.ts | Attempt 5 |
| 35 | [REV2] AliasRegistry unused methods: getVisible(), getMaxDepth(), getLastExpansion() -- not in spec | ✅ Fixed | Removed all 3 from alias.ts | Attempt 5 |
| 36 | [RUN5] clearRegisteredAliases clears globals -- 5/11 agents called aliases.clear() instead of filtering non-globals | 🔵 Observed | Description says "preserving all global aliases" but agents still fail; candidate for next fix |
| 37 | [RUN5] AliasRegistry.size as getter not method -- 3/11 agents (vegaVega2, novaVega3, novaOrion2) | 🔵 Observed | Description uses size() notation but agents implement as getter; candidate for next fix |
| 38 | [RUN5] AliasExpandCallback type boolean not boolean|void -- orionVega FAIL_KNOWLEDGE_GAP | 🔵 Observed | "Returning false" implies void=continue but type not explicit; candidate for next fix |
| 39 | [RUN5] getLastAliasExpansion().expanded mutated by parser -- vegaOrion3 (array ref not snapshot) | 🔵 Observed | Description says "string array after expansion" but not "snapshot"; candidate for next fix |
| 40 | [RUN5] cancelled alias included in chain -- vegaOrion2, novaVega2 | 🔵 Observed | Description doesn't say chain excludes cancelled steps |

## Attempt History

### Eval Round 4 -- Agent run: 3/11 pass -- SUBMITTED
**Results:** 3/11 agents passed. Hard difficulty confirmed.
- **Passes (3/11):** vegaVega (14m, 6 files, 181 msgs), vegaVega2 (13m, 6 files, 183 msgs), orionOrion (9m, 6 files, 68 msgs)
- **Fails (8/11):**
  - vegaOrion: 50/51 -- clearRegisteredAliases clears globals (explicit requirement missed)
  - vegaOrion2: 50/51 -- clearRegisteredAliases clears globals (same)
  - vegaOrion3: 49/51 -- clearRegisteredAliases + cancelled expansion chain still appended
  - orionVega: 50/51 -- empty expansion validated at parse time, not registration time
  - novaVega1: COMPILE -- missing mod.ts exports (AliasRegistry, CommandError, error types) + size getter not method + help generator not updated
  - novaVega2: 50/51 -- clearRegisteredAliases clears globals (Map.clear() instead of filtering)
  - novaVega3: FAIL_EARLY_TERMINATION -- 0 tokens, 0 files, no output
  - novaOrion1: 47/51 -- clearRegisteredAliases + getLastAliasExpansion stability + cancelled flag
  - novaOrion2: FAIL_EARLY_TERMINATION -- 0 files, 6 msgs, read only
- **Primary failure mode:** clearRegisteredAliases preserving globals (7/11 failing agents hit this)
- **All baseline tests passed across 100% of agents**

### Attempt 5 (2026-04-04) -- Reviewer feedback fixes
- **meta.md**: Clarified empty expansion error timing: "Registering an alias with an empty expansion array throws AliasExpansionError..." (was ambiguous "Empty expansion arrays throw...")
- **solution**: Removed `validate()` from AliasRegistry -- dead method, conflict checking is already inline in addAlias/globalAddAlias in command.ts
- **solution**: Removed `getVisible()`, `getMaxDepth()`, `getLastExpansion()` from AliasRegistry -- unused externally, not in spec, add maintenance burden
- **solution**: Removed now-dead imports: AliasConflictError, Command type, deno-lint-ignore directive
- **test results**: 51/51 new pass, 49/49 base pass
- **Patches**: Regenerated solution.patch against BASE_COMMIT (365 lines -> 595 with alias.ts)

### Eval Round 5 (Run 5) — Agent run: 2/11 pass — SUBMITTED WITH BYPASS
**Bypass message:** "94 Messages very close to 100. Otherwise, Problem is complex enough and well described."
**Results:** 2/11 pass (orionOrion PASS_LEGITIMATE, potentially orionVega — see eval-results.md Run 5)
- **vegaVega (46/51):** globalAddAlias/globalOnAliasExpand fails for separately-created subcommands (parent-linking at init vs dynamic at parse time); clearRegisteredAliases removes globals; getLastAliasExpansion incomplete
- **vegaOrion (46/51):** clearRegisteredAliases clears globals; subcommand local alias dropped on attachment; local-over-global precedence broken
- **vegaVega2 (COMPILE):** AliasRegistry.size as getter, called as method -- TS6234
- **vegaOrion2 (49/51):** hasRegisteredAlias command-alias path → stack overflow (RangeError); cancelled alias included in chain
- **vegaOrion3 (50/51):** getLastAliasExpansion().expanded mutated by parser (array ref not snapshot)
- **orionVega (COMPILE):** AliasExpandCallback type: boolean instead of boolean|void -- 6 TS errors in test callbacks returning void
- **orionOrion (51/51):** PASS_LEGITIMATE ✅ (34m45s, 7 files, 94 msgs)
- **novaVega1 (50/51):** clearRegisteredAliases clears globals (calls aliases.clear())
- **novaVega2 (48/51):** clearRegisteredAliases clears globals; cancelled alias in chain; depth before callback
- **novaVega3 (COMPILE):** array type mismatch (handlers typed as AliasExpandHandler[] but push objects); size getter not method
- **novaOrion1 (50/51):** clearRegisteredAliases clears globals
- **novaOrion2 (COMPILE):** CommandError not exported; size as getter
- **Dominant failure:** clearRegisteredAliases clears globals (5/11 agents) -- description says "preserving all global aliases" but agents use `.clear()` on the map
- **All baseline tests passed across 100% of started agents**

### Eval Round 3 — Agent run: 0/12 pass, two meta.md gaps
**Results:** 0/12 agents passed. All failed at TypeScript compilation.
- **Root cause 1 (12/12):** `CommandError` not exported from mod.ts. Meta.md said "AliasRegistry and the three error types" — agents exported exactly that, omitting `CommandError`. Verdicts: FAIL_TEST_MISMATCH (6), FAIL_INTEGRATION_ERROR (4), FAIL_MISSED_REQUIREMENT (1), FAIL_UNDOCUMENTED_REQUIREMENT (1).
- **Root cause 2 (Nova 4/12):** `original` property typed as `string` instead of `string[]`. Meta.md named the property but never specified it was an array.
- **Fixes:** Added `CommandError` to export list, specified string array types for original/expanded/chain with parenthetical type annotations.
- **Secondary issues found:** clearRegisteredAliases clearing globals (Orion), size as getter not method (Nova), missing global alias registry reflection.

### Eval Round 2 — Word count + alignment WARNING fixes
All checks passed (no errors). 3 alignment WARNINGs + word count warning.
- **meta.md**: Named getLastAliasExpansion return properties explicitly, added options shape {when, description, hidden}, clarified clearRegisteredAliases preserves ALL globals, trimmed conflict/undefined redundancy. 512→488 words.
- Passed checks: quality (OK), description content (OK with optional suggestions), alignment (WARNING only)

### Eval Round 1 — Alignment ERROR/WARNING fixes
Failed check: "Problem and tests are aligned" (interface information ERROR)
- **meta.md**: Added error constructor signatures, AliasDefinition type shape, AliasRegistry.has()/size()/instanceof, error message formats, cancellation semantics, getLastAliasExpansion undefined cases. Trimmed 3 redundant phrases.
- **Tests**: Enhanced help test with expansion text + description text assertions
- Passed checks: quality (OK with warnings), description content (OK with medium suggestions)

### Review Round 1 — Description/Tests/DeadCode fixes
- **meta.md**: Title shortened to 6 words, paragraphs broken into shorter sentences, getLastAliasExpansion de-specified
- **Tests**: 5 try/catch→assertThrows conversions, +1 hidden-only aliases test (51 total)
- **Solution**: Removed dead code merge() and clearCallbacks() (-12 LOC, now 492)

### Pre-submission — Complexity/LOC/Mismatch Hardening
Analysis of approved cliffy submissions revealed:
- 6 fail mismatch risks (undocumented return types, error hierarchy, behavioral semantics)
- Estimated 60-80% solve rate (too easy — pattern-followable, thin wrappers)
- LOC at 402 was borderline

**Fixes applied:**
1. **Bidirectional conflict detection** — command() method now checks if name conflicts with existing alias (agents forget reverse direction)
2. **onAliasExpand / globalOnAliasExpand hooks** — stateful callbacks before each expansion step with cancel semantics (kills Orion)
3. **useRawArgs skips alias resolution** — cross-cutting interaction with existing feature
4. **Multi-level global inheritance** — collectAncestorAliasRegistry walks full parent chain (grandparent→parent→child)
5. **Local alias shadows global** — local alias takes priority over parent's global alias of same name
6. **Cancelled expansion tracking** — getLastAliasExpansion result includes cancelled flag
7. **meta.md rewritten** — all 50 tested behaviors now documented (392 words)

**Stats after hardening:** 50 tests, 504 LOC, 6 files, 13 cross-cutting tests

### Attempt 1 — Initial Submission
- 37 tests covering: simple/compound/nested aliases, conditional aliases, recursive detection, max depth, conflict detection, empty expansion, runtime management (add/remove/get/has/clear), global alias propagation, noGlobals blocking, help integration, expansion tracking
- Solution: AliasRegistry class, 3 error types, Command integration (12 new methods), parseCommand hook, help generator aliases section
- All 37 new tests pass, all existing tests pass

## Key Learnings
- ctx.unknown array is shared by reference — must .slice() when storing expansion result to prevent mutation by getSubCommand.shift()
- cliffy builder pattern uses this.cmd internal pointer — need .reset() before calling addAlias after .command().action() chain
- Nested subcommand setup requires Command instance pattern (new Command().command("child")) passed to parent .command("sub", instance)
- Bidirectional conflict detection (command→alias check) is a high-value difficulty lever — agents implement alias→command but forget the reverse
- Multi-level global propagation requires walking the full ancestor chain, not just immediate parent
- Stateful expansion callbacks (onAliasExpand) create complex interaction with the resolve loop that trips stateless agents
- useRawArgs cross-cutting test catches agents who put alias resolution in wrong position in parseCommand flow
- Approved cliffy submissions: option-groups 384w/480LOC/17%, middleware 397w/480LOC/30%, prompt-wizard 483w/820LOC — our 392w/504LOC is in range
- **[Run 5]** clearRegisteredAliases is the dominant single failure (5/11) -- description says "preserving all global aliases" but agents call .clear() on the map; distinction between Command.clearRegisteredAliases() and AliasRegistry.clear() is confusing
- **[Run 5]** AliasExpandCallback must be typed boolean|void in TS -- "Returning false cancels" implies void=continue but agents type it as boolean only
- **[Run 5]** getLastAliasExpansion().expanded must be a snapshot (.slice()) -- agents store array reference that gets mutated by parser subcommand shift
- **[Run 5]** cancelled aliases must NOT appear in chain -- description doesn't say this; cancellation logic and chain tracking must be ordered carefully
