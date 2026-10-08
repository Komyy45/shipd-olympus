Mode: STANDARD (user explicitly selected "STANDARD" at intake, 2026-09-25). Tier: Olympus. Repo: user deferred ("You pick").

# ml-collections-override-replay

Repo: https://github.com/google/ml_collections (Apache-2.0, single licence, 1037 stars, last commit 2026-07-07)
BASE_COMMIT: 94ec440d6e2f1469eb5cb3e62ed522d658a88f13

## Pick log (Step 0)

Standing preference applied: brand-new repo never used in this workspace. Used set rebuilt from the
filesystem (Aprroved/, problems/, rejected/, _shelved/, Samir_T*/, Hagora/, Olympus/, Task*/problems,
Task*/worktrees) at pick time; `ml_collections` appears nowhere, and `grep -ri ml_collections
Instructions/` is empty.

Discovery: GitHub keyword sweep (Python/Go/TS, ~150 domain keywords) plus star-band sweeps
(500-2000 stars, pushed after 2025-10, Go/TS/JS/Python). Candidates examined and why they died:

| candidate | verdict |
| --- | --- |
| sciunto-org/python-bibtexparser | mined by other authors (AI PR flood incl. closed "non-lossy round-trip contract" diff) |
| r1chardj0n3s/parse | mined (dozens of AI bug PRs) |
| google/badwolf | R1 recency: last default-branch commit 2025-05 |
| gobuffalo/plush | Gate 5: live VM/compiler firehose (Aug-Sep 2026) |
| tywalch/electrodb | connected suite needs DynamoDB (service harness) |
| huandu/go-sqlbuilder | only real gap (#187 one-to-many shaping) declined by maintainer |
| anishathalye/porcupine | open PR #46 adds consistency models (exclusivity) |
| erikbrinkman/d3-dag | ordering-preference feature LOC-short; graph-drawing features have ELK/graphviz siblings |
| tidwall/btree | split/join = perf-only (Gate 1) |
| peterbourgon/ff, olebedev/when, graphite-project/whisper | recency |
| psd-tools, python-constraint | Cython build step |
| pydot, uncertainties, inflect | licence label NOASSERTION/none |
| nerevu/riko | live rewrite, >15k lines |

Ranking of survivors: google/ml_collections (croniter-class speed, 2 deps, own model spanning
config_dict + config_path + config_flags, open user request #19) > d3-dag > go-sqlbuilder.

Speed filter: `screen_repo.py` -> 5,030 source lines, 2 direct deps, no build, no services,
verdict "croniter class". Base suite (Windows venv) 388 passed / 1 skipped in ~1s; the one Windows
failure (`testFlagfile`) is a shlex backslash artefact, to be confirmed green on Linux.

Exclusivity (canonical org google/ml_collections): PR/issue searches for overrides, command line,
flagfile, argv, reproduce, serialize, yaml, reference, diff -> no implementation of the capability.
Branches enumerated: github-actions-build, mohitreddy1996-patch-1, test_783326975 are one-commit
unrelated changes. Closest items are user requests #19 (save/re-run a config used with overrides)
and #20 (flagfile), both open, no maintainer decline.

## Why this is not a duplicate

Closest in-house work: `Task106/problems/jsonpickle-reference-streams` (reference-preserving
serialization). This task does not serialize anything: it computes the command-line overrides that the
repo's own flag parser turns back into a target config, deciding per field whether an override is
needed given the reference graph (aliases, one-way and computed references) and choosing each value's
text by the parser that field is parsed with. Approved-corpus neighbours (petl incremental refresh,
agate histories) are unrelated domains.

## Assumptions / decisions log

- STANDARD mode: design target 3-4/10, >=2 interdependent + misdirecting traps.
- meta.md word budget: skill table says <=200; CLAUDE.md (higher precedence) states Olympus <=200 is
  the recommendation and 500 words the hard cap. Fairness requires pinning the override grammar and the
  minimality rules, so the description may exceed 200 words; it will stay well under 500.

- Scope pivots at design time (both logged in DESIGN.md Phase 3): reference-preserving serialization
  dropped (same class as Task106 jsonpickle-reference-streams); "required placeholders settable on the
  command line" dropped because `ConfigDict.lock()` raising on unset required fields is asserted by the
  repo's own tests (PR #72), so changing it would contradict maintainer design.
- Base-mode exclusion: `ml_collections/config_dict/examples/examples_test.py`. Both examples_test
  modules define the same absl flags at import, so pytest cannot collect both in one session
  (`--import-mode=importlib` does not help, measured). The repo's own CI ignores the same file.

## Local validation (R0, 2026-09-25)

- Solution: 3 files (`config_flags/overrides.py` new, `config_flags/config_flags.py`,
  `config_flags/__init__.py`), 468 raw / 334 human-effective (hook), padding-floor 209.
- Tests: 49 in `config_flags/tests/override_replay_7ff814_test.py` + file-flag fixture
  `replay_7ff814_config.py`; test.sh mode 100755.
- Linux matrix (WSL Ubuntu, Python 3.12, pinned absl-py 2.3.1 / PyYAML 6.0.2 / pytest 8.4.2, run as a
  non-root user with the network namespace removed via `unshare -rn`):
  base w/o solution 390 cases, 0 failed (1 skipped); new w/o solution 49/49 fail (AttributeError, one
  per test, not a collection error); base with solution 390/0; new with solution 49/49 pass; reverse
  order same; both patches reverse-apply to a clean tree (0 dirty files).
- Flakiness: base and new each run 5x, one distinct JUnit signature per mode.
- Harness drills: syntax error in the solution -> JUnit written, 1 error case, exit 2; directory as
  `--output_path` -> exit 4.
- Mutation probes (all on the reference, reverted after): config-order-only (8 tests fail), repr for
  every value (10), base from `flag.default` (5), static diff without simulation (12), `str()` of nested
  configs (1), followers after all other fields (1), added nested keys only at top level (1), subset
  keys recursed in NEVER mode (1), flag mode ignored (1), flag name ignored (2), no final check (2),
  registered types walked as plain dataclasses (2). Equivalent mutants: dropping shared-node dedup and
  dropping parse-back verification (simulation and the final check cover both); `repr` for bools
  (absl accepts `True`/`False`).
- leak_scan: clean. pyink run on the new files; the added config_flags.py hunks formatted to pyink
  (base config_flags.py itself is not pyink-clean, so the rest of the file is left alone).
- Docker: image built once from a base-commit export in 13s and imports every dependency, but Docker
  Desktop on this machine repeatedly shut itself down (C: has ~2.6 GB free), so the in-container
  offline non-root matrix could not be completed. PENDING: re-run
  `docker build` + the 4-cell matrix with `--network none --user 1000:1000` before pushing.

## Open risks

1. LOC: 334 human-effective clears the 250 sprint floor but is under the 450 design target.
2. meta.md is 440 words (under the 500 hard cap, over the 200 recommendation) because fairness needs
   the visit order, minimality, structure and error rules stated.
3. Predicted pass rate 30-40% (STANDARD band); needs the 10-Nova batch to confirm.

## Pipeline rounds (challenge kh7ad6g2rm63jneg6znxkjkgjs8ews4b)

### P1 (2026-09-25) verifyFairness FAIL

- State before: all seven checks stale; their findings (PlanAssembly / MaxHomopolymer / enzymes) were
  left over from content the challenge held before, not this bundle. Parity OK at start (the platform
  held this bundle). Band: unmeasured (no rollout on this version).
- verifyFairness said: 1 unfair test, 3 coverage suggestions, 3 partial requirements (27 reqs).
  - Unfair: `testDifferentKindsOfConfigFail` pinned `ValueError` for ConfigDict/dataclass mixes that
    the prompt stated only as a precondition; the repo uses both TypeError and ValueError for wrong
    config kinds. Fix (OFFICIAL-RUBRIC T5): the description now states the kind rule and lists "target
    is not the same kind of config as base" among the ValueError cases. Test kept unchanged.
  - [single_point] depth-first list/mapping order with several changed siblings -> added
    `testSiblingsKeepListOrderDepthFirst` and `testMappingEntriesKeepInsertionOrder` (non-sorted
    insertion order, nested dataclass entries). Mutation-proven: reversed list walk and sorted mapping
    keys each fail exactly one of them.
  - [not_discriminating] whole replacement of a mismatched mapping that has a registered parser ->
    added `testMappingWithARegisteredParserIsReplacedWhole` (`_Labels` dict subclass registered with
    `register_flag_parser_for_type`, key added and all keys removed).
  - [untested] target-only keys under ALWAYS -> added `testAlwaysModeAddsFieldsOneByOne`.
- No rollout exists, so nothing to re-price by replay; local Linux matrix + 5x flakiness re-run green
  with 53 tests; leak_scan clean; solution unchanged.
- Pushed test.patch + description (push_description.py, verified). Parity OK.
- md5: test.patch e5343d7d, solution.patch 9d53dcf6, Dockerfile 47d3de45, meta.md (platform body)
  e29fab2d; local meta.md 91355e21 (with heading), 462 words.

### P2 (2026-09-25) verifyFairness FAIL

- State before: all seven stale after the P1 push; only verifyFairness ran (chain stopped there).
  solutionQuality / taskQuality findings shown by state.py are still the leftover PlanAssembly
  payloads, not this bundle. Band: unmeasured.
- verifyFairness said: 0 unfair, 22 reqs with 4 partial, 4 coverage suggestions, 1 concern.
  Per TESTS.md (assertion strength) and FALSE_POSITIVES.md (single-point discriminators), each gap got
  its own test:
  - [not_discriminating] exact dataclass class -> `testAnotherDataclassFails` (`_Schedule` vs
    `_OtherSchedule`, same field names and defaults, so only a class check can reject it).
  - [single_point] explicit NEVER -> `testExplicitNeverModeMatchesTheDefault` (added top-level key
    raises; an added nested key is replaced whole with the nested config, as under the default).
  - [single_point] + concern `overfit_single_point` on `testOverridesUseTheGivenName` -> the test now
    loops over `experiment` and `run_config`.
  - [not_discriminating] container-kind change -> `testContainerKindChangeUnderAlwaysMode` (list ->
    ConfigDict replaced whole) and `testContainerKindTheParserCannotProduceFails` (ConfigDict ->
    list under the literal parser raises).
- Writing those tests exposed two reference bugs (OFFICIAL-RUBRIC S1, the solution must satisfy its
  own description):
  - A ConfigDict rendered for the literal parser was `repr`'d as `ConfigDict(...)`, which the parser
    cannot read. `_render` now converts it with `to_dict()` first.
  - The per-field "does the stored value equal the target" check ran on the parsed value, before
    `set_value`, so a conversion done by the field on store (tuple -> list) slipped through to the
    final check with a vaguer error. The check now runs after the value is stored.
  - First draft of the cannot-produce test used a tuple, which the list field converts on store, so it
    was a valid replay rather than a failure; the input is now `[1, 2]` on a ConfigDict field.
- Mutation battery re-run after the move (mutants_core): config-order-only 8 fail, repr-for-all 19,
  base from flag.default 5, static diff 12, followers last 1, subset keys in NEVER 2, flag mode ignored
  1, no final check 2, registered types walked 2, ConfigDict not converted 5. Equivalent: dropping the
  upfront class check (the final check still rejects another dataclass with ValueError).
- Local Linux matrix at 58 tests: base 390/0 (1 skipped) with and without the solution; new 58/58
  fail without, 58/58 pass with; reverse order same; reverse-apply clean; base and new 5x each, one
  JUnit signature per mode. leak_scan clean. LOC unchanged at 334 human-effective.
- Pushed test.patch + solution.patch (description unchanged). Parity OK.
- md5: test.patch 7b222362, solution.patch 6643b7c0, Dockerfile 47d3de45, meta.md body e29fab2d.

### P3 (2026-09-25) verifyFairness FAIL

- State before: all seven stale after the P2 push; only verifyFairness ran. Band: unmeasured.
- verifyFairness said: 0 unfair, 0 concerns, 0 flagged quality notes, 23 reqs with 2 partial, 2
  coverage suggestions. Both were about `get_overrides` on dataclass flags. Each got its own test
  (TESTS.md assertion strength, FALSE_POSITIVES.md not-discriminating gaps):
  - [not_discriminating] post-parse change on a dataclass flag ->
    `testDataclassFlagReplaysLaterChanges` (command line builds `schedule` and sets `steps`; then
    `seed`, the built `schedule.kind` and the base's `eval_schedule.warmup` are changed in memory;
    exact order checked and replayed). A shortcut that only rebuilds the command-line overrides misses
    three of the five.
  - [not_discriminating] explicit dataclass target -> `testExplicitDataclassTarget` (target resets
    `steps` to the loaded value, so no `steps` override, and adds a nested field and a
    registered-parser field; the flag's own value still gives `steps`, `mode`). Mutant "explicit
    target ignored" fails it.
- Solution unchanged. Linux matrix at 60 tests: base 390/0 (1 skipped) with and without the solution;
  new 60/60 fail without, 60/60 pass with; reverse order same; reverse-apply clean; 5x flakiness, one
  signature per mode. pyink clean. leak_scan clean.
- Pushed test.patch only. Parity OK.
- md5: test.patch 99107ade, solution.patch 6643b7c0, Dockerfile 47d3de45, meta.md body e29fab2d.
- Docker: C: at 1.1 GB free, Docker Desktop will not start; the in-container run is left to the
  platform's verifyTests / verifySolution / verifyFlakiness, which build this Dockerfile.

### P4 (2026-09-25) verifyFairness FAIL

- State before: all seven stale after the P3 push; only verifyFairness ran. Band: unmeasured.
- verifyFairness said: 0 unfair, 0 concerns, 0 flagged notes, 21 reqs with 3 partial, 2 suggestions,
  both on ValueError cases the description already lists (TESTS.md, FALSE_POSITIVES.md):
  - [not_discriminating] non-config target -> `testTargetThatIsNotAConfigFails` (ConfigDict base
    with its own `to_dict()` and with `3`; dataclass base with a plain dict and with a string). An
    implementation that only rejects ConfigDict/dataclass crossovers walks the dict or hits a
    TypeError on the scalar.
  - [single_point] removal under ALWAYS -> `testRemovedFieldsFail` now loops over the default,
    NEW_ONLY and ALWAYS.
- Solution unchanged. Linux matrix at 61 tests: base 390/0 (1 skipped) with and without the solution;
  new 61/61 fail without, 61/61 pass with; reverse order same; reverse-apply clean; 5x flakiness, one
  signature per mode. pyink and leak_scan clean.
- Pushed test.patch only. Parity OK.
- md5: test.patch 0adc6b94, solution.patch 6643b7c0, Dockerfile 47d3de45, meta.md body e29fab2d.

### P5 (2026-09-25) verifyFairness GREEN, solutionQuality FAIL

- verifyFairness GREEN on P4: 24/24 requirements yes, 0 suggestions, 0 unfair, 0 concerns, 0 notes.
- solutionQuality FAIL (code_quality 2, comprehensiveness 1, 5 issues). All five were real reference
  bugs against the description (SOLUTION.md, OFFICIAL-RUBRIC S1/S2); each was reproduced before fixing:
  - [high] registered non-dataclass types were walked into when their keys matched. Registration is
    now read from the field's parsed type (a dataclass field's declared type, a ConfigDict entry's
    `get_type`), the same type the flag picks its parser from; not applied under ALWAYS, where the
    flag parses every field literally.
  - [high] a ConfigDict subclass target returned `[]`. `_same` / `_same_shape` compare exact types and
    the top-level check requires `type(target) is type(base)`.
  - [medium] a non-member enum value leaked AttributeError. `_render` checks membership, and one
    override step (`_apply`: type, parser, render, parse, store) runs under a single handler that
    turns AttributeError / KeyError / TypeError / ValueError into the documented ValueError (this
    also covers frozen dataclasses and serializers given the wrong type).
  - [medium] a follower waited behind lower-index ready fields (heap). Order is now depth first from
    each ready field, so a follower comes right after its last source.
  - [medium] the loaded-config snapshot made parsing fail for configs holding values deepcopy
    rejects (e.g. a lock). `_copy_config` deep-copies as before and, only if that fails, shares the
    leaves it cannot copy; `compute_overrides` uses it for its working copy too.
- Tests (FP prevention per TESTS.md § FP Check, since each fix is a stated requirement no test pinned):
  `testFollowerComesBeforeLaterFields`, `testEnumFieldWithANonMemberFails`,
  `testConfigDictSubclassTargetFails`, and a same-keys case in
  `testMappingWithARegisteredParserIsReplacedWhole`. `_Labels` is now registered with the
  `register_flag_parser` decorator so the fixture matches the description's wording. All four fail on
  the P4 solution and pass on P5.
- Description (DESCRIPTION.md; 463 words, ASCII, paragraphs <= 125 words): target must be "an
  instance of the same class" (was "same kind"); the registered-parser rule now says "any field whose
  type (for a dataclass field, its declared type)", which the existing ConfigDict `_Span` test already
  relied on; the ValueError list says "not an instance of the same class".
- Mutation battery: M1 9, M2 21, M3 7, M5 13, M9 2, M10 1, M13 2, M16 4, M19 5, M21 2, M22 (ConfigDict
  compared with isinstance) 1 fail. Equivalent: enum member check removed (the handler still yields
  ValueError).
- LOC: 377 human-effective / 527 raw (was 334).
- Linux matrix at 64 tests: base 390/0 (1 skipped) with and without the solution; new 64/64 fail
  without, 64/64 pass with; reverse order same; reverse-apply clean; 5x flakiness one signature per
  mode. pyink and leak_scan clean.
- Pushed test.patch + solution.patch + description (push_description.py, verified). Parity OK.
- md5: test.patch 89c700a6, solution.patch 1decc455, Dockerfile 47d3de45, meta.md f5b700f0.

### P6 (2026-09-25) verifyFairness GREEN, solutionQuality FAIL

- verifyFairness GREEN on P5 (20/20 yes, nothing else). solutionQuality: code_quality 3 (was 2),
  comprehensiveness 1, 2 high issues. Both reproduced against the real flag before fixing
  (SOLUTION.md, OFFICIAL-RUBRIC S1):
  - Containers held by a shared FieldReference were only walked into when they were ConfigDicts, so
    `base.b = base.get_ref('a')` with a dataclass `a` made a whole override the dataclass parser
    cannot read. Any matching container is now walked (dedup by identity keeps "set through the
    first of them"); the build/none rule also applies to referenced fields, so a shared
    `placeholder(dataclass)` is built once (a build/none slot whose field is already built/None is
    skipped, per the minimality rule).
  - Under ALWAYS the real field flag calls `ignore_type()` on the root, which a dataclass root does
    not have, so every override crashes it; the simulator skipped that call and emitted arguments.
    The simulator now mirrors the flag and raises ValueError when a dataclass needs any override in
    ALWAYS (unchanged target still gives `[]`). The flag itself is left alone: changing how existing
    flags parse is outside a replay feature.
- Tests: `testContainersSharedByReferenceAreWalkedThroughTheFirstField` (dataclass and list via
  `get_ref`), `testSharedPlaceholderDataclassIsBuiltOnce`, `testDataclassCannotBeOverriddenInAlwaysMode`.
  All three fail on the P5 solution and pass on P6. Mutants: references walked only into ConfigDicts,
  build/none only without a reference, dataclass accepted under ALWAYS, satisfied build still
  emitted: each fails exactly one of them; static diff now fails 14.
- Description: ValueError list gains "`base` is a dataclass that needs any argument while the mode is
  `ALWAYS`, which such a flag cannot parse" (482 words, paragraphs <= 125, ASCII).
- LOC 372 human-effective. Linux matrix at 67 tests green (new 67/67 fail without, pass with; base
  390/0 both ways; reverse order; reverse-apply clean); 5x flakiness one signature per mode; pyink and
  leak_scan clean.
- Pushed test.patch + solution.patch + description. Parity OK.
- md5: test.patch 8ed22711, solution.patch a79c34ad, Dockerfile 47d3de45, meta.md 66c252b6.

### P7 (2026-09-25) verifyFairness GREEN, solutionQuality FAIL

- verifyFairness GREEN on P6 (24/24 yes, nothing else). solutionQuality: code_quality 3,
  comprehensiveness 1, one high issue (SOLUTION.md, OFFICIAL-RUBRIC S1):
  - The P5 snapshot shared any value deepcopy rejects, so an in-place change to such a value after
    parsing changed the "loaded" config too and `get_overrides` silently returned `[]`. Reproduced with
    the reviewer's registered, uncopyable `Box`.
  - Fix, as the reviewer offered: `_copy_config` rebuilds an uncopyable value through its registered
    parser and serializer when that round trip gives an equal value of the same type, and otherwise
    marks the copy incomplete. `loaded_config` raises ValueError for an incomplete copy, so
    `get_overrides` fails explicitly instead of replaying from a wrong base. Parsing never fails
    (the P5 lock regression stays fixed), and `compute_overrides` keeps using the shared copy for its
    own simulation, where sharing is safe because overrides only ever replace values.
  - Probes: registered Box changed after parsing -> `--config.box=2` and replays; untouched Box is
    left out; unregistered opaque value and a lock -> explicit ValueError from `get_overrides`;
    `compute_overrides` with a lock in an explicit base still works.
- Solution-only change: test.patch and description unchanged, so verifyFairness stays fresh. No test
  added (uncopyable values are not part of the stated contract; testing them would need a new
  description sentence at 482/500 words).
- LOC 395 human-effective. Linux matrix at 67 tests green; 5x flakiness one signature per mode; pyink
  (added hunks) and leak_scan clean.
- Pushed solution.patch only. Parity OK; state shows verifyFairness fresh, the rest stale.
- md5: test.patch 8ed22711, solution.patch 5b3c27c6, Dockerfile 47d3de45, meta.md 66c252b6.

### P8 (2026-09-25) solutionQuality FAIL (verifyFairness fresh, skipped)

- solutionQuality: code_quality 2, comprehensiveness 1, two issues (SOLUTION.md,
  olympus-common-mistakes.md):
  - [high] only `dict` counted as a mapping, so `collections.UserDict({'a': 1})` -> `{'a': 2}` was
    overridden whole, found no parser and raised, although `--config.m.a=2` works. Walking and
    comparison now use `collections.abc`: MutableMapping / MutableSequence to walk into (the flag
    sets entries through `__setitem__` / MutableSequence indexing), Mapping / tuple / MutableSequence
    to compare, and the same widening in `_config_leaves`. Probed: UserDict and UserList entries in a
    ConfigDict and in a dataclass replay through the real flag; a UserDict with other keys still
    raises (no parser can set it whole).
  - [low] unused `import copy` left in overrides.py after the copy moved to config_flags; removed.
- Self-review before re-running (to avoid another paid round):
  - Fixed: `_collect`'s visited set held only ids, so the default instance created for one `build`
    could be freed and its id reused by a later one, silently skipping that subtree. `seen` now keeps
    the nodes alive. Probe: three sibling nested dataclasses each building an optional child replay
    correctly across 200 runs.
  - Checked, no change: a list of ConfigDicts replaced whole cannot be reached (the literal parser
    yields plain dicts), so the ValueError there is correct.
- Solution-only change; test.patch and description unchanged, verifyFairness stays fresh.
- LOC 398 human-effective. Linux matrix at 67 tests green; 5x flakiness one signature per mode; pyink
  and leak_scan clean. Pushed solution.patch; parity OK.
- md5: test.patch 8ed22711, solution.patch baa35709, Dockerfile 47d3de45, meta.md 66c252b6.

### P9 (2026-09-25) solutionQuality FAIL (verifyFairness fresh, skipped)

- solutionQuality: code_quality 3, comprehensiveness 1, two issues (SOLUTION.md):
  - [high] a registered parser that subclasses BooleanParser (or another specially rendered parser)
    got the built-in text (`true`) instead of its registered serializer's (`enabled`). A field whose
    type is registered is now always written with its registered serializer, as the description
    says; `_render` only handles unregistered types. Probe: registered bool parser -> 
    `--config.enabled=enabled`, replays.
  - [medium] P7 made `get_overrides` refuse any config holding an unregistered value deepcopy
    rejects, even when nothing changed. Reverted that part: such values are shared again (an
    identity-compared object cannot change as far as `==` sees it, and no parser could set it
    anyway); registered ones keep the independent rebuilt copy from P7, so the P7 Box case still
    replays. Probe: config with a lock -> normal overrides.
- Self-review fixes (no reviewer finding yet):
  - NaN: `_same` used `==`, so an unchanged NaN default made `compute_overrides` try an override and
    then raise. Two NaNs now compare equal; a NaN target replays as `--config.x=nan`.
  - `RequiredValueError` / `MutabilityError` derive from Exception, so they leaked. An unset required
    field reads as None (unchanged -> `[]`); setting one, which the flag itself cannot do, is the
    documented ValueError; both errors are now converted in the one override handler.
- Solution-only change; tests and description unchanged, verifyFairness stays fresh.
- LOC 410 human-effective. Linux matrix at 67 tests green; 5x flakiness one signature per mode; pyink
  and leak_scan clean. Pushed solution.patch; parity OK.
- md5: test.patch 8ed22711, solution.patch f218c005, Dockerfile 47d3de45, meta.md 66c252b6.

### P10 (2026-09-25) solutionQuality FAIL (verifyFairness fresh, skipped)

- solutionQuality: code_quality 3, comprehensiveness 1, one high issue (SOLUTION.md): a one-way or
  computed reference whose value is a container was walked into like a plain container, but its
  `get()` builds a fresh value each time, so entry writes were lost and replay raised. Reproduced
  with `dup = get_oneway_ref('nums') + []`.
  - Fix: a referenced value is walked into only when the reference holds it directly (no ops, not a
    reference to another reference), i.e. when entry writes persist; otherwise the field is one
    dependency-ordered whole slot (assigning the field clears the ops, which is what the flag does).
    Slots found by walking into a plain alias record that they hold its reference, so a computed
    follower of that alias waits for all of them and comes right after the last one.
  - Probes: computed list changed -> `nums[0]` then `dup=[3]`, replays; unchanged -> left alone and
    keeps following; one-way nested config follows; follower placed right after its walked source,
    before an unrelated field.
- FP prevention (TESTS.md § FP Check): mutant "walk every reference" (the P9 behaviour) passed all
  67 tests, so `testComputedListIsOverriddenWhole` was added (same-length computed list, so walking
  looks valid but loses the writes). Fails on P9, passes on P10.
- Description (DESCRIPTION.md): P2 now ends "... whenever they already give it its target value, and
  is otherwise overridden whole." so the whole-override of such fields is stated, not inferred from
  the replay contract. 487 words, paragraphs <= 126, ASCII.
- Local environment: C: dropped to ~385 MB free and the WSL distro went read-only / I/O error, so
  the Linux matrix could not run. Ran the same apply-order matrix natively on E: instead (fresh
  clones at BASE with autocrlf off): new 68/68 fail without, 68/68 pass with; base 390 cases, only
  `testFlagfile` failing, identically with and without the solution (the Windows shlex artefact
  already noted, green on Linux in every earlier run); reverse order same; reverse-apply clean; 5x
  flakiness one signature per mode. The platform verify checks remain the authoritative Linux run.
- LOC 424 human-effective. pyink and leak_scan clean. Pushed test.patch + solution.patch +
  description; parity OK.
- md5: test.patch 43ce2d3f, solution.patch e5909cac, Dockerfile 47d3de45, meta.md 067770ed.

### P11 (2026-09-25) verifyFairness FAIL

- verifyFairness on P10: 0 unfair, 0 concerns, 22 reqs with 2 partial, 2 suggestions (TESTS.md
  assertion strength, FALSE_POSITIVES.md):
  - [not_discriminating] registered-serializer text -> the three registered-parser tests now assert
    the exact arguments (`--config.window=2:5`, `--config.span=3:4`, `--config.labels=team=infra`,
    `team=core,owner=me`, and the empty `--config.labels=`), not just paths and replay.
  - [untested] `get_overrides` with ALWAYS -> `testFlagAlwaysModeIsUsed`: a ConfigDict flag parsed in
    ALWAYS with a type-changing override (`steps` int -> str) and an added key, then changed after
    parsing; checks order and a replay under ALWAYS. Mutant "flag mode ignored" now fails 2 tests.
- Solution and description unchanged. E: matrix at 69 tests: new 69/69 fail without, pass with; base
  only the Windows `testFlagfile`, identical with and without; reverse order same; reverse-apply
  clean; 5x flakiness one signature per mode. pyink and leak_scan clean.
- Pushed test.patch only; parity OK.
- md5: test.patch 5772e975, solution.patch e5909cac, Dockerfile 47d3de45, meta.md 067770ed.

### P12 (2026-09-25) verifyFairness GREEN, solutionQuality FAIL

- verifyFairness GREEN on P11 (23/23 yes, nothing else). solutionQuality: code_quality 3,
  comprehensiveness 1, one high issue (SOLUTION.md): under ALWAYS every override is parsed as a
  literal, so the `none` marker became the string 'none' for a dataclass nested in a ConfigDict,
  while `--config.wrapper.child=None` reaches the target.
  - Fix: no build/none marker slots in ALWAYS. A dataclass that becomes None is then an ordinary
    whole override written as `None`; building one from None stays unreachable (the real flag stores
    the string 'build'), so it raises ValueError. Probes: to None -> `None` under ALWAYS, `none`
    under NEVER; nested dataclass fields still walked.
  - Test `testOptionalDataclassSetToNoneInAlwaysMode` (both modes, exact text, replay). Fails on P11,
    passes on P12.
  - Description: "... is set with `none` (`None` in `ALWAYS` mode)." 491 words, ASCII.
- Environment: something cleared `python.exe` out of the scratch venv under AppData\Local\Temp (C:
  free space jumped from 385 MB to 1.7 GB at the same time, so most likely a temp cleanup). Moved
  the test venv (same pins: absl-py 2.3.1, PyYAML 6.0.2, pytest 8.4.2, pyink) and the helper
  scripts to E:\tmp.
- E: matrix at 70 tests: new 70/70 fail without, pass with; base only the Windows `testFlagfile`,
  identical both ways; reverse order same; reverse-apply clean; 5x flakiness one signature per mode.
  Mutants M1/M2/M3/M9/M10/M13/M19/M21 all caught. pyink and leak_scan clean. LOC 424.
- Pushed test.patch + solution.patch + description; parity OK.
- md5: test.patch 88f1a622, solution.patch 4e27e2db, Dockerfile 47d3de45, meta.md 80bf8311.

### P13 (2026-09-25) verifyFairness GREEN, solutionQuality GREEN, descriptionQuality FAIL

- verifyFairness GREEN (22/22 yes). solutionQuality GREEN: code_quality 3, comprehensiveness 3, no
  issues.
- descriptionQuality FAIL on 3 minor, presentation-only tone comments (0 majors, no formatting
  detections; its summary: "technically precise and aligned with the tested behavior"). Per
  DESCRIPTION.md (human voice, short sentences), rewrote only the three flagged spots, keeping every
  rule and word the tests depend on:
  - traversal: "Fields are visited depth first, in config order: the key order of a `ConfigDict`,
    a dataclass's field order, and list and mapping order."
  - references: split into "Some fields follow other fields' references, through a one-way
    reference or a value computed from references. Such a field is visited right after all of its
    source fields. If they already give it its target value, it is left alone and keeps following
    them; otherwise it is overridden whole."
  - errors: "Raise `ValueError` when no arguments can reach the target." then one sentence for a
    target of the wrong shape (class, missing key, key added in NEVER) and one for impossible
    overrides (parser, non-identifier key, shared values, dataclass in ALWAYS). Same six cases.
- 492 words, paragraphs <= 129, ASCII, no double dashes. Tests and solution unchanged.
- Pushed the description only (push_description.py, verified); parity OK.
- md5: test.patch 88f1a622, solution.patch 4e27e2db, Dockerfile 47d3de45, meta.md e6ad2a32.
- Chain result on this version: ALL SEVEN GREEN AND FRESH TOGETHER (final sweep).
  - verifyFairness GREEN: 18/18 requirements yes, 0 suggestions, 0 unfair, 0 concerns, 0 of 70
    quality notes flagged.
  - solutionQuality GREEN: code_quality 3, comprehensiveness 3, no issues.
  - descriptionQuality GREEN: 0 comments, 0 majors, 0 minors, no formatting detections.
  - taskQuality GREEN: 8 pass, 0 fail, 0 uncertain.
  - verifyTests GREEN (70 new tests, all fail on the clean repo); verifySolution GREEN (p2p 389,
    f2p 70); verifyFlakiness GREEN (6 runs each way, consistent). These ran the Dockerfile on the
    platform, which closes the Docker item that could not be run on this machine (C: nearly full).

## Status after P13

- Artifact chain complete. Remaining, UI only and in this order: prechecks, Scope Gate, the 10-Nova
  rollout, the FP check on every passing run, then Auto Review 2-3 times (fix the union of blockers).
- Open risks for the rollout:
  1. Pass rate unmeasured. STANDARD mode ceiling is 50%, design target 3-4/10. The suite grew from 49
     to 70 tests during the pipeline and several added traps (follower right after its source,
     registered types by declared type, computed containers overridden whole, `none` vs `None` in
     ALWAYS) make it harder than the R0 estimate of 30-40%; a 0/10 batch is possible and would need a
     fairness-first diagnosis (HARDENING.md), not easing.
  2. LOC 424 human-effective: above the 250 sprint floor, under the 450 design target.
  3. meta.md is 492 words, close to the 500 hard cap, so any further clause needs a matching trim.

## Attempt history

### Batch 1 (3x Nova on P13) — 0/3 pass

- Fails 6/70, 7/70 and 9/70. All three evaluators: description clear, tests deterministic, failures
  fair (agent misses). Full table and recurrence in eval-results.md; patches in agent-runs/.
- Universal misses (3/3): a nested config, list or dataclass held by a plain FieldReference was
  emitted whole (agents did not notice that `get_ref` / `get_oneway_ref` turn the source field into
  a stored reference), and followers were not placed right after their sources (stable topological
  sort; 2/3 also hoisted a source ahead of an earlier field). Singles: keyword key written as
  `names.class`, parser output compared before the field stored it, `get_overrides` snapshot lost
  the command-line `build`.

### P14 (2026-09-25) hints woven into the description (user request)

- User asked for hints inside the existing paragraphs (no separate hint paragraph), smaller
  paragraphs, exploration rather than file pointers, a read-first prompt and a test-your-changes
  prompt, and no change to scope, tests or solution. User lifted the 500-word cap for this.
- Each hint targets a miss seen in batch 1 and only restates behaviour the tests already check:
  - argument form: example list gains `names['class']`; "read how the flag splits a path into keys,
    which parser it picks for a field, and what the field ends up storing, since that is not always
    the exact value the parser returned" (keyword keys, dict -> ConfigDict on store).
  - references: sources "keep their own place in config order"; "a nested config, list or dataclass
    that a plain reference holds is walked into like any other"; "Check first how a `ConfigDict`
    stores a field once `get_ref` or `get_oneway_ref` has been called on it, and test the order with
    a field that sits between a source and its follower."
  - get_overrides: "Find out where the flag applies its command-line overrides, since they change
    the loaded config in place." plus "Test both functions end to end: parse the arguments you
    produce with a fresh flag and compare its config with the target."
- Structure: 8 paragraphs (longest 123 words), 632 words, ASCII. 22 of the 25 P13 sentences are
  verbatim; the other 3 keep their rule and gain a clause. No file named, no helper or algorithm
  step given. test.patch and solution.patch unchanged (88f1a622 / 4e27e2db).
- Pushed the description only; parity OK. meta.md f9f25a29.
- Chain started on this version, then stopped by the user after it had triggered verifyFairness
  (23:26:57); that one check finishes on the platform, nothing after it was triggered.

### P15 (2026-09-25) synthesis finding S1, fixed LOCALLY (not pushed; waiting for user confirmation)

- Finding (high): `compute_overrides` on an unchanged self-referential ConfigDict
  (`base.me = base`) raised RecursionError instead of returning `[]`. `_collect` was guarded by its
  seen map, but `_same` (used per slot and for the final check) recursed through ConfigDict,
  mapping, sequence and dataclass children with no guard. Reproduced, plus the same crash when a
  field inside a cyclic config changes.
- Fix (SOLUTION.md): `_same` keeps the set of (id, id) pairs it is comparing and treats a pair met
  again as equal (co-inductive comparison). Sound because every level uses `and all(...)`, so any
  mismatch unwinds straight to the top before a pair can be seen twice with a different answer.
- Probes: unchanged self-reference -> `[]`; changes inside a config with two back-edges ->
  `--config.sub.y=7 --config.x=5`, replayed through a real flag with both cycles still pointing at
  the root; target that breaks the cycle -> whole override of `me`; different cycles compare
  unequal, equal ones equal (configs and a self-containing list).
- Tests unchanged (70); no test added for cycles (the description does not mention them, so a test
  would need a new sentence and would raise difficulty right after a 0/3 batch). Local only: all
  config_flags tests pass except the Windows `testFlagfile`; mutants still caught; earlier probes
  unchanged; E: matrix green at 70 tests (new 70/70 fail without, pass with; reverse order;
  reverse-apply clean; 5x flakiness one signature per mode). LOC 432 human-effective.
- NOT PUSHED. Local solution.patch 0b148d89; platform still holds 4e27e2db. test.patch 88f1a622 and
  meta.md unchanged.

### P16 (2026-09-25) user confirmed pushing; descriptionQuality findings on the hints fixed

- Correction on the P14 stop: TaskStop ended the wrapper shell but not the `run_chain.sh` child,
  which went on to trigger solutionQuality (23:29:41, GREEN on the old solution) and
  descriptionQuality (23:36:01) after the user asked to stop, then halted on the descriptionQuality
  failure. Reported to the user. Next time, kill the chain's child process too, not only the task.
- Results of that run on the P14 description: verifyFairness GREEN (17/17 yes, 0 notes);
  descriptionQuality FAIL, 3 minor presentation-only comments, all on the hint wording ("read how",
  "Check first how", "Find out where") as implementation-navigation directives; the checker wants
  each stated as the behaviour it establishes. Its summary: "requirements are precise and
  test-aligned".
- Rewrote only those hints as behavioural statements (DESCRIPTION.md), keeping what each teaches:
  path split rules plus "what has to match the target is the value the field ends up storing, which
  is not always exactly what the parser returned"; "Once `get_ref` or `get_oneway_ref` has been
  called on a `ConfigDict` field, that field itself holds a reference, so a source can be such a
  field too"; the between-fields ordering case stated as a rule; "The flag applies command-line
  overrides to the loaded config in place, so compare against the config as loaded before them".
  The end-to-end self-test sentence (not flagged) stays. Removed a duplicated path sentence and
  split the references paragraph: 9 paragraphs (longest 99 words), 642 words, ASCII.
- Pushed solution.patch (cycle fix, 0b148d89) and the description (b2f6b1af); test.patch unchanged
  (88f1a622). Parity OK. verifyTests stays fresh; the other six are stale and re-run in order.
- Chain: verifyFairness GREEN on the P16 description (17/17 yes, 0 notes); solutionQuality FAIL
  (code_quality 3, comprehensiveness 2, one medium issue, below).

### P17 (2026-09-25) solutionQuality finding fixed LOCALLY (not pushed; waiting for user)

- Finding (medium): mapping keys and set members were compared by `==` only, so `{1: 'a'}` and
  `{1.0: 'a'}` counted as equal and `compute_overrides` returned `[]`, leaving an int key where the
  target has a float ("value types included"). Reproduced.
- Fix (SOLUTION.md): `_tagged` gives a hashable form tagged with each value's type (recursing into
  tuples and frozensets); `_same` and `_same_shape` compare ConfigDict and mapping keys through it,
  and `_same` compares set members through it. A key whose type changed now fails the structure
  match, so the mapping is overridden whole.
- Probes: int -> float key gives `--config.items={1.0: 'a'}`, replayed with a float key; a frozenset
  member type change raises ValueError (no parser can set a frozenset field) instead of returning
  `[]`; identical keys and members still equal; `True` vs `1` and `(1,)` vs `(1.0,)` told apart;
  the cycle fix still returns `[]`.
- Local only: config_flags tests pass except the Windows `testFlagfile`; mutants still caught; no
  earlier probe regressed; E: matrix green at 70 tests with 5x flakiness one signature per mode.
  LOC 442 human-effective. Tests and description unchanged.
- User said go ("what are you waiting for"). Pushed solution.patch 18b5f466; parity OK; verifyFairness and verifyTests stay fresh, the rest re-run.

### P18 (2026-09-26) solutionQuality FAIL: keys that shadow attributes

- solutionQuality: code_quality 3, comprehensiveness 1, one high issue (SOLUTION.md): the flag's path
  lookup prefers attributes over items at every intermediate step, so for
  `ConfigDict({'items': {'x': 1}})` the replay walked in and emitted `items.x`, which resolves to the
  ConfigDict `items()` method; the flag itself only accepts `--config.items={'x': 2}`. Confirmed in
  the real flag, plus the same for a plain dict entry named `keys` even at the last step (the
  flag's field-type lookup goes through the same accessor and gets a method).
- Fix: `_addresses(node, key)` says whether a path step reaches the stored entry (dataclass fields
  always; otherwise only if the attribute lookup gives the entry itself), and
  `_entries_addressable` requires that of every key of a plain (non-ConfigDict) mapping. A field is
  walked into only when both hold; otherwise it is overridden whole. The build branch is left
  alone (a build slot is a last step and works).
- Probes (real flag): `items` -> `--config.items={'x': 2}`; nested -> `--config.outer.items={'x': 2}`
  plus `outer.y`; a plain dict entry `keys` and a UserDict key `data` -> ValueError (the flag can
  reach neither the entry nor, lacking a parser, the whole field); unchanged -> `[]`.
- Gate: config_flags tests pass except the Windows `testFlagfile`; mutants caught; no probe
  regression; E: matrix green at 70 tests, 5x flakiness one signature per mode. LOC 455. Tests and
  description unchanged. Pushed solution.patch 277abc37; parity OK.

### P19 (2026-09-26) solutionQuality FAIL: nested keys containing `=`

- solutionQuality: code_quality 3, comprehensiveness 1, one high issue: `_format_path` refused any
  path containing `=`, but a nested string key can be written with `\x3d` (absl splits the argument
  at the first real `=`, and `config_path.split` evaluates the literal back to `a=b`). Confirmed in
  the real flag, also for `x=y=z`.
- Fix (SOLUTION.md): bracketed keys are written by `_literal` (their repr with `=` escaped as
  `\x3d`), and instead of the blanket `=` check the path must split back, through the flag's own
  `config_path.split`, into the same keys with the same types; otherwise ValueError. A top-level key
  that is not an identifier is still refused, as the description states.
- Probes (real flag): `a=b`, `x=y=z`, `c]d`, `q'x`, `my-key`, `class` and an int key all replay to
  the target. Gate: config_flags tests pass except the Windows `testFlagfile`; mutants caught; no
  probe regression; E: matrix green at 70 tests, 5x flakiness one signature per mode. LOC 461.
  Tests and description unchanged. Pushed solution.patch 9293c946; parity OK.
- Chain result: ALL SEVEN GREEN AND FRESH TOGETHER on test.patch 88f1a622, solution.patch 9293c946,
  meta.md b2f6b1af (the hinted description), Dockerfile 47d3de45.
  - verifyFairness 17/17 yes, 0 suggestions, 0 unfair, 0 concerns, 0 of 70 notes flagged.
  - solutionQuality code_quality 3, comprehensiveness 3, no issues.
  - descriptionQuality 0 comments, 0 majors, 0 minors (hints accepted in their behavioural form).
  - taskQuality 8 pass, 0 fail, 0 uncertain.
  - verifyTests (70 new fail on clean repo), verifySolution (p2p 389, f2p 70), verifyFlakiness
    (6 runs each way, consistent).
- Next, UI only and only on the user's go: prechecks, Scope Gate, the 10-Nova rollout (predicted
  ~2-3/10 with the hints), the FP check on every passer, then Auto Review 2-3 times.

### P20 (2026-09-26) synthesis findings T4 + S1, fixed LOCALLY (not pushed; waiting for user)

- T4 (medium, test gap / FP): no test used a nested mapping KEY containing `=`, so an all-passing
  agent that writes every subscript with raw `repr(key)` passed, although the flag's
  `_GetOverrides` ends the name at the first `=` and such a replay fails. Added
  `testNestedKeyContainingAnEqualsSign` (ConfigDict `names['a=b']` 1 -> 2; checks the paths split
  back and replays through a fresh flag, types included). Mutants "raw repr" and "no `=` escape"
  each fail exactly this test; everything else unchanged. Description (TESTS.md: every tested
  behaviour stated) gains: "The flag ends an argument's name at its first `=`, so a key that
  contains `=` has to be written without a bare one." (says what, not how).
- S1 (medium): `_literal` used `repr`, which is not literal syntax for every key: `Ellipsis` must be
  `...`, and infinities `1e999` / `-1e999`. Added `_source` (literal syntax for those, and for
  tuples item by item). While probing, found a real pre-existing gap: absl refuses a flag name that
  contains a space, and every override path becomes a flag name, so `names['a b']` could never
  replay. `_literal` now also escapes spaces as `\x20` inside the literal and joins tuple items
  without spaces. The existing round-trip check still refuses keys with no literal form
  (frozenset, NaN).
- Probes (real flag, dataclass and ConfigDict): `...`, `1e999`, `-1e999`, `('t', ...)`, `('a=b',)`,
  `('x y', 2)`, `b'k=v w'`, `'a=b'`, `'a b'` all replay to the target.
- Local gate: config_flags tests pass except the Windows `testFlagfile`; mutants caught; no probe
  regression; E: matrix green at 71 tests (new 71/71 fail without, pass with; reverse order;
  reverse-apply clean; 5x flakiness one signature per mode); pyink, 80-column docstrings, leak_scan
  and description --check clean. LOC 470. Description 666 words, 9 paragraphs.
- NOT PUSHED. Local: test.patch e870faf9, solution.patch ba6a8d47, meta.md 5d3aac12 (file md5).
  Platform: 88f1a622 / 9293c946 / b2f6b1af.

### Batch 2 replay (2026-09-26): solvability with the P20 tests

- Batch 2 = 10x Nova on the hinted description: platform 2/10 on 70 tests (Nova_5, Nova_7).
- Local replay of all ten patches on the 71-test suite: 0/10. The replay reproduces the platform's
  70-test failures exactly; the only new failure is `testNestedKeyContainingAnEqualsSign`, 10/10.
  Both platform passers fail only that test (Nova_5 refuses `=`/whitespace keys as unusable,
  Nova_7 writes raw `repr`), so under T4 they are false positives and the current platform version
  has no legitimate passer either.
- These agents never saw the P20 sentence about `=`. Unhinted, the `=` rule is a universal miss;
  with the sentence it becomes a stated requirement, but the batch cannot measure how many agents
  then find a working escape. Solvability risk is real (0/10 on this batch). Options for the user:
  keep the sentence as is, or add a concrete example of an escaped key (e.g. `names['a\x3db']`)
  so the passer-class agents clear it. Details: eval-results.md Batch 2.

## Attempt history

(no platform batch yet)

## ACCEPTED (2026-09-26)

- User confirmed acceptance and asked to move the problem to the accepted folder
  (`E:\shipd-main\Aprroved\ml-collections-override-replay`).
- The accepted bundle is the version the platform held (P19): test.patch 88f1a622 (70 tests),
  solution.patch 9293c946, Dockerfile 47d3de45, description b2f6b1af (the hinted P16 wording).
  The main files here were restored from `olympus problems download` and parity-checked IDENTICAL.
- The P20 work (T4 `=`-key test + description sentence, S1 literal/space escaping) was never pushed;
  it is kept in `unsubmitted-p20/` (test.patch e870faf9, solution.patch ba6a8d47, meta.md) for
  reference only. The worktree under Task104/worktrees still holds the P20 code.
- Chain logs from every round are in `pipeline-logs/`; agent patches from both batches in
  `agent-runs/`.
