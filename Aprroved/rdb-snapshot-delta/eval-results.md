# rdb-snapshot-delta - eval results

Mode: STANDARD (ceiling <=50%, target 3-4/10). Challenge: kh792edsv6b3g5xnswzc52rvs18f0q94.

## Platform checks (2026-09-25 22:15, all green and fresh together, on test.patch 09174f9a)

| Check | Result | Detail |
|---|---|---|
| verifyFairness | PASS | 22 reqs covered, 0 suggestions, 0 unfair, 0 concerns, 0/74 notes flagged |
| solutionQuality | PASS | code_quality 3, comprehensiveness 3, issues 0 |
| descriptionQuality | PASS | 0 blocking / majors / minors / unanchored |
| taskQuality | PASS | 8 pass, 0 fail, 0 uncertain |
| verifyTests | PASS | base passes, 74/74 new fail on clean repo |
| verifySolution | PASS | p2p 49, f2p 74, Harbor oracle passed |
| verifyFlakiness | PASS | 6x consistent with and without the solution |

## Batch 1 - 10 Nova (agent-runs/, suite = 74 tests, test.patch 09174f9a)

Platform rate: **7/10 (70%)** - over the STANDARD ceiling. All runs `description_clear: true`, `tests_deterministic: true`. The bundled trajectory is the 4-step evaluation trajectory, not the solve, so solver message counts are not in the bundle.

| Run | Verdict | Files | +LOC | New tests | Failed tests | Failure reason | Approach / notes |
|---|---|---|---|---|---|---|---|
| Nova 1 | FAIL_MISSED_REQUIREMENT | 4 | 849 | 72/74 | IdenticalDumpsWriteNothing, UnchangedDataAcrossRealEncodings | treats an encoding difference as a change | - |
| Nova 2 | PASS_LEGITIMATE | 3 | 744 | 74/74 | - | - | module keys silently dropped at load |
| Nova 3 | PASS_LEGITIMATE (dissent) | 5 | 960 | 74/74 | - | - | whitelists 5 types; judge-c dissent: old module -> list emits RPUSH with no DEL |
| Nova 4 | PASS_LEGITIMATE | 4 | 805 | 74/74 | - | - | module keys dropped |
| Nova 5 | FAIL_MISSED_REQUIREMENT | 5 | 842 | 71/74 | StreamsAreLeftAlone, StreamsInNewDumpAreLeftAlone, StreamsInOtherDatabasesAreLeftAlone | touches stream keys | - |
| Nova 6 | PASS_LEGITIMATE | 6 | 831 | 74/74 | - | - | module keys dropped |
| Nova 7 | PASS_LEGITIMATE (FP flag, unreviewed) | 5 | 790 | 74/74 | - | - | LTRIM-based list delta; judge #2 FP "empty-list shrink emits LTRIM 0 -1" NOT reproducible (see replay) |
| Nova 8 | PASS_LEGITIMATE | 5 | 828 | 74/74 | - | - | errors on unknown module types |
| Nova 9 | FAIL_MISSED_REQUIREMENT | 6 | 1064 | 70/74 | Set/IntegerSet/LargeSet/ZSet ReplacedEntirelyKeepsExpiration | removes members before adding: emptied key loses its TTL | - |
| Nova 10 | PASS_LEGITIMATE | 5 | 1143 | 74/74 | - | - | errors on unknown module types |

## Local replay of batch 1 against the candidate suite (76 tests; 78 after the fairness round, pushed as 8df49c5c)

Suite = the platform suite + TestSnapshotDeltaModuleKeysMakeWayForNewData (Nova 3 dissent) + TestSnapshotDeltaListReplaySweep (Nova 7 flag class).

| Run | Result | Failing |
|---|---|---|
| Nova 1 | fail 73/76 | IdenticalDumps, RealEncodings, Module |
| Nova 2 | fail 75/76 | Module (WRONGTYPE: RPUSH onto module key) |
| Nova 3 | fail 75/76 | Module (DeltaToAOF errors "unsupported delta type") |
| Nova 4 | fail 75/76 | Module (WRONGTYPE) |
| Nova 5 | fail 72/76 | 3 stream tests + Module |
| Nova 6 | fail 75/76 | Module (WRONGTYPE) |
| Nova 7 | **pass 76/76** | - |
| Nova 8 | fail 75/76 | Module (errors "unsupported delta type") |
| Nova 9 | fail 72/76 | 4 replaced-entirely TTL tests |
| Nova 10 | fail 75/76 | Module (errors "unsupported type") |

**Replay rate: 1/10 (10%)** with the module test; **7/10 (70%)** without it (the list sweep kills nobody).

Fuzz differential (throwaway probe, 150 fixed seeds, all types / TTLs / field TTLs / 4 dbs / list growth+shrink / big keys / type changes / deletions, replay + 100-item limit + unchanged-untouched): reference 0 failures; Nova 2, 3, 4, 6, 7, 8, 10 all 0 failures.

78-test replay (after the CLI/library fairness tests): Nova 7 pass 78/78; Nova 1 also fails the new identical-dumps CLI test; every other run's failures are unchanged. **RATE 1/10.**
