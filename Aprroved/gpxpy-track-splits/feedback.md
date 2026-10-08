**Difficulty mode: STANDARD** (the user selected it at intake on 2026-09-24). Tier: Olympus.
Ceiling <= 50% pass, design target 3-4/10, >= 2 interdependent + misdirecting traps. Every
non-difficulty floor (LOC, files, messages, FP check, flakiness, fairness) is unchanged and binding.

# feedback.md - gpxpy-track-splits

## Intake (2026-09-24)

| Input | Answer |
| --- | --- |
| Repo | "You pick": auto-discover a repo never used locally |
| Tier | Olympus (default, not asked separately) |
| Difficulty mode | STANDARD (explicit user choice) |
| Language | Python |

## Repo selection log

Used set built from the filesystem at pick time (every `Task*/problems`, `Task*/worktrees`,
`Aprroved/`, `rejected/`, the Olympus/Samir/Starter dirs and `d:/shipd`), 342 repo prefixes. Sourcing:
three GitHub topic sweeps (Python, 400-2200 stars, pushed in 2026) plus a curated list, filtered for
licence, activity and the used set.

| Candidate | Result |
| --- | --- |
| pyhocon (535, Apache) | Dropped. The only large gap is HOCON-spec resolution, which is a port of the Lightbend reference (publicly-solved class, TOO-EASY turf/gix law). |
| pretty-midi (1041, MIT) | Maintainer invited a bar/beat PR in #119, but the last commit is 2025-10-08: it fails the 12-month activity gate within two weeks. Dropped. |
| vpype (939, MIT) | Per-path properties already exist on the public `vpype2-sandbox` branch (Gate 7b branch check). Dropped. |
| sqllineage, requests-cache | SQL-tool and RFC-9111 classes, both with sibling reference implementations. Dropped. |
| pytheory, Expression, inline-snapshot, holidays, dishka, cyclopts | Live workstreams (commits every few days, additive functions). Dropped. |
| vdirsyncer, uncertainties, pytransform3d, lizard, json-joy, netaddr, pyfiglet, prettytable | NOASSERTION licence label. Dropped. |
| pokerkit (499), mahjong (490), formulaic (465), plastex (344) | Under 500 stars. Dropped. |
| **tkrajina/gpxpy** (1107, Apache-2.0) | **Picked.** Default branch `dev`, maintainer merged PRs on 2026-09-23. Pure Python, zero runtime dependencies, suite 149 tests in ~2 s. Never used locally. |

Exclusivity (Gate 7b, canonical org = tkrajina/gpxpy): all 135 PRs listed and read by title; issue and
PR searches for split, splits, lap, pace, interval, fastest, best effort, resample, distance, pause.
Nothing implements distance or time splits, efforts, pauses or interpolated positions. Issue #70
(2016) asked for km splits; the maintainer pointed at gpxinfo and did not decline the feature. All 29
branches compared against `dev`: every feature branch is hundreds of commits behind and none touches
splits or efforts. Sibling `tkrajina/gpxgo` has no splits either.

Why this is not a duplicate: no approved or local problem covers GPS track analysis. The closest are
`orb-geofence-visits` (Go, dwell detection against geofences) and `movingpandas-trajectory-stitching`
(joining trajectories). This feature is a distance/elapsed-time timeline over gpxpy's own segment
model, tied by exact sum laws to gpxpy's existing `get_moving_data`, `get_uphill_downhill` and
`get_duration` semantics.

## Attempt history

(see sections below)

### R0 - build (2026-09-24)

Feature: a distance / elapsed-time timeline over gpxpy's own segment model. `get_point_at_distance`,
`get_point_at_time`, `get_splits`, `get_time_splits`, `get_fastest_effort`, `get_farthest_effort`,
`get_pauses` on segment, track and GPX, plus `gpxinfo --splits`. New kernel module
`gpxpy/profile.py`; `get_moving_data` refactored onto the shared pair classifier and
`calculate_uphill_downhill` onto an extracted `geo.smooth_elevations`, so the new figures and the
existing totals come from one chokepoint.

Scope decisions (logged as they were made):
- Distance-only first cut measured 297 human-effective. Added elapsed-time splits on the same
  attribution kernel, point-at-time, farthest effort, split moving/stopped distances, pauses and the
  gpxinfo option: 415 human-effective / 702 raw / 4 files. Stopped 15 short of the ~430 design target
  because every further surface pushes meta.md past the 500-word hard cap (it is 492). Above the 400
  auto-block and far above the 250 sprint floor.
- Elapsed-time results require every point timed and times never going backwards: found by the
  real-file law check (`first_and_last_elevation.gpx` ends earlier than its previous point, and
  `get_duration` is then last-minus-first). Stated in meta.
- Float noise: coordinates give ~1e-10 m noise, so a boundary exactly on a point or a length that is
  an exact multiple could flip between implementations. Every such test takes its value from
  `length_2d` of a prefix (the same sequential sum any sane implementation uses), and no test relies
  on a float tie. One test asserting the start time of an effort that begins exactly at a track join
  was dropped for this reason (the tie between the join candidate and a p-minus-L candidate 6e-10 m
  before it is legitimately won by the earlier one).

Reference verification:
- Law check on every real fixture: splits (250 m, 1 km; 60 s, 900 s) add up to `get_moving_data`
  (time and distance), `get_uphill_downhill`, `length_2d` and `get_duration`: 0 mismatches.
- Independent brute-force oracle (fine subdivision attribution, dense window scans, independent
  first/last-moment time lookup) on random tracks with gaps, standstills, jumps, missing times and
  elevations: 2000 tracks, 0 mismatches after one fix (the last effort candidate ended one ulp past
  the track and fell outside every segment; the window end is now clamped).
- 16 natural-but-wrong variants (zero-distance pairs as stopped, 2D moving test, per-pair climbing,
  unsmoothed climbing, track concatenated through the gap, point-only effort starts, first-moment
  departure, last-moment boundaries, farthest ending at the first position, pauses without still
  steps, gap counted as elapsed, last-moment point lookup, final split at first arrival, duration as
  end minus start, miles ignored, ties to the latest start): every one fails at least one test.
  The first-moment departure variant originally survived through float noise; the fixture was
  reshaped so the best window's end is not a point.

Validation (olympus-base-python, `--network none`, uid 1000):
- base+test: base 149/149 pass, new 79/79 fail (AttributeError on the new API, per test).
- +solution: base 149 pass, new 79 pass. Solution first then tests: same. Both patches reverse-apply
  clean (only the image's own `__pycache__` differs).
- 5x base and new with the solution: identical outcomes and IDs; new-mode ID set identical with and
  without the solution; base/new overlap 0. Suites 2.4 s / 1.6 s; image builds in 16 s, 1.5 GB.
- Crash drill: a syntax error in the solution still yields JUnit XML with a recorded collection
  failure in both modes and exit 2. `--output_path <directory>` exits 4.
- leak_scan clean; no comments added (only the repo's standard licence header on the new module and
  docstrings matching the repo's public-method convention); mypy --strict error count unchanged (16,
  all pre-existing).
- One new test (`gpxinfo` without the option) passed on base; folded into a failing test so all 79
  fail on base.

### R1 - local blind sims + fairness pass (2026-09-24)

Three blind Sonnet runs on the R0 description (details in eval-results.md): 76/80, 77/80, 78/80 on
the final suite, 0/3 full passes, every run a near miss.

Fixes, each a fairness clarification rather than an easing of a designed trap:
- "the last one ends at the last point" -> "ends when the last point was recorded" (2/3 read it as
  the position and reported the arrival time).
- Reference bug: a track with points but no length returned [], contradicting the stated
  `get_duration()` law for a timed standstill-only track. Now one piece; meta states it; a test
  checks the timed and single-point cases.
- "or None where the track has no position" -> "..., as between segments" (1/3 interpolated across
  the gap).
- gpxinfo placement assertion relaxed to "the last non-blank line before the splits is the part's last
  statistic", so printing after the blank separator is also accepted.
- Oracles and law script updated for the one-piece rule and re-run: 0 mismatches.

Final state: 80 tests; meta 495 words (paragraphs 49-98 words, ASCII, no dashes); solution 699 raw /
412 human-effective across 4 files (below the ~430 design target, see R0; blind solvers wrote 621-872
raw, 496 human-effective for sim2, so the reference is not inflated). Linux (WSL, Python 3.12)
matrix: base 149 pass; new 80/80 fail on base; 149 + 80 pass with the solution in both orders;
reverse-apply leaves the base tree byte-identical; 5x identical outcomes and IDs; no base/new overlap.
All 16 mutants still fail at least one test. leak_scan clean.

Environment note: Docker Desktop was quit from its menu during this round (backend log shows
`actionMenuQuit` at 14:50 local), so the final re-validation ran in WSL instead of the container. The
Dockerfile did not change after the full container validation in R0 (build 16 s, image 1.5 GB, offline,
uid 1000).

Next: create the challenge, push, parity, then the check chain (`/olympus-pipeline <id>`). If the
first 10-Nova batch reads over 50%, the cheapest fair hardening is to stop naming the gap rule for
efforts separately (it is already implied by the first paragraph); if it reads 0%, the first cut to
price is `get_farthest_effort`.

### P0 - pipeline start, challenge kh72af5sma00b29vgy5486k6ad8f0nsf (2026-09-24)

- `olympus auth status`: logged in (@youssefelkomy, token valid to 2026-10-13).
- `state.py` unreadable 2x (ETIMEDOUT). Not a platform fault: the machine has no internet
  (LAN 192.168.1.5 / gateway 192.168.1.1 up, but GitHub, shipd.ai and google.com all fail).
  No check was triggered and nothing was pushed; parity not yet run.
- Local gates re-confirmed offline: leak_scan clean; `push_description.py --check` clean (486-word
  body, title/heading stripped). Apply-order matrix, 5x flakiness and reverse-apply were proven on
  Linux in R1 with these exact bytes.
- Artifact md5s: meta.md 99e5e944802f500db7bafac8c391401e, test.patch
  c0c7b224deac779a1aa08630921d3af7, solution.patch 8fe82d18a275f9cb3820e4f32f6ce524, Dockerfile
  56b55e0cc5114ecb7559dd4b4fdc295e.
- Next: once online, run parity; push whatever differs (patches + Dockerfile via `problems edit`,
  description via `push_description.py`), then `run_chain.sh`.

### P1 - verifyFairness round 1: NOT GREEN -> fixed in tests + one description clarification (2026-09-24)

Check said (19 requirements, 0 unfair, 0 flagged quality notes):
- PARTIAL "linear interpolation of lat/lon/ele/time" + concern `overfit_single_point` on
  test_interpolates_inside_a_pair, test_interpolated_longitude_follows_the_distance,
  test_interpolates_by_time; suggestion: a get_point_at_time case where longitude changes.
- PARTIAL "a nonempty zero-length track is one piece"; suggestion: a timed stationary segment through
  get_time_splits expecting ONE zero-distance piece. That reading conflicts with the reference, which
  cuts a timed standstill by elapsed time - so the sentence had two readings.
- PARTIAL "farthest effort"; suggestion: a positive GPX-level case spanning two tracks.

Changes (per TESTS.md strengthen-not-delete, FALSE_POSITIVES.md both-direction mapping):
- The three interpolation tests now check 3-5 fractions across both pairs (non-midpoint included);
  new test_interpolated_longitude_follows_the_time.
- meta: "A track with points but no length, or for time splits no elapsed time, is one piece."
  (+ three small trims; 498 words total, 489 body). New tests
  test_track_without_elapsed_time_is_one_piece and test_standing_still_is_cut_by_time pin both readings.
- New FarthestEffortTests.test_gpx_level (T=100 and T=150 across two tracks).
- 84 tests. Solution unchanged. Linux matrix: 149 base pass; 84/84 fail on base, pass with solution;
  5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + description only; parity IDENTICAL. md5: meta.md 1f1b56f9, test.patch 4e2d84c8,
  solution.patch 8fe82d18, Dockerfile 56b55e0c. No rollout exists yet, so the description edit costs no
  batch.

### P2 - verifyFairness round 2: FAIL (2 unfair) -> description tie rule + test hardening (2026-09-24)

Check said (chain_run2.log): verdict FAIL, 2 tests unfair, 2 brittle-message concerns, 3 coverage
suggestions, 3 PARTIAL requirements.
- Unfair tests[10] and tests[18]: both assert the first occurrence wins when a distance (segment join)
  or a timestamp (duplicate times) occurs twice. Nothing in the description said so. Fixed in meta
  (per DESCRIPTION.md blind-spot pre-empts, ties): "Where that distance or time occurs more than once,
  even at a segment join, the first occurrence counts."
- `brittle_message_matching` on tests[81] and tests[83] (gpxinfo): the tests compared whole printed
  lines. They now parse the lines with regexes (`SPLIT_LINE`, `FASTEST_LINE`) and compare numbers
  with tolerances (per TESTS.md, substring/keyword checks and no exact message text).
- Coverage suggestions, all added as tests (per TESTS.md strengthen-not-delete): zero-length and
  zero-elapsed GPXTrack/GPX return one piece; ValueError for non-positive sizes on every level;
  missing/backwards times and overlong efforts on GPXTrack/GPX.
- Small meta wording: "need every point timed", "distance or elapsed time in each", pauses "lasting
  some time and at least `min_duration` seconds". 498 words total, 489 body, ASCII.
- 85 tests. Solution unchanged. Mutation battery unchanged (16 of 16 killed). WSL matrix: 149 base
  pass; 85/85 fail on base and pass with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + description only (the first description push timed out and was retried; parity
  confirmed). Parity IDENTICAL. md5: meta.md file 0e89622a (pushed body 0a447894), test.patch 8859a91e, solution.patch 8fe82d18,
  Dockerfile 56b55e0c.

### P3 - verifyFairness round 3: 1 coverage suggestion -> one test (2026-09-24)

Check said: 22 requirements, 0 unfair, 0 concerns, 0 flagged notes. One PARTIAL ("first occurrence
when a distance or time repeats, including joins") with one suggestion: a get_point_at_time case where
one segment ends and the next starts at the same datetime at a different place.
- New PointAtTimeTests.test_same_time_at_a_join_uses_the_earlier_segment (track and GPX level,
  expects the earlier segment's endpoint). Reference passes; a later-segment-first mutant fails only
  this test (per TESTS.md, fairness gap closed by a discriminating test, no description change).
- 86 tests. Solution and description unchanged. WSL matrix: 149 base pass; 86/86 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean. test.patch md5 a5ced0b1.
- Pushed test.patch; parity IDENTICAL (test.patch a5ced0b1, solution.patch 8fe82d18, Dockerfile 56b55e0c, meta body 0a447894).

### P4 - verifyFairness round 4: 1 coverage suggestion -> one test (2026-09-24)

Check said: 21 requirements, 0 unfair, 0 concerns, 0 flagged notes. PARTIAL "restart elevation
smoothing in every segment"; suggestion: a two-segment profile where smoothing the joined elevations
gives a different climb than smoothing each segment. The old gap fixtures used 2-point segments, which
smoothing never changes, so they could not show it.
- New DistanceSplitTests.test_smoothing_starts_afresh_in_every_segment: two 3-point segments (climb
  100-110-120, then descend 200-190-180 at another place), distance splits of 150 m, time splits of
  30 s and the GPX level, plus the sum laws against gpxpy's per-segment get_uphill_downhill().
  Reference passes; a concatenated-smoothing mutant fails it (and 5 older tests).
- 87 tests. Solution and description unchanged. WSL matrix: 149 base pass; 87/87 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean. test.patch md5 36513c81.
- Pushed test.patch; parity IDENTICAL (test.patch 36513c81).

### P5 - verifyFairness round 5: 3 coverage suggestions -> tests (2026-09-24)

Check said: 19 requirements, 0 unfair, 0 concerns, 0 flagged notes. Three PARTIALs, each with a
not_discriminating suggestion. Each round's checker names different gaps, so this round also closes the
neighbours of each one (per TESTS.md strengthen-not-delete).
- New-point identity only checked on segments -> test_track_and_file_return_new_points: exact lookups
  by distance and time on GPXTrack and GPX, `assertIsNot` the stored point. A mutant returning the
  stored point from GPXTrack.get_point_at_time fails it.
- `_fields` never checked on time splits -> TimeSplitTests.test_named_tuple_fields (type name
  TrackSplit, a tuple, field order). Also added: FarthestEffortTests.test_named_tuple_fields, and the
  type-name check (TrackSplit / TrackEffort / TrackPause, all named in the description) to the
  existing distance-split, fastest-effort and pause `_fields` tests.
- Farthest effort "first position at its start" not isolated ->
  FarthestEffortTests.test_start_uses_the_first_position: the track jumps 100 m -> 300 m at t=100 and
  the best window starts there; expects start 100 m, end 1300 m. A mutant starting at the last
  position fails it (and test_gpx_level).
- 91 tests. Solution and description unchanged. WSL matrix: 149 base pass; 91/91 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch 2748c8b3, solution.patch 8fe82d18, Dockerfile
  56b55e0c, meta body 0a447894).

### P6 - verifyFairness round 6: coverage complete, 3 unfair (split numbering base) -> tests relaxed (2026-09-24)

Check said: 21 requirements all covered, 0 suggestions, but verdict FAIL with 3 tests "Not fair"
(`brittle_message_matching`): the gpxinfo tests pinned `Split #1, #2, #3`, while the description only
says `Split #N` and gpxinfo's own labels count from 0 (`Track #0, Segment #0`). One note: the counter
base is unnecessary in the untimed test. Correct finding (per FALSE_POSITIVES.md, a test must accept
every reading the description allows). The description is at 498/500 words, so the fix is in the tests.
- New helper `assertCounted`: split numbers run consecutively from 0 or from 1. Used by
  test_splits_are_printed_after_each_part and test_miles_and_seconds; test_fastest_line_needs_times
  now checks only the split count.
- Proved: a 0-based gpxinfo variant passes all 3 gpxinfo tests; a from-2 variant fails 2.
- 91 tests. Solution and description unchanged. WSL matrix: 149 base pass; 91/91 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch 47cb42b6, solution.patch 8fe82d18, Dockerfile
  56b55e0c, meta body 0a447894).

### P7 - verifyFairness GREEN; solutionQuality round 1: FAIL (comprehensiveness 1) -> reference fixed (2026-09-24)

verifyFairness went GREEN after P6 (21 requirements covered, 0 suggestions, 0 unfair, 0 concerns).
solutionQuality said: code_quality 3, comprehensiveness 1, one HIGH issue: "Time-based APIs accept
timestamps that go backward at a segment boundary". The description says time splits and efforts
"need every point timed, never going backwards", but TrackProfile.timed only checked each segment.
A valid finding (per SOLUTION.md, the reference must meet every stated requirement).
- Reference: TrackProfile.timed now also requires each segment to start no earlier than the previous
  one ended, across GPX tracks too (they are the same segment list).
- Tests: the three test_needs_times_that_do_not_go_back tests (time splits, fastest, farthest) gained
  a backwards segment join and a backwards track join; time splits also gained a positive control
  (a join at the same time still splits). The pre-fix reference fails exactly these 3 tests.
- Oracle fuzz with segments that usually continue in time (so the join rule is exercised) exposed a
  separate float bug in the effort search: candidate `p - size` plus `size` can land one ulp short of
  `p`, so a window ending on a point with an instant jump missed the jump. Fixed with
  TrackProfile.windows(): candidate stretches kept as exact (start, end) pairs. Both oracles given the
  same exact ends (their dense grids stay independent): 0 mismatches over 7,200 random tracks.
- Mutation battery: M5/M8 retargeted to the new code, new M17 (old per-segment time check); 16 of 17
  killed, M12 verified earlier with its corrected form.
- LOC hook: 702 raw / 411 human-effective (was 412). 91 tests. WSL matrix: 149 base pass; 91/91 fail
  on base, pass with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + solution.patch; parity IDENTICAL (test.patch 268bf022, solution.patch aed5e2af,
  Dockerfile 56b55e0c, meta body 0a447894). The test push stales verifyFairness, so the chain restarts
  from the top.

### P8 - solutionQuality round 2: FAIL (comprehensiveness 1) -> point lookup across decreasing times (2026-09-24)

After P7, verifyFairness went GREEN again (19 requirements, 0 suggestions/unfair/concerns).
solutionQuality said: code_quality 3, comprehensiveness 1, one HIGH issue: get_point_at_time() only
interpolated when the earlier point had the earlier time, so a time between two points recorded 10 s
then 0 s returned None. The description promises interpolation "between the two surrounding points"
and limits the never-backwards rule to time splits and efforts. A valid finding (per SOLUTION.md).
- Reference: SegmentProfile.moment_at_time accepts a pair in either time order (sorted bounds),
  keeping the first-match-in-track-order rule the description states.
- New PointAtTimeTests.test_times_going_back_are_interpolated_too: a 100 s -> 0 s pair at 75 s and
  25 s, None past the pair, and the same inside a track's second segment. The old increasing-only
  condition fails only this test.
- Fuzz oracle point-at-time check now covers either order with first-match: 0 mismatches over 3,000
  tracks; it flags the old condition (30 issues), so it exercises decreasing pairs.
- Mutation battery unchanged (16 of 17 killed, M12 verified earlier). LOC 704 raw / 413
  human-effective. 92 tests. WSL matrix: 149 base pass; 92/92 fail on base, pass with solution;
  5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + solution.patch; parity IDENTICAL (test.patch 1b4bb75d, solution.patch
  3f9d86ac, Dockerfile 56b55e0c, meta body 0a447894). verifyFairness and solutionQuality read stale.

### P9 - verifyFairness round 9: 1 concern + 1 PARTIAL -> tests (2026-09-24)

Check said: 0 unfair, 0 suggestions, 0 flagged notes, but one `brittle_message_matching` concern on
GpxinfoTests.test_splits_are_printed_after_each_part ("full-output equality ... rejects harmless extra
decoration such as a heading") and one PARTIAL: the sum-law requirement (splits add up to
get_moving_data / get_uphill_downhill with the same threshold, and to get_duration when every point
is timed).
- gpxinfo test: split lines must come after the part's "Avg distance between points" line and before
  the segment header, and the plain output must still appear in order (a subsequence), so extra
  heading lines are allowed. Proved: a heading variant passes; splits printed before the statistics,
  or a missing existing line, still fail.
- Sum laws: DistanceSplitTests.test_real_recordings_add_up now checks every level (GPX, track,
  segment) of the three recordings, with the duration law wherever every point is timed (it was off at
  GPX/track level), plus a threshold-3 run. TimeSplitTests.test_real_recordings_add_up gained a
  threshold-3 run at every level. The reference satisfies all of them.
- 92 tests. Solution and description unchanged. WSL matrix: 149 base pass; 92/92 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch ed73baa7, solution.patch 3f9d86ac, Dockerfile
  56b55e0c, meta body 0a447894). Both AI checks read stale.

### P10 - solutionQuality round 3: FAIL (comprehensiveness 1) -> zero-width portions need no time (2026-09-24)

After P9, verifyFairness went GREEN (16 requirements, nothing flagged). solutionQuality said: code 3,
comprehensiveness 1, one HIGH issue: a split ending exactly at a segment join got duration None when
the next segment's first point had no time. The split ends where the track first reaches the boundary
(the earlier segment's end), and anything at that position in the next segment belongs to the split
starting there, so that segment adds nothing and its missing time is not needed. A valid finding.
- Reference: SegmentProfile.time_between returns 0 for a portion that starts and ends at the same
  place in the segment (same located point), without reading its time. This covers both sides of a
  join and a single untimed point inside a split, not only the case the check named.
- New DistanceSplitTests.test_join_on_a_boundary_keeps_the_earlier_duration (track and GPX): the first
  split keeps 100 s and its end time; the second, which needs the untimed point, is None. The P9
  reference fails only this test.
- Distance-split oracle given the same rule, located independently: 0 mismatches over 3,200 tracks
  (without the rule it disagreed on untimed single-point portions, which the reference now gets right).
- Mutation battery: M7 retargeted; results unchanged (16 of 17 killed, M12 verified earlier).
- LOC 706 raw / 415 human-effective. 93 tests. WSL matrix: 149 base pass; 93/93 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + solution.patch; parity IDENTICAL (test.patch 9cf2f2af, solution.patch 96d39a63,
  Dockerfile 56b55e0c, meta body 0a447894). Both AI checks read stale.

### P11 - CHAIN COMPLETE: all seven checks green and fresh together (2026-09-24)

After P10: verifyFairness GREEN (25 requirements, 0 suggestions/unfair/concerns, 0 flagged notes);
solutionQuality GREEN (code 3, comprehensiveness 3, 0 issues); descriptionQuality GREEN (0 blocking,
0 majors, 0 minors, 0 unanchored); taskQuality GREEN (8 pass, 0 fail, 0 uncertain); verifyTests GREEN
(93 new tests fail on the clean repo); verifySolution GREEN (p2p 149, f2p 93, oracle passed);
verifyFlakiness GREEN (6 runs each, consistent). Final sweep: all seven green and fresh together.
Each check was triggered exactly once per artifact version.

Precheck payload (from earlier pushes, 494/497-word bodies) shows two advisory warnings:
- "Problem description contains only necessary information" [MEDIUM]: drop "like `length_2d()`" and
  keep "Distances are horizontal." Optional; a description edit would stale the AI checks.
- "Dockerfile guidelines": editable install flagged. Kept: DOCKER.md prescribes `pip install -e .`
  for setup.py projects and the sibling precheck "Python installs are editable" passes.

Next (UI only): prechecks, Scope Gate, 10-Nova rollout + FP check, then Auto Review 2-3x.

### P12 - synthesis finding T3/T4 (time-lookup return type) -> tests; LOCAL ONLY, NOT PUSHED (2026-09-24)

Finding [Medium]: the suite passed when get_point_at_time returned a fresh duck-typed record (for
example a named tuple with latitude/longitude/elevation/time) instead of the promised new
`GPXTrackPoint`; only the distance lookup asserted the type. Valid (per TESTS.md, assert what the
description promises; OFFICIAL-RUBRIC T3/T4).
- `assertIsInstance(point, mod_gpx.GPXTrackPoint)` added to PointAtTimeTests.test_exact_times_and_ends
  (exact times), PointAtTimeTests.test_interpolates_by_time (interpolated times) and
  PointAtDistanceTests.test_track_and_file_return_new_points (both lookups on GPXTrack and GPX).
- Proved: a named-tuple get_point_at_time (everything else correct) passed all 93 before; it now fails
  those 3 tests. The reference passes all 93.
- 93 tests. Solution, description and Dockerfile unchanged. WSL matrix: 149 base pass; 93/93 fail on
  base, pass with solution; 5x identical; IDs stable; leak_scan clean.
- Local md5: test.patch babc41b7 (platform still holds 9cf2f2af), solution.patch 96d39a63, Dockerfile
  56b55e0c, meta body 0a447894. NOT pushed: waiting for the user's go-ahead. Pushing test.patch will
  stale verifyFairness (and the mechanical checks), so the chain must run again after the push.

### P13 - batch 1 (3x Nova) 0/3 near misses -> hints woven into the description; LOCAL ONLY (2026-09-24)

User request: add hints so some agents pass, without changing scope, tests or solution; hints inside
the existing paragraphs, paragraphs broken into smaller ones, 500-word cap waived by the user.
Batch 1 (see eval-results.md): 88/93, 90/93, 89/93. Hints target exactly the observed misses, each a
restatement of what the reference and the unchanged repo code already do:
- Exploration up front (first paragraph): read how the existing statistics are computed and how a
  track and a file build theirs from their segments; test as you go and keep existing tests passing.
- Point lookup: for a time the two surrounding points can come in either order (3/3 missed).
- Sum-law paragraph: get_moving_data()/get_uphill_downhill() stay exactly as they are; work out from
  their code which steps they leave out, how they measure a step and how they smooth elevations; a
  step that does not move at all is neither moving nor stopped there (2/3 edited get_moving_data);
  self-check on the sample recordings, default and another threshold.
- Sharing paragraph: share each step's own figures, compare positions exactly, no tolerance (1/3).
- Monotonic-time rule split into its own short paragraph, noting it applies only to time splits and
  efforts, not the point lookups.
Result: 11 paragraphs (longest 116 words), 691 words total / 682 body, ASCII, no AI-cadence words,
push_description --check clean, leak_scan clean. test.patch (babc41b7) and solution.patch (96d39a63)
unchanged. Previous text saved at scratchpad/meta_before_hints.md. NOT pushed: waiting for the user.
- P12 + P13 PUSHED on the user's go-ahead: test.patch babc41b7 and the hinted description (pushed body
  3cdaa486); parity IDENTICAL (solution.patch 96d39a63, Dockerfile 56b55e0c unchanged). All seven checks
  read stale; chain restarted from the top.

### P14 - verifyFairness (after hints): 1 coverage suggestion -> pause options on containers (2026-09-25)

Check said: 0 unfair, 0 concerns, 0 flagged notes; PARTIAL on pauses with one suggestion: custom
stopped_speed_threshold and min_duration were only asserted on a segment, so a GPXTrack/GPX that
forwarded neither option would pass. The solution, description and task gates on the stale runs were
green (3/3, 0 findings, 8/0/0).
- New PauseTests.test_track_and_file_pass_the_options_through on GPXTrack, a one-track GPX and a
  two-track GPX: defaults [30, 200]; min_duration=100 [200]; threshold 10 [600, 30, 200] at 1000,
  3500, 4000 m; both options with min_duration=200 (inclusive) [600, 200]; 201 [600]. Containers that
  drop both options, or only the threshold, fail only this test.
- 94 tests. Solution and description unchanged. WSL matrix: 149 base pass; 94/94 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch 04ea1e9a, solution.patch 96d39a63, Dockerfile
  56b55e0c, meta body 3cdaa486).

### P15 - verifyFairness: 3 coverage suggestions -> 2 tests + 2 description edits (2026-09-25)

Check said: 26 requirements, 0 unfair, 0 concerns, 0 flagged notes; 3 PARTIALs with suggestions.
- GPX track-boundary lookup by distance untested at GPX level -> new
  PointAtDistanceTests.test_file_join_resolves_to_the_earlier_track. A GPX that resolves to the later
  track fails it.
- "Exact, not tolerance-based comparison": this came from the P13 hint wording ("compare positions
  exactly rather than with a tolerance"), which the checker read as a requirement and asked for an
  adversarial sub-epsilon test. Such a test would hinge on float noise and an arbitrary epsilon, so
  the hint was reworded instead: "Share each step's own figures instead of measuring the cut pieces
  again, so nothing is lost or counted twice." The conservation laws on real recordings (which caught
  Nova 2's tolerance drift) stay the check.
- Backward-time steps in pauses untested and ambiguous (a backwards stationary step "does not move at
  all"). The reference ends a pause there, matching get_moving_data, which ignores such steps. Pause
  sentence now says "every run of consecutive steps between timed points, never going backwards, ..."
  (the same wording as the time-split rule). New PauseTests.test_steps_going_back_in_time_end_a_pause
  (stationary and slow). Pauses that ignore time direction fail only this test.
- 96 tests. Solution unchanged. Description 685 words (676 body), ASCII. WSL matrix: 149 base pass;
  96/96 fail on base, pass with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch + description; parity IDENTICAL (test.patch 969c3f9b, solution.patch 96d39a63,
  Dockerfile 56b55e0c, meta body af3a8015).
- solutionQuality trigger at 00:19 did not land (state unchanged at 00:25, nothing running); resumed the chain on the user's go-ahead.

### P16 - solutionQuality GREEN; descriptionQuality: 2 minor tone comments -> reworded (2026-09-25)

The solutionQuality trigger lost at 00:19 was re-fired on the user's go-ahead once the connection came
back: GREEN. verifyFairness GREEN (20 requirements, nothing flagged). descriptionQuality: 0 majors, 2
minors (tone, presentation only):
- "or None where the track has no position, as between segments" -> "They return None when the
  track has no position there, for example before its start, after its end or in a gap between
  segments." (the suggested "falls in a gap" rewrite would have dropped the out-of-range and untimed
  None cases the tests pin).
- the time-rule sentence -> explicit return rules: "Time splits return an empty list and efforts
  return None unless every point has a time and none is earlier than the point before it. Efforts
  also return None when they are longer than the track. This time rule is only for them; the point
  lookups above still work on tracks that break it."
- Description 713 words (704 body), ASCII, leak_scan clean. Pushed description only; parity
  IDENTICAL (meta body 98a50c6c, test.patch 969c3f9b, solution.patch 96d39a63, Dockerfile 56b55e0c).
  The description push stales all AI checks, so the chain restarts from the top.

### P17 - descriptionQuality: 1 minor ("inferable" process reminder) -> sentence removed (2026-09-25)

verifyFairness GREEN, solutionQuality GREEN on the P16 description. descriptionQuality: 0 majors, 1
minor: "Test your changes as you go and keep the existing tests passing." is a generic process
reminder. Removed it (per DESCRIPTION.md, no generic process text). The user's "prompt the agent to
test its own changes" tip is still served by the specific self-check in the totals paragraph (splits
add up to the totals on every track and file of the sample recordings, two thresholds), which the
check did not flag. Description 701 words (692 body), ASCII, leak_scan clean. Pushed description only;
parity IDENTICAL (meta body c0384a55; patches and Dockerfile unchanged).

### P18 - CHAIN COMPLETE on the hinted bundle: all seven green and fresh together (2026-09-25)

verifyFairness GREEN (19 requirements, 0 suggestions/unfair/concerns, 0 flagged notes);
solutionQuality GREEN (3/3, 0 issues); descriptionQuality GREEN (0 blocking/majors/minors/unanchored);
taskQuality GREEN (8/0/0); verifyTests GREEN (96 new tests fail on the clean repo); verifySolution
GREEN (p2p 149, f2p 96); verifyFlakiness GREEN (6 runs each, consistent). Final sweep all seven green.
Bundle: test.patch 969c3f9b, solution.patch 96d39a63, Dockerfile 56b55e0c, meta body c0384a55
(692-word body). Next (UI): prechecks, Scope Gate, 10-Nova rollout + FP check, Auto Review 2-3x.
Watch the band: batch 1 (pre-hint) was 0/3 near misses; the STANDARD ceiling is 50%.

### P19 - synthesis finding (tests-coverage, Medium): climb on an exact boundary -> test; LOCAL ONLY, NOT PUSHED (2026-09-25)

Finding: no test checks which split receives a nonzero elevation change at a zero-width position
exactly on a split boundary ("Anything happening exactly on a boundary goes to the split starting
there"). An implementation crediting it to the earlier split kept every total and passed all 96.
Valid (per TESTS.md, every stated rule needs a discriminating test). The reference already does it
right (_spread uses bisect_right).
- New DistanceSplitTests.test_climb_on_a_boundary_belongs_to_the_next_split: points at 0, 100, 100,
  150 m and s with elevations 0, 0, 20, 20 (smoothed 0, 6, 14, 20) -> uphill [6, 14]; the mirrored
  descent -> downhill [6, 14]; on distance splits (boundary = gpxpy's own length_2d prefix) and time
  splits of 100 s; sum laws too. The second leg is shorter than a split, so exactly two splits.
- Proved: the reviewer's mutant (zero-width climbs to the split ending at the boundary) passed all 96
  before and fails only this test now. Reference passes all 97.
- 97 tests. Solution, description and Dockerfile unchanged. WSL matrix: 149 base pass; 97/97 fail on
  base, pass with solution; 5x identical; IDs stable; leak_scan clean.
- Local test.patch md5 bd0c80df (platform holds 969c3f9b). NOT pushed: waiting for the user. Pushing
  stales verifyFairness and the mechanical checks, so the chain must run again after the push.

### P20 - FP review of batch 2 (8/10 passed): 3 gaps -> reference fix + tests + description; LOCAL ONLY (2026-09-25)

FP report flagged four passers. Gaps and fixes (per TESTS.md FP check: align tests and description):
- Split duration with an untimed interior point: candidates returned None although both ends are timed.
  Description: "Its duration is the time between those moments without the gaps between segments, and
  it is None only when it needs a missing time, so a point without a time in the middle of a segment
  does not matter." New DistanceSplitTests.test_point_without_time_inside_a_split_does_not_matter
  (whole split 200 s, exact-boundary splits [100, 100], splits that do need the missing time stay None,
  a track 300 s). Reference already correct.
- "Ties go to the earliest start" under float noise: candidates picked a later window on constant-speed
  tracks. The REFERENCE was not robust either (constant-speed sweep: 859/3000 fastest, 2230/3000
  farthest not at the start). Reference fixed: both effort searches find the best value and return the
  earliest window within TIED_SECONDS / TIED_METERS (1 ms / 1 mm); sweep now 0/3000 and 0/3000; fuzz
  oracles 0 mismatches. Description: "durations less than a millisecond apart or distances less than a
  millimeter apart count as ties". New FastestEffortTests / FarthestEffortTests
  .test_ties_between_points_go_to_the_earliest_start (the judges' probe track, a 5.5 m/s track with
  uneven points, a two-segment track).
- NaN sizes: "not positive, NaN included, raises ValueError"; NaN added to all four ValueError tests.
  Reference already correct (`not x > 0`).
- Mutants: M16 retargeted, new M18 (farthest tie broken by float noise); all killed except M12.
- 100 tests. LOC 710 raw / 418 human-effective. Description 749 words (740 body). WSL matrix: 149 base
  pass; 100/100 fail on base, pass with solution; 5x identical; IDs stable; leak_scan clean.
- Replay of batch 2 on the new suite: 0/10 (see eval-results.md); every prior passer fails only on the
  three newly worded behaviours, which those agents never saw.
- Local md5: test.patch 20283b3a, solution.patch a0e851e9, Dockerfile 56b55e0c. NOT pushed (user asked
  to confirm first). P19 (climb on a boundary test) is also included and unpushed.

### P21 - calibrated hints for the new tests (target: eligible, <=50%); LOCAL ONLY (2026-09-25)

User request: hints so some agents pass the P20 tests while keeping the pass rate eligible; hints
inside existing paragraphs, smaller paragraphs, no scope/test/solution change.
Batch-2 code analysis (how the 10 agents built the three newly tested behaviours):
- Split duration: all 10 summed per-step deltas, so one untimed interior point made it None.
- Ties: several used tolerances of 1e-12 or 1e-9 (Nova_6, Nova_8, Nova_2 isclose), still broken by
  microsecond rounding of interpolated times; only Nova_2 survived the tie tests.
- NaN: `<= 0` / `< 0` checks let NaN through.
- Every batch-2 agent already had the backwards-time lookup (the P13 hint landed).
Calibration: P20 already states the three rules outright and the hinted batch passed 8/10 otherwise.
Answer-giving hints (sum durations from the ends, compare with an epsilon, reject NaN with `not x > 0`)
would put the estimate near 55-60%, over the 50% ceiling. So the hints added are self-checks and a
reason, not code: (1) duration: "A segment whose only untimed point lies inside a split is a quick way
to check this."; (2) ties: interpolated stretches on a steady-speed track tie while differing in the
last digits, and such a track is a good test for both efforts. Estimate about 0.8 x 0.7 x 0.75 x 0.85,
roughly 35%; only a platform batch can confirm.
Structure: long paragraphs split at topic seams (point lookups vs interpolation; split fields vs
boundaries/duration; moving rules vs sum-law check; effort definitions vs ties); the ValueError rule
joined the empty/None-results paragraph; no stubs. 14 paragraphs (41-80 words), 802 words total / 793
body, ASCII, leak_scan and push_description --check clean. test.patch 20283b3a and solution.patch
a0e851e9 unchanged since P20. Previous text: scratchpad/meta_p20.md. NOT pushed.
- P19+P20+P21 PUSHED on the user's go-ahead: test.patch 20283b3a, solution.patch a0e851e9, meta body c0e50e84; parity IDENTICAL; all seven checks stale; chain restarted.

### P22 - verifyFairness after P21 push: 2 coverage suggestions -> 3 tests (2026-09-25)

Check said: 20 requirements, 0 unfair, 0 concerns, 0 flagged notes; 2 PARTIALs with suggestions.
- Elevation and time interpolated independently: only the both-missing case was tested. New
  PointAtDistanceTests.test_elevation_and_time_are_interpolated_separately (only time missing ->
  elevation interpolated, time None; only elevation missing -> time interpolated, elevation None; at
  200 and 600 m). A lookup that drops both whenever either is missing fails it.
- The 1 ms / 1 mm tie cutoffs were not pinned. New FastestEffortTests.test_ties_are_within_a_millisecond
  and FarthestEffortTests.test_ties_are_within_a_millimeter, each with a 0.5 ms / 0.5 mm case (earliest
  start wins) and a 2 ms / 2 mm case (the later, better stretch wins). Stretches slide continuously, so
  the fixtures use a 5 s standstill (fastest) or a same-instant jump (farthest): the step makes the
  earliest qualifying stretch start exactly on a point, keeping the answer unambiguous. Tolerance
  mutants: 1e-12 fails both cutoff tests (and a between-points tie); 10 ms / 10 mm fails only the two
  cutoff tests.
- 103 tests. Solution and description unchanged. WSL matrix: 149 base pass; 103/103 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch 8704328b, solution.patch a0e851e9, Dockerfile
  56b55e0c, meta body c0e50e84).

### P23 - verifyFairness: 1 suggestion (pin the unchanged legacy statistics) -> test (2026-09-25)

Check said: 21 requirements, 0 unfair, 0 concerns; PARTIAL on "match get_moving_data/get_uphill_downhill
rules, including zero-motion steps"; suggestion: pin those methods' outputs independently of the splits,
since the sum laws alone let a coordinated change to both pass (batch-1 Nova 1/3 did exactly that).
- New DistanceSplitTests.test_existing_totals_keep_their_values: a fixture with a zero-distance 300 s
  standstill, a 5 m / 30 m-climb step (moving in 3D, stopped in 2D) and a smoothed climb, plus a track
  with a second segment; expected values taken from the untouched base-commit code (default threshold
  moving 300 s / 1025.8177 m, stopped 0; threshold 2: moving 200, stopped 100 s / 30.4138 m; uphill 15,
  downhill 5; track moving 400 s / 1327.3140 m, uphill 45, downhill 5), then the sum laws on the track.
  Coordinated mutants M2 (zero distance counted stopped), M3 (2D step), M4, M15 all fail it.
- 104 tests. Solution and description unchanged. WSL matrix: 149 base pass; 104/104 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch c8c2b44d, solution.patch a0e851e9, Dockerfile
  56b55e0c, meta body c0e50e84).

### P24 - solutionQuality (medium) NaN threshold + descriptionQuality (minor) pause sentence (2026-09-25)

After P23: verifyFairness GREEN (25 requirements, nothing flagged), taskQuality GREEN (8/0/0).
- solutionQuality: code 3, comprehensiveness 2, one MEDIUM issue: the shared classify_pair used
  `speed_kmh > threshold` for moving, while the base get_moving_data uses `speed_kmh <= threshold` for
  stopped; with a NaN threshold they disagree, so get_moving_data changed for that input although the
  description says it stays exactly as it is. Fixed: moving is `not speed_kmh <= threshold`. Checked
  against the untouched base-commit code on 2,000 random cases (thresholds default, 0.5, 3, 20, NaN):
  0 differences. No test added (degenerate input; the reference now matches the base code).
- descriptionQuality: 0 majors, 1 minor (tone): the pause sentence's modifiers had unclear subjects.
  Split into: "`get_pauses(...)` lists `TrackPause` named tuples with the same five fields, in order. A
  pause is a run of consecutive steps between timed points, none of them going back in time, where each
  step either counts as stopped in `get_moving_data()` or does not move at all. It is listed when it
  lasts some time and at least `min_duration` seconds." Same rules.
- 104 tests unchanged. Mutation battery unchanged. WSL matrix: 149 base pass; 104/104 fail on base,
  pass with solution; 5x identical. Description 816 words (807 body), ASCII, leak_scan clean.
- Pushed solution.patch + description; parity IDENTICAL (test.patch c8c2b44d, solution.patch a6ca3f29,
  Dockerfile 56b55e0c, meta body 57002d8f).

### P25 - verifyFairness: FAIL (2 unfair: empty-input splits) + 1 suggestion (farthest end interpolation) (2026-09-25)

Check said: 23 requirements, verdict FAIL, 2 tests "Not fair", 1 suggestion, 0 concerns.
- Unfair: DistanceSplitTests.test_nothing_to_split and the empty-segment line of
  TimeSplitTests.test_needs_times_that_do_not_go_back pin [] for a track with no points; the
  description only covered tracks with points (the P16 rewording of the time rule dropped the vacuous
  "otherwise empty" reading). Description now: "A track without points gives no splits, and one with
  points but no length, or for time splits no elapsed time, is one piece." (per FALSE_POSITIVES.md,
  state what the tests pin). Other APIs on empty input are already covered (lookups: no position;
  efforts: longer than the track; pauses: no runs).
- Suggestion: a farthest effort whose unique best window ends strictly between points. New
  FarthestEffortTests.test_best_window_may_end_between_points: legs at 0.5, 10 and 1 m/s, 150 s window
  -> start 100 m / 200 s (a point), end 1150 m / 350 s (between points). An end that snaps to the last
  point fails it.
- 105 tests. Solution unchanged. Description 823 words (814 body), ASCII, leak_scan clean. WSL matrix:
  149 base pass; 105/105 fail on base, pass with solution; 5x identical; IDs stable.
- Pushed test.patch + description; parity IDENTICAL (test.patch 60c092c4, solution.patch a6ca3f29,
  Dockerfile 56b55e0c, meta body 5c4c4a42).

### P26 - verifyFairness: 1 suggestion (time-split conservation on every sample recording) -> test widened (2026-09-25)

Check said: 28 requirements, 0 unfair, 0 concerns; PARTIAL on "the sample-recording check should span
every sample and another threshold"; suggestion [single_point]: the time-split recording test only
used cerknicko-jezero.gpx.
- TimeSplitTests.test_real_recordings_add_up now covers all three recordings (korita-zbevnica,
  cerknicko-jezero, around-visnjan-with-car) at every level, with 60 s and 900 s at the default
  threshold and 300 s at threshold 3. Parts qualify for time splits only when every point is timed and
  no time goes backwards (the stated rule): those must satisfy the sum laws, the rest must be empty.
  Reference: 22 of 29 parts qualify, 0 law or emptiness mismatches.
- 105 tests. Solution and description unchanged. WSL matrix: 149 base pass; 105/105 fail on base, pass
  with solution; 5x identical; IDs stable; leak_scan clean.
- Pushed test.patch; parity IDENTICAL (test.patch 6467e92f, solution.patch a6ca3f29, Dockerfile
  56b55e0c, meta body 5c4c4a42).

### P27 - CHAIN COMPLETE: all seven green and fresh together (2026-09-25)

verifyFairness GREEN (24 requirements, 0 suggestions/unfair/concerns, 0 flagged notes); solutionQuality
GREEN (3/3, 0 issues); descriptionQuality GREEN (0 blocking/majors/minors/unanchored); taskQuality GREEN
(8/0/0); verifyTests GREEN (105 new tests fail on the clean repo); verifySolution GREEN (p2p 149, f2p
105); verifyFlakiness GREEN (6 runs each, consistent). Bundle: test.patch 6467e92f, solution.patch
a6ca3f29, Dockerfile 56b55e0c, meta body 5c4c4a42 (814-word body). Next (UI): prechecks, Scope Gate,
Nova rollout (3-run probe first) + FP check, Auto Review 2-3x. Band estimate for the calibrated hints:
about 35% (unmeasured).
