# Add splits, best efforts and pauses to tracks

Add analysis methods to `GPXTrackSegment`, `GPXTrack` and `GPX`. Before writing anything, read how the existing statistics on these classes are computed and how a track and a file build theirs from their segments, because the new methods follow the same rules.

A track or file is one trip through its segments in order: distance and elapsed time carry on from segment to segment, but nothing between segments counts, and elevation smoothing starts afresh in every segment. Distances are horizontal, like `length_2d()`.

`get_point_at_distance(distance)` and `get_point_at_time(time)` return a new `GPXTrackPoint` at that distance from the start or at that datetime. They return None when the track has no position there, for example before its start, after its end or in a gap between segments.

Latitude, longitude, elevation and time are interpolated linearly between the two surrounding points, elevation and time only when both have one. For a time, those two points can come in either order, so a recording whose clock steps back still has a position between them. Where that distance or time occurs more than once, even at a segment join, the first occurrence counts.

`get_splits(split_length, stopped_speed_threshold=None)` cuts the track into pieces of that many meters, `get_time_splits(split_duration, stopped_speed_threshold=None)` into pieces of that many elapsed seconds, the last piece taking what remains. A track without points gives no splits, and one with points but no length, or for time splits no elapsed time, is one piece. Each is a `TrackSplit` named tuple with `start_distance`, `end_distance`, `start_time`, `end_time`, `duration`, `moving_time`, `stopped_time`, `moving_distance`, `stopped_distance`, `uphill` and `downhill`.

A split starts and ends where the track first reaches its boundaries, except that the last one ends when the last point was recorded. Its duration is the time between those moments without the gaps between segments, and it is None only when it needs a missing time, so a point without a time in the middle of a segment does not matter. A segment whose only untimed point lies inside a split is a quick way to check this.

Moving and stopped figures and climbing are the ones `get_moving_data()` and `get_uphill_downhill()` count with the same threshold. Those methods stay exactly as they are. Work out from their code which steps they leave out, how they measure a step and how they smooth elevations, and follow the same rules. A step that does not move at all, for example, is neither moving nor stopped there.

A track's splits therefore add up to those totals, and to `get_duration()` when every point has a time. A good check is that they do on every track and file of the sample recordings the existing tests use, with the default threshold and with another one.

What lies between consecutive points, or consecutive points with an elevation for climbing, is shared between splits in proportion to the distance or elapsed time in each. Share each step's own figures instead of measuring the cut pieces again, so nothing is lost or counted twice. Anything happening exactly on a boundary goes to the split starting there.

`get_fastest_effort(distance)` returns a `TrackEffort` named tuple (`start_distance`, `end_distance`, `start_time`, `end_time`, `duration`) for the stretch of that length taking the least elapsed time, leaving its start at the last moment the track is there and arriving at its end at the first. `get_farthest_effort(duration)` returns the stretch of that elapsed time with the most distance, from the first position at its start to the last at its end.

Ties go to the earliest start, and durations less than a millisecond apart or distances less than a millimeter apart count as ties. Stretches that start or end between points get interpolated times and positions, so on a track moving at a steady speed many of them tie while differing in the last digits; such a track makes a good test for both efforts.

Time splits return an empty list and efforts return None unless every point has a time and none is earlier than the point before it. Efforts also return None when they are longer than the track. This time rule is only for them; the point lookups above still work on tracks that break it. A split size, effort distance or effort duration that is not positive, NaN included, raises `ValueError`.

`get_pauses(min_duration=0, stopped_speed_threshold=None)` lists `TrackPause` named tuples with the same five fields, in order. A pause is a run of consecutive steps between timed points, none of them going back in time, where each step either counts as stopped in `get_moving_data()` or does not move at all. It is listed when it lasts some time and at least `min_duration` seconds.

`gpxinfo --splits LENGTH` (kilometers, miles with `-m`) prints after every part's statistics a line `Split #N: <start> - <end>: <duration> (moving <moving time>), uphill <uphill>, downhill <downhill>` per split, then `Fastest split: <start> - <end> in <duration>` for the fastest effort of that length if there is one, in its usual formats.
