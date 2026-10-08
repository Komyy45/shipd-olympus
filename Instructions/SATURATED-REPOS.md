# SATURATED-REPOS — do-not-pick blocklist (repo-level)

Repos to AVOID at pick time because of over-use / quota exhaustion. Check this file BEFORE scope-locking any repo (`PICK-FILTER.md § Gate 10 REPO-QUOTA`). This is repo-level saturation; for dead DIFFICULTY classes (uniform-wrap, saturated-port, membership-contract, etc.) see `TOO-EASY.md` instead.

Two reject reasons live here:
- **GLOBAL-SATURATED** — the platform itself flags the repo as heavily over-used (all authors combined). It warns at submit and applies EXTRA review scrutiny; tasks are far more likely to be duplicate / low-novelty. Treat as effectively unpickable.
- **OUR-CAP-REACHED** — we have already shipped ≥6 submissions for the repo (our per-author 6-cap). The platform warns at submit. Do not add more.

Caps recap (admin 2026): ≤6 per repo per author, ≤3 per repo per week, global ≤50 per repo across the whole quest. Detail: `RULES.md § Repository Requirements` + `CLAUDE.md § RULE UPDATE 2026-06-26`.

---

## A. GLOBAL-SATURATED (platform-flagged over-used — all authors)

| Repo | Subs (platform) | Stars | Note |
|---|---|---|---|
| [deepnoodle-ai/risor](https://github.com/risor-io/risor) | **78** | 902 | Platform-confirmed 2026-07-02. The MOST over-used seen AND the LOWEST-star (902) — proves submission-count is UNCORRELATED with stars. Do NOT author risor. |
| [tobymao/sqlglot](https://github.com/tobymao/sqlglot) | 62 | 9373 | Platform-confirmed 2026-07-02. Do NOT author sqlglot. |
| [open-policy-agent/opa](https://github.com/open-policy-agent/opa) | 60 | 11900 | Platform: "heavily over-used ... strongly recommend choosing a different repository." UNSUBMITTABLE — killed a fully-validated Olympus build. Do NOT author opa. |
| [dop251/goja](https://github.com/dop251/goja) | 57 | 6976 | Platform-confirmed 2026-07-02. Do NOT author goja. |
| [cue-lang/cue](https://github.com/cue-lang/cue) | recon-saturated | 6175 | Recon-DEAD 2026-07-10 (not platform-count, our gate): 6.2k household config-lang (>5k presumed-saturated) + **develops on GerritHub → the mandatory SIX-CHECK is structurally BLIND** (`gh pr list --state merged` returns empty; merges are direct pushes with `Reviewed-on: review.gerrithub.io`) + maintainer FIREHOSE (75 `internal/core/adt` commits in 90d) actively closing the incomplete-corner gap-class an f2p would target. ⭐ GERRIT-DEV = SIX-CHECK-BLIND is a new do-not-pick signal (any Gerrit/mailing-list-dev repo: cue, some Go-team repos). Do NOT author cue. |
| [python-attrs/cattrs](https://github.com/python-attrs/cattrs) | **50** | 1047 | Platform-confirmed 2026-07-28: "heavily over-used (50 submissions already) ... strongly recommend choosing a different repository." Killed a fully-built + fully-validated Olympus (shared/cyclic object references, 326 human-eff, 86 F2P, base 970 green, both apply orders, deterministic 3x) in `../rejected/cattrs-shared-references/`. ⭐ SECOND proof that the star-proxy is FALSE: 1047★ and NICHE-looking, yet at the global cap. cattrs/attrs is the author-obvious pick for "serialization / (de)structuring library" the same way goja is for "clean VM" — the class saturates, not the star count. The GATE-ORDER LESSON: our pick-time checks (license, stars, activity, submodules, offline suite, exclusivity PR-diff, LOCAL dedup) CANNOT see the global count; only the platform "Learn more" page can, and it is checked at SUBMIT. For any repo that is the obvious host for a whole tooling category, treat it as presumed-saturated and verify on the platform BEFORE authoring. Do NOT author cattrs. |
| [prompt-toolkit/python-prompt-toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) | **BLOCKED** | 10544 | Platform-BLOCKED 2026-07-28, same day as cattrs. Killed a fully-built + fully-validated Olympus (multiple cursors as an editing mode of `Buffer`: 437 human-eff / 3 files / 118 F2P tests, base 156 green, both apply orders, 3x deterministic offline) BEFORE any batch ran. Household-name library that IPython / ptpython / ipdb / click-repl all depend on = the presumed-saturated profile our own PICK-FILTER names (>5k stars, obvious host for "interactive CLI / REPL"). Artifacts in `../rejected/prompt-toolkit-multiple-cursors/`. **SECOND kill 2026-08-06:** a fully-built ranged-diagnostics Olympus (451 human-eff / 8 files / 183 F2P tests, base 156 green, both apply orders, 4x deterministic offline, 8 mutation probes clean) authored WITHOUT reading this file -- artifacts in `../rejected/prompt-toolkit-ranged-diagnostics/`. Two different features, same repo, same waste: the repo is the gate, the feature never rescues it. Do NOT author prompt_toolkit. |
| [mvdan/sh](https://github.com/mvdan/sh) | **OVER-USED** | 7413 | Platform-flagged 2026-07-29. Killed a fully-built + fully-validated Olympus (real file descriptors for the interpreter: descriptor table, `{name}` allocation, dup/move/close, scoped-vs-persistent redirects, subshell isolation, `read -u`, `test -t`, `coproc` -- 341 human-eff / 6 files, 12 F2P nodes, base 18640 cases zero regressions, both apply orders, 3x deterministic offline) BEFORE any batch ran. Artifacts in `../rejected/mvdan-sh-file-descriptors/`. ⭐ THIRD proof of the author-obviousness law in as many weeks (after cattrs 1047★ and prompt_toolkit 10.5k★): mvdan/sh is THE Go shell parser/interpreter, the obvious host for the whole shell-tooling category. Our OWN `REPOSITORIES.md` ranks it "Tier 1 / BEST BET" -- which should be read as a WARNING, not a recommendation: a repo our notes call obvious is a repo every other author already reached. Do NOT author mvdan/sh. |
| [rhaiscript/rhai](https://github.com/rhaiscript/rhai) | derivative-saturated | 5474 | Recon-DEAD 2026-07-11 (not platform-count, our gate): a clean general-purpose embedded scripting-engine VM = the EXACT author-obvious class THE PATTERN names (goja/gopher-lua/risor/tengo/expr/cel). Confirmed via a fully-validated spread-operator Olympus (261eff/48 tests) killed **DERIVATIVE across 2 rounds (88%→82%)** vs a prior-author pipeline twin the GitHub SIX-CHECK could not see. The 5 dedup candidates prove the whole SYNTAX-SUGAR space is taken: spread (2+), destructuring/rest-patterns in let/const/for (3+), tuple type. Pipeline operator `\|>` is maintainer **wontfix** (PR #1061 CLOSED, issue #1062 CLOSED). Remaining deep gaps are shallow (mixed-numeric only `sort()` rejects; max/min/contains/dedup/eq already coerce) or pattern-adjacent (switch value-binding ~ destructuring). Do NOT author rhai syntax/collection features; a non-derivative pick would need an INVENTED deep-engine wrinkle (optimizer/dispatch/closure correctness bug) AND still carries the invisible pipeline-collision risk of any author-obvious VM. Prefer an obscure-domain deep engine instead. |

| [JWock82/Pynite](https://github.com/JWock82/Pynite) | mined by others | 722 | Recon-DEAD 2026-08-08 (our gate, not a platform count). A fully built + validated response-spectrum Olympus was killed **derivative at 78%** against a prior-author Pynite submission from 2026-06-16; the SAME similarity report surfaced two more Pynite submissions from other authors (linear buckling 2026-06-22 matching open issue #309, and plate/quad self-weight mass + mass participation 2026-08-08). Our local dedup showed ZERO hits and a 0-issue/0-PR exclusivity scan on the exact feature -- neither can see the platform corpus, so both gave no protection. Add a prior local abandonment (`../rejected/pynite-semirigid-connections`) and an Environment Quality FAIL (the suite forces TkAgg and renders through VTK, so it needs a provisioned X server) and the repo has now cost three cycles. ⭐ Also the origin of the law now in `TOO-EASY.md`: **a named textbook analysis mode on a domain library is a derivative magnet** -- other authors independently reach for the same chapter headings (response spectrum, buckling, mass participation), so the whole dynamics/eigen/mass space went while we were looking. Do NOT author Pynite. |

| [mikedh/trimesh](https://github.com/mikedh/trimesh) | ours already shelved x2 | 3642 | Recon-DEAD 2026-08-09 (our gate). `../rejected/trimesh-manifold-editing` (manifold local editing: collapse/flip/split + decimation, 447 human-eff, 75 tests, five revision rounds, every platform check green) was shelved, and a second full build on the same repo -- `../rejected/trimesh-mesh-intersection-curves` (surface intersection curves, coplanar overlap, pierce points, point insertion; 459 human-eff, 76 F2P, 12/12 mutation battery, both apply orders, deterministic) -- was authored end to end before the first one was noticed. The environment is genuinely excellent (MIT, pure Python, every model bundled, vanilla suite 748 passed / 1 skipped offline as uid 1000 in ~8 min), which is exactly why it is worth writing down that the repo is spent for us rather than rediscovering it a third time. Do NOT author trimesh. |

| [georust/geo](https://github.com/georust/geo) | mined by others (>=2 on ONE feature) | 1912 | Recon-DEAD 2026-08-17 (our gate, not a platform count). A fully built + validated polygonize Olympus (470 human-eff, 84 F2P, 2300-case zero-mismatch GEOS oracle, 8/8 mutation probes) was killed **DERIVATIVE at 86%** against an older submission that had reached the SAME architecture (already-noded input, endpoints-only nodes, cascading dangle prune, minimal face rings, CCW shells / CW holes, innermost containing shell). The same report surfaced a THIRD `Polygonize` submission (rated Adjacent, a full-noding variant). Our local dedup showed zero hits and the GitHub scan was spotless -- `polygonize`/`polygonizer`/`linemerge` returned ZERO across all PRs and issues in every state, and all 30 branches were enumerated -- and none of that can see the cross-author corpus. Our added scope (coincident-edge detection, canonical winding/ordering) was dismissed as "extensions/trimmings rather than a different core behavior". Two independent authors picking the same capability on the same repo IS author-obviousness: geo is THE Rust geospatial library, so it is the obvious host for the whole computational-geometry category, exactly like cattrs for (de)structuring and mvdan/sh for shell tooling. Treat geo as presumed-saturated. Artifacts in `../rejected/geo-polygonize-DERIVATIVE/`. Do NOT author geo. |

**Presumed-saturated (famous, NOT yet platform-verified — check before investing):** python-attrs/attrs, pydantic, marshmallow, msgspec and any other "the" library for a whole Python tooling category (cattrs at 1047★ hit the 50 cap — the category, not the star count, is what saturates), dgraph-io/badger (15.7k★), dream-num/univer (13.3k★), gopher-lua (6.9k★), apache/calcite (5.1k★ — the flagship JVM SQL query planner = textbook "SQL-tool class" author-obviousness, same class as sqlglot 62-DEAD; ALSO a prior build-verified structural-law collapse for gap-fills — verify platform sub-count before investing), and any household-name clean VM / SQL tool / policy-config lang.

When the platform shows a "this repository is heavily over-used" warning for a repo you were about to pick, ADD IT HERE (repo + sub-count + stars + the warning text) and pick a different repo.

### ⭐⭐⭐ THE PATTERN (2026-07-02, from goja 57 / sqlglot 62 / opa 60 / risor 78): submission-count is UNCORRELATED with stars. It tracks AUTHOR-OBVIOUSNESS.
risor (902★) is the most over-used repo seen — the star-proxy is FALSE. The over-used set = what a coding-problem author reaches for FIRST: clean general-purpose language VMs (goja/gopher-lua/risor/tengo/expr/cel), SQL parsers/transpilers/tools (sqlglot), policy/config langs (opa). These saturate regardless of stars because everyone independently picks them. **PREFER OBSCURE-to-problem-authors repos** = deep engines in UNUSUAL domains (bioinformatics / compression-codecs / structural-diff / numerical / computational-geometry / SAT-SMT-solvers / quant-finance / units / obscure DSLs), NOT the famous clean VM/SQL/config repo. Feature CLASSES transfer across repos; when a class dies on repo quota, re-home it on an obscure non-over-used repo. The ONLY oracle for sub-count is the platform "Learn more" page — verify before authoring. Full lesson: memory `lesson_repo_submission_cap`.

---

## B. OUR-CAP-REACHED (≥6 of our own submissions — do NOT add more)

| Repo | Our subs | 
|---|---|
| dasel | 9 |
| cliffy | 7 |
| yaegi | 7 |
| rdb (HDT3213/rdb) | 9. Shelved 2026-09-29: delta (approved), restore-payloads, dataset-digest, integrity-check, cluster-split, aof-replay, sort-queries, masked-copy, stream-group-trim. The platform now blocks new rdb work as "Repeats your earlier tasks" (see TOO-EASY.md rdb-stream-group-trim). |

Near cap (headroom, in parens): expr (1 left), pest (1 left), katex (2 left), knex (2 left). Recount at pick time across `problems/`, `rejected/`, `../Task*/problems/`, `../Task*/rejected/`, `../problems/`, `../rejected/`, `../_shelved/`, `../Olympus/problems/`, `../Aprroved/`, `../Olympus/approved-problems/` before relying on these numbers.

## B2. USER-FORBIDDEN (do not author, whatever the count says)

| Repo | Our subs | Note |
|---|---|---|
| [chimpler/pyhocon](https://github.com/chimpler/pyhocon) | 1 (not submitted) | **FORBIDDEN by the user, 2026-09-29.** 535★ Apache-2.0 HOCON parser. A full Olympus build (value source tracking from issue #224: `get_source` / `get_list_sources` / `get_source_files`, annotated HOCON dump, CLI `--sources` / `--files`, file-aware errors; 304 human-eff, 4 files, 100 F2P tests, base 309 green, both apply orders, deterministic, leak-clean) was authored end to end before the repo was banned. Artifacts in `../rejected/pyhocon-value-sources-REPO-FORBIDDEN/`. Do NOT author pyhocon, whatever feature is proposed. |
| [twigjs/twig.js](https://github.com/twigjs/twig.js) | 1 | **FORBIDDEN by the user, 2026-09-29.** Already carries `../Task116/problems/twigjs-named-arguments` (clone in `../Task116/worktrees/twig.js`). 1934★ BSD-2-Clause. Do NOT author twig.js, whatever feature is proposed. |
| [open2b/scriggo](https://github.com/open2b/scriggo) | 2+ | **FORBIDDEN by the user, 2026-09-22.** Already carried the approved Diamond `scriggo-generics` (cited throughout `DIAMOND.md` and `DIAMOND-PLAYBOOK.md`) plus `../rejected/scriggo-range-iterators`. A third full Olympus build (Markdown code / HTML-block / link-destination contexts: 461 human-eff, 8 files, 118 F2P tests, base 885 green, both apply orders, deterministic 5x, leak-clean) was authored end to end before the repo was flagged. Artifacts in `../rejected/scriggo-markdown-code-contexts-REPO-FORBIDDEN/`. Do NOT author scriggo. |

### ⭐ The gate-order lesson this cost (2026-09-22): DEDUP THE WINNER, NOT THE SHORTLIST, AND NEVER TRUST A STALE USED-REPO SNAPSHOT

The pick ran the dedup grep across a SHORTLIST while the candidates were still being compared, then
converged on a repo and never re-ran it for the one that won. The inputs were wrong too:
the `used_worktrees.txt` and `used_problems.txt` snapshots (since deleted) are stale snapshots from other task
dirs and do NOT list scriggo. Re-checked afterwards against the filesystem, FIVE more of that same
shortlist were also already used and had likewise shown zero hits: crossplane, pyfakefs,
python-statemachine, emicklei/proto, eliot.

**Build the used set from the filesystem at pick time, and re-run it on the finalist as the last gate
before scope-lock:**

```bash
{ ls ../Aprroved/ ../Olympus/approved-problems/feature-request/ ../problems/ ../rejected/ ../_shelved/ ../Olympus/problems/;
  ls ../Task*/problems/ ../Task*/worktrees/; ls ../Task*/rejected/ ../Task*/diamond-problems/ 2>/dev/null; } \
  | sed 's#/$##' | grep -v '^$' | grep -v ':$' | cut -d- -f1 | tr 'A-Z' 'a-z' | sort -u > /tmp/used_repos.txt
grep -x "<the repo you are about to author>" /tmp/used_repos.txt && echo "USED - STOP"
grep -rin "<repo>" ../Instructions/ | head          # catches repos named only in prose, as scriggo was
```

The second grep is the one that would have caught this in seconds: scriggo never appears as a folder
name under `../Aprroved/`, only as prose in `DIAMOND.md` and `DIAMOND-PLAYBOOK.md`, plus one folder in
`../rejected/`.

---

## C. RECENCY-DEAD (no commits in trailing 12 months — fails the activity gate)

Repo compliance can PASS on stars + license + "active maintenance" wording yet still FAIL the hard
recency gate (>=1 SOURCE commit in the last 12 months). GitHub "pushed" timestamps count tags / CI /
metadata pushes and lie about source activity. Verify at pick time with the ACTUAL commit date, not
the pushed date: `git log -1 --format=%ci origin/HEAD`.

| Repo | Latest commit | Stars | Note |
|---|---|---|---|
| [mun-lang/mun](https://github.com/mun-lang/mun) | 2025-05-06 (`91ad6da`) | 2.1k | SHELVED 2026-07-16. 0 commits in trailing 12mo (verified `git log --since`). Compliance line said "active maintenance" + "pushed 2026-06" but the pushed date was a non-source push; last real commit is 14 months stale. Killed a fully-authored + locally-validated Olympus (mun-literal-bounds, no longer on disk, 272eff / 28 tests, all green) at the recency gate. Do NOT author mun. |
| [mmcloughlin/avo](https://github.com/mmcloughlin/avo) | 2024-12-22 (`b985ff5`, a CI go-bump; last SUBSTANTIVE source 2023-06) | 3.0k | SHELVED 2026-07-20 at the recency gate BEFORE authoring. The 14 most-recent commits are all automated monthly `tests/thirdparty: update package metadata` bumps (a bot) — `git log -- <source dirs>` shows ZERO source commits in the trailing 12 months. GitHub `pushed_at`=2026-07 and 2985★ + BSD-3 + a deep x86-asm-gen pipeline all looked great; the source engine has been frozen since late 2023. Same trap as mun: verify the real last-SOURCE-commit date, not `pushed_at` and not bot metadata commits. Do NOT author avo. |
| [construct/construct](https://github.com/construct/construct) | 2025-04-22 | 1.0k | Screened 2026-08-03. Declarative binary-format DSL with a compiled/interpreted dual path (an ideal S6 host) but 15 months stale. NOASSERTION license also unverified. Do NOT author construct. |
| [rust-lang/chalk](https://github.com/rust-lang/chalk) | 2026-02-08 | 2.0k | Screened 2026-08-03. Passes the 12-month gate on paper, but that very commit is titled "Add note about deprecation" — "Chalk is no longer being developed". A self-declared-dead repo fails the active-maintenance requirement regardless of the commit date. Its `.chalk` goal/solution test format is a superb exact-output harness; do NOT author it anyway. |

⭐ LESSON: run the recency check with the real last-COMMIT date BEFORE authoring, not the pushed date. A dormant repo can carry a recent "pushed" badge (dependabot, tag, CI) while its source has been frozen for over a year. `mun-literal-bounds` was authored end-to-end before the gate caught it.

---

## D. ENV-QUALITY WATCH (repo suite needs external tooling — provision it, do not exclude it)

Environment Quality runs the repository's OWN suite and demands it come clean; `test.sh` exclusions
are invisible to it. A repo whose suite needs external tooling is NOT automatically dead — but the
Dockerfile must provision that tooling, and this must be verified BEFORE authoring.

| Repo | Requirement | Resolution |
|---|---|---|
| [amaranth-lang/amaranth](https://github.com/amaranth-lang/amaranth) | `tests/test_lib_fifo.py::FIFOFormalCase` needs `sby` + `yices2` + yosys >= 0.40; `tests/test_examples.py` spawns subprocesses that need the package installed | Install the official **oss-cad-suite** tarball (`/opt/oss-cad-suite/bin` on PATH) and `pip install .` with `PDM_BUILD_SCM_VERSION` set (PDM takes the version from SCM, absent in a `git archive` extract). Whole suite then: **1146 passed / 0 failed in 21s** offline as uid 1000. Hand-rolled substitutes do NOT work: wasm `yowasp-yosys` + sby-from-git + standalone yices left 8 formal failures in 201s. |

### D2. ENV-QUALITY DEAD (measured 2026-08-03 — the vanilla suite cannot be made green from a submission)

Unlike D above, nothing in the Dockerfile fixes these: the dependency is the network, the host OS
library version, or the repo's own broken code. All four were measured inside the real
`olympus-base-*` image before any authoring, and each cost about ten minutes instead of a cycle.

| Repo | Measured result | Why it is unfixable |
|---|---|---|
| [pb33f/libopenapi](https://github.com/pb33f/libopenapi) | 6 of ~20 packages FAIL offline (`libopenapi`, `bundler`, `datamodel/high/v3`, `datamodel/low/v2`, `datamodel/low/v3`, `index`); `index` also panics (SIGSEGV) | The rolodex remote-reference tests fetch live URLs (`schemas.opengis.net`, DigitalOcean specs). Network dependence is pervasive across the model, bundler and index packages, not one excludable file. 862★ MIT Go, otherwise an excellent multi-stage host. |
| [Kozea/WeasyPrint](https://github.com/Kozea/WeasyPrint) | 4298 passed / **5 failed** offline | Failures are host-library version drift, not code: Debian 12 ships pango 1.50.12 while the tests are calibrated on ubuntu-latest's pango >= 1.52 (`test_line_breaking_nbsp`, `test_breaking_linebox_regression_{6,10,13}`) plus one ghostscript 10.00 pixel diff. Reproduced identically at v66.0, v67.0 and v69.0, so no base commit escapes it, and upgrading pango on bookworm means a source-build chain through glib and harfbuzz. Provisioning `libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b fonts-dejavu fonts-liberation fonts-noto-core fonts-noto-color-emoji ghostscript` fixes everything else. |
| [nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest) | bare `cargo test` FAILS at the base commit | The repo's **own examples do not compile**: `examples/algo.rs` has no `main`, `custom_evhandling.rs` calls a removed `process_recv_order2`, `live_order_error_handling.rs` calls a removed `LiveBot::builder`. `cargo test` builds examples, so the vanilla suite is red for everyone. Independently, the default `live` feature pulls `iceoryx2` whose bindgen build needs `libclang` — absent from the offline sandbox. Excellent unmined domain (market microstructure, queue-position models); dead on environment. |
| [gdamore/tcell](https://github.com/gdamore/tcell) | suite fully GREEN offline (v3) | Not an env kill — listed here so the measurement is not repeated. Killed instead on Gate 5: v3 is an open workstream (grapheme perf work, a new `vt` emulator, terminal-override controls, `SimulationScreen` **removed**), and its remaining feature space is escape-sequence specs. |
| [gdsfactory/gdsfactory](https://github.com/gdsfactory/gdsfactory) | env gate INCONCLUSIVE (`pip install -e .` omits `hypothesis`, which `tests/conftest.py` imports, so collection aborts) | Killed on Gate 5, not on env: the routing subsystem is a live workstream (PRs #4613 A\* perf, #4631 collision warnings, #4689 route lengths, #4693 bundle separation; PR numbers in the 4700s and a commit the same day). Two further cautions if ever revisited: `conftest.py` pulls `hypothesis`, so the baseline is property-based and must be checked against the flakiness gate, and `tests/test-data-regression` is snapshot coverage (trap class T4). 68k LOC MIT photonics-layout engine with exact nm-grid integer outputs, so the DOMAIN is attractive; the repo's velocity is what disqualifies it. |

| [abey79/vpype](https://github.com/abey79/vpype) | vanilla suite red on Linux: 28 failed with the repo's own `--skip-image-similarity`, 162 with plain `pytest` (measured 2026-09-25 in olympus-base-python + mesa EGL, `vpype[all]`, image 3.9 GB) | pytest-mpl baselines only pass on macOS (the maintainer's CI runs full tests on macOS only) and the viewer tests need an X display even with EGL. The feature space is also thin for us: clip paths have two public vpype plugins (Sladix/clipflatten, Tonino-RB/PathClipper) and #221 dashes is ~200 LOC. 939 MIT, pure Python, otherwise attractive. |
| [quantumlib/OpenFermion](https://github.com/quantumlib/OpenFermion) | suite does not finish | 1722 | Screened 2026-08-08 and dropped on WALL-CLOCK, not correctness. Metadata is otherwise ideal (Apache-2.0 single license, Python, 72k LOC, active, only 30 open issues+PRs, and the pubchem tests monkeypatch the client so nothing reaches the network; the one live-API test is already `skipif('CI' in os.environ)`, so `ENV CI=1` handles it). But the suite is 143 test files on top of `cirq-core` and had **not finished after 30 minutes** in the base image. ⭐⭐ THE DECISIVE NUMBER: the Environment Quality agent that failed our Pynite submission **completed in 191 seconds total**. A suite that needs 30+ minutes cannot survive that budget, and every local validation cycle (base mode x2 apply orders x3-5 flakiness runs) would cost hours. **Add SUITE WALL-CLOCK to the pick-time env gate: time the vanilla suite and reject anything that cannot finish inside a few minutes.** Also note the feature space is textbook-transform-heavy (Jordan-Wigner, Bravyi-Kitaev, Trotter, tapering) = derivative magnets per `TOO-EASY.md`. |

⭐ LESSON: a non-green vanilla suite is a PICK-TIME finding, and the first response is to provision
the repo's documented toolchain in the Dockerfile — not to exclude the tests in `test.sh` (which
that gate never sees) and not to declare the repo dead until the documented toolchain has been tried.
But three classes are beyond provisioning and should be screened for FIRST, in this order, because
they are the cheapest to detect: (1) tests that reach the **network**, (2) tests calibrated on a
**host library version** newer than the base image's distro, (3) a repo whose **own examples or
benches do not compile** (Rust builds them under `cargo test`; check with a bare `cargo test
--no-run`, never `cargo build`).

## How to use

1. At pick time, if the candidate repo appears in Section A → DEAD, pick another repo.
2. If it appears in Section B (or a fresh recount puts it at ≥6) → DEAD for new subs, pick another repo.
3. Stars is NOT the gate (risor 902★ = 78 subs). Bias hunts toward OBSCURE-to-problem-authors repos = deep engines in UNUSUAL domains, NOT the famous clean VM / SQL tool / config-lang everyone picks (those saturate regardless of stars). Verify the platform sub-count on the "Learn more" page BEFORE investing authoring effort — it is the only oracle. Check both famous AND niche-star candidates.
4. Whenever you SEE a platform over-use warning, record the repo in Section A (with sub-count + stars) so it is never re-authored.
