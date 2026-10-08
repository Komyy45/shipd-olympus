# USER RUNBOOK - authoring a problem end to end

What YOU type, what the agent does, and what only you can do. Written for speed and quality
together: the fast path is the high-quality path, because almost all of the time lost in this
pipeline is spent re-doing work that a cheaper check would have caught first.

The three skills split the job: **`olympus-author`** builds a bundle, **`olympus-pipeline`** drives it
through the platform, **`olympus-review`** reviews someone else's. Never mix them.

---

## Stage 0 - PICK. Ten minutes here saves a week.

```
/olympus-author  new problem, find a repo
```

or name one: `/olympus-author  new problem on <owner/repo>`.

The agent runs the pre-pick gates. **Let a dead pick die here.** A pick killed at this stage costs
minutes; the same pick killed at the Auto Review scope gate costs a full authoring cycle.

What kills a pick, in the order it gets checked:

| Gate | Dead if |
| --- | --- |
| speed / run budget | any build step; suite >60s; `mechanical time in a run` >450s. Target: no compiler, <=30s suite, 15-min agent run |
| stars | outside 500-2000, or flagged "heavily used" |
| licence | no License button on GitHub = drop, no argument |
| quota | >=6 submissions on that repo already (ours), or the repo is in SATURATED-REPOS.md |
| exclusivity | a public PR - ANY state, draft included - whose DIFF touches your core files |
| maintainer philosophy | the feature class was declined or already shipped post-base |
| dedup | the same repo+feature exists in `problems/`, `rejected/`, or the approved dirs |

**Your judgement call:** is this a DOING problem (wiring, composition, ordering, preservation) or a
KNOWING one (transcribe a public spec)? Knowing-problems are solved first-draft-correct by modern
agents and cannot be made hard fairly. Push back if the agent proposes one.

---

## Stage 1 - DESIGN. No code until DESIGN.md exists.

The agent writes `DESIGN.md` and stops at a gate. Read these four lines and nothing else matters yet:

1. **Traps:** 3+, INTERDEPENDENT (fixing one surfaces another) and MISDIRECTING (the failing test
   does not reveal the cause). A single self-revealing trap is a too-easy reject.
2. **Scope:** >=4 files, >=500 effective LOC target (floors are 2 and 250).
3. **Every tested behaviour is stated in the description**, with at most one codebase-inferable
   requirement.
4. **Predicted rate ~10%**, not 35%. Design at the hard edge; the fairness clarification that almost
   every batch forces will raise it.

Say "go" and it builds.

---

## Stage 2 - BUILD. Everything is verified locally before the platform sees it.

You type nothing during this. The agent produces the five files and must clear all of these before
pushing anything - if it offers to push without them, stop it:

```bash
./test.sh new                       # reference passes every new test
./test.sh base                      # no regressions
for i in 1 2 3; do ./test.sh new; done     # flakiness, identical 3x
for i in 1 2 3; do ./test.sh base; done
python ../scripts/leak_scan.py problems/<name>                       # exit 0
python ../.claude/hooks/effective_loc_check.py <...>/solution.patch  # human-effective >= 450
```

plus the apply-order matrix on a clean clone: base+test = new FAILS / base PASSES; +solution = both
PASS; reverse order = both PASS; both patches reverse-apply leaving 0 dirty files.

**Why this is the fast path:** every one of these failing on the platform costs a check you then pay
for twice. Locally they cost seconds.

---

## Stage 3 - CREATE AND PUSH

Create the challenge (UI, or `olympus problems create`), then:

```bash
olympus problems edit <id> --test-patch test.patch --solution-patch solution.patch --dockerfile Dockerfile
python ../scripts/pipeline/push_description.py <id> problems/<name>/meta.md
python ../scripts/pipeline/parity.py <id> problems/<name>        # must say PARITY OK
```

Two traps that have both bitten:

- The README's `--test-patch-file` spellings are WRONG and a wrong flag is **not an error** - it
  reports "No fields to update" and changes nothing. Verify with parity, never with the success line.
- **Never** push meta.md with `--description-file`: it uploads the YAML frontmatter and the `# Title`
  heading into the problem statement the solver reads. `push_description.py` strips and refuses.

---

## Stage 4 - THE CHAIN

```
/olympus-pipeline <id>
```

It measures the band first (refusing to spend on a 0% or too-easy bundle), then runs the seven checks
ONE AT A TIME in the mandatory order, gating each on its full rubric and stopping at the first that
is not green:

**verifyFairness -> solutionQuality -> descriptionQuality -> taskQuality -> verifyTests +
verifySolution + verifyFlakiness.**

A PASS verdict is not the bar:

| Check | Green means |
| --- | --- |
| verifyFairness (UI "Test Quality") | zero coverage suggestions, every requirement `covered: yes`, zero unfair, zero test `concerns`, and no criticising `qualityCheck` note |
| solutionQuality | 3/3 with `issues: []` - no minors |
| descriptionQuality | `comments` EMPTY, zero majors/minors/unanchored, no formatting detections |
| taskQuality | 0 fail, 0 uncertain |

When it stops, the agent fixes that one thing, re-pushes, re-runs parity, and starts the order again.
**Do not let it "note the failure and continue"** - everything after a failure is paid for twice.

---

## Stage 5 - THE UI-ONLY TAIL. This part is yours.

The CLI cannot trigger these (server errors, verified). In the web UI, in this order:

1. **Prechecks** - fix everything except MEDIUM/LOW under "description contains only necessary
   information".
2. **Scope Gate** - a failure here is TERMINAL. Abandon the pick; do not iterate, do not contest.
3. **Rollout: 10 Novas.** Avoid the `full` preset - it is 6 Nova + 2 Orion + **2 Vega solvers**.
4. **FP check** - run it even when the batch looks easy.
5. **Auto Review, 2-3 times** - ~70% blocker coverage in one run, ~97% in three. Fix the UNION.

Then bring the results back:

```
/olympus-pipeline <id> status        # read-only, spends nothing
```

---

## Stage 6 - TUNE or RECOVER

### Too easy, or FP findings exist

```
/olympus-pipeline <id> tune
```

**and paste the full per-run report with it.** This is a required input: the CLI carries NO
false-positive data - no per-run verdict, no panel notes, no dissents. The criterion is LABELLED "No
false positives", which is its NAME, not its verdict; an agent reading CLI output alone has already
reported "no FPs" while findings existed.

What it then does, in order:

1. **Every Auto Review finding first** - they touch the same tests, so fixing them first is one edit
   and one re-price instead of two.
2. **Every false positive, completely** - in the TESTS where possible (a test-only fix lets the
   platform RE-EVALUATE the runs you already paid for; a description change forces a fresh rollout).
   **Even if closing them all lands at 0%.** Never leave one open to protect a passer.
3. **Re-price by replay**, then: in band -> stop. Still too easy -> resolve dissents one at a time
   until it is. 0% -> recover.

### Unsolvable

```
/olympus-pipeline <id> recover
```

Removes hard FEATURES until ~30%. **Removing tests alone is invalid** - it leaves the requirement
promised and unenforced, which is missed coverage now and a false positive later. A removal takes the
whole feature: description first, then that feature's tests, then its implementation.

Before any removal the agent must exhaust: re-shape the discriminating input, narrow the assertion,
split the test, **swap which run passes** (another run may be blocked by something cheaper), fix the
reference instead, re-scope the sentence.

---

## What ONLY you can do

- `olympus auth login` (opens a browser)
- prechecks, Scope Gate, rollouts, Auto Review re-runs - all UI
- **paste the per-run report / FP panel notes** - the single most valuable thing you provide
- approve a description edit (it forces a fresh rollout)
- decide a mode switch, and decide when a pick is dead

## The five habits that make it fast

1. **Pick a repo you can test in seconds.** No compiler, tiny suite. Everything downstream inherits it.
2. **Fix in the tests, not the description** - re-evaluation instead of a fresh rollout.
3. **Price by replay before pushing.** Adding a test, removing a feature, resolving a dissent: all
   measurable locally against the stored agent patches, for free.
4. **Never re-run a fresh check**, never trigger a running one, never `checks run-all`.
5. **Record every round** in `feedback.md` and `eval-results.md`. A round you did not record gets
   re-litigated, and re-litigation is where batches die.

## The five that make it high quality

1. Fairness greened out - **no excuses**, including the quality notes.
2. solutionQuality 3/3, no minors. descriptionQuality zero comments.
3. Every FP closed completely; the only lever that raises solvability is feature removal.
4. The description field holds the description only.
5. Every described behaviour has a test; every test traces to a described behaviour.
