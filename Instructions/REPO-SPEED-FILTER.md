# Repo speed filter

Pick repos you can iterate on in seconds. Run this before spending any effort on a
candidate, because it is the cheapest gate available and it removes most of the list.

**The binding number is the run budget: one agent run, environment setup through the last
test invocation, finishes inside 15 minutes.** Every gate below exists to serve that, and
a candidate that cannot hold the budget is discarded no matter how good the feature idea
is. Lightweight repo, no compiler, tiny suite, in that order.

Reference repo: `pallets-eco/croniter`. Everything below is calibrated against it.

## Run it

```bash
# Authoring runs from the task dir (Task N/) and the script lives one level up at
# the workspace root, so the path is ../scripts/ from there and scripts/ from the root.
python ../scripts/screen_repo.py <git-url-or-local-path>
python ../scripts/screen_repo.py worktrees/<repo> --run-tests    # also times the suite
python ../scripts/screen_repo.py worktrees/<repo> --budget       # times the install too
```

The script clones shallow when given a URL, measures, and prints a verdict per gate
plus one overall verdict. `--run-tests` projects the run budget with setup assumed at
90s; `--budget` measures the install instead of assuming it and is what you run on the
candidate you intend to keep.

## The gates

| Gate | GREEN | YELLOW | RED | What it stands for |
| --- | --- | --- | --- | --- |
| build step | none | n/a | any | a compiler between an edit and a test run |
| service harness imports | none | n/a | any | tests that cannot start what they need |
| direct dependencies | <= 5 | <= 30 | > 30 | install time and version churn |
| source lines | <= 15k | <= 60k | > 60k | whether an agent can hold it in context |
| source files | <= 300 | <= 1500 | > 1500 | navigation cost |
| checkout size | <= 50 MB | <= 250 MB | > 250 MB | clone and image build time |
| test suite wall time | <= 30s | <= 60s | > 60s | the cost of one iteration |
| env setup wall time | <= 120s | <= 180s | > 180s | what the image build pays once |
| mechanical time in a run | <= 300s | <= 450s | > 450s | setup plus 12 suite runs, against 900s |

The suite row used to read 60s green and 300s tolerated. It is now 30s and 60s, because
a solver invokes the suite around a dozen times in a run and 12 x 60s is twelve minutes
of pytest inside a fifteen minute budget. Anything over 60s is a reject.

Three of these are hard rejects on their own.

**Build step.** A `Cargo.toml`, a `CMakeLists.txt`, a `pom.xml`, a `.pyx`, or a
`setup.py` carrying `ext_modules` means every rebuild pays a compiler. Small does not
save you: `mwparserfromhell` is 13k lines in 1 MB and still RED, because it ships a C
tokenizer.

**Service harness imports.** `testcontainers`, `moto`, `localstack`, `pytest_postgresql`
and friends mean the suite needs a database, a container or a fake cloud. `frictionless`
is RED for exactly one line, `from moto import mock_aws` in an S3 loader test.

**The run budget.** 900s per run, of which mechanical time may claim a third. Mechanical
time is setup plus `12 x suite`, so the green line is 300s and the rest of the run, about
600s, belongs to the agent's own reading, editing and thinking. Over 450s the run cannot
finish inside 15 minutes and the candidate is dead. A repo sitting close to the line is
sometimes rescuable through `test.sh`, by scoping new mode to the new test files only so
the per-iteration cost the solver pays is the subset rather than the whole suite; scope
base mode the same way only with a documented reason. Rescue the harness, never the
budget.

Count only what the suite actually needs. A compose file on its own does not count:
croniter ships four of them for 32 bit CI variants and its ordinary suite needs nothing,
so counting compose files would reject the repo this filter is calibrated on. The script
reports them as a note rather than a blocker.

## Calibration, all measured

| repo | source lines | deps | build | services | verdict |
| --- | --- | --- | --- | --- | --- |
| croniter | 2,169 | 1 | none | none | croniter class |
| vermin | 9,564 | 0 | none | none | croniter class |
| rule-engine | 7,435 | 1 | none | none | croniter class |
| mwparserfromhell | 13,146 | 0 | **C extension** | none | too heavy |
| frictionless | 25,724 | 20 | none | **moto** | too heavy |

## Where it sits in the pick order

Run it first, because it is free and it cuts the list hardest. It does not replace
anything.

1. **Speed filter** (this file), the run budget included. Cheap, mechanical, kills most
   candidates.
2. Licence. GPL or AGPL or anything non permissive is dead regardless of speed.
3. Saturation and the per-repo quota. A fast repo you cannot submit against is useless.
4. Exclusivity, by canonical-org PR diff. A public PR touching your file set is dead.
5. Maintainer philosophy, the six-check. A declined feature class is dead.
6. Behavioural gap and difficulty design.

A green verdict here says only that iteration is cheap. It says nothing about whether
the pick is allowed or whether it is any good.

## The trap that comes with a cheap repo

A lightweight repo has no incidental difficulty. In a heavy codebase some difficulty
arrives free, through build configuration, cross module wiring and integration plumbing.
Here there is none of that, so every bit of difficulty has to come from semantics: the
calendar edge cases, the canonical form, the field interaction rules.

Two consequences, both paid for on the croniter submission.

**Cutting requirements bites harder than expected.** There is no incidental complexity
underneath to hold the floor up, so each removed requirement lands directly on the pass
rate. Removing three trap clusters took a batch from 0 of 4 to a projected 1 of 4; the
next two cuts took it to where both agents in a later batch reached full marks.

**A too-easy result can be an unfair sentence rather than real difficulty.** In that
later batch both agents failed on the same ten tests, all of them because the description
wrote `is_empty` without call syntax while writing `expressions()` and `matches(moment)`
with it, so both implemented a property. Nothing about the algebra troubled them. Fixing
the ambiguity was mandatory and it removed the entire gap at once.

So when you pick a croniter-class repo, plan the difficulty as deliberately as the
feature. Design at least three interdependent traps that are stated plainly in the
description, and check after every easing pass that what remains is still work rather
than guesswork.
