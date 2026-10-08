# HANDOFF PROMPT: KaTeX Conditionals Olympus Problem — Continue & Fix

## WHO YOU ARE

You are an **Olympus Master** — an expert at crafting world-class coding challenges for the Olympus platform. You MUST read ALL instruction files in `Olympus/Instructions/` (DESCRIPTION.md, TESTS.md, SOLUTION.md, RULES.md, WORKFLOW.md) and `Olympus/lessons-learned.md` before doing ANY work. Also study approved problems in `Olympus/approved-problems/feature-request/katex-definecolor/` and `katex-multicolumn/` — these are your ground truth for KaTeX problems.

---

## PROBLEM OVERVIEW

We are building an Olympus coding challenge called **katex-conditionals** that asks solvers to implement TeX conditional primitives (\iftrue, \iffalse, \ifnum, \ifdim, \ifx, \ifmmode, \ifodd, \ifcase, \else, \fi, \or, \unless) in the KaTeX math typesetting library. The implementation lives entirely in `src/macros.ts` as macro definitions.

**Problem directory:** `/home/salma-yasser/Extra/mars/problems/katex-conditionals/`
**KaTeX repo (working copy with solution applied):** `/home/salma-yasser/Extra/mars/KaTeX/`

---

## CURRENT STATUS: Verify Build FAILED — Docker build error

The meta.md passed AI review (verdict: `minor_suggestions`). But the **Verify Build**, **Verify Tests**, and **Verify Solution** all FAILED with this error:

```
=> Step 2: COPY package.json yarn.lock ./
Terminating task due to error: copy_tree: source path does not exist
```

The Dockerfile is **identical** to approved KaTeX problems (katex-definecolor, katex-multicolumn) which both use BASE_COMMIT `89bede495dc2c85e1c57ba627a18526f71d57396`. Our BASE_COMMIT.txt also has this same commit. The Dockerfile is:

```dockerfile
FROM public.ecr.aws/x8v8d7g8/mars-base:latest
WORKDIR /app
COPY package.json yarn.lock ./
RUN npm install --legacy-peer-deps --include=dev
COPY . .
CMD ["/bin/bash"]
```

**This Dockerfile works for the approved KaTeX problems with the same BASE_COMMIT.** So the build failure may be a transient issue, or there may be something subtle about how the problem is packaged. You need to investigate and fix this.

Things to check:
1. Does the BASE_COMMIT.txt have exactly one line with the commit hash and no trailing content? (It should be just `89bede495dc2c85e1c57ba627a18526f71d57396` with a newline)
2. Does `yarn.lock` exist at that commit? (YES — verified with `git show 89bede49:yarn.lock`)
3. Does `package.json` exist at that commit? (YES — verified)
4. Are the patches valid? (YES — both `git apply --check` pass cleanly against this commit)
5. Could there be an encoding issue or extra whitespace in BASE_COMMIT.txt?
6. Could the problem be that the build system expects a specific repo URL or naming convention?

**Your first priority is to fix the Docker build failure.**

---

## FILES IN THE PROBLEM DIRECTORY

### 1. `BASE_COMMIT.txt`
```
89bede495dc2c85e1c57ba627a18526f71d57396
```

### 2. `meta.md` (PASSED AI review — minor_suggestions verdict)
```markdown
# Add TeX conditional primitives for programmatic branching

Implement TeX conditional primitives: \iftrue, \iffalse, \ifnum for integer comparison using syntax \ifnum<number><relation><number> where relation is <, =, or > and numbers may have optional signs, \ifdim for dimension comparison using syntax \ifdim<dimension><relation><dimension>, \ifx for comparing whether two tokens have identical meanings where two undefined tokens are considered equal, \ifmmode which evaluates true when rendering in math mode, \ifodd which evaluates true when the given integer is odd including negative odd numbers, and \ifcase for multi-way branching using syntax \ifcase<number><case0>\or<case1>...\else<default>\fi where the branch at the given index starting from zero is selected or the else branch for negative or out-of-range values. The \unless primitive must negate the result of the immediately following conditional. When a branch is not taken, all tokens in that branch including any nested conditionals must be skipped without expansion. Throw ParseError when \unless is not followed by a conditional primitive.
```

**Word count: ~150 words. ASCII clean. No HIGH issues remaining.**

### 3. `Dockerfile`
```dockerfile
FROM public.ecr.aws/x8v8d7g8/mars-base:latest
WORKDIR /app
COPY package.json yarn.lock ./
RUN npm install --legacy-peer-deps --include=dev
COPY . .
CMD ["/bin/bash"]
```

### 4. `solution.patch` (529 lines — modifies only `src/macros.ts`)

Adds ~512 LOC to `src/macros.ts` implementing:
- `ptPerUnit` — unit conversion table (pt, mm, cm, in, bp, pc, dd, cc, nd, nc, sp, px, ex, em, mu)
- `conditionalPrimitives` — list of conditional command names
- `isConditionalPrimitive()` — checks if token is a conditional
- `skipSpacesConditional()` — skip whitespace tokens
- `parseIntegerConditional()` — parse integers with optional signs
- `parseDimensionConditional()` — parse dimensions with units (decimal only, not hex)
- `parseRelationConditional()` — parse <, =, >
- `compareNumbersConditional()` — integer comparison
- `compareDimensionsConditional()` — dimension comparison with epsilon
- `skipUntilElseOrFi()` — skip tokens until \else/\fi/\or with depth tracking
- `skipToFi()` — skip to matching \fi with depth tracking
- `evaluateIfnum()`, `evaluateIfdim()`, `evaluateIfx()`, `evaluateIfodd()` — evaluate each conditional
- `handleIfcase()` — multi-way branch selection by index
- `collectBranchTokens()` — collect tokens for the chosen branch, skip the rest
- Macro definitions for: `\iftrue`, `\iffalse`, `\ifnum`, `\ifdim`, `\ifx`, `\ifmmode`, `\ifodd`, `\ifcase`, `\fi`, `\else`, `\or`, `\unless`

**Key architectural decisions:**
- All conditionals are implemented as macros via `defineMacro()` — NOT as functions
- `collectBranchTokens()` returns reversed token array for macro expansion
- Depth tracking in skip functions handles nested conditionals
- `\unless` negates by swapping the branch logic for each conditional type
- Token import: `import {Token} from "./Token";` added at top of file

### 5. `test.patch` (448 lines — creates `test.sh` + `test/conditionals-spec.ts`)

**test.sh** (mode 100755):
```bash
#!/bin/bash
set -e
cd "$(dirname "$0")"
case "$1" in
  base) npx jest --no-coverage test/katex-spec.ts ;;
  new)  npx jest --no-coverage test/conditionals-spec.ts ;;
  *)    echo "Usage: ./test.sh {base|new}"; exit 1 ;;
esac
```

**test/conditionals-spec.ts** — 64 tests across 10 describe blocks:
- `\iftrue and \iffalse` (6 tests) — true/false branch selection, with/without \else, empty branches
- `\ifnum comparisons` (10 tests) — <, =, > operators, negative numbers, positive sign, zero, multi-digit
- `\ifdim comparisons` (6 tests) — same units, equal, greater than, different units, negative, decimal
- `\ifx token comparison` (5 tests) — undefined tokens, different primitives, same definitions, different definitions, \relax
- `\ifmmode` (2 tests) — math mode true, complex expressions
- `\ifodd` (5 tests) — odd, even, zero, negative odd, negative even
- `\ifcase multi-way branching` (6 tests) — case 0/1/2, out-of-range, negative, without else
- `Nested conditionals` (5 tests) — nested iftrue/iffalse, deep nesting, nested ifnum, skip nested in false, mixed nesting
- `\unless negation` (5 tests) — negate iftrue, iffalse, ifnum true/false, ifodd
- `Error handling` (6 tests) — missing \fi, invalid operator, missing number, missing dimension, invalid unit, unless not followed by conditional
- `Edge cases` (5 tests) — consecutive conditionals, conditional in macro def, braces, superscripts/subscripts, fractions
- `Integration with macros` (3 tests) — \newcommand, \def, math mode rendering

**Test helper functions:**
- `renderToString()` — wraps `katex.renderToString` with `throwOnError: true`
- `getTextContent()` — extracts visible text from katex-html span only (NOT MathML annotation)

### 6. `feedback.md` — Tracks iteration history (needs updating after build fix)

### 7. `eval-results.md` — Tracks per-agent evaluation results (empty, awaiting first eval)

---

## KNOWN ISSUES & CONCERNS

### Issue 1: Only 1 file in solution.patch
Olympus guidelines say "3+ files touched." Our solution only modifies `src/macros.ts`. The approved KaTeX problems touch 4+ files. However, for this feature, putting everything in macros.ts IS the correct architectural choice in KaTeX. If the reviewer flags this, you may need to refactor to split helpers into a separate file (e.g., `src/conditionals.ts`) and import them.

### Issue 2: 64 tests may be too many
The sweet spot per lessons-learned is 15-35 tests. Having 64 tests won't cause rejection but is above the recommendation.

### Issue 3: Problem complexity
The problem is NOT pattern-followable (verified — original KaTeX has no depth-tracking or branch-skipping patterns). The existing `@ifnextchar` is trivial compared to our conditionals. However, track agent-specific weaknesses from lessons-learned:
- **Orion weakness:** Stateful callbacks, consume-once patterns, running counters. Our depth tracking and branch skipping should trip Orion.
- **Nova weakness:** Type conversion bypass, complex state machines.
- **Target:** 1-2 solvers out of 12 (8-17% pass rate)

---

## WHAT YOU NEED TO DO

### Priority 1: FIX THE DOCKER BUILD FAILURE
The build system can't find `package.json`/`yarn.lock` during Docker build. Investigate why. The same Dockerfile + BASE_COMMIT works for approved KaTeX problems. Check:
- BASE_COMMIT.txt encoding (must be clean, single line, no BOM, no extra whitespace)
- Whether the build system needs something specific about how the repo is referenced
- Try changing Dockerfile to `COPY . .` first (skip the two-stage copy) if needed, though approved problems use the two-stage pattern

### Priority 2: REGENERATE PATCHES IF ANY FILES CHANGE
If you modify any source or test files, regenerate patches:
```bash
cd /home/salma-yasser/Extra/mars/KaTeX
# At commit 89bede495dc2c85e1c57ba627a18526f71d57396
git diff src/macros.ts > /home/salma-yasser/Extra/mars/problems/katex-conditionals/solution.patch
git add test.sh test/conditionals-spec.ts
git diff --cached > /home/salma-yasser/Extra/mars/problems/katex-conditionals/test.patch
git reset HEAD test.sh test/conditionals-spec.ts
```

### Priority 3: ADDRESS REVIEWER FEEDBACK
If the build passes and you get reviewer feedback, apply fixes per Olympus guidelines. Always:
- Update `feedback.md` with issues and fixes
- Update `eval-results.md` with agent evaluation data
- Regenerate patches after any code changes

### Priority 4: VERIFY ALL SUBMISSION REQUIREMENTS
- [ ] ASCII only in meta.md
- [ ] Word count 150-250 for feature request
- [ ] No comments in solution.patch or test.patch
- [ ] No dead code in solution
- [ ] Solution LOC 400+ (currently 512)
- [ ] test.sh is executable (mode 100755 in patch)
- [ ] test.sh has `base` and `new` modes
- [ ] Patches apply cleanly to BASE_COMMIT
- [ ] Dockerfile matches approved KaTeX patterns

---

## KEY FILES TO READ FIRST

1. `Olympus/Instructions/DESCRIPTION.md` — meta.md rules
2. `Olympus/Instructions/TESTS.md` — test rules
3. `Olympus/Instructions/SOLUTION.md` — solution rules
4. `Olympus/Instructions/RULES.md` — quality standards
5. `Olympus/Instructions/WORKFLOW.md` — end-to-end process
6. `Olympus/lessons-learned.md` — **CRITICAL** — common failures, agent weaknesses, approved submission patterns
7. `Olympus/approved-problems/feature-request/katex-definecolor/` — approved KaTeX problem (same BASE_COMMIT)
8. `Olympus/approved-problems/feature-request/katex-multicolumn/` — approved KaTeX problem (same BASE_COMMIT)

---

## IMPORTANT RULES
- **NEVER add comments** to solution.patch or test.patch
- **NEVER add dead code** — every function must be used
- **Match KaTeX repo style exactly** — naming, patterns, error handling
- **Every testable behavior in tests MUST be mentioned in meta.md** — no surprise tests
- **feedback.md** must be updated after every iteration
- **eval-results.md** tracks per-agent data (agent name, verdict, message count, tests failed)
