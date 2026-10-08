# shipd-olympus

The workflow we use to author Shipd Olympus problems with Claude Code: the rules, the skills that drive authoring and the platform pipeline, and a corpus of accepted problems to learn from.

## What's in here

| Path | What it is |
|---|---|
| `CLAUDE.md` | Project instructions Claude Code loads automatically. Hard rules, caps, gates. |
| `Instructions/` | The doctrine: how to pick a repo, design, harden, write the description, tests and solution, package and self-review. `PICK-FILTER.md`, `HARDENING.md`, `DESCRIPTION.md`, `TESTS.md`, `OFFICIAL-RUBRIC.md` are the core. |
| `.claude/skills/olympus-author/` | Skill that authors a new problem end to end (DESIGN.md gate, 5 deliverables, pre-submit checks). |
| `.claude/skills/olympus-pipeline/` | Skill that drives an authored bundle through the platform checks, plus its runner scripts. |
| `.claude/skills/olympus-review/` | Skill for reviewing someone else's submission. |
| `.claude/hooks/effective_loc_check.py` | Counts effective LOC the way reviewers do (`human-effective` is the gate). |
| `.agents/` | Always-on authoring rules and the review workflow. |
| `Aprroved/` | Accepted problems (recent corpus). Each folder: `BASE_COMMIT.txt`, `meta.md`, `test.patch`, `solution.patch`, `Dockerfile`, `feedback.md`, `eval-results.md`, sometimes `DESIGN.md`. The folder name keeps its original spelling. |
| `Olympus/approved-problems/feature-request/` | Older accepted problems. |

Raw agent-run dumps were left out to keep the repo small; `eval-results.md` in each problem summarizes its runs.

## Setup

1. Install Claude Code and the platform CLI (`npm i -g @shipd-ai/olympus-cli`, then `olympus auth login`), plus `gh`.
2. Clone this repo and open Claude Code at its root.
3. Do each authoring task inside its own folder at the root, e.g. `Task1/`, with its own `problems/`, `rejected/` and `worktrees/`. Paths in the docs are written relative to that task folder (`../Instructions/`, `../Aprroved/`). Task folders are git-ignored.
4. The pipeline skill expects its runners at `$OLY`. Either copy `.claude/skills/olympus-pipeline` to `~/.claude/skills/olympus-pipeline`, or point `OLY` at this repo's copy. Its `INS` variable points at the `Instructions/` folder; set it to your clone's path.
5. A few docs mention `../scripts/screen_repo.py` and `../scripts/sim_score.py`; those aren't in this repo yet. The pipeline runners, `leak_scan.py` and `analyze_batch.py` are inside the pipeline skill.

## Contributing

- Work on a branch and open a pull request; keep `main` reviewable.
- Change a rule only with evidence: cite the problem, batch or reviewer feedback that motivated it, the way the existing docs do.
- When a problem is accepted, add its folder to `Aprroved/` with the same file set (no agent-run dumps, no zips) and record its lessons per `CLAUDE.md § After Approval`.
- Never commit secrets, `settings.local.json`, Task folders, repo clones or raw agent runs (see `.gitignore`).
- Keep this repo private. It contains platform material and reviewer feedback.
