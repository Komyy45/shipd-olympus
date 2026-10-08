# Dead-Pick Index (quarantined in `rejected/`)

Human-readable index of shelved picks and WHY. A candidate matching an entry here is dead before authoring - dedup against `rejected/` at pick time.

## deal-exception-flow (SHELVED similar_idea - 2026-09-25, SAME-REPO prior art, pre-submit)

- Repo/feature: life4/deal (Python, MIT, 915 stars), base `751c0a7e`. Linter exception flow: the
  shared `traverse()` stops skipping `try` bodies, raised exceptions route to the first matching
  handler, bare/named re-raise, `finally` jumps drop exceptions, `contextlib.suppress`, a module class
  hierarchy for handler matching and a hierarchy-aware `CheckRaises`, per-module call summaries to a
  fixpoint. Fully built and validated: 324 human-effective / 8 files, 95 tests all failing on base,
  base 1029/0 in Docker, 23/23 mutants killed, 11k-module CPython oracle clean.
- Death class: **SIMILAR IDEA against another author's submission on the SAME repo** (platform
  similarity report, verdict `similar_idea`). Shared: try-body walking, handler matching, re-raise,
  finally jumps, `contextlib.suppress`, subclass-aware raises check. Our extras (except*, context
  manager swallowers, deeper call summaries) did not change the verdict.
- REUSABLE LAW: **"make the static analyzer understand try/except" is the first feature anyone
  reaches for on a contract/exception linter.** deal's linter visibly skips `try` bodies, which is
  exactly what makes it an obvious pick. Before building flow analysis for a construct the tool
  ignores, assume another author found the same gap.
- Pivot that replaced the core: `Task105/problems/deal-static-invariants` (new DEL014 rule that
  checks `@deal.inv` class invariants by tracking known attribute values through each method). No
  exception modelling, no shared API; only the repo is reused. deal itself is NOT burned.
- Artifacts: `../rejected/deal-exception-flow-SIMILAR-IDEA/` (complete set; died on similarity only,
  never submitted).

## clarabel-relative-entropy-cone (REJECTED publicly-solved 2026-08-24 - NAMED-MATH-OBJECT, port-of-reference RECURRENCE)

- Repo/feature: `oxfordcontrol/Clarabel.rs` (Apache-2.0, Rust, cold cone directory), base `b6aa0421`.
  `RelativeEntropyConeT(n)` added to `SupportedConeT`: a nonsymmetric cone with dual barrier,
  gradient, arrow-structured dense Hessian, the CONJUGATE primal gradient by Newton from below, a
  damped-Newton central point, packed KKT block, dimension validation, reporting, serde, plus the
  Python and Julia bridges.
- Built end-to-end and FULLY validated: 13 files, 644 raw / **368 human-effective** (451 under the
  platform's braces-kept counter), 28 Rust tests + 5 Python checks, base suite 178 green in BOTH
  states, both patch orders apply and reverse cleanly, 3x deterministic per cell, new-mode ID set
  identical with and without the solution, meta 170 words pure ASCII. Auto Review reached
  Description 3/3 and Solution & Code 3/3. NOT a quality, fairness, LOC or flakiness failure.
- Death class: **PUBLICLY-SOLVED / port-of-reference.** Scope Gate Blocker, NON-contestable.
  `jump-dev/Hypatia.jl` `src/Cones/epirelentropy.jl` ("Epigraph of vector relative entropy cone of
  dimension `dim`") has implemented the SAME cone for years, supplying central initialization,
  primal and dual feasibility, gradient, Hessian, inverse Hessian and third-order derivatives - the
  majority and hardest part of the task. What remains is adaptation to Clarabel's trait shape and
  API wiring.
- **ROOT CAUSE: this is a RECURRENCE of a law already written in this file**, not a new class - see
  `turf-antimeridian-split` ("if you can validate a feature by porting a reference implementation,
  the feature is by definition NOT exclusive") and `gix-interpret-trailers` ("a faithful port of ANY
  documented reference implementation is a DEAD class"). The tell was inside my own DESIGN.md: the
  barrier and its conjugate were derived from the published literature (Chandrasekaran and Shah;
  the MOSEK modeling cookbook). Exclusivity searching was thorough but scoped WRONG - canonical org,
  PRs, issues, branches, maintainer philosophy and post-base commits were all checked inside
  Clarabel, and the SIBLING SOLVER ECOSYSTEM was never searched at all.
- **REUSABLE LAW (new pick-time gate, see `PICK-FILTER.md` Gate 7c): a NAMED MATHEMATICAL OBJECT is
  publicly-solved BY DEFAULT.** Cones, decompositions, transforms, distributions, kernels, norms,
  factorizations - if the thing has a name in the literature, some sibling library in the same
  domain already implements it, and the target repo's absence of it is not exclusivity. Search the
  DOMAIN by the object's MATHEMATICAL name, not the target repo's API name: for a solver cone that
  means Hypatia.jl, SCS, ECOS, MOSEK, CVXPY/cvxpy atoms, JuMP; the analogue exists for every
  numerical, geospatial, crypto and format domain. **"The adaptation is the hard part" is
  pre-rebutted**, exactly like "the PR is only a draft" - the reject is existence-based.
- Difficulty was never the problem and does not save it: 0 of 2 platform agents passed (both 26/28,
  both pairing the dual barrier with a non-conjugate primal barrier). A publicly-solved reject is
  immune to difficulty evidence.
- Artifacts kept intact at `../rejected/clarabel-relative-entropy-cone-PUBLICLY-SOLVED/`. Two pieces
  are reusable host-agnostically: (1) a **hermetic pyo3 harness** - `cargo build --features python`,
  copy the cdylib next to a runner as `clarabel.so`, import it, with a five-line duck-typed CSC shim
  standing in for a scipy matrix, so a Python API is covered with NO numpy/scipy/pytest/maturin and
  no network (needed because `extension-module` makes a `--features python` test binary unlinkable
  on Linux and the binding module is `pub(crate)`); (2) the **second-testsuite splice** - emit a
  separate `<testsuite>` and insert it before the closing tag of `cargo2junit` output, with source
  enumerated names on failure so the ID set is stable in every state.

## libcst-control-flow-metadata (SHELVED 2026-08-17 — LICENSE-LABEL class, NEW death class)

- Repo/feature: `Instagram/LibCST` (MIT, 1936 stars, Python, genuinely cold — real code changes
  months apart). Net-new `ControlFlowProvider` / `JumpTargetProvider` / `BindingStateProvider`
  metadata providers plus a `RemoveUnreachableCodeCommand` codemod: statement reachability, exit
  sets, jump-target resolution, and a definite-assignment dataflow with a loop fixpoint.
- Built end-to-end and FULLY validated: 675 human-effective / 938 raw across 4 files, 109 tests,
  F2P 109/109 (as 109 individual JUnit nodes, not one collection error), base suite 2141 green in
  BOTH states, both patch orders apply and reverse cleanly, 3x deterministic, `flake8 libcst`
  exit 0 under the repo's `max-complexity = 12`, meta 461 words pure ASCII. Two CPython
  differential oracles fuzzed to **zero mismatches** over ~13,800 control-flow and ~4,400 binding
  snippets. NOT a quality, difficulty, fairness, exclusivity or LOC failure.
- DEATH CLASS: **the platform precheck could not SPDX-match the license.** It returned
  `"license": "noassertion"` with "may be rejected in review". LibCST *is* MIT — `LICENSE` line 1
  says "All contributions towards LibCST are MIT licensed", `pyproject.toml` carries
  `License :: OSI Approved :: MIT License`, and all 12 carve-out files (11 PSF-2.0 under
  `libcst/_parser/**` + `native/`, 1 Apache-2.0 `_add_slots.py`) were untouched by the patch. But
  GitHub's classifier cannot match a `LICENSE` that opens with prose, so the label stays
  `NOASSERTION` and the risk is not contestable by the author.
- **REUSABLE LAW (new pick-time gate, cheapest lethal check there is): the license LABEL is the
  gate, not the license TEXT.** Run it at PICK time, before reading a single source file:
  ```bash
  gh api repos/OWNER/REPO -q '.license.spdx_id'
  # must be one of: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD, Unlicense, CC0-1.0
  # NOASSERTION / null / "Other" = PICK-TIME REJECT, however permissive the actual text is
  ```
  A repo whose LICENSE prepends prose, dual-licenses a handful of files, or bundles a second
  license file will read as `NOASSERTION`. Known-affected and therefore dead for picking:
  `Instagram/LibCST`, `davidhalter/jedi`, `USEPA/WNTR`, `OpenMDAO/OpenMDAO`,
  `materialsproject/pymatgen`, `stumpy-dev/stumpy`, `bashtage/arch`, `prettytable/prettytable`.
- Artifacts were kept at Task63/problems/libcst-control-flow-metadata, no longer on disk (all five deliverables
  plus DESIGN.md and both tracking files). Reusable regardless of host: the two CPython
  differential oracles (union-over-condition-assignments for exit sets; UnboundLocalError
  all/some/none for binding states) — that harness is the expensive part and is host-agnostic.
- Sibling law: the licensing twin of `risinglight-zonemap-statistics` (Env-Quality offline
  buildability) — both are submission-INDEPENDENT platform gates that no artifact quality can
  influence, and both must be checked at PICK time.

## geo-polygonize (REJECTED plagiarised/derivative - 2026-08-17, NAMED-STANDARD-OPERATION magnet)

- Repo/feature: georust/geo (MIT OR Apache-2.0, 1912 stars, Rust), base `c7ca7a72`. A `Polygonize`
  trait recovering the areas a set of noded line strings encloses, returning `polygons`, `dangles`,
  `cut_edges` and `invalid_ring_lines`, with hole nesting to the innermost enclosing ring and a pinned
  canonical output form. Fully built and validated: 470 human-effective LOC over 6 files, 84 hidden
  tests (84/84 fail on base via a per-test synthetic JUnit fallback, 84/84 pass with the solution),
  repo suite 1291 cases green apart from 3 pre-existing host-float failures, both patch orders clean
  and reversible, 4x/3x deterministic, 8/8 mutation probes caught, and **2300 fuzz cases against GEOS
  3.13.1 with zero mismatches**.
- Death class: **DERIVATIVE / PLAGIARISED at submit.** Not a quality failure - every gate this repo
  tracks was green, including the ones that usually kill picks (exclusivity: `polygonize`,
  `polygonizer` and `linemerge` returned ZERO hits across all georust/geo PRs and issues in every
  state, and all 30 branches were enumerated).
- THE ACTUAL CITED PRIOR ART (similarity report, 2026-08-17): **TWO older submissions on THIS repo both
  add a `Polygonize` trait to geo.** (1) rated *Adjacent* - same API surface and diagnostics but it
  performs FULL NODING, splitting at crossings/touches/overlaps. (2) rated **DERIVATIVE at 86%
  confidence** - and it is the SAME DESIGN as ours: already-noded input, endpoints-only nodes,
  consecutive-duplicate collapse, cascading degree-one dangle pruning, minimal face-ring extraction,
  CCW shells / CW holes, hole assigned to the innermost containing shell, and a result container
  exposing polygons plus dangles / cut edges / invalid ring lines. Two other authors reached the same
  capability independently, and one reached the same architecture.
- ⭐ THE DECISIVE LESSON, in the checker's own words: our "meaningful differences" were listed and then
  dismissed as **"extensions/trimmings rather than a different core behavior"**. The differences it
  named - coincident/duplicate-edge detection, canonical winding, lexicographically-smallest ring
  start, global polygon/hole ordering - are EXACTLY the work added late to clear the effective-LOC
  floor. **Scope added to clear a LOC floor is the scope most likely to be dismissed as incremental**,
  because it sits around the core instead of changing it. Nth confirmation of "you cannot out-add a
  shared core" (let-go-reactive-cells, ytt-schema-open-maps, trimesh-manifold-editing,
  fjall-durable-checkpoints, pyparsing-incremental-streaming).
- WHY IT DIED ANYWAY, and the pick-time signal that was available and ignored: **polygonization is a
  NAMED STANDARD OPERATION.** It ships as `Polygonizer` in JTS, `GEOSPolygonize` in GEOS,
  `shapely.ops.polygonize`, `ST_Polygonize` in PostGIS and `polygonize` in turf. The author's own
  DESIGN.md § 13 wrote down the risk verbatim - "polygonization is a documented operation, so the
  ~60% documented-spec ceiling applies" and "named standard op -> derivative magnet risk" - and shipped
  regardless because in-repo exclusivity was clean. **In-repo exclusivity says nothing about the
  cross-author corpus.** The similarity check compares against every prior submission in the whole
  pipeline, and a capability with an entry in five different geometry libraries is a capability every
  author mining a geometry library reaches for.
- REUSABLE LAW (sharpens the Pynite "textbook analysis mode" law and the pyparsing "capability every
  parser library is missing" law into one pick-time test): **if the feature has a NAME in a
  competing library, it is a derivative magnet - the name IS the collision.** Before scope-locking,
  ask "does this capability appear as a documented function in JTS / GEOS / shapely / PostGIS / turf /
  the equivalent reference set for this domain?" If yes, the pick is dead however clean the in-repo
  PR/issue/branch scan is. What survives is an INVENTED, repo-specific engine wrinkle that no
  competing library has a name for. Zero GitHub hits is necessary but nowhere near sufficient.
- SECOND LESSON: the strength of the artifact is a trap. A 2300-case zero-mismatch external oracle,
  8/8 mutation probes and a clean 470-eff LOC count made the pick FEEL safe and drowned out the
  derivative signal the author had already written down. Quality checks cannot rescue a taken
  capability class - resolve the class question BEFORE building, because none of the build effort
  transfers.
- Artifacts: `../rejected/geo-polygonize-DERIVATIVE/` (full 5-deliverable set + DESIGN.md, feedback.md,
  eval-results.md). Funnel evidence for the five repos rejected ahead of geo was in Task64/PICK-FUNNEL.md (no longer on disk).

## pyparsing-incremental-streaming (REJECTED derivative 90% - 2026-07-30, SAME-REPO prior art)

- Repo/feature: pyparsing/pyparsing (MIT, 2478 stars, Python), base `d3388aaf`. Incremental parsing:
  `StreamParser` / `StreamScanner` / `StreamTransformer` with `feed`/`close`, plus iterable-of-pieces
  support in `parse_string`, `scan_string`, `search_string`, `transform_string`, `split` and
  `parse_file`, driven by a probe that records how far a match attempt read so a result is withheld
  while more text could change it. Fully built and validated: 323 human-effective LOC over 3 files,
  116 hidden tests (116/116 fail on base, 116/116 pass with the solution), repo suite 2168 green,
  Docker 6-cell green offline non-root in both patch orders, 3x deterministic, 13 mutation-proven
  traps (35 / 28 / 16 top three), 2940 fuzz cases against the in-repo oracle with zero mismatches,
  and it cleared Test Fairness (after 2 fixes), Solution Quality (after 1 fix) and four rounds of
  coverage suggestions.
- Death class: **DERIVATIVE, 90% confidence, against an OLDER submission on the SAME repo.** The
  prior author added `ParserElement.create_parse_session` - a feed/status/finish session for chunked
  input, with a `ParseNeedsMore` sentinel and a regex-liveness walker. The checker listed the shared
  core outright: end-of-input-aware handling in `ParserElement._parse`, the same
  `Literal`/`Keyword`/`CaselessLiteral`/`_SingleCharLiteral` partial-match changes, the same
  regex/`QuotedString` "a non-match at the buffer end may still match" rule, the same
  `SkipTo`/`Word`/`White`/`CharsNotIn` run-off-the-end handling, and the same three behaviours
  (any chunking gives the whole-text result, locations count from the start of the stream, nothing is
  reported while more input could change it).
- WHY THE EXTRA SCOPE DID NOT SAVE IT: the streaming scanner and transformer, the five iterable entry
  points, the laziness contract and the different API shape were all acknowledged and then dismissed
  in one sentence - "additive rather than a new behavioral slice". This is the fifth confirmation of
  the law: **you cannot out-add a shared core** (see let-go-reactive-cells, ytt-schema-open-maps,
  trimesh-manifold-editing, fjall-durable-checkpoints). Redesign the core or pick again; adding
  surface around a taken core is not a redesign.
- REUSABLE LAW (the new one): **"incremental / chunked / streaming parsing" is a taken capability
  class on parser libraries, and pyparsing itself is now triple-mined.** The same similarity report
  showed three other pyparsing candidates - our own approved `enumerate_parses`, a contextvar-backed
  parse-session isolation submission, and this chunked-session one - plus Parsimonious error recovery
  and a lark `parse_stream`. Treat pyparsing core as saturated, and treat "make parser X incremental"
  as a taken shape on any parser library. The pick-time signal that was available and ignored: a
  capability every parser library is missing is a capability every author reaches for.
- SECOND LESSON: same-repo precedent cuts both ways. mtail x2 and starlark-go x2 were used to justify
  a second pyparsing submission, but those pairs partition by SUBSYSTEM. Here the partition argument
  was against our own approved sub (enumeration vs streaming, which the checker did rate distinct) -
  and the killer was a third-party submission the local dedup pass could not see. Judging the
  partition only against our own corpus is judging half the field.
- Artifacts: `../rejected/pyparsing-incremental-streaming/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated, cleared every graded check except this one, never got a batch).

## cadence-mapped-accessor-functions (REJECTED 2026-07-29 - publicly-solved / MAINTAINER-REMOVED capability)

- Repo/feature: onflow/cadence (Apache-2.0, 548 stars, Go), base `2c89314944da233b79061888d74689c2d10cb3ff`.
  Entitlement mappings on functions: `access(mapping M) fun f(): auth(mapping M) &T`, where a call
  projects the receiver reference's authorization through the mapping onto the returned reference,
  statically and at run time. Fully built and validated: 335 human-effective LOC (476 under the
  platform counter) over 13 files, 45 hidden test nodes (45/45 fail on base, 45/45 pass with the
  solution), whole repo suite 30763 cases green with the solution, offline non-root Docker, meta 482
  words ASCII.
- Death class: **PUBLICLY-SOLVED / maintainer-removed**, Scope Gate, TWO blockers, non-contestable.
  (a) Cadence had `auth(mapping ...)` and DELETED it - commit `78926595` "remove support for auth
  mapping" removed exactly the semantic + interpreter machinery for substituting mapped
  authorizations and carrying them through bound invocations, i.e. the core this task rebuilds.
  (b) Commit `6c3d9344` "forbid mapping access modifier on non-field members" then added the
  restriction the task lifts. The feature is not an unrequested generalization; it is a reversal of
  two deliberate maintainer decisions.
- ROOT CAUSE OF THE MISS - **a new gate, and the cheapest one there is.** The pick-time checks that
  ran were: canonical-org PR search by feature class (clean), issue search (clean, and the ABSENCE of
  any issue was read as "unrequested therefore exclusive"), maintainer-philosophy scan of open and
  closed ISSUES (clean). What never ran was a search of the COMMIT HISTORY. The restriction I set out
  to lift has its own error type, `InvalidNonFieldMappingAccessError`, and one command finds its
  origin:

  ```bash
  git log --oneline -S "may only be used on fields" -- sema/errors.go
  # 6c3d934 forbid mapping access modifier on non-field members
  ```

  That is a two-second query against a shallow clone and it names the decision outright.
- REUSABLE LAW: **when the pick is "lift a restriction", `git log -S` the restriction's own error
  string or guard condition and read the commit that introduced it.** A restriction with a dedicated
  error type was deliberately WRITTEN by somebody; the commit message says whether it was a design
  decision, and a "remove support for X" commit in the same subsystem means the capability was tried
  and withdrawn. Corollary, and the inverted assumption that cost this build: **silence is not
  exclusivity.** No issue and no PR asking for a capability can mean it was already argued and
  settled in commits, not that nobody has thought of it. The absence of demand for something the
  engine visibly *almost* supports should read as a warning, not as a green field.
- SECOND LAW: this is the taplo / scriggo / dasel-multi-file family (maintainer-declined), reached by
  a different route. Those were caught by reading an issue's closing comments; this one was only
  reachable through commit archaeology because the decision was never litigated in an issue. Add the
  commit-history scan to the SIX-CHECK as a seventh check for any restriction-lifting pick.
- WHAT IS STILL WORTH REUSING: (a) cadence is a VERIFIED-GREEN offline Go host - `olympus-base-go` +
  `go mod download all` + `go build ./...`, whole suite 30763 cases in a few minutes with
  `--network none` as uid 1000, and the Dockerfile is in the artifacts; (b) the clean-F2P technique
  for a language repo - drive every hidden test through `test_utils.ParseCheckAndPrepare` and
  `sema_utils.ParseAndCheck` on Cadence source strings, so the base tree COMPILES the hidden package
  and each node fails at run time with a named JUnit node, no build-failure synthesis; (c) the
  vacuous-negative fix - five nodes asserting "this declaration is rejected" passed on base too,
  because base rejects the same programs for its own reasons; adding a VALID declaration of the new
  feature to each program makes the error counts diverge and restores F2P; (d) the trap shape, which
  is genuinely good and transfers: a value whose correctness depends on a per-invocation piece of
  context that must be carried from the call site into the callee and resolved at every site that
  reads a static type (seven of them here), where the natural single-field implementation is wrong
  only under nesting.
- Artifacts: `../rejected/cadence-mapped-accessor-functions/` (complete 5-file set plus DESIGN,
  feedback, eval-results; fully validated - died on exclusivity only, never got a batch).
  onflow/cadence itself is NOT burned for a feature that is not a reversal of a past decision.

## trustfall-folded-tags (REJECTED 2026-07-29 - OLD/ALREADY-DONE problem, user flagged)

- Repo/feature: obi1kenobi/trustfall (Apache-2.0, 2878 stars, Rust), base
  `b63cfc91a34ef52fd980c1a81980ab117a98d551`. Two `@fold` limitations named in the repo's own
  `spec.md`: a `@tag` captured inside a fold usable outside it as a list (one list level per fold
  crossed, sibling-fold import, nonexistent-optional vs empty-fold), and `@recurse` on a folded
  edge. Built and validated: 352 human-effective over 11 source files, 42 hidden tests (42/42 fail
  on base, 42/42 pass with the solution), repo suite 875 -> 877 green, Docker matrix green in both
  apply orders, 3x byte-identical JUnit, five mutations each killing exactly the intended tests.
- Death class: **ALREADY-DONE (user)**. Not a build, fairness, difficulty, LOC or exclusivity
  finding - the artifact never got a batch.
- LESSON: every local signal pointed the other way. The gap was a maintainer-AUTHORED
  `C-feature-request` ([#341](https://github.com/obi1kenobi/trustfall/issues/341)) open since 2023
  with no PR, the subsystem was cold (frontend 1 commit / 12 months), and the local dedup pass
  found no trustfall anywhere in our dirs. It was still an old problem. Same blind spot as
  `fonttools-math-variations`, `zoekt-window-scoped-queries` and `lopdf-function-eval`: a
  long-open maintainer issue in a well-known engine is exactly what every other author's search
  surfaces too, so a stale high-signal issue reads as *more* likely taken, not less. Judge the
  pick by "would another author reach for this?" before building.
- WHAT IS STILL WORTH REUSING: (a) trustfall is a verified-green offline Rust host despite pulling
  `rustls`/`aws-lc-sys` through a dev dependency - the whole vanilla workspace builds and tests in
  `olympus-base-rust`, so verify Env Quality by running, not by reading the dep tree; (b) the
  clean-F2P technique for a Rust engine - drive every hidden test through query text against a
  test adapter the crate already ships behind a private feature (`--features __private`), so the
  base tree still COMPILES and each test fails at runtime with a named JUnit node; (c) the
  golden-flip procedure when a feature makes rejected input legal - four `frontend_errors`
  expectations became type errors and one became valid, moved to `valid_queries` with its
  artifacts regenerated by the repo's own `scripts/create_valid_query_data.sh`, all inside
  solution.patch; (d) the trap shape - an optimization that stops materializing a fold early when
  nothing appears to read it, which silently truncates a value the new feature makes readable.
- Artifacts: `../rejected/trustfall-folded-tags/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated).

## fonttools-math-variations (REJECTED 2026-07-29 - OLD/ALREADY-DONE problem, user flagged)

- Repo/feature: fonttools/fonttools (MIT, 4.6k stars, Python, zero deps), base
  `999a2c22ab6f8fa928bc6e51edf64cf0dcffbcb2`. Make the `MATH` table vary: merge masters' MathValueRecords
  into the shared GDEF ItemVariationStore in `varLib`, remap after `store.optimize()`, instantiate in
  `varLib.instancer`, collect/remap in the `subset` GDEF prune, plus `interpolate_layout`. Built and
  validated: 258 human-effective over 6 files, 36 F2P tests (36/36 fail on base, 36/0 with the solution),
  vanilla suite 4602 pass / 0 fail unchanged in both apply orders, 3x deterministic, meta 478 words ASCII.
- Death class: **ALREADY-DONE (user)**. Not a build, fairness, difficulty or exclusivity finding - the
  artifact never got a batch.
- LESSON: the local dedup pass grepped every dir for "MATH", "variable math" and "fonttools" and came back
  clean, and the GitHub PR search on the canonical org found nothing. It was still an old problem. Same
  blind spot as `zoekt-window-scoped-queries` and `lopdf-function-eval`: our dirs are not the corpus. For
  a repo we have already shipped against, assume the obvious remaining gaps in its *other* modules have
  been mined too, and judge the pick by "would another author reach for this?" before building.
- WHAT IS STILL WORTH REUSING: (a) fontTools is a verified-cheap Python host - `olympus-base-python` plus
  `pip install pytest`, `PYTHONPATH=/app/Lib`, no dependencies, whole suite 4602 tests in ~50s offline;
  (b) the gap-hunting technique that found it - grep a mature library for a shared chokepoint registration
  list (`ot.GDEF.remap_device_varidxes = ...`) and look for the table that is missing from it; (c) the trap
  shape - one capability whose correctness is spread over build, instance and subset call sites that all
  renumber the same store, where the tempting sibling template (`_add_BASE`, which builds its own store) is
  the wrong one.
- LOC NOTE: the irreducible logic was only 154 effective until three orthogonal behaviours were added
  (kern step-function alignment over the union of master heights with redundant-breakpoint collapse,
  absent-subtable stand-ins for sparse masters, empty-result pruning), which took it to 258. A generic
  merger framework absorbs most of a "make table X variable" feature - size the irreducible logic before
  building, not after.
- Artifacts: `../rejected/fonttools-math-variations/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated).

## mvdan-sh-file-descriptors (REJECTED 2026-07-29 - REPO OVER-USED at submit)

- Repo/feature: mvdan/sh (BSD-3-Clause, 7.4k stars, Go), base `58a8c022`. Real file descriptors for
  the interpreter: `interp` only ever knew 0/1/2 (`runner.go:990` rejected every other number,
  `DplOut`/`DplIn` accepted only `1`, `2`, `-`), so `exec 3>f; echo A >&3` opened nothing, wrote
  nothing and exited **0**. Added a descriptor table with `{name}` allocation (lowest free >= 10),
  duplicate / move / close, scoped-vs-persistent redirect semantics, subshell isolation, inheritance
  by external commands, `read -u`, `test -t` and `coproc`. Fully built and validated: 341
  human-effective LOC over 6 files (raw 561), 12 F2P test nodes (12/12 fail on base, 12/12 pass with
  the solution), base suite 18640 cases with zero regressions, both apply orders, 3x deterministic
  offline in `olympus-base-go` as uid 1000, meta 499 words ASCII.
- Death class: **REPO OVER-USED (platform-flagged).** Not a difficulty, fairness, LOC, exclusivity or
  build finding - the artifact never got a batch. Recorded in `SATURATED-REPOS.md`.
- LESSON (the gate that was missing, AGAIN): our pick-time checks cannot see the global submission
  count. mvdan/sh is 7.4k stars and is THE Go shell parser/interpreter - the obvious host for the
  whole "shell tooling" category, which is exactly the author-obviousness profile that saturates
  (goja, sqlglot, opa, risor, cattrs, prompt_toolkit). Our own `REPOSITORIES.md` even ranks it "Tier 1
  BEST BET", which should have read as a warning: if our notes call it the obvious pick, every other
  author reached it too. Verify the repo on the platform's own page BEFORE authoring, and prefer
  genuinely niche hosts (500-3k stars).
- WHAT IS STILL WORTH REUSING: (a) the pick heuristic - a mature engine that hard-errors on a whole
  class of input (`unsupported redirect fd`) is a missing CORE, not a surgical fix, and it failed
  SILENTLY on base (empty output, status 0), which is the strongest F2P shape; (b) the opposing trap
  pair - scoped redirects are undone per command while `exec` and every `{name}` form persist, so the
  natural whole-table snapshot in the statement runner kills persistence while not restoring breaks
  the existing suite; paired with the subshell copy aliasing its descriptor table, where the blanket
  snapshot makes the aliasing LOOK fixed. Both transfer to any interpreter with a per-statement
  save/restore chokepoint and a copy-the-runner subshell.
- HARD CONSTRAINT LEARNED: tests must not reference new Go API. Base mode compiles `test.patch`
  against unmodified source, so one test touching a new symbol breaks the package build and takes the
  ENTIRE base mode down. This forced dropping an `ExtraFiles` runner option - correctly, since
  untested public API is the participle-`Greedy()` LOC-padding failure.
- Artifacts: `../rejected/mvdan-sh-file-descriptors/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated).

## zoekt-window-scoped-queries (REJECTED duplicate 2026-07-29 - user flagged)

- Repo/feature: sourcegraph/zoekt (Apache-2.0, 1793 stars, Go, 42.5k non-test LOC), base
  `2f7cfd10395ef30e962917677ddea4f43fdd227f`. New `within:N` / `inorder:N` query fields scoping a
  parenthesized group the way zoekt's own `case:` does: the operands of the group's outermost
  conjunction are window participants, a file matches when one occurrence per participant fits in an
  N-line span, only participating occurrences are reported, `inorder:` requires query order, and a
  negated operand is scoped to the window instead of the file. Fully built and validated: 524 raw /
  **307 human-effective** over 4 files, 58 tests in a separate package, base 1130/0 with and without
  the solution, 58/58 fail on base and 58/0 with it, both apply orders, 3x deterministic offline as
  uid 1000, six mutation-proven traps (3 to 10 kills each), meta 471 words ASCII.
- Death class: **DUPLICATE (user)**. Not a build, fairness, difficulty, LOC or exclusivity finding -
  the artifact never got a batch. Same shape of kill as `lopdf-function-eval`.
- REUSABLE LAW: **proximity / co-occurrence search is a taken capability class, and the local
  dedup cannot see it.** The pick-time dedup grepped every local dir (`../Aprroved/`,
  `../Olympus/problems`, `../Olympus/approved-problems`, `problems/`, `rejected/`, `../Hagora/`) for zoekt and
  for "proximity/near/within" and came back clean, and the canonical-org PR search on zoekt returned
  nothing. It was still a duplicate. `TOO-EASY.md` already names Lucene spans as a colliding family
  and I deliberately avoided the "span near" FRAMING while shipping the same CAPABILITY - renaming
  the surface does not cure a taken core (see `let-go-reactive-cells`, `ytt-schema-open-maps`). Judge
  the pick by "would another author reach for this?", not by whether the local corpus mentions it.
- WHAT IS STILL WORTH REUSING: (a) zoekt is a VERIFIED-GREEN offline Go host - the whole vanilla
  suite passes `--network none` in `olympus-base-go` with no external binaries; prime the module
  cache at `/opt/go/pkg/mod` (NOT `/go/pkg/mod`). (b) The clean-F2P technique: drive every test
  through `query.Parse("...")` so the base package still COMPILES and each test fails at runtime -
  no build-failure synthesis and no unstated-Go-signature compile wipe. Caveat found the hard way:
  zoekt parses an unknown field as a plain TEXT atom rather than erroring, so a test that only
  asserts an empty result passes vacuously on base. (c) The trap pair - a set-wide span that is
  indistinguishable from per-pair/anchor logic at k=2 (the shape agents self-test), and a reporting
  filter that has to run through the shared `visitMatches`/`gatherMatches` walker - transfers to any
  engine with a two-phase candidate-then-verify evaluator.
- Artifacts: `../rejected/zoekt-window-scoped-queries/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated). zoekt itself is NOT burned for a non-proximity feature.

## prompt-toolkit-multiple-cursors (REJECTED 2026-07-28 - REPO BLOCKED at submit)

- Repo/feature: prompt-toolkit/python-prompt-toolkit (BSD-3, 10544 stars, Python), base `583b3412`.
  Multiple cursors as a first-class editing mode of `Buffer`: cursor set plus spawning
  (`add_cursor`, `add_cursor_up/down`, `add_cursors_at_matches`, `cursors_from_selection`), every
  editing operation applying at each cursor as one simultaneous change, per-cursor selections and
  clipboard, per-cursor search and completion browsing, undo carrying the cursor set, and the
  renderer showing every cursor. Fully built and validated: 437 human-effective LOC over 3 files,
  118 F2P tests (118/118 fail on base, 118/118 pass with the solution), base suite 156 identical to
  vanilla, both apply orders clean, 3x deterministic offline in `olympus-base-python` as uid 1000,
  meta 463 words ASCII.
- Death class: **REPO BLOCKED by the platform.** Not a quality, difficulty, fairness, LOC or
  exclusivity finding - the artifact never got a batch. Recorded in `SATURATED-REPOS.md`.
- LESSON (the gate that was missing): the star/license/activity/quota checks we run at pick time do
  NOT tell you whether the platform itself allows the repo. A household-name library (10.5k stars,
  a dependency of IPython/ptpython) is exactly the profile that gets blocked, and our own
  PICK-FILTER already says to treat any well-known high-star repo as PRESUMED-SATURATED. Verify the
  repo on the platform's own page BEFORE authoring, and prefer genuinely niche hosts (500-3k stars)
  even when the feature shape is perfect.
- WHAT IS STILL WORTH REUSING: the pick heuristic that produced it - find a public attribute or flag
  in a mature engine that only ONE caller maintains by hand (here `Buffer.multiple_cursor_positions`,
  kept by five vi block-insert bindings and painted by the renderer, ignored by every other
  operation). Generalizing such a half-built concept gives exclusivity, a real baseline to preserve,
  irreducible breadth, and a one-sentence de-enumerated contract. The trap pair that came out of it
  (simultaneity computed against the pre-operation text vs operations composed of several primitive
  calls, where fixing one breaks the other) transfers to any editing or transformation engine.
- Artifacts: `../rejected/prompt-toolkit-multiple-cursors/` (complete 5-file set plus DESIGN, feedback,
  eval-results; fully validated).

## fjall-durable-checkpoints (REJECTED derivative 78% - 2026-07-28, SAME-REPO prior art)

- Repo/feature: fjall-rs/fjall (Rust LSM, MIT OR Apache-2.0, 2241 stars), base `7870992c`. Durable
  named checkpoints: `create_checkpoint` / `checkpoint` / `checkpoint_names` / `drop_checkpoint` /
  `changes_since_checkpoint` / `rollback_to_checkpoint`, `Checkpoint: Readable`, persisted in the
  meta keyspace, instants pinned in the snapshot tracker and restored during recovery. Fully built
  and validated: 624 raw / 291 human-effective over 5 source files, 50 tests, base 112/0, new
  50/50 fail on base and 50/0 with the solution, both apply orders, 3x deterministic, mutation
  proof of all four designed behaviours.
- Death class: **DERIVATIVE, 78% confidence, against an OLDER submission on the SAME repo** that
  added `create_durable_snapshot` / `open_durable_snapshot` / `drop_durable_snapshot` /
  `durable_snapshots` / `restore_durable_snapshot` plus a snapshot-tracker pin. The checker listed
  seven shared APIs and said the differences it found (replace vs error on a duplicate name,
  deleting vs emptying a keyspace created later, the diff scope, meta keyspace vs a separate
  catalog file) "do not change the core exercise of persisting and pinning a named snapshot and
  wiring rollback".
- REUSABLE LAW: **"durable/named snapshot + rollback" on a storage engine is a taken shape.** It is
  the first thing an author reaches for on any KV engine that has in-memory-only snapshots, so the
  local repo being unsubmitted says nothing. The four other candidates in the same report (Raft-log
  checkpoints, per-reader snapshots, redb savepoint diffs) were all rated distinct, so the corpus
  holds several point-in-time-view submissions already; the one that killed this was same-repo.
  Before building a snapshot/checkpoint/time-travel feature, assume the shape is taken and pick a
  different subsystem.
- SECOND LAW: the pivot that worked was **replacing the core, not the options** - fjall
  transactional range writes (`Hagora/fjall-transactional-range-writes/`) touches the write path and
  the SSI conflict layer, shares no API with the flagged pair, and reuses nothing but the repo.
- Artifacts: `../rejected/fjall-durable-checkpoints/` (complete 5-file set, fully validated; died on
  derivative only, not on build, fairness, difficulty or LOC). fjall itself is NOT burned.

## redb-retained-tables (REJECTED publicly-solved 2026-07-27 - OMNIBUS-PR title hid the collision)

- Repo/feature: cberner/redb (Rust, MIT OR Apache-2.0, 4689 stars, zero deps), base `fe01411`. A third
  table kind: generation-scoped retained tables, plus (after hardening) a database-wide retention
  clock. Fully built and validated twice: v1 750 human-eff / 47 tests, v2 **819 human-eff / 8 files /
  57 tests**, Docker matrix green offline non-root in BOTH patch orders, base 298/0 with zero
  regressions across redb's own suite, 3x deterministic.
- Death class: **EXCLUSIVITY / publicly-solved**. Scope Gate Blocker, non-contestable.
  [redb#1113](https://github.com/cberner/redb/pull/1113) adds `src/ttl_table.rs` (+468) and
  `tests/ttl_tests.rs` (+280) and touches `tree_store/table_tree.rs` (+213/-24) and
  `table_tree_base.rs` (+26/-8) - the exact core-machinery files. Same stamped-value + lazy-expiry +
  live-only iteration + purge machinery; an agent can crib it and swap time for generations.
- ROOT CAUSE OF THE MISS: **the PR was found and dismissed by TITLE.** The pick-time `ttl` keyword
  search returned #1113, but it is titled "feat: no_std support with std feature flag" - an OMNIBUS PR
  bundling no_std, a CLI crate, a blob store, group commit AND a TTL table. Triaging hits by title
  instead of pulling the diff is the documented nickel-optional failure, and an omnibus title is the
  worst case for it.
- REUSABLE LAW: **diff EVERY hit, never triage by title.** A single keyword hit whose title looks
  unrelated is still a hit; large refactor/omnibus PRs routinely bundle a feature that has nothing to
  do with their title. Cheap enforcement: for every hit, run
  `gh pr view N --json files -q '.files[].path'` and grep that list for your feature nouns - two
  seconds per hit, and it would have shown `src/ttl_table.rs` immediately.
- SECOND LAW (Test Fairness FAIL, 18/72, all one cause): **an invented counter's initial value is not
  inferable from the repo.** Tests pinned the clock's absolute epoch (0/1/2/3) while the prompt stated
  only relative increments; an implementation starting at 1 satisfies every stated requirement and
  fails. Either state the starting value in the prompt or assert deltas only.
- THIRD LAW (from the pre-submit sim, still valid): **"add a new kind of X to a statically-typed
  engine" is a transcription pick.** v1 was cleared 47/47 by BOTH blind solvers because rustc
  enumerates the integration sites for you, and the durability contract you must state for fairness
  points at the one store that satisfies it. Moving the state to a shared database-wide clock (v2) is
  the right correction for that class - an S1 shared-state trap is not compiler-enumerable - but it
  never got measured, because exclusivity killed the pick first.
- Artifacts: `../rejected/redb-retained-tables/` (all deliverables + DESIGN + feedback + eval-results, fully
  built and validated; died on exclusivity only). **redb is now 2 dead picks deep** (merge-operator
  too-easy, retained-tables publicly-solved) and #1113 alone covers blob store, group commit, CLI and
  TTL - treat the whole repo as high exclusivity risk.

## ytt-schema-open-maps (REJECTED derivative 90% — 2026-07-27)

- Repo/feature: carvel-dev/ytt (Apache-2.0, 1869 stars, Go, vendored deps), base `b9696ff`. New
  `@schema/key any=True | matches="<regex>" | expects=<count>` annotation letting a data values
  schema describe maps whose keys are not known in advance: placeholder map item, per-entry typing
  and defaults, key-pattern and entry-count constraints, data-values overlay admission, and OpenAPI
  export as `additionalProperties` / `propertyNames` / `min`+`maxProperties`. Fully built and
  validated: 290 human-eff / 442 raw / 11 files, 40 tests, Docker 4-cell green offline non-root
  (653 base both states, 40/40 F2P, deterministic 3x), both patch orders clean.
- Death class: **DERIVATIVE** (plagiarism check 90% conf, verdict derivative, older candidate). A
  PRIOR author already submitted `@schema/key` on ytt map schemas with the same core: placeholder
  item for undeclared keys, per-entry value typing, validation, and OpenAPI `additionalProperties`,
  touching the same five files (annotations.go, assign.go, check.go, schema.go, openapi.go).
- WHY THE DIFFERENCES DID NOT SAVE IT: the flagged differences were constraint SYNTAX (`matches`
  regex + `expects` ranges vs their `allowed` list/callable + `expects` function), one OpenAPI
  detail (propertyNames.pattern vs enum), and overlay integration STYLE (my `AllowNewMapItem`
  callback vs their pre-annotated `missing_ok`). All options around a non-exclusive core. Their
  version is also a SUPERSET (adds `unique` and `references` relational constraints), so the
  out-add route was closed too.
- SECOND SIGNAL — the surface is contested, not just this feature: the same report showed two more
  older ytt schema-annotation submissions, `@schema/key` for ARRAY composite keys and
  `@schema/define-type` + `@schema/type-ref` with recursion budgets. Three prior authors have mined
  ytt's schema annotations. Treat ytt `pkg/schema` as SATURATED; other ytt subsystems (overlay
  engine, libraries, text templating) are unproven but the repo is clearly on other authors' radar.
- REUSABLE LAW: **"add an annotation to a schema language" is a high-collision shape.** A schema DSL
  has a small, obvious set of missing capabilities (arbitrary keys, named types, key uniqueness,
  cross-references), so independent authors converge on the same annotation names and the same
  files. Maintainer-acknowledged gaps make this WORSE, not better: a well-known open issue with a
  maintainer-sketched annotation name (#656 proposed `@schema/key` explicitly) is a beacon every
  author finds. Local dedup cannot see the cross-author corpus, so for shapes like this the pick
  itself must be judged as "would another author reach for this?" — here, obviously yes.
- Artifacts: `../rejected/ytt-schema-open-maps/` (all deliverables, fully built and validated; died on
  derivative only, not on build, fairness, difficulty or LOC).

## redb-merge-operator (SHELVED too-easy 2026-07-26 — pointwise-decoupled bolt-on DEAD class)

- Repo/feature: cberner/redb (Rust embedded ACID KV DB, fresh/Apache-2.0/active). Invented merge-operator tables: `MergeTable`/`MergeReader`/`MergeOp` over one WriteTransaction/ReadTransaction, four per-key families (accumulator fold {Add/Max/Min/Mul/Assign} + insert/remove/compact/scan, bounded history, tombstoned set, histogram) PLUS a maintained `(value,key)` inverted index driving by_value/top_values/rank and a bulk `shift`. Fully authored + Docker-validated (offline non-root, base 62 both states / new 26 F2P / 26-pass / flakiness 3x identical), independent Python model 0/2000, human-eff 384, meta 458w, passed Solution-Quality (after fixing MergeReader::count + empty-snapshot) and cleared 4 Description-Quality rounds.
- Death class: **too-easy / pointwise-decoupled bolt-on** (HARDENING §0 + DEAD list). Nova batch **10/10**. Sibling of numbat-dimensional-ranges (same class).
- ROOT CAUSE: a self-contained NEW subsystem (its own tables + API) whose every behavior is enumerable in the meta = a checklist agents transcribe first-draft-correct. Difficulty lived entirely in KNOWING, none in DOING: redb's B-tree hands atomicity/MVCC/snapshot-isolation for FREE, so nothing rides existing machinery -> no S3 baseline-preservation trap, no shared chokepoint. The interdependent index (by_value/shift/rank) is still CONTRACT-STATED, so the fix is revealed (CONTRACT-STATED/FIX-HIDDEN fails); every stated trap my reference passes is a dead test (REFERENCE-UNCHANGED). Two rounds of trap-stacking (by_value, then shift/top_values/rank) did not move a 10/10 -> Pattern 17 futility confirmed live.
- WHY surrealkv-merge (1/10) worked but this did not: surrealkv is an LSM — the merge had to integrate with log-structured compaction + MVCC layering (real DOING). redb's B-tree removes exactly that integration difficulty (my own memory olympus-redb-merge-operator predicted this).
- REUSABLE LAW: an INVENTED bolt-on subsystem on a storage engine that hands you atomicity/isolation for free is the DEAD pointwise class no matter how many interdependent-looking read surfaces you add — if it rides none of the engine's EXISTING machinery, there is no baseline-preservation seam and every trap is transcribable. To be hard on a KV/DB engine, the feature must route through machinery existing behaviors also use (survive Database::compact / savepoint-restore / reopen, or overlay an existing table path) so a natural impl regresses a BASE test (S3/S4). Prefer a globally-coupled feature over a new-tables catalog.
- Artifacts: ../rejected/redb-merge-operator/ (all deliverables + model.py + feedback + eval-results, fully built/validated; died on difficulty calibration, not build/fairness/exclusivity). redb repo itself remains fresh/valid for a feature that rides its existing compaction/savepoint/durability machinery.

## turf-antimeridian-split (REJECTED 2026-07-25 — publicly-solved / exclusivity, external-oracle red flag)

- **Repo/feature:** Turfjs/turf; new `@turf/antimeridian` package splitting Polygon/MultiPolygon/LineString/MultiLineString at the 180-deg antimeridian (great-circle crossing latitude, meridian stitching, pole-cap enclosure, hole reassignment, RFC-7946 winding) + `segmentAntimeridian` + `antimeridianBbox`. Fully authored + Docker-validated (offline non-root, both apply orders; base 27/27, F2P 16 fail->pass, deterministic 3x), human-eff 582, meta 251w, 733/733 oracle match, both AI pre-checks passed (tests WARNING + description request_changes addressed).
- **Death class:** Exclusivity (publicly-solved). Scope Gate, TWO Blockers, NON-contestable: (1) SeaSketch `geojson-antimeridian-cut` (published npm pkg + `packages/geoprocessing/src/toolbox/antimeridian.ts`) already normalizes+splits Feature/FeatureCollection Polygon/MultiPolygon at the antimeridian = the central behavior; (2) turf PR #3048 / `arc` v1.0.0 already does exact great-circle line splitting at +/-180 with inserted boundary coords + closed MultiLineString = the crossing-latitude + linestring slice. Combined coverage defeats exclusivity.
- **ROOT CAUSE (the decisive miss): the existence of a ready-made external ORACLE LIBRARY (the Python `antimeridian` lib, gadomski/Element84, which I ported faithfully) is itself the publicly-solved signal.** If you can validate a feature by porting a reference implementation, the feature is by definition NOT exclusive. This is the port-of-reference publicly-solved DEAD class (see memory `olympus-port-of-reference-publicly-solved`). Compounded by two search failures: (a) exclusivity search was scoped to turf's OWN PRs only -- never searched the broader npm/pip ecosystem for the feature CLASS (would have found `geojson-antimeridian-cut`, `@turf`-adjacent packages); (b) at Phase 2 I read PR #3048's body ("narrow, great-circle arc dep only") and under-weighted it instead of recognizing `arc` v1.0.0 IS the great-circle line-split machinery.
- **REUSABLE LAW:** a "known geospatial/format problem with a canonical reference library" (antimeridian cut, DE-9IM, projections, geodesics, RRULE, ABI/RLP, ASN.1 DER, ...) is publicly-solved for exclusivity EVEN IF the target repo lacks it -- the reference impl elsewhere is the disqualifier. The clean external oracle that makes it easy to author is the SAME artifact that kills exclusivity. Exclusivity search MUST cover the whole ecosystem (npm/pip/crates + the canonical-lib name), not just the target repo's PRs. Prefer an INVENTED feature with author-defined semantics and NO external reference impl (the oracle must be one you construct, not a library you can `pip install`).
- **Artifacts:** `../rejected/turf-antimeridian-split/` (all deliverables + DESIGN + feedback + eval-results, fully built/validated; died on exclusivity, not build/fairness/difficulty). turf repo itself remains fresh/valid for an INVENTED non-publicly-solved feature.

## scriggo-range-iterators (SHELVED too-easy 2026-07-25 — documented-spec transcription DEAD class)

- Repo/feature: open2b/scriggo (Go-in-Go interpreter, 574 stars, BSD-3, fresh/active). Implement Go 1.22/1.23 for-loop semantics: range-over-int (new OpRangeInt opcode), per-iteration loop variables (escape-pre-scan + fresh-cell-per-iteration), range-over-func (checker AST-desugar to a yield closure with break->return false / continue->return true / return-through-closure + named results + nesting via a per-function stack). Fully built + Docker-validated (offline non-root, both apply orders: BASE base PASS 1063/0 + new FAIL 27/27; +solution base PASS 1063/0 + new PASS 27/0), real-Go external oracle, exclusivity clean, env-quality green, human-eff 301.
- Death class: **too-easy / documented-spec = transcription** (HARDENING §0 + DEAD list). A blind 3-imitator solvability sim (Sonnet 5, meta.md only) went **3/3 PASS**: all three independently rebuilt the entire checker-desugar + OpRangeInt + per-iteration escape analysis and matched real Go. The only non-transcribed edge was a yield-after-stop panic (3/3 missed it), a single BINARY self-test-shadow trap -> keep it and it forces ~0% (even completers miss it); remove it and the core is 3/3.
- ROOT CAUSE: Go 1.22/1.23 loop semantics are FULLY DOCUMENTED, so the KNOWING is a trainable prior, and the DOING (the desugar) turned out to be transcribable too because scriggo's reusable closure/upvar/OpCallIndirect machinery lets a checker-level AST rewrite reuse everything (machinery-reuse-under-floor). No interdependent+misdirecting DOING trap survives: the register-bank, per-iteration escape, nesting, and named-return were all handled by every imitator. The one real interdependent trap that WOULD work -- defer-hoisting (real Go hoists `defer` in a range-over-func body to the enclosing function; every naive checker-desugar runs it per-iteration) -- is unavailable because the reference ITSELF mishandles it (needs a hard VM change to make correct first).
- SECONDARY: LOC borderline (human-eff 301, padding-floor 63 -- much of the desugar amortizes; a mature engine compresses the feature toward Mars size, the fresh-LOC-vs-verifiability wall).
- REUSABLE LAW: "add a DOCUMENTED recent-language-version feature to an interpreter" is a KNOWING/transcription pick -- strong agents transcribe the whole thing (KNOWING and, via reusable machinery, the DOING). It reads hard (500k-token slog per agent) but a strong-agent sim solves it 3/3, and the only walls are binary self-test-shadow edges (yield-panic) that flip pass rate between ~0% and too-easy with no stable band. Prefer an UNDOCUMENTED correctness GAP (a cold bug whose fix is a discovery) in a globally-coupled engine, not a spec-defined language-version catch-up. Sibling to the gluon/goja documented-feature-add family; distinct from the O-Composite-add survivors (piccolo/nickel-1336) which carried a genuine machinery-riding or dual-AST wall.
- Artifacts: ../rejected/scriggo-range-iterators/ (all deliverables + DESIGN + feedback + eval-results, fully validated; died on difficulty calibration, not on build/fairness/exclusivity). scriggo repo itself is still fresh/valid for a NON-documented-spec correctness-gap feature.

## comfy-table cell spanning (KILLED at pick time 2026-07-29 — maintainer wontfix + public PR)

- Repo/feature: Nukesor/comfy-table (Rust, MIT, 1.4k stars); colspan/rowspan cell spanning.
- Death class: maintainer-rejected + publicly-solved. Issue #195 "Add Cell Spanning Support (colspan and rowspan)" is CLOSED with label `f: wontfix`, and PR #194 implementing it was closed unmerged. The README also states multi-row cell spanning is excluded by design.
- LAW: table-rendering libraries advertise their exclusions in the README ("no nested tables, no cell spanning") — read the README's non-goals section before scoping a rendering feature. Ratatui already MERGED column spanning (PR #2150, v0.30.1), so the whole cell-spanning class is exhausted across the popular table/TUI crates.

## hecs change tracking / entity relationships (KILLED at pick time 2026-07-29 — existing capability + userspace philosophy)

- Repo: Ralith/hecs (Rust, MIT OR Apache-2.0, ~1.7k stars, commits within days).
- Change detection is DEAD: `src/change_tracker.rs` already ships `ChangeTracker<T>` with added/changed/removed detection via a private `Previous<T>` component. Adding tick-based `Added`/`Changed`/`Removed` query filters would be namespace expansion over an existing capability = immediate reject.
- Entity relationships is YELLOW/RED: issue #365 "Entity Relationships" is open with no maintainer commitment, and Ralith's own answer to hierarchy was PR #318 "Add transform hierarchy example" — a userspace example, not core support. Same signal as ChangeTracker: this maintainer solves ergonomics in userspace helpers, so a core relations subsystem risks the maintainer-philosophy gate. Also a famous cross-corpus paradigm (flecs relations / bevy_hierarchy).
- LAW: for a minimalist library, `ls src/` BEFORE designing — a single filename (`change_tracker.rs`) can kill the pick in one step. Then check whether the maintainer's answer to comparable requests was an EXAMPLE rather than a feature; that pattern predicts the philosophy reject.

## numbat-dimensional-ranges (SHELVED too-easy 2026-07-22 — pointwise-decoupled DEAD class)

- Repo/feature: sharkdp/numbat; add a dimension-parametric `Range<D>` type (`..` operator + `range_of`) with ~30 prelude functions (start/end/length/midpoint/contains/clamp/shift/scale/lerp/subdivide/sample/count/partition) plus interval set-algebra (overlaps/contains_range/intersection/hull/union/difference/symmetric_difference/gap + list-level merge/total_length/covers). Fully authored through EVERY graded platform check (Description, Test Fairness, Test Quality, Alignment, Solution Quality PASS, Verify Solution), 75 tests, meta 316w, human-eff cleared floor.
- Death class: **too-easy — pointwise-decoupled** (HARDENING DEAD list). Nova passed 4/4, then 7/8, then ~88-100% across 3 real batches. The one failer was a `||`/`&&` non-short-circuit tail bug (host-language A4), not the feature.
- ROOT CAUSE: every function is an INDEPENDENT, self-contained numeric/interval computation with an externally-fixed convention (closed intervals, endpoint-inclusive set ops). Once the conventions are documented (required for fairness), each function is single-point-solvable with zero cross-function coupling — the CONTRACT-STATED/FIX-HIDDEN axiom fails (stating each contract reveals its fix). The set-algebra "merge touching pieces" rule is ONE local rule applied uniformly (uniform-wrap ~50%), not an interdependent seam. Adding more functions grew LOC/breadth but never pass-difficulty (LOC != difficulty).
- REUSABLE LAW: a math/interval/convention library where each entry point is a pure decoupled function is the DEAD pointwise class regardless of how many functions or how exotic the dimension-typing. Numerical-convention traps die once documented. To be hard, the entry points must SHARE MUTABLE STATE or a chokepoint so a wrong local choice regresses a DIFFERENT function's test (S2/S3), and a failing test must misdirect from the fix. Prefer a stateful engine with composition identities over a function catalog.
- Artifacts: `../rejected/numbat-dimensional-ranges/` (meta/solution/test/Dockerfile/DESIGN, all validated). Died on structure, not fairness or build.

## gluon-string-interpolation (REJECTED 2026-07-20 — publicly-solved / exclusivity)

- **Repo/feature:** gluon-lang/gluon; ordinary-string `${expr}` interpolation (lexer + parser-boundary desugar to `show` + `++`).
- **Death class:** Exclusivity (publicly-solved). Auto Review scope gate, Blocker, NON-contestable.
- **Root cause:** Open PR [#897 "Format macro"](https://github.com/gluon-lang/gluon/pull/897) (bch29, open since 2020-12-14) implements the SAME core capability in `src/format_macro.rs`: takes a string literal, parses embedded `{expr}` holes via `parser::parse_expr`, wraps each in `show`/`display`, concatenates literal + evaluated segments with `++` (`append_func`) — identical desugar to my `parser/src/interpolate.rs`. Comment: `format! "x is {x}, x + 1 is {x+1}, foo is {foo}"`. Repo member Marwes LGTM'd it.
- **Why missed at pick time:** searched the *interpolation* surface class (`${`, "string interpolation"), not the *embedded-expression-formatting* CAPABILITY class. #897 is titled "Format macro" — a `format!` macro, zero file overlap with my lexer/parser, so file-based and surface-keyword searches both missed it.
- **Reusable law:** Exclusivity is capability-based, not file-based or surface-based. A macro that parses embedded expressions from a string and desugars to show/++ IS the interpolation core, regardless of `format! "...{e}"` vs `"${e}"` surface. At pick time, exclusivity-search by CAPABILITY (embedded-expr formatting / show / concat), enumerating every surface it could wear (`format!`, `printf`, template macro, interpolation), not just the one you plan to ship. Different wiring/entrypoint does NOT cure a non-exclusive core.
- **Artifacts:** `../rejected/gluon-string-interpolation/` (meta.md, solution.patch 11 files/333 eff, test.patch 62 tests, feedback.md R1-R30). Technically clean (passed Test Fairness 62/62, Solution Quality, strict F2P) — died purely on exclusivity.

## etree-xml-canonicalization (SHELVED — DERIVATIVE, 2026-07-21)

- Repo/pick: beevik/etree + W3C XML Canonicalization (C14N 1.0 inclusive/exclusive + c14n2 trim + c14n1.1 xml:* inheritance + streaming). Fully built + Docker-validated (base 68/0, new 18/0, deterministic), human-eff 255.
- ROOT CAUSE: **DERIVATIVE** (plagiarism check 88% conf) — a PRIOR author already submitted etree-C14N (same repo, same core: inclusive/exclusive canonical serialization, escaping, ns ordering, PI/DOCTYPE handling). My TrimText/InheritXMLAttributes/streaming were judged "an expanded take on the same task," not a distinct lesson. Local dedup can't see other authors' corpus.
- SECOND CAUSE (per HARDENING): C14N is a **KNOWING/spec-transcription feature** (DEAD class: "saturated-reference port / textbook-standard / you cannot out-add a superset"). Difficulty lived in knowing the spec, which steroid agents transcribe first-draft-correct. Not a globally-coupled DOING problem.
- REUSABLE LAW: **spec-conformance / canonical-serialization features are doubly weak** — (1) another author likely already did the famous ones (derivative), and (2) the difficulty is KNOWING not DOING. Per HARDENING §2, lead with an S-tier DOING trap (speculative-state leak, rule-interaction seam, baseline-preservation chokepoint, machinery-riding) on a GLOBALLY-COUPLED stateful engine, not a format serializer.

## noodles-md-nm-tags (SHELVED derivative 2026-07-21)
Feature: compute MD/NM alignment tags + reconstruct reference from CIGAR+MD + aligned_pairs + expand/collapse CIGAR + variants (samtools calmd) on zaeleus/noodles. Fully authored + locally validated (14 tests, eff LOC 441, Docker offline green, all gates). REJECTED at the platform DERIVATIVE check (82% conf) vs an OLDER prior MD/NM engine in a DIFFERENT repo (+ a same-repo reconstruct/mismatches prior). LAW: calmd / MD-NM is a FAMOUS canonical bioinformatics operation = "canonical-family port collides" (like Lucene spans / ES aggregations / famous SQL features). The local dedup gate is BLIND to the global plagiarism corpus; famous bioinformatics ops (calmd, pileup/consensus, VCF normalization/decompose/left-align, edit-distance) are presumed corpus-saturated across repos. Adding breadth (expand/collapse, variants, set_md_nm) does NOT cure a derivative core. Pick NON-canonical repo-specific engineering, not a famous named operation.

## taplo-reorder-comment-preservation (REJECTED 2026-07-21 — publicly-solved / maintainer-rejected)

- Repo/feature: tamasfe/taplo; make `reorder_keys`/`reorder_arrays` comment-aware (a standalone comment preceding an entry travels with it through the sort) + `reorder_arrays_by_value`. Fully authored + validated (9 rounds, 32 tests, F2P green, Docker offline non-root green, 260 human-eff).
- Death class: Scope Gate publicly-solved (maintainer stated-philosophy). NON-contestable.
- ROOT CAUSE: taplo collaborator `panekj` explicitly rejected the CORE behavior TWICE in the exact source issue [#675](https://github.com/tamasfe/taplo/issues/675) — "This is correct behaviour, a comment might refer to specific line so it shouldn't be moved anywhere else"; and against the exact heuristic the task used ("assume a full-line comment describes an immediately-following non-comment line") -> "that is a wrong assumption because that comment doesn't have to refer to next line".
- Miss: Phase-2 maintainer-philosophy scan ran for the (separate, round-5-derivative) section-reorder feature, but #675's own comment thread — the issue the comment-aware feature was built ON — was mined for the bug and not read to its CLOSING maintainer opinion. A maintainer calling the CURRENT behavior "correct" = off-scope, not a bug.
- REUSABLE LAW: when a task is built ON an issue, read that issue's maintainer/collaborator comments to the END at pick time. taplo formatter reordering is now EXHAUSTED for us (section=derivative, comment-aware=maintainer-rejected, value-sort-alone=too-easy).
- Artifacts: `../rejected/taplo-reorder-comment-preservation/`.

## hayagriva-csl-flipflop (SHELVED — LOC-short / fresh-LOC wall, 2026-07-21)
- Repo/feature: typst/hayagriva (Rust CSL engine, Apache-2.0/MIT, fresh); implement CSL flip-flop smart-quote processing (straight->curly quotes, nested "/' depth alternation shared with node-level quotes="true", apostrophe disambiguation). Built + working (3/4 oracle fixtures pass incl. the hard node/field interdependence).
- Death class: LOC-short. Quote/apostrophe core = 68 human-eff (134 raw); full flip-flop (+emphasis via HTML +punct-in-quote) tops ~200-250 eff = borderline the 250 floor, far under 450 payout target.
- Every OTHER gate green: fresh, exclusivity-clean (no PR touches flip), maintainer-desired (#327 "Flip Flop"), external in-repo-recomputable oracle (CSL test-suite fixtures via minimal inline styles, no author binary fixtures), interdependent+misdirecting traps.
- REUSABLE LAW: reconfirms [[olympus-fresh-loc-vs-verifiability-wall]] — a clean fair verifiable gap in a MATURE engine is Mars-sized (57-350 eff). To clear Olympus 450 fresh, need a WHOLE missing subsystem with an external oracle (pdfcpu text-extraction 1564 eff is the only local example that cleared it), NOT a compact rich-text/token transform. Size the human-eff LOC of a code SKETCH before implementing.
- Artifacts: ../rejected/hayagriva-csl-flipflop/ + worktrees/hayagriva impl (src/csl/flip_flop.rs + push_field_str).

## quickxml-dtd-entity-expansion (SHELVED too-easy 2026-07-21)
- Repo: tafia/quick-xml (Rust). Feature: opt-in internal-DTD subset (ENTITY/ATTLIST, general+parameter entities, expansion limit, normalization, error taxonomy).
- Batches: 0% (bare per-entity wording) -> 67% -> 75% -> 80% -> ~100% (all reject: 0%=unsolvable, >40%=too-easy).
- ROOT CAUSE: Nova is COMPETENT at DTD/parser/format implementation (writes 800-1100 LOC, passes 110/110 reliably). The ONLY difficulty lever (per-entity byte-limit reset semantics) is NEAR-BINARY: any per-entity hint in the description -> ~75-100% pass; bare wording -> 0% (all agents default to cumulative). No middle band. "Orthogonal" traps (char-ref whitespace preservation, CRLF, malformed-token) all get REUSED-from-the-repo-normalization for free -> not traps.
- LAW: a well-specified standard-format/parser feature CANNOT be hardened by description tuning. Difficulty must come from a domain where the NATURAL first implementation is WRONG (reference-engine semantics, subtle numeric/evaluator/optimizer correctness), NOT a clear spec Nova can implement. Down-weight parser/format/serialization picks; prefer subtle-correctness domains.

## bento-bloblang-recurrence (SHELVED derivative — Scope Gate, 2026-07-22)
- Pick: RFC 5545 RRULE expansion as a Bloblang `recurrence` method (Olympus). Repo warpstreamlabs/bento.
- Verdict: REJECTED at Scope Gate as derivative of an older accepted candidate `temporal.recurrenceSet(dtstart, spec)` (same RFC 5545 recurrence parse/expand task).
- Root cause: PORTABLE STANDARD (RFC 5545) -> independently picked by another author; local dedup blind to cross-author corpus. Integration surface (Bloblang) + trimmed scope do not cure a non-exclusive core.
- Law: portable/canonical standards (RFC / named algorithm / famous spec) are high-collision for Olympus even when locally novel and technically clean. Prefer engine-SPECIFIC invented features. Lives in ../rejected/bento-bloblang-recurrence.

## differential-dataflow-topk-total (SHELVED too-easy — delegatable-oracle, 2026-07-22)
- Tier attempted: Olympus. Feature: per-key `top_k_total(k)`/`min_total`/`max_total` incremental operator (largest/smallest distinct values under retraction).
- Verified CORRECT (fuzz vs from-scratch recompute oracle, 6000 seeds) and fair/exclusive/deterministic. But DEAD on two counts:
  1. TOO-EASY / DELEGATABLE: the crate's built-in general `reduce` reproduces top-k EXACTLY via a ~5-line closure `reduce(|_,input,out| take_k_largest(input))`. Any per-key REDUCTION operator (output = pure f(accumulated input)) is delegatable when the repo ships a general reducer. Behavioral tests can't forbid the approach. Probe confirmed identical output vs oracle.
  2. LOC-WALL: the hand-written operator is only 112 effective LOC (206 raw). differential-dataflow's engine style is extremely dense; correctness operators here are Mars-sized. Expanding to the general partial-order variant makes delegation WORSE.
- REUSABLE LAW (delegatable-oracle gate, run at PICK time): if the target feature's output is a pure function of its inputs AND the repo already ships a general operator/evaluator/reducer that computes that class, the feature is too-easy regardless of LOC or how hard the hand-written version is. Pick features that need NEW cross-subsystem machinery no single built-in subsumes (a language construct threaded through parser+typechecker+evaluator; a fixpoint analysis/optimization PASS; a new primitive), not "a nicer way to do what `reduce`/`map`/`eval` already does."
- Death class: DELEGATABLE-REDUCTION (add to taxonomy). Sibling to input-determined-output rebuild-shortcut.

## trimesh-manifold-editing (SHELVED derivative 2026-07-22)
- Repo/feature: mikedh/trimesh; manifold-preserving local mesh editing (edge collapse/flip/split, face split, shortest-edge decimation, isotropic remesh, orient/nonmanifold/boundary/vertex-ring queries) via new editing.py + halfedge.py. Fully authored + validated: 75 tests, base 36 + new 75 green, whole vanilla suite 795/795 offline, LOC 447 human-eff, and it CLEARED Test Fairness, Description Quality, Solution Quality (after fixing a collapse-empty orphan bug), Environment Quality, Dockerfile, Test Quality across ~6 revision rounds.
- Death class: **DERIVATIVE** (plagiarism check 80% conf, verdict "derivative"). A PRIOR trimesh submission already implemented manifold-preserving edge collapse + flip + collapsible_edges + collapse-based decimation (batch, returns new mesh, attribute averaging). Same core: link-condition-gated collapse w/ midpoint default + interior-only flip refusing when opposite diagonal exists + face-reduction-via-repeated-collapses.
- ROOT CAUSE / REUSABLE LAW: **manifold edge-collapse/flip editing + decimation is now a TAKEN family on trimesh.** Any edge-based mesh editing or remeshing INHERENTLY uses collapse+flip, so the flagged core cannot be reskinned away, and making collapse/flip "internal" does not help (the plagiarism check reads the solution CODE, not just the public API). My added breadth (split/orient/nonmanifold/boundary/vertex_ring/remesh/half-edge) did NOT cure the derivative core — confirms `olympus-canonical-family-collides` + `olympus-plagiarism-corpus-invisible` (redesign core, don't add options). ALSO: trimesh is now corpus-heavy — geodesics/cotangent-laplacian AND per-vertex attribute propagation were ALSO taken by other prior trimesh subs (candidates #2, #3 in the same report). Treat trimesh (and mesh-processing generally: decimation/geodesics/curvature/subdivision/repair/smoothing) as a saturated domain.
- Artifacts: ../rejected/trimesh-manifold-editing/ (all deliverables + DESIGN + feedback + eval-results, fully validated). Died purely on derivative, not on quality/fairness/build.

## sling-uritemplate (REJECTED derivative — Scope Gate, 2026-07-23)
- Repo: dghubble/sling. Feature: RFC 6570 URI Template expansion + invented reverse-matching, new `uritemplate` pkg. 462 eff, behaviors+tests PASSED AI review, API signatures fixed.
- ROOT CAUSE: **named-standard cross-corpus derivative.** Scope Gate: "duplicates the older candidate's central RFC 6570 expansion and reverse-matching capability ... same machinery. Olympus treats the same feature and core behavioral change as a derivative even across repositories." Another author had `uriexpand` (RFC 6570, same operators) + reverse-matching. Even the "invented" matching half collided (they did reverse-matching too).
- LAW: **portable named standards (RFC / WHATWG / famous algorithm / SMT-LIB / SQL) are HIGH cross-corpus collision — DEAD even when locally novel, even with an invented extension, even on a fresh host.** urlpattern approval was NOT a license for spec-ports. The survivors (techan-costbasis, iso8583-validation) are SPECIFIC INVENTED subsystems in NICHE domain libs — no named standard. Pick invented-in-niche, never a named spec.

## gomoney-reconciliation (REJECTED activity-gate — GitHub compliance, 2026-07-23)
- Repo: Rhymond/go-money. Feature was fine (invented reconciliation engine, 434 eff, all validated). REJECTED at GitHub-compliance gate: "No commits in the past year."
- ROOT CAUSE: go-money's `pushed_at` (2026-04) was a tag/fork-sync, NOT a real default-branch COMMIT. The latest actual commit was >12mo old.
- LAW: verify ACTIVE maintenance via the latest COMMIT date (`gh api repos/O/R/commits -q '.[0].commit.committer.date'`), NEVER `pushed_at` (which updates on any ref push incl. PRs/tags/fork-syncs). Re-hosted the SAME reconciliation engine on moov-io/ach (554★, Apache, last-commit 2026-07-21, verified) as `ach-reconciliation` with an ACH `EntriesFromFile` adapter.

## nickel-comprehensions (SHELVED 2026-07-24 — too-easy + too-small)
- Repo: nickel-lang/nickel. Feature attempted: array/record comprehensions (`[e for x in xs]`, `{"%{k}"=v for ...}`).
- ROOT CAUSE (two independent kills): (1) TOO-EASY — nickel maintainers themselves call comprehensions "just syntactic sugar" over HOFs (issues #80/#1342), and a correct desugaring to `flat_map`/`filter`/merge-fold is transcribable; (2) TOO-SMALL — the leanest correct desugaring is ~250-330 meaningful LOC, structurally UNDER the Olympus 450 design floor (grammar spike was conflict-free; dup-key = merge-via-`&` was pinned).
- LAW: mature/expressive config+functional languages (nickel) yield COMPACT, sugar-expressible features that fail BOTH the too-easy and the LOC-floor gates. For Olympus in such a repo, need an INVASIVE feature (new value type threaded through eval/merge/serialize/typecheck) — high execution risk — or pivot to a less-mature/multi-crate engine. Pivoted to cedar-policy/cedar (multi-crate, sound-type-system integration carries irreducible LOC).

## let-go-reactive-cells (REJECTED derivative — Scope Gate, 2026-07-24)
- Repo: nooga/let-go (Clojure-in-Go, fresh, MIT). Feature: an invented `reactive` namespace — source cells + formula cells (signal/computed), dynamic dependency tracking, glitch-free minimal propagation, equality short-circuit, batching, cycle detection, watchers, disposal, custom-equality, introspection. FULLY BUILT + VALIDATED: 3 files/475 eff, 39 exact-output tests, brute-force fixpoint oracle 0-mismatch/32k, Docker offline non-root green, F2P, flakiness clean, 2 fresh Sonnet imitators 39/39 (fair+solvable), all platform prechecks fixed. Died ONLY at Scope Gate.
- ROOT CAUSE: **fine-grained reactivity (SolidJS/MobX/Vue-style signals) is a FAMOUS PARADIGM => high cross-corpus collision.** An older accepted cross-repo task already implemented the same core: `signal(value)` (get/set/update, notify-only-on-diff w/ structural equality) + `computed(fn)` (auto-track deps, memoized lazy). Scope Gate: "rebuilds substantially the same fine-grained reactive graph machinery under cell/formula terminology ... Renaming the primitives and adding introspection/custom equality does not create a separate task." My orthogonal-hardening (mid-wave demand-driven axis, dedup, watcher-no-dep) + introspection did NOT cure the derivative CORE (source nodes + tracked computed nodes + propagation + equality suppression + batching + cycle detection + watchers + disposal = the taken machinery).
- LAW: **"invented in a general runtime" is NOT automatically exclusive — famous PROGRAMMING PARADIGMS (reactive/signals, STM, HM type inference, pattern-match exhaustiveness, delimited continuations, effect systems, CRDT, datalog) are high cross-corpus collision even when locally novel and technically flawless.** General-purpose runtimes push you toward exactly these famous paradigms (that's why they read as "hard"), so they are collision traps. The survivors are SPECIFIC INVENTED SUBSYSTEMS in NICHE DOMAIN libs (techan-costbasis, iso8583-validation, ach-reconciliation) whose mechanics are domain-specific and not a named paradigm. At PICK time, ask: "is my core a named/famous paradigm any competent author would also reach for?" If yes -> DEAD regardless of repo freshness or added options. Redesign the CORE, do not add options (olympus-plagiarism-corpus-invisible).
- Artifacts: ../rejected/let-go-reactive-cells/ (all deliverables, fully validated; died purely on derivative). let-go repo itself is still fresh/valid for a NON-paradigm feature.

## pmcal-trading-time-engine (REJECTED derivative — Scope Gate, 2026-07-25)
- Repo: rsheftel/pandas_market_calendars (Python). Invented `TradingTime` engine: half-open trading intervals + is_trading/duration/gap-skipping shift/next_open|close/previous_open|close/day-counting/composition, plus bar/resample/set-algebra add-ons.
- ROOT CAUSE: HARD Scope-Gate reject as a **cosmetic derivative of an older ACCEPTED Pendulum working-schedule business-time engine** (DST-aware half-open open-time engine: membership, interval enumeration, duration, gap-skipping shift by open-time, boundary queries, day counting, schedule composition). Olympus treats these as non-coexisting **even across repositories/languages**. The market-calendar adapter + bar/resample/set-algebra were "additions around" a non-exclusive core whose difficult mechanics were already implemented.
- LAW: a **business-time / working-hours / trading-time interval engine** (membership + duration + gap-skipping datetime shift + next/prev boundary + composition) is a DEAD feature class corpus-wide, regardless of repo or domain skin (market calendar, office hours, SLA windows). Bolting aggregation/resample/set-algebra on top does NOT cure a derivative core. Dedup must check the ACCEPTED cross-corpus set by CAPABILITY, not just target-repo PRs. Sibling to [[pendulum-interval-algebra]] but distinct: that was Allen relations; THIS was the elapsed/shift engine.

## msgp-canonical-encoding (SHELVED LOC-wall — Go delegates-to-primitives, 2026-07-25)
- Repo: tinylib/msgp (Go). Invented canonical MessagePack normalizer (Canonicalize/IsCanonical). Oracle-PERFECT (0/4000 vs independent Python parser+emitter), genuinely invented (NO canonical MessagePack spec, unlike CBOR), exclusive, clean env. NONE of the 4 dead classes.
- ROOT CAUSE: NOT too-easy/derivative -- a Go LOC WALL. The kernel delegates minimal encoding to msgp's existing Append* primitives (AppendUint64/Int64/String/Bytes/Float/Extension all already minimal), so irreducible NEW logic is only ~220 human-eff / 319 raw (padding-floor 24 -> amortizes to almost nothing). < the 400 platform auto-block. Cannot clear 430 without padding.
- LAW: on a mature encoder/serializer that ALREADY provides minimal-width primitives, a "canonical form" feature has little irreducible new logic (it wires existing encoders) -> Go LOC-wall reject. Prefer a feature whose core algorithm is NOT already in the repo's helpers. Reusable oracle technique: independent Python wire-type-preserving parser + canonical emitter, byte-exact fuzz. Sibling lesson to [[olympus-go-engineering-surface-loc-wall]].

## libpnet-sctp-chunk-layer (SHELVED too-easy — documented-spec transcription ceiling, 2026-07-25)
- Repo: libpnet/libpnet (Rust, fresh, Apache-2.0, 2580 stars, active). Invented-looking feature: a new `pnet_packet::sctp` layer (SCTP common header + TLV chunks with 4-byte padding, CRC-32C checksum, typed chunk views, DATA fragmentation/reassembly, SACK gap-ack accounting). FULLY BUILT + VALIDATED: 3 files/342 eff, 59 byte-exact tests vs scapy + reference-CRC oracle (0 mismatches), full base/new matrix green in offline non-root Docker, F2P via build-failure synth, flakiness clean, meta 421 words with EVERY signature pinned.
- ROOT CAUSE: **documented-public-spec transcription ceiling.** SCTP (RFC 4960/3309) is a named standard; once every field layout + function signature is pinned in meta (MANDATORY for fairness in a statically-typed Rust lib), the whole feature is a straightforward transcription. Local imitator sim: round 1 = 3/3 competent Sonnet solvers grasped every documented trap (LE checksum, CRC-32C, zeroed field, padding-in-CRC, relative gap offsets) but each guessed a DIFFERENT constructor signature; round 2 (pinned meta) = a single Sonnet solver ONE-SHOT passed 59/59 from meta + repo only. The ONLY thing that made it look hard was the signature coin-flip -- which is the UNFAIR fake-difficulty anti-pattern, so removing it removed the apparent difficulty.
- LAW: **a documented portable protocol/format (RFC, wire format, checksum, named codec) has a fairness ceiling: pinning the layout for fairness makes it transcribable => too-easy.** The traps are all KNOWING (documented local rules), not DOING (composition/state the transcriber can't reach). The `#[packet]` macro even AUTOMATES the padding/iteration, lowering difficulty further. Do NOT pick a documented spec for a hard problem; the difficulty must live in an INVENTED, non-transcribable SUBSYSTEM whose mechanics compose statefully (techan-costbasis, iso8583-validation, ach-reconciliation). Sibling to the documented-spec entries; confirms "reproducing a documented reference = too-easy" and "prefer an invented feature over a famous portable spec." libpnet itself stays fresh for a non-spec invented feature.

## STRATEGIC LAW — fully-documentable self-contained algorithm = transcribable = too-easy (2026-07-25)
- Two consecutive picks confirmed this: **libpnet-sctp-chunk-layer** (documented wire spec) AND **mesa-contention-allocator** (an INVENTED tiered-preemptive allocation engine). Both were built end-to-end, fully validated (oracle-checked, base/new matrix, offline Docker, flakiness), and FAIR. Both failed the difficulty bar for the same root reason.
- EVIDENCE: local imitator sim (a careful Sonnet solver given only the pinned meta + repo, no tests). SCTP: one solver ONE-SHOT passed 59/59. mesa allocator: one solver passed 31/42 but ALL 11 failures were output-REPRESENTATION shape (Grant object vs (agent_id,pool,amount) tuple, granted list vs dict, summary keys) — ZERO algorithm errors; every reservation value matched. i.e. the invented algorithm was ALSO transcribed correctly; the apparent difficulty was an under-pinned result representation (an unfair signature coin-flip, NOT real difficulty).
- LAW: **anything an author can fully specify in the meta, a careful agent can implement.** "Invented" does NOT rescue this — an invented but self-contained, fully-documented algorithm (allocation, fill, preemption, carryover) is as transcribable as a documented RFC. The residual apparent difficulty of both picks was UNFAIR output-shape coupling (Rust signature coin-flip / Python ledger-tuple shape), which must be pinned for fairness — and pinning it removes the apparent difficulty.
- WHERE GENUINE ~1/10 DIFFICULTY LIVES (per the approved corpus): EXACT-OUTPUT correctness against a COMPLEX EXTERNAL ORACLE with a LONG EDGE TAIL (CPython 3.12, SQLite JSON1, Elasticsearch, duckdb, fontTools). The meta points at the reference ("match X's behavior") which is FAIR (X is the spec) but HARD because X has hundreds of edge cases the solver must get ALL right and near-misses (55/66, 219/234) FAIL. The difficulty is the un-enumerable long tail of a real reference, NOT a self-contained algorithm the author enumerates. SCTP had an external oracle (scapy) but the FORMAT was too simple (short tail). A self-contained invented algorithm has NO tail (author enumerates everything) -> transcribable.
- PICK RULE going forward: for a hard problem, require (a) an external reference implementation/tool as the oracle AND (b) that reference having a genuinely LONG edge tail (complex real behavior) such that matching every edge is hard even when the meta names the reference. Avoid self-contained algorithms (documented spec OR invented engine) whose behavior the meta fully enumerates.
- Both artifacts kept fully-validated for reference: ../rejected/libpnet-sctp-chunk-layer/, ../rejected/mesa-contention-allocator/ (fair after representation pin; ships as a moderate Olympus if desired).

## proj4js-interrupted-homolosine (SHELVED — documented-spec port, short edge tail, 2026-07-25)
- Repo: proj4js/proj4js (JS, fresh, MIT, 2230 stars, active). Added five missing pseudocylindrical world projections (goode/igh/igh_o/natearth/natearth2) as +proj tokens. FULLY BUILT + VALIDATED: 8 files/454 human-eff, 133 tests all PROJ-9.5.1-oracle (0 mismatch over ~2500 fuzz pts), full base/new matrix green offline non-root Docker, FAIL 133/133 on base, flakiness clean, meta 175 words, passed all 3 AI reviews after R1 (added flattening discriminator + trimmed over-spec).
- ROOT CAUSE: same class as [[libpnet-sctp-chunk-layer]] and the STRATEGIC LAW above -- a faithful PORT of a documented public algorithm (PROJ goode/igh/igh_o/natearth C++). Projection math + interruption scheme + polynomial coeffs are all documented and ENUMERABLE with a SHORT edge tail; once sphere-radius=a and the canonical interruption meridians are stated (required for fairness + alignment), the whole thing is transcribable. External oracle (PROJ) exists but the behavior tail is short. d3-geo-projection also implements it publicly (port/derivative risk).
- LAW: reaffirms the STRATEGIC LAW -- a documented self-contained algorithm with a SHORT edge tail = transcribable = too-easy, even with a real external oracle and even freshly ported into a new repo/architecture. The oracle must have a LONG, un-enumerable tail (CPython/SQLite/duckdb/git/glibc-class) for genuine 1/10 difficulty. proj4js stays fresh for a long-tail feature if one exists.
- Artifacts kept: ../rejected/proj4js-interrupted-homolosine/ (all deliverables, fully validated).

## goyaml-flow-collections (SHELVED LOC-wall — localized parser bug, 2026-07-25)
- Repo: goccy/go-yaml (Go, MIT, 2209 stars, active). Feature: correct YAML 1.2 flow-context parsing (implicit single-pair mappings in flow sequences `[k: v]`; multiline flow mappings `{foo\n: bar}`; colon adjacency). Genuine, coherent, uncontested gap (proven by the vendored yaml-test-suite skip-list `failureTestNames`; fail-on-base guaranteed). Right SHAPE (long-tail external oracle = yaml-test-suite 1.2 golden `in.json`).
- ROOT CAUSE: **localized-bug LOC-wall (msgp/mesa class).** go-yaml's parser is well-structured, so the correct fix is TINY: `parseFlowSequence` single-pair detection (~28 LOC helper) + relaxing `validateMapKey`'s flow line-break rejection (~2 LOC). human-effective = **25 LOC** (raw 34, 1 file) -- an order of magnitude below the 250 floor / 450 target. The two harder edges (`:value` scanner-gluing, `[a: ]` empty value) add only ~40-60 more. Padding to 450 = dishonest + amortized.
- ORACLE LESSON: **PyYAML is YAML 1.1 and wrongly REJECTS valid-1.2 flow multiline** (`{foo\n: bar}`, `k: {\n k\n :\n v\n }`). For a YAML-1.2 lib the oracle must be the yaml-test-suite golden files or ruamel.yaml in 1.2 mode, NOT PyYAML. Picking the wrong-version reference silently inverts pass/fail.
- LAW: a mature, well-factored parser/lib's correctness gap is almost always a LOCALIZED bug (tiny irreducible logic) = LOC-wall, even when the gap is real+hard+fair+uncontested. For a >=450 Olympus you need a WHOLE MISSING SUBSYSTEM (not edge bugs) whose irreducible new logic is already 450+. Sibling to [[msgp-canonical-encoding]] (delegates-to-primitives) and the STRATEGIC LAW.
- Artifacts: ../rejected/goyaml-flow-collections/ (BASE_COMMIT + 34-LOC solution.patch, correct + fail-on-base-proven).

## STRATEGIC LAW 2 — conformance BUG-FIX = hard+fair but LOC-tiny; need IMPLEMENT-A-FEATURE (2026-07-25)
- Third pick this session: **goyaml-testsuite-conformance** (goccy/go-yaml). Fixing go-yaml's flow-context parsing to pass 6 currently-failing canonical yaml-test-suite cases (bare-dash-in-flow -> error, comma-after-tag -> error, wrong-indented-flow -> error, multiline flow-mapping keys -> correct decode). Oracle = the vendored, implementation-agnostic yaml-test-suite (go-yaml's own `failureTestNames` documents the gap). GENUINELY HARD (interdependent parser surgery, a focused agent needed 75 tool-uses / 22 min; sequence-vs-mapping split + indentation rule + tag-comma carve-out all interact) and FAIR (canonical oracle, aligned philosophy) and VALIDATED (SOL new 6/0, base 114/0, zero regressions, deterministic 3x).
- ROOT CAUSE: **a conformance BUG-FIX is surgically SMALL** — the whole fix was 47 human-effective LOC (58 insertions / 3 files). Far under the 250 sprint floor. Hard != large. Correctness fixes to a mature parser touch few lines even when the diagnosis is deep.
- LAW: the external-oracle shape has TWO sub-shapes. (a) **Fix N failing conformance cases** = hard + fair but LOC-TINY (fails the LOC floor) — this pick, plus [[olympus-net-new-loc-after-reuse]] "correctness on mature engines ~120-260 eff". (b) **IMPLEMENT A WHOLE FEATURE that must match a complex reference** = large + hard + fair (the corpus winners: starlark-format-spec / gpython-string-format implement CPython's format mini-language; SQLite-JSON1; a whole GFM extension). The WIN requires (b): a repo MISSING a feature that a complex external reference fully defines, where implementing it is inherently hundreds of LOC AND matching the reference's long edge tail is hard. A MATURE repo (go-yaml) has no such missing feature -> only bug-fixes -> LOC wall.
- PICK RULE (refined): for a hard problem, require BOTH (i) exact-output conformance to a complex external oracle with a long edge tail (the difficulty), AND (ii) the feature be a NET-NEW IMPLEMENTATION of inherently >=300 LOC, i.e. the target repo is MISSING a whole reference-defined feature (a WIP/younger impl of a big reference), not a mature repo where only edge-case bug-fixes remain. Screen candidates by "is there a whole feature this repo lacks that <reference> fully specifies?" not "does it fail some conformance cases?".
- Sibling laws: [[STRATEGIC LAW — fully-documentable self-contained algorithm = transcribable]] (SCTP, mesa). Together: WIN = implement-a-large-feature-matching-a-complex-external-reference. Artifacts kept at ../rejected/goyaml-testsuite-conformance/ (fully validated; 47 LOC under floor).

## lopdf-function-eval (SHELVED — duplicate, 2026-07-25)
- Repo: J-F-Liu/lopdf (Rust, MIT, 2206 stars, active, fresh). Feature: `lopdf::Function` evaluating the four PDF function types (ISO 32000 7.10) + arrays. FULLY BUILT + VALIDATED: 3 files/454 human-eff, 55 tests all ghostscript/ISO-oracle (0 mismatch over ~940 fuzz cases), Docker offline non-root green (base 249/0, new 55/0), FAIL 55/55 on base via build-synth, both patch orders clean, meta 223 words.
- ROOT CAUSE: flagged DUPLICATE (user). The PDF-function-evaluation / tint-transform-function capability class collides with an existing accepted problem (dedup by CAPABILITY class, not target repo). Being fresh-repo + not-a-port + long-tail-oracle did NOT save it from the duplicate/similarity gate.
- LAW: re-confirms dedup must check the ACCEPTED corpus by CAPABILITY class up front (a function-evaluator / interpreter-over-a-spec is a recurring shape). Even a technically-strong, LOC-clearing, oracle-verified build dies if the capability already exists in the corpus. Add a corpus-capability dedup pass at PICK time BEFORE building.
- Artifacts kept: ../rejected/lopdf-function-eval/ (all deliverables, fully validated).

## STRATEGIC LAW 3 — the external reference must NOT be a single readable source file (2026-07-25)
- Refines LAW 1/2. carbon-rrule-recurrence (implement dateutil RRULE in Go) was the corpus-winning SHAPE (large net-new feature vs a complex reference, 973 eff LOC, long edge tail, oracle-fuzzed to 0) and cleared every mechanical gate. But the imitator (meta+repo only) still PASSED it -- because the reference, python-dateutil `rrule.py`, is ONE public ~1100-line pure-Python file that maps ~1:1 to Go. "Implement the feature" collapsed to "port one readable file" = transcription at scale. Size/effort is NOT difficulty.
- LAW: for genuine ~1/10, the external reference must be one the solver CANNOT read-and-translate: a COMPILED/native tool (SQLite/DuckDB/CPython-C float-repr & format-spec, glibc printf/strtod/strftime, ICU, git, PCRE2) OR a large ENGINE whose behavior emerges from many interacting files, so the exact long-tail behavior can only be reconstructed from INPUT/OUTPUT, not from a source port. The author still runs the tool as a black-box oracle to fuzz to 0; the solver has only the behavior to match.
- Bonus difficulty (usually true anyway): the platform solver runs OFFLINE with no reference tool, so it must match from understanding, not by fuzzing against the oracle.
- PICK RULE (final): net-new feature, >=300 LOC, matching a COMPILED/native or many-file-emergent reference (never a single readable source file), long un-enumerable edge tail, fresh/non-derivative, exclusivity clean. carbon-rrule kept in problems/ as a validated FALLBACK (fair+solvable+LOC-clean; ships if the compiled-reference hunt fails), not shelved.

## rust-bio-genetic-code-translation (SHELVED too-easy — KNOWING wall, 3/3 Nova solved, 2026-07-25)
- Repo: rust-bio/rust-bio (Rust, MIT, 1818 stars, active, cold `orf.rs`). Feature: a `seq_analysis::translation` module (genetic-code translation, 3 NCBI tables, IUPAC resolution, CDS validation order, six-frame translated-ORF extraction on both strands with forward-coord remap, canonical longest-ORF-per-stop collapse). Fully built + validated: 3 files/275 human-eff, 49 tests, base 475/0, new 49 F2P, deterministic, oracle-verified vs Biopython.
- OUTCOME: after an orthogonal-hardening round (added canonical-ORF collapse: frames sharing a stop collapse to the 5'-most start, grouped in revcomp scan-space before remap), a real platform batch ran **3/3 Nova SOLVED** in ~6 min each, no wall, each writing its own edge tests. Prior sims: 6/6 Sonnet solved. Verdict: too-easy at every strength.
- ROOT CAUSE: **the KNOWING wall.** Genetic-code translation is well-trained biology and "longest ORF per stop" is a documented convention (EMBOSS getorf/orfipy). A FAIR spec of known semantics is transcribable by construction — Nova reused the crate's own `dna::revcomp` (already IUPAC-aware) + `orf::Finder` and slotted the module in one patch. The orthogonal collapse trap FAILED because fairness FORCED documenting the fix (meta had to state "only the 5'-most start is reported" + "on the reverse strand that 5'-most start is the larger shared coordinate") — stating the WHAT handed Nova the algorithm.
- WHY MORE TRAPS DON'T HELP: Nova writes+runs its own edge tests before finishing, so MISDIRECTION self-corrects; and every fair trap on a KNOWING feature must be documented (→ transcribable) or it pins non-standard/undocumented behavior (→ unfair 0%/FP/revert). No fair hard band exists. Confirms [[olympus-classic-algorithms-too-trained]], [[olympus-standard-construct-too-easy]], [[olympus-reproduce-known-reference-too-easy]], [[olympus-nonstandard-behavior-coordinated-zero]].
- LAW: a KNOWING library feature (known biology/math/named convention over a library of known algorithms) CANNOT be pushed to a hard Olympus band by orthogonal trap-stacking. Difficulty must live in DOING — an engine with emergent, stateful, non-transcribable semantics reconstructable only from I/O. rust-bio is a library of KNOWN algorithms → structurally the wrong shape; even pivoting inside it to "a hard algorithm" (alignment/Viterbi) hits the trained-algorithm wall. Screen picks with the imitator sim; if a capable imitator solves from meta+repo, it is KNOWING → shelve at design time, before authoring.
- Artifacts kept: ../rejected/rust-bio-genetic-code-translation/ (all deliverables, fully validated + oracle-verified).

## STRATEGIC LAW 4 — a strong agent RECONSTRUCTS any reference from training; "compiled" does not save it (2026-07-25)
- Tested LAW 3 with gogit-pathspec-matching (implement git pathspec in go-git, oracle = the compiled `git` binary, emergent across pathspec.c/dir.c/wildmatch.c). Fully built + validated: 457 eff LOC, impl fuzzed to 0 mismatches across ~40k cases vs git, matrix green, flakiness clean.
- **The OFFLINE imitator (told NOT to use git, only meta+repo+knowledge) still PASSED all 20 documented-behavior test cases** — by reconstructing git's `match_pathspec_item`/PATHSPEC_ONESTAR from its TRAINING knowledge of git's C source, and reusing go-git's existing gitignore wildmatch. "Compiled reference" gave no protection: git's source is in the training corpus exactly like python-dateutil's.
- Two compounding realizations that cap this whole family at MODERATE:
  1. **Fair tests can only assert DOCUMENTED behavior.** git pathspec's genuinely un-portable/emergent parts (common-prefix pruning, heap-UB) are UNDOCUMENTED -> untestable fairly -> excluded from tests. So the fair-testable difficulty reduces to the documented behavior, which is implementable.
  2. **Strong agents reconstruct references (documented OR source) from training.** dateutil (Python), git pathspec (C), CPython format-spec, etc. are all in-training; a careful agent reproduces them. Neither readability nor compilation stops this.
- LAW: "match a complex external reference" (compiled or not) is SOLVABLE + MODERATE for a strong single agent, because (a) fair tests cover only documented behavior and (b) the agent reconstructs the reference from training. It clears LOC and is fair, but is NOT confidently ~1/10. The genuine ~1/10 sweet spot is a reference whose DOCUMENTED behavior has a LONG tail (~20+) of INTRICATE INTERACTING rules that even a careful reconstructor gets partially wrong (CPython format-spec class) AND that is NOT already in the corpus (starlark-format-spec/gpython-string-format are). Absent that, the realistic play is: SHIP the cleanest moderate artifact and let the BOUNDED platform agents (Nova thrash/early-term, message caps) — not an unlimited imitator — set the real pass rate.
- Verdict this session: carbon-rrule-recurrence (clean: no derivative, 973 eff, clean env) and gogit-pathspec-matching (equivalent difficulty, + derivative/LOC-discount/env risk) are both MODERATE. carbon-rrule is the better ARTIFACT. gogit-pathspec kept for reference.

## risinglight-zonemap-statistics (REJECTED 2026-07-25 — Env Quality unbuildable / platform-infra, NOT too-easy)
- Repo risinglightdb/risinglight. Feature: min/max/null/sum block statistics in pg_stat.
  Fully authored + validated locally (base 88/0, new 6/0 F2P, flake-free, 403 human-eff,
  encoding-independent stats, proof unit tests). Cleared exclusivity/dedup/derivative.
- DIED on TWO unfixable, submission-INDEPENDENT platform gates:
  1. **Environment Quality FAIL**: runs `cargo build`+`cargo test` on the VANILLA repo
     (no Dockerfile, no patches) in an OFFLINE sandbox. risinglight's dep tree
     (pgwire->rustls->ring, tokio, tikv-jemalloc, ...) is not cached -> cargo DOWNLOADS ->
     offline FAIL. Everything built + all 117/89/5 tests passed; failed ONLY on the
     download. Cannot be influenced by any submission (gate ignores Dockerfile + patches).
  2. **Verify Solution FAIL**: `ring` SIGILL (illegal instruction) in the test-wrapper
     sandbox CPU/env. Builds fine locally + in the env-quality sandbox; SIGILLs in Verify.
- LAW: **Environment-Quality offline-buildability is a PICK-TIME gate as lethal as
  exclusivity/saturation.** A repo whose dependency tree isn't cached in the platform base
  image (heavy Rust deps: ring/pgwire/rustls/jemalloc/big async) FAILS Env Quality no matter
  how good the artifact is. Also: heavy asm crates (ring) can SIGILL in the Verify sandbox.
  VERIFY offline build FIRST, before authoring. Cost here: a full authoring cycle + ~6
  review rounds before the gate surfaced. See memory
  [[olympus-env-quality-offline-build-vanilla-repo]].

## gix-note-lookup (SHELVED too-easy 2026-07-26)
- Repo: GitoxideLabs/gitoxide (gix-note stub). Feature: git notes read/write/merge (fanout tree).
- Batch: Nova 2/2 legitimate PASS, ~720 LOC, 39-41 msgs, clean transcription.
- ROOT CAUSE: git-notes is a FAMOUS FULLY-DOCUMENTED spec. To pass fairness gates I documented the entire algorithm (fanout, merge, error policy) in meta -> transcribable -> ceiling ~60%, not 1/10. Difficulty lives in KNOWING (which strong models have), not DOING.
- LAW: a famous portable data-structure spec (git notes, git config, etc.), even implemented from a stub, caps near the fair ceiling because fairness forces documenting the algorithm. For 1/10 pick a subsystem whose difficulty is in DOING (many interacting edges you can't all get right), not a transcribable spec. Pivoted to gix-interpret-trailers (combinatorial edit engine + own block-detection heuristic).

## gix-interpret-trailers (REJECTED publicly-solved, 2026-07-26)
- **Repo/pick:** gitoxide `gix-object`, invented `commit::message::interpret` module porting `git interpret-trailers` (parse/placement/if-exists/config).
- **Tier/outcome:** Olympus. Passed Verify Solution, Test Fairness (3 rounds), tests-quality, necessary-info, F2P (73 tests, new 73/73->73/0, base 49/0). REJECTED at Scope-Gate as **publicly-solved**.
- **Root cause:** git ships the full reference in public `trailer.c`/`trailer.h` — parsing, config resolution, `Placement`, and the exact `if_exists` variants (`enum trailer_if_exists { EXISTS_ADD_IF_DIFFERENT_NEIGHBOR, ... }` == our `IfExists`). gitoxide ALSO already ships the core parser (`commit::message::body`). An agent can crib the entire capability; little novel machinery remains.
- **Compounding self-inflicted:** aligning detection to `body.rs` to pass Test Fairness (recognized-prefix-gated 25%, find_separator token rule) INCREASED overlap with the existing parser, strengthening the publicly-solved verdict.
- **Reusable law:** A faithful port of ANY documented reference implementation (git internals, RFC algo, named lib) is a DEAD class — publicly-solved is binary/existence-based, not contestable on quality/LOC. If the behavior has a public source an agent can inspect (git.git, another lang's stdlib, a reference lib), it is not exclusive. Prefer INVENTED features with no public reference. Also: if the target repo already ships the core machinery (here body.rs), what's left is "little novel machinery" even before considering the external reference.

## tstl-async-generators (SHELVED 2026-07-26, pre-implementation - dedup adjacency)
TypeScriptToLua async generators (`async function*` + `for await...of`). All hard gates cleared
(fresh MIT repo, 2527 stars, exclusivity clean, vanilla baseline green in the real base image, real S1
trap: `await` and `yield` both compile to `coroutine.yield` on one coroutine). Shelved by the user before
any code was written, on adjacency with `Task1/starlark-go-generators` (our own generator submission the
dedupe pass would latch onto). No batch was run, so this is NOT a difficulty datapoint - the design and
the measured environment notes (build-lualib before jest; base image sets NODE_ENV=production so a bare
`npm ci` drops jest) are kept in `../rejected/tstl-async-generators/` for reuse.

## prolog-coroutining (SHELVED 2026-07-26 - STALE DEFAULT BRANCH, new pick gate)

Repo: ichiban/prolog (MIT, 726 stars, Go, ~24k LOC ISO Prolog interpreter). Feature: attributed variables
plus coroutining (put_attr/get_attr/del_attr/attvar, attr_unify_hook/3, freeze/2, frozen/2, dif/2, when/2,
copy_term/3, unifiable/3, attribute_goals/4). Built end-to-end and fully validated: 470 human-effective LOC
/ 682 raw / 6 files, 132 F2P nodes (132/132 fail on base), base 3314 nodes green, both apply orders clean,
3x deterministic, every expectation cross-checked against SWI-Prolog 10.1.12 (49 probes, 2 documented
divergences, both untested).

KILLED BY: the repo's DEFAULT BRANCH has no commit since 2024-10-15 (21 months). `pushed_at` read as
today only because the maintainer is rewriting the whole engine on PR #347 "BinWAM" (new internal/runtime,
internal/ir; commits this week re-implementing =../2, copy_term/2, term_variables/2). So the base commit is
the engine being REPLACED - engine/env.go, engine/vm.go and engine/builtin.go are exactly what the rewrite
deletes ("golden fights current architecture", a PICK-FILTER quick disqualifier) - on top of the >=1
commit in 12 months requirement failing as a human reads it off main. BinWAM also adds a second license
file (LICENSE-binprolog).

REUSABLE LAW (new gate, run FIRST - it is the cheapest lethal check there is):
**`pushed_at` is not activity. Read the DEFAULT BRANCH's last commit date.**
```bash
gh api repos/OWNER/REPO -q '.default_branch'
gh api "repos/OWNER/REPO/commits?sha=<default>&per_page=1" -q '.[0].commit.committer.date'
```
`pushed_at` counts a push to ANY branch, including a fork-style rewrite branch or a drive-by PR, so a repo
frozen for years can look live. Also check whether the recent branch activity is a REWRITE of the files you
plan to patch: an in-flight engine rewrite makes your base commit architecturally dead even when the
feature itself is untouched and exclusivity is clean.

NOT a difficulty datapoint - no batch was run. The design is sound and the artifacts are kept in
`../rejected/prolog-coroutining/` (the SWI-oracle probe method and the CPS wake-machinery design are reusable).
There is no live alternative host for this feature: tau-prolog is dead (2023-01) and scryer-prolog already
ships attributed variables, dif and freeze.

## rbpf-isa-v4 (SHELVED too-easy 2026-07-27, Nova 4/6 = 67%) - DOCUMENTED-SPEC IMPLEMENTATION class

Repo: qmonnet/rbpf (Apache-2.0 OR MIT, 1120 stars, Rust, user-space eBPF VM). Feature: the BPF
instruction set v4 additions (RFC 9669) - signed div/mod, sign extending moves and loads, byte swap,
32-bit unconditional jump - across ebpf.rs, interpreter.rs, jit.rs (x86-64 codegen), verifier.rs,
disassembler.rs, assembler.rs and insn_builder.rs. Fully authored and validated: 342 human-effective,
7 files, 29 F2P nodes (29/29 fail on base), base 467 nodes green, 3x deterministic, conformance-suite
oracle, six AI pre-check rounds all cleared.

BATCH: Nova 4/6 PASS. Both failures were the SAME one-line assembler nit (`movsx864 r0, 5` accepted
an immediate source) from the same shared-encoder mistake, so the real difficulty was 0/6, not 2/6.
Every passer emitted `idiv` with `cdq`/`cqo` and both special-case guards; several also implemented
the cranelift backend the reference does not touch.

DIFFERENTIAL HARNESS: 28 candidate hardening probes over two rounds, run against all six patches -
ZERO divergences. Probed operand aliasing (`sdiv r1, r1`, movsx/ldxsx with destination = source), the
JIT scratch registers (destination or divisor mapped to RAX/RDX, r0/r3 preserved across a division),
buffer sizing over 600 variable-length signed sequences, stack-relative sign extending loads, backward
long-jump loops, and cross-instruction chains. No fair discriminator exists.

ROOT CAUSE / LAW: **the lead trap was a documented edge case, not a discovery.** x86 `idiv` faulting
on `INT_MIN / -1` looks like S5 dual-path, but the contract IS the fix: the moment the description
says "dividing the most negative value by -1 yields that same value and neither case may fault", the
guard is dictated. Worse, the platform's own gates FORCE that enumeration - Test Fairness demanded
the semantics, the alignment gate demanded the encodings - so the finished prompt lists every wall and
becomes a to-do list (CHECKLIST-META). Breadth across seven files bought scope, not difficulty: the
work threads cleanly, which is the tell.

**Do NOT pick "implement documented specification X in engine Y" for difficulty** - an ISA revision, a
wire format, an RFC, a language proposal. The fairness gates will make you enumerate the contract, and
an enumerated contract is transcribed. This is the ironcalc law (fair and hard cannot coexist when the
spec fixes the answer) at the scale of a whole feature rather than one trap. Twin of jet-loop-control
(standard construct) and s2-polyline (standard algorithms); the new wrinkle is that six clean AI
pre-check rounds and a 29-node F2P suite gave no warning at all - only the batch did.

Artifacts in ../rejected/rbpf-isa-v4/ (fully validated, six pre-check rounds, agent patches analysed).
rbpf itself is NOT burned: the base engine has a real interpreter-vs-JIT divergence on negative jump
immediates (`jeq r1, -1` is false in the interpreter, true in the JIT), but a fix is one insight
applied at N sites = uniform-wrap, and under floor.

## tinywasm-typed-function-references (REJECTED derivative 2026-07-27, Scope Gate) - CROSS-REPO SPEC-PROPOSAL COLLISION class

Repo: explodingcamera/tinywasm (MIT, Rust, pure-Rust wasm interpreter, default branch active 2026-07-24,
zero prior submissions). Feature: the WebAssembly typed function references proposal - concrete `(ref $t)`
types, `call_ref` / `return_call_ref` / `ref.as_non_null` / `br_on_null` / `br_on_non_null`, non-null
reference validation across tables, element segments, globals, constant initializers and locals, plus
host-API and import/export wiring. Fully authored and validated: 470 human-effective across 26 files,
49 hidden tests, official spec suite 1867/1867, zero regressions, offline image built.

VERDICT: Scope Gate REJECTED before any agent batch ran. Two flags:
- **overlap (blocker)**: "cross-repo derivative of the older accepted typed function references task;
  the extra import/archive integration does not distinguish the core task." The gate quoted the prior
  accepted submission's own description listing the identical instruction and type surface.
- **publicly-solved (low)**: merged tinywasm PR #28 already put ordinary function references into typed
  host/import/export signatures. Not fatal on its own - it is a small host-API slice - but it confirms
  the surface was partly public.

ROOT CAUSE / LAW: **for a named specification proposal, the FEATURE IDENTITY is the spec, not the repo.**
A fresh, never-submitted, actively-maintained target repo with a different runtime architecture does NOT
create exclusivity - the gate compares the core behavioral change (same instructions, same type system
extension, same validation rules) and a different interpreter around it reads as re-integration, not a
new task. Bolting on adjacent integration surface (host API, imports, exports) to inflate scope does not
distinguish it either; the gate said so explicitly.

Dedup for spec-proposal picks must therefore search the ACCEPTED corpus by **proposal / spec name across
ALL repos and ALL languages** (wasm GC, exception handling, threads, tail calls, memory64, relaxed SIMD,
component model; and likewise ECMAScript proposals, PEPs, RFC numbers) - the repo-scoped dedup that
cleared this pick is the wrong query. Compounds with the rbpf-isa-v4 law above: implementing a documented
spec is both transcribable AND collision-prone. Twin of pmcal-trading-time-engine (capability-class
collision across repos) and babel-rbnf (shared core cannot be out-added).

tinywasm itself is NOT burned - it is a cold, active, zero-submission repo. Any future pick there must be
an INVENTED engine-specific mechanic, never another proposal off the "Supported Proposals" table.

Artifacts in ../rejected/tinywasm-typed-function-references/ (complete 5-file set, spec-suite validated).

---

## mapcidr-allocation (Olympus, REJECTED TOO-EASY 2026-07-27) - the FAIRNESS RATCHET class

projectdiscovery/mapcidr, base a1c82ad7. Invented buddy-style CIDR sub-allocation subsystem:
PrefixForHosts / FreeBlocks / PlanAllocations / PlanPrefixes / Plan.String, a mutable Allocator
(Reserve, ReserveRange, Release, ReleaseRange, Allocate, AllocatePrefix, FirstFit vs BestFit,
Free/Available/Utilization/Fits/LargestFree, Compact) and a Validate reporter. Final artifact:
632 human-effective LOC across 3 files, 121 hidden tests, F2P clean (base 19/0, new 121/121 fail
on base, 121/0 with solution), 3x deterministic, go vet clean, meta 497/500 words.

BATCH RESULT: first Nova batch 0/3 but TWO were flagged agentBlameUnfair (one undocumented
malformed-assignment contract). After that was documented and the task was hardened TWICE, the
next Nova batch passed 100%. Cap is 40%. Rejected too-easy.

ROOT CAUSE / LAW - **the fairness ratchet destroys difficulty on a fully-deterministic feature.**
Every Test Fairness / alignment round demands that any behavior a hidden test pins be stated in the
prompt. On a feature whose entire difficulty IS a set of deterministic rules (placement order,
alignment, tie-breaks, error precedence, rollback, coalescing), each fairness fix converts one trap
into one sentence of specification. Ten rounds of that produced a prompt the checker itself described
as "the prompt itself is the specification" - at which point a competent agent transcribes it. The
traps were real and interdependent (largest-first placement vs input-order output; reserved-vs-allocated
tracking forced by Compact; transactional rollback across coalescing); they were also all WRITTEN DOWN,
because fairness required it.

Compounding: the 500-word meta cap became a hard difficulty ceiling. At 497/500 there was no budget
left to add a mechanic without deleting a tested one, so hardening became zero-sum. Two hardening
passes (Compact forcing three-way state accounting; partial-release + all-or-nothing ReleaseRange)
raised LOC 472 -> 632 and tests 49 -> 121 and did NOT move the pass rate down.

**Pick-time rule:** do NOT pick a feature whose difficulty is entirely "get these deterministic rules
right", in a domain agents know cold (IP/CIDR math, date math, sorting/ordering, formatting). Its
difficulty is exactly the part fairness will force you to give away. Prefer difficulty that survives
being written down: cross-subsystem inference, a state machine whose invariants are easy to state but
hard to maintain across many call sites, or behavior constrained by an external oracle the prompt
cannot restate in 500 words. If two consecutive hardening passes do not lower the pass rate, the pick
is in this class - shelve it instead of a third pass.

Artifacts in ../rejected/mapcidr-allocation/ (complete 5-file set, fully validated, submission-shaped).
mapcidr itself is NOT burned: cold repo, zero submissions, MIT, active. A future pick there must be an
invented mechanic whose correctness is NOT fully derivable from a prose spec.

## scriggo-dynamic-render (REJECTED at pick 2026-07-27 - MAINTAINER-DECLINED, zero code written)

- Repo/feature: open2b/scriggo (Go, BSD-3, 574 stars, active). Lifting the "the path of `render` /
  `extends` / `import` must be a string literal" restriction so a template can be selected at run
  time, with runtime content-format conversion.
- Death class: **Gate 8 maintainer-philosophy**, non-contestable. Issue
  [#958](https://github.com/open2b/scriggo/issues/958) is CLOSED with the maintainer (gazerro)
  writing: "The `render` operator takes a constant string as its argument, not a string variable.
  **This is the intended behavior and not a bug.** ... Once a template is compiled, Scriggo no
  longer accesses the file system ... The solution you propose - implementing a dedicated builtin
  function - is indeed the correct way to handle this use case."
- Cost: ZERO. Caught by reading the closing comment of the issue the feature would have been built
  on, before any code. Same law as taplo-reorder-comment-preservation and koto-generic-type-hints;
  the difference is that this time the scan ran at pick time instead of after authoring.
- scriggo remains fresh for a non-declined, non-documented-spec feature, but note its second death
  in this repo (range-iterators died on documented-spec transcription): its template dialect gaps
  are small and its Go-interpreter gaps are Go-spec catch-up.

## slatedb-secondary-indexes (REJECTED at pick 2026-07-27 - COLD-NOT-LIVE)

- Repo/feature: slatedb/slatedb (Rust, Apache-2.0, 3232 stars). Secondary indexes maintained across
  writes, deletes, snapshots and compaction - the machinery-riding shape that scored 1/10 on
  surrealkv-merge-operator.
- Death class: **Gate 5 cold-not-live**. The default branch takes commits daily and the open PR
  list is RFC implementations landing in the core (RFC 0031 pluggable block cache, RFC 0029 L0 SST
  allocation, multi_get, write backpressure). A young RFC-driven storage engine has no cold core,
  and its RFCs also pre-design the attractive features.
- LAW: the LSM-compaction-riding shape is still good, but it needs a MATURE, quiet LSM host. Check
  the default-branch commit CADENCE (not just recency) and the open-PR list before picking a young
  infrastructure project.

## orb-geofence-visits (SHELVED too-easy 2026-07-27) - RULES-AS-DIFFICULTY class, second confirmation

Repo: paulmach/orb (Go, MIT, 1.1k stars, 29k LOC, active source, zero prior geofence work). Invented `trajectory`
package: fix stream in, geofence visits out, streaming `Tracker` plus batch `Analyze`, with buffer hysteresis,
tentative-exit crossings, `Rejoin` joining before the `MinDwell` floor, gap handling, accuracy filtering and
settle-late emission. Fully built and validated: 78 tests / 92 nodes, base 1383 green, F2P 78/78, deterministic
3x, both apply orders, 519 raw / 328 human-effective LOC, meta 482 words, every platform check green except
difficulty.

BATCH: every Nova passed. After a full axis change (see below) Nova solved it in 35 messages, under the 40-message
long-horizon floor.

ROOT CAUSE: identical to mapcidr-allocation the same week. The whole difficulty was deterministic rules, and the
fairness gates convert each rule into a prompt sentence until the prompt is the specification. Sixteen check rounds
were spent this way: test count went 45 -> 78 (breadth raises pass rate, it does not lower it) and the prompt
saturated at 498 of 500 words, so every later mechanic had to be paid for by deleting an earlier one.

TWO HARDENING PASSES, BOTH MEASURED, NEITHER MOVED IT:
1. Test breadth plus stricter pins across eleven advisory rounds. No difficulty effect by construction.
2. A genuine axis change: `Config.Reorder`, bounded out-of-order arrival with a watermark, so fixes are held and
   processed in timestamp order. One sentence of contract with combinatorial consequences - the crossing needs the
   true predecessor, `MaxGap` is measured on sorted neighbours so a late fix erases a real-looking gap, settlement
   cannot fire while a later arrival could still join. Mutation-proven: arrival-order processing kills four tests,
   watermark-free release kills six. Nova still solved it in 35 messages.

LAW (second confirmation, promote it): a SELF-CONTAINED NEW PACKAGE cannot be hardened. It rides no existing
machinery, so there is no baseline to preserve, no dual path to keep consistent and no shared chokepoint to break;
every wall you can build is a rule you must then write down. Adding a cleverer rule - even a genuinely combinatorial
one like out-of-order arrival - does not change the class. The band is reachable only where the difficulty is an
emergent property of code that already exists: the obvious implementation is measurably wrong, and a naive fix
regresses something else.

Artifacts: ../rejected/orb-geofence-visits (all deliverables, fully validated, mutation evidence in feedback.md).
The repo itself is NOT burned - it is cold, active, MIT, and holds one unrelated prior submission.

## grex-counterexamples (REJECTED publicly-solved 2026-08-03, Scope Gate) - the BOUNDED-LIMIT PR LISTING class

- **Pick:** pemistahl/grex (Apache-2.0, 8165 stars, Rust). Counterexamples: strings the generated
  expression must not match, gating every generalizing step. Base `99cc3477`.
- **Outcome:** REJECTED at Scope Gate as publicly-solved. Merged
  [PR #26 "Add option to exclude test cases"](https://github.com/pemistahl/grex/pull/26) (2020-09-03)
  adds `--file-negative` and touches `regexp/builder.rs`, `regexp/regexp.rs`, `main.rs`, `fsm/dfa.rs`,
  `char/grapheme.rs` - the core file set of this pick. Its body says "This fixes #16".
- **How far it got before dying:** 178 tests (178/178 fail on base, 178/0 with solution), 402
  human-effective LOC across 9 files, 691 base tests green, 5-cell Docker matrix, 9 Test Fairness
  rounds to PASS, 2 Description Quality rounds, a 5-run agent batch, and a hardening pass. All of it
  downstream of a gate that was never actually run.

**ROOT CAUSE - a bounded `--limit` listing is NOT an exclusivity search.** At pick time I ran
`gh pr list -R pemistahl/grex --state all --limit 60`, saw PRs #290-#355 (all dependabot) and wrote
"exclusivity clean". PR #26 sits ~300 PRs back, outside any recency window. The CLAUDE.md procedure
requires `--search "<feature-class keywords>"`; I ran it that way for the candidate I rejected earlier
in the same session (comfy-table, killed by its PR #194) and then silently substituted a recent-PR
listing for the candidate I kept.

**SECOND ERROR - an OPEN issue is not proof of absence.** Issue #16 ("Allow to provide test cases
that must not be matched") is the maintainer's own, open since 2020, no decline, no visible
implementation, and the feature is absent from current source. It looked like a textbook cold pick.
In fact #16 was fixed by a merged PR whose feature was later reverted or lost, leaving the issue
open. Open issue + feature absent from HEAD is exactly the state a merged-then-reverted PR leaves
behind, and it reads identically to "never implemented".

LAW: run the exclusivity search by FEATURE-CLASS KEYWORD across all states, never as a bounded
listing, and never treat an open issue or an absent feature as evidence. Search terms for this pick
that would each have found #26 in one call: `negative`, `exclude`, `counterexample`. Where a
maintainer issue exists, search the issue number too - the fixing PR usually names it, and
`gh pr list --search "16"` or reading the issue's own timeline surfaces the link.

SECONDARY FINDING (worth keeping even though the pick died): the batch landed 4/5 = 80% pass, over
the 40% cap, and the diagnosis is the FAIRNESS RATCHET class again. Every evaluator wrote some form
of "the prompt precisely specifies API behavior, decision ordering, matching semantics, case
handling and CLI behavior". Nine fairness rounds each demanded one more rule be stated; a fully
stated mechanical contract is a specification an agent implements top to bottom. Hard evidence that
algorithmic subtlety could not rescue it: replacing the greedy first-fit decision loop with an
exhaustive maximal-generality search over all decision sets produced BYTE-IDENTICAL output on all
172 tests, so there was no wrong-but-plausible answer to trap. The only agent failure in the batch
came from the one requirement that was NOT stated (reuse the CLI's existing lowercase file-error
path), and fairness caps codebase-inferable requirements at one.

Artifacts: ../rejected/grex-counterexamples (all deliverables, batch results in eval-results.md,
mutation evidence and the full round history in feedback.md). The repo is burned for this capability
but the base commit, Dockerfile and offline-green harness are reusable for an unrelated grex feature.

## gopcua-monitored-item-filters (SHELVED 2026-08-03 - already-covered pick, author call)

`gopcua/opcua` @ `6ab50ba3`, MIT, 1054 stars. Feature: make the server honour the monitoring filter it
already accepts and ignores - `DataChangeFilter` (trigger, absolute and percent deadbands) and
`EventFilter` (select clauses plus a three valued content filter with the OPC UA type precedence
conversion table and the `Like` pattern language), wired into `CreateMonitoredItems` and
`ChangeNotification`.

Shelved on the author's call as an OLD pick - the capability had already been covered - not on any
gate this session's checks can see. Every automated gate the pick did run came back green: 704
human-effective LOC across 4 files, 137 F2P tests failing 137/137 on base, 1024 base cases green, both
apply orders clean, three identical offline runs of each mode, 12 of 12 trap mutations killing tests,
and a clean FP mapping in both directions. That is exactly the profile a wasted build has: nothing in
the local dedup set, the GitHub exclusivity search, or the difficulty checks flags an
already-covered capability, because none of them can see prior coverage that is not recorded here.

LAW: repo-level dedup is not capability-level dedup. `gopcua` appeared in none of `../Task*/problems/`,
`problems/`, `rejected/`, `../Aprroved/`, `../Olympus/` or any `worktrees/` directory, and the pick still
duplicated covered ground. Record the CAPABILITY, not just the repo, whenever a pick dies - that is
what this file is for, and it is the only thing a later session can grep. Dead here: OPC UA monitored
item filter evaluation (data change deadbands, event filter select and where clauses, three valued
content filter evaluation) in any repo.

Artifacts: ../rejected/gopcua-monitored-item-filters (all deliverables plus DESIGN.md; the mutation
table is in eval-results.md and the full gate record, including the five candidate repos killed
before this one, is in feedback.md). Reusable: the base commit, the offline-green Go Dockerfile, and
the `test.sh` shape that skips the DNS-dependent `uacp.TestResolveEndpoint` and serialises the two
packages that both bind port 4840.

## lalrpop-operator-precedence (SHELVED — clean-engine LOC ceiling, 2026-07-27)
- Repo/feature: lalrpop/lalrpop (fresh, MIT/Apache, 3.5k stars); yacc-style `precedence {}` block resolving LR shift/reduce (+ reduce/reduce by declaration order) conflicts in the built states. Tracks 10-yr-open issue #67; distinct from the existing `#[precedence]` grammar-rewriting attribute.
- Fully authored + cargo-verified (GNU): 20 tests, both patch orders apply, base 223 + new 19 green, regression-free across lalrpop + lalrpop-test, flakiness 3x identical. NOT a quality/fairness/exclusivity failure.
- Death class: **clean-engine LOC ceiling / LOC-short**. Human-effective = ~200 (under the 250 Olympus floor). Adding reduce/reduce-by-order moved it only 191 -> 200 (diminishing returns). The core (assign-precedence + resolve-conflict) is ~130 irreducible lines; the rest is thin cross-file wiring across 5 subsystems. Coherent extra axes (precedence-aware error diagnostics, explicit numeric levels) each add ~+30 max and would land ~230-260 with a "reporting not core" / padding discount + error/mod.rs risk.
- REUSABLE LAW (reconfirms [[lesson_clean_engine_loc_ceiling]]): a SINGLE conflict-resolution / single-operator / single-pass feature on a well-factored generator/engine is inherently ~190-230 eff regardless of how hard or cross-subsystem it "feels". Touching 5 files != 400 irreducible lines. Size the golden's IRREDUCIBLE DISTINCT logic (N cases each needing real code) at PICK time; if one algorithm/table/primitive collapses it, it's sub-floor. Precedence resolution collapses to ~2 rules (rightmost-terminal + compare-precedence) => sub-floor.
- Also noted: lalrpop self-hosted-parser regeneration made the naive solution.patch ~1MB (committed generated lrgrammar.rs); fixed by regenerating in test.sh instead of committing the snapshot (solution.patch 1MB -> 23KB). Useful pattern for any self-hosted/codegen repo.
- Artifacts: ../rejected/lalrpop-operator-precedence/ (all deliverables + DESIGN + feedback, fully validated).

## pyomo-nonsmooth-to-linear (SHELVED — DERIVATIVE, 2026-08-07)
- Repo/feature: Pyomo/pyomo (fresh repo, BSD-3, 2.5k stars, never used locally, repo quota 0/6);
  `contrib.nonsmooth_to_linear`, an exact MILP reformulation of `abs`/`min`/`max` expression
  nodes, driven by a model-wide monotonicity ("drive direction") analysis that decides per node
  whether binary variables are needed at all, plus min/max bounds support in
  `ExpressionBoundsVisitor`, `interval` and `fbbt` forward/backward propagation.
- Fully authored and validated: 437 human-effective / 681 raw across 8 files, 128 tests, base
  suite 8141 passed with zero failures, both patch orders apply and reverse cleanly, three
  identical offline runs of each mode, seven deliberate-defect mutations each killing only their
  intended tests. NOT a quality, fairness, LOC or exclusivity failure. The GitHub SIX-CHECK was
  clean (no PR or issue for the feature class, single `main` branch, the one adjacent open PR
  #3989 confined to `contrib/piecewise`), and it survived two rounds of automated review after
  fixing the module-path alignment gap and the Dockerfile install.
- Death class: **DERIVATIVE**. The platform similarity check flagged it as sharing "the same idea
  and structural approach as an existing submission". The sibling was not named, so the specific
  overlap is unknown; the plausible one is the general shape "rewrite a non-linear/non-smooth
  construct into an equivalent linear encoding with indicator variables and big-M rows", which is
  a shape several optimisation and constraint repos can host.
- REUSABLE LAW: a fresh repo and a clean local dedup do NOT protect against a derivative flag,
  because the check compares the FEATURE SHAPE across all authors, not the repo. Big-M /
  indicator-variable linearisation of a non-smooth or logical construct is now a suspect shape
  regardless of host repo. Before authoring any "reformulate X into linear rows with binaries"
  pick, assume the shape is taken and look for a different structural idea, not a different repo.
  Dead here: exact MILP/linear reformulation of `abs` / `min` / `max` / conditional expressions
  via auxiliary variables, indicators and derived big-M, in any repo.
- Artifacts: ../rejected/pyomo-nonsmooth-to-linear/ (all five deliverables plus DESIGN.md; the
  mutation table is in eval-results.md, the full gate record and the review-round fixes are in
  feedback.md). Reusable pieces: the base commit `b953cf90`, the offline-verified Pyomo
  Dockerfile (pinned `--no-build-isolation` editable install), the `test.sh` shape, and the
  solver-free exactness oracle (enumerate the indicator assignments, intersect the interval each
  generated row leaves for the auxiliary variable) which works for any big-M encoding.

## Pick-time kills, Python discovery sweep (2026-09-05, zero code written)

Five candidates died at PICK time during one autonomous Python discovery pass. None reached
authoring, so none has a `rejected/` folder; recorded here so the same ground is not walked
twice.

- **lark-parser/lark, scoped `%ignore`** (issue #629, maintainer-endorsed, unimplemented since
  2020). DEAD on exclusivity: **PR #631 "Scoped ignore" is CLOSED with a published diff**. The
  issue thread even carries the maintainer's design sketch, which reads exactly like a clean
  uncontested gap. Confirms that a maintainer-endorsed open issue is not evidence of absence -
  search PRs by feature class, all states, before believing an open issue.
- **gboeing/osmnx, turn restrictions** (issue #22). DEAD on maintainer philosophy: gboeing
  closed it with "it looks like it's beyond the scope of OSMnx ... a robust routing package
  built on top of OSMnx could perhaps be a better future home". Closed in 2017, so it is far
  outside any recency window.
- **omry/omegaconf, `Union` in structured configs** (issue #144, open since 2020). DEAD:
  shipped across a dozen merged PRs in 2026 (#1262, #1275, #1353, #1354, #1355). An issue can
  stay open long after the capability lands.
- **sunpy/sunpy, solar surface area and the millionths-of-hemisphere unit** (issues #1851,
  #7420, both maintainer-endorsed and open). DEAD on exclusivity: closed PRs **#6842**, **#7444**
  and **#7791** all carry diffs for that capability.
- **construct/construct** (deferred auto-allocating pointers) and **mongomock/mongomock**
  (`arrayFilters` and the positional update operators). Both DEAD on the activity gate: last
  push 2025-04-22 and 2025-06-30 respectively, over 12 months before the pick.

Also re-confirmed dead by the LICENSE-LABEL gate in one API call each (SPDX `NOASSERTION`):
`jcmgray/quimb`, `davidhalter/jedi`, `hgrecco/pint`, `mahmoud/glom`, `enjoy-digital/litex`,
`lmfit/lmfit-py`, `enthought/traits`, `AtsushiSakai/PythonRobotics`, `ompl/ompl`. Add these to
the known-affected list alongside LibCST and the others.

**LAW (cheapest ordering for a Python sweep).** Run the gates in this order, because each is
one API call and kills more candidates than the next: (1) `gh api repos/O/R -q '.license.spdx_id'`
must be a real SPDX id; (2) `pushed_at` within 12 months and `archived` false; (3) stars >= 500;
(4) `gh pr list --state all --search "<feature class>"` for the specific capability; (5) read the
closure comment of any matching issue for a maintainer decline. Do not read a line of source
until all five pass. In this sweep the license and activity gates alone removed 11 of 20
candidates before any code was opened.

**SECOND LAW (mature repos).** `quantumlib/Cirq` was dropped after reading its source: every
capability gap found was either bug-fix sized (LOC wall) or a documented portable spec (QASM 3,
a dead class). A repo that has been developed hard for years has no >=250-effective-LOC gap
left that is not a spec transcription. Prefer a repo whose gap is a whole missing *dimension*
of an existing subsystem - the sunpy pick that survived was "the container type carries a mask
and an uncertainty that every method drops", which is nine surfaces of one missing dimension
rather than one missing feature.

## glom-persistent-updates (SHELVED 2026-09-08, license gate)

`../rejected/glom-persistent-updates-LICENSE-GATE`. **mahmoud/glom**, copy-on-write deep updates
(`Amend`/`Excise`/`Insert`/`Rekey`/`Revise`/`Batch`). Authored end to end before the gate was
caught: 918 raw / 469 human-effective LOC over 4 files, 115 tests, four-cell matrix green in the
container offline as a non-root UID, eight mutants all caught, naive benchmark 89/115.

ROOT CAUSE: `mahmoud/glom` is already on the LICENSE-LABEL list at the end of this file. The repo
ships a BSD 3-Clause LICENSE file, and `gh api repos/mahmoud/glom -q '.license.spdx_id'` still
returns `NOASSERTION`, which is what a pick-time gate reads. The API answer was seen at pick time
and talked past on the strength of the LICENSE text; this file was never grepped for the repo name.

LAW: the FIRST gate on any candidate is `grep -i "<owner>/<repo>" Instructions/TOO-EASY.md`, before
the five API gates. The dead list is only worth keeping if it is read. And `NOASSERTION` is fatal on
its own: what the LICENSE file says is irrelevant, because the gate reads the label, not the file.

## griffe-generic-specialization (REJECTED 2026-09-08, publicly-solved)

`../rejected/griffe-generic-specialization-PUBLICLY-SOLVED`. **mkdocstrings/griffe**, generic type
argument binding through class hierarchies (`Class.type_bindings`, `Alias.type_bindings`,
`specialize`, `bind_type_arguments`). Authored end to end over ~40 revision rounds: 327
human-effective LOC over 4 files, 60 tests, F2P clean, 13 mutants all killed, an 8-case
finding-regression sweep at 0 escaping, ruff and ty green, flakiness identical 3 of 3, solvability
2 of 10 on a fresh Nova batch.

ROOT CAUSE: [`jonghwanhyeon/griffe-generics`](https://github.com/jonghwanhyeon/griffe-generics)
v1.0.13 already implements the core engine, and it is **linked from the pinned repo's own docs** at
`docs/extensions/third-party/generics.md`. The platform scored it at 32 of 60 graded functions
(53.3%): hierarchy binding map, composed scoped resolution, recursive annotation transformation,
copy-before-specialization of inherited members. A separate Medium overlap flag also fired against an
earlier submission, 207 of 453 authored lines.

THE MISS, and it is the expensive kind. The prior-art signal was raised by a reviewer as a P6 mid-arc
and I investigated it: pulled the extension source, found
`if subscript.canonical_name not in {"Generic", "Protocol"}: continue`, and concluded the extension
handles only pre-PEP-695 `Generic[...]` while this task is PEP 695 only, therefore differentiated.
That reasoning was about FEATURE COVERAGE. The gate is about ENGINE REUSE. The extension's MRO walk,
bound-type map, and recursive expression substitution are the whole difficulty; the pinned base
already exposes PEP 695 `type_parameters`, so retargeting that engine is wiring, not invention.

LAWS:

1. **Grep the target repo's own `docs/` for a third-party extension implementing the capability,
   at PICK time.** `docs/extensions/third-party/*.md` is a curated list of exactly the things that
   already solve problems in this repo. One `grep -ril "<capability>" docs/` would have killed this
   pick before a line was written.
2. **Differentiate on the ENGINE, not the feature matrix.** "The public code targets the old syntax
   and we target the new one" is not exclusivity when the pinned base already models the new syntax.
   Ask instead: does the public code contain the traversal, the substitution, and the
   non-mutation strategy? If yes, the pick is dead however different the surface list looks.
3. **A P6 prior-art flag mid-arc is a STOP, not a research task.** It was raised, investigated,
   argued down, and the arc continued for another twenty rounds. When a reviewer names published
   code that overlaps the central capability, shelve unless the diff shows no engine overlap.
4. Corollary to the exclusivity rule already in CLAUDE.md: that rule says to search the repo's PRs
   and issues. Extend it to the repo's DOCS, which is where a maintainer links the solutions they
   chose not to absorb.

## lark-ignored-trivia (SHELVED LOC-SHORT 2026-09-08 - recurrence of the hayagriva fresh-LOC wall)

- Repo/feature: `lark-parser/lark` (MIT, 5978 stars, Python, zero runtime deps), base `9a4fb9c7`.
  New `keep_ignored=True` option retaining `%ignore`d text as positioned `Token`s with a new
  `Token.is_ignored` flag, plus a placement kernel that puts each retained token into the deepest
  tree node whose span contains it (root fallback for leading/trailing), preserving source order.
- Built and WORKING end-to-end before shelving: base suite green (pytest exit 0, no regressions),
  exact round-trip verified (`''.join(token leaves) == source`) under `keep_all_tokens=True` across
  ALL FOUR parser/lexer combinations (lalr/contextual, lalr/basic, earley/basic, cyk/basic).
  Placement, source ordering of adjacent trivia runs, and `is_ignored` flags all confirmed correct.
- Death class: **LOC-SHORT.** Measured `human-effective` = **112** across 5 files (135 raw) against a
  250 hard floor and a 450 design target. Natural completions (Reconstructor integration, Transformer
  transparency, dynamic-lexer support) were estimated at only ~250-300 combined, so reaching 450 would
  have been breadth-padding, which is its own reject.
- EVERY other gate was green, several of them strongly: exclusivity clean (no PR in any state
  implements trivia retention); maintainer philosophy POSITIVE (the inverse of taplo) - in open issue
  [#1213](https://github.com/lark-parser/lark/issues/1213) maintainer erezsh writes lark should
  "support putting the ignored tokens directly back in the tree, which is also requested often by our
  users"; repo never used in this workspace; 0 prior submissions; base == HEAD so no post-base risk;
  repo suite deterministic in 12s.
- **REUSABLE LAW (reconfirms [[hayagriva-csl-flipflop]]): estimate accuracy is the real failure, not
  judgment.** The DESIGN.md sketch predicted ~450 human-effective; reality was 112, a **4x
  over-estimate**. A design-time file-footprint table with guessed line counts is NOT a measurement.
  Calibration datapoint now recorded for Python: a 5-file, genuinely cross-cutting lark change
  (lexer + conf + options + kernel + frontend) with a real algorithmic kernel = 135 raw / 112 eff.
  Anything targeting 450 eff in a mature compact Python library needs ~4-5x that footprint.
- **SECOND LAW: prefer languages whose irreducible logic is line-expensive.** Python compactness works
  against the LOC floor; the same kernel in Rust or Go is 2-3x the lines. The corpus being 9/16 Rust
  is not a coincidence.
- Artifacts were kept at task87/rejected/lark-ignored-trivia-LOC-SHORT, no longer on disk (DESIGN.md, working
  solution.patch, feedback.md with the full gate analysis, eval-results.md).

## gluesql-grouping-sets (REJECTED PLAGIARISED 2026-09-08 - PORT-OF-REFERENCE recurrence, caught by the user)

- Repo/feature: `gluesql/gluesql` (Apache-2.0, 3117 stars, Rust), base `10570bb7`. `GROUP BY
  GROUPING SETS / ROLLUP / CUBE` + `GROUPING()` bitmask + `agg() FILTER (WHERE ...)`.
- Built end-to-end and FULLY validated: 23 files, 579 raw / **417 human-effective**, 57 tests
  (52 F2P + 5 deliberate regression guards), base suite 793 green in BOTH states, all four
  validation cells correct, both patch orders apply and reverse-apply cleanly, base 3x and new 5x
  deterministic, `cargo fmt --check` and `cargo clippy --all-targets -- -D warnings` both clean,
  JUnit id sets stable and the build-failure fallback exactly reproducing a real run's id set,
  meta 522 words pure ASCII. NOT a quality, fairness, LOC, flakiness or harness failure.
- Death class: **PUBLICLY-SOLVED / port-of-reference.** GROUPING SETS, ROLLUP, CUBE, GROUPING and
  FILTER are all standard SQL implemented in PostgreSQL (`src/backend/executor/nodeAgg.c`,
  `groupingsets` planning), DuckDB, DataFusion, Spark and MySQL (`WITH ROLLUP`). What remained was
  adaptation to gluesql's ast/translate/plan/executor shape and API wiring.
- **ROOT CAUSE: a RECURRENCE of a law already in this file, not a new class.** See
  [[clarabel-relative-entropy-cone]] ("exclusivity searching was thorough but scoped WRONG ... the
  SIBLING ECOSYSTEM was never searched at all"), [[turf-antimeridian-split]] and
  [[gix-interpret-trailers]]. Exclusivity was checked EXHAUSTIVELY but only INSIDE the target repo:
  canonical org, PRs in all states, issues, the maintainer roadmap #1684, post-base commits. Two
  candidate features (UNION PR #1899, RIGHT OUTER JOIN PR #2000) were correctly killed by that
  same in-repo search, which made the search FEEL rigorous and hid that its SCOPE was wrong.
- **The tell was in my own DESIGN.md:** section 13 listed the difficulty lever as "exact oracle -
  PostgreSQL / DuckDB semantics". **Naming another implementation as your correctness oracle is a
  confession that the feature is publicly solved.** If you can validate by comparing against a
  sibling project, the sibling has already implemented it.
- **REUSABLE LAW (new pick-time gate): STANDARD-SPEC FEATURES IN ANY ENGINE ARE PUBLICLY-SOLVED BY
  DEFAULT, exactly like named mathematical objects.** A SQL clause, a language construct, a
  protocol message, a file-format field, a CSS property - if it is in a published standard or in
  two or more sibling implementations, adding it to one more engine is adaptation, not invention.
  Search the DOMAIN by the CAPABILITY name (not the repo API name) before authoring: for SQL that
  means PostgreSQL, DuckDB, SQLite, MySQL, DataFusion, Spark.
- **Corollary - what IS exclusive:** (1) a genuine correctness bug in the repo's OWN logic, which
  by construction exists nowhere else; (2) an integration between two features that coexist only
  in this repo; (3) a feature over the repo's OWN invented model (its DSL, config schema, plugin
  or storage abstraction) where no sibling exists to port from.
- **Cost:** a complete authoring arc (design, ~420 eff implementation, 57 tests, a full Rust JUnit
  harness meeting the 8-rule reporter contract, patches, full validation).
- Artifacts were kept at task87/rejected/gluesql-grouping-sets-PLAGIARISED (no longer on disk). The Rust JUnit
  harness in its `test.patch` is reusable host-agnostically: stable stage::target::name ids, a
  build-failure fallback that enumerates `#[test]` names so its id set exactly equals a real run's,
  control-byte stripping before XML, and per-stage diagnostic attribution.

## injector-child-injector-layering (SHELVED LOC-SHORT 2026-09-25 - design-time prototype)

`../rejected/injector-child-injector-layering-LOC-CEILING`. **python-injector/injector** (1539 stars,
BSD-3). Maintainer-specified child-injector layering: dependency-aware `@singleton` placement (#207,
the case davidparsson flagged and PR #216 left open), child multibinds extending the parent's (#297,
davidparsson), plus Guice-style `PrivateModule` / `Binder.expose`. Exclusive, cold, maintainer-blessed,
and a genuinely repo-specific trap web. A working prototype measured **100 human-effective** in one
file. LAW (recurrence of lark-ignored-trivia / cerberus): on a compact single-module Python library a
maintainer-blessed semantic fix is a small dependency walk; prototype the reference and run the hook
BEFORE writing DESIGN.md, and treat "one elegant walk over existing machinery" as a Gate 4 kill.

## ikpy-coupled-joints (SHELVED PLAGIARISM 2026-09-29 - before any platform push)

`../rejected/ikpy-coupled-joints-PLAGIARISM`. **Phylliade/ikpy** (1035 stars, Apache-2.0). URDF `<mimic>`
and MJCF `<equality><joint polycoef>` couplings honoured by forward/inverse kinematics (followers never
active, `active_to_full` fills them, dependency-ordered evaluation, cycle and infeasible-limit
`ValueError`s, polynomial admissible ranges selected by the starting value), URDF continuous joints,
and a `KinematicTree` solving several chains that share joints by name (Pepper hand as the in-repo
motivation). Marked as plagiarism by the user after a full local build: 53 tests, validation matrix
clean, 5x deterministic, 287 human-effective. LAW: on a small robotics library, mimic joints are the
author-obvious pick (the repo's own bundled model carries `<mimic>` tags the parser drops, and
continuous joints are an open issue), so the in-repo exclusivity scan says nothing about the
cross-author corpus. Treat the obvious "finish the URDF spec" features of a kinematics library as
presumed-taken, and budget for the LOC floor early: the coupling core alone measured 151
human-effective and only reached the floor by bundling three capabilities.

## rdb-stream-group-trim (REJECTED "Repeats your earlier tasks" - 2026-09-29, OWN-RECIPE REPEAT)

- Repo/feature: HDT3213/rdb (Go). A `stream` command / `helper.StreamReport` that reports each stream in a dump as Redis 8.0 `XINFO STREAM key FULL` shows it (read counters, lag and its estimator, pre-7.0 load rules, consumers with signed times), optionally after a simulated XTRIM (MAXLEN / MINID, `~`, LIMIT, whole-key drops, stored-length arithmetic). Fully built: 445 human-effective LOC over 5 files, 94 hidden tests, all seven platform checks green together, every rule fuzzed against real Redis 6.2 / 7.0 / 8.0 with zero mismatches. STANDARD mode; batch 2 was 1/10 but repriced to 8/10 once an unstated bound was fixed, so it had just been hardened with the consumers section.
- Death class: **OWN-RECIPE REPEAT at submit.** Blocker text: "repeats the recipe of your earlier task(s) Add a sort command that answers SORT_RO on RDB dumps: add a filtered CLI/helper that simulates Redis command behavior for RDB keys and writes a JSON report." The platform compares a new task against the SAME author's earlier tasks by recipe (CLI command + helper(rdbFilename, outputFilename, options) + key filters + "answer Redis command X on a dump" + JSON array), not by subject. A different Redis command (XINFO/XTRIM vs SORT_RO) did not count as different work.
- Its suggested redirection ("change shared stream decoding or error handling for every command that reads streams") was ALSO already taken by the same author: rdb-aof-replay (new input for every command) and rdb-integrity-check (decoder error handling / skip-corrupt). With 9 rdb tasks the repo's recipe space was spent, and it was over the 6-per-repo cap anyway.
- LAW: **before scope-locking on a repo you have used before, list your own prior tasks on it and name each one's RECIPE (the shape of the change: new command + JSON report, new input for every command, decoder check, file writer...). A new pick must use a recipe none of them used, not just a new subject.** Two tasks with the same recipe on one repo is a repeat even when the Redis command, data type and algorithm all differ. And respect the per-repo cap: it was already exceeded here, and the recipe check is what enforced it.
- Artifacts: `../rejected/rdb-stream-group-trim-REPEATS-OWN-RECIPE/` (full 5-deliverable set + DESIGN.md, feedback.md, eval-results.md, agent runs of both batches).

## jd-three-way-merge (SHELVED PLAGIARISM 2026-09-29 - before any platform push)

`Task117/rejected/jd-three-way-merge-PLAGIARISM`. **josephburnett/jd** (2308 stars, MIT). `ThreeWayMerge(base, ours, theirs)` plus a `jd -3` CLI mode: diff3 over jd's list alignment, keyed-set and multiset merging, conflicts returned as a jd `Diff` that patches the merged document into the theirs-resolution. Fully built: 309 human-effective, 65 tests, matrix clean, 5x deterministic. Marked as plagiarism by the user. LAW: the author's own corpus already holds `similar-three-way-merge` ("Add three-way and N-way merges to the diff library") and `dictdiffer-keyed-lists` (merge conflict rules); "add a three-way merge to a diff library" is ONE recipe regardless of repo, language or data model. Before scope-locking on any diff/patch library, grep every own-task title for merge / patch / delta / diff-algorithm recipes and treat each as taken.

## terminal-to-html-scroll-regions (SHELVED LOC-SHORT 2026-09-29 - design-time prototype)

`Task117/rejected/terminal-to-html-scroll-regions-LOC-CEILING`. **buildkite/terminal-to-html** (Go, MIT). A coherent terminal-emulation family (ICH/DCH/ECH/REP, IL/DL, DECSC/DECRC, alternate screen, IRM, DECAWM, combining marks) measured 163 then 216 human-effective. Well-factored screen model compresses every escape to a few lines; recurrence of the clean-engine LOC ceiling.

## tiny8-interrupts-peripherals (SHELVED LOC-SHORT 2026-10-03 - design-time prototype)

`Task127/rejected/tiny8-interrupts-peripherals-LOC-CEILING`. **sql-hkr/tiny8** (1385 stars, MIT, Python).
Interrupt service (I-gated, lowest vector first, one-instruction hold after sei/reti) plus a memory-mapped
device bus with a Timer (prescale, clear-on-compare, write-1-to-clear flags), a SerialPort (level-triggered
receive, latched transmit-complete), a PinPort and SREG/SP in I/O space. Docs list both as missing,
exclusive, maintainer AVR-oriented, and a real hidden trap (the step tracer reads every RAM address through
`read_ram`, so a read-sensitive register gets drained by the tracer). Measured: ~140 human-effective at a
~220-word contract, **215** (padding-floor 157) at the full ~330-word design. LAW (4th recurrence after
lark / injector / terminal-to-html): a register-and-flag peripheral model is one small state machine per
device behind a ten-line dispatch; on a 3k-line Python simulator whose only code-rich subsystem (the
assembler) is already taken, no natural feature clears 250 at 200 words. Prototype and run the hook
before DESIGN.md; on compact Python repos pick language-processing or algorithmic engines, not device models.

## pyflakes-cpython-scope-rules (SHELVED LOC-SHORT 2026-10-03 - design-time prototype)

`Task127/rejected/pyflakes-cpython-scope-rules-LOC-CEILING`. **PyCQA/pyflakes** (1462 stars, MIT). Report
CPython's compile-time global/nonlocal errors, the comprehension assignment-expression rules, `yield` in
comprehensions and the #503 class-scope visibility rule. Maintainer-invited (#249 help wanted, asottile on
#503), quiet, `compile()` is an exact oracle. Complete prototype: **143 human-effective**. A rule list over an
existing scope model is a few set lookups per rule. LAW (5th recurrence): on a compact checker, breadth of
rules does not buy LOC; measure before DESIGN.md.

### Screening heuristic learned on Task127: the PR FLOOD

Count distinct non-bot PR authors in the last 90 days before authoring. agronholm/typeguard (~25 accounts since
July, each fixing one documented gap), python-humanize/humanize (42), python-bibtexparser (several
AI-shaped "contract"/"profile" PRs) all show the same pattern: other authors are mining the repo, so global
saturation and similarity risk are high even when our local count is zero. Quiet repos (0-2 outside authors)
are the ones worth authoring on.
