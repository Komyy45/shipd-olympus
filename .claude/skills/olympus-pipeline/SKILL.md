---
name: olympus-pipeline
description: Drive an ALREADY-AUTHORED Olympus submission through the platform pipeline, tune it from a landed batch, or recover an unsolvable one - parity check, local gates, then the quality checks one at a time in the mandated order with hard gates, then the UI-only tail. Modes are selected by the argument after the challenge id - "tune"/"fp" (fix every AUTO REVIEW finding FIRST, then every false positive, re-price, and resolve judge dissents only while still too easy and only while a passer survives), "recover"/"0%" (remove hard features until ~30% solvable), "status" (read-only). Use when the user says "run the pipeline", "run the checks", "/olympus-pipeline", "green out the checks", "push and re-run", "fix the fairness gap", "fix the solution quality issue", "fix the false positives", "solve the judge dissents", "it is too easy", hands over an agent batch, asks to "make it easier" or "make it solvable", or names a challenge id to iterate on. This skill does NOT author problems - for building a new bundle use olympus-author. Every fix it makes follows the doctrine in the authoring repo's Instructions/ folder, which is the main reference while fixing. The runners ship WITH this skill (set OLY=~/.claude/skills/olympus-pipeline), so it works from any repo.
---

# Olympus Pipeline Runner

Takes a bundle that already exists and gets every platform check green, in order, without wasting a
token. Authoring is a separate job (`olympus-author`); this skill never invents a feature, a test or
a description clause on its own initiative - it only changes artifacts when a CHECK demands it.

Requires `@shipd-ai/olympus-cli` installed and logged in: `olympus auth status`. If it is not logged
in, stop and tell the user to run `olympus auth login` (it opens a browser; it is theirs to run).

## `Instructions/` IS THE MAIN REFERENCE WHILE FIXING

Every fix this skill makes must align with the doctrine in `Instructions/` - its rules, its methods,
its precedents. The chain tells you WHICH check is unhappy; `Instructions/` tells you HOW that class
of problem is correctly fixed. A fix with no basis there is one you invented.

```bash
INS=/e/shipd-main/Instructions      # the authoring repo's doctrine library
```

(This skill is installed globally, so `Instructions/` is not necessarily in your working repo. Point
`INS` at the authoring repo. If the bundle came from elsewhere and that library is unavailable, say
so rather than improvising - the rules below are a summary of it, not a replacement.)

**Precedence, highest first:** platform-stated criteria from `olympus runs view` -> CLAUDE.md dated
admin updates -> `$INS/<file>` -> this skill's summaries. Older `Instructions/` files still carry
pre-sprint bands (Mars <=30% / Olympus <=20%) - take their METHOD, take the NUMBERS from the top two.

**Read by symptom, not cover to cover** (the folder is ~546k tokens):

| The check says | Read |
| --- | --- |
| fairness: coverage suggestion / partial requirement | `$INS/TESTS.md`, `$INS/FALSE_POSITIVES.md` |
| fairness: a criticising `qualityCheck` note | `$INS/TESTS.md` (assertion strength), `$INS/PRINCIPAL-REVIEWER-RUBRIC.md` |
| solutionQuality: any issue | `$INS/SOLUTION.md`, `$INS/olympus-common-mistakes.md` |
| descriptionQuality: comments / minors / formatting | `$INS/DESCRIPTION.md` (human-voice + ASCII rules) |
| taskQuality: a failed or uncertain criterion | `$INS/RULES.md`, `$INS/OFFICIAL-RUBRIC.md` (the cited code) |
| Auto Review finding | `$INS/AUTO-REVIEWER.md`, then the code in `$INS/OFFICIAL-RUBRIC.md` |
| a false positive | `$INS/FALSE_POSITIVES.md`, `$INS/TESTS.md § FP Check` |
| batch too easy | `$INS/HARDENING.md` (surviving traps), `$INS/TOO-EASY.md` (dead classes) |
| batch unsolvable | `$INS/HARDENING.md` (fair re-hardening), `$INS/KNOWLEDGE.md` (agent blind spots) |
| Docker / harness | `$INS/DOCKER.md`, `$INS/TESTS.md` (JUnit, build-failure fallback) |
| anything a reviewer cited by code (P6, T3, S4) | `$INS/OFFICIAL-RUBRIC.md` - look the code up, do not guess |

**Cite it.** Name the file in the `feedback.md` entry for the round (`per HARDENING § re-hardening`,
`OFFICIAL-RUBRIC T5`). It makes the next round auditable and stops the same fix being re-litigated.

## Runner location - set this first, works from any directory

The runners ship WITH this skill, so the pipeline works in any repo, not just the authoring one:

```bash
OLY=~/.claude/skills/olympus-pipeline      # every command below uses $OLY
```

Put that line at the top of any shell session driving a submission. One repo-local exception:
`.claude/hooks/effective_loc_check.py` is part of the AUTHORING repo, not this skill - run the LOC
gate from that repo, or skip it when the bundle was built elsewhere.

## Invocation modes

The argument after the challenge id selects the job:

| Invocation | What it does |
| --- | --- |
| `/olympus-pipeline <id>` | the default: parity, local gates, then the ordered chain (steps 0-3) |
| `/olympus-pipeline <id> tune` **+ the full per-run report pasted in** | **step 5c** - fix every AUTO REVIEW finding FIRST, then every false positive, re-price, and only if it is still too easy resolve judge dissents one at a time until the rate is in band while a passer survives. Falls through to recovery if anything hits 0%. **The per-run report is a REQUIRED INPUT** - the CLI cannot produce it (also `fp`, `tune-from-batch`) |
| `/olympus-pipeline <id> recover` (also `0%`, `make it easier`) | **step 5b** - a below-band batch: remove hard FEATURES until the rate reaches ~30%, then run the chain |
| `/olympus-pipeline <id> status` | read-only: `python "$OLY/scripts/pipeline/report.py" <id> <problem-dir>` - artifacts, all four gate rubrics, readiness, the FP roll-up, Auto Review bands, the rollout table and the open items. Triggers nothing |

Every mode ends the same way: once the artifacts are final, run the ordered chain from step 1.

## THE ORDER. RESPECT IT. NO BREAKING IT.

1. **verifyFairness** (the UI's **Test Quality**)
2. **solutionQuality**
3. **descriptionQuality**
4. **taskQuality**
5. **verifyTests + verifySolution + verifyFlakiness** together
6. **prechecks**
7. **Scope Gate** - the last gate before rollouts, never earlier
8. **rollout** (10 Nova), then the **FP check**
9. **Auto Review**, 2-3 times, fix the UNION of blockers

**This order is MANDATORY and has no exceptions.** Not "a good default", not "unless something else
is convenient". Specifically:

- **Never reorder.** Not to fill waiting time, not because a later check looks cheap, not because a
  later one is already stale and sitting there.
- **Never skip ahead.** A check does not start until every check before it in the list is GREEN.
  While an earlier one is running, you WAIT - you do not start a later one in parallel.
- **TRIGGER EACH CHECK EXACTLY ONCE. RE-FIRING IS FORBIDDEN - EVERY RUN COSTS MONEY.** Never
  retry a trigger in a loop, never re-fire because the CLI output looked like a failure (it may
  still have landed), never re-run a check to "refresh" it. Confirm a trigger by READING state,
  which is free. If the state never changes after ONE trigger, STOP and report - a human decides.
- **ACT ONLY ON A FINISHED CHECK.** `running` / `pending` is not a result: there is nothing to
  judge and nothing to fix, so WAIT. Never treat in-flight as a failure, and never re-trigger to
  hurry it. `run_chain.sh` exits 6 (PAUSE) in that case; re-run it later and it picks up exactly
  where it left off, skipping everything already green.
- **Never batch.** No `checks run-all`, no firing the three AI checks together. One at a time.
- **STOP AFTER EVERY STAGE AND CHECK IT.** Read the verdict AND the rubric for that stage before
  triggering the next one. Do not queue the next check "while this one finishes", and do not let a
  chain run on past a failure - everything after it is paid for against a bundle that already needs
  an edit.
- **A FAILING CHECK IS A FULL STOP. SKIPPING PAST ONE IS FORBIDDEN.** Never note a failure and keep
  going, never "come back to it later", never run the rest to collect more findings first. FINISH
  THAT CHECK COMPLETELY - fix it, push, re-run parity, and bring that same stage to GREEN - before
  any later stage is triggered.
- **EVERY EARLIER STAGE IS RE-VERIFIED BEFORE EVERY LATER TRIGGER.** Gating only the current stage is
  not enough: a stage that passed can regress, because a mid-chain push stales it or a later edit
  invalidates it. `run_chain.sh` re-checks the whole set of already-green stages before each new
  trigger (`all 3 verified green`) and ends with a FINAL SWEEP proving all seven are green and fresh
  AT THE SAME TIME. Green stage-by-stage is not the same as green together, and only the second one
  counts.
- **An unreadable state is not a green light OR a red check.** Network and auth failures exit 5 with
  their own message; the chain stops (never proceed on unknown state) but does not pretend a check
  failed. Reads are retried 3x before that.
- **After ANY artifact change, go back to the top of the order.** Re-read state and re-run whatever
  that push staled, in this same sequence. A fix does not let you resume where you left off.
- **The only thing that skips a check is FRESHNESS**, read from state - never a judgement call that
  it "should still be fine".
- **Recovery (step 5b) runs BEFORE the order, not inside it.** Get the rate into band first, then
  start at step 1 with the whole sequence.

Mechanical checks come LAST because the three AI checks are the ones that force artifact edits, and
every edit stales the mechanical ones - running them early means paying for them twice. Prove those
three locally first (step 2) so the platform run only confirms what you already know.

`"$OLY/scripts/pipeline/run_chain.sh"` encodes this order and stops at the first gate that is not green.
Use it rather than triggering checks by hand; if you must trigger manually, follow the same sequence.

## The bars. A "PASS" verdict is not the bar.

| Check | Bar |
| --- | --- |
| verifyFairness | `coverageSuggestions` EMPTY, every `requirements[].covered` == `yes`, `unfairTestCount: 0`, no test with `concerns`, **and no per-test `qualityCheck` note that reads as criticism** |
| solutionQuality | `code_quality` 3 AND `solution_comprehensiveness` 3 AND `issues: []` - no minors |
| taskQuality | `fail_count: 0` AND `uncertain_count: 0` |
| descriptionQuality | **`comments` EMPTY** AND `verdictBasis.majors` 0 AND `.minors` 0 AND `.unanchoredFormattingDetections` 0 AND no `formattingChecks.*.detected` |
| the rest | PASS |

**AND, ON EVERY CHECK: ZERO ADVISORIES. A MINOR IS A DEFECT.** Any comment, issue, suggestion,
warning, finding or concern - at any nesting depth, on any check, with any severity label - stops the
chain. So does any of `majors` / `minors` / `unanchoredFormattingDetections` / `fail_count` /
`uncertain_count` / `unfairTestCount` above zero. "PASS with a minor" is NOT a pass: the platform's
own label for it is advisory, but ours is unfixed. `state.py` walks the WHOLE payload of every check
for these, so an advisory under a key nobody anticipated still blocks - hand-written rubrics cover the
four graded checks, this covers everything else, present and future.

Data-bearing lists (`requirements`, `tests`, `criteria`, `coveringTests`) are deliberately exempt:
they are content, not criticism. Verified on a clean bundle - all seven still green - and against
synthetic payloads: one comment, a lone `minors: 1`, a low-severity issue, a coverage suggestion, and
a warning nested three levels deep each block correctly.

**Fairness must be greened out. No excuses.** "Closing it would make the task unsolvable" is not an
exemption - see step 5.

## Step 0 - identify and read state. NEVER trigger before reading.

```bash
olympus auth status
python "$OLY/scripts/pipeline/state.py" <challenge-id>        # status + staleness + all three gates
```

**HARD RULE: no `checks run` without reading that check's state first.** `running`/`pending` means it
is already going (a second trigger double-spends) - wait. `completed` + `stale: false` means fresh -
SKIP. Only `completed` + `stale: true` earns a trigger. Read state AFTER triggering too: a trigger
whose CLI output looks like a failure may still have landed.

Staleness is per-input: a `--solution-patch`-only push leaves verifyFairness fresh; a `--test-patch`
push stales it. Never assume "a push stales everything".

## Step 1 - parity. Hard gate, run before spending anything.

```bash
python "$OLY/scripts/pipeline/parity.py" <challenge-id> <problem-dir>
```

Exit 1 means the platform holds different bytes than local - often a whole revision behind, while
every readiness row says only "stale". Push the intended version and re-run parity until IDENTICAL:

```bash
olympus problems edit <id> --test-patch test.patch --solution-patch solution.patch \
  --dockerfile Dockerfile
```

Push the DESCRIPTION with its own tool, never with `--description-file` (see the hard rule below):

```bash
python "$OLY/scripts/pipeline/push_description.py" <id> <problem-dir>/meta.md
```

The real flags are `--test-patch` / `--solution-patch` / `--dockerfile` (the README's `-file`
spellings are wrong, and a wrong flag is not an error - `problems edit` reports "No fields to update"
and changes nothing). ALWAYS verify a push with parity, never by the success line.

### HARD RULE: the description field holds the DESCRIPTION ONLY. Nothing else.

**Never push `meta.md` raw with `--description-file`.** That flag uploads the file WHOLESALE, and
local meta.md carries YAML frontmatter and a title heading. Every one of those belongs to a SEPARATE
platform field, and pushing them puts authoring metadata inside the problem statement the solver
reads.

What must NOT appear in the description: `---` frontmatter fences, `Title:`, `Repository:`/`Repo:`,
`Language:`, `Issue:`, `Commit:`/`BASE_COMMIT:`, `Category:`, `Difficulty:`, `Tier:`, `Shape:`,
`Author:`, `URL:`/`GitHub:`, the `# Action-verb ...` heading, and any trailing authoring note. What
it DOES hold: the plain prose a solver reads, starting at the first real sentence.

Use the pusher. It strips frontmatter and the heading, REFUSES when anything metadata-shaped
survives, pushes only the body, and reads the version back to confirm:

```bash
python "$OLY/scripts/pipeline/push_description.py" <id> <problem-dir>/meta.md --check   # validate only
python "$OLY/scripts/pipeline/push_description.py" <id> <problem-dir>/meta.md           # strip, push, verify
```

`parity.py` also scans the platform's stored description and reports any frontmatter fence, heading
or metadata line it finds, so a bad push made earlier is caught before you spend a check on it.

## Step 2 - local gates, so the mechanical checks are a formality

In the worktree, with the solution applied:

```bash
./test.sh new                                # reference passes every new test
./test.sh base                               # no regressions
for i in 1 2 3; do ./test.sh new; done       # flakiness: identical 3x
for i in 1 2 3; do ./test.sh base; done
python "$OLY/scripts/leak_scan.py" <problem-dir>    # exit 0, identifiers included
python .claude/hooks/effective_loc_check.py <problem-dir>/solution.patch   # human-effective >= 450
```

Apply-order matrix on a clean clone at BASE_COMMIT: base+test = new FAILS and base PASSES; +solution
= both PASS; reverse order = both PASS; both patches reverse-apply leaving 0 dirty files;
`--output_path <a directory>` exits nonzero.

Then price the bundle:

```bash
"$OLY/scripts/pipeline/replay.sh" <problem-dir> <clean-clone-dir>     # per-run failures + RATE n/10
```

## Step 3 - run the chain

```bash
"$OLY/scripts/pipeline/run_chain.sh" <challenge-id>
```

**The chain measures the band AUTOMATICALLY before it spends anything.** Its first action is
`state.py <id> --gate-band`, which reads the freshest rollout and stops the run when the bundle is
out of band:

| Band verdict | Chain does | Because |
| --- | --- | --- |
| `ok` | proceeds | the rate is measured and inside the band |
| `unsolvable` | STOPS, exit 3, tells you to `recover` | seven checks against a task no agent can solve are seven checks that must be paid again after the fix |
| `too_easy` | STOPS, exit 3, tells you to `tune` | same reasoning: the bundle has to change, so every check would be re-run |
| `unmeasured` | proceeds, says the rate is unknown | nothing has rolled out yet; the checks are still worth running |

You never have to remember to check solvability - the chain will not run past a 0% bundle. Check it
on its own any time with `python "$OLY/scripts/pipeline/state.py" <id> --gate-band` (exit 3 unsolvable,
exit 4 too easy).

### Measure the band CONTINUOUSLY, on the LATEST batch - not once at the start

The band is not a thing you check at the beginning and forget. **Re-measure after every change that
can move it**: a test added, an assertion strengthened, a discriminator introduced, a feature
removed, a description reworded - anything that touches `test.patch` or the description.

**"The latest batch" means every run on the CURRENT VERSION - which is not the same as the newest
batchTag.** Rollouts launched at different times still count together as long as the version has not
changed between them, and scoring only the most recent one is simply wrong. Measured on a real
submission: the non-stale set was 10 runs across TWO batches twenty minutes apart, 2 passing. Scoring
the newest batchTag alone gives 2/6 = 33%; the correct set gives 2/10 = 20%. Thirteen points, enough
to read a bundle as over the ceiling when it is comfortably inside it.

So the measured set is: **every non-stale run, no matter which batch or when it ran** - never one
batchTag, never mixed with stale runs from an older version. `state.py` selects on staleness for
exactly this reason and prints the spread (`across 2 batch(es) on this version`) so the distinction
is visible rather than assumed.

The moment you push, every stored rollout goes stale and the platform's rate stops describing the
current bundle, so `--gate-band` reports `unmeasured` rather than a number that is no longer true. In
that window the live number is the LOCAL REPLAY against the stored agent patches:

```bash
REPLAY_LOG=/tmp/replay.log "$OLY/scripts/pipeline/replay.sh" <problem-dir> <clean-clone-dir>
python "$OLY/scripts/pipeline/state.py" <id> --gate-band --replay-log /tmp/replay.log
```

With `--replay-log` the gate falls back to the replay when the platform's rollout is stale and says
so in the output (`local replay 2/10 = 20% (platform rollout is stale)`), applying the same verdicts:
0 passing is `unsolvable`, over the ceiling is `too_easy`. Treat that as the working number until a
fresh batch or a re-evaluation replaces it - and remember a test-only change can be RE-EVALUATED
against the existing runs, which is what makes measuring this often affordable at all.

State-first (skips fresh, waits on in-flight, triggers only stale), runs the order above, and
**STOPS AFTER EVERY STAGE TO CHECK IT** - not only at the three graded ones. Exit 3 = a stage is not
green and its finding is printed; exit 4 = a trigger would not start.

**A stage is green only when ALL of these hold:** completed, `stale: false`, `verdict` is PASS, and
for fairness / solutionQuality / taskQuality the full rubric bar as well. A PASS verdict that misses
the rubric is NOT green, and a stage that is not green stops the chain.

**Why stopping matters more than finishing:** every check after a failure is spent against a bundle
that is already known to need an edit, and the edit stales them all again. Letting the chain run on
is paying twice for the same checks. One stage, one verdict, then decide.

Check any single stage on its own the same way the chain does:

```bash
python "$OLY/scripts/pipeline/state.py" <id> --gate-check <checkKey>    # exit 3 when not green
```

Run it in the background and watch the log rather than polling. After every abort: fix, push, re-run
parity, run the chain again.

## Step 4 - closing a fairness gap

The suggestion names an `area`, a `gapKind` (usually `not_discriminating`), the `requirement` it
traces to, and whether it would be `Prompt-stated` if added.

1. **Write the test it asks for** and confirm the reference passes it.
2. **PRICE IT BY REPLAY** (`replay.sh`) BEFORE pushing. Most of these ask for instrumentation of an
   already-stated requirement and cost nothing - measured: an object-mode no-SQL assertion and a
   no-SQL-across-every-rejection-family test were each passed by 10 of 10 stored runs.
3. Keeps a passer -> push and re-run the chain. Kills the only passer -> step 5.

### Quality notes count too. Fix them, do not waive them.

Every test in the fairness payload carries a `qualityCheck` note, and those notes are part of the
bar. Read all of them, do not skim the summary:

```bash
python "$OLY/scripts/pipeline/state.py" <id> --notes     # overall + every per-test qualityCheck, verbatim
```

Anything that reads as criticism must be FIXED in the tests: overfitting, coupling to the reference
implementation, brittleness, a weak or tautological assertion, pinning exact error-message text,
hidden setup, ordering or timing dependence, redundancy, or a note saying a wrong implementation
"could still pass". The standard is high quality everywhere, not merely "fair enough to pass" - a
note is the reviewer telling you a test is weaker than it looks, and it becomes a finding later.

Fix by strengthening the test, never by deleting it: replace a weak assertion with an exact expected
value, swap a message-text match for a substring of 1-3 stable keywords plus the exception type, add
the input that actually discriminates the wrong implementation. Then re-price by replay, because a
strengthened assertion can cost a passer exactly like a new test can.

`state.py` fails the fairness gate on any flagged note and prints it. The `overall` prose is
INFORMATIONAL only and is never scanned: it enumerates what it CLEARED ("No tests pin error-message
text ... it is not hidden setup"), so keyword-matching it produces false blocks - verified.

Expect NEW gaps on re-runs with no artifact change: the checker RE-DERIVES its requirement list every
run and the granularity moves (23, 24, 25, 30, 31, 33 requirements all seen on one submission).
`solutionQuality` is nondeterministic too - it raised a HIGH issue on a byte-identical patch it had
already scored 3/3. A green gate is a snapshot, not a property.

### descriptionQuality must be greened out with NO COMMENTS. It is a graded gate, not a formality.

The chain used to wave this one through on a PASS verdict alone, and that is exactly how a bot
comment survives into a submission. The payload carries a rubric and every part of it has to be
clean:

- **`evaluation.comments` must be EMPTY.** Each entry is a reviewer note on the prose. Fix what it
  says; mark one resolved only when it is demonstrably wrong, and say why.
- **`evaluation.verdictBasis`**: `majors` 0, `minors` 0, `unanchoredFormattingDetections` 0. A minor
  is still a defect here - there is no "passing with minors" for the description.
- **`evaluation.formattingChecks`**: no entry with `detected: true`. These are the AI-slop signals -
  hard wrapping at a fixed column, header scaffolding, and the rest of the detector's list.

```bash
python "$OLY/scripts/pipeline/state.py" <id> --gate-description    # exit 3 unless all of the above hold
```

Description comments are cheap to ignore and expensive to leave: they are what turn into environment
blockers and Test Fairness findings once rollouts start. Green it before anything downstream runs.

Fixing them means editing meta.md, which stales the test-side checks and forces a fresh rollout - so
do it EARLY, in the same pass as any other prose change, never as a late touch-up.

## Step 5 - when coverage collides with solvability

The coverage goes IN. The task gets EASIER by losing a hard FEATURE. Never delete a test to raise the
rate: the promise survives in the description with nothing enforcing it, which is exactly what
produces missed coverage and a false positive later.

**Remove a feature in this order, skipping no step:**

1. **DESCRIPTION first** - take the promise out of the prose. While the sentence stands, the
   requirement exists and must be covered. **Re-read the exact sentence before concluding it is not
   promised** - a removal justified against the wrong sentence is how a described behaviour gets
   broken. (Measured: "windowed selection" was removed on the reasoning that the generator source is
   an entity, but the finding was about `Query.update(bulk=True)`, which the description promises for
   "queries that return a single entity" - a limited query is one. It had to be reverted.)
2. **TESTS second, minimal and strictly scoped to that feature.** Remove ONLY tests of the feature
   being removed. Never take out a test of a DIFFERENT feature because it is what a near-passing run
   trips over. Before deleting any test, name the feature it belongs to, confirm it is the one being
   removed, and confirm it is not the sole cover of any requirement
   (`requirements[].coveringTests` in the fairness payload).
3. **SOLUTION last** - remove the implementation so the reference holds nothing that is neither
   described nor tested.

Then RE-PRICE by replay and confirm a passer survives. If none does, remove the next-hardest feature.

**Solvability is a property of the BATCH, not of one favoured run.** When a needed test costs the
current passer, enumerate every run's failure set and look for a DIFFERENT run that already handles
the new test and is blocked by something cheaper to remove. That swap kept one submission solvable
twice.

## Step 5b - a 0% batch: recover to 30%, THEN run the pipeline

> **YOU CANNOT REMOVE TESTS ALONE TO FIX SOLVABILITY. That is not a valid move.**
>
> Deleting a test is not a lighter version of removing a feature - it is a different and invalid
> thing. The requirement stays PROMISED IN THE DESCRIPTION with nothing enforcing it, which produces
> exactly the two findings this pipeline exists to prevent: **missed coverage** (fairness reports a
> requirement whose covering tests are gone) and a **false positive** (the panel finds the agent that
> passed while violating it).
>
> A valid removal takes the WHOLE feature: **the promise out of the description, then that feature's
> tests, then its implementation** - all three, in that order. If the prose still promises it, the
> tests must still enforce it. There is no third option.
>
> This holds no matter how bad the rate is. **0% does not license a deletion; it licenses a smaller
> contract.** And before shrinking the contract at all, work the step 4b ladder - re-shape the input,
> narrow the assertion, split the test, swap which run passes, fix the reference, re-scope the
> sentence.

When the user hands over an agent batch that came back **0% (or any rate below the band)**, the job
is to make the problem EASIER by removing hard FEATURES until it reaches **~30%**, and only then run
the pipeline from step 1. Target 30%; never cross the 40% ceiling, because too-easy rejects exactly
like unsolvable.

1. **Pull the batch** - no UI zip needed, the CLI can rebuild it:

   ```bash
   python "$OLY/scripts/pipeline/fetch_batch.py" <id> <problem-dir>        # solutionPatch + testLog + run.json
   python "$OLY/scripts/pipeline/fetch_batch.py" <id> <problem-dir> --all  # + trajectory + workspaceDiff
   ```

   There is no whole-batch download command; artifacts come one run and one key at a time, and the
   `evaluation` key is server-broken, so the verdict data is synthesized into `run.json` from
   `runs view --json` (verdict, summary, agentMessages, filesModified, solutionLOC). The full
   per-judge evaluation and the FP panel notes are NOT in the CLI at all - those are UI-only.

   Then diagnose it:

   ```bash
   python "$OLY/scripts/analyze_batch.py" <problem-dir>/agent-runs [--surfaces features.json]
   ```

   Read the verdicts FIRST and discount the no-signal runs - `FAIL_TEST_MISMATCH`,
   `agent_blame_unfair`, a dirty baseline, an environment blocker. A 0% made of blocked runs is an
   environment bug, not a difficulty problem, and removing features would be repairing the wrong
   thing. Also check `description_clear` and `tests_deterministic`: a false there outranks every
   number and gets fixed first.

2. **Price the current suite** on a clean clone at BASE_COMMIT:

   ```bash
   REPLAY_LOG=/tmp/replay.log "$OLY/scripts/pipeline/replay.sh" <problem-dir> <clean-clone-dir>
   ```

3. **Write the feature map.** `features.json` maps each failing test to the FEATURE it belongs to,
   named after the description sentence that promises it. **Do not skip this step.** Without a map
   every "feature" is a single test, and removing a single test is precisely the rate-chasing
   deletion the rules forbid - it leaves the promise in the description with nothing enforcing it.
   `solvability.py` prints a loud warning when the map is missing.

4. **Search for the cheapest removals:**

   ```bash
   python "$OLY/scripts/pipeline/solvability.py" /tmp/replay.log --features features.json \
       --target 30 --ceiling 40 --protect <test-or-feature-that-must-stay>
   ```

   It reports every candidate set with the rate it would produce and names the smallest set that
   reaches the target. `--protect` excludes anything that must survive (a false-positive
   discriminator the user requires kept, a feature a reviewer finding demanded).

5. **Remove the recommended feature(s)** using the step 5 order - DESCRIPTION first, then ONLY that
   feature's tests, then the SOLUTION.

6. **Re-replay and repeat 4-5** until the rate sits at or above 30% and at or below 40%. The
   printed rates are an UPPER bound: deleting a feature's tests frees exactly that much, while a
   reworded promise frees less. Never trust the projection as the final number.

7. **Then go to step 1** - parity, local gates, and the full chain. The batch that motivated the
   recovery is stale the moment the artifacts change, so the real rate needs a fresh batch; report
   the replayed rate as the prediction it is.

**Prefer the swap over the cut.** Before removing anything, enumerate every run's failure set and
look for a run that is blocked by something CHEAPER than what the current near-passer needs.
Solvability is a property of the batch, not of one favoured run, and that swap has twice avoided a
removal entirely.

## Step 5c - `tune`: Auto Review first, then FP-driven tightening

`/olympus-pipeline <id> tune`. Use when a batch has landed and the submission needs tightening rather
than rescuing. The two levers move the rate in OPPOSITE directions, and that is the whole method:

- **Adding a discriminator** (an FP fix, a resolved judge dissent) turns a passing run into a failing
  one. It drives the rate DOWN. This is how you come back from too-easy.
- **Removing a feature** frees blocked runs. It drives the rate UP. This is how you come back from
  unsolvable (step 5b).

**The invariant that governs every step: at least one agent must still pass.** Check it by replay
BEFORE pushing anything, never after.

### 0. THE PER-RUN REPORT IS A REQUIRED INPUT. The user pastes it with the tune prompt.

`tune` runs on evidence the CLI cannot fetch. The user supplies **the full per-run report** alongside
the prompt, and that report is the ONLY source of:

- **which passing runs were flagged as false positives, and why** - the panel's reasoning per run
- **judge dissents** - which judge disagreed on which run, and the argument they made
- the caveat behind a `warn` roll-up (dissent, unreviewable run, or inconclusive verdict)

Treat it as the authoritative input. What the CLI adds around it is the roll-up status, the rate, the
per-run message/file/LOC numbers and the verdicts - never the findings themselves.

**If the roll-up is not `pass` and no per-run report was pasted, STOP AND ASK FOR IT.** Do not start
editing tests, do not infer findings from failure lists, and never report "no false positives"
because you could not find any - `state.py <id> --fp` exists precisely to make that conclusion
impossible from CLI data alone.

When the report IS supplied, work it run by run: for each flagged run, name the requirement the agent
failed to meet, find the input that separates its implementation from a correct one, and add that
discriminator to the TESTS (step 1b). Keep a line per flagged run in `feedback.md` - finding, fix,
and the replayed cost - so the next round can see which discriminator closed which run.

### 1. Pull the batch and read where you stand

```bash
python "$OLY/scripts/pipeline/state.py" <id> --readiness      # FP verdict, Auto Review bands, rate, medians
REPLAY_LOG=/tmp/replay.log "$OLY/scripts/pipeline/replay.sh" <problem-dir> <clean-clone-dir>
```

Download each run's artifacts into `<problem-dir>/agent-runs/<Solver>_<Eval>_<N>/` so the replay has
patches to price against. The FP criterion reads `pass`, `warn` ("Passed with caveats" - a dissenting
judge, a run the panel could not review, or an inconclusive verdict) or a fail; the panel notes
themselves are not in the CLI payloads, so read them in the UI.

### 1a. FIX EVERY AUTO REVIEW FINDING **FIRST**, before any FP or dissent work.

**Auto Review comes first in this mode. Nothing else is touched until it is clean.** Its findings are
mandatory rather than advisory, they are independent of the rate, and they routinely demand the same
tests and prose that an FP fix would touch - so doing them first means one edit, one re-price, one
push instead of two rounds of each. The target is bands 3/3/3 with `issues: []`; nothing ships with
an open finding.

```bash
python "$OLY/scripts/pipeline/state.py" <id> --readiness    # bands, issue titles, and its createdAt
```

- **Check `createdAt` against your last push before acting.** A stale Auto Review describes the OLD
  bundle; fixing findings that a push already addressed burns a whole round. Verified: one round was
  nearly spent on findings that predated the push.
- **Re-run it 2-3 times and fix the UNION.** One pass finds roughly 70% of what it could (~91% at
  two, ~97% at three), so a single run invites a second revision request later.
- **Fix in the tests where the finding allows it** (step 1b) - the token rule applies here too.
- Auto Review is CLI-readable but NOT CLI-triggerable, and it reads rollout data, so it reports
  `stale` until a fresh batch exists. Re-running it is a UI action.

Only once Auto Review is clean do you move to the false positives.

### 1b. FIX WITHOUT TOUCHING THE DESCRIPTION WHENEVER YOU CAN. This is the token rule.

**A test-only fix can be re-evaluated against the EXISTING runs. A description change cannot.** The
agents in a landed batch solved the prompt they were given; edit that prompt and every stored run is
answering a different question, so the rate has to be re-measured with a FRESH ROLLOUT - the single
most expensive thing in this pipeline. Change only the tests and the platform can re-evaluate the
runs you already paid for (they come back labelled `re-eval`), which is a fraction of the cost.

So, for FP fixes and dissent resolutions, in order of preference:

1. **Add the discriminator to the TESTS.** Almost every FP is a missing discriminator - an input the
   suite never tried that separates the correct implementation from the one that passed. This is the
   default and it keeps the existing runs re-evaluable.
2. **Strengthen an existing assertion** in place, same reason.
3. **Edit the description ONLY when the ambiguity IS the defect** - two defensible readings of a
   sentence, and the agent took the other one. No test can fix that, so reword it, and accept that a
   fresh batch is now required. Say so explicitly when you do.

Never reword the prompt as a shortcut for writing the discriminator. If both routes would close the
finding, take the test route.

This is the opposite of the ordering in step 5 - and deliberately so. REMOVING a feature changes the
CONTRACT, so it must start in the prose (a promise with no test is missed coverage). CLOSING an FP
adds enforcement to a contract that already stands, so it belongs in the tests.

### 1c. THE CLI CANNOT LIST FALSE POSITIVES. Never conclude there are none from it.

**Verified by exhaustive probe: there is ZERO false-positive data at any depth of
`checks view --json` or `runs view --json`** beyond a single criterion carrying a `status` and a
one-line `detail`. No per-run FP verdict, no judge panel notes, no dissents, no list of which
passing run was flagged. There is also no `falsePositives` key in `dynamicChecks`, so a scan of the
checks finds nothing and that absence means NOTHING.

**The trap that has already produced a wrong answer:** the criterion is LABELLED
`"No false positives"`. That is its NAME, not its verdict. An agent reading the payload sees the
string "No false positives", finds no FP check anywhere, and reports there are none - while the
status field right next to it says `warn` and real findings sit in the UI.

```bash
python "$OLY/scripts/pipeline/state.py" <id> --fp     # exit 0 only when the roll-up is pass
```

| Roll-up status | What you may conclude |
| --- | --- |
| `pass` | the panel found no false positive. The panel NOTES are still UI-only |
| `warn` ("Passed with caveats") | a dissenting judge, a run the panel could not review, or an inconclusive verdict. **Findings may exist. READ THE UI.** |
| `fail` | findings exist. Read the UI |
| missing / no criterion | nothing has been reviewed yet - not the same as clean |

**In `tune` mode this is a hard stop, not a note.** The findings arrive as the FULL PER-RUN REPORT
the user pastes with the tune prompt (step 0). If the roll-up is anything but `pass` and that report
was not supplied, ASK for it before touching a single test. Never write "no false positives found" on the strength of CLI output, and never let an
empty search stand in for a clean result.

### 2. Fix EVERY false positive. This is not optional and not rate-dependent.

An FP means an agent passed WITHOUT meeting a stated requirement, so the defect is in the
ENVIRONMENT - the tests or the description - never in the agent. Fix by ALIGNING the two: add the
discriminator the suite is missing, or repair the ambiguous sentence that allowed the divergent
reading. One false pass invalidates the datapoint, so a clean FP is required to submit.

Fix them all even when the rate is already in band. Then re-price:

```bash
REPLAY_LOG=/tmp/replay2.log "$OLY/scripts/pipeline/replay.sh" <problem-dir> <clean-clone-dir>
```

### 3. Read the rate. STOP HERE if it is in band.

Read it only AFTER every FP is closed. The rate never decides which FPs get fixed; it decides only
what happens next.

| Rate after ALL FPs are closed | Do this |
| --- | --- |
| in band (>0%, at or under the ceiling) | **STOP. Do not touch judge dissents.** Go to step 4b/5 |
| still TOO EASY (over the ceiling) | continue to 3b |
| **0%** | **go to step 5b and remove a FEATURE until it is back to ~30%.** Do NOT reopen, weaken or revert any FP fix to get there |

### 3b. Only if still too easy: resolve judge dissents, one at a time

A dissent is a judge arguing a passing run should not have counted. Resolving one means adding the
discriminator that judge identified, which kills that run.

**Dissents are DISCRETIONARY - that is what separates them from FPs.** An FP is a defect and gets
closed no matter what it costs. A dissent is one judge's argument about a run that the panel let
stand, so you resolve it only as far as the rate needs and only where the point is real.

- **One at a time, cheapest first**, re-pricing by replay after each.
- **Stop the moment the rate enters the band.** Resolving every dissent because they are there is how
  a submission lands at 0% for no gain.
- **Don't resolve a dissent that would kill the last passer** - here, unlike with an FP, you may
  simply leave it. Pick a different dissent, or pair it with the step 5b feature removal so a passer
  survives.
- Resolve only dissents whose point is real. A dissent you disagree with, on a run that genuinely met
  the contract, is not a defect to fix - note it and leave it.

### 4b. EXHAUST EVERY FIX BEFORE REMOVING A FEATURE. Removal is the last resort.

**This ladder is about closing a finding MORE CHEAPLY - never about closing it partially.** It
applies when you are choosing HOW to write a discriminator, not whether to write it. An FP still gets
closed completely even if every rung fails; the ladder only decides whether the closure can be made
without collateral damage.

Feature removal is the escape hatch, not the convenient lever. The priority is always to FIX. When a
discriminator or an FP closure would take the last passer, work through all of these first, and only
after every one has genuinely failed does the contract shrink:

1. **Re-shape the input, not the requirement.** A discriminator usually has many possible inputs.
   Pick one that separates the wrong implementation from the right one WITHOUT demanding an
   additional capability nobody built. The failing detail, not the whole behaviour, is what the test
   must pin.
2. **Narrow the assertion to the part that actually discriminates.** Assert the one value that
   differs, not the whole structure around it.
3. **Split the test.** One assertion that nobody passes often hides three that most runs do pass and
   one they do not. Keep the three, and reconsider only the one.
4. **Check the OTHER runs first - swap the passer.** Solvability is a property of the batch. A
   discriminator that kills the current passer may leave a different run clean, and that run may be
   blocked by something far cheaper. Enumerate every run's failure set before concluding anything is
   impossible.
5. **Fix the reference instead**, when the finding is really about the solution rather than the
   suite. That costs no pass at all.
6. **Re-scope the sentence precisely** so the narrowed contract is still fully enforced by what
   remains - a smaller promise, not a removed one.
7. **Only now: remove the FEATURE**, description first, its tests only, then the solution.

Say which of these you tried when you do reach step 7. "It would have killed the passer" is not
sufficient on its own - the alternatives above have to have been attempted and reported.

### 5. If anything drove the rate to 0%, recover, then run the chain

Feature removal per step 5b: DESCRIPTION first, then only that feature's tests, then the solution;
re-price after each; stop inside the band. Then start the ordered chain at step 1.

**Recovery is automatic here too.** Re-run `state.py <id> --gate-band` after every change in this
mode, not only at the end. The moment it reports `unsolvable`, stop tightening and switch to feature
removal - do not keep resolving dissents hoping the next one balances out. The band check is the
same one the chain runs, so tune and chain cannot disagree about where the bundle stands.

**The whole loop in one line:** fix every AUTO REVIEW finding FIRST -> then close EVERY FP
completely, in the TESTS (description only if the ambiguity is the defect), accepting 0% if that is
where it lands -> re-price -> in band? stop : resolve dissents one at a time until it is -> 0%?
REMOVE A FEATURE until ~30%, never reopen an FP -> run the chain.

**The asymmetry that makes this work:** closing findings only ever drives the rate DOWN, and the only
thing that drives it UP is removing a feature. So findings are never traded against solvability -
they are all closed, and then the contract is sized to fit.

## Step 6 - closing a solutionQuality issue

**Change the SOLUTION ONLY.** A test or description edit to dodge a solution finding stales the
test-side checks already paid for.

**Mutation-prove the fix before pushing.** Write a scratch probe reproducing the reviewer's scenario
(never shipped - the submission is exactly five files), confirm it passes with the fix, then disable
ONLY your new call sites and confirm it fails with the exact symptom the finding described. Do NOT
`git stash` the source file: on a single-file reference that reverts the whole solution and every test
errors, proving nothing. Delete the probe before generating patches.

## Step 7 - the UI-only tail

As of 2026-09-13 these all return server errors from the CLI, so the user runs them in the web UI:

| Item | CLI status |
| --- | --- |
| prechecks (`checks run-prechecks`) | Server Error. Likely an arity bug: the CLI posts `stages: [4 stages]` to an action named `runPrecheckStage` (singular) |
| Scope Gate | no CLI path at all - zero scope-gate code in the package |
| rollout (`runs run`, custom AND `--preset`) | ConvexError |
| Auto Review (`--check=autoReview`) | ConvexError, and it reads rollout data so it is meaningless until a fresh batch exists |

Tell the user which remain and in what order. Warn that a stale Auto Review's findings describe the
OLD bundle - check its `createdAt` against the last push before acting on any of them.

For the rollout recommend Nova-only: `--preset full` is 6 Nova + 2 Orion + **2 Vega solvers**. Ten
Novas per batch, and accept the reading - 0/10 means fix it, 6/10 means fix it; re-running an
unchanged bundle for a luckier number is the most expensive habit available. Run the FP check even
when the batch comes back easy: if `passes - FP <= 5` the difficulty is well defined, so fix what FP
reports and re-evaluate the existing agents instead of buying a fresh batch.

## Bookkeeping, every round

Append to `<problem-dir>/feedback.md` a numbered entry with what the check said, what changed, the
measured price and the artifact md5s; keep `<problem-dir>/eval-results.md` current with the per-run
replay table and the check results. A round that is not recorded gets re-litigated later.

## Runners

| Script | Purpose |
| --- | --- |
| `"$OLY/scripts/pipeline/state.py" <id>` | status + staleness per check, all three gates, and the ordered re-run list. `--gate-check <key>` exits 3 unless that check is completed, fresh, verdict PASS and (where graded) rubric-clean; `--gate-fairness` / `--gate-solution` / `--gate-task` exit 3 when that gate is not green; `--fp` prints the FP roll-up and refuses to let its LABEL be read as a verdict (exit 3 unless the status is pass); `--gate-band [--replay-log PATH]` measures solvability/difficulty from the freshest rollout, falling back to the local replay when every rollout is stale (exit 3 unsolvable, exit 4 too easy); `--readiness` prints every readiness criterion incl. the FP verdict, the Auto Review bands and the rollout medians; `--notes` dumps `overall` plus every per-test `qualityCheck` verbatim; `--status <check>` prints one status; `--stale-only` prints just the list |
| `"$OLY/scripts/pipeline/parity.py" <id> <dir>` | download the platform version and compare md5 per artifact; exit 1 on any difference. Also scans the stored description for frontmatter fences, headings and metadata fields |
| `"$OLY/scripts/pipeline/fetch_batch.py" <id> <dir>` | rebuild the batch locally without the UI zip: loops `runs artifact` over every non-stale run and writes `<dir>/agent-runs/<label>_<runid>/`. `--all` adds trajectory + workspaceDiff, `--stale` includes older runs |
| `"$OLY/scripts/pipeline/report.py" <id> [<dir>]` | one-page status report: artifact md5s and test count, every check against its rubric, all four gate readings, readiness, the FP roll-up, Auto Review bands, the rollout table with per-run messages/files/LOC, and the OPEN ITEMS list. Read-only |
| `"$OLY/scripts/pipeline/push_description.py" <id> <meta.md>` | push the description BODY only - strips frontmatter and the title heading, REFUSES when any metadata line survives, verifies by reading back. `--check` validates without pushing |
| `"$OLY/scripts/pipeline/run_chain.sh" <id>` | the ordered, state-first, gated chain |
| `"$OLY/scripts/pipeline/replay.sh" <dir> <clone>` | price the current suite against every stored agent patch; prints per-run failures and RATE. Set `REPLAY_LOG=<path>` to also emit one `RESULT|run|pass\|fail|tests` line per run |
| `"$OLY/scripts/pipeline/solvability.py" <replay-log>` | search for the cheapest feature removals that lift a below-band batch to `--target` (default 30) without passing `--ceiling` (default 40). `--features map.json` for the real feature grouping, `--protect <substr>` to exclude anything that must stay, `--max-set N` to widen the search |
| `"$OLY/scripts/leak_scan.py" <dir>` | quest/grading/authoring vocabulary in the shipped five, identifiers included |
| `"$OLY/scripts/analyze_batch.py" <batch-dir>` | verdicts, SURFACE kill counts, cumulative cut pricing for a downloaded batch |
