# DESIGN.md — mido-clip-assembly

## 1. Title

Add concatenation and overlay assembly to MIDI files

Verb-led, 7 words, names the subsystem (building one MIDI file out of several).

## 2. Shape classification

- Shape: **O-Pipeline-hard** (`SHAPES.md` / `PLAYBOOK § Pattern 12`).
- Pass-rate target: **STANDARD mode ceiling ≤50%, design target 3-4/10.**
- Best agent: Vega / Orion. Dominant verdict predicted: MISSED_REQUIREMENT.

## 3. Public API surface

- `mido.concat_files(files)` — lays an iterable of at least one file end to end.
- `mido.overlay_files(files)` — lays them over each other from tick 0, fitting them into the
  channel-and-port space and weighing each by its own tempo.
- Both return a type 1 file and are reachable as `mido.midifiles.*`.
- `ValueError` — an empty iterable, a type 2 file, differing resolutions, or no free port.

No new message type, no new meta type, no new `MidiFile` method.

## 4. Revision history — three rounds of cuts, each one forced

| Round | Cause | Action |
| --- | --- | --- |
| R1a | 256 effective LOC, under the design target | grew `remove_range`, `align_bars`, the meter map |
| R2 | **similarity: three Adjacent matches**, all on a `[start, end)` window extractor that rebases to zero and reconstructs pre-window state | deleted `MidiFile.excerpt` (75 tests); added `overlay_files` |
| R3 | **similarity: a fourth match**, on `remove_range`, sharing the half-open window and the boundary-state reconstruction at the cut | deleted the whole time-window family; narrowed to assembly; added port allocation, name matching, tempo weighing, bar gaps, output resolution |
| R4 | **user requirement: description under 400 words** | cut the bar grid, `align_bars`, `gap_bars`, `match_names`, the `ticks_per_beat` override, resolution rescaling and track-name numbering |

After R3 the similarity surface was clean: no window, no boundary-state reconstruction, no note
handling at a cut. What remained in the neighbourhood was generic mido mechanics that any
file-building operation performs — absolute-time conversion and a single `end_of_track` — plus the
type 2 rejection, which mido itself performs in `merged_track`.

### R4 and the LOC trade-off — recorded because it is the known risk

A ≤400-word description and the effective-LOC floor pull against each other for this feature, and
the numbers were measured, not guessed:

| Variant | words | effective LOC |
| --- | --- | --- |
| R3 as written | 1008 | 443 |
| R3 compressed, zero rules lost | 698 | 443 |
| R3 minus five features | 653 | ~338 |
| **R4, as shipped** | **399** | **285** |

Cutting five whole features bought only 45 words: the word count is dominated by the irreducible
core (position and length definitions, the state model, the dedup and closing rules), and that core
is where the implementation lives. **The user was shown this table and chose the under-400-word
option**, accepting that 285 effective LOC sits above the 250 sprint floor but below the 400
platform auto-block. That is a deliberate, recorded decision, not an oversight.

## 5. Canonical output form

Positions are absolute ticks: the running sum of `time` over a track. Track length is the last
message's position, file length the largest, `end_of_track` counted.

- **Strikes.** A `note_on` above velocity zero opens a strike of `(channel, note)`; a `note_off`, or
  a `note_on` at velocity zero, closes the oldest open one and is ignored when none is open. A pair
  may hold several.
- **Track state**: latest `program_change`, `pitchwheel`, `aftertouch` per channel,
  `control_change` per channel and control, and latest `track_name`, `instrument_name`,
  `midi_port`, `channel_prefix`. **File state**: latest `set_tempo`, `time_signature`,
  `key_signature`, read across tracks by position then track.
- **Concat**: each file keeps its own length; tracks join by place, a missing one adding nothing;
  notes open at a file's end are released there (velocity 0, oldest first) and again at the end; a
  state message at position 0 of a later file is dropped when it sets the value already in effect,
  file state against file state and the rest per track; one `end_of_track` at the total length.
- **Overlay**: every file starts at 0; all tracks kept file by file; notes released at their own
  file's end; every track closed at the longest length.
- **Tempo**: the first file passes through; every later one has each tick weighed by the tempo over
  it and the weighed total reaches the result's tempo in one rounding, halves away from zero. A file
  with no tempo reads as 500000. Only the first file's tempo, meter and key survive.
- **Slots**: a track belongs to the port its first `midi_port` names, else 0; a file's tracks
  sharing a port move together and those on other ports apart. The first file keeps its ports and
  channels. Each later group takes the lowest port with room for its melodic channels and there the
  lowest free channels in ascending order. Channel 9 is shared, never moved, and costs no free
  channel. A channel is used when any message names it, `channel_prefix` included. A group off port
  0 opens each track with a `midi_port`; the files' own are dropped.

## 6. Description

`meta.md`, plain prose, 5 body paragraphs each under 100 words, **399 words total**.

## 7. File footprint

Measured on the shipped `solution.patch`:

| Action | Path | Raw | human-effective |
| --- | --- | --- | --- |
| NEW | `mido/midifiles/arrange.py` | +434 | 278 |
| MODIFY | `mido/midifiles/__init__.py` | +3 | 3 |
| MODIFY | `mido/__init__.py` | +4 | 4 |

TOTAL raw 441, **human-effective 285**, 3 files. Above the ≥250 sprint floor and the ≥2 file floor;
below the 400 platform auto-block, by the decision recorded in § 4.

## 8. Solution outline

```
_absolute / _build_track / _track_length / _file_length / _playback_order
_rescale(position, numerator, denominator)   # halves away from zero
_is_strike / _is_release / _message_channel / _strike_off / _same_value
_prepare(files, what)                        # type 2 and resolution gate
class _TempoMap:   opening; weigh
class _Timeline:   at
class _FileState:  apply; carries
class _TrackState: apply; release; carries; release_messages
_track_port / _group_channels / _melodic / _fresh_port / _take_channels
_place_files / _overlay_track
concat_files / overlay_files
```

No fixpoint loop, no recursion. `_TrackState` is the shared kernel: concat uses it for join dedup
and note closing, overlay for note closing after the channel move.

## 9. Test file outline

Path: `tests/midifiles/test_arrange_45a5c4.py` (random suffix; no banned marker). Imports only
symbols that exist at the base commit, so the module imports there and each test fails at runtime on
`AttributeError`. Builders take absolute positions; `events(track)` returns `(position, message)`
pairs with time normalised, so assertions compare exact messages at exact positions.

95 tests over: concat layout · note closing · join dedup · overlay layout · channel allocation ·
port allocation · overlay file meta · tempo weighing · resolution and type · errors.

## 10. Forced signatures

meta.md pins `concat_files(files)`, `overlay_files(files)`, the `MidiFile` return, the type 1
result, and `ValueError`. Closing `note_off` messages are pinned to velocity 0 because a bare
`Message('note_off')` defaults to 64 in this repo.

## 11. Predicted trap matrix

| # | Trap | Why agents hit it | Catching test |
| --- | --- | --- | --- |
| 1 | Tempo weighed tick by tick, not by the opening tempo | reading one tempo is the obvious version and is right for most fixtures | `overlay_weighs_each_stretch_of_tempo` |
| 2 | `note_on` velocity 0 is a release | needed at every file end in both functions | `concat_velocity_zero_note_on_closes_strike` |
| 3 | Strikes counted, not a set | a set loses the second strike, emitting one closing `note_off` instead of two | `concat_closes_each_open_strike` |
| 4 | Channel 9 shared and free | remapping every channel uniformly is the obvious loop | `overlay_shares_the_percussion_channel` |
| 5 | Allocation per port group, not per file | treating a file as one unit is simpler and right until a file spans two ports | `overlay_moves_a_files_port_groups_apart` |
| 6 | Dedup only at position 0 of a later file | dropping every redundant state message is the easy version | `concat_keeps_state_at_nonzero_position` |

Traps 2, 3 and 4 are interdependent (one strike model, one allocator, used at every file boundary in
both functions); 1 and 5 are misdirecting. STANDARD needs ≥2 interdependent + misdirecting.

**Every trap proven by mutation.** Fourteen wrong implementations were written into the reference one
at a time and the suite re-run; **all fourteen were caught**, by between 1 and 8 tests each. Probes
are scratch-only and never shipped.

## 12. Tier + category

Olympus · STANDARD (user asked for it by name) · feature-request · sub-rank target Olympus-Okay,
given the LOC decision in § 4.

## 13. Predicted pass rate

**20-40%** (2-4 of 10). Every rule is stated, so the difficulty is in doing rather than knowing.
0% → redesign; >50% → too easy, and the remedy is scope, not wording.

## 14. Quality gate

- [x] Exclusivity: no PR implements concatenation or overlay
- [x] Similarity: every matched capability has been removed
- [x] Recency, licence, speed, flakiness, dedup — all as recorded in `feedback.md`
- [x] Canonical form spelled out; ≤1 codebase-inferable requirement
- [x] Description map walked in both directions after every cut
- [x] 14 of 14 mutations caught
- [ ] **human-effective LOC 285 < 400** — known and accepted, see § 4

## Why this is not a duplicate

Every similarity match so far keyed on file-level tick-window editing — extracting a window in three
reports, removing one in a fourth. Neither remains. What the submission does contain has no
counterpart in any of them: laying files end to end with join dedup and note closing, and laying
them over each other with port-and-channel slot allocation and piecewise tempo weighing. No approved
problem touches MIDI, symbolic music or tick-domain timing.
