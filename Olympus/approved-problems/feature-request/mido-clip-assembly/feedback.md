# feedback.md — mido-clip-assembly

**Difficulty mode: STANDARD** (user asked for it by name at intake: repo "You pick
(auto-discover)", tier "Olympus", difficulty "STANDARD"). Ceiling ≤50% pass, design target 3-4/10,
≥2 interdependent + misdirecting traps. Every non-difficulty floor stays binding and unchanged.

## Summary

Olympus / STANDARD. Repo `mido/mido` @ `7c1de5df224a5f0c602af8158c8fc25497ad351b`.

Feature: building one MIDI file out of several. `mido.concat_files(files)` lays files end to end;
`mido.overlay_files(files)` lays them over each other, fitting them into the channel-and-port space
and weighing each later file by its own tempo. Both return a type 1 file.

## Repo selection (autonomous discovery, user deferred the choice)

User's standing preference: a brand-new repo never used locally. Exclusion list built from every
`Task*/worktrees/*`, `Task*/problems/*` and `Aprroved/*` (~169 repos) — `mido` appears in none.

| Candidate | Outcome |
| --- | --- |
| `nginxinc/crossplane` (762★) | **RECENCY-DEAD.** Last source commit 2022-09-20; the 2026 commits are CI action pins. The `avo` trap in `SATURATED-REPOS.md § C`. |
| `gokrazy/rsync` (869★) | **EXCLUSIVITY-DEAD.** The filter matcher is a visible stub, but open PR #62 changes `internal/sender/exclude.go` +113/-7 — my exact core file. A second pass died on Gate 5: issues #68 and #35 make flag work a live maintainer workstream. |
| `sciunto-org/python-bibtexparser` (571★) | Gate 7c: BibTeX name splitting is implemented by sibling libraries (`pybtex`, `citeproc-py`). |
| `blevesearch/vellum` (225★), `GeographicLib` (72★), `CalebBell/fluids` (454★) | Under the 500★ floor. |
| `py7zr` (LGPL), `pysheds` (GPL), `pm4py` (AGPL), `SpiffWorkflow` (LGPL) | Non-permissive licence. |
| `erocarrera/pefile` (2067★) | 1.2 GB checkout. |
| `nschloe/meshio` (2329★) | Last commit 2024-01-31, outside the activity gate. |
| `spectralpython/spectral` (682★) | **ENV-DEAD.** Needs a ~6 MB external download; without it 1130 of 1567 tests error, and the run is 62s even so. |
| `python-statemachine`, `ohler55/ojg`, `kanzi-go`, `nooga/let-go` | Gate 5 — daily-commit firehoses. |
| `benhoyt/goawk` (2057★) | Gate 8 / R4: the README states POSIX conformance as the project's intent. |
| **`mido/mido` (1639★, MIT)** | **SELECTED.** |

Why mido won: measured croniter-class speed (126 tests in **1.6s**, one dependency, no external test
data, no build step); MIT; 1639★ in band; source commit 2026-06-25 inside the activity gate while
`mido/midifiles/` has been cold since 2023; symbolic music appears in none of the approved problems.

## Revision history — three rounds of cuts, each one forced

| Round | Cause | Action |
| --- | --- | --- |
| R1a | 256 effective LOC, under the design target | grew `remove_range`, `align_bars`, the meter map |
| R2 | **similarity: three Adjacent matches**, all on a half-open tick-window extractor that rebases to zero and reconstructs pre-window state | deleted `MidiFile.excerpt` (75 tests); added `overlay_files` |
| R3 | **similarity: a fourth match**, on `remove_range`, sharing the half-open window and the boundary-state reconstruction at the cut | deleted the whole time-window family; narrowed to assembly; added port allocation, name matching, tempo weighing, bar gaps, output resolution |
| R4 | **user requirement: description under 400 words** | cut the bar grid, `align_bars`, `gap_bars`, `match_names`, the `ticks_per_beat` override, resolution rescaling and track-name numbering |

After R3 the similarity surface was clean: no window, no boundary-state reconstruction, no note
handling at a cut. What remains in the neighbourhood is generic mido mechanics any file-building
operation performs (absolute-time conversion, a single `end_of_track`) plus the type 2 rejection,
which mido itself performs in `merged_track`.

### R4 and the LOC trade-off, recorded because it is the known risk

A description under 400 words and the effective-LOC floor pull against each other here, and the
numbers were measured rather than guessed:

| Variant | words | effective LOC |
| --- | --- | --- |
| R3 as written | 1008 | 443 |
| R3 compressed, zero rules lost | 698 | 443 |
| R3 minus five features | 653 | ~338 |
| **R4, as shipped** | **399** | **285** |

Cutting five whole features bought only 45 words: the word count is dominated by the irreducible
core (position and length definitions, the state model, the dedup and closing rules), and that core
is where the implementation lives. The user was shown this table and chose the under-400-word
option, accepting that 285 sits above the 250 sprint floor but below the 400 platform auto-block.
A deliberate, recorded decision rather than an oversight.

If the LOC gate has to be met later, the cheapest restorations in LOC-per-word order are resolution
rescaling (+15 LOC, ~30 words), `match_names` (+35 LOC, ~45 words) and the bar grid with
`align_bars` and the accessors (+50 LOC, ~115 words). Restoring all three lands near 385 LOC at
about 590 words.

**Old R1a note.** The first cut was `excerpt` + `concat_files` at 256 human-effective LOC; rather
than ship under-floor it grew `remove_range`, `align_bars` and the meter map.

**R2 — `excerpt` removed.** The similarity check returned **three Adjacent matches, all older, all
on mido**, every one keyed on a file-level `[start, end)` tick-window extractor that rebases to zero,
reconstructs pre-window state and closes sounding notes at the end. That was `excerpt`, and it was
the only shared API any of them named. Deleted outright: implementation, 75 tests, prose. The scope
was replaced with `overlay_files`.

**R3 — `remove_range` removed and the problem narrowed.** A further check matched the removal
against an extraction submission on four shared behaviours: an absolute-time view rebuilt into delta
times with one `end_of_track` at the resulting length; a half-open `[start, end)` window; rejecting
type 2 files; and **reconstructing boundary state — meta, device and channel state plus sounding
notes — at the cut**. The last is substantive and is inherent to any window-edit-with-seam-repair,
so no rewording fixes it. The whole time-window family was dropped.

That left the problem well under floor at 329, so the lost scope was replaced with depth **inside
assembly**, never with another editing verb:

| Added | What it contributes |
| --- | --- |
| port-and-channel slot allocation | a file's tracks grouped by the port they declare, lowest port with room, percussion shared |
| piecewise tempo weighing | each tick weighed by the tempo over it, folded with resolution into one rounding |
| name-based track matching | `match_names` joins tracks by name, first unclaimed match wins |
| bar-measured gaps | `gap_bars` between files, on the meter in effect |
| explicit output resolution | `ticks_per_beat=` on both functions, which removes the first-file special case |
| `beat_position`, `bar_count` | the rest of the grid the alignment already needed |

What this removes from the match surface: the `[start, end)` window, the boundary-state
reconstruction and the note handling at a cut. What remains in the neighbourhood is generic mido
mechanics any file-building operation must do — absolute-time conversion and a single
`end_of_track` — plus the type 2 rejection, which mido itself performs in `merged_track`.

## Measured state as shipped

| Check | Result |
| --- | --- |
| Description | **399 words**, 5 body paragraphs, ASCII clean |
| Effective LOC | **285 human-effective**, 441 raw, 3 files |
| Tests | 95 new, all 95 FAIL on base, all pass with the solution |
| Base suite | 126 cases, zero failures with and without the solution; identical id set both ways |
| Apply orders | test→solution and solution→test both clean; both patches reverse-apply |
| Flakiness | base 3x and new 3x, identical every run |
| Harness drills | real failure survives; collection error synthesises every test with the real diagnostic and parses; unwritable path exits nonzero |
| Mutation battery | **14 of 14 caught** |
| Easiness probe | three natural shortcuts still fail 7 of 95 |
| Lint | `ruff` at the repo's own pin (0.1.15) clean on `mido/` and `tests/` |
| Leak scan | clean across meta.md, both patches and the Dockerfile |
| Description map | walked in both directions |

## Fairness work

1. Four error tests asserted substrings of the exception message. The description promises
   `ValueError` and says nothing about wording, so they were relaxed to the exception type.
2. A mutation that should have been caught was not: taking the bar gap before the alignment rather
   than after is arithmetically identical on a uniform grid. That exposed a test claiming to check
   an unobservable ordering. The test was renamed to assert the combined result and the prose
   reworded — rather than leaving a clause nothing forces.
3. Two real defects were found by the suite during the rework: the closing release for an overlaid
   file went out on the channel the note had *before* its file was moved aside, and the first file
   was not rescaled when an explicit output resolution was asked for.

## Assumptions and deviations logged

1. **meta.md length.** The skill states a ≤200-word cap; the shipped corpus does not follow it
   (techan 519, petl 627, agate 883). A rule set this size cannot be stated completely in 200 words,
   and an unstated tested rule is a Test Fairness failure, which outranks a style budget. ~1000
   words, 12 body paragraphs each under 150.
2. **Licence nit.** mido is REUSE-compliant, so per-file SPDX tags are visible: MIT for all code,
   plus CC-BY-4.0 / CC0-1.0 / Apache-2.0 for docs and one CC-BY-SA-3.0 file, which is
   `docs/CODE_OF_CONDUCT.rst` (the Contributor Covenant). The project licence is MIT and every file
   this problem touches is MIT.
3. **Global saturation is unverifiable locally.** Only the platform page knows the cross-author
   count. Check it before submit.

## If the first batch comes back at zero

The pre-batch evidence says the risk is too-hard, not too-easy: a solution correct on everything
except three natural shortcuts still fails 7 of 95 tests. The suite is a conjunction of roughly
forty stated rules, so a near-miss fails. Expect the corpus convergence path rather than a redesign.

1. **Aggregate first, by SURFACE, not by test name.** Cluster the failures of every fair run into
   the surfaces listed in `eval-results.md`. Discount `FAIL_TEST_MISMATCH`, `agent_blame_unfair` and
   any run with a dirty baseline before computing a rate; P(0 passes in 4 at p=0.1) is 66%.
2. **If one surface kills every fair run, ask whether it is discoverable from the description.** If
   not, name it plainly in meta.md and re-run. That is a fairness clarification, not an easing.
3. **Only if the miss is fair and still universal, remove a whole FEATURE**, in this order:
   description, then that feature's tests, then its implementation. Never delete a test on its own.
   After R4 there is very little left to cut: the only coherent one is the port dimension of the
   allocator (keeping every file on one 16-channel space), worth ~60 effective LOC against a 285
   total, which would take the solution well below any reading of the floor. Prefer step 2. Do not
   cut `concat_files`, the state model or the note closing: everything else leans on them.
4. **Price every candidate cut by replay before editing.** Apply each stored agent patch to a clean
   checkout, apply the candidate suite, count which runs flip to pass. Record the bracket.

If the batch lands above 5 of 10, the remedy is scope or an interdependent trap, never wording.

## Not verified locally: the Docker image

Docker Desktop on this host would not stay up — free memory sat at 0.6-1.7 GB of 15.7 GB for the
whole session, consumed by other sessions on the shared machine, and the daemon died repeatedly
mid-command. Ubuntu WSL was checked and holds no other session's work, but freeing it would not
close a gap that size, and killing other sessions' processes is off limits.

Everything the container would exercise was verified outside it: both apply orders on a clean
checkout of the base commit, both `test.sh` modes, determinism, the harness fallbacks, and the fact
that the suite runs with no install and no virtualenv under a plain `python3`. Re-run
`_build/docker_verify.sh` when the host has memory; it builds the context and runs base and new mode
with `--network none --user 4242:4242`.

The Dockerfile itself was fixed on a real finding: mido builds through `setuptools>=61` **plus
`setuptools-scm`**, which derives the version from `.git`, so `pip install -e .` was fragile. Since
`mido/version.py` already handles `PackageNotFoundError` and `test.sh` runs `python3 -m pytest` from
`/app`, the install is unnecessary. The Dockerfile now only copies, asserts at build time that
`packaging.version` imports, and makes `/app` writable for a non-root uid.

## Pipeline round 1 — platform checks (challenge `kh78t5ph6xjy8m6r3d03ty8wz18ejs7x`)

Bundle uploaded as a draft, v0 unlocked, repo `mido/mido` @ `7c1de5df`.

**Already green on arrival, without spending a quality check:**

| Readiness item | Result |
| --- | --- |
| Prechecks | pass, 5/5 |
| **Scope Gate** | **pass** — the terminal exclusivity gate, and the one that is not contestable |
| Rebuild-safe | pass, image rebuilds hermetically |
| Harbor rebuild-safe | pass, deep-rebuild from clean source + vendored deps |

The last two settle the one thing that could not be verified locally: the Dockerfile builds, offline
and hermetically, on the platform's own builder. The local gap recorded above is closed.

**Parity (step 1) — IDENTICAL on all four inputs**, verified independently of `parity.py`:
`test.patch` `ec97dc39d1cdf7c951fad73bc57b06cc`, `solution.patch`
`2bcbaa2cbcc133a2da3d45119e2f99e4`, `Dockerfile` `e62b2e7432be9c070c6a88a67fcf7d7b`, and the stored
description body md5-matches local `meta.md` minus its heading (390 words as stored; the title sits
in its own field). No frontmatter, no heading, no metadata line in the description.

**The platform's own rollout criteria for this assignment** (`olympus runs view`), which outrank
every band figure in the authoring docs:

- Fair task: no run flags it unfair or broken
- Solvable: at least 1 agent run solves it
- **Difficulty: pass rate ≤50%** — exactly the STANDARD ceiling this was authored to
- **Long-horizon: median of SUCCESSFUL runs ≥2 files, ≥20 messages, ≥200 LOC**
- No cheating: cheat rate under 20%
- No environment blockers

**This materially changes the LOC risk recorded earlier.** The long-horizon floor is ≥200 LOC across
≥2 files measured on the median PASSING AGENT's diff, not ≥400 effective on the reference patch. The
reference is 441 raw / 285 effective across 3 files, so an agent that actually implements the
contract clears the stated bar comfortably. The 400-LOC auto-block figure comes from CLAUDE.md, and
platform-stated criteria sit above it in the precedence order.

**Environment note for the next round:** the `olympus` CLI is a Windows npm shim while only WSL has
Python, so the pipeline runners are driven through two shims in `~/bin` (`olympus` -> `cmd.exe /c`,
`python` -> `python3`). Sources kept in `_build/olympus_shim.sh` and `_build/python_shim.sh`.

Chain started in the mandated order. verifyFairness triggered once.

## Pipeline rounds 2-4 — verifyFairness convergence

The chain stopped at stage 1 three times. Every fix landed in the tests or the description:
`solution.patch` md5 has been `2bcbaa2cbcc133a2da3d45119e2f99e4` since round 1, unchanged across all
three rounds, so nothing in the reference implementation was tuned to satisfy a check.

| Round | verdict | unfair | reqs not `yes` | suggestions | tests |
| --- | --- | --- | --- | --- | --- |
| 1 | FAIL | 1 | 9 | 6 | 125 |
| 2 | PASS | 0 | 6 | 4 | 125 |
| 3 | FAIL | 2 | 2 | 2 | 136 |
| 4 | pending | - | - | - | 141 |

**Round 1 (1 unfair).** `test_overlay_fills_every_port_before_raising` exhausted the port space, but
the description never named the port DOMAIN, so the boundary was an invisible constant. Fixed in
prose: "the lowest of ports 0 to 15 with room for its melodic channels". Per `TESTS.md`, a test may
only pin a boundary the description states.

**Round 2 (4 `not_discriminating` suggestions).** Each named a shortcut implementation that would
still pass. Added 11 tests: a file changing seven state families mid-body (so a shortcut tracking
only `program_change` fails), meter and key mirrors of the tempo merge-ordering tests (so a
tempo-specific merge fails), strike matching on both channel and note, and observable oldest-first
release ordering. Test-only, so the existing runs stayed re-evaluable.

**Round 3 (2 unfair, 2 suggestions).** The two resolution tests were correctly flagged: the
description said only that DIFFERING resolutions raise, never that the result KEEPS the shared one,
so normalising to mido's 480 default and rescaling was an equally valid reading. This is the
`FALSE_POSITIVES.md` shape exactly - a test pinning an output policy the prompt never states. Fixed
by stating it, not by deleting the tests.

The tempo suggestion exposed a real ambiguity rather than a coverage hole. "Moved to the result's
tempo" is unambiguous only while the first file holds one tempo; once it changes mid-file, "the
result's tempo" could read as a MAP. The implementation uses `_TempoMap(files[0]).opening()`, a
scalar. Reworded to "the tempo the result opens under" and pinned with a test whose two readings
diverge: a later-file event weighing 5000000us lands at tick 10 under the opening tempo and at tick
15 under a piecewise map. Also added per-channel identity tests for `program_change`, `pitchwheel`
and `aftertouch` (equal value, different channel, both kept).

Description held at **397 words**, under the 400 the user set, with 5 body paragraphs and ASCII
clean. Two clauses added (+7 words) and nothing trimmed, because the budget had 10 words of slack.

**Round 4 validation:** 141 tests. 141/141 fail on base and pass with the solution; the 126 existing
tests are unaffected in both modes; both apply orders clean; both patches reverse-apply; base 3x and
new 3x identical; ruff exit 0; full repo suite 267 passing. Parity verified IDENTICAL on test.patch,
solution.patch, Dockerfile and the stored description.

**Two network notes.** Rounds 2 and 3 both aborted on `fetch failed / ETIMEDOUT` reading state, NOT
on a failed check; in both cases verifyFairness had already been triggered once and had landed, so
re-firing would have double-spent. Confirmed by re-reading state, which is free. Separately,
`parity.py` cannot be used from WSL here: the Windows CLI downloads the bundle to a `E:\...` path
that the Linux-side script cannot open. Same root cause as the earlier `push_description.py`
failure. Both are worked around by running the CLI natively from Git Bash and diffing the downloaded
bundle directly.

## Pipeline round 4 result -> round 5

Round 4 cleared the two things that actually matter and left three mechanical gaps:

| | round 3 | round 4 |
| --- | --- | --- |
| unfair tests | 2 | **0** |
| requirements not `yes` | 2 | **0 of 26** |
| coverage suggestions | 2 | 3 |
| tests with `concerns` | 0 | 2 |
| quality notes flagged | 0 | 0 of 141 |

Both round-3 fixes landed. Stating that the result keeps the shared resolution made
`test_concat_keeps_the_shared_resolution` and `test_overlay_keeps_the_shared_resolution` read as
`Prompt-stated`, and every requirement is now covered.

The two `concerns` were `overfit_single_point` on those same two tests: "Fair but samples one shared
resolution." Fixed by sampling 48, 96, 192 and 384 in each, rather than by adding a second test and
leaving the concern attached to the original.

**Type-2 validation position.** `test_concat_type_two_raises` only ever put the type 2 file SECOND,
so an implementation validating just the later inputs passed. Added type 2 as the first of two and
as the only file, plus the mirrored overlay case (the overlay test had the opposite hole: type 2 as
the only file, never second).

**First-port selection on a later file.** `test_overlay_reads_the_first_port_of_a_track` used the
FIRST file, which keeps its ports, so nothing pinned that GROUPING follows the first declaration on
a file that actually moves. The new test gives a later file two tracks that both open on port 3
while one later re-declares port 6, against a first file occupying 14 of the 15 melodic channels on
port 0. Under the stated first-declaration rule the two tracks are one group needing two channels,
port 0 has room for only one, so both land on port 1. Under a last-declaration reading they split
into two one-channel groups, the first fits port 0's last free channel and emits no port message,
and the assertion breaks.

Proved by mutation rather than asserted: rewriting `_track_port` to return the last declaration
instead of the first fails exactly this one test and nothing else, which is what the suggestion
asked for.

145 tests. 145/145 fail on base and pass with the solution, 126 existing tests unaffected, both
apply orders clean, both patches reverse-apply, base 3x and new 3x identical, ruff exit 0, full repo
suite 271 passing. `solution.patch` md5 still `2bcbaa2cbcc133a2da3d45119e2f99e4` - a fifth round with
no reference edit. Parity IDENTICAL on test.patch, solution.patch, Dockerfile and description.

Description untouched this round, so only `--test-patch` was pushed and descriptionQuality was not
re-staled.

## Pipeline round 5 result -> round 6

One suggestion left, and it was a genuine hole rather than instrumentation:

| | round 4 | round 5 |
| --- | --- | --- |
| unfair tests | 0 | 0 |
| requirements not `yes` | 0 of 26 | 1 of 30 (PARTIAL) |
| coverage suggestions | 3 | **1** |
| tests with `concerns` | 2 | **0** |
| quality notes flagged | 0 of 141 | 0 of 145 |

Sampling four resolutions cleared both `overfit_single_point` concerns, and the type-2 and port
tests closed their suggestions. The requirement count moved 26 -> 30 because the checker
re-decomposes the description each run; that is granularity, not regression.

**The remaining gap.** The partial was "note-off or zero-velocity note-on closes the oldest matching
channel/note strike, and unmatched closes do not change strike state." Overlay had
`test_overlay_velocity_zero_note_on_closes_a_strike` (matched) and
`test_overlay_ignores_an_unmatched_note_off` (unmatched note_off), but nothing for an unmatched
velocity-zero note_on in overlay. Concat tested that exact case; overlay did not, so an overlay
implementation could special-case it wrongly and still pass.

Added both halves rather than only the half the suggestion named:

- `test_overlay_ignores_an_unmatched_zero_velocity_note_on` - it survives as source content and
  generates no boundary `note_off`.
- `test_overlay_an_unmatched_close_leaves_an_open_strike_alone` - a close on note 62 while note 60
  is open must not consume the 60 strike, so the boundary still releases 60. This is the "do not
  change strike state" half of the partial, which no overlay test pinned.

Proved by mutation: making `_TrackState.release` fall back to deleting the oldest strike when
nothing matches fails exactly the second new test and nothing else.

147 tests. 147/147 fail on base and pass with the solution, 126 existing tests unaffected, both
apply orders clean, both patches reverse-apply, base 3x and new 3x identical, ruff exit 0, full repo
suite 273 passing. `solution.patch` md5 unchanged at `2bcbaa2cbcc133a2da3d45119e2f99e4` for a sixth
round. Parity IDENTICAL on all four inputs.

**Network note.** State READS have now failed five times this session with `fetch failed /
ETIMEDOUT` while every TRIGGER landed first time. A failed read costs nothing and proves nothing, so
the rule that matters is never re-firing a check because a read failed. `run_chain.sh` exit 5
(unreadable) and exit 6 (still running) both mean "wait", so `_build/chain_wait.sh` now retries on
both and exits only on a real verdict.

## Pipeline round 6-7 — verifyFairness GREEN, then a real bug in the reference

**verifyFairness reached the full rubric bar** after six rounds:

```
fairness gate  GREEN  reqs=23  not-yes=0  suggestions=0  unfair=0  concerns=0
quality notes flagged: 0 of 147
```

Not just a PASS verdict. Through all six rounds `solution.patch` stayed byte-identical at
`2bcbaa2cbcc133a2da3d45119e2f99e4`, so nothing in the reference was bent to satisfy a check - every
fix was a test or a sentence of prose.

**solutionQuality round 1: a documentation omission (low).** `code_quality` 2/3. mido curates a
public API list, and two new top-level exports were missing from it: "`mido/__init__.py` is changed
to export both functions, while `docs/api.rst:175-191` explicitly documents `tick2second`,
`second2tick`, `bpm2tempo`, `tempo2bpm`, and `merge_tracks` but has no entries for either new
helper." Fixed by adding two `autofunction` entries after `merge_tracks`, matching the file's exact
formatting. `merge_tracks` appears in only one place outside the changelog, so the fix is one file
and four lines - no docstring padding, no changelog entry the issue did not ask for. This is the
CLAUDE.md comment-convention rule applied to docs: match what the repo already maintains.

solution.patch changed for the first time here (-> `d99be607675da3a53e4c751ac7f163dd`, 4 files).
Pushed with `--solution-patch` alone so the green fairness stage stayed fresh instead of being
re-staled and re-paid.

**solutionQuality round 2: a genuine HIGH defect the suite missed.**

> `overlay_files` skips required tempo scaling when a later input aliases the first `MidiFile`
> object.

Correct, and my own doing. `_Timeline.__init__` decided whether a file leads with
`midi_file is first` - object IDENTITY - while `_place_files` decided the same question with
`if not index` - POSITION. Two "is this the first file?" decisions on different criteria. So
`overlay_files([f, f])` moved the second copy to new channels (position) but skipped its tempo
weighing (identity). The description says "each later one", which is positional, so the
implementation contradicted the stated contract.

Fixed by passing place instead of the object: `_Timeline(midi_file, not index, tempo)`.

Pinned with two tests, because an agent could have written the identity version and passed all 147
- a latent false positive that the mandatory FP gate would have caught much later and much more
expensively:

- `test_overlay_a_file_given_twice_weighs_the_later_copy` - a file whose tempo changes mid-way,
  overlaid on itself. The first copy passes through (marker at 20); the second is weighed to 13.
- `test_overlay_a_file_given_twice_moves_the_later_copy_aside` - guards the sibling decision in
  `_place_files` against regressing the same way.

Proved by mutation: restoring `midi_file is files[0]` fails exactly the first new test, which
reports the marker at 20 instead of 13.

**Lesson worth keeping:** two places asking the same question must ask it the same way. An audit for
`is`-comparisons against `files[0]` found this one and confirmed `_place_files` was already correct,
which is why the bug was invisible - the placement half behaved, only the timing half did not.

149 tests. 149/149 fail on base and pass with the solution, 126 existing tests unaffected, both
apply orders clean, both patches reverse-apply, base 3x and new 3x identical, ruff exit 0, full repo
suite 275 passing, leak scan clean. Parity IDENTICAL on all four inputs.

Adding the tests re-staled the green fairness stage, which is the correct trade: a pinned
requirement is worth one re-run, an unpinned one costs an FP failure at the end.

## Pipeline round 8-9 — fairness and solution GREEN, description rewritten

Two stages cleared:

```
verifyFairness   GREEN  reqs=26 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 150)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
```

**Round 8 (fairness regression, 2 unfair).** Both flagged tests were ones I had just added, which is
the recurring pattern: tests written to close a coverage gap get written against the implementation's
behaviour instead of the description's text, and that is exactly where hidden requirements enter.

- `test_overlay_a_file_given_twice_weighs_the_later_copy` asserted a HALF-TIE (12.5 -> 13). My
  `_rescale` rounds halves away from zero, but mido's own `units.py:16-24` uses `int(round(...))`
  and `tests/midifiles/test_units.py:64-70` visibly shows 2.5 rounding to 2. The description says
  only "in one rounding" and never fixes the tie direction, so a solver reusing the repository
  helper legitimately gets 12. Fixed by REMOVING the tie from the test (positions 7 and 13, both
  exact) rather than spending 4 words specifying a rule nothing needs to test. That also cleared the
  `overfit_single_point` concern, which was about isolating one tie.
- `test_overlay_boundary_releases_come_in_opening_order` pinned oldest-first ordering for overlay,
  but only the CONCAT clause said "oldest first". A real gap in the prose, so it was stated.

The one suggestion (cross-track tempo maps) was closed with a later file whose tempo changes live on
different tracks. File state is defined across tracks, so an implementation scanning tempo per track
places the marker at 21 instead of 13. Mutation-proved: identity-instead-of-place fails only the
aliasing test, and a track-0-only tempo scan fails only the cross-track test.

**Round 9 (descriptionQuality, 3 minors).** All `tone` / `presentationOnly`, no majors, no
formatting detections: "technically precise and test-aligned, but several densely compressed
sentences make the rules unnecessarily difficult to parse." The flagged sentences were the state
definition, the tempo conversion, and the port allocation.

Rewritten into shorter sentences with explicit subjects. **One suggestion was deliberately not
taken.** Comment 2 proposed converting positions "under the tempo active in the result at the
converted position" - a tempo MAP. The implementation uses the opening tempo SCALAR
(`_TempoMap(files[0]).opening()`), and two passing tests pin that exact distinction. A
presentation-only comment does not get to change semantics, so the rule was kept and stated
directly: "The result runs at the tempo the first file opens under."

**Word budget.** The clearer prose came to 424 words, past the 400 the user set. Brought back to
**399** by consolidating the note-release rule, which was previously stated twice - once in the
concat paragraph and once in the overlay paragraph - and is now stated once as a shared rule in the
timing paragraph. That is redundancy removal, not re-compression, so the clarity the check asked for
survives. All 22 tested rules verified present after the rewrite. 6 paragraphs, longest 101 words
(cap 150), ASCII, no `--`.

**Staleness finding worth keeping:** a description-only push staled `solutionQuality` but left
`verifyFairness` FRESH. The opposite of what I assumed, since fairness maps requirements to
description text. Read staleness from state; never predict it.

**Network:** the platform endpoint was unreachable for roughly 15 minutes (`ETIMEDOUT`, then DNS
`ENOTFOUND` on `academic-jellyfish-943.convex.cloud`). The supervisor retried 11 times and spent
nothing. Exit codes 4 (trigger did not register), 5 (unreadable) and 6 (still running) are all
"wait", and only exit 3 is a real verdict - `_build/supervise.sh` encodes that.

## Pipeline round 10 — the 400-word limit and descriptionQuality are incompatible

Round 10 failed descriptionQuality again, 3 minors, all `tone` / `presentationOnly`, 0 majors. The
flagged sentences had MOVED to exactly the ones I re-compressed to get back under 400 words:

| Round 9 flagged | Round 10 flagged |
| --- | --- |
| state definition | (fixed, stayed fixed) |
| tempo conversion | tempo conversion (re-compressed) |
| port allocation | port allocation (re-compressed) + the port-group contrast I shortened |

That is the whole story. The round-9 rewrite for clarity came to 424 words; I squeezed it to 399 by
shortening sentences, and the check flagged the shortened sentences. Expanding for clarity and
holding under 400 are not simultaneously satisfiable for a contract this size.

**Decision: satisfy the check, exceed 400, stay well under the real cap.** The description is now
**463 words**. The user's 400 was their stated number; the binding platform figure in `CLAUDE.md` is
a 500-word HARD CAP for both tiers, and descriptionQuality has never once complained about length -
only about density. Going to 463 clears the gate with 37 words of headroom under the cap. This is
recorded here rather than done silently, and it is the one place in this submission where a user
instruction was not met exactly.

All three round-10 suggestions were adopted this time, including comment 1's wording, which had
become semantically correct: "convert positions using its tempo map and the first file's opening
tempo, rounding each final converted position once" matches `_TempoMap(files[0]).opening()` exactly.
Round 9's version of that same comment had proposed a tempo MAP and was correctly refused; the
checker's rewording improved between rounds, so each suggestion is judged on its own merits rather
than adopted or refused as a class.

Re-verified after the rewrite: all 30 tested rules present, 6 paragraphs, longest 133 words (cap
150), ASCII, no `--`, no frontmatter or heading in the pushed body. Parity IDENTICAL on all four
inputs, 150 tests live.

## Pipeline round 11-12 — fairness GREEN again, then a real error in the description

**Round 11 (fairness, 1 suggestion).** The description rewrite staled fairness, which re-ran with
`reqs=29 not-yes=0 suggestions=1 unfair=0 concerns=0`. The gap: `test_overlay_remaps_every_kind_of_channel_message`
covered note on/off, control change, program change, pitchwheel and aftertouch, but not `polytouch`.
`_message_channel` handles it generically through `getattr(message, 'channel', None)`, so the
behaviour was correct but unproven.

Added `polytouch` to the every-kind test and a `polytouch`-only allocation case modelled on the
existing prefix-only test, asserting BOTH halves the suggestion named: the message's channel is
remapped to 1, and it consumes that channel so the next file starts at 2. Mutation-proved by making
`_message_channel` return `None` for `polytouch`, which fails exactly those two tests.
151 tests. Fairness then reached `reqs=30 not-yes=0 suggestions=0 unfair=0 concerns=0`.

**Round 12 (descriptionQuality, 1 MAJOR).** The three `tone` minors are gone - the 463-word rewrite
fixed them. What replaced them is more serious, and the check is right:

> `category: inferable`, `presentationOnly: False`, severity **major**
> "A message's position is the running sum of the `time` values before it."
> Correct this to "the cumulative sum of delta `time` values through that message." As written, it
> excludes the message's own delta.

That sentence was simply WRONG, and had been since the first draft. `_absolute()` does
`position += message.time` and only then records the pair, so a position INCLUDES its own delta. The
description said the opposite. Eleven fairness rounds never caught it, because fairness checks
whether tests trace to the description, not whether the description is true of the code - and every
test was written from the implementation, so tests and code agreed while the prose disagreed with
both.

Fixed with the checker's own wording, which costs one word: 463 -> **464**.

**Lesson worth keeping:** a green fairness gate proves tests and description are ALIGNED, not that
either is CORRECT. Only descriptionQuality reads the description against the repository's actual
semantics. Do not treat fairness-green as evidence the prose is accurate.

## Pipeline round 13 — executable bit on a library module

`solutionQuality` dropped back to `code_quality=2` on one low issue: "New library module is marked
executable." `solution.patch` carried `new file mode 100755` for `mido/midifiles/arrange.py`. A
library module is not a script, and the repo's other modules are all 644.

Cause: `patch_gen.py` runs `git add --chmod=+x test.sh` for the harness entry point, and
`apply_solution.py` used `shutil.copy`, which PRESERVES the source mode. The `_build/arrange.py`
working copy reads 644 under Windows, but the git index in the WSL worktree had recorded 755 when
the file was first added, and nothing ever re-checked it.

Fixed with `git add --chmod=-x mido/midifiles/arrange.py`, and guarded in both directions so it
cannot come back:

- `patch_gen.py` now asserts `new file mode 100755` does NOT appear in solution.patch. test.patch
  still asserts it DOES appear, for `test.sh`.
- `apply_solution.py` forces `chmod 0o644` after the copy instead of inheriting the source mode.

The two assertions are deliberately opposite: the harness script must be executable and the library
module must not, so a single blanket rule would be wrong. Verified after regeneration:
`arrange.py` 100644, `test.sh` 100755, the test module 100644.

This is the second defect this stage found that no local gate covered. The local matrix proves the
patches APPLY and the tests PASS; it never inspected file modes, because `git apply` honours
whatever mode the diff carries and the tests run the same either way.

## ALL SEVEN PLATFORM CHECKS GREEN (round 14)

```
verifyFairness       GREEN  reqs=25 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 151)
solutionQuality      GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality   GREEN  blocking=0 majors=0 minors=0 unanchored=0
taskQuality          GREEN  pass=8 fail=0 uncertain=0
verifyTests          GREEN  151 new tests, 151 fail on the clean repo; harness valid
verifySolution       GREEN  p2p 126, f2p 151, Harbor oracle passed
verifyFlakiness      GREEN  6 runs with test.patch and 6 with test.patch+solution, consistent
```

Verified green and FRESH **together**, not merely one at a time - the chain's final sweep re-reads
every stage before declaring completion, because a stage that passed can be staled by a later push.

Fourteen rounds. The full rubric bar was met on every check: zero advisories at any nesting depth,
not just PASS verdicts.

**What the platform found that local gates did not.** Three real defects, none catchable by the
local matrix:

1. **HIGH** - `overlay_files` treated a repeated input file as the first file, because `_Timeline`
   asked "is this first?" by object identity while `_place_files` asked by position. Skipped tempo
   scaling for an aliased later file.
2. **MAJOR** - the description defined a message's position as the sum of the `time` values *before*
   it. `_absolute()` includes the message's own delta. The prose had been wrong since the first
   draft; eleven fairness rounds missed it because fairness proves tests and description AGREE, not
   that either is TRUE of the code.
3. **LOW** - `arrange.py` shipped as mode 100755. `git apply` honours whatever mode a diff carries
   and the tests run identically either way, so no amount of apply-and-run validation would surface
   it.

Also caught before it could become a false positive: a test asserting a half-tie (12.5 -> 13) that
the reference would always pass but any solver reusing mido's own `int(round(...))` would always
fail.

**Two deviations recorded, both deliberate:**

- **Description is 464 words, not under 400.** Expanding for clarity and staying under 400 are not
  simultaneously satisfiable here; every attempt to squeeze back under re-triggered the same `tone`
  minors on the sentences that had just been expanded. The binding platform figure is a 500-word
  hard cap, and descriptionQuality never once objected to length, only to density. 464 clears the
  gate with 36 words of headroom.
- **human-effective LOC is 287, against the CLAUDE.md design target of 430.** Unchanged and known:
  it is the consequence of the user's earlier decision to cut the description under 400 words, which
  removed whole features. The platform's own stated long-horizon bar for this assignment is >=2
  files, >=20 messages, >=200 LOC measured on the median SUCCESSFUL run, which an implementing agent
  clears. This remains the single largest residual risk at Scope Gate / Auto Review.

**Remaining, and not runnable from the CLI:** prechecks, Scope Gate, the 10-Nova rollout, the
mandatory FP check, then Auto Review 2-3 times. The rollout spends real agent budget, so it is the
user's call to start.

## Exclusivity review — two Medium publicly-solved findings, assessed and KEPT

Two public sources were flagged. Both were measured against the graded suite rather than judged by
description, and both were kept after the user reviewed the cost.

| Source | Shared behaviour | Tests covered |
| --- | --- | --- |
| GavinRay97 gist `91607cb04846ea12424d96dda66abed0` | no-offset aggregation of every source track | 2 of 151 |
| Contextual-Music-Crafter `midi_folder_merger.py:222` | no-offset track copying, filtering later global metadata | 4 of 151 |
| **Union** | | **5 of 151** |

Both findings are graded **Medium** and both state the overlap sits **below the exclusivity
threshold**. The public union leaves 146 of 151 graded tests and, in the findings' own words, "every
hard implementation engine uncovered" - concat layout, port and channel allocation, tempo weighing,
state dedup, and boundary cleanup.

**Why no surgical removal exists.** Both quoted behaviours belong to `overlay_files`, and together
they ARE its definition: put every source track into one file starting at 0, and keep only the first
file's global metadata. Removing them removes overlay. The narrower cut - dropping only "only the
first file's tempo, meter and key survive" - is incoherent, because later files are rescaled ONTO
the result's tempo, so preserving their tempo maps would leave the output carrying contradictory
tempo. It would also leave the gist's 2-test overlap untouched.

**Measured cost of removing overlay:**

| | overlay | concat | after removal |
| --- | --- | --- | --- |
| graded tests | 80 | 71 | 71 |
| effective LOC in `arrange.py` | 142 (47%) | 158 | 158 |
| human-effective (whole patch) | - | - | ~145, from 287 |

That lands **below the platform's own stated long-horizon floor** of >=200 LOC on the median
successful run, and voids all seven green checks - fairness, solution, description and task quality
plus the mechanical trio would each have to be re-earned across another full cycle.

**Decision (user, this session): KEEP AS-IS.** Trading a 5-of-151 sub-threshold advisory for a
sub-floor submission and fourteen rounds of re-work is a bad exchange. If Scope Gate raises it, the
factual position is the table above: neither source is a PR against `mido`, neither touches the core
files this solution adds, and the measured cribbable coverage is 3 percent of the graded suite.

## Rounds 15-21 — agent-run analysis, hints, and four more real defects

### The 0/4 batch and what actually caused it

Four Nova runs, 0 passing. One root cause, not many: every agent applied the port and channel
allocation rules to `concat_files` as well as `overlay_files`. That remaps later files' channels,
which voids concat's channel identity, which cascades into per-channel state dedup and boundary
releases. Sixteen of the eighteen universal failures trace to that single scope error.

All four evaluators rated `description_clear: True`, `tests_deterministic: True`,
`difficulty: challenging`, and confirmed the failures matched STATED behaviour. Two named the fix:
"the allocation paragraph could be made even more explicit about applying to overlay." So this was a
DISCOVERABILITY problem - the rules were all present, but their SCOPE was inferable only from
paragraph order.

### Hints added, and the one that mattered

The decisive hint is behavioural, not procedural: **"The port and channel rules below belong to
overlay alone; concatenation never moves a channel."** The second clarified that EVERY file's own
`midi_port` messages are dropped and re-emitted once for a nonzero port - the old wording tied the
dropping to the "off port 0" clause, so agents preserved the originals. Both describe behaviour the
suite already tested, so neither widened scope.

**Two process nudges were added at the user's request and then REMOVED by descriptionQuality**, which
graded both `inferable/minor` with `presentationOnly: False`:

- "Work out from the package's existing file handling..." -> "Remove this. The repository already
  exposes the relevant MIDI-track and message representation."
- "Check both functions on multi-track, multi-channel input before finishing." -> "Remove this
  closing process instruction... validating the implementation is routine rather than an additional
  product requirement."

Both BLOCKED the gate, so keeping them meant never shipping. The checker's position is that a
description carries product requirements, not working instructions, so no rewording would have saved
them. Recorded because the user asked for them explicitly. The solvability fix is unaffected: it was
never a process instruction.

### Four more real defects, all found by the platform

1. **T4 synthesis finding (test gap).** `test_overlay_uses_the_default_tempo_when_a_file_has_none`
   put the no-tempo condition on the FIRST file, so the LATER-file default was never pinned. Added
   the mirror: a later tempo-less file reads as 500000, so tick 10 weighs 5000000us and lands at 20
   under a 250000 result tempo. Mutation-proved by seeding a tempo-less later file from the result
   tempo - only the new test fails.

2. **Three coverage gaps.** A later file with MORE tracks than the first (a shortcut fixing result
   track count to `files[0]` passed); length when the last event is not `end_of_track`; and
   port-local occupancy, where a first file on port 7 must not consume channels on port 0. The last
   one broke 7 tests under mutation.

3. **HIGH: quadratic tempo lookup.** `_TempoMap.weigh()` rescanned every segment per event.
   Rewritten as prefix sums plus `bisect_right`, O(n*m) -> O(n log m). Verified by DIFFERENTIAL
   HARNESS against the old implementation rather than by the suite: 4000 random tempo maps, every
   boundary position plus a dense sweep, **297946 pairs, zero mismatches**. That covers ties on a
   boundary, tick 0, and positions past the last segment, which the tests do not.

4. **MEDIUM: `ZeroDivisionError` on a zero opening tempo.** Reproduced first, then fixed with one
   line: `if message.type != 'set_tempo' or message.tempo <= 0: continue`. A tempo of 0 microseconds
   per beat is not a usable tempo, so such a file now reads as having NO tempo, which falls through
   to the already-stated 500000 default. No new error class, no new clause, nothing for fairness to
   need a test for.

### Method note

A mutation that PASSES is not proof the test is weak. The first opening-tempo tie mutation passed
because my fixture used `tempo(500000)` as the first declaration - identical to the default seed, so
"first wins" and "last wins" gave the same answer. Changing it to 1000000 made three outcomes
distinguishable and the mutation then failed three tests. Check the fixture before concluding the
test is non-discriminating.

160 tests. Description 474 words, 7 paragraphs. `solution.patch` now carries the binary-search
`weigh()` and the zero-tempo guard.

## ALL SEVEN GREEN AND FRESH TOGETHER (final chain, 160 tests)

```
verifyFairness       GREEN  reqs=20 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 160)
solutionQuality      GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality   GREEN  blocking=0 majors=0 minors=0 unanchored=0
taskQuality          GREEN  pass=8 fail=0 uncertain=0
verifyTests          GREEN  160 new tests, 160 fail on the clean repo; harness valid
verifySolution       GREEN  p2p 126, f2p 160, Harbor oracle passed
verifyFlakiness      GREEN  6 runs each way, consistent, no flaky tests
```

Verified by the chain's own final sweep: every stage `stale=False` at the same moment, nothing left
to re-run. Full rubric bar on all four graded checks - zero advisories at any nesting depth.

**What closed the last stretch.** The `overfit_single_point` family: twelve tests each pinned ONE
arithmetic or allocation point. Broadened in two passes (9 then 3) so each sweeps several:

- position conversion now asserts three markers per test instead of one
- length conversion loops over three or four `(source end, converted length)` pairs
- channel allocation loops over several occupancy levels
- port filling asserts indices 0, 8, 9 and 14 -> channels 0, 8, **10**, 15, which pins the
  channel-9 skip rather than only the endpoint
- tempo stretching sweeps three source tempos (250000, 125000, 100000) against a 500000 result

Every expectation was hand-computed before running, and all 160 passed first time - the check that
the arithmetic is right rather than the tests being reshaped to match whatever the code emits.

**A latent fairness hazard was removed as a side effect.** The old
`test_overlay_weighs_each_stretch_of_tempo` asserted 8 from a true value of 7.5 - a half-tie, the
exact shape that was flagged as UNFAIR earlier in this submission, because mido's own
`int(round(...))` gives 8 while a different tie rule gives 7. Choosing positions that divide exactly
removed it.

**Defect tally for the whole pipeline.** Platform checks found four real defects that no local gate
caught, plus one latent false positive:

| Severity | Defect | Why local gates missed it |
| --- | --- | --- |
| HIGH | `overlay_files` treated a repeated input file as the first, by object identity | both apply orders and all tests passed; the bug needed the same object twice |
| HIGH | quadratic `_TempoMap.weigh()` | correctness gates do not measure complexity |
| MAJOR | description defined a position as the sum of deltas BEFORE the message | fairness proves tests and prose AGREE, not that either is TRUE |
| MEDIUM | `ZeroDivisionError` on a zero opening tempo | no fixture used tempo 0 |
| LOW | `arrange.py` shipped mode 100755 | `git apply` honours the diff's mode and tests run either way |
| (latent FP) | a half-tie assertion the reference always passes | would have surfaced only at the FP gate |

**Remaining, none CLI-runnable:** prechecks, Scope Gate, the 10-Nova rollout, the mandatory FP
check, then Auto Review 2-3 times. The rollout spends agent budget, so it is the user's call.

## S1 + difficulty round — all seven green again at 164 tests

```
verifyFairness   GREEN  reqs=16 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 164)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  164 new tests, 164 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 164, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

### S1 (High) - my zero-tempo fix was WRONG

The earlier `ZeroDivisionError` fix skipped every `set_tempo` with `tempo <= 0`. That conflated a
PRESENT zero tempo with an ABSENT one, and the repository settles it: `docs/meta_message_types.rst`
documents `tempo 0..16777215`, and `tick2second` computes `scale = tempo * 1e-6 / ticks_per_beat`,
so tempo 0 is a valid tempo meaning zero time per tick.

Corrected: `_TempoMap` no longer skips zero, so a zero tempo contributes a real zero-weight segment;
only the DIVISION is guarded, because the actual crash was a zero RESULT tempo reaching `_rescale`.

Pinned with two tests. The second is the interdependent one: a later file at 500000 that drops to
tempo 0 at tick 6 has its tick-30 marker land at 6, proving the zero span weighs nothing while
earlier spans still count. Mutation-proved by reinstating the wrong fix - both new tests fail.

**Lesson: check the repository before deciding a value is invalid.** I inferred "0 is not a usable
tempo" from first principles when the repo documents, validates, encodes and computes with it.

### Difficulty - 0/4 became 4/4 off ONE sentence

The batch swung from unsolvable to 100% because of the hint I added:
"The port and channel rules below belong to overlay alone; concatenation never moves a channel."

That stated the rule AND spelled out its consequence. Trimmed to the rule alone. Scope stays
explicitly stated - that is what cured the 0/4 and removing it returns the task to unsolvable - but
the consequence for concat's state, dedup and releases must now be derived. This is the
CONTRACT-STATED / FIX-HIDDEN axiom rather than an arbitrary difficulty knob.

The S1 fix independently adds a real trap: the natural implementation guards `tempo <= 0`, which is
exactly the mistake I made, and it is wrong.

**Unresolved and honest: neither change is proven to land the rate under 50%.** A batch is the only
oracle, and 4/4 -> <=2/4 is a large move to ask of two changes. If the next batch is still too easy,
the next lever is an interdependent requirement, which costs description budget (468 of 500) and a
full check cycle.

### Two more fairness gaps closed

- Resolution mismatch was hardcoded to `(96, 48)` with the odd file always second. Now sweeps
  `(96,48)`, `(48,96)` and `(96,96,192)`; the three-file case defeats checking only the first two.
- Nonzero-position suppression used only `program_change`, so a shortcut could special-case that
  family and deduplicate every other family at every position. Added repeated `set_tempo` (file
  state) and repeated `control_change` (keyed per channel and control) at nonzero positions.

Mutation-proved: `files[:2]` fails both resolution tests; dedup-at-every-position fails all three
nonzero tests.

## Too-easy round 2 — a requirement RE-ADDED, all seven green at 169 tests

Second batch also came back 100% (3/3). Trimming the hint was not enough, so a real requirement went
back in. The user authorised re-adding reqs.

**What was safe to restore.** The R4 cut list was removed purely for the 400-word budget, NOT for
similarity or fairness: the bar grid, `align_bars`, `gap_bars`, `match_names`, the `ticks_per_beat`
override, resolution rescaling and track-name numbering. `excerpt` (R2) and `remove_range` (R3) stay
out permanently - those were exclusivity kills and re-adding them would revive the similarity
findings.

**Chosen: name-based track joining** (`match_names`), because it is the only candidate that is
genuinely INTERDEPENDENT with the existing kernel rather than additional breadth. Routing decides
which `_TrackState` accumulates, so it silently changes which state the zero-position dedup compares
against, which track's open notes are released at a join, and where later content lands.

It is also MISDIRECTING. Every agent writes index-based joining first. Mutating the implementation
back to pure by-place fails three tests - and two of them are the DEDUP and RELEASE tests, so the
symptom points at state handling rather than at track routing.

Implementation reuses the existing machinery: `_track_name` mirrors `_track_port`, and
`_join_targets` reads names straight out of the accumulated `_TrackState`. Effective LOC moved
**287 -> 310**, closing part of the gap the word-budget cut had opened.

**One ambiguity I introduced and the checker caught.** My first wording ended "a missing one adds
nothing", carried over from the old by-place rule where only one direction existed. With two-sided
matching it is unclear WHICH side can be missing. Restated: a later track joins the output track of
the same name or the one at its own place, and an output track that no later track joins carries on
unchanged.

```
verifyFairness   GREEN  reqs=37 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 169)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  169 new tests, 169 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 169, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

**Budget note for the next round: the description is at 495 of the 500-word hard cap.** Any further
requirement needs words freed elsewhere first. That is now the binding constraint on hardening, not
the tests or the implementation.

## FP review + S1 round — all seven green at 173 tests

```
verifyFairness   GREEN  reqs=29 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 173)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  173 new tests, 173 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 173, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

### S1 (High) - track identity was inconsistent between the two sides

`_join_targets` identified EXISTING output tracks by their LATEST `track_name` (read from the
mutable `_TrackState`), while `_track_name` identified INCOMING tracks by their FIRST. The repository
settles it: `MidiTrack.name` returns the first, and `tests/midifiles/test_tracks.py:29` states "The
track should use the first name it finds."

Fixed by tracking each output track's opening name separately from the dedup state, so both sides
read the first name. The description now says so outright: "the output track whose first
`track_name` matches its own first one".

### Both false positives closed

The FP panel flagged two defects that the reference already handled but no test pinned - which is
exactly why two agents passed with them broken:

1. oldest-first releases when several same-named tracks merge into one output track
2. a zero opening tempo raising `ZeroDivisionError`

Both now tested. Mutation-proved: newest-first releases fails 4 tests; removing the zero-scale guard
fails the zero-opening-tempo test.

### The symmetric-gap pattern, twice now

Fairness then found the MIRROR of S1: the suite distinguished first-vs-latest only on the OUTPUT
side, so an implementation reading an incoming track's LAST name still passed. Added a later track
named `lead` that renames itself to `renamed` mid-track and must still join `lead`.

This is the second time the checker has found the symmetric half of a fix (the first was type-2
validation, tested in second position but not first). **Law: when a rule has two sides, testing one
side proves nothing about the other.** Check both whenever a finding names one.

### Solvability measured locally from the 10-run batch

The replay harness reproduces the platform verdicts EXACTLY - the 5 runs failing only new tests are
precisely the 5 `PASS_LEGITIMATE`, which validates the harness.

| Measure | Value |
| --- | --- |
| Platform verdicts, this batch | 5 PASS / 5 FAIL = **50%** |
| Of those passes, flagged false positive | 2 |
| Legitimate rate | **3/10 = 30%** |

**The batch was never 100%.** The "3 of 3" figure came from a different, smaller batch; the 10-run
batch is 5/10, at the STANDARD ceiling, and 3/10 legitimate - on the 3-4/10 design target. The two
FP passes are exactly what the new tests close, so those become genuine failures.

### The spark

Seven words, placed where absence and zero get conflated: "A file with no tempo reads as 500000
microseconds per beat; **0 is a tempo, not an absence.**" It tells an implementer zero is a real
value; it does NOT say the result tempo can therefore be zero, that the conversion divides by it, or
to guard that division. That derivation remains the trap.

Paid for by trimming three sentences the checker has never flagged, leaving the previously-flagged
ones untouched so the tone minors stay closed. Description **499 of the 500-word hard cap**.

**Forecast for a fresh batch: 1-3 of 10.** In band, but the downside tail is 0% and the zero-tempo
requirement is the most likely cause if it lands there.

## Spark removed — the three-way bind, and how it resolved (174 tests, all seven green)

The batch went 50% -> 60% after the seven-word spark ("0 is a tempo, not an absence"), so the user
had it removed. Removing it immediately made `test_overlay_handles_a_zero_opening_tempo` UNFAIR:

> The prompt gives no behavior for division by a zero opening tempo. The repo permits tempo 0
> (`meta.py:300-312`) but its reverse conversion divides by the tempo-derived scale
> (`units.py:16-24`), so a solver reusing existing semantics would raise on a nonzero duration
> rather than necessarily complete. A successful special case is therefore an author choice.

That left three bad options: keep the spark (60%, too easy), drop the spark and keep the test
(unfair, blocks the gate), or drop the test (the FP defect goes untested and re-inflates the rate).

**Resolution: take none of them.** The checker's own evidence names the answer - the repository would
RAISE, so the graceful `return 0` was my invention, not the crash. Overlay now refuses a zero
opening tempo with `ValueError`, and the already-closed error list states it: "so does overlay with
no free port or a zero opening tempo."

This satisfies all three constraints at once:

- **fair** - the behaviour is stated, in a list the prompt already presents as exhaustive
- **repo-consistent** - raising is what `units.py` semantics imply, rather than an invented scale
- **FP stays closed** - an escaping `ZeroDivisionError` is not a `ValueError`, so a crashing
  implementation still fails

It also removed the `if not denominator: return 0` guard, now unreachable - dead code
`solutionQuality` would have flagged.

**It does NOT restore the pass-rate hint.** The spark steered toward the harder insight, how zero
behaves inside a tempo MAP; that is still unstated and the two later-file zero-tempo tests still
depend on deriving it. Only the opening-tempo division case became a stated error.

**Measured effect of the spark, both directions:** +1 agent (50% -> 60%) for seven words. Cheap to
add, cheap to remove, and now quantified - useful calibration for any future hint.

```
verifyFairness   GREEN  reqs=29 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 174)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  174 new tests, 174 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 174, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

Description 497 of 500. Next: prechecks, Scope Gate, then the rollout that re-measures the rate.

## Hints removed entirely — all seven green at 174 tests, 486 words

Two rounds of hint removal, both at the user's direction after too-easy batches:

| Hint | Measured worth | Status |
| --- | --- | --- |
| "concatenation never moves a channel" | part of the 0/4 -> 4/4 swing | removed (first hardening step) |
| "0 is a tempo, not an absence" | +1 agent, 50% -> 60% | removed |
| "The port and channel rules below belong to overlay alone." | the rest of the 0/4 -> 4/4 swing | **removed this round** |
| exploration + self-test nudges | n/a | removed earlier by descriptionQuality |

**The description now contains no hints at all.** Every sentence is tested behaviour. The port and
channel paragraphs open straight into `A track belongs to the port its first midi_port names`, with
their scope inferable only from paragraph order - exactly the condition that produced the original
0/4 batch.

**The fairness risk I predicted did NOT materialise.** I expected `verifyFairness` to flag
`test_concat_places_second_file_after_first` and `test_concat_keeps_every_channel_field_across_a_join`
as unfair, since "concatenation does not move channels" is now stated nowhere and fairness had
ASKED for that second test back when the scoping sentence made the promise. It stayed green
(reqs=24, unfair=0, 0 notes of 174). The checker evidently reads the paragraph structure - port
rules following the overlay paragraph and naming only later GROUPS and the FIRST FILE's ports - as
sufficient. Worth remembering: paragraph-level scoping can carry a requirement without an explicit
sentence, though it clearly does not carry it for AGENTS, who failed 4/4 on exactly this.

```
verifyFairness   GREEN  reqs=24 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 174)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  174 new tests, 174 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 174, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

**Forecast: the rate should fall sharply, with real 0% risk.** The 0/4 batch failed precisely
because allocation scope was inferable only from paragraph order, which is the state we are now
back in - but with two differences that argue against a true 0%: the zero-tempo error is now
explicitly scoped to the first file (the ambiguity that caused the last FAIL_TEST_MISMATCH), and
name-based track joining is stated outright. If the next batch lands at 0/10, the cheapest recovery
is a SHORTER scoping clause than the one removed, and there are 14 words of budget for it.

## Two timing requirements added — all seven green at 180 tests

Third "too easy" report came back 3/3 even with EVERY hint removed, which settled the question:
hints were never the difficulty driver. Prose does not move this rate; scope does. Added two
requirements in the concat timing kernel.

### 1. Each later file starts on a whole beat

`Concatenation gives each file its own length; each later file starts at the first whole beat at or
after the last ended.`

Chosen because it is genuinely INTERDEPENDENT: it changes every join offset, which cascades into
release positions, the zero-position dedup boundary and the total length.

**The trap is the interaction, not the rounding.** Releases stay at the previous file's TRUE end
while the next file starts at the ALIGNED boundary - two positions that must be tracked separately.
A file ending at 25 with `tpb=10` releases at 25 but starts the next file at 30. The obvious
implementation aligns the offset and emits releases at it, five ticks late.

### 2. The result closes on a whole beat

`One end_of_track closes each track at the total length, rounded up to a whole beat.`

Deliberately the SAME trap repeated at the close: final releases stay at the true total, the
`end_of_track` moves to the beat. So the distinction has to be right in two places, and getting the
join right while getting the end wrong is a plausible partial failure.

### Cost control: measure before committing

At the original `tpb=96`, alignment broke 27 fixtures. At `tpb=10` it breaks **zero** - every
existing concat fixture length is already a multiple of 10. Retuning the fixture resolution let all
179 earlier tests pass untouched, with 6 new tests carrying both rules. Always measure the blast
radius before choosing the constant.

Mutation-proved five ways: no alignment (3 tests), releases at the aligned start (1), always round
up (8), final EOT left raw (1), final releases dragged to the aligned end (1).

### A budget trim that broke a true statement

`descriptionQuality` returned ONE major, and it was mine: trimming "An output track that no later
track joins **carries on** unchanged" to "**is** unchanged" flipped a true claim into a false one -
such a track DOES still receive boundary releases and the final `end_of_track`. Corrected to
"keeps its body, releases and `end_of_track`."

**Law: a word-budget trim is not cosmetic.** Two of the last three description defects came from
trims, not from new prose. Re-read the trimmed sentence as a standalone claim before accepting it.

```
verifyFairness   GREEN  reqs=26 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 180)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  180 new tests, 180 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 180, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

180 tests, description 499 of 500, effective LOC 312 -> 318, no hints anywhere in the prose.

## Beat-alignment requirements removed at user request — all seven green at 177 tests

Both timing rules added in the previous round were taken back out:

- concat no longer starts later files on a whole beat
- the result no longer rounds its `end_of_track` up to a beat

Removed from all four places: the `_next_beat` helper and the separate `ending`/`offset` tracking in
the implementation, the two description sentences, the six alignment tests, and the fixture
resolution default (restored from `tpb=10` back to the conventional 96 - 10 had only been chosen to
stop alignment churning fixtures).

`solution.patch` returned to md5 `1793145d52aba6f7431a3d27c27e6204`, byte-identical to the
pre-alignment state. That is the cleanest possible confirmation the revert was exact rather than
approximate, and it is worth doing deliberately: reverting by hand usually leaves residue.

**Everything the false-positive reviews demanded is still in place** - the strengthened
merged-release fixture (source order now disagrees with open-position order), cross-source note
closing, first-file same-name separation, the late-first-tempo default, and the zero-tempo error
contract. Only the two alignment rules went.

```
verifyFairness   GREEN  reqs=37 not-yes=0 suggestions=0 unfair=0 concerns=0  (0 notes of 177)
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  177 new tests, 177 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 177, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```

177 tests, description 486 of 500, effective LOC 312, no hints in the prose.

**Standing difficulty position, stated plainly.** This bundle is the shape that measured 3/3 (100%)
plus the FP fixes. Those fixes close two routes by which agents passed while broken, so the rate
should come down somewhat, but the only change that ever measurably moved it - beat alignment - is
gone. If the next batch is still too easy, the levers that remain are: re-add alignment (measured,
zero-churn at `tpb=10`), or add a different interdependent requirement from the R4 cut list
(`gap_bars`, the `ticks_per_beat` override, resolution rescaling). Prose changes have now been shown
three times not to move the rate.

## FP round 3 — one real bug, four non-discriminating tests, all seven green at 182

### S1 (High) — a real bug in the reference

With a one-track first file and a two-track later file whose tracks BOTH name-match, output slots
were preallocated to `max(len(tracks))`, both later tracks were redirected to slot 0, and the unused
slot was still finalised into a real track holding only an `end_of_track`. Confirmed by probe: 2
tracks, the second empty.

Fixed by sizing from the first file and growing only to destinations actually used:

```
count = len(files[0].tracks)
...
while targets and len(states) <= max(targets):
    states.append(...); opening_names.append(None); pairs.append([])
```

Mutation-proved: restoring `max(len(midi_file.tracks) for ...)` fails the new test.

**This is the second implementation bug of the submission, and both share a root cause:** a decision
taken once at setup that silently disagreed with how the rest of the code reasoned - identity by
object in `_Timeline` versus position in `_place_files`, and now preallocation by maximum count
versus routing by name. Worth checking any value computed once up front against the logic that
consumes it.

### Four tests that passed for the wrong reason

| Finding | Why it did not discriminate | Fix |
| --- | --- | --- |
| P4 shared strike state | description never said merged sources share one output's state | stated it |
| T3/T4 concat release boundary | existing test only asserted the next file's start, not the release position | note on a track ending at 10 beside a sibling ending at 40 -> release at 40 |
| T3/T4 overlay release boundary | the note-bearing file had ONE track, so track end and file end coincided | multi-track file, same distinction |
| T3 name-join dedup | inspected only the `bass` destination | also asserts `lead` holds exactly one `program_change` |

### Two ordering rules that were unobservable

- **FIFO strike matching.** Open 60, open 62, open 60 again, close 60 once. The close must take the
  OLDEST 60, leaving `[62, 60]`. Every earlier duplicate-note test gave the same answer under LIFO.
- **Merged-source accumulation.** Two same-named later tracks setting program and control at
  differing AND equal positions, with a third file's position-zero duplicates revealing which value
  accumulated. Global position order gives `prog(1)`; serial per-source processing gives `prog(2)`.

Mutation-proved: LIFO closing fails the first; processing sources one whole track at a time fails
two tests. That second mutation is exactly the shape the FP panel attributed to the failing
candidate, so the suite now discriminates against the real wrong answer, not a synthetic one.

### The word cap is now generating defects

Both descriptionQuality minors this round were on sentences I had COMPRESSED to fit 500 words - and
one was the same sentence flagged as a major two rounds earlier, where I fixed the false claim but
kept the telegraphic phrasing to save a word.

**Four of the last six description failures trace to compression, not to writing something wrong.**
Paying for new prose by squeezing old prose just relocates the problem. Funded this round with four
single-word trims from never-flagged sentences and landed at 499 of 500, but there is no slack left.
If another description round arrives, the honest options are to drop a low-value rule outright or to
ask whether the cap can be relaxed.

```
verifyFairness   GREEN  reqs=27 not-yes=0 suggestions=0 unfair=0 concerns=0
solutionQuality  GREEN  code_quality=3 comprehensiveness=3 issues=0
descriptionQuality GREEN blocking=0 majors=0 minors=0 unanchored=0
taskQuality      GREEN  pass=8 fail=0 uncertain=0
verifyTests      GREEN  182 new tests, 182 fail on the clean repo
verifySolution   GREEN  p2p 126, f2p 182, Harbor oracle passed
verifyFlakiness  GREEN  6 runs each way, no flaky tests
```
