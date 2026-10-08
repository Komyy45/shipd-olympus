# DESIGN.md — ml-collections-override-replay

Mode: STANDARD (explicit user choice at intake). Tier: Olympus.
Repo: google/ml_collections @ 94ec440d6e2f1469eb5cb3e62ed522d658a88f13 (Apache-2.0, 1037 stars).

## Phase 1 — Repo understanding

- Architecture: `ml_collections` is a configuration library. `config_dict` defines `ConfigDict`
  (typed, lockable, attribute-access dict), `FieldReference` (lazy, shareable value cells with op
  chains; `get_ref` aliases, `get_oneway_ref` identity-op followers, arithmetic/cast ops) and
  `FrozenConfigDict`. `config_flags` wires configs to absl flags: `DEFINE_config_file` (loads
  `get_config()` from a Python file, optional `:param`), `DEFINE_config_dict`, `DEFINE_config_dataclass`;
  `_ConfigFlag._parse` scans argv for `--<name>.<path>=value` overrides, picks a parser per field type
  (`_FIELD_TYPE_TO_PARSER`, enums, dataclasses with `build`/`none`, Literal, registered parsers) and
  applies each through `config_path.set_value`. `config_path` splits/walks paths (`a.b[0]['k']`).
- Subsystems: (1) config_dict core (ConfigDict/FieldReference), (2) FrozenConfigDict,
  (3) config_flags flag definitions + override parsing, (4) config_path path grammar/type lookup,
  (5) tuple_parser + registered parsers/serializers.
- Entanglement zones: `_ConfigFlag._parse` (parser selection shared by every override),
  `ConfigDict.__setitem__` (reference propagation on assignment), FieldReference op/pointer graph.
- Tests: pytest + absltest, `ml_collections/config_flags/tests/*_test.py`; template
  `config_overriding_test.py` (`_parse_flags` helper builds a fresh `flags.FlagValues`, defines the
  flag with `sys_argv`, parses).

## Phase 2 — Existing-PR / exclusivity check

`gh pr/issue list -R google/ml_collections --state all --search` for: overrides, command line,
flagfile, argv, reproduce, serialize, serialize config, yaml, reference, diff, to_flags -> no
implementation. Branches enumerated (github-actions-build, mohitreddy1996-patch-1, test_783326975):
one-commit unrelated changes. Related open user requests: #19 (save and re-run a config used with
absl overrides), #20 (flagfile). No maintainer decline.

## Phase 3 — Candidates

| Candidate | Behavior | Shape | Verdict |
| --- | --- | --- | --- |
| override replay (chosen) | compute overrides reproducing a target config through the real flag parser | O-Algorithm-correctness | kept: own model, cross-subsystem, reference-graph kernel |
| reference-preserving YAML/JSON serialization | dump/load keeping FieldReference graph | O-Composite-add | dropped: overlaps in-flight `jsonpickle-reference-streams` class |
| required placeholders on the command line | make flags accept `required_placeholder` fields | bug fix | dropped: `lock()` raising on unset required fields is asserted by existing tests (PR #72) |
| FieldReference op type inference (#18) | correct result types of ops | bug fix | dropped: LOC-tiny, type-safety semantics risk |
| config sweeps | product/zip expansion | O-Composite-add | dropped: hydra/wandb sibling concept |

## 1. Title

Add command-line override replay for config flags

## 2. Shape

O-Algorithm-correctness (SHAPES.md Pattern 12): a new capability whose correctness hinges on a
subtle kernel (visit order over the FieldReference dependency graph plus simulation of each
override), spanning config_dict semantics, config_path grammar and config_flags parser selection.
STANDARD-mode target 3-4/10. Best agent: Mixed/Orion. Dominant verdict: MISSED_REQUIREMENT.

## 3. Public API

- `config_flags.compute_overrides(base, target, name='config', override_mode=None) -> list[str]`
- `config_flags.get_overrides(config_flag, target=None) -> list[str]` (Flag or FlagHolder)
- `ValueError` when the target cannot be reached; `TypeError` for non-config inputs / non-config flags.

## 4. Canonical output form

- Each item: `--<name>.<path>=<text>`; path keys that are identifiers follow a dot, others
  (non-identifier strings, ints, tuples, list positions) are `[repr(key)]`.
- Order: fields visited in config order (ConfigDict key order, dataclass field order, list/mapping
  order, depth first); a field that follows others waits until they are all visited, then goes next;
  keys added to a config come after that config's existing fields.
- Text: not pinned; round-trip through the flag's parser is the contract.
- Empty diff: `[]`.

## 5. Blind-spot pre-empts

- result ordering: stated visit order (config order + followers after their sources).
- dedup: fields sharing a reference / nested config are set through the first of them.
- rule-resolution: text chosen by the parser that field is parsed with (codebase-inferable from
  `_ConfigFlag._parse`; this is the single codebase-inferable requirement).

## 6. Description draft

See meta.md (drafted from this section; ~380 words, plain prose, no headers).

## 7. File footprint (measured prototype)

| Action | Path | Raw | human-eff |
| --- | --- | --- | --- |
| NEW | ml_collections/config_flags/overrides.py | 393 | 281 |
| MODIFY | ml_collections/config_flags/config_flags.py (parser/serializer helpers extracted from `_ConfigFlag._parse`, pre-override snapshot, `loaded_config` / `override_mode` properties) | 71 | 49 |
| MODIFY | ml_collections/config_flags/__init__.py | 4 | 4 |

Final (`.claude/hooks/effective_loc_check.py solution.patch`): 334 human-effective / 468 raw over 3
files, padding-floor 209. Above the 250 sprint floor; below the 450 design target (Python
compactness) — logged as the main risk. Scope levers taken: dataclass configs, override modes, shared
nested configs, registered parser/serializer types, flag-bound replay.

## 8. Solution outline

- `compute_overrides`: validate kinds and top-level key sets -> `_collect` slots (structure walk,
  identity-deduplicated, build/none slots, added-key slots) -> `_order` (stable topological sort over
  FieldReference dependencies, config-order priority heap) -> simulate on a deep copy: skip equal
  fields, select parser via shared `_get_field_parser`, render via `_render` (bool/enum/str verbatim/
  repr/dict literal/registered serializer), verify `parser.parse(text)` equals target, apply with
  `config_path.set_value` -> final equality check.
- `get_overrides`: resolve flag, `loaded_config` snapshot, flag name, `override_mode`.
- `_ConfigFlag._parse`: deep-copies the loaded config before overrides into `_loaded_config`.

## 9. Test outline

`ml_collections/config_flags/tests/override_replay_<hex>_test.py` (absltest + parameterized), plus a
config module `replay_<hex>_config.py` for the file-flag case.
Block 1 imports; Block 2 builders (config factories, dataclasses, enum); Block 3 helpers `_replay`
(fresh FlagValues + DEFINE_*, parse), `_names` (paths of an override list); Block 4 tests by bucket:
round trip (scalars, str that looks like a literal, placeholders, enum, bool, tuple, nested, lists,
list of configs, int/str-with-dot keys, registered parser/serializer types) / minimality + order / references (alias, one-way, computed,
multi-source, anonymous chains, follower keeps following, follower sorted before source) / shared
nested configs / structure (key change -> whole, length change -> whole, tuple whole) / override modes
(NEW_ONLY additions nested + top-level, ALWAYS quoting) / dataclasses (build/none, nested, mapping,
optional scalar) / errors / get_overrides (dict flag with command-line overrides + later edits, file
flag with `:param`, dataclass flag, mode passthrough, name, FlagHolder vs Flag, unparsed flag).

## 10. Forced bounds / kwargs

`name` and `override_mode` keyword parameters with defaults; `target=None` default for
`get_overrides`. Tests call with keywords.

## 11. Trap matrix

| # | Trap | Why agents hit it | Stated contract | Catching tests |
| --- | --- | --- | --- | --- |
| 1 | follower visited before its source (key `area` sorts before `width`) | naive config-order diff overrides `area`, silently breaking the computed link; values still round-trip | followers wait for the fields they follow and are left alone when those give them their value | `test_computed_field_sorted_before_source_*`, follower-keeps-following tests |
| 2 | text must be what the field's parser reads back | `repr` everywhere quotes str fields; `str()` of a ConfigDict is YAML; enums need names; ALWAYS mode needs quoted strings that look like literals | flag reproduces target exactly, types included | str / enum / nested replace / ALWAYS tests |
| 3 | `get_overrides` base | `flag.default` is the mutated object (dict flags) or a path (file flags); `flag.value` is already overridden | base is the config before any command-line override | dict/file/dataclass flag replay tests |
| 4 | structure + ordering | `build` must precede its fields (FlagOrderError otherwise); changed key sets need a whole replacement; NEW_ONLY adds keys one by one | stated structure rules | structure + dataclass tests |
| 5 | shared nested config / alias | walker emits both paths | set through the first of them | shared-config tests |

## 12. Tier + category

- Tier: Olympus. Difficulty mode: STANDARD (user: "STANDARD" at intake).
- Category: feature-request (new public API).

## 13. Predicted pass rate

30-40%. Levers: one interdependent kernel (lever 1), obvious-code-is-wrong edges (lever 4: naive diff
order, repr rendering, `flag.default`), misdirecting symptoms (lever 3: values round-trip while links
break). No external oracle (the repo's own parser is the oracle).

## 14. Quality gate

- [x] Repo understanding 5/5
- [x] Exclusivity searches clean (Phase 2)
- [x] Closest approved problems reviewed (agate-validity-interval-history, petl-incremental-refresh)
- [x] Mode declared (STANDARD, user-selected)
- [x] STANDARD recipe: one kernel driving >=2 surfaces (compute + flag-bound replay, ConfigDict +
      dataclass), >=2 interdependent+misdirecting traps (1, 2, 3, 5), signatures pinned in meta
- [x] Title verb-led
- [x] Canonical form stated (order, path syntax)
- [x] <=1 codebase-inferable requirement (parser-directed text)
- [ ] LOC design target 450 not reached (334 measured); floor 250 cleared — risk logged
- [x] Feature not pattern-followable; not in any local dir

Why this is not a duplicate: see feedback.md. Predicted iteration cycles: 2.
