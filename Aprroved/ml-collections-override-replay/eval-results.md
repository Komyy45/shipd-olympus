# eval-results — ml-collections-override-replay

Per-agent table per batch: agent, evaluator, verdict, messages, files touched, LOC, failed test NAMES,
failure reason, one-line approach note.

## Batch 1 (2026-09-25, 3x Nova, description P13, 70 tests) — 0/3 pass

Messages: not recorded (the trajectories only keep the final summary). Patches saved in
`agent-runs/b1-nova{1,2,3}.patch`. Every evaluator marked the description clear, the tests
deterministic and the failures fair (FAIL_MISSED_REQUIREMENT, "challenging").

| Run | Evaluator | Verdict | Files | Added lines | New tests failed | Failed tests | Approach |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nova #1 (Nova_Nova_3) | Nova | FAIL_MISSED_REQUIREMENT | 4 (incl. docs + own test) | 790 | 6/70 | testComputedListIsOverriddenWhole, testContainersSharedByReferenceAreWalkedThroughTheFirstField, testFollowerComesBeforeLaterFields, testNestedConfigSharedByReference, testSharedPlaceholderDataclassIsBuiltOnce, testDataclassFlag | slot list + stable topological sort; every stored FieldReference treated as one whole field; loaded snapshot lost the `build` from the command line |
| Nova #2 (Nova_Nova_2) | Nova | FAIL_MISSED_REQUIREMENT | 3 (incl. own test) | 1159 | 7/70 | testKeysThatAreNotIdentifiers, testComputedListIsOverriddenWhole, testContainersSharedByReferenceAreWalkedThroughTheFirstField, testFollowerComesBeforeLaterFields, testNestedConfigSharedByReference, testSharedPlaceholderDataclassIsBuiltOnce, testFileFlagWorksFromTheLoadedFile | same reference model; path writer used `isidentifier()` only, so `names.class`; sources pulled ahead of earlier fields |
| Nova #3 (Nova_Nova_1) | Nova | FAIL_MISSED_REQUIREMENT | 4 (incl. config_path + own test) | 950 | 9/70 | testComputedListIsOverriddenWhole, testContainersSharedByReferenceAreWalkedThroughTheFirstField, testFollowerComesBeforeLaterFields, testNestedConfigSharedByReference, testSharedPlaceholderDataclassIsBuiltOnce, testAddedNestedConfigUnderNewOnlyMode, testContainerKindChangeUnderAlwaysMode, testTopLevelKeyThatIsNotAnIdentifier, testFileFlagWorksFromTheLoadedFile | dependency-first DFS; stored FieldReference = whole field; compared parser output before the field converted it; rejected an unchanged non-identifier key |

### Recurrence (why it is 0/3)

| Miss | Runs | Root cause seen in the patches |
| --- | --- | --- |
| Container held by a plain reference emitted whole (`decoder` instead of `decoder.x`, `nums` instead of `nums[0]`) | 3/3 | none of them noticed that `get_ref` / `get_oneway_ref` turn the SOURCE field into a stored FieldReference too, so every reference was treated as atomic; their own tests only used scalar references |
| Follower not right after its sources (`a_source, b_plain, c_follower`) | 3/3 | plain stable topological sort; in the file-flag case 2/3 hoisted the source (`width`) ahead of an earlier field instead of moving only the follower |
| Keyword mapping key written as `names.class` | 1/3 | path writer checked `isidentifier()` but not keywords |
| Parser output compared before the field stored it (dict -> ConfigDict) | 1/3 | compared `parser.parse(text)` with the target |
| `get_overrides` lost the command-line `build` | 1/3 | snapshot did not survive the in-place overrides |

Response: hints woven into the description (P14), no test or solution change. See feedback.md P14.

## Batch 2 (2026-09-26, 10x Nova on the hinted description, 70 tests) — platform 2/10, replay on 71 tests 0/10

All ten saw the hinted description (P16 wording), not the P20 `=` sentence. Replay = each agent's
`solution-patch.patch` + local test.patch (71 tests) on a fresh checkout of BASE; it reproduces the
platform's 70-test results exactly, and no run regresses the base suite (Windows `testFlagfile`
aside). Patches kept: agent-runs/b2-nova{4,5,7,8}.patch.

| Folder | Run | Platform (70) | Replay (71) | Failed on 71 (besides the new `=` test) |
| --- | --- | --- | --- | --- |
| Nova_Nova_5 | Nova #3 | PASS 70/70 | FAIL 70/71 | none; refuses keys with `=` or whitespace as unusable |
| Nova_Nova_7 | Nova #1 | PASS 70/70 | FAIL 70/71 | none; writes subscripts with raw `repr` |
| Nova_Nova_4 | Nova #4 | 69/70 | 69/71 | testTopLevelKeyThatIsNotAnIdentifier |
| Nova_Nova_8 | Nova #3 | 69/70 | 69/71 | testSharedPlaceholderDataclassIsBuiltOnce |
| Nova_Nova_6 | Nova #2 | 68/70 | 68/71 | testComputedListIsOverriddenWhole, testTopLevelKeyThatIsNotAnIdentifier |
| Nova_Nova_9 | Nova #2 | 68/70 | 68/71 | testNestedFollowerOfTopLevelField, testOptionalDataclassSetToNoneInAlwaysMode |
| Nova_Nova_2 | Nova #6 | 67/70 | 67/71 | testOptionalFieldWithARegisteredParser, testTopLevelKeyThatIsNotAnIdentifier, testExplicitDataclassTarget |
| Nova_Nova_3 | Nova #5 | 66/70 | 66/71 | testEnumAndBooleanFields, testSharedPlaceholderDataclassIsBuiltOnce, testFieldsInDeclarationOrder, testExplicitDataclassTarget |
| Nova_Nova_1 | Nova #7 | 63/70 | 63/71 | 7 (nested/whole replacement, registered parsers, explicit dataclass target, placeholder build) |
| Nova_Nova_10 | Nova #1 | 42/70 | 42/71 | 28 (broad) |

- `testNestedKeyContainingAnEqualsSign` fails in 10/10: universal miss, as expected for agents that
  never saw the `=` sentence. Both platform passers are false positives under T4.
- Hints worked on the batch-1 misses: the reference-held container and follower-order tests, failed
  3/3 before, now fail in only 1-3 of 10 runs.
