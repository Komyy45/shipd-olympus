# Auto Review
**Approved**
Multi-agent review across description, tests, solution & agent runs.

## Final verdict
Approved with two minor fixes: emit a single `system-err` after all `testcase` elements in the base-mode fallback, and add the repository copyright header to the two new test files. All three findings from the prior review are Resolved — the exempted-area production demand is gone, the harness attributes each build failure to its own target's log, and `cargo fmt --all --check` now exits 0 where it previously reported 85 diffs. The description is clean, the suite is extensive and fair at 175 tests, and the reference passes the full baseline and new suites in both application orders.

## Rubric bands

### 3/3 — Problem Description — Clean — High conf
*Natural, only necessary detail, non-prescriptive, well-formed. Complete, self-contained, unambiguous, real repo scope.*

Clean, and unchanged by the revision — `meta.md` is byte-identical to the reviewed version at 496 words over nine body paragraphs. Re-verified that the revision did not break the promise-to-test map: the two relaxed tests still trace to the same exclusion sentence, and no test was added or removed, so the 42-clause audit stands. The clause the prior review examined most closely — the four-exemption, two-re-inclusion scope sentence — now has one fewer consumer, since the tests that graded inside an exemption no longer do; the sentence itself is unmodified and still names each attribute explicitly rather than relying on a pronoun. Zero hits for platform, grader, challenge, or hidden-test wording. No finding was kept, so the band is 3.

### 2/3 — Tests — Minor — High conf
*Solid; a missed edge case or one weak/redundant assertion.*

The prior T5 High is Resolved and the prior T8 Medium is Resolved, both verified by execution rather than by reading. The dynamic gates were re-run on the revised bundle: 1792/0 baseline, all 175 new tests failing on base source, 175/0 with the reference, both apply orders clean, identical name sets across five repetitions, and `EXIT=0` from the validation harness. The T8 rewrite was exercised in the failure path it exists for — breaking the resvg target produced 157 preserved usvg results alongside 18 synthesized entries under a `painted_frames_a9cf3f` suite carrying resvg's own `error[E0425]`, which is the attribution the prior finding asked for. That rewrite introduced one new defect: when *both* base-mode targets fail, the per-target loop interleaves `system-err` between `testcase` elements, which the JUnit schema does not allow. It is fail-safe — exit 101, honest per-target entries, correct counts — so it is Medium and the band is 2.

### 2/3 — Solution & Code — Minor — High conf
*Works; minor noise — a small irrelevant edit, minor harmless bugs, or light unexplained defensive code.*

The prior S2 formatting finding is Resolved: base and the patched tree now both report zero `cargo fmt --all --check` diffs, and the suite stayed green across the reformat at 157 + 18. `solution.patch` is 11 files, all production, 480 effective added lines; no test, generated, config, or verifier file is touched. The reformat is the only change to the solution since the prior review — line counts moved 466 to 480 purely from rustfmt line-wrapping, not new logic — and the end-to-end traces from the prior review therefore stand. Checking the remaining configured gates surfaced one the prior review missed: `.github/copyright.sh` requires a licence header on every `.rs` file, and the two files the test patch adds are the only two in the entire tree without one. It is a convention violation with no runtime effect, so it is Medium and the band is 2.

## Other notes
**Difficulty / scope · Lines of code** — No new agent runs accompany the revision, so the pass rate could not be re-measured; the supplied pool remains the 11 runs (10 Nova, 1 Vega) executed against a 172-case revision two iterations old, and the strict rate on the current 175-case suite is therefore still a projection rather than a measurement. What the revision does change is measurable: `Nova_Nova_10`, which the prior review identified as blocked by the exempted-area test alone, was re-run against the revised suite and now passes **157/157** usvg tests, and `Nova_Nova_7` drops to a single real defect (`transform_box_aliases_resolve_to_their_targets`). That moves the projection from 4/11 to 5/11. Effort is unchanged and substantial on both sides: 480 effective production lines in the reference against 697–985 added lines in the passing agent patches. Legitimacy findings from the prior review still hold — no run modifies the hidden tests or the harness, and the baseline-file edits are additions only. The `typos` gate (`crate-ci/typos@v1.28.4`) could not be executed because the binary is not available in this environment; it is named here rather than assumed clean.

## Synthesis findings

### T8 — base-mode fallback XML · Medium
**Location:** `test.sh:118`
**Finding:** When both base-mode targets fail to build, the fallback emits a `system-err` element after each `testcase` instead of one after all of them, producing schema-invalid JUnit.

The per-target loop added to fix the prior attribution finding prints the entry and its diagnostic together, so with two failed targets the suite body is `testcase, system-err, testcase, system-err`. The JUnit `testsuite` content model is `properties?, testcase*, system-out?, system-err?` — at most one trailing `system-err`. The single-failure case is unaffected and was verified correct, and the new-mode path is also correct because each target gets its own `testsuite` with one trailing diagnostic; only the base-mode branch, which groups both targets into one `cargo-build` suite, interleaves. The configuration is routine rather than exotic: any patch that fails to compile makes both invocations produce no libtest events, which is the ordinary outcome for a non-compiling agent submission. The strongest disproof is that lenient parsers accept it — `xml.etree` parses the output and reports both entries with correct `tests="2" failures="2"` — but that argument establishes only that the failure is contained, not that the report is well-formed; a consumer validating against the schema is entitled to reject or drop the diagnostics, which is exactly the information the prior fix existed to preserve. It remains fail-safe: nothing false passes, real results are untouched, and the exit status is 101.

- **Expected:** Accumulate the per-target diagnostics while emitting the `testcase` entries, then write one `system-err` block after the loop closes.
- **Failing case:** Introduce a compile error in `crates/usvg/src/parser/converter.rs` and run `./test.sh --output_path out.xml base`. Both invocations fail with no events, `FAILED_TARGETS` holds two names, and the `cargo-build` suite is written as `['testcase', 'system-err', 'testcase', 'system-err']`.
- **Wrong impl caught:** Not applicable — this is a reporting defect in the harness, not a solver escape.
- **Promise cited:** “The test harness must report actual test outcomes” — the diagnostics are the reporting surface the prior T8 fix added, and schema-invalid placement is what puts them at risk.
- **Load-bearing check:** the `printf` of `<system-err>` inside `for target in $FAILED_TARGETS`. Moving it after `done` fixes the order; nothing downstream re-serializes or repairs the file, and `cargo2junit` has already run by this point.
- **test_name:** `    for target in $FAILED_TARGETS; do`

### S2 — copyright gate · Medium
**Location:** `.github/workflows/main.yml:31`
**Finding:** The two test files the patch adds are the only `.rs` files in the tree without the required licence header, so the configured copyright job fails.

`.github/copyright.sh` matches `// Copyright <year> the Resvg Authors` followed by the SPDX line and a blank line across every `*.{rs,c,cpp,h}` file, and exits 1 listing any file without it. Applying that expression across the patched tree returns exactly two files: `crates/usvg/tests/reference_frames_a9cf3f.rs` and `crates/resvg/tests/painted_frames_a9cf3f.rs`. Every pre-existing test file carries the header, including `crates/usvg/tests/parser.rs`, so the convention is visible and unambiguous. This was missed by the prior review because running the script locally exits 0 with `rg: command not found` — the script captures `rg` output into a variable, so a missing binary yields an empty result and the success path prints "All files have correct copyright headers." That false clean is why the rule was re-applied by hand here.

- **Expected:** Prepend the two-line header plus a blank line to both new test files.
- **repo_line:** `        run: bash .github/copyright.sh`

## Guidance

### Your takeaway
Two mechanical fixes remain, neither affecting behaviour. Move the `system-err` printf out of the `for target in $FAILED_TARGETS` loop so one diagnostic block is written after all entries — the new-mode path already has the correct shape and can be copied. Then add the two-line Resvg copyright header to `reference_frames_a9cf3f.rs` and `painted_frames_a9cf3f.rs`; they are the only two `.rs` files in the tree without it. Re-run the formatter after both edits, since the header insertion shifts every line.

No new agent runs accompany the revision, so the pass rate remains a projection. The one measurement that was taken is favourable: re-running `Nova_Nova_10` against the revised suite gives 157/157, confirming that the exempted-area test was the sole blocker for that run and that the T5 fix does what it was meant to. A fresh pool against the current 175-case suite is the outstanding piece of evidence, and it is the only thing that would turn the 5/11 projection into a number worth quoting.

Keep the T5 replacement as written. The round-trip invariant is the right shape for an exempted construct: it asserts finiteness on every box the implementation does produce and requires the count to survive a write and reparse, so it stays discriminating against a NaN or a serializer that loses geometry while no longer demanding production in an area the description says may be ignored. Keep the per-target `diag()` structure in the harness — the attribution it produces was verified against a real broken target. Keep the solution unchanged; the reformat altered whitespace only, and the 11-file, 480-line production footprint with no test or verifier edits is the correct scope.

### What the runs showed
- **All 11 runs failed a nested-viewport re-origining test that no longer exists in the bundle** — *genuinely hard* — 11 runs
  Historical: the test was removed two revisions ago and the case added to the exclusion sentence. Retained here only to explain why the supplied pool cannot be read as a current pass rate.
- **Four runs dropped the element under a non-invertible transform** — *unfair test* — 4 runs
  This was the prior review verdict-deciding finding and is now Resolved; `Nova_Nova_10` re-runs at 157/157 against the revised suite.
- **Three runs mismapped stroke paint under hard transforms** — *subtle but fair* — 3 runs
- **Single-run misses on alias resolution, the output transform, degenerate boxes, and nested-viewport stroke space** — *subtle but fair* — 4 runs

## Sub-reviewers
Independent per-dimension reviews, verified and folded into the final verdict above.

### Description — 3/3 — Completed
**Summary:** Unchanged by the revision and still clean; no confirmed P1/P2/P3/P4/P5/P6/P7 issue.

`meta.md` is byte-identical to the version reviewed previously, so the completeness audit carries: every substantive clause across nine body paragraphs maps to an enforcing test, and the three untestable clauses are framing, the imperative, and the scope exclusion. Re-checked the one interaction the revision could have disturbed — the exclusion sentence relationship to the tests that sit inside it. Two of those tests no longer grade production inside an exemption, which removes the tension the prior review identified without changing the prose, and the two behaviours the sentence re-includes are still separately covered by `fill_box_measures_a_text_element` and the `text_path_offset_*` family. Scope, prescriptiveness, naturalness, and leakage were re-confirmed against the same evidence as before. No deduction is warranted.

**Issues**
None.

### Tests — 2/3 — Completed
**Summary:** Both prior findings Resolved and verified by execution; the T8 rewrite introduced one schema defect in the two-target base-mode path.

Gates re-run on the revised bundle: 1792/0 baseline, 175/175 failing on base source, 175/0 with the reference in both apply orders, reverse-apply clean, five repetitions with identical name sets, harness EXIT=0. Harness re-read end to end after the rewrite: no fail-fast, output discipline intact, a `cargo2junit` failure still caught by the missing-name diff and the no-testcase branch, every fallback still appending after the closing tag is stripped rather than overwriting, mode isolation unchanged. The rewrite was then exercised rather than assumed — breaking the resvg target produced 157 preserved usvg results plus 18 synthesized entries under the resvg suite carrying its own compiler error, and breaking a shared source file produced the two-target case that exposed the new defect. The relaxed tests were checked for vacuity: `every_box_is_finite` still asserts finiteness on each box produced and the count must survive a write and reparse cycle, so neither test degenerates into an assertion that cannot fail.

**Issues**

### T5 — excluded-area expectation · High
**Status:** Resolved
**Location:** `a_singular_transform_stays_sound`
**Finding:** The suite required a path to survive a non-invertible transform, which the description explicitly permits solvers to ignore.

Both instances of the production assertion are gone from `test.patch`; the singular-transform and `<use>` tests now compare the box count before and after a write and reparse cycle. Verified by execution rather than by reading the diff: `Nova_Nova_10`, which the prior review showed was blocked by this test alone, passes 157/157 against the revised suite. The author additionally declined to relax `an_ignored_text_effect_leaves_the_geometry_sound`, and that judgement is correct — its exemption covers the effect rather than text rendering, and both its branches render text whether or not the effect is honoured, so it never demanded production inside an exemption.

### T8 — stage attribution · Medium
**Status:** Resolved
**Location:** `test.sh:80`
**Finding:** A target that failed to build was materialized with a generic message and the log tail of both cargo invocations.

Each invocation now writes to its own log, a `diag()` helper reads a named file, and the new-mode synthesis loops per target so each broken target gets its own suite. Proven by breaking the render test file: the usvg suite kept 157 real results with zero failures, and the resvg suite carried 18 synthesized entries whose diagnostic names the missing symbol and the exact source line in the resvg test file.

### T8 — base-mode fallback XML · Medium
**Status:** New in this revision
**Location:** `test.sh:118`
**Finding:** When both base-mode targets fail to build, the fallback emits a `system-err` after each `testcase` rather than one after all of them.

Introduced by the fix for the finding above. The base-mode branch groups both targets into a single `cargo-build` suite and prints each entry diagnostic inside the loop, so two failures yield testcase, system-err, testcase, system-err. Exercised by adding a compile error to `crates/usvg/src/parser/converter.rs`, which makes both invocations produce no libtest events. Contained: exit 101, counts correct at two tests and two failures, both target names present, and real results from any target that did build preserved. The single-failure case emits one testcase followed by one system-err and is correct, as is the new-mode path where each target owns its suite.

- **Expected:** Collect the diagnostics during the loop and emit one `system-err` block after the loop closes.
- **test_name:** `    for target in $FAILED_TARGETS; do`

### Solution & Code — 2/3 — Completed
**Summary:** Prior formatting finding Resolved; the copyright gate, missed previously because the local run was vacuously clean, fails on the two new test files.

`solution.patch` is 11 files, all production, 549 added and 100 removed, 480 effective; no test, generated, config, or verifier file is touched. The only change since the prior review is rustfmt output, which accounts for the 466 to 480 line movement, so the end-to-end promise traces recorded previously still hold and were not re-derived. `cargo fmt --all --check` was re-run on both trees: base 0 diffs, patched 0 diffs, exit 0. The remaining configured gates were then walked, which the prior review had not done exhaustively: build, msrv and windows are compilation jobs already covered by the two no-default-features checks that were re-run and compile; typos could not be executed locally and is reported as unexecuted rather than assumed clean; copyright fails, and the finding below records why the first local run appeared to pass.

**Issues**

### S2 — formatting gate · Medium
**Status:** Resolved
**Location:** `.github/workflows/main.yml:23`
**Finding:** The patched tree failed the workspace formatting check, which passes on base.

Re-run after the revision: base 0 diffs, patched tree 0 diffs, gate exit 0. The suite stayed green across the reformat at 157 usvg and 18 render tests, and the baseline held at 1792/0.

### S2 — copyright gate · Medium
**Status:** New in this revision
**Location:** `.github/workflows/main.yml:31`
**Finding:** The two test files the patch adds are the only Rust files in the tree without the required licence header.

Re-implementing the script regular expression over the patched tree returns exactly two files, both added by `test.patch`, against a corpus where every other Rust file — including `crates/usvg/tests/parser.rs` — carries the header. The defect predates this revision; it was missed previously because running the script locally exits 0 with a missing-ripgrep error, since the script assigns the search output to a variable and an empty result takes the success path.

- **Expected:** Prepend the copyright and SPDX lines followed by a blank line to both new test files.
- **repo_line:** `        run: bash .github/copyright.sh`

### Agent-run discrepancies — Completed
Divergences between the reference solution and observed agent runs. Advisory — not scored on the rubric.

No new runs accompany the revision. The available pool is the 11 runs reviewed previously, executed against a 172-case suite that is now two revisions stale, so the strict rate on the current 175-case suite remains a projection at 5/11 rather than a measurement — up from 4/11 because the T5 fix unblocks `Nova_Nova_10`, verified by re-running that patch against the revised suite. Pass legitimacy, effort, leakage and false-positive checks were completed in the prior review and are unaffected by a revision that touches only test assertions, the harness and whitespace. What remains absent is a fresh pool: convergence of failures on the current suite, and any effect of the harness rewrite on how those failures are reported, cannot be assessed from stale artifacts.

**Discrepancies**

### difficulty · Advisory
**Location:** `eval-result.json`
**Finding:** The pass rate remains a projection; the single re-measurement taken confirms the T5 fix unblocks the run it was predicted to unblock.

- **Expected:** Run a fresh pool against the current 175-case suite before quoting a rate.
- **artifact_line:** `baseline_passed=False`
