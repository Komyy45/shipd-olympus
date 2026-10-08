# Deep-brainstorm candidate pool (2026-07-20) — fresh stateful-engine repos with non-recallable invariants

Produced by 5 parallel domain researchers + direct probing. All gate-verified (>=500 & <=5000 stars, permissive OSI license, pure-language/no-C-bindings, active source commit <12mo, not archived, fresh-to-corpus). Ranked within tier by hard-not-recallable difficulty x tooling x cold-not-firehose. Use this shortlist for the next hard Olympus instead of blind search.

## TOP TIER (strong hard-not-recallable shape)
- **cedar-policy/cedar** (Rust, 1605*, Apache) — S6 analyzer-missed: evaluator (exhaustive match, forced) + static validator with CAPABILITY-TRACKING type lattice (separate consumer nothing points at). STRONGEST wall. RISK: firehose (commits daily -> cold-not-live gate) + 118k-LOC core + Rust tooling.
- **onflow/cadence** (Go, 547*, Apache) — linear/affine resource types (move-once, exactly-once destroy) across sema type-checker + interpreter = dual-consumer + a genuine trained blind spot. RISK: 243k-LOC codebase (too big to author fairly in budget).
- **google/go-jsonnet** (Go, 1841*, Apache, COLD 2026-03) — S6: eval + in-repo linter constraint-graph type-inference; a new builtin/value-kind must be typed by the linter (the wall). IDEAL shape+tooling+cold BUT a pre-existing Olympus/worktrees/go-jsonnet clone (touched; no problem shipped) -> excluded by fresh-repo mandate unless user OKs.

## SECOND TIER (real dual-path / invariant, easier tooling or niche)
- **pydoit/doit** (Python, 2074*, MIT, cold 2026-02) — up-to-date engine multi-path chokepoint: MD5Checker short-circuits on mtime WITHOUT reading the file, so naive md5-each-run diverges from the cached DB-state path; result_dep chains on another task's saved result-hash. RISK: mature (F2P needs a real gap); checker additions can be pattern-followable.
- **nooga/let-go** (Go, 524*, MIT, active) — Clojure bytecode VM: closure capture over loop/recur locals with in-place tail rebinding (upvalue box-on-capture vs recur slot overwrite) threaded through compiler slot-alloc + VM upvalue + tail-call. Genuine DOING blind spot. RISK: 524* borderline, Clojure-niche.
- **tach-org/tach** (Rust, 2771*, MIT) — monorepo module-boundary "closed layers" interval-closure invariant + RootModuleTreatment. Non-recallable product semantics.
- **JamieMason/syncpack** (Rust, 2073*, MIT) — version-range election preserving range-format/workspace-protocol; workspace:*/catalog: not comparable as plain versions.
- **pyeventsourcing/eventsourcing** (Python, 1680*, BSD-3) — DCB (Dynamic Consistency Boundary) optimistic-concurrency-over-dynamic-query. RISK: in-memory DCB recorder is only 178 LOC + trivial set-logic matching = too-easy + under-floor (VETTED OUT).
- **Hans-Halverson/brimstone** (Rust, 1313*, MIT) — from-scratch JS engine + compacting GC: generator throw/return into a suspended frame in try/finally (completion-record precedence + moving-GC pointer fixup). Very hard. RISK: pinned nightly Rust + very unsafe GC.
- **salsa-rs/salsa** (Rust, 2906*, Apache) — incremental recomputation invalidation (red-green). RISK: proc-macro framework (fair behavioral feature harder) + firehose.

## DEAD (found but disqualified)
- gorules/zen: ALREADY USED (zen-hit-policies, zen-table-verification).
- fjall-rs/fjall, surrealdb/surrealkv: read-your-own-writes-across-iterators = DERIVATIVE vs delivered nutsdb-txn-collection-visibility.
- nakabonne/tstorage: IN-FLIGHT (local active clone).
- RoaringBitmap/roaring: already used. lindb: cold main + distributed harness.
- >5k saturated: openfga(5461), ory/keto(5374), spicedb(6875), typespec(5799), ristretto(6969).
- license: moon/cargo-make/rqlite/marcboeker-go-duckdb (C bindings), permify/wa-lang(AGPL), go-memdb/hcl/philippgille-chromem/indradb(MPL), flipt/bento/quickfix(NOASSERTION source-available), diamond-types(no license).
