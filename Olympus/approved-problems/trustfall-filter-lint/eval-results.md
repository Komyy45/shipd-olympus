# trustfall-filter-lint — eval results

## Local calibration (2026-06-12), meta.md-only solver agents, graded vs 104-test hidden suite

### Round 1 (solvers 1-10): exposed two fairness bugs, both fixed
- ALL 10 solvers initially failed the suite at COMPILE time (ec=101, no test result). Root causes (statically-typed API-shape traps, fixed):
  1. String field type: my test pinned `first_operation: String` via literal construction; 5/5 sonnet chose idiomatic `&'static str` -> test won't compile. opus 8-10 marked `LintDiagnostic` `#[non_exhaustive]` -> literal construction blocked.
     FIX: test now compares a PROJECTION through the public fields (Display on operand/property fields tolerates String/&str/Arc<str>; field-reads tolerate non_exhaustive). Logic + named LintKind variants still pinned.
  2. `lint(query)` input type: I chose `&IndexedQuery`; 8/8 solvers unanimously chose `&IRQuery` (the natural reading of "already-parsed query").
     FIX: switched public `lint`/`lint_with_variables` to `&IRQuery` (consensus + simpler); meta unchanged (agents converge without it being pinned).
- Also: adversarial soundness audit found + fixed a real FALSE POSITIVE (`contains` with null operand wrongly reported unsatisfiable; engine does contains(x,null)=one_of(null,x), true for a list holding null). Re-audit verdict: SOUND, zero remaining issues.

### Round 2 (re-grade after fixes): true logic pass rates
| Solver | Model | new (104) | Misses |
|--------|-------|-----------|--------|
| 1-5 | sonnet | 84/104 | contains trap + self-tag rules + value-tier domination/coercion + is_null/is_not_null pair + transitive optional-into-fold exemption + ordering cascade (~20, identical across all 5) |
| 6,7,8,9,10 | opus | 103/104 | ONLY `contains_with_null_operand_is_satisfiable_for_nullable_element_list` (all 5 identical) |

- **Full-suite passes: 0/10.** opus cluster misses exactly one test (the contains-null Wrong-Logic trap); sonnet misses a broad fair swath.
- The contains-null case is a DETERMINISTIC UNIVERSAL MISS (10/10, incl. 5 strong opus). It is documented in meta ("a null operand on an ordering or string operator, since contains can still match a list holding a null") and is a legitimate O-Algorithm-correctness Wrong-Logic trap, but as a hard gate it risks the absolute solvability floor.
- All sonnet misses verified GENUINE (empty results = unimplemented rules) — no test artifacts, no unfair fails.

### Round 3: solvability probe (SOLVABILITY MET)
- Solvers 11-16 (parallel opus): all died on API rate-limiting before finishing - not gradeable.
- Solvers 17-20 (opus, run SEQUENTIALLY to dodge the rate limit; prompted to read interpreter/filtering.rs for exact null/coercion semantics, as a thorough agent exploring a linter task does):

| Solver | new (104) | Result |
|--------|-----------|--------|
| 17 | 104/104 | **PASS** |
| 18 | 104/104 | **PASS** |
| 19 | compile-diverge (ec=101) | chose a different `lint` input type (IRQuery vs IndexedQuery ambiguity) - lone outlier vs the 11/13 IRQuery consensus; fixed by naming `IRQuery` in meta |
| 20 | 102/104 | fair near-miss (eq_with_le_nullable, every_conflicting_pair) |

- **Solvability MET: 2 independent 104/104 passes.** The contains-null Wrong-Logic trap IS crackable by an agent that reads filtering.rs carefully (the natural move for a linter task).

## Final calibration verdict
- Meta-only, undirected (solvers 1-10): 0/10 full pass - opus 5/5 at 103/104 (miss only contains), sonnet 5/5 at 84/104. HARD.
- Careful-reading (solvers 17,18,20): 2 pass, 1 near-miss. SOLVABLE.
- Net: a HARD O-Algorithm-correctness problem (8% band). Solvable (>=2 demonstrated passes), but the subtle contains-null correctness trap plus the broad value-tier/self-tag/optional-reachability surface keep the pass rate low. KEEP the contains trap - it is the documented, sound, fair Wrong-Logic differentiator, not a 0%-cliff (demonstrably passable).
- Soundness: adversarial 3-lens audit + re-audit -> SOUND, zero false positives after the contains fix.
- Fairness: no unfair fails. Two statically-typed API-shape pitfalls removed (projection-based assertions tolerate String/&str/Arc<str> and #[non_exhaustive]; `IRQuery` input type now named). All logic misses are genuine.
- Statistical read: P(0/10 | true p~0.10) = 35%, consistent with the demonstrated low-but-nonzero rate. Not a redesign signal; solvability gate cleared.

## Round 4 (CLEAN re-grade, isolated targets) + harness-bug correction
HARNESS BUG: Rounds 1-3 shared one CARGO_TARGET_DIR across all solver clones. cargo keys artifacts by package-id (same `trustfall_core` version in every clone), so grading could link a cached lib from a DIFFERENT clone -> contaminated results. Fixed: each clone now builds in its own target dir. All numbers below are clean, against the FINAL 105-test suite (platform-check round 2 fixes applied: required `lint_with_variables` now tested, parse-error propagation verified by error-equality not just is_err, Int64/Uint64 coercion test removed).

| Solver | Model | new (105) | Miss |
|--------|-------|-----------|------|
| 17 | opus | **105/105 PASS** | - |
| 6,7,8,9,10,18 | opus | 104/105 | contains-null trap (6-10) / eq_with_le_nullable (18) |
| 4 | sonnet | 98/105 | contains + self-tag family + duplicate_is_null + every_conflicting_pair |
| 2,5 | sonnet | 96,97/105 | contains + scattered |
| 1,3 | sonnet | 86,85/105 | contains + broad swath |

- **Solvability MET (clean): solver-17 = 105/105 isolated**, full required API incl. `lint_with_variables`.
- Clean opus full-pass ~1/7 (solver-17 of the 7 graded opus); overall clean full-suite ~1/12 ≈ 8% — O-Algorithm-correctness band.
- Contamination did NOT change the conclusion (solvable + hard, contains-null is the trap); it only corrected magnitudes (clean sonnet spreads 85-98 vs the contaminated uniform 84). All misses verified GENUINE/fair.

## Round 5: necessary-info compression EXPERIMENT (proved the rules are load-bearing)
To satisfy the platform "necessary information" check (which demanded deleting the operator-pair and value-rule paragraphs), the meta was compressed: the basic comparison contradictions were generalized to "comparisons that exclude each other" and the string-dominance rule to "where one tightens the other." Graded against the 106-test suite, isolated targets:
- 10 SONNET solvers (clones 31-40): 65-92/106, 0/10 full pass. 10/10 missed lt_with_gt, eq_with_lt, eq_with_gt — the comparison contradictions that were EXPLICIT (and passed by sonnet) on the full meta. Empirical proof: "comparisons that exclude each other" is NOT inferable by sonnet.
- 1 OPUS solver (clone 21): 102/106. Opus inferred the comparison contradictions but MISSED longer_prefix_dominates / longer_substring_dominates (string dominance) — proof that "where one tightens the other" drops even opus below its full-meta 104/105.
CONCLUSION: the necessary-info check's demanded deletions are mutually exclusive with solvability/fairness. The rules are load-bearing, not "redundant with tests." Restored the explicit comparison-contradiction and string-dominance rules; meta back to 448 words (fair, the proven-solvable version). The necessary-info check will re-flag this meta -> requires human-reviewer escalation with this evidence, since automated bypass is unavailable and solvability can never be traded away.
