# cliffy-command-aliases — Evaluation Results

## Run 1 — 0/12 pass

| Agent | Evaluator | Verdict | Msgs | Files | Failed Tests | Failure Reason |
|-------|-----------|---------|------|-------|--------------|----------------|
| Vega | Vega | FAIL_MISSED_REQUIREMENT | 165 | 6 | ALL (TS2305) | CommandError not exported from mod.ts |
| Vega | Orion | FAIL_TEST_MISMATCH | 195 | 6 | ALL (TS2305) | CommandError not exported from mod.ts |
| Vega | Vega2 | FAIL_TEST_MISMATCH | 214 | 6 | ALL (TS2305) | CommandError not exported from mod.ts |
| Vega | Orion2 | FAIL_INTEGRATION_ERROR | 183 | 6 | ALL (TS2305) | CommandError not exported from mod.ts |
| Vega | Orion3 | FAIL_INTEGRATION_ERROR | 188 | 5 | ALL (TS2305) | CommandError not exported + registry semantics |
| Orion | Vega | FAIL_TEST_MISMATCH | 71 | 6 | ALL (TS2305) | CommandError not exported + clearRegisteredAliases clears globals |
| Orion | Orion | FAIL_UNDOCUMENTED_REQUIREMENT | 81 | 6 | ALL (TS2305) | CommandError not exported from mod.ts |
| Nova | Vega1 | FAIL_TEST_MISMATCH | 145 | 6 | ALL (TS2345) | original typed string not string[] |
| Nova | Vega2 | FAIL_TEST_MISMATCH | 256 | 6 | ALL (TS2305+TS2345) | CommandError not exported + original string not string[] |
| Nova | Vega3 | FAIL_TEST_MISMATCH | 171 | 5 | ALL (TS2305+TS2345) | CommandError not exported + original string not string[] |
| Nova | Orion1 | FAIL_INTEGRATION_ERROR | 201 | 6 | ALL (TS2305+TS2345) | CommandError not exported + original string + size getter not method |
| Nova | Orion2 | FAIL_INTEGRATION_ERROR | 260 | 6 | ALL (TS2305+TS2345) | CommandError not exported + original string not string[] |

**Root causes:**
- 12/12: CommandError not exported from mod.ts (description said "the three error types", agents took literally)
- 4/12: original typed as string instead of string[] (type unspecified in description)
- 1/12: size as getter not method
- 1/12: clearRegisteredAliases clearing globals too
- 1/12: registry not reflecting inherited global aliases

---

## Run 4 — 3/11 pass

| Agent | Evaluator | Verdict | Msgs | Files | LOC | Failed Tests | Failure Reason |
|-------|-----------|---------|------|-------|-----|--------------|----------------|
| Vega | Vega | PASS_LEGITIMATE | 181 | 6 | -- | none | Full implementation: _alias.ts + error types + command integration + help + exports |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 178 | 6 | -- | 1/51 | clearRegisteredAliases clears globals (clearLocal() removes both local and global) |
| Vega | Vega2 | PASS_LEGITIMATE | 183 | 6 | -- | none | Full implementation: AliasRegistry + 3 error types + command + help + exports |
| Vega | Orion2 | FAIL_MISSED_REQUIREMENT | 181 | 6 | -- | 1/51 | clearRegisteredAliases clears globals (setLocalAliases(this.cmd, []) drops globals) |
| Vega | Orion3 | FAIL_MISSED_REQUIREMENT | 174 | 6 | -- | 2/51 | clearRegisteredAliases + cancelled chain still appended cancelled alias name |
| Orion | Vega | FAIL_MISSED_REQUIREMENT | 65 | 6 | -- | 1/51 | Empty expansion validated at parse time not registration time (addAlias accepts [] then throws later) |
| Orion | Orion | PASS_LEGITIMATE | 68 | 6 | -- | none | End-to-end implementation, all behaviors correct |
| Nova | Vega1 | FAIL_MISSED_REQUIREMENT | 115 | 3 | -- | COMPILE (8 TS errors) | Missing mod.ts exports + size getter not method + help generator not updated |
| Nova | Vega2 | FAIL_MISSED_REQUIREMENT | 280 | 6 | -- | 1/51 | clearRegisteredAliases calls Map.clear() removing all including globals |
| Nova | Vega3 | FAIL_EARLY_TERMINATION | 0 | 0 | 0 | all | 0 tokens generated, 0 files changed, no output |
| Nova | Orion1 | FAIL_MISSED_REQUIREMENT | 77 | 6 | -- | 4/51 | clearRegisteredAliases + getLastAliasExpansion stability + cancelled flag not set |
| Nova | Orion2 | FAIL_EARLY_TERMINATION | 6 | 0 | 0 | all | Read codebase only, no edits, empty patch |

**Run 4 summary:**
- Pass rate: 3/11 (27%) -- Hard difficulty confirmed
- Dominant failure: clearRegisteredAliases preserving globals missed by 5/8 failing agents
- 2x FAIL_EARLY_TERMINATION (both Nova agents)
- 1x orionVega fail: edge case of validation timing (registration vs parse time) -- near miss at 50/51
- 0 baseline regressions across all 11 agents

---

## Run 5 — 2/11 pass (SUBMITTED WITH BYPASS)

| Agent | Evaluator | Verdict | Msgs | Files | Duration | Failed Tests | Failure Reason |
|-------|-----------|---------|------|-------|----------|--------------|----------------|
| Vega | Vega | FAIL_WRONG_LOGIC | 213 | 6 | 17m31s | 5/51 | globalAddAlias/globalOnAliasExpand fails for separately-created subcommands; clearRegisteredAliases removes globals; getLastAliasExpansion incomplete |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 185 | 9 | 18m19s | 5/51 | clearRegisteredAliases clears globals; local alias dropped on subcommand attachment; local-over-global precedence broken; multilevel inheritance |
| Vega | Vega2 | FAIL_INTEGRATION_ERROR | 131 | 8 | 16m | COMPILE (TS6234) | AliasRegistry.size implemented as getter, called as method |
| Vega | Orion2 | FAIL_MISSED_REQUIREMENT | 240 | 6 | 21m34s | 2/51 | hasRegisteredAlias triggers stack overflow on command-alias path; cancelled alias included in chain |
| Vega | Orion3 | FAIL_MISSED_REQUIREMENT | 144 | 8 | 15m20s | 1/51 | getLastAliasExpansion().expanded mutated by later parser (array ref not snapshot) |
| Orion | Vega | FAIL_KNOWLEDGE_GAP | 77 | 6 | 10m46s | COMPILE (TS2345 x6) | AliasExpandCallback typed boolean not boolean|void -- callbacks returning void fail type check |
| Orion | Orion | PASS_LEGITIMATE | 94 | 7 | 34m45s | 0/51 | Full implementation -- all 51 tests pass |
| Nova | Vega1 | FAIL_MISSED_REQUIREMENT | 145 | 5 | 15m43s | 1/51 | clearRegisteredAliases calls aliases.clear() removing globals |
| Nova | Vega2 | FAIL_WRONG_LOGIC | 188 | 5 | 21m55s | 3/51 | clearRegisteredAliases clears globals; chain includes cancelled alias; depth increments before callback |
| Nova | Vega3 | FAIL_INTEGRATION_ERROR | 107 | 5 | 13m58s | COMPILE (TS2353+TS6234) | handlers array type mismatch; size getter not method |
| Nova | Orion1 | FAIL_MISSED_REQUIREMENT | 204 | 6 | 18m46s | 1/51 | clearRegisteredAliases clears globals (calls aliases.clear()) |
| Nova | Orion2 | FAIL_INTEGRATION_ERROR | 197 | 5 | 32m44s | COMPILE (TS2305+TS6234) | CommandError not exported; size as getter |

**Run 5 summary:**
- Pass rate: 1/11 (9%) -- orionOrion only; hard difficulty confirmed
- Bypass accepted: "94 Messages very close to 100. Otherwise, Problem is complex enough and well described."
- Dominant failure: clearRegisteredAliases clears globals -- 5/11 agents (novaVega1, novaVega2, novaOrion1, vegaOrion, vegaVega)
- 3/11 compile failures: size as getter (vegaVega2, novaVega3, novaOrion2) and callback type (orionVega)
- All baseline tests passed across all agents that ran
- orionVega FAIL_KNOWLEDGE_GAP on AliasExpandCallback type (boolean vs boolean|void) -- evaluator says standard JS pattern
