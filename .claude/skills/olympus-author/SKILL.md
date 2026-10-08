---
name: olympus-author
description: Use when authoring a new Olympus problem submission — guides shape selection, tier decision, 5-deliverable production (BASE_COMMIT.txt + meta.md + test.patch + solution.patch + Dockerfile), and pre-submit validation. Supports two difficulty modes - HARD (default, <=40% pass) and STANDARD (opt-in, <=50% pass); STANDARD activates only when the user asks for it by name ("standard mode", "easy mode", "the 50% variant"). Triggers when user mentions "create new problem", "author problem", "build a challenge", "Olympus feature", "new submission", clones a target repo into worktrees/, or creates a folder under problems/ or diamond-problems/. SOURCE OF TRUTH IS THE Instructions/ FOLDER - every decision aligns with its rules and methods, and where this skill disagrees with it, Instructions/ wins. Key files: Instructions/PLAYBOOK.md, WORKFLOW.md, RULES.md, AGENTS.md, DESCRIPTION.md, TESTS.md, FALSE_POSITIVES.md, SOLUTION.md, DOCKER.md.
---

# Olympus Problem Authoring

Build self-contained AI-challenging coding tasks. Olympus ($150–350). Diamond ($500) = premium Olympus + Failure QA.

> ## ⚠️ SPRINT RULES 2026-07 (these OVERRIDE any older figure below)
> Source: `CLAUDE.md § RULE UPDATE 2026-07`, `Instructions/PICK-FILTER.md`, `Instructions/HARDENING.md`. Where an older table/band in this skill conflicts, the sprint rules win.
> - **ONE TIER = Olympus.** Mars has been MERGED into Olympus; author every submission as Olympus. Mars-specific shapes/bands/LOC anywhere below are historical DATA only, not a live tier. (Diamond unchanged.)
> - **Pass-rate MAXIMUM = 40% in HARD mode (the default); 50% in STANDARD mode (opt-in only).** Approvable = solvable (>=1 agent passes) through the ACTIVE MODE's ceiling. **0% = reject (unsolvable); above the ceiling = reject (too easy).** Bias to the low-pass edge — difficulty drives PAYOUT, not just approval. The per-shape pass bands in the shape table (8-30%) are historical landing points, NOT targets or caps — the only live cap is the mode ceiling. See `## Difficulty Modes` for what STANDARD does and does not relax (it moves the ceiling and the trap depth, nothing else).
> - **Long-horizon FLOOR: >=2 file changes · >=40 solver-median messages · >=250 effective LOC.** **DESIGN TARGET (what top-ranked submissions actually carry): >=4 median files · >=40 messages · >=500 effective LOC.** The floor is what passes; the target is what scores and pays. Aim at the target and the floor is never in question. DESIGN to Counter-2 human-effective **>=450** (the binding gate) so revisions never dip under the 400 platform auto-block. Gate the submission on the hook's `human-effective` (`python3 ../.claude/hooks/effective_loc_check.py solution.patch`).
> - **Traps must be INTERDEPENDENT (fixing one surfaces/regresses another) + MISDIRECTING (the failing test hides the fix) at EVERY tier** — Nova has caught up to Castor, so a single-point or self-revealing trap is single-shot-fixed. Difficulty lives in DOING (wiring/composition/preservation/integration), not KNOWING; see `HARDENING.md`.
> - **★ FP CHECK is a MANDATORY final gate.** After all agent runs, confirm every passing agent REALLY met all requirements (not just passed tests). An FP flag = tests OR description are wrong -> ALIGN tests<->description, re-run. Clean FP required to submit. (`Instructions/TESTS.md § FP Check`.)
> - **Flakiness is a MANDATORY check.** Repo baseline AND new tests must be deterministic (run base + new 3-5x, identical). No timing/RNG/ordering/network/clock/resource-race dependence.
> - **Per-repo submission caps: <=6 per repo (ours), <=3 per repo/week, <=50 global (all authors).** Count our subs across `problems/`, `rejected/`, `../Task*/problems/`, `../Task*/rejected/`, `../problems/`, `../rejected/`, `../_shelved/`, `../Olympus/problems/`, `../Aprroved/`, `../Olympus/approved-problems/` at PICK time; check `Instructions/SATURATED-REPOS.md` first (platform-flagged over-used repos + our cap-reached repos are DEAD).
> - **Run `Instructions/PICK-FILTER.md` 10 gates BEFORE authoring** (behavioral-F2P-gap is decisive; then saturation, uniform-wrap, LOC-ceiling, cold-not-live, reproduce-on-base, dedup-all-dirs, defined-behavior, no-flaky-repo, repo-quota) and check the candidate against `TOO-EASY.md` dead classes.

## Tier Compliance Mandate (NON-NEGOTIABLE)

When a task or prompt names a tier - Olympus (the default), Diamond, or Lite - that tier's ENTIRE specification becomes binding the moment the tier is named. Meeting it is a hard requirement, not a target to approximate: there is no "good enough", no partial credit, and no silent downgrade.

- **Every requirement of the declared tier MUST be met** - all 5 platform deliverables plus the 2 local tracking files, the solution LOC floor, the file-count floor, the test rules, the solution rules, the description rules (frontmatter and word caps), the Dockerfile rules, and the solvability and pass-rate gate. A single unmet requirement means the submission is NOT done.
- **Never silently relax, skip, or reinterpret a threshold** to make a problem fit. A floor is a floor, never "just a target". If the sketched solution lands under a floor, the problem is too easy - expand scope or pick a harder feature; do not lower the bar.
- **Never downgrade the tier on your own.** A prompt that asks for Olympus delivers Olympus, never Lite "because it was easier". Changing tier requires explicit user approval, logged in `feedback.md`.
- **If a requirement genuinely cannot be met, STOP and surface it.** Name the exact unmet requirement and ask the user how to proceed. Never declare a submission complete while any tier requirement is unmet, and never paper over a gap.
- **Difficulty MODE is not a tier, and it is not yours to choose.** HARD is the default for every unqualified authoring request. STANDARD (<=50% ceiling, >=2 traps) activates ONLY when the user names it. Selecting STANDARD on your own to make a stubborn feature fit is the silent downgrade this mandate forbids, and every floor STANDARD does not relax stays fully binding (see `## Difficulty Modes`).
- **Solvability is absolute.** It can NEVER be bypassed at any tier - 0% pass means redesign, never ship. The bypass-paragraph mechanism applies ONLY to automated quality checks (description_clear, test_quality), never to a tier floor, a deliverable, or the solvability gate.

## Execution Modes (autonomous by DEFAULT; asks once for unprovided inputs)

This skill is the canonical authoring pipeline; PROMPTS.md Query 10 is just its run-to-completion wrapper. It runs in either of two modes, and **autonomous one-shot is the DEFAULT** - run it unless the user explicitly asks to pause. **Intake first (ask once for anything not provided).** Before Step 0, check what the user supplied. If the repo, the tier, or the difficulty mode was NOT provided, ASK the user for them in a SINGLE up-front question (recommend Olympus as the tier and HARD as the difficulty mode; also accept an optional feature/domain preference). Use what they answer. Only if the user defers ("you pick" / "you decide") do you fall back to autonomous discovery, the Olympus default, and HARD mode. Never infer STANDARD from a request that merely sounds small or quick - it takes an explicit ask. After intake is resolved, the AI takes the best, playbook-recommended action at every INTERNAL choice point WITHOUT asking again (subject only to the hard blockers below and the Tier Compliance Mandate) and surfaces a decision only when it hits a hard blocker. BOTH modes PRODUCE and self-audit DESIGN.md (the Step 1 hard gate) before any code - the design gate is NEVER skipped. The only difference is whether you pause for human sign-off at the gate.

- **Autonomous one-shot (DEFAULT - the embodiment of PROMPTS.md Query 10).** After the intake question (above), run Step 0 -> Step 7 end to end in a single pass with NO further confirmation turns. Make reasonable assumptions and keep moving; at every INTERNAL choice point take the option the playbook recommends (best-fit shape, strongest orthogonal engineering surfaces, and - if the user deferred repo choice - the cleanest qualifying repo) and do NOT ask the user mid-run - log EVERY assumption and choice in `feedback.md` as you make it. You still produce and self-audit DESIGN.md (run Phase 1-5, confirm the Section 14 quality gate and the Phase 5 self-audit are fully green) - you simply do not pause for a human at the gate. Close with the Final Report (end of Step 7). This is the default; run it unless the user explicitly asks to pause.

- **Interactive (opt-in).** Run Step 0 -> Step 1, then STOP at the DESIGN.md gate and present it for sign-off before writing any code. Use ONLY when the user explicitly asks to review the design, pause at the gate, or go step by step - it lets the human catch a weak shape, an under-floor LOC sketch, or a duplicate feature before effort is sunk.

**Hard blockers (BOTH modes - the ONLY legitimate reasons to halt an autonomous run; surface the exact blocker and STOP):**

- Repo is GPL/AGPL or any non-permissive license.
- No viable shape/feature after 3 genuine attempts.
- `docker build` fails 3 times after real fixes (not stub fixes).
- Predicted solvability is 0% -> redesign before finalizing; NEVER ship unsolvable.
- A declared-tier requirement genuinely cannot be met -> name the exact requirement and STOP.

Running without stops NEVER licenses relaxing a threshold, skipping a deliverable, or downgrading the tier (see the Tier Compliance Mandate above) - an unmet tier requirement is itself a hard blocker, and a tier change needs explicit user approval logged in `feedback.md`.

## Difficulty Modes — HARD (default) vs STANDARD (opt-in)

Every Olympus submission is authored in one of two difficulty modes. **HARD is the DEFAULT** and is what
an unqualified "author an Olympus problem" means. **STANDARD is opt-in** and activates only when the user
asks for it by name ("standard mode", "easy mode", "the 50% variant", "lower difficulty"). Record the
active mode in `DESIGN.md § 12` and on the first line of `feedback.md`.

| Dimension | **HARD** (default) | **STANDARD** (opt-in) |
| --- | --- | --- |
| Pass-rate ceiling | **≤40%** (>40% = reject too-easy) | **≤50%** (>50% = reject too-easy) |
| Pass-rate design target | **1/10 (10%)** — the corpus mode | **3-4/10 (30–40%)** |
| Solvability floor | ≥1 pass; 0% = redesign | **identical** — ≥1 pass; 0% = redesign |
| Traps | ≥3 interdependent + misdirecting | **≥2 interdependent + misdirecting** |
| Corpus hardness levers (the 6) | stack **≥3** | stack **≥2** |
| External oracle fuzzed to 0 mismatches | required wherever the feature admits one | recommended, not required |
| Effective LOC | ≥250 floor, DESIGN to human-effective ≥450 | **identical** |
| Files changed | ≥2 floor (8–35 healthy band) | **identical** |
| Solver messages | ≥40 median | **identical** |
| meta.md word cap | ≤200 | **identical** — ≤200 |
| Deliverables, FP check, flakiness, fairness, GitHub gates | as specified | **identical** |

**STANDARD buys exactly two things: a 10-point-higher pass ceiling and a lighter trap stack.** Nothing
else moves. The long-horizon floors (≥250 effective LOC designed to ≥450, ≥2 files, ≥40 solver
messages), the ≤200-word description cap, the 5 deliverables plus the 2 tracking files, the MANDATORY FP
check, the MANDATORY flakiness check, the fairness rules (≤1 codebase-inferable requirement,
bidirectional description<->test alignment, no hidden requirements), and the exclusivity /
maintainer-philosophy / repo-quota / license gates are all binding and unchanged. A STANDARD problem is
the same SIZE as a HARD one and takes the same artifact discipline; it simply converges in fewer
hardening rounds.

**The ceiling still bites.** ≤50% is a REJECT threshold, not a target. A batch landing 6/10 is rejected
as too-easy in STANDARD exactly as 5/10 is in HARD, so the easiness red-team and the naive-agent
benchmark still run before you spend agent budget. Design to land at 3-4/10 so the fairness clarification
that nearly every batch forces — and which always raises the rate — does not push the next batch through
the ceiling. 5/10 is the absolute edge, not the plan.

**Switching modes mid-run is a scope change.** Moving HARD -> STANDARD after a batch comes back too hard,
or STANDARD -> HARD after one comes back too easy, needs explicit user approval and a `feedback.md` entry
citing the batch results that motivated it. Never switch silently to make a number fit.

## `Instructions/` IS THE SOURCE OF TRUTH. THIS SKILL IS ITS INDEX.

**Everything you do must align with `Instructions/`** - its rules, its bands, its shapes, its
vocabulary, its worked precedents. This file is a runbook that points into that library and
summarises it for speed; it is NOT an independent authority. **Where this skill and `Instructions/`
disagree, `Instructions/` wins** and the skill is the thing that gets corrected.

Precedence, highest first:

1. **Platform-stated criteria** read live from `olympus runs view` (pass rate, long-horizon, cheating)
2. **CLAUDE.md dated admin updates** - it states explicitly that its sprint figures override every
   older band "anywhere in this repo, including `Instructions/*`"
3. **`Instructions/<file>`** - the doctrine for everything else: how to pick, design, harden, write,
   test, describe, package and self-review
4. **This skill's embedded summaries** - a convenience layer, correct only insofar as it matches 3

Many `Instructions/` files predate the 2026-07 sprint and still say Mars <=30% / Olympus <=20%, or
treat Mars as a live tier. Take their METHOD and their evidence; take the NUMBERS from levels 1-2.

### How to actually read it - the whole folder is ~546k tokens, so read it in stages

`Instructions/` is 37 files and 2.2 MB. Reading it "line by line" is not executable and produces the
failure it is meant to prevent: the step gets skipped entirely. Read in three tiers instead.

**ALWAYS, before a pick or a design (~75 KB total):**

| File | Why |
| --- | --- |
| `USER-RUNBOOK.md` | the end-to-end flow and what only the user can do |
| `PICK-FILTER.md` | the 10 pre-pick gates - a candidate failing any is dead |
| `REPO-SPEED-FILTER.md` | the run budget; the repo choice fixes your iteration cost forever |
| `OFFICIAL-RUBRIC.md` | the R/P/T/S codes reviewers cite verbatim |
| `PRINCIPAL-REVIEWER-RUBRIC.md` | the human reviewer's own 10 blockers |
| `SHAPES.md` | shape decides pass band, file count, LOC, best agent |
| `HARDENING.md` | which traps still survive, with measured kill counts |
| `DESIGN-TEMPLATE.md` | the 14 sections DESIGN.md must contain |

**THE MATCHING SLICE, not the whole file:**

| File | Read only |
| --- | --- |
| `PROBLEM-PROFILES.md` (313 KB) | the closest shape/repo entry |
| `PATTERNS-ADVANCED.md` (194 KB) | the numbered Pattern your shape touches (22 namespace, 23 triviality, 24 post-base, 17 trap-stacking) |
| `lessons-learned.md` (225 KB) | the section for the artifact you are writing |
| `KNOWLEDGE.md` (122 KB) | the profile of the agent you are targeting |
| `TOO-EASY.md` (139 KB) | grep your feature class at dedup time |
| `SATURATED-REPOS.md` | grep your repo at pick time |

**ON SYMPTOM, when the thing happens:**

`TESTS.md` + `FALSE_POSITIVES.md` writing or fixing tests · `DESCRIPTION.md` writing meta.md ·
`SOLUTION.md` writing the patch · `DOCKER.md` the image · `WORKFLOW.md` the step sequence ·
`RULES.md` self-review · `AUTO-REVIEWER.md` an Auto Review finding · `HARDENING.md` + `TOO-EASY.md`
a too-easy batch · `DIAMOND*.md` only for Diamond · `PROMPTS.md` reusable agent prompts.

**Path convention.** Authoring runs from inside a `TaskN/` folder. `problems/`, `rejected/`, `worktrees/` (and `diamond-problems/` when created) are that TaskN's own folders. Everything else lives one level up in the workspace root, so commands and folder locations are written `../scripts/...`, `../.claude/hooks/...`, `../Aprroved/`. Doc citations such as `Instructions/PICK-FILTER.md` or `Olympus/Admin-Review/docs/...` name files in the workspace root.

**Cite what you used.** When a decision comes from the doctrine, name the file in `DESIGN.md` or
`feedback.md` (`per PICK-FILTER Gate 5`, `HARDENING S-tier trap`). A decision no file supports is one
you invented, and it should be marked as such so the next round can check it.

## Mandatory First Steps (Before ANY Code)

1. Read the ALWAYS tier above, then the matching slice for your shape. `Instructions/` governs every
   choice that follows - if you are about to do something it does not support, re-read before acting.
2. **Study the shipped corpus in `../Aprroved/` (16 approved Olympus problems — the ground truth for what actually clears review).** Open the closest-shape 1-2 side-by-side as scaffolding, and internalize `## ★ LEARNED FROM THE APPROVED CORPUS` below BEFORE designing. Every one of the 16 is Olympus; the modal outcome is 1/10 (10%) with a single solver. In HARD mode design toward that, not toward the ≤40% ceiling; in STANDARD mode design toward 3-4/10, not toward the ≤50% ceiling.
3. Identify shape FIRST — tells target pass rate, file count, LOC budget, best agent.

---

## ★ LEARNED FROM THE APPROVED CORPUS (`../Aprroved/`) — THE HARDNESS RECIPE

These are the empirical patterns from the 16 problems that PASSED human review. This section is the single highest-signal input for "make it hard." Read it at design time; every candidate must be built to match this recipe, not merely to clear the mode's pass ceiling. **The recipe is the same in both difficulty modes; only the required depth differs — HARD stacks ≥3 of the six levers and targets 1/10, STANDARD stacks ≥2 and targets 3-4/10** (see `## Difficulty Modes`).

**Actual approved ranges (design inside these, not to the bare floor):**

| Dimension | Range across 16 | Median | Design target |
| --- | --- | --- | --- |
| Pass rate | 7%–30% | **10% (1/10, single solver — usually Orion)** | **1/10.** Land here, not at 40%. |
| Effective LOC | 319–1485 | ~540 | **500–700** (cluster is 474–694; go higher only if the feature is genuinely that big) |
| Files | 4–21 | ~8 | 5–11 |
| Tests | 25–255 | ~69 | 50–95 |
| Language | Rust 9 · Python 3 · Go 3 | — | any accepted lang; Rust/statically-typed dominates the hard picks |

**The six hardness levers, ranked by how many of the 16 used each — a hard problem stacks 3+ of these:**

1. **One interdependent core kernel that drives many surfaces (≈13/16).** The difficulty is NOT breadth of independent functions — it is a single engine (`cmp_vars`, the Reed-Solomon decoder, the merge fold-kernel, `bind_outer`, the format-spec renderer) feeding every read/eval/render path, so a LOCAL fix to one surface REGRESSES another. Concentrate difficulty in one shared kernel; do not scatter it across N trivial helpers (those amortize to one pattern and read as too-easy).
2. **Exact-output correctness against an EXTERNAL oracle, fuzzed to 0 mismatches (≈12/16).** CPython 3.12, SQLite JSON1, Elasticsearch, duckdb, WPT, fontTools, proptest BTreeMap models. Pinning output EXACTLY is what holds the rate at 10% instead of 50% — near-misses (55/66, 219/234, 302/303) FAIL because one edge is wrong. Always build the oracle, fuzz it to zero mismatches, then pin exact output.
3. **Misdirecting traps — the failing test points AWAY from the cause (≈10/16).** techan: a wash-sale raises a lot's price so a *later* HIFO close fails; customasm: suffix-rename fails only the no-preceding-global case; surrealkv: `get_at` fails on timestamp-vs-seq ordering; tantivy: `bucket_selector` ordering surfaces downstream. The assertion that breaks must not name the fix.
4. **"The obvious code is wrong" sentinel / index-space edges (≈8/16).** fonttools: uniform `index += offset` shifts the 0xFFFF foreground sentinel; palette dedup must check EVERY palette not palette-0; gitql: serde `preserve_order`; anonymous-group numbering; starlark: grouping-aware zero-padding. The naive one-line implementation must be plausibly wrong on a specific edge.
5. **De-training via a bespoke or deliberately non-standard divergence (≈8/16).** Either an obscure low-training repo (dyon, customasm, surrealkv, tinywasm) OR a deliberate non-standard surface on a known spec (gitql `json_query` non-SQLite pre-order recursion) so the solver cannot pattern-match its training priors.
6. **Long-horizon multi-subsystem span (all ≥446 eff, several 686–1485).** parser→planner→executor, tokenizer→matcher→cache→invalidation. This clears the message-count + LOC floors and is distinct from trap difficulty — you need BOTH span and traps.

**Corpus-specific trap patterns beyond the general playbook — steal these:**

- **De-trap-one-universal-miss-at-a-time is the CONVERGENCE PATH, not a failure.** Almost every problem started at a 0%-batch caused by ONE genuinely-undiscoverable-from-meta universal-miss trap, then reached exactly 1/10 by making that single requirement discoverable in meta (a FAIRNESS CLARIFICATION, never difficulty-easing). starlark 0/6→1/10; tantivy 0/6→5/6→hardened→1/10; surrealkv de-trapped across batches 4 and 5. Expect this loop; do not panic-redesign at the first 0-batch — diagnose whether the universal miss is FAIR (keep) or undiscoverable (name the surface in meta).
- **★ The "fake difficulty = compile-time signature coin-flip" ANTI-pattern (killed early passes in deadpool, rust-url, barcode).** A statically-typed lib where agents must GUESS a signature (`Result` vs `Self`, `Option<&Url>` vs by-value, wrong return arity) produces a whole-test-binary COMPILE-WIPE. That reads as 0% or a noisy 30% but is NOT real difficulty and reviewers REJECT it. FIX: pin every new public signature/return-type/error-variant shape EXACTLY in meta.md (see the Rust API-shape memory), THEN source real behavioral difficulty from an orthogonal surface (deadpool's cancellation-safety of `get`; barcode's RS decode). If your only difficulty is "will they guess the signature", the problem is unfair and too-easy at once.
- **Documented-public-spec has a ~60% FAIR CEILING (tinywasm, customasm mirror-core Nova 10/10).** When the spec is public and transcribable (WASM EH 68/69, `#if` mirror), the CORE is too easy and you CANNOT get under 40% by making the core harder. Only stacking ORTHOGONAL COMPOUNDING integration walls the transcriber never reaches (cross-frame unwind, cleanup-on-branch-out, reentrancy rollback, address-dependent fixpoint coupling) drives it down. Pure-spec picks need the most hardening rounds — prefer an invented/bespoke feature over a famous portable spec.
- **N-fold accumulation / run-collapse (techan A13, surrealkv history).** Agents implement the single-instance case (one wash loss, one merge operand) and miss the loop + running total + uniform blend, or the maximal-run collapse. Reusable trap: make the correct behavior require accumulating across a variable-length run, not handling one instance.
- **Cache / invalidation-leak as the dominant miss (textual `_EXCLUDE_PSEUDO_CLASSES_FROM_CACHE`, 6+/10).** Add a feature to the matcher/engine but the new state must also be registered in a cache-exclusion / invalidation path. A wiring trap orthogonal to the algorithm — recurs and is genuinely hard to spot.

**Design mandate — STANDARD mode:** target 3-4/10. Same recipe, two levers instead of three: keep ONE interdependent kernel (lever 1) and add ONE other lever the feature carries naturally (usually 5 or 6), stack ≥2 interdependent+misdirecting traps, still pin every new signature exactly, and still span ≥2 files / ≥450 designed effective LOC. Dropping the external oracle is the usual difference — spell out the canonical output form in meta and assert that instead.

**Design mandate for "make it hard" (HARD mode, the default and the user's standing ask):** target 1/10. Pick an obscure or bespoke-engine repo (lever 5), build ONE interdependent kernel (lever 1) with an external oracle fuzzed to zero (lever 2), stack ≥3 interdependent+misdirecting traps (lever 3) including at least one "obvious code is wrong" edge (lever 4), span ≥5 files / ≥500 eff LOC (lever 6), and pin every new signature exactly to avoid the fake-difficulty anti-pattern. Do NOT pick a famous portable spec (≤60% ceiling) unless you also stack orthogonal integration walls.

## 5-File Deliverable (+ 2 Tracking Files, Same Folder)

```
problems/<repo>-<issue>/  (or diamond-problems/<name>/)
├── BASE_COMMIT.txt    # 40-char hash, saved immediately after clone
├── meta.md            # Plain prose, action-verb title, ≤200 words
├── test.patch         # test.sh + new test files; FAIL on base, PASS with solution
├── solution.patch     # Source-only changes diffed against $BASE_COMMIT
├── Dockerfile         # Pattern A (olympus-base-rust+chmod/symlink for Rust workspaces) or Pattern B (slim olympus-base-{lang} for Python/JS/Go)
├── feedback.md        # Local: strategic summary, attempt history, fix tracking (created from day one)
└── eval-results.md    # Local: per-agent table per run (created from day one)
```

The platform uploads only the 5 deliverables. `feedback.md` and `eval-results.md` are local-only but **must live inside the problem folder** alongside the deliverables — not in the working dir or a parallel directory.

**Forbidden in submission folder:** `*_SUMMARY.md`, `*_PLAN.md`, `*_READY.md`, `HANDOFF.md`, repo clones, READMEs.

**Post-approval lifecycle:** after confirmed human-reviewer approval, MOVE (do not copy) the folder from `problems/` into `../Aprroved/<slug>/` (the shipped corpus; `mv problems/<slug> ../Aprroved/<slug>`) and record the approval in its `feedback.md`. Never leave it duplicated in both `problems/` and `../Aprroved/`.

---

## Olympus Targets

| Dimension        | Value (sprint 2026-07)                                                   |
| ---------------- | ----------------------------------------------------------------------- |
| Solution +LOC    | **≥250 effective FLOOR; DESIGN to human-effective ≥450** (400 = platform auto-block); 600+ raw = Good |
| Files modified   | **≥2 floor**; 8–35 remains the healthy band (median ~17)                |
| Solver messages  | **≥40 solver-median** (long-horizon floor)                              |
| Solvability gate | ≥1 pass across 10+ Nova/Orion/Vega runs (**cannot be bypassed; 0% = redesign**) |
| Pass-rate        | **HARD (default): ≤40% MAX, target 1/10. STANDARD (opt-in): ≤50% MAX, target 3-4/10.** 0% = reject in both; above the ceiling = reject too-easy |
| Trap structure   | **HARD ≥3 / STANDARD ≥2** INTERDEPENDENT + MISDIRECTING traps (Nova≈Castor — the interdependent+misdirecting quality bar holds in BOTH modes) |
| FP check         | **MANDATORY final gate** (every passing agent really met all requirements) |
| Flakiness        | **MANDATORY** (repo baseline + new tests deterministic 3-5x)            |
| Hint system      | Removed April 2026 (Olympus); Diamond keeps hints                       |
| Revision rounds  | 3–5                                                                     |
| Payout           | **$150–350** (scales with scope · difficulty · fairness · quality)     |

Olympus solvability **cannot be bypassed**. 0% across runs → redesign.

---

## Shape Decision Tree (6 shapes; O-Trap deprecated)

Pick the shape that fits the feature most NATURALLY - do not force. If several fit, prefer the harder (lower-pass) shape the feature can sustain at the LOC floor; log the choice + rationale in `feedback.md`.

> **Sprint note:** the per-shape pass-rate column below (8–30%) is HISTORICAL landing data, not a per-shape target or cap. The only live rule is the active mode's single cap (**≤40% HARD / ≤50% STANDARD**; 0% = reject); design toward the low-pass edge of your mode regardless of shape. The file-count / LOC / test-count numbers are likewise observations — the binding floors are ≥2 files, ≥250 effective (design ≥450) LOC, ≥40 solver messages.

| Shape                       | Trigger                                           | Files | LOC | Tests | Pass   | Best Agent            |
| --------------------------- | ------------------------------------------------- | ----- | --- | ----- | ------ | --------------------- |
| **O-Composite-extend**      | Refactor existing aggregation across packages     | 9+    | 600 | 162   | 25–30% | Orion (2/2)           |
| **O-Composite-add**         | New feature spanning parser/compiler/VM/runtime   | 12    | 366 | 73    | 15–20% | Vega (3/5)            |
| **O-Pipeline-easy**         | New variant + cascading, familiar coalescing algo | 5     | 433 | 104   | 25%    | Vega (3/5)            |
| **O-Pipeline-hard**         | New variant + cascading, invent algorithm         | 4     | 413 | 103   | 15%    | Vega (2/6)            |
| **O-Algorithm-coverage**    | New variant + missing-element-in-list trap        | 4     | 379 | 68    | 10%    | Orion-alone (1/1)     |
| **O-Algorithm-correctness** | New variant + subtle algorithmic correctness      | 6     | 532 | 62    | 8%     | Mixed                 |
| **O-Trap (HISTORICAL)**     | Universal LLM blind spot at 0%                    | —     | —   | —     | 0%     | NOT VIABLE — redesign |

---

## Agents (April 2026)

| Agent     | Role                  | Cost     | Strengths                                    | Blind Spots                                                            |
| --------- | --------------------- | -------- | -------------------------------------------- | ---------------------------------------------------------------------- |
| **Nova**  | Exploration (10 runs) | ⚡1      | Exploration-heavy, compact passing solutions | Thrashing on hard problems → Early Termination, type conversion bypass |
| **Orion** | Evaluator (2 runs)    | standard | Decisive commit-and-implement, ~6.5 LOC/msg  | When wrong architecture chosen, doesn't pivot                          |
| **Vega**  | Refactor              | ⚡10     | Heavy multi-stage refactoring, 700–975 LOC   | O-Composite-extend symmetric refactor, O-Algorithm-coverage            |

**Castor deprecated.** Historical Castor blind spots still apply (same model family).

---

## 8-Step Workflow

### Step 0 — Pick Repo

If a repo is given, use it. If none is given, ASK the user which repo at intake (offer to auto-discover one); only if the user defers do you DISCOVER one yourself. When discovering, apply the criteria below and cross-check the candidate is not a REPO+FEATURE duplicate in `../Aprroved/`, `../Olympus/approved-problems/` and every problems folder (`problems/`, `../Task*/problems/`, `../problems/`, `../Olympus/problems/`), brainstorm 3-5 candidates and rank them by **iteration speed, meaning the 15-minute run budget and the speed filter below (a candidate that fails either is not ranked at all, it is discarded)** > architectural fit (behavioral public-API tests and rich domain logic) > niche-over-popular (less agent training data — matches corpus lever 5) > ability to sustain the 500+ effective-LOC corpus band > stars, pick the top-ranked, and log the ranking + reasoning in `feedback.md`. In interactive mode, surface the chosen repo as part of DESIGN.md at the gate (the repo choice is reviewed there, not before). Halt only if no candidate can meet the tier floor (a hard blocker).

**User standing preference (auto-discovery): a BRAND-NEW repo and a BRAND-NEW, genuinely HARD feature.** When the user defers repo choice, the auto-discovered repo MUST NOT be any repo already present locally - exclude every repo under `worktrees/` or `../Task*/worktrees/`, every `<repo>-*` in `problems/`, `../Task*/problems/`, `../problems/` or `../Olympus/problems/`, and every `<repo>-*` in `../Aprroved/` or `../Olympus/approved-problems/` (even though the global rules permit repo reuse for a different feature, this user wants a repo that has never been touched here). Pick a fresh repo, design a new feature on a subsystem no existing problem covers, and tune for the low-pass end of the active mode's band — **HARD: target 1/10 (10%), the corpus mode, NOT the ≤40% ceiling; STANDARD: target 3-4/10, NOT the ≤50% ceiling**: O-Algorithm-correctness / Excellent, subtle-correctness kernel stacked with orthogonal engineering surfaces per the `## ★ LEARNED FROM THE APPROVED CORPUS` recipe (one interdependent kernel + external oracle fuzzed to zero + ≥3 interdependent/misdirecting traps + one "obvious code is wrong" edge, all signatures pinned to dodge the fake-difficulty anti-pattern). Log the "new repo, never used locally" confirmation in `feedback.md`.

| Criterion    | Requirement                                           |
| ------------ | ----------------------------------------------------- |
| **Build step** | **NONE — hard reject.** No `Cargo.toml`, `CMakeLists.txt`, `pom.xml`/`build.gradle`, `.pyx`, or a `setup.py` carrying `ext_modules`. Small does not save it: mwparserfromhell is 13k lines in 1 MB and still fails, because it ships a C tokenizer. |
| **Test services** | **NONE — hard reject.** No `testcontainers`, `moto`, `localstack`, `pytest_postgresql` imported by the suite. frictionless fails on one line, `from moto import mock_aws`. A compose file alone does NOT count: croniter ships four for 32-bit CI and its ordinary suite needs nothing. |
| **Direct deps** | **≤5** (≤30 only if every other speed row is green)   |
| **Source lines** | **≤15k** non-test (≤60k tolerated) — must fit an agent's context |
| **Run budget** | **≤15 min for ONE agent run, setup through the last test invocation — HARD reject.** 900s total, of which mechanical time (setup + `12 x suite`) may claim at most a third, 300s. Measured, never assumed: `python ../scripts/screen_repo.py <path> --budget` prints `mechanical time in a run`. >450s = dead candidate. |
| **Suite runtime** | **≤30s** for the full base suite (≤60s tolerated, >60s reject). The old ≤300s tolerance is GONE: a solver invokes the suite ~12x per run, so 12 x 60s is twelve minutes of nothing but tests inside the budget. |
| **Env setup** | **≤120s** for the install the Dockerfile runs (≤180s tolerated). Prefer stdlib-only or 1-dep repos; every dep is image-build time the agent never gets back. |
| Stars        | **500 to 2000 — a BAND, not a floor.** Over ~2000 the repo is well-known, likely already used here, and the agent has seen more of it in training. Under 500 fails the platform requirement. Prefer a repo that is new, rarely used, and does something unusual. |
| **Env size** | **≤12 GB working ceiling (13 GB is the platform limit).** The whole test environment: image, toolchain, deps, fixtures. Measure with `docker image ls`. |
| **Platform runtime** | **≤25 min working ceiling (30 min is the platform limit)** for the environment end to end. Our own run budget is stricter at 15 min - hold the 15 and the platform ceiling never binds. |
| Activity     | ≥1 commit in last 12mo                                |
| **Usage flag** | If the platform marks the repo "heavily used" or "used more than usual", DROP it. The risk is not worth it and a saturated repo is worth little to the project. |
| Language     | TS/JS/Python/Go/Rust/Java/C/C++ — but the build-step row eliminates most Rust/C++/JVM candidates in practice, so **Python/TS/Go is where qualifying repos actually live** |
| License      | MIT, BSD, Apache, Boost, CC-BY (NOT GPL/AGPL). **"License not recognized" is NOT a verdict** - open the repo on GitHub and click through the License button to read it. **No License button at all = drop the repo immediately.** |
| Architecture | Behavioral testing through public APIs. Multi-package is a **preference, not a requirement**: a fast repo is usually single-package (croniter is one package, 17 source files, 2.2k lines) and that is fine when the FEATURE spans several new modules. **Never reject a fast repo for being small.** |

**★ SPEED FILTER — RUN IT FIRST, ON EVERY CANDIDATE, BEFORE ANY OTHER WORK.** It is the cheapest gate available and it removes most of the list. Measure, never eyeball:

```bash
# From the task dir (Task N/), which is where authoring runs. The script lives at the
# workspace root, one level up, so the path is ../scripts/ and NOT scripts/.
python ../scripts/screen_repo.py <git-url-or-local-path>     # seconds
python ../scripts/screen_repo.py worktrees/<repo> --run-tests  # also times the suite
python ../scripts/screen_repo.py worktrees/<repo> --budget     # times the install too
```

Run `--budget` on the candidate you intend to keep, before Step 1. Discard anything that
is not `croniter class` or `workable`, and discard anything whose `mechanical time in a
run` row is not GREEN even when every other row is. Reference numbers, all measured: croniter 2,169 lines / 1 dep / no build / no services. vermin and rule-engine also pass. mwparserfromhell fails on a C extension, frictionless on `moto`. Full criteria, calibration table and pick order: `Instructions/REPO-SPEED-FILTER.md`.

A green result is **speed only**. It does not touch licence, saturation, the per-repo quota, exclusivity (the canonical-org PR-diff check) or maintainer philosophy (the SIX-CHECK). Those still run, and any of them still kills the pick.

If two candidates both hold the budget, take the faster one: the margin is what the agent
spends on the actual problem, and a run that overruns is a lost datapoint rather than a
hard problem.

**⚠️ The trap that comes free with a fast repo: it carries NO incidental difficulty.** A heavy codebase donates difficulty through build config, cross-module wiring and integration plumbing. A croniter-class repo donates none, so **100% of the difficulty must come from semantics** — the algorithmic kernel, the canonical form, the edge cases. Two consequences, both paid for on croniter-schedule-algebra:

- **Cutting a requirement lands directly on the pass rate.** There is no incidental complexity underneath to hold the floor up. Three trap clusters removed took a batch from 0/4 to 1/4; two further cuts took a later batch to both agents at full marks.
- **A too-easy result may be an unfair sentence, not real difficulty.** In that later batch both agents failed the same ten tests, every one because the description wrote `is_empty` bare while writing `expressions()` and `matches(moment)` with call syntax, so both built a property. Nothing about the algebra troubled them. Diagnose WHY before easing anything: fixing the ambiguity removed the whole gap at once.

So on a fast repo, plan the traps as deliberately as the feature, pin every new API's call shape in meta.md, and re-check after each easing pass that what remains is work rather than guesswork.

```bash
# ALWAYS clone into worktrees/ at the WORKSPACE ROOT (Task N/worktrees/, NOT under Olympus/); problems/ likewise lives at Task N/problems/.
# NEVER move/relocate a clone after creating it - an IDE "update imports on move" refactor rewrites imports across the whole clone and breaks it. Create it in the right place from the start.
git clone <url> worktrees/<repo>
cd worktrees/<repo>
mkdir -p ../../problems/<repo>-<issue>
git rev-parse HEAD > ../../problems/<repo>-<issue>/BASE_COMMIT.txt
```

### Step 1 — Design Phase (HARD GATE — Produce DESIGN.md, NO Code)

Goal: ship in 1 revision round (accept ≤3). Weak design = 3–5 rounds.

**Run 5 phases in order, then handle the DESIGN.md gate per your Execution Mode (interactive: STOP for sign-off; autonomous: self-audit and proceed) - see the Gate behavior subsection below.**

#### Phase 1 — Repo Understanding (HARD GATE)

Demonstrate ALL 5 before any candidate:

- ✓ Architecture in ONE paragraph (2-min read)
- ✓ List 5 top-level subsystems + boundaries
- ✓ 3 high-entanglement zones (where features touch many files)
- ✓ Test framework + conventional test file location
- ✓ Cite 1 existing test file as formatting template

If any miss → STOP and read more code; after at most 2 reading rounds, if you still cannot articulate all 5, the repo is unsuitable - abandon it and pick the next candidate.

#### Phase 2 — Existing-PR Check (NON-NEGOTIABLE; #1 reject reason)

Per candidate keyword:

```bash
gh pr list   -R <owner>/<repo> --state all --search "<keyword>"
gh issue list -R <owner>/<repo> --state all --search "<keyword>"
```

ANY PR mentions/solves feature → ABANDON candidate. Document searches run.

#### Phase 3 — Propose 5–7 Candidates, Pick 1

Row per candidate:

| Candidate | One-line behavior | Shape | Files mod+new | Raw LOC | Meaningful (raw×0.65) | Predicted Nova | Dominant verdict | Reject? |

**Reject if ANY hits:**

- 3+ identical structural examples in repo (pattern-followable)
- Solvable by standalone new file with minimal wiring
- Single-file one-liner <100 LOC
- Cosmetic refactor / doc-only
- Bug in dependency, not project
- Already in `RULES.md § Features already used`
- Existing PR (Phase 2)
- Open issue covers as binding spec
- Outside TIER_TARGET LOC band

**Survivor MUST:**

- Match shape from `PLAYBOOK § Pattern 12`
- Predicted Nova pass matches shape band
- Touch real subsystem with integration hook
- Have 5–13 stated requirements in LOC band

#### Phase 4 — Produce DESIGN.md (14 sections, no extras, no missing)

```markdown
# DESIGN.md — {repo}-{slug}

## 1. Title (verb-led, 5–10 words, names specific subsystem)

Verb from: Fix / Add / Implement / Extend / Iterate / Rewrite / Handle.
Anti-titles: "Bug fix for #1380", "Fix the parser", "How to handle XYZ".

## 2. Shape classification

- Shape: O-Composite-extend / O-Composite-add / O-Pipeline-easy / O-Pipeline-hard / O-Algorithm-coverage / O-Algorithm-correctness
- Definition (cite PLAYBOOK § Pattern 12):
- Pass rate target: **≤40% HARD / ≤50% STANDARD (the active mode's sprint cap; 0% = reject either way, bias to the low-pass edge).** Historical per-shape landing data (NOT a cap): O-Composite-extend~25-30% / O-Composite-add~15-20% / O-Pipeline-easy~25% / O-Pipeline-hard~15% / O-Algorithm-coverage~10% / O-Algorithm-correctness~8%
- Best agent: {Orion / Vega / Orion-alone / Mixed}
- Dominant verdict: {MISSED_REQUIREMENT / REGRESSION / INTEGRATION_ERROR}

## 3. Public API surface (5–15 names)

Exactly the names tests will assert. One short line of semantics each.

- `name_1(args) -> ReturnType` — what it does
- `enum_variant_1` / `enum_variant_2` — what they represent
- `error_kind_1` — when raised
  "Same as X" forbidden — list every actual name.

## 4. Canonical output form (REQUIRED if tests use assert_eq! on structures)

- Sort order: {lexicographic / by-X-then-Y / preserves-input-order}
- Associativity: {right / left / flat}
- Dedup strategy: {first-occurrence / last-occurrence / none}
- Empty input: {returns X / errors with msg containing Y}
- Unicode handling: {as bytes / by codepoint / collation-aware}
- Negative/zero: {clamp / error containing "Z"}
  Each rule = one sentence (validator-hardening style).

## 5. Blind-spot pre-empts (match against 10-entry sentence bank in DESCRIPTION.md)

Quote canonical sentences verbatim. Limit ≤1 codebase-inferable requirement.
Categories: rule-resolution / sort-order / adjacent-vs-all / dedup /
iteration-termination / result-ordering / parallel-API / falsy-on-invalid /
compound-order / pipeline-placement.

## 6. Description draft (meta.md, plain prose)

Word budget: HARD CAP 200.
Body shape:
O-Composite-extend → 3 paragraphs (WHAT / behavior / edge cases)
O-Composite-add → 3 paragraphs (variant shape / normalization / supplementary API)
O-Pipeline-easy / O-Pipeline-hard → 1 paragraph with inline numbered rules (1)(2)(3)
O-Algorithm-coverage / O-Algorithm-correctness → short dense, ~10 words/rule

Forbidden: ## headers · formulaic labels · numbered lists · Box<...> wrappers ·
code-instead-of-prose · vague language · test-framework references · external framing.

## 7. File footprint (sketched against real source files)

| Action | Path               | Current LOC | Raw delta | Meaningful (×0.65) | Reason |
| ------ | ------------------ | ----------- | --------- | ------------------ | ------ |
| MODIFY | path/existing.go   | XXX         | +YY       | YY×0.65            | …      |
| NEW    | path/new_module.go | —           | +YY       | YY×0.65            | …      |

TOTAL: {raw}/{meaningful} across {N modified + M new} files.

Tier band check:
Olympus → 400+ raw floor, 600+ Good, 2-file hard floor (8-35 remains the healthy band, median ~17)

LOC discipline:

- Sketch 2-3 hardest files in REAL code, NOT file-walk maxima (overshoots 50-75%)
- Calibration: pest-error-recovery design walked 705 LOC; reality 398 meaningful

## 8. Solution outline — pure-function helpers (1+ per behavior)

Every helper maps 1:1 to description sentence. Signature + 2-line description.

helpers:

- helper_1(...) -> ... ← description requirement #1
- helper_2(...) -> ... ← description requirement #2
- helper_3(...) -> ... ← description requirement #3

If the shape has iterative semantics, include fixpoint loop verbatim:
loop {
let next = current.clone().map_top_down(|e| transform(e, ...));
if next == current { break; }
current = next;
}

If recursion through references possible, include cycle-trace pattern:
fn check(expr, ..., trace: &mut Vec<String>) -> bool {
// push ident before recurse, pop after
}

## 9. Test file outline

Path: <crate>/tests/<feature>\_tests.<ext> (one new file at conventional location)

Block 1 — Imports (only what tests need)
Block 2 — Builder helpers (10-30 one-liners): {list types}
Block 3 — Assertion helpers (1-3, substring-match for errors): {list signatures}
Block 4 — Tests grouped by requirement bucket:
Bucket "behavior X": N tests including edge cases
Bucket "behavior Y": N tests
Bucket "edge cases": empty / zero / single / boundary / unicode / recursion / null
Bucket "stated inverse": (if applicable)

Test count anchor (observational): O-Algorithm-correctness 62 / O-Algorithm-coverage 68 / O-Composite-add 73 / O-Pipeline-hard 103 / O-Pipeline-easy 104 / O-Composite-extend 162.

5-axis coverage check (ALL ✓):
✓ Every described behavior in meta.md (≥1 test per sentence/bullet)
✓ Every public API surface
✓ Every solution branch (every if, match arm, early return, recursive case)
✓ Standard edge cases (empty / zero / single / boundary / unicode / recursion / null)
✓ Stated inverse (if "X happens when Y" matters and isn't symmetric)

## 10. Forced trait bounds / generics / kwargs (test-first discovery)

Sketch test helper signatures BEFORE spec. Walk closures/generics/kwargs they
invoke. Document FORCED bounds. If forced but not obvious → add to §11 + §6.

Examples:
Rust — FnOnce vs FnMut vs Fn (recover() trap from pest-error-recovery: 4/10 died)
TS — generic narrowing / conditional types
Python — **init** kwargs / dataclass fields / default values

## 11. Predicted trap matrix (2–3 named traps, all with mitigations)

| #   | Trap | Why agents hit it | Pre-empt sentence (in §6) | Test that catches it |
| --- | ---- | ----------------- | ------------------------- | -------------------- |
| 1   | …    | …                 | …                         | …                    |
| 2   | …    | …                 | …                         | …                    |

Wrong Logic % signal: ≥25% indicates a subtle algorithmic trap (O-Algorithm shapes). Confirm the spec is unambiguous, not accidentally underspecified.

## 12. Tier + category decision

- Tier: Olympus
- Difficulty mode: HARD (default) | STANDARD (ONLY if the user explicitly asked — quote the ask)
- Sub-rank: Olympus-Okay/Good/Excellent
- Category at submit time:
  enhancement — modifying existing function/pass/subsystem ("Rewrite…", "Extend the existing…")
  feature-request — net-new (new public type/API/config) ("Add…", "Introduce…")
- Pick honest category. Mismatch = automatic FAIL.

## 13. Predicted Nova pass rate

- Predicted: N% – M%
- Reasoning: shape band + difficulty levers used (precision wording / file count /
  interacting requirements / cross-subsystem integration / near-miss tests /
  codebase-inferable hint 0–1 max) + which of the 6 corpus levers are stacked (need ≥3)
- Sanity check (HARD mode, default): **corpus mode is 1/10 (10%) with a single solver — design there.** 0% → redesign (solvability cannot be bypassed). **>40% → too easy** (>4/10 fair Nova). A prediction of 25–40% means the recipe is under-stacked: add an interdependent+misdirecting trap or an exact-oracle discriminator before exiting Design.
- Sanity check (STANDARD mode): design to **3-4/10 (30–40%)**. 0% → redesign, same absolute floor. **>50% → too easy.** A prediction of 45–50% is NOT "in band" — it leaves no headroom for the fairness clarification a batch almost always forces, so add the second interdependent+misdirecting trap before exiting Design.

## 14. Quality-gate checklist (ALL ✓ required to exit Design)

- [ ] Repo understanding: 5/5 in Phase 1
- [ ] Existing PR check: 0 hits in Phase 2 (paste search commands)
- [ ] Closest 1-2 problems from `../Aprroved/` opened side-by-side as scaffolding
- [ ] Difficulty mode declared in § 12 (HARD unless the user explicitly asked for STANDARD)
- [ ] **HARD mode — corpus hardness recipe satisfied (design to 1/10, not the 40% cap):** ONE interdependent core kernel driving ≥3 surfaces · external oracle identified + plan to fuzz to 0 mismatches · ≥3 interdependent+misdirecting traps incl. ≥1 "obvious code is wrong" edge · every new signature/return-type/error-variant pinned in meta (no fake-difficulty signature coin-flip) · NOT a famous portable spec (or, if it is, orthogonal integration walls stacked to beat the ~60% ceiling)
- [ ] **STANDARD mode — reduced recipe (design to 3-4/10, not the 50% cap):** ONE interdependent core kernel driving ≥2 surfaces · ≥2 interdependent+misdirecting traps incl. ≥1 "obvious code is wrong" edge · every new signature/return-type/error-variant still pinned exactly in meta · oracle optional, but then the canonical output form is spelled out in meta instead · every non-difficulty floor (LOC / files / messages / ≤200 words) met in full
- [ ] Title: verb-led, 5-10 words, names specific subsystem
- [ ] Shape declared with PLAYBOOK § Pattern 12 citation
- [ ] Public API surface lists every name tests will assert (no "same as X")
- [ ] Canonical output form spelled out (sort, associativity, dedup, empty, unicode, negative)
- [ ] 0–1 codebase-inferable requirements
- [ ] Description draft: word count in shape band, hard cap ≤200
- [ ] Description draft: no ## headers, no formulaic labels, no Box<>, no code-prose
- [ ] File footprint sketched against REAL source files
- [ ] Raw LOC and meaningful LOC both within tier band
- [ ] Solution outline: 1+ pure-function helper per description sentence
- [ ] Fixpoint loop / cycle-trace pattern included if applicable
- [ ] Test file outline: 4-block layout, scenario-encoded test names
- [ ] 5-axis test coverage planned
- [ ] Forced trait bounds / kwargs documented
- [ ] 2–3 named traps each with pre-empt sentence + catching test
- [ ] Predicted Wrong Logic understood (≥25% signals an O-Algorithm trap, not an ambiguous spec)
- [ ] Predicted Nova pass rate sits under the ACTIVE MODE's ceiling with headroom (HARD ≤~25%, STANDARD ≤~40% at design time)
- [ ] Tier and category match the description
- [ ] Feature is NOT pattern-followable
- [ ] Feature is NOT in RULES § Features already used
```

#### Phase 5 — Failure-Mode Self-Audit (before declaring done)

Walk `PLAYBOOK § Pattern 8` (5 revision buckets), answer each:

- Bucket 1 — Hidden requirements? Any test in §9 not covered by sentence in §6? → fix §6
- Bucket 2 — Tech-spec tone? §6 has `##` heading or formulaic label? → rewrite plain prose
- Bucket 3 — Tests pass on base? §9 has test not using new API? → remove or redesign
- Bucket 4 — Tests over-constrain? §9 asserts internal-only behavior agents can't infer? → loosen or hint in §6
- Bucket 5 — Solution under 200 LOC, problem too easy? §7 raw <170? → expand scope (parallel API, additional edge case dimension), don't pad

Walk `RULES § Real Revert Causes` — confirm none apply:
hidden requirements / test.sh trickery / redundant tests / exact-string assertions /
code duplication / scope creep / regression-on-base / AI-generated comments /
weak assertions / wrong package / dead code / missing validation / ambiguous bounds /
flaky tests / pre-existing test passes / vacuously true assertions

Walk `AGENTS § Confirmed Blind Spots` — confirm any that apply have a §5 pre-empt:
specific examples override general / type inference too restrictive /
initializing = default constructor / cross-feature ordering / reference vs deep copy /
AST traversal default bottom-up / rule resolution skipped / unstated inverse / default ordering

#### Output

Write `DESIGN.md` in problem folder with all 14 sections. Append:

- "Why this is not a duplicate" — cite closest 1–2 approved problems (include same-repo siblings if you reused the repo) + differentiator. Reusing a repo is allowed; only the FEATURE must differ
- "Predicted iteration cycles: N" (target 1, accept ≤3)

**Gate behavior (mode-aware - see Execution Modes).** DESIGN.md is the SOLE deliverable of this phase; no code, tests, or Dockerfile yet. In **interactive** mode STOP and present for sign-off. In **autonomous one-shot** mode confirm the gate is fully green (every Section 14 checkbox ticked AND every Phase 5 self-audit bucket resolved), log assumptions in `feedback.md`, then proceed to Step 2. Either way a non-green gate or a hard blocker stops the run.

### Step 2 — Dockerfile

**Pattern A (Rust workspaces, default for Rust):**

```dockerfile
FROM public.ecr.aws/d3j8x8q7/olympus-base-rust:latest
ENV RUSTUP_HOME="/root/.rustup"
ENV CARGO_HOME="/root/.cargo"
ENV PATH="/root/.cargo/bin:${PATH}"
WORKDIR /app
COPY . .
RUN chmod -R a+rX /root \
    && for f in /root/.cargo/bin/*; do ln -sf "$f" /usr/local/bin/; done \
    && cargo fetch && cargo build --workspace
CMD ["/bin/bash"]
```

**Pattern B (Python/JS/Go):**

```dockerfile
FROM public.ecr.aws/d3j8x8q7/olympus-base-{lang}:latest   # {lang} = python|typescript|go
WORKDIR /app
COPY . .
RUN {install_command}
CMD ["/bin/bash"]
```

Verify offline: `docker run --rm --network none --user 1000:1000 -v /tmp/out:/out img bash -c "/app/test.sh --output_path /out/base.xml base"` then `grep -c '<testcase' /tmp/out/base.xml` > 1.

**Time the image build and the suite inside the container, against the 15-minute run budget:**

```bash
time docker build -t img .                                   # target <=120s, reject >180s
time docker run --rm --network none img bash -c "/app/test.sh --output_path /tmp/b.xml base"
time docker run --rm --network none img bash -c "/app/test.sh --output_path /tmp/n.xml new"
```

`new` mode is the command a solver runs over and over, so keep it scoped to the new test
files and under 10s. If base mode alone eats the budget, scope it per `TESTS.md` and record
the reason in `feedback.md`. Never install at test time; all fetching happens in the build.

### Step 3 — Tests + test.sh

**4-block layout (Rust):** imports → builder helpers (10–30 one-liners) → assertion helpers → granular `#[test]` functions.

**Coverage axes (count-agnostic):**

1. Every described behavior in meta.md
2. Every public API surface
3. Every solution branch
4. Standard edge cases (empty/zero/single/boundary/unicode/recursion/null)
5. Stated inverse if asymmetric

**Naming:** scenario-encoded snake_case — `range_z_to_a_errors`, `dedup_two_class_is`, `fixpoint_three_way_prefix_folds_completely`.

**Filename collision pre-check:** pick test FILENAMES an LLM cannot guess from the description (rename `test_cache.py` -> `test_cache_verification.py`); NEVER put `shipd` or `olympus` in a test filename.

**Assertions:**

- Strong: `assert_eq!` on tree/list/string outputs; `expect_error(input, "alternative")` substring-match for errors
- Weak (flagged): `is_ok()`, `length > 0`, `toBeDefined()`, exact full-message error match

**test.sh requirements:**

- `#!/usr/bin/env bash` + `set -uo pipefail`
- Position-independent arg parsing (case loop, not `$1` for mode)
- Accepts `--output_path <path>`
- `base` mode runs ALL existing tests; `new` mode runs ONLY new test files
- Produces JUnit XML
- **Build-failure fallback (Rust) — non-negotiable.** Without it, cargo crash → empty XML → "No test suite results were found."

JUnit by language:

- Python: `pytest --junitxml="$OUTPUT_PATH"`
- Go: `go test -v ... 2>&1 | go-junit-report > "$OUTPUT_PATH"` (install `go-junit-report` in Dockerfile)
- TS vitest: `vitest run --reporter=junit --outputFile="$OUTPUT_PATH"`
- TS bun: `bun test --reporter=junit 2>"$OUTPUT_PATH"`
- Rust: bash-regex `run_and_produce_junit` from `Instructions/TESTS.md § Rust — Olympus-Approved bash-regex`
- Deno: `deno test --junit-path="$OUTPUT_PATH"` + new-mode fallback if XML has 0 testcases

#### ⚠️ JUNIT REPORTER CONTRACT — every rule below was paid for by a verifier FAIL

If you hand-roll a JUnit writer (Rust, or any language whose harness has no native JUnit output),
it MUST satisfy all seven rules. Each one caused a real rejection.

1. **Test IDs must be position-independent.** NEVER disambiguate duplicate test names by their index
   in the log (`name#276`). Parallel harnesses print in completion order, so the index is
   nondeterministic and the SAME test gets a different ID between the with- and without-solution
   runs; the wrapper then cannot match its p2p set and every one of them reads as "not passing".
   Derive IDs from stable facts: `classname = "<stage>::<source path>"`, `name = <test path>`.
   Run one cargo/pytest invocation PER PACKAGE so the package name is in the ID - two crates can
   ship the same target name AND the same source path. NEVER put a build hash in an ID: it changes
   when solution.patch changes the source, breaking cross-run matching.
2. **Verify the ID SET, not the counts.** Counts stay stable while IDs churn. Gate on:
   base-mode ID set byte-identical across 3 runs, AND identical with vs without solution.patch.
3. **A build/collection failure MUST report failures > 0.** Emitting it as `skipped` makes the XML
   read all-green while the shell exits nonzero, masking a candidate whose code still does not
   compile. Count it in `failures`/`errors`.
4. **...but a synthetic failure name is an unclassifiable extra.** The wrapper requires every
   testcase in the before-run to be in p2p, in f2p, or skipped. Satisfy 3 and 4 together by
   ENUMERATING THE REAL TEST NAMES from the test file and emitting each as FAILED with the build
   diagnostic. Verify the enumerated ID set EXACTLY equals a real run's (extras are fatal, and a
   flag such as "am I inside the gated module" must not leak past that module - emit gated tests
   last, or track scope properly).
5. **Put the real diagnostic in every failure element.** A hardcoded `assertion failed` throws away
   the panic predicate and the left/right values. Parse the harness's per-test failure blocks
   (`---- <test> stdout ----`) and key them by the SAME (stage, suite, name) coordinates as the IDs.
6. **Sanitize XML-illegal control characters.** `xml.sax.saxutils.escape` does NOT remove them. Any
   suite that renders ANSI (or any binary-ish content) can carry a raw ESC (U+001B) into the failure
   body and make the document unparseable, hiding the failure entirely. Replace the XML-1.0-illegal
   range (00-08, 0b, 0c, 0e-1f, 7f) with a visible escaped form BEFORE escaping, then PARSE THE
   WRITTEN FILE to prove it is well formed.
7. **Attribute a failure to the STAGE that failed, not to the global log tail.** With several
   invocations per run, an early stage can fail to compile while later stages succeed; the last N
   bytes of the combined log then contain only the later, successful output. Split the log on your
   own stage markers, find the first segment that produced no test-result line, and put THAT
   segment (plus its label) in the failure body. Drill it with a mixed run: break an early package,
   leave the rest healthy, and confirm the report names the failed stage AND carries its compiler
   error.
8. **Never discard the reporter's exit status.** `python3 - ... <<'PY'` followed by `exit "$STATUS"`
   exits 0 even when the report could not be written. Capture it and fail loudly.

Prove each with a forced-failure drill, not by reading the code: break a source file (compile
failure), break one assertion (diagnostic present + XML parses), and pass a DIRECTORY as
`--output_path` (nonzero exit).

### Step 4 — Solution

#### ⚠️ INTEGRATION COMPLETENESS — audit EVERY path that consumes what you changed

A feature that works on the paths your tests happen to take, and silently degrades on the others, is
the most common Comprehensiveness deduction. Before declaring the solution done, enumerate every
consumer of the type/config you touched and confirm each one either handles the new state or cannot
reach it. Concretely:

- **Every dispatch branch.** If a builder picks among fast/buffered/streaming paths, the fast one is
  usually the one you forgot. Where a branch structurally cannot support the feature (a zero-buffer
  streaming path cannot see a whole column), fix it AT THE DISPATCH - route the feature-bearing case
  to a branch that can, and leave the fast path untouched so existing users pay nothing.
- **Every `From`/`TryFrom`/`as_*` conversion over the enum you extended.** An exhaustive match forces
  an arm, but a catch-all (`_ => Self::default()`) compiles and silently drops your variant. These
  are invisible to rendered-output tests because those construct the type directly - assert the
  round trip in BOTH directions explicitly.
- **Every cached/derived value your change invalidates.** If the framework has a "did this option
  change layout?" hint (`hint_change`, dirty flags, memoized dimensions), an option that used to be
  layout-neutral may stop being so. Applying settings in the REVERSE order is the test that finds
  it: `width(...)` then `your_option()` behaves differently from `your_option()` then `width(...)`.
  Test both orders.
- **Every knob that BOUNDS how much input the implementation sees.** Streaming/lazy APIs expose
  limits (`sniff`, `chunk_size`, `sample`, `limit`, `head`) that cap how many records are inspected
  while ALL records still get rendered. If your feature needs whole-collection knowledge (a shared
  offset, a global max, a column-wide layout), a prefix-bounded estimate silently breaks it for
  input beyond the bound, and small fixtures never reach that path. Decide explicitly: either the
  feature forces full buffering when it is active (say so in the doc comment, since it changes the
  memory contract), or it must degrade in a way the description states. Test at the bound: set the
  limit to 1 and to 0, and set it together with any explicit-dimension configuration - a zero bound
  plus explicit dimensions is the combination that most often reduces the feature to a silent no-op.
- **Every sibling renderer/backend** re-exported from the public API, and every feature-gated
  `#[cfg]` body of a function you edited - run the suite under BOTH feature configurations, or one
  body goes behaviorally untested and any mutation aimed at it silently dies.

Each of these is cheap to check and expensive to miss: they surface as "the feature integration is
not perfectly uniform across the full API surface", which caps the score even when every test passes.

Match repo style exactly (naming, patterns, error handling, comment convention — NOT blanket ban).

**Universal patterns:**

- Pure-function helpers extracted (1+ per behavior the description names)
- Fixpoint loops: `loop { … if !changed { break; } }` when description says "iterate"
- Cycle-trace pattern for recursive AST traversal

**Forbidden:**

- `// TODO`, `// FIXME`, `// NOTE`, `// Step N:`, `// CATEGORY N:` markers
- `println!`, `eprintln!`, `dbg!`, `console.log`, `print()`, `fmt.Println`
- Commented-out alternatives
- Speculative defensive guards
- Drive-by refactors of unrelated files
- Breaking existing function signatures (use overload / new method)
- AI slop (verbose boilerplate)

**Tier LOC (EFFECTIVE, not raw):**

- Olympus: 400+ EFFECTIVE floor, cleared with margin (~430+ effective / ~480-520 raw), 600+ Good, across 8–35 files. Reviewers RE-COUNT effective LOC excluding repetitive/wrapped/dead lines, so raw >400 with effective <400 is reverted.
- Before declaring the solution done, run `python3 ../.claude/hooks/effective_loc_check.py solution.patch` (conservative compression-pass count). If under the floor, expand scope or pivot to a harder feature - never pad with repetitive breadth.

### Step 5 — Description (meta.md)

- Title: `# <Action verb> <subsystem>` — Fix/Add/Implement/Extend/Iterate/Rewrite, 5–10 words
- Body: 2–6 plain-prose paragraphs, NO `##` headers, NO formulaic labels (`Problem Description:`, `Test Assumptions:`)
- Word budget: Olympus cap 200
- Backticks ONLY for new public API names (not internal types, no `Box<...>` wrappers)
- No code-instead-of-prose ("the rate is a decimal number," not `(float64)`)
- Spell out canonical form (sort order, associativity, dedup) when tests use `assert_eq!` on structures
- Apply blind-spot pre-empt sentences (see `Instructions/DESCRIPTION.md § Blind-Spot Pre-Empt Sentence Bank`)
- Every test traces to description; every described behavior has a test; ≤1 codebase-inferable requirement

- **A knob's DOC EXAMPLE is a contract too, not just its tests.** Rustdoc/README examples that show
  concrete output ("notice because of sniff 1 all rows after the first are truncated") are visible to
  the solver and are exactly what a reviewer greps. Read the doc comment of every knob your feature
  interacts with, not only the test file. When a fix would contradict such an example, scope the fix
  to the configurations the example does NOT cover - typically the ones where the knob is irrelevant
  because the user supplied the value explicitly.
- **NEVER let a fix silently redefine an edge case the repo already asserts.** Before changing how
  an existing knob behaves, grep the repo's OWN tests for that knob at its boundary values
  (`sniff(0)`, `limit(0)`, empty input) and read what they assert. A solver preserving a visible,
  asserted contract must not fail your suite. If your feature genuinely needs different behavior
  there, either scope the change so the asserted edge case still holds, or state the new rule in
  meta.md. Scoping is almost always right: fix only the configurations that actually render
  something wrong, and leave the ones the repo already pins alone. Then add a test asserting the
  PRESERVED behavior, so the next change cannot regress it either.
- **NEVER pin an unstated fallback for a case the description makes impossible.** If a setting can
  force a state where a headline invariant cannot hold (a fixed width too small to preserve the
  required offset, a capacity too small for the required element), the prompt usually has no opinion
  about which way it degrades - and several fallbacks are defensible. Asserting the exact output
  there encodes an author choice as a hidden requirement and is a Test Fairness FAIL, even when the
  rendering is correct. Assert the STRUCTURAL invariant instead (the frame stays intact, nothing
  overflows its cell, no panic), which every reader can derive, or state the policy in meta.md and
  then test it. Relaxing is usually the better trade: it keeps the prompt about the feature.

### Step 6 — Generate Patches

```bash
BASE_COMMIT=$(cat problems/<repo>-<issue>/BASE_COMMIT.txt)

# test.patch (test.sh + new test files)
git add test.sh test/<feature_test>
git diff --cached -- test.sh test/<feature_test> > problems/<repo>-<issue>/test.patch

# solution.patch (source files only)
git diff $BASE_COMMIT -- src/file1 src/file2 > problems/<repo>-<issue>/solution.patch

# For new untracked source files
git add src/new_module
git diff --cached -- src/new_module >> problems/<repo>-<issue>/solution.patch
```

**Never:** `git diff HEAD`, `git diff origin/main`, bare `git diff $BASE_COMMIT` (no file paths = everything).

**RUN THE REPO'S OWN STYLE GATES BEFORE GENERATING PATCHES.** Read `.github/workflows/*` and note
every gate the project enforces (`cargo fmt --all -- --check`, `cargo clippy ... -D warnings`,
`ruff`, `gofmt -l`, `eslint`). Measure the BASE tree first: a gate the base already fails is not
yours to fix, and a gate the base PASSES is one your patch must not break. Then run the formatter
over the patched tree and re-run the linters before every patch generation. Two traps:

- **The generated test file is a target too.** `cargo fmt --all` (and `gofmt`, `black`, `prettier`)
  formats test files, so a hand-emitted or script-emitted test file must be formatted as well.
  Do not hand-predict the formatter's line-wrapping in your generator - run the real formatter as
  a pipeline step after generating and before diffing.
- **Formatting the test file can silently break a harness that PARSES it.** If `test.sh` enumerates
  test names out of the source (see the JUnit contract rule 4), the formatter may collapse a
  multi-line macro invocation onto one line and your parser will stop matching it. After any
  reformat, re-run the enumeration drill and confirm the enumerated ID set still EXACTLY equals a
  real run's - this exact sequence silently dropped 4 of 305 cases once.

Also strip editing residue the linter catches: a blank line left between a doc comment and its item
fails `clippy::empty_line_after_doc_comments` under `-D warnings` and reads machine-generated.

**VALIDATE BEFORE YOU WRITE — a patch generator must never clobber a good patch.** Run every
separation/sanity assertion on the in-memory diff text and only then open the output files. A
generator that writes first and asserts second WILL destroy solution.patch the moment it runs
against a tree that has test.patch applied but not the solution (an easy mistake between validation
rounds), and the working tree is usually already reset, so the reference exists nowhere. Assert at
minimum: no test file or Dockerfile inside solution.patch, test.patch holds exactly the expected
file count, solution.patch contains a known core file, and solution.patch spans a plausible number
of files. Prove the guard by running the generator against a solution-less tree and confirming both
patch files are byte-identical afterwards (md5).

**If you do lose the solution, it is usually recoverable.** Every prior `git add` left the blobs in
`.git`; `git fsck --lost-found` lists them. Select by OBJECT MTIME (the last good generation), NOT
by content similarity - similarity silently picks a stale revision, and it cannot tell near-identical
sibling files apart (disambiguate those by which type each defines). Restore, then prove the recovery
by RUNNING THE SUITE, never by eyeballing the diff. Use full 40-char hashes; splicing a short hash
into a map corrupts it into a nonexistent object and writes an empty file.

**Windows CRITICAL:** Patches as UTF-16LE BOM silently fail `git apply`. Generate via Python `subprocess` with `text=True, newline='\n'` (the snippet in `CLAUDE.md § Patch Encoding on Windows`). Verify: `file solution.patch` says "ASCII text".

**Validate both orders:**

```bash
git checkout $BASE_COMMIT && git clean -fd
git apply test.patch
./test.sh --output_path /tmp/base.xml base   # PASS
./test.sh --output_path /tmp/new.xml new     # FAIL
git apply solution.patch
./test.sh base                                # PASS (no regressions)
./test.sh new                                 # PASS

# Reverse
git checkout $BASE_COMMIT && git clean -fd
git apply solution.patch
git apply test.patch
./test.sh base && ./test.sh new               # both PASS
```

### Step 7 — Run Checks + Iterate

Layered checks:

1. Artifact (5 files, Dockerfile builds, base PASS, new FAIL-on-base, JUnit XML valid) — 0–1 rounds
2. Description quality AI review — 1–3 rounds (HIGH blocks; MEDIUM/LOW advisory)
3. Tests quality AI review — 1–2 rounds
4. Alignment check (every test → description requirement)
5. Nova empirical (≥10 runs) — pass rate must land in shape band
6. Orion coverage (≥2 runs)

Olympus: 3–5 ROLLOUT rounds. >5 rollout rounds = playbook patterns not followed (see
`PLAYBOOK.md § Pattern 8`). This counts AGENT BATCHES only - platform quality-check iterations are a
separate, much larger and much cheaper counter (30+ is normal). See
`## Platform Check Pipeline § Iteration budget`.

**Fix ALL issues in one pass before rerunning** (each rerun costs tokens; edits stale results).

#### Working from a DOWNLOADED batch (how a 0-batch becomes solvable without guessing)

A platform batch comes back as a zip. Unpack it per run into the problem folder and keep it:
`problems/<name>/agent-runs/<Solver>_<Eval>_<N>/`. CLAUDE.md requires this at EVERY batch, and
every iteration section here (`§ N` pricing, `§ Z` forcing, the de-trap loop in
`## ★ LEARNED FROM THE APPROVED CORPUS`) assumes these files are on disk. Reasoning about a batch
from memory is how a fair trap gets eased and a 1/10 problem becomes a 5/10 reject.

| file | what it answers |
| --- | --- |
| `run.txt` | which solver + evaluator, and the run URL to reopen |
| `eval-result.json` | `verdict`, plus the graded fairness fields: `problem_assessment.description_clear`, `.tests_deterministic`, `.difficulty`, and `environment_assessment` (any unfair/blocker flag lives here) |
| `junit-new.xml` | WHICH new tests failed, by name. The input to kill counts |
| `junit-baseline.xml` | whether the agent regressed the repo; baseline must be clean or the run is a no-signal |
| `test-log.txt` | the assertion text and traceback behind each named failure |
| `solution-patch.patch` | the agent's source changes. This is the file you REPLAY |
| `workspace-diff.patch` | everything it touched, scratch files included. Read for approach, never replay |
| `trajectory.json` | message count (the >=40 long-horizon floor) and where the run spent itself |

**1. Aggregate kill counts across the whole batch BEFORE opening any single run.** The shape of the
counts is the diagnosis; one run's failure list is an anecdote.

```bash
python - <<'EOF'
import glob, json, collections, xml.etree.ElementTree as ET
runs = sorted(glob.glob("agent-runs/*_*_*"))
kills = collections.Counter()
for r in runs:
    verdict = json.load(open(f"{r}/eval-result.json"))["verdict"]
    root = ET.parse(f"{r}/junit-new.xml").getroot()
    failed = [tc.get("name") for tc in root.iter("testcase")
              if tc.find("failure") is not None or tc.find("error") is not None]
    total = sum(1 for _ in root.iter("testcase"))
    print(f"{r:34} {verdict:26} {total - len(failed)}/{total} passed")
    kills.update(failed)
for name, count in kills.most_common():
    print(f"  {count}/{len(runs)}  {name}")
EOF
```

**1b. Re-cluster the counts by SURFACE, because the test-name view LIES.** A batch can show no
test failing in every run and still be dying of a single unstated requirement, because each run trips
a different test of the same family. Group the failing names by the requirement they test, then count
the RUNS each surface killed. Verified on a 4-run pony batch: the top test name was 3/4 and read as a
scattered near-miss, while the composite-primary-key SURFACE (three differently-named tests) killed
4/4 and was the whole reason the batch was 0/4.

```python
SURFACE = {"test_composite_pk_entity_with_join_condition": "composite PK", ...}  # name -> requirement
surf = collections.defaultdict(set)
for run, failed in fails.items():
    for name in failed:
        surf[SURFACE[name]].add(run)          # count RUNS, not tests
```

**2. Discount the no-signal runs first.** `FAIL_TEST_MISMATCH`, `agent_blame_unfair=true`, a dirty
`junit-baseline.xml`, or an `environment_assessment` blocker means the run measured the harness, not
the problem. Drop it from the rate before computing anything. `FAIL_MISSED_REQUIREMENT` with a handful
of named failures is the opposite: a near-miss, and the best calibration signal in the set.

**3. Decide from the SHAPE of the kill counts, never from the rate alone.**

| kill-count shape | what it means | the move |
| --- | --- | --- |
| one test or cluster fails in EVERY fair run | the 0%-trap: a requirement that is not discoverable from meta.md | de-trap THAT ONE surface by naming it in meta (fairness clarification, NOT difficulty easing). This is the 0/10 -> 1/10 convergence path, one trap per round |
| scattered: each run dies on a different few | calibrated and near-solvable | run MORE, do not ease. P(0 passes in 4 \| p=0.10) = 66%, so a 0/4 is the expected reading of a 10% problem |
| everything fails at import or collection | environment or harness blocker | fix the Dockerfile/test.sh; the batch carries no difficulty signal |
| all runs pass, or over the mode ceiling | too easy | `§ Difficulty Levers`: expand scope or add an interdependent+misdirecting trap, never reword |

`description_clear: false` or a `tests_deterministic: false` in ANY run outranks all of the above: fix
that first, because every other number in the batch was measured against a broken environment.

**3b. PRICE every candidate cut offline, from the stored JUnit, before editing anything.** A run
passes iff it failed nothing outside the set you are considering forgiving, so the whole bracket is
computable from the XML you already have, with no rebuild and no agent spend. Run it cumulatively,
cheapest surface first, and stop at the last cut that stays under the mode ceiling:

```python
def rate(forgiven):                       # upper bound if this surface stops killing runs
    return [r for r in runs if not (fails[r] - forgiven)]
for label, forgiven in [("as shipped", set()), ("+ surface A", A), ("+ A + B", A | B)]:
    print(label, f"{len(rate(forgiven))}/{len(runs)}")
```

Read it as an UPPER bound: forgiving a surface by DELETING its tests gives exactly this number, while
naming it in meta.md gives at most this, since the agent still has to implement it. The pony batch
priced as 0/4 as shipped, 1/4 (25%) forgiving composite PK, 1/4 adding the nullable-None surface at
no cost, and 2/4 (50%) adding the generator-over-query surface, which is over the HARD ceiling. That
bracket picked the cut by itself: take the first, take the free one, never take the third.

**4. Replay the stored patches before changing a single clause.** This is what `§ N` means by pricing
a requirement, and what `§ Z` means by verifying a discriminator. Run it for every stored run, against
the CANDIDATE suite:

```bash
cd worktrees/<repo> && git checkout $(cat ../../problems/<name>/BASE_COMMIT.txt) && git clean -fd
git apply ../../problems/<name>/agent-runs/<run>/solution-patch.patch   # --3way if it rejects
git apply ../../problems/<name>/test.patch                              # the CANDIDATE suite
./test.sh --output_path /tmp/replay.xml new
```

The replay answers the only two questions that matter when the rate has to move: how many stored runs
FLIP TO PASS if you drop a clause (that is the clause's price, and one clause has been worth three
passes), and how many still FAIL once you add a discriminator (that proves it forces the behavior
rather than coexisting with it). Record the bracket, not just the chosen number.

**4b. PROBE AGAINST THE NEWEST BUNDLE, NEVER A PREVIOUS ONE.** Paid for twice on pony: a test was
added after probing an older batch whose agents happened to handle that surface, and the fresh batch
made it the joint top blocker at 3/4. When a new batch lands, re-price every earlier decision against
it. Validating affordability against a stale batch is not validation.

**5. Write both tracking files from the aggregate,** per `### After Every Eval Run`: the per-run table
with failed test NAMES and the one-line approach note in `eval-results.md`, the bracketing numbers and
the chosen move in `feedback.md`.

#### Easiness red-team (pre-submit, MANDATORY)

Run BEFORE the empirical Nova/Orion runs — cheap signal that catches "too easy" without spending agent budget. **It runs in BOTH difficulty modes, unchanged**; only the verdict threshold moves (>40% HARD / >50% STANDARD). (For the overshoot remedy see `§ Difficulty Levers`; for the over-ceiling Nova-pass verdict see `§ Common Mistakes § Tier mismatch`.)

**Naive-agent benchmark:** write the obvious single-pass solution an agent would produce reading ONLY meta.md (no peeking at `solution.patch`), run `test.patch` against it. This is a coarse, cheap sanity signal, NOT a precise predictor of the 12-agent solve rate. For the band readings (>85% too easy / 70–85% calibrated / <40% tests mis-aligned with the architecture an agent naturally takes — fix the tests, not the trap) and the deterministic-vs-scattered failure diagnostic, see `Instructions/KNOWLEDGE.md § Difficulty Calibration Protocol` (canonical home).

**Red-team checklist — ANY ✓ => expand scope or add an orthogonal engineering-surface discriminator before submitting:**

- [ ] Could a single-file shim pass?
- [ ] Could a near-verbatim transcription of meta.md pass?
- [ ] Could a diligent 50-line stub pass more than half the tests?
- [ ] Are the tests all independent variants of ONE behavior (solved together by one helper)?
- [ ] Does the obvious architecture already satisfy every test?

Remedy is always expand scope (more files / interacting requirements / a second engineering surface), never tricky wording on a small problem. 0% after sufficient runs => redesign; never hint; never bypass solvability.

#### ★ FP-proofing the test suite (write the tests this way, do NOT wait for the FP gate)

An FP verdict means an agent PASSED your suite while violating a stated requirement. The defect is then in
the ENVIRONMENT (tests or description), never in the agent - so the fix is always "add the discriminator
and/or disambiguate the prose", never "argue the agent was lucky". Two rules produce most FP escapes, and
both are cheap to apply while writing tests.

**1. THE FIXED-POINT TRAP (the #1 silent FP source).** A test cannot detect a wrong transformation if its
INPUT is a fixed point of that transformation. Verified case: the description said fragments are percent
"decoded"; every escape test used a SINGLY-escaped fragment (`stra%C3%9Fe`). Decoding that twice gives the
same string, so a candidate that decoded twice passed all 168 tests while silently dropping broken anchors
from `dangling_anchors()` and from the CLI report. One doubly-escaped input (`foo%252Dbar`) discriminates
instantly.

For every "apply operation X" rule in your description, ask: **is doing X twice distinguishable from doing X
once, on at least one test input?** If not, add an input where it is. Verbs that carry this trap:
decode / unescape / normalize / trim / strip / collapse / lowercase / dedup / sort / flatten / resolve /
canonicalize / expand. The discriminating input is usually "the output of X applied once" fed back in
(double-escape, already-trimmed, already-normalized, already-sorted, already-deduped).

**2. AN AMBIGUITY THAT "COSTS NOTHING TODAY" IS AN FP WAITING TO HAPPEN.** If two readings of a rule produce
different behavior on ANY input, pick one in the DESCRIPTION even when no current test distinguishes them.
Verified case: whether a caller-supplied lookup ARGUMENT is decoded (as opposed to a parsed link fragment)
was left open for five review rounds on the reasoning "both readings pass, so it is harmless". It later
surfaced as an adjudicator judging the REFERENCE less spec-correct than a candidate, and the two readings
turned out to be mutually exclusive: decoding the argument re-created the double-decode bug, because the
dangling-anchor scan passes an already-decoded anchor back in. State WHERE and HOW MANY TIMES a
transformation happens, not just that it happens.

**3. PROVE EVERY DISCRIMINATOR AGAINST THE WRONG IMPLEMENTATION.** A test only closes an FP if it FAILS on
the defect. Implement the suspected-wrong version in the reference (a few lines, revert after), run the
suite, and confirm the intended tests fail and nothing else does. A clean signature is "exactly the N new
tests fail, the other M pass" - that proves the probe isolates the defect instead of merely coexisting with
it. Restore the reference and re-verify before generating patches.

**Pre-submit FP self-audit (run alongside the easiness red-team, before spending a batch):**

- [ ] Every transformation verb in the description has a test whose input is NOT a fixed point of it
- [ ] Every rule with two defensible readings is pinned in the description (where, how often, on what input)
- [ ] Every reporting API is asserted on a case where the underlying resolution FAILS, not only where it succeeds
  (silent omission from a report is the classic FP shape: the happy path still looks perfect)
- [ ] Each discriminator was proven by breaking the reference on purpose and watching it fail
- [ ] The reference is at least as spec-correct as any plausible candidate; if a judge could call a candidate
      "more correct than the reference", the description is under-specified, not the candidate over-engineered

#### Floor + similarity gate (pre-submit, MANDATORY)

The automated checks do NOT catch the two most recurring human-reviewer reverts -- pre-empt both:

- **Effective LOC.** Reviewers RE-COUNT effective LOC, excluding repetitive/boilerplate, multi-line-wrapped, and dead/unused lines -- the gauge can read raw >400 while effective is <400 -> reverted. Measure effective LOC yourself, clear 400 with comfortable margin (~430+ effective / ~480-520 raw across 3+ files), and DELETE all dead/repetitive code (it lowers effective LOC AND is its own reject).
- **Similarity.** A task too close to an existing approved problem is reverted as a duplicate even after the checks pass - judged at the FEATURE level, NOT the repo. Reusing a repo is ALLOWED (including one already under `../Aprroved/`, or an in-flight one under `problems/`); cross-check BOTH folders and confirm only a different FEATURE/subsystem (not in `RULES.md` "Features already used"), and write a "why this is not a duplicate" paragraph in `feedback.md` (closest 1-2 approved problems incl. same-repo siblings + the differentiator).

#### Final report (terminal output; REQUIRED in autonomous one-shot mode, optional-on-request in interactive)

Close the run with a concise report:

- Repo + BASE_COMMIT (40-char hash)
- Selected shape + tier + predicted Nova pass rate (against the shape band)
- Files modified vs created (counts + EFFECTIVE LOC, with margin over the 400 floor)
- Test counts (base / new)
- Validation matrix - the 4 cells, each PASS/FAIL:
  - base state: `test.sh base` PASS, `test.sh new` FAIL
  - solution state: `test.sh base` PASS, `test.sh new` PASS
- Path to `problems/<slug>/`
- Every assumption / deviation logged in `feedback.md`
- Next-step recommendation: submit / iterate / (only with explicit user approval) downgrade tier

---

## Mandatory Workflow Rules

### Tracking from Day One

Both files are created inside `problems/<repo>-<issue>/` alongside the deliverables — never elsewhere:

- `feedback.md` — high-level summary, iteration tracking, fix history
- `eval-results.md` — per-agent table (agent, evaluator, verdict, msg count, files, LOC, failed tests, failure reason)

### After Every Eval Run

1. Update `feedback.md` (high-level summary in attempt history)
2. Update `eval-results.md` (full per-agent table)

### After Approval (CONFIRMED human reviewer only)

1. Update `Instructions/lessons-learned.md`
2. Update `Instructions/KNOWLEDGE.md` → Agent Behavioral Profiles

---

## Confirmed Cross-Agent Blind Spots — Pre-Empt in meta.md

| Blind Spot                  | Approved sentence                                                                                                                                  |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rule-reference resolution   | "Resolve rule references through the grammar's rule map when checking …" (factorizer)                                                              |
| Sort order ambiguity        | "Order Literal values lexicographically, then CaseInsensitive values by ASCII lowercase, then CharRange values by start codepoint" (extended-skip) |
| Adjacent vs all-positions   | "working on adjacent positions only so author-supplied alternative ordering is preserved" (lightningcss)                                           |
| First/last-occurrence dedup | "deduplicated using ASCII case-insensitive comparison, keeping the first occurrence" (extended-skip)                                               |
| Iteration termination       | "iterates until no rewrites apply" / "iterate to a fixpoint"                                                                                       |
| Result list ordering        | "Results preserve the order rules appear in `rules`" (unused-rule-elim)                                                                            |
| Parallel optimized API      | "Parallel `find_unused_optimized_rules` operates on `&[OptimizedRule]` with the same semantics"                                                    |
| Falsy-on-invalid            | "Returns false for undefined names or empty input"                                                                                                 |
| Compound order preservation | "Compound-selector component order is preserved exactly: `.x:is(.a)` stays `.x:is(.a)`"                                                            |
| Pipeline placement          | "normalize grammar rule expressions (Expr) before they are converted to optimized expressions"                                                     |

---

## Difficulty Levers (in Order of Impact)

1. **Precision wording** — 52% of failures are MISSED_REQUIREMENT. "subjects" vs "commits", "unbounded" vs "non-aggregated", "map_top_down" vs "map_bottom_up"
2. **File count** — more files = more exploration = more messages and LOC
3. **Interacting requirements** — 10+ at Olympus Good, 15+ at Excellent
4. **Codebase-inferable requirement** (0–1 max — visible in code, not description)
5. **Near-miss tests** — agents score 19/21 = perfectly calibrated

If agents pass too easily → expand scope (more files, more requirements). Don't add tricky wording to small problem.

**Wrong Logic ≥25% signals subtle algorithmic trap (O-Algorithm shapes). Hardest problems sit at 0–10% pass rate.**

These levers are also how you come DOWN from an over-ceiling batch in either mode. STANDARD needs fewer of them, not weaker ones: reach for file count and interacting requirements first (they also protect the LOC and message floors), and keep precision wording exact — a vague sentence raises the pass rate and fails Test Fairness at the same time.

---

## ⚠️ UNIVERSAL ARTIFACT RULES (apply to EVERY problem, every language)

These are not repo-specific or tier-specific. Each one has cost a rejection or a wasted cycle. Work
through them on every submission.

### A. No assessment-facing language in shipped artifacts (BLOCKER)

`test.sh`, the test file, the solution and meta.md are read by solvers. Any sentence describing how the
grading system consumes the output is a confirmed leak and a Blocker wherever it appears. Write comments
that state the technical fact instead.

Bad: "A build failure produces no test events, which the platform reads as a missing suite."
Good: "The crate did not compile, so cargo produced no test events."

The words that leak are not only the obvious ones. Naming an AUTHORING ARTIFACT leaks just as hard,
because those names exist only in this workflow: `test.patch`, `solution.patch`, "the base repository",
"the base commit", "with the solution applied", "the hidden suite". A comment saying a suite is skipped
"so that this mode passes both on the base repository and with the solution applied" is a Blocker even
though it names no grader. Say what the mode covers instead: "the containment suite is not part of this
mode, which covers the crates' own tests."

Pre-submit sweep, must be empty. The second pattern is the one that has actually caught a Blocker:

    python ../scripts/leak_scan.py problems/<name>    # preferred: covers identifiers, exits 1 on a hit
    grep -rinE "platform|evaluator|grader|graded|hidden test|assessment|shipd|datacurve|olympus|quest|rollout|prestige" test.sh tests/ meta.md
    grep -rinE "test\.patch|solution\.patch|base repository|base commit|solution applied|hidden suite|submission|challenge" test.sh tests/ meta.md
    grep -rinE "platform|evaluator|grader|shipd|datacurve" src/

Better than a sweep: make the patch generator refuse. Assert none of those substrings appears in any
added (`+`) line, so a leak cannot reach a shipped artifact even if the sweep is forgotten.

### B. The test.sh harness contract

The harness is an artifact under review, not scaffolding. Four requirements, all language-agnostic:

1. **Never let one failing target truncate the run.** `cargo test` stops at the first failing binary;
   pytest and go test have equivalents. Pass `--no-fail-fast` (Rust), `--continue-on-collection-errors`
   (pytest), `-failfast=false` (Go). Without it a single failure erases every later target from the
   report and the whole suite reads as failed.
2. **Check every stage of the pipeline.** A `cmd | converter > out.xml` needs BOTH statuses. In bash,
   `PIPESTATUS` is rebuilt by every command including an assignment, so copy the whole array in one go
   with `STATUSES=("${PIPESTATUS[@]}")`. Reading index 0 on one line and index 1 on the next reads an
   unbound index, and under `set -u` the script dies silently mid-run.
3. **Validate the report before exiting success.** Presence of one testcase element is not enough; a
   converter can emit a partial document and then fail. Require the opening tag, the closing tag and at
   least one case.
4. **The build-failure fallback must carry the real diagnostic.** Redirect the build stderr to a file,
   and put its last 200 lines, XML escaped, into the failure body. A generic "did not build" string
   makes every compile error undiagnosable.

Verify the fallback by breaking the code on purpose, not by reading it:

    echo 'fn zz_broken() { let x: u32 = "no"; }' >> tests/NEW_TEST.rs
    ./test.sh --output_path /tmp/fb.xml new; echo "exit=$?"      # must be nonzero
    grep -c '<testcase' /tmp/fb.xml                              # must equal the test count
    grep -c 'mismatched types' /tmp/fb.xml                       # the real compiler error must be there
    git checkout tests/NEW_TEST.rs

Also verify the converter-failure path: put a stub converter earlier in PATH that writes one testcase
and exits 1, then confirm test.sh still exits nonzero and rewrites the report.

5. **Separate "did not run" from "ran and failed".** Under disk or memory pressure the scratch files a
   harness writes can come back empty or truncated, and every shape of that failure looks like a result
   if you let it. Three real ones, all from one machine running low on space: the recorded cases file
   came back empty and the report shipped with counts in the header and no `<testcase>` at all; the
   build log came back empty, so every test was marked failed with no diagnostic and a PASSING agent
   read as 0 of N; the log was truncated mid-build, so one crate silently vanished from the report.
   Guard all three:

   - After writing the report, compare the number of cases written against the number recorded. If they
     differ, write a self-contained report with one explicit failure. Do NOT rebuild it from the same
     scratch file that just failed.
   - If a target's log contains neither a test-result line nor a compiler error, the run did not finish.
     Report one harness error and exit nonzero rather than marking every test failed. A genuine compile
     failure DOES contain compiler errors, so it still reports as failures with diagnostics, which is
     what base-mode-without-the-source-change depends on.
   - Every failure body, harness errors included, carries the captured log tail. A generic summary with
     the diagnostic thrown away is a T8 finding.

   These matter more than they look: the middle one is a FALSE NEGATIVE. It turns a correct solution
   into a total failure, which reads as an unsolvable task, and the response to an unsolvable task is to
   weaken it. Two difficulty measurements in one session were taken against this noise before it was
   found.

### C. Test identity must match across producers

When a suite has two report producers (the normal converter and the hand-written fallback), the grading
join is on test IDENTITY, not counts. Generate one real report first, then make the fallback copy its
identity fields exactly, empty classname included. Then check that the name sets from the two producers
are identical, and that neither intersects the base-mode names. A 4-cell matrix cannot catch a mismatch
here, because both cells carry the right counts.

### D. The grading environment is Linux

Local Windows or macOS runs cannot see ABI-level differences. `std::time::Instant` is 8 bytes on Windows
and 16 on Linux, so any struct holding one is larger on Linux and a size assertion can pass locally and
fail when graded. Before adding a field to a public type, grep the repo for size assertions:

    grep -rn "size_of::<" src/ | grep -i assert

Run the full base suite on Linux for EVERY revision of the artifact, not once at the end. WSL or a
container is enough, since the question is ABI level. Prefer niche-optimised types such as
`Option<NonZeroU32>` for new optional numeric fields, and name the exact type in meta.md when tests
construct the struct literally.

### E. Patch generation hygiene

- Generate in binary mode. Text mode decodes with the locale codepage and mojibakes non-ASCII CONTEXT
  lines, which breaks `git apply` even when your own additions are pure ASCII.
- `git diff --cached` reads the INDEX. Stage everything and assert nothing is unstaged BEFORE diffing,
  or you will silently regenerate the previous patch:

      git add -A && test -z "$(git diff --name-only)" || echo "UNSTAGED - do not generate"

- Verify the patch CONTENT, not just that generation succeeded. Grep the patch for a distinctive token
  from the change you just made. A byte-identical sha after an edit means the edit is not in the patch.
- **Assert the test COUNT in the generator.** A scripted edit that goes wrong can truncate a test file
  instead of extending it, and nothing complains: the suite still compiles and still reports all green,
  just with fewer tests in it. One bad edit silently deleted three tests, one of which was the fix for
  an earlier false positive, and the only signal was the printed count going DOWN when an insert should
  leave it unchanged. Count the added `#[test]` (or `def test_`, `func Test`) lines and refuse to write
  the patch unless the number is what you expect. A green run proves nothing about tests that no longer
  exist.

### F. Flakiness has non-timing causes

The mandatory 3-5x rule catches clocks and RNG. It also has to catch nondeterministic LOOKUPS: two
objects registered under the same mid or key and fetched with a by-mid style accessor resolve through
hash iteration order and pick differently per run. Symptom: passes alone, fails in the full suite, or
flips run to run. Fix by addressing the object explicitly by id, never by retrying.

### G. Wire new state into every existing lifecycle hook

When the solution adds fields to an existing struct, find every reset, clear and reconfigure path that
already exists and integrate them: `reset_buffers`, `reset_ssrc`, `set_*`, teardown. A reviewer will
check that the public promise, for example "resets all relevant state", still holds. The same applies to
matching tables: a new codec or format must join the existing fuzzy-match arms, otherwise it only
negotiates on exact parameter equality and silently fails against a real peer.

Validate identity BEFORE any lookup that can mutate shared state. If the spec says a packet on an
unknown id is ignored, reject it at the top of the receive path, not after a resolver has already
been allowed to create or move a stream. A late check leaves the side effect behind.

### H. Resources allocated in an offer must be reconciled with the answer

Anything preallocated while building an offer, such as SSRCs, payload types or extension ids, must be
dropped if the answer did not accept the feature. Gate it on the negotiated set, never on the offer-time
value.

### I. Any test asserting a lifecycle or default policy needs that policy in meta.md

"What happens to buffered state when the config changes", "what a fresh config contains", "what happens
exactly at a boundary" are author choices. If a test pins one, meta.md must state it or the test is
unfair. This is the single most common fairness rejection.

### J. Machine hygiene while iterating

- Never run machine-wide process kills such as `taskkill /IM cargo.exe` or `pkill cargo`. Other sessions
  share the machine. Stop your own background tasks by task id.
- One validation run at a time, and give each run its own log file. Two runs appending to one log makes
  a killed run's debris look like real failures.
- A full debug build of a large Rust repo is about 10GB and will fill the disk. Use
  `CARGO_PROFILE_TEST_DEBUG=0` and `CARGO_PROFILE_DEV_DEBUG=0` for verification runs, and check free
  space before starting one.

### K. Never assert an exact discrete outcome downstream of a tolerated float

If a test compares a computed vector or scalar with a tolerance, it must not then feed that same value
into an assertion that has no tolerance. A fitting test compared a translation to `(0, -5.5, 0)` within
`1e-3`, applied the returned translation, and demanded the verdict be exactly `Inside`. An agent
returned `-5.4999986`, which the tolerance accepts, and the shape then sat `1.19e-6` outside the wall,
so the verdict flipped to `Crossing` and a correct implementation failed. The test granted slack in the
input and none in its consequence.

Assert the consequence with the same tolerance the input got. Here that meant keeping "clearance is
within `1e-4` of zero", which says the same thing (the shape is seated against the wall) and cannot
flip on a rounding bit.

The same trap appears whenever a computed transform seats a shape exactly against a boundary. Probe the
value before writing the assertion: a case that lands on `0.49999994` instead of `0.5`, or reports
`Crossing` in 3D where the identical 2D construction reports `Inside`, is a flake waiting for another
platform. Move the shape half a radius clear and assert something that is not on the knife edge.

### L. The type's own documentation is the narrower contract

Before feeding an input to a public type, read what that type documents about its own domain. "The
prompt says bounded convex shapes" was not enough to justify a `Cuboid` with a zero half-extent: the
crate says "All components should be positive", twice. A solver could reasonably reject that input, so
pinning verdicts for it was unfair and cost a Test Fairness FAIL.

The distinction is visible in the same crate. `Ball` documents "a radius of 0.0 is valid but represents
a degenerate ball", which makes the degenerate ball fair and repo-grounded; `Segment` restricts nothing,
so coincident endpoints are fine. Same test, three shapes, and only one of them was out of contract.

### M. The reference is not automatically the correct one

When a false-positive report says a passing agent got something wrong, reproduce it against the
REFERENCE before defending anything. A report about lower-dimensional shapes on an oriented boundary
turned out to be a real bug in the reference: it decided containment from contact depth, and a segment
lying flat along the boundary touches at zero depth however far past the edge it runs. Both passing
agents returned the correct verdict; only the reference was wrong.

That is the uncomfortable case, because a whole suite can grow around a faulty branch and no agent run
will ever reveal it: the verdicts the agents are graded against come from the same branch. Probing the
reported input directly is the only thing that finds it.

### N. Measure before removing a requirement, and expect to overshoot

Removing a requirement to raise the pass rate is a bigger lever than it looks, and it is bounded on both
sides: 0% rejects as unsolvable and above the ceiling rejects as too easy. Replay the stored agent
patches against the candidate suite rather than reasoning about which cut "feels" proportionate. One
requirement in a recent submission was worth THREE passes on its own: dropping it moved the rate from
2/10 to 5/10, and with one further fix to 6/10, both of which reject in HARD mode. That bracket reads
differently by mode: 5/10 sits exactly on the STANDARD ceiling with no headroom left, and 6/10
rejects in both. Keeping the requirement and fixing a single unfair assertion gave 3/10, which is
comfortable in either mode.

Record the bracketing numbers, not just the chosen one. They are what tells you a requirement's price
the next time the rate has to move.

### P. A shape's geometry is its INDEX buffer, not its vertex buffer

Any helper that derives a reference point, bound or centroid from a mesh or polyline must read the
corners the FACES refer to, not the raw vertex buffer. The two differ: a buffer can carry a point no
segment or triangle uses, and it changes the average without changing the geometry.

This shipped as a High finding twice in one review, 2D and 3D, from the same line of reasoning. An
interior point was taken as the mean of `polyline.vertices()`; appending one unreferenced far-away
corner dragged that mean outside the region, which reversed a face's outward normal, and a shape sitting
at the centre came back `Outside`. Every existing test used compact buffers where every vertex is
referenced, so nothing caught it.

Derive from the faces, and add a test that appends an unused corner to an otherwise valid boundary and
asserts the verdict is unchanged.

### S. Decide the tolerance policy at design time, or accept that near-boundary behaviour is out of contract

A task with idealised geometric or numeric semantics has a third state nobody writes down: the gray zone
just inside floating-point resolution. Four separate adjudications on one submission raised it, all
resolving as genuine passes, because candidates used a scaled-epsilon predicate while the reference
compared exactly. Both are defensible; the prompt named neither.

There are exactly two consistent positions, and the choice belongs in DESIGN.md, not in adjudication:

- **Leave it unspecified.** Then near-boundary behaviour is outside the contract, an implementation using
  a standard relative epsilon is conforming, and a probe engineered to sit inside that epsilon is an
  over-flag. This is usually the right choice, and it is the SAFE one: it costs nothing and forbids
  nothing.
- **Specify it.** Then say so in the description AND assert it, with discrete verdicts at margins near
  the stated bound. Specifying without testing creates a described-but-untested promise, which is a
  false-positive surface; testing without specifying is an unfair test.

What you must not do is drift into the middle by accident, which is what happens when a suite asserts
scalars at `1e-4` and never places a shape closer than `0.1` to a wall. That combination reads as "the
author did not consider it", and it invites a probe at `1e-14` that no test or sentence answers.

Note the interaction with difficulty: pinning exact predicates raises the bar, because a robust
geometric implementation normally carries a tolerance. If the task is already at the easy edge of the
band, specifying exactness can push a solvable task under. Decide with that in view.

### R. Build every fixture the way the description describes it

A test fixture that does not match the prose is a test mismatch even when the reference accepts it. A
boundary container was built with `Polyline::new(points, None)`, whose documented meaning is "connect
consecutive vertices" and therefore leaves the loop OPEN. The description said the boundary encloses a
region. A solver that reasonably required a closed loop returned unsupported and failed two tests, and
its report was right: the fixture contradicted both the prose and the visible constructor semantics.

The trap is that convenience constructors quietly differ. The same suite's other rings were built by a
helper that closes the loop with `(i + 1) % n`, so the majority of fixtures were correct and the two
built the short way were not. Read what the constructor you reached for actually does, and prefer one
shared helper per fixture kind over ad-hoc construction at the call site.

Prove the fix rather than assuming it: inject the stricter reading into the reference, here a check that
every referenced vertex has degree two, and confirm the suite still passes. If it does, the fixture no
longer discriminates against that reading.

### Q. "Shares no point" includes the contained shape swallowing the container

`Outside` means the two regions share nothing. A solid larger than the container, centred on it, shares
every point of the container, so it is `Crossing` even though neither boundary touches the other. An
implementation that reports `Crossing` only when the boundaries meet passes every ordinary protrusion
and tangency test and gets this one backwards.

Pair it with the opposite case in the same test when the feature has union semantics: a BOUNDARY drawn
around the container is `Outside`, because a contained polyline or mesh is the union of its parts and
every part lies outside. The contrast is what pins the distinction between a solid region and a union of
parts.

### O. Every test pinning an unsupported pairing asks the same questions

When a suite says a shape or pairing is unsupported, each such test should put the WHOLE query family to
it, not a subset. Tests written in different rounds drift: one asserted four queries, the next three,
the next two, and the missing query is a hole an implementation can sit in. This has been caught twice
in one submission. Pick the family once, then check the tests agree:

    for t in <unsupported-test-names>; do echo "$t: $(awk "/fn $t/,/^}/" FILE | grep -coE '<query>\(') ; done

### R. Run the target repo's own CI gates, not just its tests

The verification wrapper compiles and runs tests. It does not run the repository's formatter or
linter, so a patch that fails the repo's own blocking CI job ships green and is rejected later by a
human reviewer citing that job. Open `.github/workflows/` (or the equivalent) and run every gate that
blocks a merge, against the patched tree:

    cargo fmt --all -- --check          # rejects reordered or unsorted imports
    cargo clippy -- -D warnings         # run it exactly as the workflow does, same feature flags

For Rust the fmt gate bites most often on IMPORTS: inserting `use std::time::Duration;` above an
existing `use std::fmt;`, or appending an import after the sorted block, both produce a diff. Just run
`cargo fmt --all` before generating the patch.

Check the lint gate on the new TEST target too, even when CI does not (`--test <name> -- -D warnings`).
It is cheap and it catches dead clones and `len() >= 1` style findings a reviewer will notice. If the
base repo already fails the lint under `--all-targets`, say so rather than "fixing" unrelated files.

Equivalents: `ruff`/`black --check`/`mypy` (Python), `gofmt -l`/`go vet` (Go), `prettier --check`/
`eslint` (JS/TS).

### S. The harness must run offline, as a non-root UID

Evaluation runs the container with `--network none` under a UID that is not root. A harness that works
in an interactive `docker run` can still fail there, and the failure surfaces as the build fallback
firing on BASE mode, which looks like a broken repo rather than a permissions problem.

Do not hard-code root's tool paths in `test.sh`:

    # wrong - invisible until the evaluation UID runs it
    export PATH="/root/.cargo/bin:$PATH"
    # portable
    export PATH="/usr/local/bin:${CARGO_HOME:-${HOME:-}/.cargo}/bin:$PATH"

In the Dockerfile, put every tool on a path any UID can reach and make the caches writable:

    RUN cargo install <reporter> --version X.Y.Z --locked --root /usr/local \
        && cargo fetch --locked \
        && cargo build --locked <features> \
        && cargo test --locked --no-run <features> \
        && ln -sf "$(command -v cargo)" /usr/local/bin/cargo \
        && ln -sf "$(command -v rustc)" /usr/local/bin/rustc \
        && chmod a+rx "$HOME" \
        && chmod -R a+rwX /app "${CARGO_HOME:-$HOME/.cargo}" "${RUSTUP_HOME:-$HOME/.rustup}"
    ENV CARGO_NET_OFFLINE=true

Four things that each break the offline non-root run on their own:

1. The toolchain living under `$HOME` with `$HOME` at 0700, so another UID cannot traverse it.
2. A reporter installed into the root user's cargo bin instead of `/usr/local/bin`.
3. `target/` or the cargo home not writable, so cargo cannot take its package-cache lock.
4. Any dependency not fetched at build time. Pin versions, commit or verify the lockfile is tracked,
   pass `--locked` everywhere, and pass `--offline` in `test.sh` so the harness can never reach out.

Verify, do not assume:

    docker run --rm --network none --user 4242:4242 <image> ./test.sh --output_path /tmp/b.xml base
    docker run --rm --network none --user 4242:4242 <image> ./test.sh --output_path /tmp/n.xml new

Base must report zero failures and new must pass with the reference applied. A `build` testcase in
either report means the harness could not run, not that the code is wrong.


---

### T. The hidden suite must compile against ANY correct solution, not just yours

Two solver agents returned FAIL_TEST_BROKEN on a submission where every behavioural rule was met,
because the test patch was coupled to the reference implementation. In a statically typed language a
wrong guess is not a failed assertion, it is a build error that takes the whole suite down before a
single behaviour runs.

Two coupling classes, both fatal, both cheap to avoid:

1. **Invented internal names.** A test that calls a helper you introduced (`solver_amount`,
   `charged_amount`) forces every solution to choose that identifier. Assert through APIs that exist
   at the base commit, or through the small surface meta.md pins.
2. **Helpers added to SHARED test utilities.** A solution writing its own regression tests naturally
   adds `add_isolated` / `res_groups` to the same `tests/utils` file the test patch touches, and
   rustc reports duplicate definitions. Prefer defining helpers inside your own test module. When a
   shared file genuinely must gain a helper, give it the file's random marker suffix
   (`add_isolated_4adfcf`) so a collision is impossible.

Two mechanical gates, run both before submit:

    # 1. SYMBOL AUDIT - the only missing symbols may be the ones meta.md pins
    git checkout "$BASE" && git apply test.patch
    cargo test --no-run --features <test-feature> 2>&1 | grep -E "^error" | sort -u

    # 2. COLLISION SIM - inject solution-style helpers with the obvious names, then build
    git apply test.patch solution.patch
    # add add_<feature>/res_<feature> helpers to the shared utils with UNSUFFIXED names
    ./test.sh --output_path /tmp/c.xml new    # must still pass

### U. Pin every compile-time shape meta.md forces, including field types

The suite forces a shape the moment it constructs a value. `Within(amount, limit)` in prose does not
say tuple-vs-struct variant, and a `limit` passed as a typed `u32` in a helper silently rules out
`usize`, `u8` and newtypes. A fairness review will call that out as unfair, and it is: the solution
is behaviourally correct and cannot compile.

State the constructor form and the payload types in meta.md (`Isolated(amount)` and
`Within(amount, limit)`, the limit being a `u32`). Do not state a type the repository already
settles: every neighbouring variant carrying `ResourceAmount` is enough to determine the amount.

Sweep for shapes the tests force, then check each is either pinned or repo-determined:

    grep -oE "<NewType>::[A-Za-z]+\([^)]*\)" <test files> | sort -u

### V. Adding an enum variant can break persisted data

bincode and other positional encodings number variants by declaration order. Inserting a variant in
the middle renumbers every variant after it, so payloads written by the previous version decode as
the wrong thing. This is invisible to same-build round-trip tests, which is exactly what a new suite
tends to contain.

Before adding a variant, ask whether the repo persists it: a journal, a snapshot, an on-disk cache,
a cross-version RPC. If it does, append the new variants AFTER the existing ones and pin the legacy
positions with fixture bytes:

    let cases: [(&[u8], Enum); N] = [ (&[5, 0, 0, 0], Enum::LegacyLast), ... ];
    for (bytes, expected) in cases {
        assert_eq!(bincode::deserialize::<Enum>(bytes).unwrap(), expected);
        assert_eq!(bincode::serialize(&expected).unwrap(), bytes);
    }

Pin the LEGACY variants only. The new variants' own positions are an implementation choice, and a
fixture for them would fail a solution that ordered them differently while honouring the contract.
State the requirement behaviourally in meta.md ("a request stored by an earlier version has to keep
decoding"), never as "declare the variant last".

### W. A JUnit writer of your own is a component that needs its own tests

A hand-rolled reporter is read by solvers and by the grading pipeline, and its bugs look like
problem defects. Four failure modes have all been caught in review:

- **A catch-all failure message.** Emitting `assertion failed` throws away the captured panic. Parse
  libtest's `---- <test> stdout ----` blocks and put the real text in the `<failure>` body as CDATA,
  with the assertion line as the message attribute.
- **Names that differ between runs.** A build-failure fallback listing bare `fn` names cannot be
  matched against a real run's module-qualified ids, so every failure lands outside both the
  regression and new-test sets. Derive the module path from the file path and prefix it.
- **A run that dies mid-suite.** Treating "no test lines at all" as the only broken state hides a run
  that printed results and then aborted. Treat any nonzero exit without a `test result:` line as
  broken, and emit one synthetic `<pkg>_<mode>_incomplete` failure.
- **A report that was never written.** Without `set -e`, a failed `mkdir` or redirect still exits
  with the cargo status. Check `[ -s "$OUTPUT_PATH" ]` after writing and exit nonzero if it is empty.

Verify all four with a fake `cargo` on PATH that prints two `ok` lines and exits 101, and with
`--output_path /proc/nope/x.xml`.

### X. Feature-gate the new tests AND anything they add to shared files

Base mode has to compile at the base commit, where the new API does not exist. Gating the new test
module is not enough: a helper the patch adds to a shared `tests/utils` file is compiled in base mode
too, and one reference to the new variant there drops base from 406 cases to a build failure. Put the
same `#[cfg(feature = "...")]` on every shared-file addition, and re-run base mode after any test-side
change.

### Y. Exclude environment-sensitive upstream tests, with the reason written down

Upstream suites contain tests that assert against the host, not the code. Two classes have each cost
a failed run: host topology (`/sys` CPU lists compared with `available_parallelism()`, which diverges
under any container CPU quota) and socket-based integration tests with wall-clock timeouts, which
flip under build load. Neither relates to a resource-allocation or parser change.

Find them before the platform does: run base mode five times, and once under `taskset -c 0,1` and
`taskset -c 0` to imitate a CPU quota. Exclude what flips by name or module with `--skip`, and record
the reason in feedback.md. A good reporter (rule W) names the culprit on the first flip.

### Z. The description and the suite must map onto each other in both directions

Two independent defects hide in the gap, and reviews check for both:

- A sentence with no test is a false-positive channel: a solution can skip it and still pass.
- A test with no sentence is unfair: a correct solution fails on a rule it could not know.

Walk it as a table before submit, sentence by sentence and test by test. When a review flags an
ambiguity, decide which side is wrong rather than reflexively editing the prompt: if the tests encode
the behaviour you actually want (a spread limit that spreads rather than collapsing to one group),
tighten the sentence; if the prose is right, fix the tests. Say which you did and why.

Removing scope is a legitimate answer to "too hard". Cut a whole axis rather than shaving individual
rules, delete its tests and its sentences together, and re-run the mapping afterwards.

### AA. A failing test is not a build failure

The build-failure fallback exists for the case where the crate did not compile. It must never fire when
tests actually ran. The trap: report converters commonly MIRROR the test outcome in their own exit
code, so `cargo2junit` exits nonzero simply because a test failed. Gating the good path on the
converter's status therefore throws away every real result and replaces it with synthetic "could not be
built" entries, one per test. Agents then see neither honest results nor a usable diagnostic, and tests
that passed are reported as failed for a false reason.

Decide on the REPORT, not on the status. Let the statuses decide only the exit code:

    if report_is_complete; then
      if [ "$CARGO_STATUS" -ne 0 ] || [ "$JUNIT_STATUS" -ne 0 ]; then exit 1; fi
      exit 0
    fi
    # no usable report -> synthesise one carrying the build diagnostic

Verify BOTH directions every time the harness changes, because fixing one breaks the other if you gate
on the wrong thing:

    # a real test failure must survive
    <make one test assert false>; ./test.sh --output_path /tmp/f.xml new
    # expect: nonzero exit, full case count, exactly one failure, zero "could not be built"

    # a compile error must synthesise
    <append a type error to the test file>; ./test.sh --output_path /tmp/b.xml new
    # expect: nonzero exit, full case count, every case synthetic and carrying the compiler output

### AB. Check the base library actually supports the behaviour before implementing a finding

A review finding can describe behaviour the target repo deliberately does not support. Before writing
the fix, find the code that would have to change and read it. If the answer is a one-shot setter or an
explicit TODO, the finding is not actionable at the feature level and implementing it means changing
core semantics for every caller, which is the out-of-scope drive-by that gets patches rejected.

Worked example: a reviewer asked that an existing send stream drop FlexFEC when a later answer withdrew
it. `Media::set_remote_pts` returns early when the PT list is already populated and carries the comment
"TODO: We should verify the remote peer doesn't suddenly change the PT order or removes/adds PTs".
Remote PTs are frozen after the first negotiation for EVERY codec, so the trigger condition can never
occur. The fix was reverted and the finding answered with the file, the line and the TODO.

The tell that you are in this situation: you implement the fix, write the test, and the test fails on
your own reference. Trace the input to the condition before assuming the fix is wrong.

### AC. A fix you cannot reach from an integration test is still worth making, but say so

Some correct fixes are unreachable from `tests/`, because the type needed to set up the scenario is
`pub` inside a private module and never re-exported. Check before promising a test:

    grep -rn "pub use.*<Type>" src/ | head

If nothing comes back, an integration test cannot construct it. Keep the fix when it closes a real
asymmetry (for example the sender advertising a capability the receiver could never accept), and record
in feedback.md exactly why there is no test, naming the type and the missing re-export. Do not quietly
ship untested code, and do not delete a correct fix just because the harness cannot reach it.


### AD. If the feature contains a search, size one input past brute force

A review panel accepted a submission's tests and still called the run a false positive: the passing
solution enumerated every C(n,k) group subset, so it never returned on a worker with 32 free groups.
Every hidden test used five groups or fewer, where exhaustive search is instant, so the suite could
not tell an exponential implementation from a polynomial one.

Whenever the described behaviour is an optimum ("as few groups as possible, then smallest combined
capacity", shortest path, best packing, minimal diff), a correct-looking brute force is the most
likely wrong implementation, and small fixtures cannot see it. Add one spec-valid input whose search
space is astronomically large but whose answer is trivial:

- Size by the SEARCH SPACE, and size it far past what looks sufficient. Measured on real
  submissions: C(20,2) is instant, C(30,15) = 1.5e8 grinds through, and C(32,16) = 6e8 was survived
  in about 60 seconds by a candidate that then hung on a slightly larger worker. 6e8 is therefore
  NOT enough. Target 1e11 and up: C(40,20) = 1.4e11 costs the correct implementation nothing,
  because a polynomial method is O(n * count * limit) and does not care.
- Use TWO shapes, because the escapes are different. An equal-capacity layout defeats a prune on
  running total, which never fires when every candidate sums the same; an inexact target defeats a
  perfect-fit early-out, which never fires when no subset hits the target. One shape alone lets the
  other family through, and both families have been observed passing a suite that had only one.
- Make the answer an INEXACT fit. This is the part that is easy to get wrong, and it cost a second
  false positive on the same task after the first was fixed. A search that must hit a target usually
  carries an early-out for the perfect fit, and a scale case built from unit-sized items with a whole
  target is exactly the input that fires it: the first subset tried is already exact, so the
  exponential branch is never entered and the wrong implementation passes in milliseconds. Choose
  sizes that cannot sum to the target - 30 groups of two with a target of 29 units - so no subset is
  ever exact and the search has to enumerate. Confirm by writing the mutant WITH the early-out, not
  only the naive one.
- Keep the expected answer exact and derivable from the stated tie-breaks, so it stays a behaviour
  assertion, not a benchmark: 30 groups of two, ask for 28.5, expect groups 0..14.
- Never assert elapsed time. The signal is that a correct implementation returns at once while an
  exponential one never returns and the run dies on the harness timeout. Timing assertions are flaky
  and are banned; non-termination needs no clock.

Prove it discriminates the same way you prove any trap, by writing the wrong implementation:

    # replace the polynomial search with exhaustive enumeration, then
    timeout 240 cargo test ... -- <marker>
    # expect the scale test to sit at "has been running for over 60 seconds"; restore and re-run

The same reasoning covers recursion depth and quadratic-vs-linear string work: pick the one input
size where the wrong shape stops being merely slower and stops working.

### AE. A stateless per-request cost cannot model a stateful, order-dependent resource

A review returned a Blocker on a submission whose reference computed one cost per request shape and
reused it for every copy. The feature reserved whole groups, so successive allocations of the SAME
request consume different amounts: on group sizes `[4, 1, 1]` an isolated request for 2 takes the
4-group first (cost 4) and the two 1-groups next (cost 2); on `[2, 100]` the costs are 2 and 100.
One scalar cannot represent that sequence, and the consequences showed up in four separate places -
the placement solver under-scheduled, assignment accounting advertised capacity that was already
reserved, completion restored the wrong amount, and gap reservation exposed reserved capacity to
lower-priority work.

The trap is that it is not fixable by choosing a better scalar. Charge the smallest cost and free
capacity is overstated; charge the largest and completion overstates it instead; divide capacity by
the cost and the count is wrong in both directions. Correct accounting needs the IDENTITY of the
resource set each allocation took, and in a client/server design the deciding side often never
learns it - the worker picks groups locally and reports only that the task started.

Before promising any accounting rule for a feature that reserves whole units:

1. Write the cost sequence for two allocations of the same request on an UNEVEN layout. If the
   second cost differs from the first, a per-request scalar is already wrong.
2. Ask which component knows which set was taken. If the component doing the arithmetic does not,
   no formula there can be correct.
3. Check the two directions separately. Assignment and completion are different operations, and a
   scalar that is conservative for one is wrong for the other.

If the accounting cannot be made identity-aware, keep the feature worker-local: reserve, release and
select where the state lives, and do not promise a scheduler-side cost model at all. Difficulty then
has to come from a mechanism that is correct rather than from an extra surface that is not - a
harder selection rule, participation in an existing solver's own choice, or interaction with the
modes the repository already has. Never keep an accounting promise you cannot implement exactly
merely because it lowers the pass rate.

### AF. Invalidating a cache to force recomputation destroys what an earlier option asked for

A review returned a High on a submission whose new setting had to widen a column. The framework
caches computed dimensions, and a setting can declare that it dirties them. The reference declared
it, the cache was cleared, and the renderer recomputed the natural size - correct in isolation, but
it also erased a width a previously applied option had explicitly stored. `increase(20)` then the
new setting rendered at 10; the reverse order rendered at 20. A shipped public option had become
order-dependent, and the description promised the opposite.

The mistake is treating "I need a value recomputed" as "the old value is worthless". It is not:
the old value may be a floor a user asked for. Clearing is the blunt instrument the framework hands
you, so it is the one you reach for, and it silently loses information the framework never told you
was there.

The fix is almost always to merge instead of clear. Recompute the requirement your feature imposes,
then combine it with whatever is already stored - usually `max` for a minimum, `min` for a cap - at
the point where the value is finalized, not at the point where the setting is applied. In practice
that means moving the work out of the invalidation hook (which only knows WHICH entry is stale) and
into the estimation/finalization step (which has the records and the config, so it can compute the
real requirement). Gate the new branch on the feature actually being active, so every input that
does not use it keeps the original path and the baseline suite cannot move.

This also removes a diff: if the setting no longer needs to declare itself dirtying, the hook
override disappears and the patch shrinks to the merge itself.

Run this whenever a feature changes a cached or derived quantity:

1. List every other shipped option that writes the same cached quantity. For each, render BOTH
   orders and compare. Any difference is a finding unless the description states the ordering.
2. Test the two sides of the merge separately: one case where the stored value EXCEEDS your
   requirement (it must survive) and one where it is BELOW (yours must win). A single case sized
   at exactly the natural value proves neither - that is the vacuous test the reviewer will catch.
3. Confirm the merge is reachable where you put it. An invalidation hook that receives only a key
   cannot merge; if the API gives you no place to combine, that is a signal to move the logic, not
   a licence to clear.
4. Re-run the untouched baseline. If a merge that is supposed to be feature-gated moves any
   pre-existing test, the gate is wrong.

When you write the test for this, size the explicit value ABOVE the natural requirement on purpose.
The natural-sized value is the one that looks like it tests ordering and tests nothing.

One caution, learned by zeroing a batch. Fixing the reference is free; PINNING the fix in the suite
is not. Repairing this defect and then asserting the repaired behavior in both orders took a batch
from 1/10 to 0/10 - three agents each failed exactly one ordering case, and the sole passer died on
the assertion that had just been added. A requirement you introduce during a revision is one the
existing runs were never asked to satisfy, so replaying them UNDERSTATES the rate, while shipping
at a measured 0% is an auto-reject you cannot argue your way out of.

Split the behavior before you decide what to assert. Usually one half is already stated and already
tested and catches genuinely broken output (here: a width below the requirement, where the wrong
implementations emitted a border that did not match their own content), while the other half is the
new promise. Keep the reference correct on BOTH. Assert the established half wherever it bites, and
assert the new half in the direction the pool already handles. You resolve the finding - it is an
implementation defect, so fixing the implementation is what closes it - without turning a revision
into an unsolvable task.

And keep the description honest about exactly what you assert. If you drop the stricter ordering
test, drop the sentence that promised it too, or the next agent that passes is a false positive.

### AG. Two surfaces named in one sentence are two surfaces to test, on every discriminating case

A review returned a High for one missing test. The description ended "`Table` renders this way, and
`IterTable` does so over the rows it buffers", and separately promised that styling escapes never
supply the anchor character. The suite proved the escape rule thoroughly - but only through `Table`.
The single ANSI `IterTable` case used colour codes, whose bytes happen to contain no separator, so it
could not distinguish anything. A solver could parse escapes correctly for `Table` and use a raw
`find(sep)` in the buffered estimator, pass the whole suite, and still anchor on a dot inside an OSC
hyperlink target.

The reasoning that hid this is worth naming, because it is seductive: my reference routes both paths
through the same helper, so the two surfaces CANNOT disagree. True of the reference, irrelevant to
the suite. Tests constrain the solver's architecture, not yours. Whenever a solver could plausibly
implement a surface separately - and a second estimation path buffered behind a different entry point
is exactly that - the shared helper is your private choice, not a proven invariant.

The cheap discipline: build the cross-product deliberately. List the surfaces the description names,
list the edge cases that DISCRIMINATE (the ones where a naive implementation diverges), and confirm
each discriminating case is asserted on each surface. Most edge cases need only one surface; the
discriminating handful need all of them. Here that was one test, mirroring an existing `Table` case
through the `IterTable` helper, and its rendered output came out byte-identical - which is the point,
since the parity is the promise.

Watch for the input that looks like coverage and is not. Colour codes "test ANSI" only if the
assertion could fail when escapes are mishandled. An escape whose payload cannot contain the
separator makes the case decorative. When you write a "hostile input" test, verify the hostility is
load-bearing: change the implementation the wrong way on purpose and confirm THAT test goes red.

### AH. Measurement must mirror EVERY content transformation the renderer applies

A review returned a Medium: my sizing pass honoured horizontal trimming but not vertical trimming.
The renderer drops leading and trailing whitespace-only lines when vertical trim is on; my width
calculation still merged them, so a cell of ten spaces followed by "1 2" produced a 13-wide column
to display three characters. The contract said "a trimmed cell anchors on its trimmed text" and the
implementation honoured only half of "trimmed".

This is the general shape: a feature that MEASURES content and a renderer that TRANSFORMS content
must agree on what the content is. Every transformation the renderer applies before drawing - trim
(both axes), wrapping, truncation, escape stripping, case folding, tab expansion - is a
transformation the measurement has to apply too, or the two disagree and the frame does not match
the text. Enumerate the renderer's transformations explicitly and tick them off against your
measurement path; do not assume the one you thought of is the only one.

Two traps worth naming:

1. The obvious test input does not exercise it. An existing case already covered "vertical trim with
   blank lines" using EMPTY lines - and an empty line contributes zero width, so it could never have
   caught this. The bug needs WHITESPACE-ONLY lines, which are blank to the trimmer but wide to the
   measurer. When a transformation keys on a predicate (`trim().is_empty()`), build the input that
   sits between the predicate and the naive reading of it.
2. Check whether the sibling config can even reach the setting before "fixing" it everywhere. Here
   the compact/buffered path takes a config with no formatting field at all, so its estimator had
   nothing to mirror - confirmed by watching the option fail to type-check against that table type.
   Fixing it there would have been noise.

While verifying, expect to meet pre-existing repo bugs in the same neighbourhood, and leave them
alone. An all-whitespace cell with vertical trim panics with plain left alignment on the base commit,
no feature involved. That is not yours to fix and must not become a test case; just make sure your
own arithmetic saturates rather than adding a second underflow next to theirs.

### AI. Check the history before acting on an advisory suggestion

Advisory coverage suggestions are generated per round and do not know what earlier rounds decided.
Twice now a suggestion has asked me to add a test that a PREVIOUS fairness review had explicitly
removed as unfair - once round 41 added it on a suggestion, round 42 struck it down, and a later
round suggested it again. Adding it back would have re-introduced a known reject and, worse, tempted
the unstated architectural change that made it pass the first time.

So before acting on any advisory item, grep your own feedback log for the API name and the feature
class. If a prior round removed it, the answer is a written decline citing the round and the reason,
not a second attempt. Keep that reasoning in the log so the round after next does not re-litigate it.

The second reflex: ask whether the suggestion is already covered by something STRONGER. "Add a
doctest proving the API is exported under no_std" is answered better by a build stage that fails the
run, plus behavioral tests that exercise both usage forms - a doctest only proves it compiles. And
check the convention before adding documentation examples: if no sibling constructor in the same
file carries a runnable example, adding one to yours is the inconsistency, not the improvement.

Declining is a legitimate outcome for an ADVISORY item, but only with evidence: the round number, the
file and line of the convention, or the harness stage that already covers it. "Not needed" is not a
decline, it is a shrug.

### AJ. A stated-but-unforced clause is a false-positive hole - test it or stop stating it

The description is the contract, so every clause in it is a requirement an agent must meet. If no
assertion FORCES a clause, an implementation that skips it passes anyway, and that pass is a false
positive - the agent was graded as solving a task it did not solve. Reviewers hunt the opposite
direction (a test with no sentence behind it, which is unfair), so this one is easy to leave open.
Both directions have to hold.

Audit it mechanically, not from memory: enumerate the test names out of the GENERATED file, then walk
the description clause by clause and name which tests force each one. Writing the mapping into the
log is what makes the gap visible - the clause with an empty cell is the hole.

Coverage is not the same as forcing. A clause can have three tests that all pass against an
implementation that ignores it. Mine had "a trimmed cell anchors on its trimmed text" with several
trim tests, but each used inputs where the missing behavior changed nothing (empty lines contribute
zero width either way), so the sole passing agent ignored half the clause and passed all of them.
The check is not "is there a test named after this?" but "would this test FAIL if the behavior were
absent?" - and the cheap way to know is to break it on purpose.

When you find a hole there are exactly two honest closes:

1. **Add an assertion that forces it.** First choice. Verify it discriminates, then replay the batch.
2. **Narrow the sentence to what the suite forces.** Correct when (1) would drive the pass rate to
   zero. Scope the prose to the tested behavior and keep the reference implementing the full thing -
   the reference being a SUPERSET of the contract is fine; a contract the suite cannot enforce is not.

What is never acceptable is leaving the sentence broad and the suite silent. Before narrowing,
measure which configuration actually discriminates - mine turned out to be one strategy out of four,
since the other three were already covered by an overlapping mechanism - so the scoped-out corner is
as small as the evidence allows rather than a vague retreat.

## Platform Check Pipeline — order, economics, and the re-run rules

> **Driving the pipeline is now a SEPARATE skill: `olympus-pipeline` (`/olympus-pipeline`).** Once a
> bundle exists, hand off to it - it carries the runner scripts (`scripts/pipeline/`), the state-first
> triggering rule, the gates and the fix loops. Everything below stays here as the reference for WHY
> the order and the bars are what they are; the pipeline skill is the operational runbook.

Source: a top-ranked author's own account of ~200 submissions. This section is about the PLATFORM
side of the loop, which is where most tokens and most rejections actually go. The design doctrine
above gets you a good artifact; this gets it through the pipeline without burning a batch per lesson.

### Driving the pipeline from the terminal (`@shipd-ai/olympus-cli`)

Published by the platform's own team (`npm i -g @shipd-ai/olympus-cli`, binary `olympus`,
credentials at `~/.shipd/olympus/credentials.json`, `auth login` opens a browser). Every rule in
this section has an exact command, and every read command takes `--json`, so the disciplined loop is
scriptable instead of clicked.

| Need | Command |
| --- | --- |
| One check at a time, in failure-rate order | `olympus checks run <id> <checkKey>` then `olympus checks wait <id>` |
| The whole production set (only when you mean it) | `olympus checks run-all <id>` |
| Prechecks | `olympus checks run-prechecks <id>` - **broken server-side as of 2026-09-12 (repeatable 500); run prechecks from the web UI** |
| A check's artifact | `olympus checks artifact <id> <checkKey> <artifactKey>` |
| Ten Novas, nothing else | `olympus runs run <id> --solver nova --evaluator nova --count 10` |
| Preset mixes | `olympus runs presets <id>`, then `--preset quick` or `--preset full` |
| Wait on a batch | `olympus runs wait <id> --interval 30 --timeout 120` |
| Pull a run's artifacts for analysis | `olympus runs artifact <id> <run> evaluation\|trajectory\|testLog\|solutionPatch\|workspaceDiff` |
| The whole bundle locally | `olympus problems download <id>` then `make clone && make build-image` |
| Push a revision | `olympus problems edit <id> --description-file meta.md --test-patch test.patch --solution-patch solution.patch --dockerfile Dockerfile` |
| Version + submit | `olympus problems version create <id>`, `olympus problems version lock <id>`, `olympus problems submit <id>` |
| Corpus analytics | `olympus problems dump --json` (export many challenges at once) |

**Check keys, in the order this section tells you to run them:** `verifyBuild`, `verifyTests`,
`verifySolution`, `taskQuality`, `solutionQuality`, `descriptionQuality`, `crossRunAnalysis`.
`crossRunAnalysis` is the Holistic AI Review, the cross-run analysis to run at the first rollout
iteration and most iterations after.

**THE DESCRIPTION FIELD HOLDS THE DESCRIPTION ONLY.** Never push `meta.md` raw with
`--description-file`: that uploads the file wholesale, and local meta.md carries YAML frontmatter
(Title / Repository / Language / Issue / Commit) plus the `# Action-verb ...` heading. Those belong
to SEPARATE platform fields, and pushing them puts authoring metadata inside the problem statement
the solver reads. No frontmatter fences, no heading, no Repository / Language / Category / Issue /
Commit / Difficulty / Tier / Shape / Author lines - just the prose, starting at the first real
sentence. Push with `python ../scripts/pipeline/push_description.py <id> <meta.md>`, which strips the
frontmatter and heading, REFUSES when anything metadata-shaped survives, and verifies by reading the
version back.

**Flag names the README gets WRONG.** The published README says `--test-patch-file`,
`--solution-patch-file` and `--dockerfile-file`; the binary actually takes **`--test-patch`**,
**`--solution-patch`** and **`--dockerfile`** (each reads a FILE despite the name). Only
`--description-file`, `--solution-approach-file` and `--hint-file` carry the `-file` suffix. A wrong
flag is not an error - `problems edit` reports "No fields to update" and changes nothing, so ALWAYS
verify a push by re-downloading and comparing hashes:

```bash
olympus problems download <id> --out /tmp/dl && md5sum /tmp/dl/test.patch test.patch
```

**The platform can silently be a revision behind.** Verified case: local was at R118 while the
platform still held R117's suite (one test swapped), and every readiness row said only "stale". Diff
the DOWNLOADED artifacts against local before running a single check, or you re-validate the wrong
bundle. `task.md` is the description WITHOUT the `# Title` heading, which lives in the Title field,
so ignore that one line when comparing.

**Token control:** `--use-general-tokens` charges general tokens instead of revision tokens on both
`checks run*` and `runs run`. Decide deliberately which bucket a re-run comes out of.

**Agent identities, straight from the CLI's own mapping.** Useful for predicting failure modes and
for any local solvability simulation - imitate the RIGHT harness:

| Name | Harness |
| --- | --- |
| Nova | `codex_cli` running `openai/gpt-5.6-luna` (verified 2026-10-08 from `aggStats.byModel`; was listed as `gemini_cli`) |
| Orion | `codex_cli` |
| Vega | `claude_code` |
| Castor | `taiga` |

**Feeding the batch analyzer.** `olympus runs artifact` writes the same artifact set the zip
download contains, so the batch diagnosis runs straight off it:

```bash
python ../scripts/analyze_batch.py <batch-dir> --surfaces surfaces.json
```

It prints per-run verdicts and fairness flags, SURFACE kill counts with the universal miss marked,
and the cumulative cut pricing with anything over the ceiling called out. One caveat it reports for
you: a bundle often ships the EVALUATION trajectory rather than the solve, in which case the
long-horizon message count is not in the bundle at all and has to come from `runs view --json` or
the platform run view. Do not read a 4-step evaluation trajectory as a 4-message solve.

### Field notes from driving a real submission through the pipeline (2026-09-12)

Everything below was measured on one Olympus submission, not inferred. Read it before the first
`checks run` of any submission.

**1. Diff the DOWNLOADED artifacts against local BEFORE spending a single check.** A readiness row
that says only "stale" can be hiding a VERSION GAP: the platform held a whole revision earlier than
local (one test swapped), and nothing in the UI said so. `olympus problems download <id> --out /tmp/dl`
then compare md5 per file. `task.md` is the description WITHOUT the `# Title` heading, so ignore that
one line.

**2. NEVER RUN A CHECK WITHOUT READING ITS STATE FIRST. HARD RULE.** Before every single
`checks run`, read that check's `status` and `stale` from `checks view --json`:

- `status` is `running` or `pending` -> it is ALREADY GOING. Triggering again double-spends. Wait.
- `stale: false` and `completed` -> it is FRESH. There is nothing to re-run. Skip it.
- `stale: true` and `completed` -> this is the only case that earns a trigger.

Build the re-run list from that read, never from habit or from a remembered plan. A fresh passing
check re-run is pure waste, and a second trigger on a running check is worse. The trigger helper
must therefore be state-first:

```sh
status() { olympus checks view $C --json | python -c "
import sys,json
v=(((json.load(sys.stdin).get('dynamicChecks') or {}).get('$1')) or {})
print(v.get('status'), v.get('stale'))"; }
# skip when running/pending, skip when completed+stale=False, trigger only otherwise
```

This pairs with note 3: a trigger whose CLI output looks like a failure may still have landed, so
read the state after triggering as well as before.

**Staleness is per-input, not global - measured.** A `--solution-patch`-only push left
`verifyFairness` at `stale: false` (it depends on the tests and the description, not the solution),
while staling solutionQuality, descriptionQuality, taskQuality and all three mechanical checks. A
`--test-patch` push stales fairness too. So after any push, RE-READ the state and re-run only what
actually went stale - assuming "a push stales everything" costs a full fairness round for nothing.

**3. A trigger the CLI reports as FAILED may still have landed.** `checks run` printed a
ConvexError/ETIMEDOUT and the check was `running` seconds later. ALWAYS confirm state before
retrying or concluding nothing was spent - and never claim "nothing was spent" without checking.

**4. The three quality checks hide their real verdict below the headline.** `verdict: PASS` is not
the bar:
  - `verifyFairness` (the UI's **Test Quality**) - `coverageSuggestions` must be EMPTY, every
    `requirements[].covered` must be `yes`, `unfairTestCount: 0`, no test carrying `concerns`.
  - `solutionQuality` - `code_quality.score` 3 AND `solution_comprehensiveness.score` 3 AND
    `issues: []`. A PASS carried a score of 2 plus a medium issue.
  - `taskQuality` - `fail_count: 0` AND `uncertain_count: 0`.

**5a. `solutionQuality` IS NOT DETERMINISTIC EITHER.** Measured: a run found a HIGH comprehensiveness
issue on a solution patch that was BYTE-IDENTICAL (same md5) to one an earlier run had scored 3/3
with zero issues. A 3/3 is a snapshot, not a property. Budget for new findings on every re-run,
re-read the issue list after each one, and never treat "it already passed" as evidence about the
current run.

**5. The fairness checker RE-DERIVES its requirement list every run, and the granularity moves.**
Measured across three runs of the same artifact family: 23 requirements, then 24, then 33. A gap can
appear on a re-run with NO artifact change, because the earlier run never enumerated that
requirement. Consequence: "fully green" is not a state you reach once - re-check it after every
re-run, and expect a newly-surfaced gap to be priced on its own merits rather than treated as a
regression you caused.

**6. FAIRNESS MUST BE GREENED OUT. NO EXCUSES.** `verifyFairness` / Test Quality reaching zero
coverage suggestions and zero non-`yes` requirements is NOT negotiable, and "closing it would make
the task unsolvable" is NOT an exemption. When required coverage collides with solvability, the fix
is to **MAKE THE TASK EASIER IN A VALID WAY - REMOVE A FEATURE**: drop a promised behaviour from the
description AND its implementation from the solution AND its tests, coherently, so nothing is
promised-but-unenforced and nothing is implemented-but-undescribed. Then re-price by replay and
confirm a passer survives.

**YOU CANNOT REMOVE TESTS ALONE TO FIX SOLVABILITY EITHER - it is invalid, not a lighter option.**
A deleted test leaves its requirement promised in the description and unenforced, which is
missed coverage now and a false positive later, when the panel finds the agent that passed while
violating it. 0% does not license a deletion; it licenses a smaller contract, taken as a whole
FEATURE: promise out of the prose, then that feature's tests, then its implementation.

**DO NOT close a coverage gap by deleting the test that exposes it.** A deleted test leaves the
requirement promised and unenforced, which is exactly what produces missed coverage and false
positives downstream - the FP check then finds an agent that passed while violating the contract.
Removing a FEATURE (prose + code + tests together) is legitimate; removing an ASSERTION alone is not.

**A 0% BATCH IS FIXED THE SAME WAY: REMOVE HARD FEATURES, NOT TESTS.** When a batch comes back
unsolvable, the task gets EASIER by losing a hard FEATURE. Deleting tests to raise the rate is what
produces missed coverage and false positives - the promise survives in the description with nothing
enforcing it, and the FP check later finds an agent that passed while violating it.

**Remove a feature in THIS order, and never skip a step:**

1. **The DESCRIPTION first.** Take the promise out of the prose. The description is the contract, so
   while the sentence stands the requirement exists and must be covered.
2. **The TESTS second, and the removal must be MINIMAL AND STRICTLY SCOPED TO THAT FEATURE.** Now
   that nothing promises the behaviour, its own tests cover nothing, so they come out without leaving
   a gap. (If the prose never promised it, step 1 is already satisfied - verify that by re-reading the
   sentence, do not assume it.)

   **Remove ONLY tests of the removed feature. Never take out a test of a DIFFERENT feature because
   it happens to be what a near-passing run trips over.** That is the rate-chasing deletion the whole
   rule exists to forbid: the other feature is still promised in the description, so deleting its
   test leaves missed coverage and an open false-positive - an implementation that gets that feature
   wrong now passes. Before deleting any test, name the feature it belongs to and confirm it is the
   feature being removed; if it is not, put it back and remove the next-hardest FEATURE instead.

   Verified mistake, caught by this rule: while removing the query-source feature I also deleted
   `test_repeated_execution_with_new_parameter_value`, which belongs to the outer-variable feature
   (still described, still shipped). It was deleted because it was the last thing blocking a run, not
   because its feature was gone. Restored.
3. **The SOLUTION last.** Take the implementation out too, so the shipped reference holds no
   behaviour that is neither described nor tested. Untested machinery in the reference is where a
   solution-quality finding and a false positive both come from.

Doing it in any other order leaves a window where the artifacts disagree: tests without a promise
(the reviewer reads it as an undocumented requirement), or a promise without tests (missed coverage).

Then RE-PRICE by replay and confirm a passer survives. If none does, remove the next-hardest feature
and price again.

Never: keep the advisory, delete an assertion on its own, or ship a promise no test enforces.

**7. Price every coverage suggestion by REPLAY before you accept or reject it.** Two suggestions
from the same check, same submission, opposite verdicts:
  - "assert no SQL runs for an object-mode rejection" -> added, **10 of 10 stored agents passed it**,
    rate unchanged. Free coverage; take it.
  - "add composite primary-key rejection in generator, object and bulk modes" -> added, it KILLED
    the sole passer. Splitting the test showed why: the near-passers reject PK components in OBJECT
    mode but not in generator or bulk mode, so no subset saves them, and none of the four runs that
    do handle it is otherwise clean. Taking it means 0/10 = unsolvable = hard reject.
  The lesson is not "advisories are optional" - it is that a suggestion's PRICE is measurable in
  minutes with a replay harness, and solvability is the one constraint that cannot be traded.

**8. Fix a `solutionQuality` finding in the SOLUTION ONLY.** A test or description edit to dodge a
solution finding stales the test-side checks you already paid for. Solution-only pushes keep them.

**9. Mutation-prove a solution fix; do NOT `git stash` the source file.** On a single-file reference,
stashing reverts the ENTIRE solution and every test errors, which proves nothing. Disable only your
new call sites and confirm the probe fails with the exact symptom the finding described.

**10. Probes are never shipped.** FP probes, mutation probes and split-test diagnostics live in the
scratchpad, get copied into the tree to run, and are deleted before any patch is generated. The
submission is exactly five files.

**11. Rollout presets are not the cheap path.** `--preset full` is 6 Nova + 2 Orion + **2 Vega
solvers**. A custom Nova-only batch is what the economics call for, and it is also apples-to-apples
with a local replay prediction.

**12. Read the platform's own criteria rather than trusting any band in these docs.** `runs view`
prints them: pass rate <=50%, solvable >=1, long-horizon median >=2 files / >=20 messages / >=200
LOC, cheat rate <20%.

**13. An exported `trajectory` is often the EVALUATION trajectory, not the solve** - 4 steps of
system/user/user/agent. Never read its step count as a solver message count; get that from
`runs view --json` or the run view.

**14. Auto Review reads rollout data, so it reports `stale` until a fresh batch exists, and a stale
Auto Review's findings describe the OLD bundle.** Check its `createdAt` against your last push
before acting on a single finding. One full round of "fixes" was nearly spent on findings that a
push had already addressed.

### Iteration budget — three separate counters, not one

The "3-5 rounds" figure elsewhere in this skill counts ROLLOUT rounds only. A real submission runs
far more than that in total, and the counters must not be confused, because only one of them is
expensive:

| Counter | Expected | Cost |
| --- | --- | --- |
| Platform quality-check iterations | **30+** | cheap; this is where the time goes and it is normal |
| Rollout batches (agent runs) | **4-5** | expensive; this is the one to minimize |
| FP check + Auto Review iterations | **1-2** | cheap, and re-running Auto Review is deliberate (below) |

Forty to fifty total iterations on a submission is NORMAL, not a sign of a weak design. What signals
a weak design is needing many ROLLOUT batches. Spend freely on checks, stingily on agents.

### Run the checks ONE AT A TIME, in THIS order (user-mandated, 2026-09-12)

Never fire the whole check suite at once. Each check's result feeds the next, so a batch run wastes
tokens re-reporting downstream consequences of the first failure.

**THE ORDER. RESPECT IT. NO BREAKING IT.** No reordering, no skipping ahead, no batching, no
`checks run-all`. A check does not start until everything before it is GREEN; while an earlier one
runs you WAIT rather than starting a later one. After ANY artifact change, go back to the top of the
order and re-run whatever that push staled, in this same sequence. The only thing that skips a check
is FRESHNESS read from state, never a judgement that it "should still be fine".


1. **taskQuality**
2. **solutionQuality**
3. **descriptionQuality**
4. **verifyFlakiness** (and verifyFairness alongside it)
5. **verifyTests**
6. **verifySolution**
7. **prechecks**
8. **Scope Gate** - the LAST gate before rollouts, never earlier
9. **rollouts** (10 Nova), then the FP check
10. **autoReview**, 2-3 times, fix the union

**The pass bar on two of these is higher than "PASS".**

- **Fix a solutionQuality finding by changing the SOLUTION ONLY.** Never reach for a test or
  description edit to make the finding go away: those stale a wider set of checks and you pay for
  the earlier ones twice. A solution-only push keeps the test-side results that already passed.
- **Mutation-prove every solutionQuality fix before pushing.** Write a scratch probe (NEVER shipped -
  the submission is exactly five files) that reproduces the reviewer's scenario, confirm it passes
  with the fix, then disable ONLY your new call sites and confirm it fails with the exact symptom
  the finding described. Do not `git stash` the source file to test this: on a single-file reference
  that reverts the WHOLE solution and every test errors, which proves nothing.
- **TEST QUALITY (`verifyFairness`) must be FULLY covered with ZERO advisories.** Not "PASS with suggestions" - every
  criterion green, no light bulb, no missing description coverage, no advisory partial. Keep adding
  and fixing tests until it greens out. Read the machine output, not the headline: the verdict line
  can say PASS while `evaluation.criteria` still carries an uncertain or an advisory. The bar is
  `fail_count: 0` AND `uncertain_count: 0` across every criterion.

  **Naming: TEST QUALITY IS `verifyFairness`.** Confirmed 2026-09-12. The UI's Test Quality panel
  is the CLI's **`verifyFairness`** - it is the check that carries the coverage bulbs, and its JSON
  output is where they live:

  - `coverageSuggestions` - **the bulbs. The bar is an EMPTY list.** Each entry names an `area`, a
    `gapKind` (e.g. `untested`), the `requirement` it traces to, whether it would be
    `Prompt-stated` if added, and a concrete `suggestion`.
  - `requirements` - every description claim with `covered: yes|partial|no` and the tests covering
    it. **The bar is zero entries that are not `yes`.**
  - `tests` - every hidden test with a `fairness` label (`Prompt-stated` / `Repo-discoverable` /
    `Standard external semantics`), a `concerns` list, and a **`qualityCheck` note**. **The bar is
    zero concerns, `unfairTestCount: 0`, AND no qualityCheck note that reads as criticism.**
  - **The quality notes are part of the bar, not commentary.** Any note about overfitting, coupling
    to the reference implementation, brittleness, a weak or tautological assertion, pinned
    error-message text, hidden setup, ordering/timing dependence, redundancy, or a wrong
    implementation that "could still pass" must be FIXED by strengthening that test - never by
    deleting it, and never waived. Read them all verbatim
    (`python ../scripts/pipeline/state.py <id> --notes`), then re-price by replay, since a strengthened
    assertion can cost a passer exactly like a new test can. The `overall` prose is informational:
    it enumerates what it CLEARED and is full of negations, so never keyword-scan it.

  A PASS verdict here can still carry a `partial` requirement and a coverage suggestion, which is
  exactly the advisory that has to be closed. `taskQuality` ("Task Quality") is a DIFFERENT check -
  8 criteria, gate on `fail_count: 0` and `uncertain_count: 0`.

  **Closing a bulb is often free.** A suggestion that asks for instrumentation of an ALREADY-STATED
  requirement (e.g. "assert no SQL at all runs for an object-mode rejection, the generator and bulk
  paths already do") usually costs nothing in pass rate, because agents that got the requirement
  right already satisfy it. Measure before worrying: add the test, replay every stored agent patch
  against it, and check the rate. Verified case: a new object-mode no-SQL test was passed by ALL TEN
  stored runs, so coverage went from 23 requirements with one partial to 24 fully covered with the
  rate unchanged at 1/10.
- **solutionQuality must be 3/3 on EVERY criterion with no minors.** Check
  `evaluation.code_quality.score`, `evaluation.solution_comprehensiveness.score` and
  `evaluation.issues` - the bar is 3, 3, and an EMPTY issues list. A PASS carrying a minor issue is
  not done.

```bash
olympus checks view <id> --json   # then read evaluation.criteria / .code_quality.score / .issues
```

**Why the mechanical checks go LAST, not first.** The three AI quality checks are the ones that force
artifact edits, and EVERY artifact edit stales verifyTests, verifySolution and verifyFlakiness. Run
them early and you pay for them twice. Run them last, once the artifacts are final, and each one is
bought once.

**Validate the mechanical three LOCALLY first, so the platform run is a formality.** verifyTests,
verifySolution and verifyFlakiness all check things you can prove on your own machine before
spending a token: base passes and new fails on the clean tree, both pass with the solution, the
reverse apply order too, and the suite is deterministic across repeated runs (`for i in 1 2 3` on
both modes). Reaching the platform check with those already proven means it confirms rather than
discovers.

**Verify Solution:** confirm the f2p and p2p sets are correct AND displaying correctly. Preserve the
test-outcome output; having it is what satisfies the T8 line of the rubric, and throwing the
diagnostic away is itself a T8 finding.

**Test Quality:** clear EVERY coverage gap it reports. The target outcome is fully green: no light
bulb, no missing description coverage, and fair. Its false-positive rate is ~1 in 100-200
submissions, so assume the finding is real and fix it rather than contesting.

**Solution Quality:** get 3/3 on both criteria before moving on. Treat its suggestions as always
true, and do not contest.

**Description Quality:** fix any comment that is reasonable. Its findings are what turn into
environment blockers and Test Fairness blockers during rollouts, so a mark-resolved here is paid for
later. Mark resolved only when the comment is genuinely wrong.

Test Quality plus Solution Quality will consume most of the total authoring time. There is no
shortcut; iterate until both are green.

### Prechecks and the two gates you cannot argue with

- **Prechecks:** fix everything that appears, with one exception - MEDIUM and LOW suggestions under
  "description only contains necessary information" may be left. Verify each warning before fixing
  or dismissing it.
- **Similarity / plagiarism:** every similar problem found should sit at **<= 0.6**. Above 0.6 is
  proceed-at-your-own-risk. **Above 0.8, start over** - do not try to differentiate an 0.8 match.
- **Scope Gate:** a Scope Gate failure is TERMINAL. Do not iterate, do not contest, do not rescope.
  Abandon the pick and find another repo and task. This matches the exclusivity rule in
  `CLAUDE.md § HARD RULE - Exclusivity`; the published diff is the disqualifier.

### Content leakage is a silent 0/3 on tests

Quest, grading and authoring-artifact vocabulary in `meta.md`, `test.patch`, `solution.patch`,
`Dockerfile` or `test.sh` fails the submission regardless of test quality, and it leaks through
IDENTIFIERS as easily as prose - a fixture named `challenge_rows` or a helper named
`platform_case` is as fatal as a comment about the grader. Scan mechanically, every time:

```bash
python ../scripts/leak_scan.py problems/<name>          # exit 1 on any hit; identifiers included
```

The scanner covers the quest words (olympus, quest, challenge, shipd, datacurve, prestige,
rollout), the grading words (platform, evaluator, grader, hidden test, assessment, auto review,
rubric, pass rate), and the authoring artifacts (`test.patch`, `solution.patch`, base commit,
solution applied, reference solution, f2p, p2p), with the mandated `olympus-base-*` image name and
ordinary `sys.platform` style uses allowlisted. Wire it into the patch generator so a leak cannot
reach a shipped artifact even if the sweep is forgotten.

### Rollout economics — discipline beats volume

- **Nova only.** At most ONE Vega, and only when genuinely stuck. Two 10-Nova batches cost far less
  than one 25-agent mixed batch and carry the same information.
- **Ten Novas per batch.** Not twenty, not thirty.
- **Accept the reading.** 0/10 means too hard: fix it. 6/10 means too easy: fix it. Do not re-run
  hoping two agents fail this time. Re-running an unchanged bundle to chase a luckier number is the
  single most expensive habit available.

### FP check — run it even when the task came back EASY or TOO EASY

Counter-intuitive and load-bearing. Two reasons:

1. **It converts an easy batch into a calibrated one without another rollout.** If
   `passes - FP_detected <= 5`, the difficulty is well defined; implement what the FP check reports
   and re-evaluate the existing agents instead of spending a fresh batch. When a batch comes back
   easy, keeping only the GENUINE passes is the honest rate.
2. **It finds the gaps Test Fairness and Test Quality missed.** Those checks are heuristic. The FP
   check reads the passing agents against the stated requirements, which is a different question,
   and doing it early collapses the later FP and Auto Review rounds.

Run **VCA** at the first rollout iteration and at essentially every rollout iteration after it,
especially whenever an FP is reported or the task reads easy.

### Auto Review — re-run it 2-3 times on purpose

Not to fish for an approval. To maximize BLOCKER COVERAGE before you start fixing. A single pass
finds roughly 70% of what it could find, and each later check adapts to the first result, so:

| Runs | Chance of full coverage |
| --- | --- |
| 1 | ~70% |
| 2 | ~91% |
| 3 | ~97% |

One run risks two sequential revision requests, each costing a full fix-and-resubmit cycle. Three
runs collect the union of blockers in one sitting, and the repeated test-coverage scan also lowers
the residual FP risk. Fix the UNION, then submit.

## Pre-Submit Checklist (Composite)

### Reporter + patch integrity (run the drills, do not eyeball)

- [ ] Base-mode JUnit ID set identical across 3 runs, AND identical with vs without solution.patch
- [ ] Forced compile failure -> XML parses, `failures > 0`, real compiler diagnostic present, and the
      emitted IDs exactly equal a real run's (no extras)
- [ ] Forced assertion failure -> named failure carries the panic predicate and left/right values
- [ ] A suite that renders ANSI/binary content -> failure body has no raw control bytes and the
      document parses with a real XML parser
- [ ] `--output_path <an existing directory>` -> script exits nonzero with a diagnostic
- [ ] Mixed-stage failure (early package broken, later stages fine) -> report names the failed stage
      and includes its compiler/collection diagnostic
- [ ] Patch generator validates BEFORE writing; proven by running it against a solution-less tree and
      confirming both patches are unchanged (md5)
- [ ] Suite run under every feature configuration the solution has `#[cfg]` bodies for
- [ ] Every CI style gate the BASE tree passes still passes with the patch applied (measure base
      first), and the generated test file was run through the repo's formatter
- [ ] After any reformat, the harness's enumerated ID set still exactly equals a real run's
- [ ] For every existing knob the solution touches, the repo's own boundary tests for that knob
      (0 / empty / limit) still assert exactly what they asserted before

### Fairness to alternative solutions (sections T-Z; run on EVERY problem)

- [ ] Symbol audit: hidden tests compiled at the base commit report ONLY the symbols meta.md pins as
      missing. Any other missing name is coupling to your own implementation (section T)
- [ ] Collision sim: with solution-style helpers added to shared test utils under their obvious
      names, the suite still builds and passes (section T)
- [ ] Every constructor shape the tests force is pinned in meta.md or settled by the repo, payload
      types included (section U)
- [ ] If the repo persists the type, legacy encodings pinned by fixture and new variants appended,
      never inserted (section V)
- [ ] Reporter drills: catch-all message, id mismatch, mid-suite abort, unwritable path (section W)
- [ ] Base mode compiles at the base commit, including shared-file helper additions (section X)
- [ ] Base mode run 5x plus once under `taskset -c 0,1` and `taskset -c 0`; anything that flips is
      excluded by name with the reason in feedback.md (section Y)
- [ ] Description-to-test map walked in both directions: no sentence without a test, no test without
      a sentence (section Z)
- [ ] If any described behaviour is an optimum or a search, one input is sized past brute force AND
      shaped so no candidate fits the target exactly; both the naive mutant and the one with an
      exact-fit early-out were written to confirm neither returns (section AD)
- [ ] Any accounting or cost promise was checked against two allocations of the same request on an
      uneven layout, and the component doing the arithmetic knows which resources were taken
      (section AE)

### Platform pipeline (see `## Platform Check Pipeline`)

- [ ] `python ../scripts/leak_scan.py problems/<name>` exits 0 - no quest/grading/authoring
      vocabulary anywhere in the shipped five, identifiers included
- [ ] Verify Solution shows the f2p and p2p sets correctly, and the test-outcome output is preserved
      (that output IS the T8 evidence)
- [ ] Test Quality fully green: no light bulb, no missing description coverage, fair
- [ ] Solution Quality 3/3 on both criteria
- [ ] Every similar problem the plagiarism check names sits at <= 0.6 similarity
- [ ] Env size <= 12 GB and the environment runs end to end well inside 25 min
- [ ] FP check run even if the batch came back easy; `passes - FP <= 5` or the reported gaps fixed
- [ ] Auto Review run 2-3 times and the UNION of blockers fixed, not just the first run's

### Repository state

- [ ] Run budget measured, not assumed: `screen_repo.py <repo> --budget` shows `mechanical
      time in a run` GREEN (<=300s), image build <=120s, and `test.sh new` <=10s, so one
      agent run fits inside 15 minutes
- [ ] BASE_COMMIT.txt exists (40-char hash)
- [ ] `./test.sh --output_path /tmp/base.xml base` PASSES (after solution applied)
- [ ] `./test.sh --output_path /tmp/new.xml new` PASSES (after solution applied)
- [ ] JUnit XML has `<testcase>` count > 1 in both modes
- [ ] Full base suite run on LINUX with the final patches (section D), not only the local OS
- [ ] Assessment-facing language sweep clean (section A)
- [ ] test.sh: no-fail-fast, both pipeline statuses, report validated, fallback carries the real
      build diagnostic, verified by breaking the build on purpose (section B)
- [ ] Fallback and converter agree on test identity; neither set intersects the base names (section C)
- [ ] Patch greps clean for a token from the newest change; nothing unstaged (section E)
- [ ] New suite run 5x with identical results, including inside the full suite (section F)
- [ ] Every blocking job in the repo's own CI run against the patched tree: formatter, linter
      (section R). `cargo fmt --all -- --check` and `cargo clippy -- -D warnings` for Rust
- [ ] Both modes run under `--network none` as a non-root UID; no `/root` paths in test.sh;
      reporter installed system-wide; caches chmod a+rwX (section S)
- [ ] Harness verified BOTH ways: a real test failure survives with its own name and count, a
      compile error synthesises with the compiler output (section AA)
- [ ] Every review finding traced to the code that would have to change before implementing it;
      one-shot setters and TODOs mean not actionable (section AB)
- [ ] Any fix with no test names the reason in feedback.md, checked with a re-export grep (section AC)

### Tests

- [ ] New tests FAIL on base for the right reason (missing feature, not import error)
- [ ] New tests PASS after solution
- [ ] Base tests PASS always (no regressions)
- [ ] test.sh is executable (mode 100755 in patch)
- [ ] test.sh accepts `--output_path`, position-independent
- [ ] Build-failure fallback present (Rust)
- [ ] No `//` comments inside test bodies (unless repo convention)
- [ ] Tests run offline (`--network none`)
- [ ] Coverage complete: every behavior, every public API, every branch, every edge case

### Solution

- [ ] Tier-appropriate +LOC as EFFECTIVE LOC (Olympus 400+ floor with margin: ~430+ effective / ~480-520 raw, 600+ Good) -- reviewers RE-COUNT effective LOC excluding repetitive/wrapped/dead lines
- [ ] No dead code, unused exports/vars, or repetitive boilerplate (lowers effective LOC AND is its own reject)
- [ ] Tier-appropriate file count (Olympus 2-file hard floor; 8–35 healthy band, median ~17)
- [ ] Structurally distinct from approved problems -- no similar submission; different FEATURE/subsystem (repo reuse allowed), not in RULES.md "Features already used"; "why this is not a duplicate" in feedback.md (cite same-repo siblings if the repo is reused)
- [ ] Pure-function helpers extracted (1+ per behavior)
- [ ] Follows project conventions (naming, patterns, error handling)
- [ ] No debug statements, no AI markers, no commented-out alternatives
- [ ] No drive-by refactors, no breaking signature changes
- [ ] Comment style matches repo convention exactly
- [ ] BOTH directions of the description<->test map hold (section AJ): every test traces to a
      sentence (fairness), AND every sentence is FORCED by a test that would fail without the
      behavior (no false positives). Enumerate names from the generated file and write the mapping
      out; a clause with no forcing test is closed by adding one or by narrowing the sentence
- [ ] Measurement mirrors EVERY renderer transformation (section AH): trim on both axes, wrap,
      truncate, escape stripping, tab expansion. Enumerate the renderer's list and tick each off
- [ ] Inputs that key on a predicate use the value BETWEEN the predicate and its naive reading
      (whitespace-only vs empty, zero-width vs absent) - otherwise the test is decorative
- [ ] Every surface the description names (e.g. `Table` AND `IterTable`) has each DISCRIMINATING
      edge case asserted on it (section AG). "My reference shares a helper" is not a substitute -
      the suite must constrain a solver who implements the surfaces separately
- [ ] Each hostile-input test is load-bearing: break the implementation on purpose and confirm that
      specific test goes red, so an escape/payload that cannot contain the separator is not counted
      as coverage

### Patches

- [ ] Patches REGENERATED before running any script that starts with `git reset --hard` /
      `git clean -fd`. A rebuild helper that resets the worktree and re-applies the LAST patch will
      silently destroy an edit you have not captured yet - the fix is in the tree, not in the patch,
      and the reset is what makes them disagree. Order is always: edit -> patch_gen -> rebuild
- [ ] Generated against `$BASE_COMMIT` (not HEAD)
- [ ] test.patch contains test.sh + new test files only (no solution code)
- [ ] solution.patch contains source files only (no tests, no Dockerfile)
- [ ] Both apply cleanly with `git apply` in either order
- [ ] Both unapply cleanly with `git apply -R`
- [ ] No untracked files missing (`git status --porcelain` clean)
- [ ] UTF-8 + LF (Windows: verify `file solution.patch` says "ASCII text")

### Description

- [ ] Action-verb title, 5–10 words, names specific subsystem
- [ ] Tier-appropriate word count (Olympus ≤200)
- [ ] Plain prose only, no `##` headers, no formulaic labels
- [ ] Backticks only on new public API names
- [ ] No `Box<...>` wrappers, no code-instead-of-prose
- [ ] Canonical form spelled out when tests use `assert_eq!` on structures
- [ ] Every described behavior has ≥1 test; every test traces to description
- [ ] ≤1 codebase-inferable requirement
- [ ] Blind-spot pre-empt sentences applied where applicable

### Dockerfile

- [ ] Pattern A (olympus-base-rust + workaround) for Rust workspaces
- [ ] Pattern B (olympus-base) for Python/JS/Go
- [ ] No package manager installation (preinstalled in base)
- [ ] No test execution at build time
- [ ] Builds offline (`--network none`)
- [ ] `CMD ["/bin/bash"]`
- [ ] Verified non-root (`--user 1000:1000`)

### Folder

- [ ] Exactly 7 files: 5 platform deliverables (BASE_COMMIT.txt, meta.md, test.patch, solution.patch, Dockerfile) + 2 local tracking files (feedback.md, eval-results.md)
- [ ] `feedback.md` and `eval-results.md` live inside the problem folder, not in the working dir or a parallel directory
- [ ] No `*_SUMMARY.md` / `*_PLAN.md` / `*_READY.md` / `HANDOFF.md` / docs

### Solvability + pass band

- **Olympus:** ≥1 agent passed (cannot be bypassed) across 10+ Nova/Orion/Vega runs
- [ ] Batch pass rate at or under the ACTIVE MODE's ceiling — **≤40% HARD (default) / ≤50% STANDARD (opt-in)**; above it = reject as too-easy → expand scope or add an interdependent+misdirecting trap, never reword
- [ ] Active mode recorded in `DESIGN.md § 12` and on the first line of `feedback.md`, and STANDARD is there ONLY because the user explicitly asked for it
- [ ] Every non-difficulty floor met in full regardless of mode: human-effective LOC ≥450 designed (≥250 hard floor), ≥2 files, ≥40 solver-median messages, meta.md ≤200 words, FP check clean, flakiness check clean

### GitHub

- [ ] `gh pr list -R OWNER/REPO --state all --search "KEYWORD"` shows no existing PR
- [ ] No closed/rejected issue from maintainer for this feature class
- [ ] Repo ≥500★, commit in last 12mo, permissive license

---

## Common Mistakes

### Patches

- Wrong base for diff → always `$BASE_COMMIT`
- Test files in solution.patch → specify exact source paths
- Untracked source files missing → `git status --porcelain` before generating
- Forgot `BASE_COMMIT.txt` at clone time → unrecoverable

### Tests

- Tests pass on base → not testing the feature
- AI-generated comments (category headers, numbered steps)
- Flaky time-based tests → use generous delays or explicit timestamps
- Weak assertions (`assert True`, `len > 0`)
- Exact error message strings → use substring match
- Tests using solution-specific helpers (don't exist in base)

### Solution

- AI-generated comments
- Debug statements
- Unused vars/imports / dead code
- Under tier floor LOC → expand scope, don't pad
- Drive-by refactors
- Breaking existing function signatures

### Description

- Implementation details → describe WHAT, not HOW
- Vague language ("properly", "correctly", "as expected")
- "Same as X" without listing names → list actual names
- Markdown headers / formulaic labels → plain prose only
- External framing ("Pest is a parser library that…") → drop reader directly into change

### Dockerfile

- Installing pre-installed package managers
- Running tests at build time → setup only
- Missing offline support → must work `--network none`

### Tier mismatch

- HARD-mode submission with >40% Nova pass → too easy, add an interdependent+misdirecting trap or expand scope
- STANDARD-mode submission with >50% Nova pass → too easy, same remedy; the higher ceiling is not a licence to ship a 6/10 problem
- Olympus submission at 0% pass → cannot bypass, redesign (identical in BOTH modes)
- Choosing STANDARD because the feature turned out hard to author, or because a HARD batch came back over the ceiling → silent downgrade, forbidden; a mode change needs explicit user approval logged in `feedback.md`
- Treating STANDARD as "a smaller problem" → wrong: the LOC, file, message and ≤200-word floors are identical, and an under-floor STANDARD submission is rejected exactly like an under-floor HARD one
- Olympus problem at <5/12 pass with Wrong Logic ≥25% → subtle algorithmic trap (good) OR ambiguous spec (bad — clarify)

### Revision-cycle traps (general — full detail in `Instructions/` + project memory)

- **Bidirectional alignment.** A hidden test pinning behavior NOT in meta and NOT inferable = Test Fairness FAIL (hidden requirement: an exact error TYPE, an omitted edge case, a coercion/return nuance, or an exact API signature/return type a visible convention contradicts). Meta describing behavior the tests don't assert = Description Quality FAIL (over-specification). Walk BOTH directions; pin an exact type/signature only when BOTH the test asserts AND meta states it; relax an unfair test unless the contract is genuinely required (then document it).
- **Don't over-react to a small fail sample.** P(0 passes in N | ~10%) = (1-p)^N → 0/4 ≈ 66%, expected. Redesign only at ~0 of 10 FAIR runs; **too easy = >4/10 (>40%) in HARD mode, >5/10 (>50%) in STANDARD mode**. Discount `FAIL_TEST_MISMATCH`/`agent_blame_unfair=true` (no signal); near-miss FAIL_MISSED_REQUIREMENT = good calibration.
- **Deterministic universal miss = 0%-trap.** Every fair run missing the SAME described requirement (usually a breadth requirement where agents do the obvious members of a family and miss the rest) risks the solvability floor → de-trap by naming the surface in meta (fair clarification, not easing). Scattered misses = keep.
- **A new cross-subsystem/embedder layer must be internally consistent** across sibling entry points AND match meta AND tests; a statically-typed test won't compile against the wrong signature.
- **Oracle-derive subtle edge semantics before pinning** (OOB/null/boundary/coercion/error type — sibling cases differ); mirror across solution+meta+tests.
- **A reviewer's "evaluate as a lower tier" = downgrade** → explicit user approval logged in feedback.md; otherwise broaden scope.

---

## Quick Commands

```bash
# Clone target into worktrees/, save BASE_COMMIT
git clone <url> worktrees/<repo> && cd worktrees/<repo>
mkdir -p ../../problems/<repo>-<issue>
git rev-parse HEAD > ../../problems/<repo>-<issue>/BASE_COMMIT.txt

# Build + run offline as non-root
docker build -t <repo>-<issue> .
docker run --rm --network none --user 1000:1000 -v /tmp/out:/out <repo>-<issue> \
  bash -c "/app/test.sh --output_path /out/base.xml base && /app/test.sh --output_path /out/new.xml new"
grep -c '<testcase' /tmp/out/*.xml   # both > 1

# Generate patches against BASE_COMMIT
BASE=$(cat ../../problems/<repo>-<issue>/BASE_COMMIT.txt)
git diff $BASE -- src/ > ../../problems/<repo>-<issue>/solution.patch
git add test.sh tests/<feature> && git diff --cached $BASE -- test.sh tests/<feature> > ../../problems/<repo>-<issue>/test.patch

# Verify folder has the 5 deliverables + feedback.md + eval-results.md (7 total)
ls problems/<repo>-<issue>/

# Existing PR check (THE #1 revert reason)
gh pr list -R OWNER/REPO --state all --search "KEYWORD"
```

---

## Reusable Prompts

See `Instructions/PROMPTS.md`:

- Query 1 — Generate Olympus feature (default)
- Query 2 — Solve existing issue
- Query 3 — Find candidate repositories
- Query 4 — Analyze repo for challenges
- Query 5 — Handle reviewer feedback
- Query 6 — Generate large Olympus feature
- Query 7 — Diamond-tier task (create/eval/failure-qa/review-feedback)
- Query 8 — Lite issue resolution
- Query 9 — Lite repo analysis
- Query 10 — End-to-end one-shot pipeline (embodied by this skill's autonomous one-shot mode; see Execution Modes - prefer the skill, which adds the DESIGN.md gate).

---

## Reference Docs

| File                                               | Purpose                                                                            |
| -------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `Instructions/PLAYBOOK.md`                         | **Read first.** Evidence-based patterns from approved problems with shape taxonomy |
| `Instructions/AGENTS.md`                           | Nova/Orion/Vega per-agent profiles, cross-agent blind spots, failure categories    |
| `Instructions/RULES.md`                            | 21-item review checklist, tier matrix, bypass message format, track record         |
| `Instructions/WORKFLOW.md`                         | End-to-end: repo → design → tests → solution → Docker → submit                     |
| `Instructions/DESCRIPTION.md`                      | Shape-aware meta.md writing, blind-spot pre-empt sentence bank                     |
| `Instructions/TESTS.md`                            | 4-block test layout, JUnit XML by language, build-failure fallback                 |
| `Instructions/SOLUTION.md`                         | Helper extraction, fixpoint loops, modified-vs-new ratio, integration patterns     |
| `Instructions/DOCKER.md`                           | Pattern A (olympus-base-rust) vs Pattern B (olympus-base)                          |
| `Instructions/PROMPTS.md`                          | 9 reusable agent prompts (Olympus/Diamond/Lite) + GitHub CLI                       |
| `Instructions/KNOWLEDGE.md`                        | Master reference, agent behavioral profiles, confirmed traps                       |
| `Instructions/DIAMOND.md`                          | Premium Diamond tier ($500/submission, Failure QA required)                        |
| `Instructions/lessons-learned.md`                  | Retrospective patterns from approved submissions                                   |
| `Instructions/olympus-common-mistakes.md`          | Proven mistakes, agent failure patterns                                            |
| `Instructions/olympus-extreme-complexity-guide.md` | Anti-agent design patterns, difficulty tuning                                      |
