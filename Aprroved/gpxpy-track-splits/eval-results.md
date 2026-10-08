# gpxpy-track-splits - eval results

Per-run table per batch: agent, evaluator, verdict, messages, files, LOC, failed test names, failure
reason, approach note. No platform batch has run yet.

## Local blind imitator sim (pre-platform, 2026-09-24) - NOT a platform batch

Three Sonnet imitators, description text only (R0 wording), clean base export outside the task tree,
graded on Windows against the hidden suite. Signal is for fairness diagnosis and a coarse difficulty
read only; the same-author traces problem read 0/10 locally and 6/10 on the platform. Diffs saved in
`agent-runs/local-sim{1,2,3}.patch`.

Graded against the final 80-test suite:

| run | verdict | files | raw + | new passed | failed tests | approach note |
| --- | --- | --- | --- | --- | --- | --- |
| sim1 | FAIL | 2 (gpx.py, gpxinfo) | 872 | 76/80 | standstill_at_the_end_stays_in_the_last_split; track_without_length_still_adds_up; fastest gap_between_segments_is_left_out; fastest needs_times_that_do_not_go_back | flattened trip with per-segment cumulative axes; split durations gap-excluded but effort duration = end_time - start_time; efforts not gated on untimed/backwards times; last split end_time = arrival |
| sim2 | FAIL | 2 | 868 | 77/80 | point_at_time gpx_level; time_between_segments_has_no_position; track_without_length_still_adds_up | segment joins as zero-width plateaus on both axes; interpolated a position across the gap for times between segments; zero-length track -> [] |
| sim3 | FAIL | 2 | 621 | 78/80 | standstill_at_the_end_stays_in_the_last_split; track_without_length_still_adds_up | generic locate primitive shared by lookups and attribution; read "ends at the last point" as its position, so end_time = arrival |

Triage:
- Last split end time (sim1, sim3 = 2/3): R0 said "the last one ends at the last point"; sim3 explained
  it read that as the last point's position. Wording defect -> R1 says "ends when the last point was
  recorded".
- Zero-length track (all 3 fail the new test): the reference used to return [], which contradicts the
  stated sum-to-`get_duration()` law for a timed standstill-only track (sim3 had it right on duration).
  Reference fixed to one piece; R1 states "A track with points but no length is one piece."
- Position in a gap between segments (sim2 only, 1/3): defensible reading -> R1 adds "as between
  segments".
- Effort duration across a gap and effort gating on untimed/backwards times (sim1 only): stated
  plainly, kept as fair misses.

Local pass count 0/3 with every run a near miss (76-78/80). After R1 the wording misses close; the
designed traps that still bit a careful solver are effort gap exclusion and effort time gating. Expect
the platform rate well above the local one.

## Platform batch 1 (3x Nova, before hints) - 0/3

Artifacts saved in `agent-runs/platform-b1/` (trajectory, solution patch, junit, eval result). All
three: baseline 149/149, verdict FAIL_MISSED_REQUIREMENT, "description clear, tests deterministic,
difficulty challenging, fair and solvable". Each run explored gpx.py/geo.py/gpxinfo/test.py first and
tested its own work (unittest, CLI smoke runs, ad hoc scripts); mypy was missing from the image.

| run | verdict | tool calls | files | new passed | failed tests | approach note |
| --- | --- | --- | --- | --- | --- | --- |
| Nova 3 (Nova_1) | FAIL | 51 | gpx.py, gpxinfo, test.py | 88/93 | times_going_back_are_interpolated_too; moving_is_judged_on_the_3d_step; standstill_on_a_boundary_belongs_to_the_next_split; moving_time_is_shared_by_time; run_of_stopped_and_still_steps | shared analysis records in gpx.py; edited get_moving_data (dropped the zero-distance guard, 2D step unless raw), so standing still counted as stopped; point-at-time only for increasing pairs |
| Nova 2 (Nova_2) | FAIL | 49 | gpx.py, gpxinfo, test.py | 90/93 | times_going_back_are_interpolated_too; DistanceSplit real_recordings_add_up; TimeSplit real_recordings_add_up | steps with 2D position + 3D movement distance, spread by overlap; skipped overlaps under an epsilon, so moving_distance drifted ~1 mm from get_moving_data; increasing-only time lookup |
| Nova 1 (Nova_3) | FAIL | 61 | gpx.py, gpxinfo | 89/93 | times_going_back_are_interpolated_too; standstill_on_a_boundary_belongs_to_the_next_split; moving_time_is_shared_by_time; run_of_stopped_and_still_steps | edited get_moving_data (dropped the `if distance:` guard) and its own check asserted zero-distance steps add stopped time; increasing-only time lookup |

Root causes, ranked: (1) 3/3 read "interpolated between the two surrounding points" as increasing
times only; (2) 2/3 "fixed" get_moving_data instead of following it (zero-distance steps, 2D step);
(3) 1/3 used a tolerance when sharing figures between splits.

## Platform batch 2 (10x Nova, hinted description, 96-test suite) - 8/10 pass

Artifacts in `agent-runs/platform-b2/`. Passed: Nova_1, 2, 4, 5, 6, 7, 8, 9 (PASS_LEGITIMATE); failed:
Nova_3 (93/96, times going back at a join) and Nova_10 (92/96, climbing/smoothing). 80% is above the
STANDARD 50% ceiling. The FP review flagged four passers (report "Nova 1, 3, 6, 7") on three gaps:
split duration None with an untimed interior point, float-noise tie-breaking in efforts, NaN sizes.

### Local replay of batch 2 against the P20 suite (100 tests, new description clauses) - 0/10

| run | new passed | failures |
| --- | --- | --- |
| Nova_1 | 97/100 | untimed interior; fastest tie; farthest tie |
| Nova_2 | 97/100 | untimed interior; NaN (fastest, farthest) |
| Nova_3 | 92/100 | untimed interior; NaN x2; ties x2; times going back (time splits, fastest, farthest) |
| Nova_4 | 97/100 | untimed interior; ties x2 |
| Nova_5 | 97/100 | untimed interior; ties x2 |
| Nova_6 | 97/100 | untimed interior; ties x2 |
| Nova_7 | 97/100 | untimed interior; ties x2 |
| Nova_8 | 95/100 | untimed interior; NaN x2; ties x2 |
| Nova_9 | 95/100 | untimed interior; NaN x2; ties x2 |
| Nova_10 | 90/100 | untimed interior; NaN x2; ties x2; climb on boundary; smoothing; real recordings; climbing by time; time gpx level |

All ten return a None duration for a whole-segment split with an untimed interior point (the old
"a duration that needs a missing time is None" was read as "any missing time" by 10/10: a hidden
requirement under the old wording, now stated). Tie failures are float noise under strict comparison
(windows at 500 m or 135 m instead of 0); the old wording gave no tolerance, the new one does. These
agents never saw the three new sentences, so 0/10 is a lower bound, not a prediction. Counting only
requirements whose wording did not change, the same 8/10 pass.
