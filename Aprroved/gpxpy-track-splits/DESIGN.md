# DESIGN.md - gpxpy-track-splits

Repo: tkrajina/gpxpy (Apache-2.0, 1107 stars, default branch `dev`), base
`7c3a18e204820a7a239a9ea531f36dcdcc9cffab` (2026-09-23). Tier Olympus, difficulty mode STANDARD
(the user chose it at intake).

## Phase 1 - Repo understanding

gpxpy parses GPX 1.0/1.1 XML (`parser.py`, `gpxfield.py`, `gpxxml.py`) into a model in `gpx.py`
(`GPX` -> `GPXTrack` -> `GPXTrackSegment` -> `GPXTrackPoint`, plus routes and waypoints). Every
statistic is a method on that model: `length_2d/3d`, `get_moving_data` (per-pair moving/stopped
classification), `get_uphill_downhill` (3-point smoothed elevation), `get_duration`,
`get_time_bounds`, `get_location_at`, `get_points_data`, `smooth`, `simplify`, `add_missing_*`.
Track and file versions aggregate the segment versions. `geo.py` holds the distance and elevation
maths, and `gpxinfo` is a CLI that prints the statistics per part.

- Subsystems: XML field layer (`gpxfield.py`), parser (`parser.py`), model + statistics (`gpx.py`),
  geometry (`geo.py`), CLI (`gpxinfo`).
- Entanglement zones: segment/track/GPX aggregation in `gpx.py`; the pair loop in
  `get_moving_data`; the smoothing in `geo.calculate_uphill_downhill`.
- Tests: stdlib `unittest`, one file `test.py` (class `GPXTests`, 149 tests, ~2 s), fixtures in
  `test_files/`. Template for style: `test.py::test_named_tuples_values_moving_data`.

## Phase 2 - Existing-PR check

Canonical org confirmed (`gh api repos/tkrajina/gpxpy` -> tkrajina/gpxpy). All 135 PRs listed by
title; issue/PR searches for split, splits, lap, pace, interval, fastest, best effort, resample,
distance, pause: nothing implements splits, efforts, pauses or interpolated positions. Issue #70
(2016, km splits) was answered with "use gpxinfo", not declined. All 29 branches compared with `dev`;
none touches the area. Sibling `tkrajina/gpxgo` has no splits.

## Phase 3 - Candidates

| Candidate | Behavior | Verdict |
| --- | --- | --- |
| Distance/time timeline: splits, efforts, pauses, interpolated points, gpxinfo | coupled to moving/uphill/duration semantics by exact sum laws | **picked** |
| Interpolating `get_location_at` (TODO in code) | changes an asserted existing behavior | rejected (S3 break, tiny) |
| Route adherence (off-route detection) | map-matching class, publicly solved | rejected |
| Resampling by distance only | single helper, ~40 LOC | rejected (too small, folded into kernel) |
| Garmin extension typing | pointwise parsing | rejected (pattern-followable) |

## 1. Title

Add splits, best efforts and pauses to tracks

## 2. Shape

O-Composite-add (new capability across the model, a new kernel module, geometry and the CLI) with
O-Algorithm-correctness traps (exact attribution and window optimisation). Best agent: Orion.
Dominant verdict: MISSED_REQUIREMENT.

## 3. Public API surface

- `get_point_at_distance(distance) -> Optional[GPXTrackPoint]` on segment, track, GPX
- `get_point_at_time(time) -> Optional[GPXTrackPoint]` on segment, track, GPX
- `get_splits(split_length, stopped_speed_threshold=None) -> List[TrackSplit]`
- `get_time_splits(split_duration, stopped_speed_threshold=None) -> List[TrackSplit]`
- `get_fastest_effort(distance) -> Optional[TrackEffort]`
- `get_farthest_effort(duration) -> Optional[TrackEffort]`
- `get_pauses(min_duration=0, stopped_speed_threshold=None) -> List[TrackPause]`
- `TrackSplit(start_distance, end_distance, start_time, end_time, duration, moving_time,
  stopped_time, moving_distance, stopped_distance, uphill, downhill)`
- `TrackEffort` / `TrackPause`: `(start_distance, end_distance, start_time, end_time, duration)`
- `ValueError` for a non-positive split size, effort distance or effort duration
- `gpxinfo --splits LENGTH` (km, miles with `-m`)

## 4. Canonical output form

Splits in axis order, pauses in track order, ties to the earliest start. A track with points but no
length is one split; an empty list / None only for tracks without points, untimed or backwards times
for time-based results, and efforts longer than the track. Distances horizontal and continuous across segments;
nothing counted between segments. Standstills and anything exactly on a boundary go to the split
starting there; the last split ends when the last point was recorded.

## 5. Blind-spot pre-empts

Iteration/ordering: "in order"; ties: "Ties go to the earliest start"; rule resolution: moving and
climbing are "the ones get_moving_data() and get_uphill_downhill() count with the same threshold"
(the one codebase-inferable surface, stated by reference); boundary rule: "Anything happening exactly
on a boundary goes to the split starting there".

## 6. Description

See `meta.md` (498 words incl. title, every paragraph under 100 words, ASCII). STANDARD mode keeps
the 500-word hard cap; the interface is pinned exactly (method names, parameter names and defaults,
tuple field order, error type, CLI line formats).

## 7. File footprint

| Action | Path | Raw + | Human-effective |
| --- | --- | --- | --- |
| NEW | gpxpy/profile.py | 424 | 308 |
| MODIFY | gpxpy/gpx.py | 226 | 77 |
| MODIFY | gpxpy/geo.py | 26 | 10 |
| MODIFY | gpxinfo | 23 | 17 |

Total 699 raw / 412 human-effective (hook) across 4 files. Below the ~430 design target by 18;
every further surface would push `meta.md` past the 500-word cap, so scope was frozen here and the
gap is recorded in `feedback.md`. Above the 400 auto-block and far above the 250 sprint floor.

## 8. Solution outline

- `profile.classify_pair` / `pair_distance`: the moving/stopped chokepoint, now shared by
  `GPXTrackSegment.get_moving_data` (refactored onto it) and the new code.
- `geo.smooth_elevations`: extracted from `calculate_uphill_downhill`, shared with climbing.
- `SegmentProfile`: one segment on the distance and elapsed axes (offsets carried from earlier
  segments, gap excluded), `locate` (first/last point at a position), `moment` interpolation,
  `time_between` (arrival/departure rules), `movements`, `elevation_changes`, `standing_still`,
  `pauses`, `moment_at_time`.
- `TrackProfile`: `_spread` (proportional attribution, boundary rule), `_boundaries`, `splits` for
  either axis, `time_between` across segments, `fastest_effort` and `farthest_effort` (breakpoint
  candidates at every point position and position minus length), `pauses`.
- `gpx.py`: named tuples re-exported, thin methods on the three levels, `get_moving_data` refactor.
- `gpxinfo`: `--splits`, `format_split`, `print_splits`.

## 9. Test outline

`test_timeline_2017ce.py` (93 tests, unittest classes run by pytest): builders (`pt`, `far`, `seg`,
`trk`, `doc`, `reached`), assertion helpers (`assertValues`, `assertMoment`, `assertLaws`), then
PointAtDistance (13), PointAtTime (9), DistanceSplit (20), TimeSplit (15), FastestEffort (11),
FarthestEffort (8), Pause (6), Gpxinfo (3 via subprocess, output lines parsed and compared numerically). Fixtures lie on a meridian so distances
are known; every exact-boundary case takes its value from gpxpy's own `length_2d` so float noise
cannot flip a boundary, and no test depends on a float tie.

## 10. Forced shapes

Named tuple field ORDER (asserted through `_fields`), keyword names `stopped_speed_threshold`,
`min_duration`, defaults None / 0, `ValueError`, new `GPXTrackPoint` objects (not the originals).

## 11. Trap matrix

| # | Trap | Why agents hit it | Stated contract | Catching tests |
| --- | --- | --- | --- | --- |
| 1 | Zero-distance pairs are neither moving nor stopped in `get_moving_data`; pauses DO include them | natural reading counts standing still as stopped | "the ones get_moving_data() counts"; pauses "or that do not move at all" | standstill_on_a_boundary, moving_time_is_shared_by_time, run_of_stopped_and_still_steps |
| 2 | Moving judged on the 3D step, split by 2D distance | agents reuse 2D distance | same reference | moving_is_judged_on_the_3d_step |
| 3 | Climbing from the whole-segment smoothed profile, spread between consecutive elevated points | per-split recomputation / per-pair spreading | "consecutive points with an elevation" + reference | climbing_* , real_recordings_add_up |
| 4 | Segment gap: no distance, no time, no smoothing across it, pauses split | concatenating points | first paragraph | track_leaves_out_the_gap, gap_between_segments_*, pauses_do_not_cross_segments |
| 5 | First-moment boundaries vs last-point final split | one helper for both | "first reaches ... except the last" | standstill_at_the_end, standstill_on_a_boundary |
| 6 | Efforts: optimum may start OR end between points; leave at last moment, arrive at first | only point starts tried; one time helper | effort sentence | best_stretch_*, leaves_the_start_*, arrives_at_the_end_* |
| 7 | Farthest: first position at start, last at end (jumps) | first moment used twice | farthest sentence | jumps_at_the_ends_count, ties_go_to_the_earliest_start |

Traps 1, 3, 4 and 5 are interdependent: they all live in the one attribution kernel, and a local fix
to one (for example recomputing figures per split to get the boundary rule right) breaks the sum laws
the others rely on. Failures read as a slightly wrong figure in one split, not as the rule that
caused it (misdirecting). 16 wrong variants were written against the reference; every one fails at
least one test.

## 12. Tier + category

Olympus, STANDARD mode (user: "STANDARD"), feature-request (new public API and CLI option).

## 13. Predicted pass rate

30-40% on the platform mix. Local blind runs: 0/3, all near misses (76-78/80); the wording misses
they exposed are fixed in R1. Seven stated-but-subtle contracts and two optimisation algorithms against
a small, fully readable repo. The approved-corpus analogue (traces-linear-series, same author,
STANDARD) read 0/10 locally and 6/10 on the platform, so the local blind runs are a fairness signal
more than a rate.

## 14. Quality gate

- [x] Repo understanding 5/5; PR, issue and branch checks clean
- [x] STANDARD recipe: one kernel (attribution + timeline) driving 7 surfaces; >= 2 interdependent
      misdirecting traps; every signature pinned; oracle = brute-force subdivision fuzz (0 mismatches
      over 2000 random tracks) plus exact sum laws against gpxpy's own totals on real recordings
- [x] Title verb-led; shape declared; API names listed; canonical form spelled out
- [x] Every test traces to a sentence and every sentence has a forcing test (see feedback.md map)
- [x] Floors: 4 files, 412 human-effective, meta 498 words (< 500)
- [x] Not pattern-followable (no existing split/effort code), not a port of a reference library

Why this is not a duplicate: see feedback.md. Predicted iteration cycles: 2.
