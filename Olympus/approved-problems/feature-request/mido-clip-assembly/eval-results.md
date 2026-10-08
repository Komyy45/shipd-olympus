# eval-results.md — mido-clip-assembly

Repo `mido/mido` @ `7c1de5df224a5f0c602af8158c8fc25497ad351b` · Olympus · STANDARD mode
(ceiling ≤50% pass, design target 3-4/10).

## Local validation matrix

Run from a fresh clone checked out at the base commit, with the shipped patches applied.

| State | `test.sh base` | `test.sh new` |
| --- | --- | --- |
| base + test.patch | **PASS** (126 cases, 0 failures) | **FAIL** (95 cases, 95 failures) |
| base + test.patch + solution.patch | **PASS** (126 cases, 0 failures) | **PASS** (95 cases, 0 failures) |
| base + solution.patch + test.patch (reverse order) | **PASS** (126 cases) | **PASS** (95 cases) |

Both patches reverse-apply cleanly, leaving the tree clean. Base-mode id set is byte-identical with
and without the solution; base and new id sets are disjoint.

Every one of the 95 new tests fails on base with `AttributeError` — a clean runtime failure, since
the test module imports only symbols that exist at the base commit.

## Size

| | |
| --- | --- |
| human-effective LOC | **285** |
| raw added | 441 |
| files | 3 |
| description | **399 words**, 5 body paragraphs |
| hook verdict | under the 430 target and the 400 auto-block — accepted, see `feedback.md` |

## Determinism

| Mode | Runs | Result |
| --- | --- | --- |
| base | 3 | 126 cases, 0 failures, identical every run |
| new | 3 | 95 cases, 0 failures, identical every run |

No clock, RNG, network, filesystem-time, ordering or resource dependence.

## Harness drills (forced, not read)

| Drill | Result |
| --- | --- |
| one real test assertion fails | exit 1, full case count, 1 failure, 0 synthetic, failure carries its own name |
| the test module fails to import | exit 1, every test enumerated as a failure carrying the real diagnostic, XML parses |
| `--output_path` is a directory | exit 1 |
| base mode ignores the new file | 126 cases, no `test_arrange` names |

## Mutation battery (14 of 14 caught)

| Wrong implementation | Tests that caught it |
| --- | --- |
| closing `note_off` at velocity 64 | 8 |
| no dedup at a join | 7 |
| a track read as sitting on port 0 whatever it declares | 4 |
| the percussion channel moved aside like any other | 3 |
| a later file keeping its own tempo, meter and key | 3 |
| `note_on` at velocity zero counted as a strike | 2 |
| strikes held as a set instead of counted | 2 |
| `channel_prefix` meta not counted as naming a channel | 2 |
| channels allocated in descending order of the old channel | 2 |
| a later file weighed by the tempo it opens under only | 2 |
| rescale truncating instead of rounding halves away | 1 |
| concat offsetting by the first track instead of the longest | 1 |
| overlay releasing notes on the pre-move channel | 1 |
| overlay length taken from the last file instead of the longest | 1 |

Two earlier findings from this battery are worth keeping: the overlay release on the pre-move
channel was a **real defect** in the first draft, and a candidate mutation that swapped the bar gap
and the bar alignment was **missed**, which exposed a test claiming to check an unobservable
ordering. Both features have since been cut, but the method is what caught them.

## Easiness red-team (pre-batch, no agent budget spent)

Composite probe: the reference with three shortcuts a reader of the description could plausibly take
at once (strikes held as a set, a later file weighed by its opening tempo alone, the percussion
channel moved aside like any other).

**Result: 88 of 95 pass, 7 fail, so the run fails.** The failures land on two surfaces (overlay 6,
concat 1): the suite is a conjunction, and a near-miss does not slip through.

- Could a single-file shim pass? No — 95 of 95 fail on base and the suite pins exact message
  sequences at exact positions.
- Could a diligent 50-line stub pass more than half? No.
- Are the tests variants of one behaviour? No: two assembly functions over one kernel.
- Does the obvious architecture satisfy every test? No: fourteen plausible implementations were
  written and every one failed.

The residual risk is the **too-hard** side on difficulty, and the **LOC floor** on size.

## Agent runs

No batch has been run yet.

| Batch | Solver | Evaluator | Verdict | Msgs | Files | LOC | Failed tests | Reason | Approach |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — | — |

## Kill-count aggregate

Cluster by SURFACE, not test name: concat layout · join dedup · note closing · overlay layout ·
channel allocation · port allocation · overlay file meta · tempo weighing · resolution and type ·
errors.

## Cut pricing

Bracketing numbers go here before any requirement is changed. Never change a rule without the replay
number that prices it.

## Test-suite growth driven by verifyFairness

Every addition below was demanded by a platform coverage suggestion, and every one is test-only.
`solution.patch` is byte-identical (`2bcbaa2cbcc133a2da3d45119e2f99e4`) across all four rounds, so
none of this was the reference being bent to fit a check.

| Round | Tests | Added | Surface the suggestion named |
| --- | --- | --- | --- |
| 1 | 125 | - | baseline |
| 2 | 125 | - | prose only: the port domain (0 to 15) was an unstated boundary |
| 3 | 136 | +11 | latest-value dedup across all 7 state families; meter and key merge ordering; strike matching on channel AND note; observable oldest-first release order |
| 4 | 141 | +5 | per-channel identity for `program_change` / `pitchwheel` / `aftertouch`; overlay conversion targeting the OPENING result tempo across a first-file tempo change |

The round-4 tempo pair is the only one that discriminates a genuine semantic fork rather than
instrumenting a stated rule. A later file whose converted span weighs 5000000 microseconds lands at
tick 10 when the target is the scalar opening tempo and at tick 15 when the target is read as the
result's piecewise tempo map. Both readings were defensible under the old wording, so the
description was fixed alongside the test.

## Validation at 141 tests

| Cell | Result |
| --- | --- |
| new on base | 141/141 FAIL (AttributeError, collection intact) |
| new with solution | 141/141 PASS |
| base without solution | 126 PASS |
| base with solution | 126 PASS, identical id set |
| order A (test then solution) | clean |
| order B (solution then test) | clean |
| reverse-apply both patches | clean, 0 dirty files |
| flakiness base 3x | 126/0 failures, identical |
| flakiness new 3x | 141/0 failures, identical |
| ruff | exit 0 |
| full repo suite | 267 passing |
| parity | IDENTICAL on test.patch, solution.patch, Dockerfile, description |

## Platform check progression

| Round | verifyFairness | solutionQuality | descriptionQuality | Tests |
| --- | --- | --- | --- | --- |
| 1 | FAIL 1 unfair, 6 sugg | - | - | 125 |
| 2 | PASS 0 unfair, 4 sugg | - | - | 125 |
| 3 | FAIL 2 unfair, 2 sugg | - | - | 136 |
| 4 | FAIL 0 unfair, 3 sugg, 2 concerns | - | - | 141 |
| 5 | FAIL 0 unfair, 1 sugg, 1 partial | - | - | 145 |
| 6 | **GREEN** | FAIL code_quality 2, 1 low | - | 147 |
| 7 | GREEN | FAIL comprehensiveness 1, 1 HIGH | - | 149 |
| 8 | FAIL 2 unfair, 1 sugg | - | - | 149 |
| 9 | **GREEN** | **GREEN** 3/3 3/3 issues 0 | FAIL 3 minors (tone) | 150 |
| 10 | GREEN (fresh) | GREEN (re-ran) | rewritten, pending | 150 |

Rounds 1-5 and 8 were fairness only; the chain stops at the first stage that is not green, so nothing
later was ever paid for against a bundle already known to need an edit.

**Where the defects actually were.** Nine of the eleven fairness findings were coverage or wording
gaps, but two were real bugs in the reference, both found by the platform and neither by my own 14
mutation battery:

1. `overlay_files` decided "is this the first file?" by object IDENTITY in `_Timeline` and by
   POSITION in `_place_files`. `overlay_files([f, f])` therefore moved the second copy to fresh
   channels but skipped its tempo weighing. HIGH severity, caught by solutionQuality.
2. Nothing - the second is a near miss rather than a defect: the half-tie assertion would have
   passed the reference forever while failing any solver that reused mido's own `int(round(...))`
   helper. That is a false positive waiting to happen, and the FP gate would have found it at the
   very end instead of round 8.

**Mechanical gates pre-verified locally** (so the platform run is a formality): BASE_COMMIT 40 chars,
`test.sh` at mode 100755 in test.patch, no `shipd`/`datacurve` markers anywhere, both patches ASCII
unified diff (not UTF-16), 5 deliverables plus the 3 tracking files, Dockerfile on
`olympus-base-python:latest` with `CMD ["/bin/bash"]`, leak scan clean.

## Batch 1 — 10 Nova (4 runs returned), 0/4 pass

| Run | Verdict | Failed | +LINES | Files | Approach |
| --- | --- | --- | --- | --- | --- |
| Nova_1 | FAIL_MISSED_REQUIREMENT | 23 | 2400 | 11 | allocation applied to concat via `_allocate_later_file` |
| Nova_2 | FAIL_MISSED_REQUIREMENT | 19 | 2377 | 12 | allocation applied to concat via `_allocate_tracks` |
| Nova_3 | FAIL_MISSED_REQUIREMENT | 20 | 2381 | 12 | allocation applied to concat via `allocator.allocate(mid)` |
| Nova_4 | FAIL_MISUNDERSTOOD_TASK | 24 | 2437 | 12 | same, plus `key_signature` attribute error |

**0/4 = unsolvable. One root cause, not many.** All four agents applied the port and channel
allocation rules to `concat_files` as well as `overlay_files`. That remaps later files' channels,
which destroys channel identity in concat, which then cascades: per-channel state dedup breaks,
boundary releases land on the wrong channel, and the first assertion of every layout test reports
`channel=1` where `channel=0` was expected.

Every evaluator independently reached the same conclusion, and two named the fix:

- Nova_2: "The allocation rules could be made even clearer by explicitly saying they apply to overlay."
- Nova_4: "the allocation paragraph could be made even more explicit about applying to overlay."

All four rated `description_clear: True`, `tests_deterministic: True`, `difficulty: challenging`, and
all four confirmed the failures correspond to stated behaviour rather than a hidden requirement. So
this was a DISCOVERABILITY problem, not an unfairness problem: the rules were present but their
SCOPE was inferable only from paragraph order.

### Universal misses (all 4 runs), clustered by cause

| Cluster | Tests | Cause |
| --- | --- | --- |
| concat layout | `places_second_file_after_first`, `offset_uses_longest_track` | channels remapped |
| boundary releases | `closes_note_open_at_file_end`, `..._at_last_file_end`, `closes_notes_at_a_join_and_at_the_end` | releases on remapped channels |
| zero-position dedup | `drops_repeated_program/control/pitchwheel/aftertouch/channel_prefix_at_join`, `keeps_changed_program_at_join`, `keeps_state_at_nonzero_position`, `dedup_uses_state_from_previous_body`, `dedup_is_per_track`, `dedup_compares_against_the_latest_body_value`, `dedup_keeps_a_superseded_body_value` | state is keyed per channel, so remapping voids every comparison |
| overlay port output | `emits_one_port_message_per_track`, `drops_a_port_zero_declaration` | agents preserved each file's own `midi_port` messages instead of dropping all and re-emitting one |

Sixteen of the eighteen universal failures trace to the single concat/overlay scope error. The other
two are the port-message rule, whose old wording tied "the files' own dropped" to the "off port 0"
clause, so agents read the dropping as conditional.
