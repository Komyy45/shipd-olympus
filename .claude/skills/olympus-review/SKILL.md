---
name: olympus-review
description: Use when reviewing an Olympus problem submission — applies the 6-stage review process (GitHub check → understanding → rejection eligibility → description → tests → solution → final bug check) with embedded 21-item checklist. Triggers when user mentions "review submission", "Olympus review", "review this problem", "check this submission", "/review", or opens a problem folder containing meta.md + test.patch + solution.patch + Dockerfile. Source of truth: .agents/workflows/review.md, Instructions/RULES.md, and Instructions/FALSE_POSITIVES.md (map every meta.md clause to a test assertion; flag any described-but-unasserted behavior).
---

# Olympus Submission Review

Final line of defense. Non-compliance = offboarding. Time budget: 30–45 min.

## Hard Rules

> **Tier Compliance Mandate (non-negotiable):** confirm the submission meets EVERY requirement of its declared tier (Olympus / Diamond / Lite) - all deliverables, the LOC floor, the file-count floor, the test/solution/description/Dockerfile rules, and the solvability + pass-rate gate. An unmet tier floor is NOT a routine "fixable tweak": it is REQUEST CHANGE (author must expand scope) or, if the feature is genuinely too small to ever reach the floor, a hard reject. Never accept a below-floor submission, and never let a problem be downgraded to a lower tier without explicit author approval logged in `feedback.md`. Solvability can NEVER be bypassed.

- **REJECTION IS FINAL** — user cannot edit after. Prefer Request Change unless one of the 8 hard-reject reasons fires.
- Always message user before rejecting.
- Read all files **line by line**. Never assume intent.
- Do NOT let AI write feedback — leadership monitors. Match the reviewer phrasing in `Instructions/lessons-learned.md`, but words must be yours.

## 6 Stages

| Stage | Time | Focus | Reference |
|---|---|---|---|
| 0 | 5m | GitHub PR check | `Instructions/WORKFLOW.md` (existing-PR check) |
| 1 | 2m | Project understanding | — |
| 2 | 3m | Rejection eligibility | `Instructions/RULES.md` |
| 3 | 8m | Description review | `Instructions/DESCRIPTION.md` |
| 4 | 8m | Test review | `Instructions/TESTS.md` |
| 5 | 8m | Solution review | `Instructions/SOLUTION.md` |
| 6 | 5m | Final verification | `Instructions/olympus-common-mistakes.md` |

---

## Stage 0 — Check GitHub First (#1 revert reason)

```bash
# Search for existing PRs solving the issue
gh pr list --repo OWNER/REPO --state all --search "KEYWORD" --json number,title,state,url | jq '.'

# Check if issue has linked PRs
gh issue view ISSUE_NUMBER --repo OWNER/REPO --json closedByPullRequestsReferences | jq '.'
```

Also: read README for repo philosophy. Search closed PRs for similar rejected features. Then cross-check FEATURE-level duplication against `Olympus/approved-problems/feature-request/` (approved submissions always live there) AND in-flight `problems/`: the same repo with a clearly different feature is fine; only a repeated Repo+Feature pair is a duplicate-reject.

**Decisions:**
- Existing PR solving THIS feature → REJECT (message user first) — judged at the feature level; a PR elsewhere in an already-used repo is fine (repo reuse is allowed; only the feature must be new)
- Same FEATURE already approved (under `approved-problems/feature-request/`) or in-flight (under `problems/`) → REJECT as duplicate; a different feature in an already-used repo is NOT a duplicate
- Maintainer rejected this feature class → REJECT (message user first)
- Otherwise → continue

---

## Stage 1 — Project Understanding

**If DESIGN.md exists in problem folder, read it first.** Authoring agents produce DESIGN.md before code (14 sections: title, shape, API surface, canonical form, blind-spot pre-empts, description draft, file footprint, solution helpers, test outline, forced trait bounds, trap matrix, tier/category, predicted Nova, quality-gate checklist). Cross-check actual deliverables against the design's claims:

| DESIGN.md section | Cross-check against |
|---|---|
| §2 Shape claim | Actual `solution.patch` file count + LOC band — matches shape table? |
| §3 Public API surface | Tests assert exactly these names? meta.md mentions all? |
| §4 Canonical output form | Tests assert sort order / associativity / dedup as stated? |
| §5 Blind-spot pre-empts | meta.md contains canonical sentences verbatim? |
| §7 File footprint | `solution.patch` matches predicted MODIFY/NEW table? |
| §11 Trap matrix | Each predicted trap has corresponding test in `test.patch`? |
| §13 Predicted Nova | Actual Nova run pass rate within ±15% of predicted? |

Discrepancies between design and deliverables = signal that design wasn't followed → flag in feedback.

Then output:
```
- Project purpose:
- Project philosophy:
- Requested change:
- Expected behavior:
- Fully implemented? Yes/No
- In scope? Yes/No
- Aligned with repo philosophy? Yes/No
- Trivial (one-liner)? Yes/No
- DESIGN.md present? Yes/No
- Design vs deliverable discrepancies (if any):
```

Base conclusions only on provided files.

---

## Stage 2 — Rejection Eligibility (8 valid reasons)

| Reason | Check |
|---|---|
| Existing PR on GitHub | Stage 0 found one |
| Maintainer-rejected feature class | Repo philosophy violation |
| Wrong language | Not TS/JS/Python/Go/Rust/Java/C/C++ |
| Invalid repo | <500★, inactive >12mo, GPL/AGPL |
| Trivial below tier floor | One-liner; AI checks pass easily |
| Plagiarism / AI-generated | Not original |
| Already-implemented feature | Claimed bug/feature works |
| Out of scope, can't reach Olympus floor | Genuinely too small |

Everything else → **REQUEST CHANGE** (description issues, test issues, solution bugs, AI comments — all fixable).

---

## Stage 3 — Description Review

```
[ ] Clear problem and expected outcome
[ ] Behavioral focus (WHAT not HOW)
[ ] Deterministic (implementable from description alone)
[ ] Concise — word count proportional to complexity (≤200)
[ ] Human wording (real GitHub issue, not tech spec)
[ ] ALL tested requirements mentioned in description
[ ] No OVER-specification — describes only behavior the tests assert (naming an untested error type/edge/nuance = Description Quality FAIL, the mirror of a hidden requirement)
[ ] No `##` headers, no formulaic labels (`Problem Description:`, `Test Assumptions:`)
[ ] Backticks ONLY for new public API names — no `Box<...>` wrappers
[ ] No code-instead-of-prose
[ ] ≤1 codebase-inferable requirement
```

**Critical**: alignment is BIDIRECTIONAL. Every tested behavior must be stated (else hidden requirement → AI agents fail unfairly) AND every described behavior must be tested (else over-specification). NEITHER pins nor describes an untested edge nuance.

**Red flags:**
- Translates directly to code → too prescriptive
- Removing tests makes task unclear → insufficient
- Tech spec tone instead of GitHub issue
- "Same as X" without listing names
- Describes an exact error type / edge the tests don't assert → over-specification

Write feedback to `@Feedback.md` per `Olympus/Admin-Review/docs/FEEDBACK-STYLE-GUIDE.md`.

---

## Stage 4 — Test Review

**Verify FIRST:**
```bash
./test.sh new   # MUST FAIL pre-solution
./test.sh base  # MUST PASS always
```

If new tests pass pre-solution → REQUEST CHANGE (useless tests).

```
[ ] Uses repo's test framework
[ ] Follows repo's directory structure
[ ] Every described requirement has a test
[ ] Edge cases tested (nil, empty, boundary, unicode, recursion, null)
[ ] No surprise tests (behavior not in description)
[ ] Substring-match for errors (not `==` on full message)
[ ] No weak assertions (`is_ok()`, `length > 0`, `toBeDefined()`)
[ ] No discarded results (`_ = value` in Go)
[ ] Reasonable count — coverage-driven; Olympus approveds ~60–160
[ ] No test.sh tricks (build tags swap, base subset)
[ ] No `--bail` flag
[ ] test.sh accepts `--output_path`, position-independent arg parsing
[ ] JUnit XML produced; build-failure fallback for compiled langs (Rust/Go/Java) emits a per-test failure so F2P node IDs align across base/solution (not one "[build failed]" node, which empties F2P)
[ ] No pinned exact error TYPE or API signature the description does not state (a hidden requirement; fair only when BOTH the test asserts AND meta states it — in statically-typed langs a wrong-signature test won't even compile)
[ ] No `//` comments inside test bodies (unless repo convention)
```

**Red flags:**
- Tests for behavior not in description (incl. an exact error type/signature meta never names)
- Tests pass regardless of implementation
- Only check "no crash" without verifying output
- Tests use solution-specific helpers (don't exist in base)
- Test patch contains solution code

---

## Stage 5 — Solution Review

**Verify:**
```bash
./test.sh base  # MUST still pass after solution (no regressions)
./test.sh new   # MUST pass after solution
```

```
[ ] Solves problem exactly as described
[ ] All requirements implemented
[ ] No dead code, unused vars/imports
[ ] No debug statements (console.log, print, fmt.Println, dbg!, eprintln!)
[ ] No AI markers (// TODO, // FIXME, // NOTE, // Step N:)
[ ] No commented-out alternatives
[ ] Comment style matches repo convention (not blanket ban)
[ ] Error handling graceful, no silent swallowing
[ ] Follows repo patterns (naming, error handling, logic style)
[ ] Pure-function helpers extracted (1+ per behavior)
[ ] Fixpoint loops use `loop { … if !changed { break; } }` shape when description says "iterate"
[ ] ONLY contains needed changes (no drive-by refactors)
[ ] No breaking API changes (unless justified)
[ ] solution.patch source files only (no tests, no Dockerfile)
[ ] Generated against $BASE_COMMIT (not HEAD)
```

**LOC:**
- Olympus: 400 floor, 600+ Good rank, 8–35 files target band (median ~17); 3 files is the hard floor

**Test manually:**
- Edge cases tests might miss
- Modifier/flag handling
- All code paths

**Ask: "Would I merge this PR as a maintainer?"**

---

## Stage 6 — Final Verification (Common Revert Patterns)

```
[ ] Searched GitHub for existing PRs
[ ] Repo philosophy matches feature
[ ] All AI checks passing (no hidden requirements)
[ ] ./test.sh new FAILS pre-solution
[ ] ./test.sh new PASSES post-solution
[ ] ./test.sh base PASSES always
[ ] Tests use correct framework
[ ] No debug code or AI comments
[ ] Description not overly prescriptive
[ ] No unrelated changes in solution
[ ] test.sh doesn't have tricks
[ ] Solution actually works (tested manually)
[ ] Problem category correct (bugfix vs enhancement vs feature-request)
[ ] Claimed bug/feature doesn't already exist
[ ] Solution is proper fix, not workaround
```

**Bug patterns to flag:**
- Round-trip data preservation broken
- Tests that don't assert real behavior (vacuously true)
- Silent error swallowing (`except Exception: pass`)
- Format-specific logic errors (YAML→TOML producing JSON)
- Solution loses information / changes structure implicitly
- Hides real errors / depends on unvalidated assumptions
- Crashes instead of graceful failure

---

## Verdict

| Condition | Action | Quality | Difficulty |
|---|---|---|---|
| All stages green | **ACCEPT** | 2–3 | 2–3 (3 only for genuine design decisions) |
| Stage 2 hard-reject reason | **REJECT** (final) | 1 | 1 |
| Fixable issues | **REQUEST CHANGE** | 1 | 1 |

---

## Feedback Format (Reference: `Olympus/Admin-Review/docs/FEEDBACK-STYLE-GUIDE.md`)

```markdown
[Repository URL]

Description:
- [Issue + specific fix needed]

regarding tests:
- Brittle: [test name] - [why]
- Missing Coverage: [edge cases]
- Weak Assertions: [which test] - [what's weak]

solution issues:
- Bug: [description with code reference]. Fix: [specific fix]
- Dead code: [what to remove]

Verdict: [Accept / Request Change / Reject]
```

**Key phrases:**
- "Clarify..." / "Define..." / "Specify..."
- "This caused X/Y agents to fail"
- "Bug: [name]. Fix: [solution]"
- "Dead code" / "Remove unused..."
- "Brittle Tests:" / "Missing Coverage:"

**Share to:** Shipd review interface AND user's Discord channel (same text, start with URL).

---

## Quick Commands

```bash
# Clone and checkout
git clone [URL] && cd [REPO] && git checkout [HASH]

# Apply patches
git apply test.patch
git apply solution.patch

# Build and test OFFLINE
docker build -t olympus-problem . && docker run -it --network=none olympus-problem

# Inside container
./test.sh base   # PASS always
./test.sh new    # FAIL → PASS

# Fix Windows carriage return
sed -i 's/\r$//' test.sh

# Check existing PRs
gh pr list --repo OWNER/REPO --state all --search "KEYWORD" | jq '.'
```

---

## Reference Docs

| Doc | Purpose |
|---|---|
| `.agents/workflows/review.md` | Review workflow definition |
| `Instructions/RULES.md` | Quality checklists, 21-item rubric, rejection criteria, bypass rules |
| `Instructions/DESCRIPTION.md` | Description (meta.md) review checklist |
| `Instructions/TESTS.md` | Test review checklist |
| `Instructions/SOLUTION.md` | Solution review checklist |
| `Instructions/DOCKER.md` | Dockerfile review |
| `Instructions/WORKFLOW.md` | GitHub existing-PR/issue queries (Stage 0) |
| `Instructions/lessons-learned.md` | Reviewer phrasing + lessons to avoid |
| `Instructions/olympus-common-mistakes.md` | Bug patterns / mistakes to avoid |
