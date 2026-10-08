# DESIGN.md - rdb-snapshot-delta

Repo: HDT3213/rdb (Go). BASE_COMMIT 7ebe18a1ebef31cbcf1bd07744b47cd5d25fe7de. Tier: Olympus. Mode: STANDARD (user explicit).

## Phase 1 - Repo understanding

Architecture: `rdb` is a Redis snapshot toolkit. `core` holds a streaming `Decoder` (RDB opcodes, every object encoding: ziplist, listpack, quicklist, intset, hashtable, listpack-ex / hash-ex field TTLs, streams, modules, functions) that turns a dump into `model.RedisObject` values handed to a callback, and an `Encoder` that writes dumps. `model` defines the object types (`StringObject`, `ListObject`, `SetObject`, `ZSetObject`, `HashObject` with `FieldExpirations`, `StreamObject`) on a shared `BaseObject` (db, key, expiration, size, encoding). `helper` is the analysis layer: converters (`ToJsons`, `ToAOF` via `ObjectToCmd` / `CmdLinesToResp`), memory profile, big keys, hot keys, prefix analysis, flame graph, and decoder wrappers that apply CLI filters (`wrapDecoder`: regex, expiration, size, no-expired). `cmd.go` is the CLI that dispatches `-c <command>`.

Subsystems and boundaries:
1. `core` decoding (bytes -> objects, callback-driven, one pass).
2. `core` encoding (objects -> bytes, state machine header/db/object/end).
3. `model` object types (encoding-independent values plus encoding metadata).
4. `helper` analyses and converters (consume decoder callbacks; `resp.go` owns command synthesis).
5. `cmd.go` CLI (flags -> options -> helper call).

High-entanglement zones: (a) `helper/resp.go` command synthesis, shared by every AOF-style output; (b) `wrapDecoder` option plumbing, shared by every command; (c) `model.HashObject` field-expiration representation (nil map for plain hashes, all-fields map with 0 = no TTL for hash-ex encodings, Valkey -1 normalized to 0).

Tests: Go `testing`, per-package `_test.go` files next to sources, fixtures in `cases/*.rdb`. Template: `helper/converter_test.go` (file-based conversion tests) and `cmd_test.go` (drives `main()` through `os.Args`).

## Phase 2 - Existing-PR check

Canonical org: `gh api repos/HDT3213/rdb -q .full_name` -> HDT3213/rdb.
```
gh pr list -R HDT3213/rdb --state all --search "diff"        -> PR#26 "space separated values" (unrelated)
gh pr list -R HDT3213/rdb --state all --search "compare"     -> none
gh pr list -R HDT3213/rdb --state all --search "delta"       -> none
gh pr list -R HDT3213/rdb --state all --search "incremental" -> none
gh pr list -R HDT3213/rdb --state all --search "sync"        -> none
gh pr list -R HDT3213/rdb --state all --search "migrate"     -> PR#8 go1.19 upgrade (unrelated)
gh issue list (same keywords, all states)                    -> none
gh api repos/HDT3213/rdb/branches                            -> feat/memprofiler, feature/stream, github-actions, master (none is diff work)
```
Sibling-domain check (Gate 7c): redis-rdb-cli (Java) has a `diff` mode that dumps keys as text for Unix `diff`; it does not synthesize replayable commands. No public implementation of per-type command synthesis under Redis expiration semantics found.

## Phase 3 - Candidates (on this repo)

| Candidate | Behavior | Shape | Files | Raw LOC | Meaningful | Pred. pass | Verdict |
|---|---|---|---|---|---|---|---|
| Snapshot delta (`-c diff`) | commands that turn dump A into dump B, minimal per type, Redis TTL semantics | O-Algorithm-correctness | 4 | ~430 | ~300 | 30-40% | **PICK** |
| RDB rewrite/filter to new dump | re-encode a filtered dump | O-Composite-add | 3 | ~250 | ~170 | 60%+ | reject (thin reuse of encoder, in-repo oracle) |
| Stream consumer-group AOF | finish `streamToCmd` TODO (groups, PEL) | O-Pipeline-easy | 2 | ~150 | ~100 | high | reject (under floor, pattern-followable) |
| Memory report per field TTL | extend memory profiler | O-Composite-extend | 2 | ~120 | ~80 | high | reject (under floor) |
| Key-space histogram by TTL | new analysis | C | 2 | ~100 | ~70 | high | reject (trivial) |

## 1. Title

Add a delta command that replays one RDB dump into another (renamed from diff in Round 1, see feedback.md)

## 2. Shape classification

- Shape: O-Algorithm-correctness (SHAPES.md / PLAYBOOK Pattern 12): a new variant whose difficulty is a subtle correctness kernel (replay semantics + minimality) rather than breadth.
- Pass target: STANDARD ceiling <=50%, design target 3-4/10. Historical landing data for the shape (~8%) is not a target.
- Best agent: Orion (decisive long-horizon); Nova likely ships plausible-but-incomplete deltas.
- Dominant verdict: MISSED_REQUIREMENT (a composition case: TTL lost when a collection empties, list rewrite losing TTL, spurious HPERSIST).

## 3. Public API surface

- `helper.DeltaToAOF(oldRdbFilename, newRdbFilename, aofFilename string, options ...interface{}) error` - writes the delta as RESP.
- CLI: `rdb -c delta -o <out> <old.rdb> <new.rdb>`.
- Batching (Round 1): no command carries more than 100 elements, members or fields (field+value / member+score count once).
- Option honored: `helper.WithRegexOption(expr)` (the existing regex option) restricts both dumps; other existing options are accepted and ignored.
- Command vocabulary the output may use: SELECT, DEL, SET, RPUSH, LPUSH, LTRIM, HSET, HMSET, HDEL, SADD, SREM, ZADD, ZREM, PEXPIREAT, PERSIST, HPEXPIREAT, HPERSIST, each without optional flags.
- Errors: empty or unreadable input path, empty output path -> non-nil error.

## 4. Canonical output form

Tests are SEMANTIC (replay on an in-test Redis model), so no exact byte form is pinned except:
- Encoding: RESP multi-bulk, same as `ToAOF`.
- Determinism: the same inputs give byte-identical output (Go map iteration must not leak).
- Replay starts in database 0.
- Expirations: absolute Unix milliseconds; never compared with the clock.
- Minimality rules (section 6).
- Unicode/binary: keys, fields and values are byte strings; RESP lengths are byte counts.
- Empty input: two identical dumps give an empty output file.

## 5. Blind-spot pre-empts

- Pipeline placement / rule resolution: "Keep Redis's own rules in mind, for example SET clears a key's expiration and HSET clears the expiration of every field it writes." (states the two least-known facts; the rest are standard Redis semantics).
- Default ordering: "starting in database 0".
- Encoding vs value: "however either dump happens to encode it" (covers ziplist vs hashtable and nil vs all-zero field-TTL maps).
- Codebase-inferable (1): the RESP format of `ToAOF`.

## 6. Description draft (meta.md body)

See meta.md. 308 body words in 4 paragraphs (CLAUDE.md hard cap 500; above the 200 recommendation because the command vocabulary and minimality rules are contract, not decoration).

## 7. File footprint

| Action | Path | Raw delta | Reason |
|---|---|---|---|
| NEW | helper/diff.go | ~190 | DiffToAOF, snapshot loading with regex, db/key traversal, SELECT tracking, key dispatch, TTL delta, canonical creation |
| NEW | helper/diff_collections.go | ~170 | list/set/zset/hash deltas, field-TTL grouping, ordering rules |
| MODIFY | helper/resp.go | ~25 | shared command builders (expire-at, key+members lines) reused by ToAOF paths |
| MODIFY | cmd.go | ~20 | `diff` command, second positional arg, help text |
TOTAL ~405 raw across 4 files (2 new, 2 modified). Human-effective estimate ~290-320 (Go brace lines stripped). MEASURED after build: 457 raw / 322 human-effective (hook); after Round 1 batching: 483 raw / 339 human-effective. Floor 250 (sprint) clears; 450 design target not reached without padding, and padding is forbidden, so scope stays honest.

## 8. Solution outline - helpers

- `loadSnapshot(filename, options) (snapshot, error)` <- "compares an old and a new dump"; regex option.
- `sortedDBs`, `sortedKeys` <- determinism.
- `diffKey(old, new) []CmdLine` <- replay contract, streams left out, type change.
- `diffString`, `diffList`, `diffSet`, `diffZSet`, `diffHash` <- per-type minimal delta.
- `expirationDelta(old, new, recreated)` <- key TTL (SET clears, collection re-creation).
- `fieldExpirationCmds(key, fields, expirations)` <- HSET clears field TTL, grouping by timestamp.
- `createCmds(obj)` <- canonical creation (sorted members/fields, field TTLs, key TTL).
- Additions before removals inside a key (a collection that loses its last member vanishes with its TTL).

## 9. Test file outline

Files: `helper/snapdelta_<hex>_test.go` (build tag `snapshotdelta`), `cmd_snapdelta_<hex>_test.go` (same tag, CLI).
Block 1 imports; Block 2 fixture builders (`str`, `list`, `set`, `zset`, `hash`, `.ttl()`, `.db()`, `.fieldTTL()` one-liners writing dumps with the repo Encoder into `t.TempDir()`); Block 3 replay model (a small Redis in the test, seeded from the OLD dump via the repo Decoder, applying the parsed RESP commands with Redis semantics: WRONGTYPE fails the test, empty collections delete the key and its TTL, SET/HSET clear TTLs, LPUSH order, unsupported commands fail the test) + `assertReplayReachesNew` + mention helpers; Block 4 tests grouped by bucket:
- replay correctness per type (string/list/set/zset/hash) incl. binary data, inf scores, many dbs
- expiration semantics (SET clears, collection emptied and refilled, list rewrite, type change, PERSIST, only-TTL change)
- hash field expirations (HSET clears, unchanged value TTL change, TTL removal -> HPERSIST, nil vs zero map, plain -> hash-ex)
- minimality (identical dumps -> empty output, unchanged keys unmentioned across encodings, unchanged members unmentioned, list tail/head growth pushes exactly the new elements)
- filters (regex narrows, other filters ignored), determinism, errors, CLI.
Target 45-60 tests. Built: 59 (57 helper, 2 CLI); 66 after Round 1 (64 helper, 2 CLI).

## 10. Forced shapes

`DiffToAOF(string, string, string, ...interface{}) error` mirrors `ToAOF(string, string, ...interface{}) error`; signature pinned in meta. CLI takes the new dump as the second positional argument.

## 11. Trap matrix

| # | Trap | Why agents hit it | Contract sentence | Catching tests |
|---|---|---|---|---|
| 1 | Collection emptied then refilled loses key TTL | natural code removes stale members before adding new ones; Redis deletes an emptied key with its TTL; TTL itself unchanged so no expiration command is emitted | replay must reach the new data including expirations (standard Redis semantics, not restated) | set/hash/zset "replace all members keeps expiration" |
| 2 | List rewrite / type change loses TTL | DEL + RPUSH drops TTL, "TTL unchanged" check skips re-apply | same | list rewrite with same TTL; type change with same TTL |
| 3 | SET / HSET clear TTLs | compare-TTL-then-emit logic skips unchanged TTL after a value write | stated fact | string value change same TTL; hash field value change same field TTL |
| 4 | nil vs all-zero field-TTL maps, encoding differences | DeepEqual / encoding comparison marks unchanged hashes as changed or emits HPERSIST | "however either dump happens to encode it" + unchanged-never-mentioned | plain hash vs hash-ex with no TTLs, ziplist vs hashtable |
| 5 | LPUSH reverses | pushing head elements in natural order | head growth must be pushed exactly | list head growth by 3 |
| 6 | Database switching | emit SELECT only for non-zero db, or iterate map order | replay starts in db 0 | keys changed in db 3 then db 0 |
| 7 | Determinism | map iteration in sets/hashes/field TTLs | byte-identical output | run twice |
| 8 | LPUSH batch order | batching the head in natural order then reversing each batch scrambles it | 100-item batch rule | LargeListHeadGrowthIsBatched |
Misdirection: 1-3 surface as "expiration missing on key k" on keys whose expiration never changed; 4 surfaces as a minimality failure on an untouched key.

## 12. Tier + category

- Tier: Olympus. Difficulty mode: STANDARD (user answer at intake: "Which difficulty mode?" = "STANDARD").
- Category: feature-request (new public API + CLI command).

## 13. Predicted pass rate

30-40%. Levers stacked: 1 (one delta kernel drives creation, per-type deltas, TTL handling, CLI), 3 (misdirecting TTL losses), 4 (nil vs zero maps, LPUSH order). >=2 interdependent traps: 1+2+3 share the "TTL survives every write path" invariant; fixing TTL re-apply in the string path does not fix the emptied-collection path.

## 14. Quality gate

- [x] Repo understanding 5/5
- [x] Existing PR check 0 hits (commands above)
- [x] Closest approved problem opened (gpxpy-track-splits: domain-library analysis capability; test.sh shape)
- [x] Mode declared (STANDARD, explicit)
- [x] STANDARD recipe: one kernel driving >=2 surfaces, >=2 interdependent misdirecting traps, signature pinned, canonical form spelled out, floors met (effective LOC >=250)
- [x] Title verb-led, names subsystem
- [x] API surface complete
- [x] Canonical form stated
- [x] <=1 codebase-inferable requirement (RESP format of ToAOF)
- [x] Description plain prose, no headers/labels
- [x] Footprint on real files
- [x] Helper per behavior
- [x] 4-block test layout, scenario names
- [x] 5-axis coverage planned
- [x] Traps with contract sentence + catching test
- [x] Not pattern-followable (no existing diff/compare code)
- [x] Not in RULES features-already-used

## Phase 5 self-audit

- Bucket 1 hidden requirements: every test maps to a sentence (vocabulary, replay contract, minimality, regex, determinism, errors, CLI).
- Bucket 2 tone: plain prose.
- Bucket 3 pass on base: all new tests call DiffToAOF or `-c diff`, absent on base.
- Bucket 4 over-constraint: no exact command sequence pinned; replay semantics + stated minimality only.
- Bucket 5 size: floor cleared; no padding.
- Blind spots covered: default ordering (db 0), unstated inverse (none tested), reference vs copy (n/a).

Why this is not a duplicate: see feedback.md. Predicted iteration cycles: 2.
