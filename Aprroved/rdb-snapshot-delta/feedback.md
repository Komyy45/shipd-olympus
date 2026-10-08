Difficulty mode: STANDARD (user selected it explicitly at intake, 2026-09-25: "Which difficulty mode?" = STANDARD). Ceiling <=50%, design target 3-4/10, >=2 interdependent + misdirecting traps. Every other floor unchanged.

# rdb-snapshot-delta - feedback

Tier: Olympus. Repo: HDT3213/rdb (Go, Apache-2.0, 631 stars, last commit 2026-04-19).
BASE_COMMIT: 7ebe18a1ebef31cbcf1bd07744b47cd5d25fe7de

## Intake (2026-09-25)

- Repo: user deferred ("You pick"). Standing preference applied: brand-new repo never used in this workspace.
- Tier: Olympus. Mode: STANDARD (explicit). Domain: no preference.

## Repo pick log (autonomous, logged per skill Step 0)

Used-repo set built from the filesystem (all Task*/worktrees, */problems, problems/, rejected/, Aprroved/, Instructions/Aprroved/), 655 entries. `rdb` / `HDT3213` absent; `grep -rin` of Instructions/ for the repo: no hits.

Candidates screened and killed, with the gate that killed each:

| Candidate | Verdict | Gate / evidence |
|---|---|---|
| prettytable row/col span | dead | R3: #9 maintainer "that is not possible ... does not offer that kind of spreadsheet functionality" |
| pydot attribute scoping / strict graphs | dead | Gate 5 live workstream (#493 node-management redesign) + R3 (contributor points to networkx) |
| pretty-midi bar/beat positions (#119, owner-blessed) | dead | recency: last commit 2025-10-08, 12-month gate expires 2026-10-08, before review |
| antchfx/xpath | dead | Gate 5: fixes land almost daily (Sept 2026) |
| svgpathtools <use>/<symbol>/viewport flattening | dead | Gate 7b: #90 says a public fork's SaxDocument handles `use`; svgelements code posted in the thread |
| lmfit/uncertainties error groups (#70) | dead | Gate 7b: open PR #72 implements the tag-filtered error contribution kernel |
| pluggy before/after hook ordering (#705) | dead | R3: opened by maintainer Zac-HD 2026-07 "inclined to close this issue as wontfix" |
| traitlets observable containers (#922) | dead | duplicate of #557, contributor points to Spectate (external implementation) |
| traitlets computed/dependent traits (#486) | dead | derivative of rejected/let-go-reactive-cells (reactive computed cells, glitch-free waves) |
| glayzzle/php-parser PHP 8.4/8.5 syntax | dead | already merged (property hooks #1204, asymmetric visibility #1219, pipe #1164) |
| rdb hash-field-expiration decoding | dead | already supported (Redis 7.4 + Valkey 9) |
| exchange_calendars | dead | same class as rejected/pmcal-trading-time-engine |
| MidiTok, wfdb, pytransform3d | dead | env (network/torch) or checkout too large to clone in the screen budget |
| selfies, muspy, Pyverilog, h11, textfsm, dpkt, meshio | dead | recency gate |
| formulaic, greenery, automata, pokerkit (499), mahjong (491) | dead | under 500 stars |

Survivor: HDT3213/rdb, feature "diff two dumps into a replayable command stream".

Why rdb wins: 7.3k lines of Go, one module dependency family (sonic), no services, 2.3 MB checkout, deterministic fixture-driven tests (`cases/*.rdb`), solo maintainer who keeps adding analysis commands (hot key, prefix streaming, April 2026) so the feature class fits, code quiet for 5 months (not a firehose), niche domain (Redis snapshot tooling), not author-obvious.

## Exclusivity / philosophy (Gate 7b, 7c, 8)

- Canonical org: `gh api repos/HDT3213/rdb -q .full_name` = HDT3213/rdb (not moved).
- PRs + issues, all states, keywords diff / compare / delta / incremental / sync / migrate: zero relevant hits (PR#26 "space separated values" and PR#8 "go1.19" are unrelated).
- Branches: feat/memprofiler, feature/stream, github-actions, master. None is a diff capability (old memory profiler and stream decoding work).
- Sibling tools: redis-rdb-cli (Java) has a `diff` dump mode that prints text for Unix diff; it does not synthesize replayable commands, so the hard machinery (per-type command synthesis under Redis expiration semantics) is not publicly implemented.
- No maintainer comment declining diff/sync tooling.

## Why this is not a duplicate

Closest local items: `redka-bitmaps` / `redka-string-commands` (implementing Redis commands in a Redis-compatible server) and `rejected/let-go-reactive-cells`. This feature implements no Redis command; it compares two parsed snapshots and synthesizes a minimal command delta whose replay semantics are Redis's own (SET and HSET dropping expirations, a collection that loses its last member vanishing with its TTL, LPUSH reversing). Different repo, different language, different subsystem (snapshot analysis tooling, not a command engine).

## Environment notes

- Local `python` resolves to the WindowsApps shim, which takes ~80 s to start. Use `C:/Users/youss/AppData/Local/Python/pythoncore-3.12-64/python.exe` directly.
- No local Go: all builds and test runs go through Docker (`olympus-base-go`).

## Round 0 - authored and locally validated (2026-09-25)

Artifacts: meta.md (308 body words, 4 paragraphs, largest 99 words, ASCII), solution.patch (4 files: helper/diff.go NEW, helper/diff_collections.go NEW, helper/resp.go, cmd.go), test.patch (test.sh 100755, helper/snapdelta_4e9b17_test.go, cmd_snapdelta_4e9b17_test.go; 59 test functions, build tag `snapshotdelta`), Dockerfile (olympus-base-go, pinned go-junit-report v2.1.0, module cache in /tmp/gomod, a+rwX).

Size: 457 raw added / 322 human-effective (hook) across 4 files. Clears the sprint floor (250). Below the hook's 430 aspirational target; no padding added. (The hook's padding-floor of 39 is a Go artifact: it treats every line inside a function body as a wrapped continuation.)

Validation, all on a fresh clone at BASE, Go 1.26.3 (the olympus-base-go toolchain) and Go 1.25.7:
- base + test.patch: `test.sh base` exit 0 (49 cases), `test.sh new` exit 1 (59/59 failing, every body carries `undefined: helper.DiffToAOF`).
- + solution.patch: base exit 0 (49), new exit 0 (59/59 pass). Reverse order: same. Both patches reverse-apply to 0 dirty files.
- New-mode node IDs identical with and without the solution (59); zero overlap with base IDs; base IDs identical with and without the solution (49).
- Flakiness: base x3 and new x3 identical; stress 20x base + 10x new, zero failures.
- Harness drills: compile failure -> 59 named failures with the compiler error; panic mid-suite -> 57 cases reported, every failure body non-empty and carrying `panic: boom`; `--output_path <directory>` -> nonzero exit in both modes; one broken assertion -> exactly one failure with its message.
- leak_scan.py: CLEAN. gofmt/go vet clean on every touched file. No new comments except one doc comment on the exported `DiffToAOF` (repo convention).
- Docker: Docker Desktop on this machine shuts itself down after start (backend log: "electron processes have shut down"), so the image build was NOT run locally. Toolchain parity checked instead: olympus-base-go ships Go 1.26.3; bytedance/sonic v1.15.0 build tags allow up to `!go1.27`; the suite passes on 1.26.3 in WSL. verifyBuild on the platform is the first real image build.

Base-mode exclusions (test.sh, reasons inline; none touch the feature):
- TestFlameGraph, TestFlameGraphWithRegex: fixed port 18888, request races server start, the two servers collide and the panic kills the helper test binary (observed 3/4 runs).
- TestHotKeyList: unseeded math/rand input.
- TestToJsonWithRegex: line-by-line compare of JSON written from several goroutines (5/15 failures in full-suite runs, 0/10 alone).

Trap proof (mutation battery, each mutant = a natural wrong implementation, every one killed):
removals-before-additions (set/zset/hash each), SET not re-applying TTL, list rewrite losing TTL, LPUSH in natural order, HSET keeping field TTL, nil-vs-zero field-TTL maps, type change without DEL, all filters applied, unsorted members (determinism), databases in map order (3/3 runs), head growth treated as rewrite, key TTL ignored, PERSIST missing, fixed 6-digit score precision, streams not skipped, created hash without field TTLs, expired keys dropped.

Requirement coverage (description -> tests; every test maps back to a sentence):
| Clause | Tests |
|---|---|
| `DiffToAOF` signature, RESP like ToAOF | every helper test (strict RESP parser) |
| `rdb -c diff -o ... old new` | CommandLine, CommandLineRegex |
| replay from db 0 reaches new data (keys, dbs, types, values) | CreatesKeysOfEveryType, DeletesRemovedKeys, TypeChangeRecreatesKey, Databases, ChangesOnlyInLaterDatabase, SameKeyInSeveralDatabases, DatabaseEmptiedAndDatabaseAdded, BinarySafeData, ZSetExactScores, RealDumps, list/set/zset/hash tests |
| key + hash field expirations | CreatesKeysWithExpirations, TypeChangeKeepsExpiration, *ReplacedEntirelyKeepsExpiration, ListRewrite/ShrinkKeepsExpiration, Hash field TTL tests |
| absolute ms, never compared with the clock | PastExpirationsAreStillCompared, RealDumps |
| SET clears key TTL / HSET clears field TTL | StringValueChangeKeepsExpiration, StringValueChangeDropsExpiration, HashFieldValueChangeKeepsFieldExpiration, HashFieldChangedAndExpirationDropped |
| streams in either dump left out | StreamsAreLeftAlone, StreamsInNewDumpAreLeftAlone |
| identical dumps -> empty file | IdenticalDumpsWriteNothing, IdenticalDumpsLeaveEmptyFile |
| unchanged key never appears, any encoding | UnchangedKeysAcrossEncodings, PlainHashEqualsFieldExpiringHashWithoutExpirations, untouched checks |
| only-expiration change -> only PEXPIREAT/PERSIST | ExpirationOnlyChanges, ExpirationRemovedOnly, ExpirationAddedOnly |
| unchanged field/member never mentioned | SetMembersAddedAndRemoved, ZSetScoresAndMembers, HashFieldsAddedChangedRemoved, HashFieldExpiration* , ChangesAcrossEncodings |
| list grown at one end -> push exactly those | ListTail/HeadGrowth, ListSingleHeadElement, ListGrowthWithRepeatedElements, ListHeadGrowthThatLooksLikeTailGrowth |
| command vocabulary, no optional flags | replay model rejects anything else (every replay test) |
| byte-identical output | DeterministicOutput |
| regex narrows (either dump); other filters ignored | RegexNarrowsComparison, RegexDeletesMatchingKeysOnlyInOldDump, OtherFiltersDoNotApply |
| empty paths / missing dumps are errors | EmptyPaths, MissingOldDump, MissingNewDump |

Predicted pass rate (STANDARD target 3-4/10): ~30-40%. Independent-ish miss points: additions-before-removals (TTL loss on full replacement), list rewrite TTL re-apply, nil-vs-zero field TTL maps, filters passed through, map-order determinism.

Next: push to the platform, run the check chain in order (olympus-pipeline), then 10 Nova.

## Round 1 - similarity report response (2026-09-25)

The platform similarity check found two OLDER submissions on HDT3213/rdb, both rated **Adjacent** (clears): (1) a `-c diff` that writes a JSON change report (lengths, first_changed_index, streams ids/groups, regex+expiration+size filters, stdout default); (2) a `-c diff` JSON digest report with `-against before.rdb`, stream digests and heavy decoder validation. Named overlap: the `diff` CLI subcommand, plus behaviors any delta must have (unchanged keys omitted, empty output for identical dumps, absolute-ms expirations, db-then-key ordering).

User asked for complete distinctness. Changes (CLAUDE.md: a rename alone is cosmetic, so the rename is paired with a real behavioral difference):
1. Renamed to match the semantics: `DiffToAOF` -> `DeltaToAOF`, `-c diff` -> `-c delta`, files `helper/diff*.go` -> `helper/delta*.go`, internal `diff*` helpers -> `delta*`, test helper `sdDiff` -> `sdRunDelta`. meta.md now opens on the replay purpose (the commands a server needs to reach the new data), not on comparing dumps. The shared API named in the report is gone.
2. New behavior neither prior submission has: replay-safe batching. No command carries more than 100 elements, members or fields (field+value and member+score count once); bigger changes are split across several commands. New trap: LPUSH batches must be cut from the reversed head in order, so the batch holding the far end of the new head goes first; natural-order batches scramble the head.
3. Seven new tests (LargeListTailGrowth, LargeListHeadGrowth, LargeListRewrite, LargeKeysCreatedInBatches, LargeSetReplacedEntirely, LargeHashChanges, LargeZSetChanges); every test now also asserts the 100-item limit on every command.

Distinct from both priors on every axis the report lists: output (replayable RESP commands vs JSON), purpose (migration/catch-up vs inspection), streams (excluded vs compared), lists (incremental pushes vs lengths/index), hash field TTLs (HPEXPIREAT/HPERSIST vs a changed flag), filters (regex only vs regex+expiration+size), I/O (required -o, two positional dumps vs stdout / `-against`), batching (only here). Behaviors that stay shared are inherent to any delta (omit unchanged keys, empty output for identical dumps, absolute expirations); removing them would break the feature.

Re-validated (Go 1.26.3): 66 tests; base 49/49, new 66/66 fail without and pass with the solution, both apply orders, reverse-apply clean, IDs identical, base x3 + new x3 identical; drills pass (compile failure, panic, directory output path, broken assertion); leak scan clean. Mutation battery 22/22 killed, including `no_batching` (7 large-key tests) and `lpush_batches_natural_order` (LargeListHeadGrowth).

Size: 483 raw / 339 human-effective across 4 files. meta.md 342 body words, largest paragraph 99.

Cannot re-run the platform similarity check locally; re-run it after pushing.

## Round 2 - "Problem and tests are aligned" FAILED (interface information)

Finding: meta named HPEXPIREAT and HPERSIST but not their argument structure, while the replay model and the batch-limit check parse the `FIELDS numfields field...` form. Optional: name the `-regex` CLI flag.

Fix (description only; patches untouched, so no revalidation needed): paragraph 4 now states the Redis 7.4 forms `HPEXPIREAT key unix-time-milliseconds FIELDS numfields field [field ...]` and `HPERSIST key FIELDS numfields field [field ...]`, with numfields = number of fields that follow. Paragraph 5 (split off to keep paragraphs under 100 words) names the regex option as `-regex` on the command line and `helper.WithRegexOption` in the library. Checked against the reference (`fieldsCmds` emits exactly `key ms FIELDS n f...` / `key FIELDS n f...`) and the replay model (`fields(cmd, 3)` / `fields(cmd, 2)`).

meta.md: 387 body words in 5 paragraphs (60/99/86/91/51), ASCII, leak scan clean. Difficulty impact: none; the syntax is interface, not a trap (the traps are the TTL interplay, ordering, LPUSH batch order and minimality).

## Pipeline round 1 - challenge kh792edsv6b3g5xnswzc52rvs18f0q94 (2026-09-25)

Parity OK on entry (platform held the Round 2 bundle). Chain: band unmeasured (no rollout), verifyFairness triggered once -> FAIL: 3 tests "Not fair", 2 coverage suggestions, 2 partial requirements, 0 of 69 quality notes flagged.

Findings and fixes (TESTS ONLY, per the token rule; OFFICIAL-RUBRIC T5 for the unfair ones, TESTS.md FP Check for the coverage ones):
1. TestSnapshotDeltaCommandLine / ...CommandLineRegex pinned the exact command list, rejecting a valid `DEL a` + `SET a 2` for a changed string (the description never forbids deleting a changed key first). Now they replay the emitted commands over the old strings and assert the new data plus "unchanged / non-matching key never appears" (both stated).
2. TestSnapshotDeltaLargeHashChangesAreBatched forbade the VALUES of fields whose expiration changed; the never-mentioned rule only covers fields whose value AND expiration are unchanged. Fixture now keeps f150-f199 fully unchanged (same value, no TTL on either side) and asserts neither their names nor values appear.
3. Coverage "HPERSIST batching": new TestSnapshotDeltaLargeFieldExpirationRemovalIsBatched (210 fields keep values, lose all field TTLs; replay + the global 100-item check). Kills mutant fields_no_batching.
4. Coverage "regex union, new-only matching side": TestSnapshotDeltaRegexNarrowsComparison now includes `user:3`, matching only in the new dump; it must be created. Kills mutant regex_new_only_dropped.
5. Pre-emptive (same over-pinning pattern): two exact "one DEL" assertions relaxed to replay-verified deletion (StreamsInNewDumpAreLeftAlone relies on sdCheck; RegexDeletesMatchingKeysOnlyInOldDump replays and checks the key is gone).

Re-validated on Go 1.26.3: 67 tests, matrix green, both orders, ids identical, flakiness 3x identical; mutation battery 24/24 killed (relaxations lost no kills). test.patch pushed alone (md5 d7389047); solution 90f52ef4, Dockerfile fff8d006 unchanged; parity OK. No stored runs, so no replay pricing yet.

## Pipeline round 2 - verifyFairness again

Result: unfair 0, quality notes 0 of 67 flagged, 1 coverage suggestion ("HDEL batch boundary": the largest hash removal was 40 fields, so an implementation batching everything except HDEL passes) and the matching partial on the 100-item rule.

Fix (tests only, TESTS.md FP Check): audited every batched command for a test that exceeds 100 items on its own path. HDEL was the only uncovered one; HPEXPIREAT only exceeded 100 on the creation path. Added TestSnapshotDeltaLargeFieldRemovalIsBatched (260 -> 10 fields, 250 HDEL, TTL kept, kept fields never mentioned) and TestSnapshotDeltaLargeFieldExpirationAdditionIsBatched (150 unchanged fields all gain the same field TTL in the delta path). Mutants: hdel_no_batching killed by the first; fields_no_batching now killed by 3 tests.

69 tests; matrix + flakiness green on Go 1.26.3; leak scan clean; test.patch pushed alone (md5 b02bbeee), parity OK.

## Pipeline round 3 - verifyFairness again

Result: unfair 0, notes 0 of 69 flagged, 1 suggestion ("CLI handling of non-regex filters": only the helper path proved that `-size` / `-expire` / `-no-expired` do not apply to delta) with the matching partial.

Fix (tests only): TestSnapshotDeltaCommandLineIgnoresOtherFilters runs `rdb -c delta` with `-size 1~2 -expire anyexpire -no-expired` over 20+ byte string values without TTLs (each flag alone would drop every key if applied) and replays the output to the new data; the unchanged key never appears. Mutant all_filters now fails both the helper and the CLI test.

70 tests; matrix + flakiness green on Go 1.26.3; leak scan clean; test.patch pushed alone (md5 24e67b0d), parity OK.

## Pipeline round 4 - verifyFairness again

Result: unfair 0, notes 0 of 70 flagged; checker re-derived 20 requirements; 2 suggestions with matching partials:
1. "Stream exclusion outside database 0" (single_point): both stream tests were db 0 only. Fix: TestSnapshotDeltaStreamsInOtherDatabasesAreLeftAlone - a stream decoded from cases/stream_listpacks_1.rdb and re-encoded with the repo encoder (its stream writer is covered by core/stream_test.go) into db 3 (stream -> string) and db 5 (string -> stream), next to a changed key in db 3; neither stream key appears, the changed key does. New mutant streams_db0_only killed by it.
2. "CLI error-path coverage": the sentence "Empty paths and missing dumps are errors" read as a CLI promise, but the repo CLI only prints `error: ...` and pre-creates `-o` for every command, so a CLI assertion would pin printed text (OFFICIAL-RUBRIC T7). Per the ladder's "re-scope the sentence" rung: meta.md now says "`DeltaToAOF` returns an error when a path is empty or a dump is missing" - a smaller promise fully enforced by EmptyPaths / MissingOldDump / MissingNewDump. Description edit accepted because no rollout exists yet (nothing to re-evaluate).

71 tests; matrix + flakiness green on Go 1.26.3; leak scan clean; test.patch (b34b5c9a) and description (push_description.py, verified, 0 metadata lines) pushed; parity OK. meta.md 394 body words.

## Pipeline round 5 - verifyFairness again

Result: unfair 0, notes 0 of 71 flagged, 21 requirements; 2 suggestions + 1 test concern:
1. "CLI coverage across non-string and multi-database data": the CLI tests only used db-0 strings, so a shortcut CLI could pass. Fix: TestSnapshotDeltaCommandLineMatchesLibrary builds dumps with a string+key TTL, a list, a hash with field TTLs and key TTL (db 0) and a set and zset (db 2), and asserts `rdb -c delta` writes byte-for-byte what `helper.DeltaToAOF` writes. meta.md paragraph 1 now says the command line form "writes exactly the same file", so the assertion is prompt-stated. Mutants: cli_drops_options (killed by CommandLineRegex), cli_separate_path (killed by MatchesLibrary + CommandLineRegex).
2. "Determinism under additional modes" + concern overfit_single_point on TestSnapshotDeltaDeterministicOutput ("sampled on one fixture"). Fix: TestSnapshotDeltaDeterministicAcrossModes repeats the 5-run byte comparison on a regex-filtered pair (12 matching/non-matching set+hash pairs with field TTLs), a pair differing in encoding and content (compact vs wide dump), and a multi-database pair with type changes, deletions, field-TTL changes and a stream. unsorted_members and db_map_order now each fail it too.

73 tests; gofmt/vet clean; matrix + flakiness green on Go 1.26.3; leak scan clean; meta.md 398 body words (5 paragraphs, max 99); test.patch 9faa4743 + description pushed; parity OK.

## Pipeline round 6 - verifyFairness again

Result: unfair 0, notes 0 of 73 flagged, 18 requirements; 1 suggestion ("Additional cross-encoding equality pairs": integer/embedded strings and more compact list/hash/zset representations should give zero bytes too).

Fix (tests only): TestSnapshotDeltaUnchangedDataAcrossRealEncodings decodes all 31 data-only dumps in cases/ (written by real Redis: listpack, quicklist, quicklist2, intset 16/32/64, ziplist lists/hashes/zsets, zipmap, hashex, listpackex, zset2, integer-encoded and LZF strings, multiple databases, expiring keys), re-encodes the same data with the repo encoder twice (default compact; wide + EnableCompress), and asserts zero commands in both directions for each pair. Mutants encoding_matters (compare GetEncoding) and nil_vs_zero_maps both fail it.

ENVIRONMENT INCIDENT: C: reached 0 GB free, which put WSL's root filesystem into read-only / I/O-error state (and likely explains Docker Desktop shutting itself down earlier). Freed 1.5 GB by deleting only this session's scratchpad clones/venvs (agentA-D, sp, unc). WSL still needs `wsl --shutdown` to recover - left to the user because it stops every WSL session on the machine. Validation moved to a portable Windows Go 1.26.3 in worktrees/_gotool with GOCACHE/GOMODCACHE/GOPATH/TMP all on E:.

74 tests (Windows Go 1.26.3): base 49/49, new 74 fail without / pass with the solution in both orders, ids identical, no base overlap, base x3 and new x3 identical; apply+reverse leaves 0 dirty files (inside the matrix run one leftover `tmp` dir remains because a base test's RemoveAll cannot delete an open file on Windows - environment artifact, 0 under WSL earlier); gofmt/vet clean; leak scan clean; test.patch 09174f9a pushed; parity OK.

## Pipeline round 7 - CHAIN COMPLETE (2026-09-25 22:15)

All seven checks green and fresh together, each triggered exactly once this round:
- verifyFairness: "All hidden tests are fair." 22 requirements all covered, 0 suggestions, 0 unfair, 0 concerns, 0 of 74 quality notes flagged.
- solutionQuality: PASS, code_quality 3, comprehensiveness 3, issues 0.
- descriptionQuality: PASS, 0 blocking / majors / minors / unanchored formatting.
- taskQuality: 8 pass, 0 fail, 0 uncertain.
- verifyTests: base passes, 74 new tests fail on the clean repo.
- verifySolution: p2p 49, f2p 74, Harbor oracle passed.
- verifyFlakiness: 6 runs each with test.patch and test.patch+solution consistent.

Artifacts at completion: test.patch 09174f9a, solution.patch 90f52ef4, Dockerfile fff8d006, description b85d2b2b (parity OK). The Dockerfile built on the platform (verifyTests/verifySolution ran in it), closing the "never built locally" gap.

Remaining, UI-only (CLI cannot trigger them): prechecks -> Scope Gate -> 10-Nova rollout -> FP check -> Auto Review 2-3x (fix the union). Target 3-4/10 (STANDARD, ceiling 50%).

## Batch 1 tune round (local only, NOTHING pushed - user instruction: no description change, no platform action without confirmation)

Batch: 10 Nova, platform rate 7/10 (70%), over the STANDARD ceiling. Per-run report supplied by the user for two runs:
- Nova 7: FP flag from judge #2 only ("empty-list shrink emits LTRIM 0 -1 and leaves the old list"); adjudicator and judge #1 failed on an API limit, so it was never reviewed.
- Nova 3: genuine pass with a judge dissent (judge-c): old module key replaced by a list gets RPUSH with no DEL.

Nova 7 investigation (FALSE_POSITIVES.md method: reproduce before fixing): exhaustive probe of every old/new list pair up to length 4 over {a,b} (incl. empty old lists, with and without TTL) on Nova 7 + our suite: 0 failures; empty new/old list probes emit the same commands as the reference. The `LTRIM 0 -1` branch needs commonSuffix == len(old), which the earlier suffix-growth check makes unreachable. Verdict: not reproducible. Hardened anyway (test-only): TestSnapshotDeltaListReplaySweep replays all 900 non-empty list pairs (len 1-4, {a,b}) with and without TTL in one test (no subtests, so no id explosion). Kills nobody in the batch; Nova 7 still passes.

Nova 3 dissent (tune step 3b; the rate was over the ceiling, so dissent resolution is in scope): reproduced. Decoder yields model.ModuleTypeObject whose type is the module name. TestSnapshotDeltaModuleKeysMakeWayForNewData writes raw module-type-2 values (the encoder has no module writer; decoder reads but does not verify the CRC) and checks, via the replay model (module keys seeded as opaque values, so WRONGTYPE fires), that an old module key replaced by a list with a TTL, an old module key replaced by a set in db 2, and an old module key absent from the new dump all end at the new data, and that an unchanged module key never appears. No description change: the contract already demands exact replay for every key and names streams as the only exclusion. Only representable new values are asserted (a module in the NEW dump cannot be produced by any allowed command).

Replay against the 76-test candidate suite: **1/10** (only Nova 7 passes). The module test alone kills 6 of the 7 platform passers (2, 4, 6: WRONGTYPE; 3, 8, 10: DeltaToAOF errors on the unknown type). Without it the rate stays 7/10.

Fuzz differential (HARDENING 3c, throwaway, 150 fixed seeds): reference and all 7 passers have 0 failures, i.e. apart from modules the passers are genuinely correct on the stated contract. The module test is therefore the ONLY discriminator available without touching the description.

RISK FLAGGED TO USER: a single test that 6 of 7 passers miss for the same reason is a universal miss (PRINCIPAL-REVIEWER-RUBRIC #4 "if agents keep failing on the same thing, it's a prompt issue"), and modules are not mentioned in the description (OFFICIAL-RUBRIC T5 risk). The platform FP adjudicator also ruled this dissent out of scope. Test Quality may flag the test on the next check run; the fix for that would be a description sentence, which the user has ruled out. Decision left to the user.

Local artifacts now: test.patch = 76 tests (not pushed); solution.patch unchanged (90f52ef4); description unchanged.

User chose to keep the module test (no description change). Local gates on the 76-test patch before pushing: base+test = 49 base pass / 76 new fail; +solution = 49 / 76 pass; reverse order the same; base x3 and new x3 identical. The only leftover after a test run is helper/tmp/, written by upstream base tests. Pushed test.patch only (fc5e9bbd); parity IDENTICAL on all four artifacts. Ran the chain from verifyFairness.

verifyFairness on fc5e9bbd (76 tests): NOT green. One coverage suggestion [single_point] "CLI/library equivalence beyond one corpus" (a CLI that drops -regex or differs on zero output would still pass the single byte-equality test), and requirement "named library API + CLI file exactly the library output" was PARTIAL. No unfair tests, 0 of 76 quality notes flagged; the module test drew no concern. Fix (test-only, per the pipeline skill step 4 and TESTS.md): TestSnapshotDeltaCommandLineMatchesLibraryWithRegex (CLI -regex vs WithRegexOption byte-equal on the rich dumps, and the filtered output must differ from the unfiltered one) and TestSnapshotDeltaCommandLineMatchesLibraryForIdenticalDumps (both write an empty file). Mutant check: a CLI that drops the options fails the new regex test. Priced by replay: still 1/10 (Nova 7 passes 78/78). Validation matrix and 3x flakiness clean. Pushed test.patch 8df49c5c, parity IDENTICAL, re-ran the chain.

Chain on 8df49c5c: verifyFairness GREEN (21 reqs, 0 suggestions, 0/78 notes flagged), solutionQuality GREEN (3/3, 0 issues). descriptionQuality PASS with one presentation-only minor (tone): "however either dump encodes it" in P3; suggested rewrite "...regardless of its encoding in either dump". The same description had 0 minors in the earlier run. User instruction: do not fix it, resume. Left as is; taskQuality and the three mechanical checks triggered by hand in order (the chain script stops on any non-green stage).

Result (2026-09-26 00:07): all seven fresh on test 8df49c5c / solution 90f52ef4 / Dockerfile fff8d006 / description b85d2b2b. taskQuality GREEN (8/0/0), verifyTests GREEN (78 new fail on clean repo), verifySolution GREEN (p2p 49, f2p 78, Harbor oracle passed), verifyFlakiness GREEN (6x consistent). Only open item: the descriptionQuality presentation-only tone minor, left unfixed per the user. Local replay rate 1/10 (Nova 7). Next: prechecks -> Scope Gate -> 10-Nova rollout -> FP check -> Auto Review (UI).
