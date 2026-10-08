# False Positives

The false-positive (FP) check answers one question: **can an agent PASS the test suite while NOT having done what `meta.md` asked?**

If yes, the pass is a false positive - the harness reports success for a solution that missed a stated requirement. The check flags the requirement that made it possible.

## Why the platform cares

Agent runs exist to measure how an LLM performs in your task environment, and the only instrument for that measurement is your tests. A task is judged hard because agents FAIL the tests - so the tests must correctly reflect what the task actually required. An FP means the instrument is broken: the submission has **broken verifiers** and the LLM cannot be effectively evaluated. That is a rejection regardless of how good the feature is.

**The mindset: you are writing an exam AND grading it.** A good exam has tough problems *and* a fair, complete way to validate that a passing student really learned what the exam was for. A green suite that a student can reach without learning C is a grading failure, not a student success.

---

## The mechanism

```
meta.md says:  do A, B, C
test.patch:    asserts A, asserts B      <-- C is unasserted
agent ships:   A + B, skips C            <-- suite is green
result:        PASS reported, requirement C not met  => FALSE POSITIVE
```

The flag lands on **C**: a described behavior with no test behind it. Nothing about A or B is wrong; the defect is the orphaned requirement.

**Corollary - the way to never trip it:** every requirement in `meta.md` maps to at least one assertion in `test.patch`. A description whose every clause is traceable to a test has no orphan for the check to find, so it cannot flag.

---

## Two valid fixes - decide which gap it is

An FP flag names a mismatch, not a verdict on which side is wrong. There are exactly two resolutions, and choosing correctly is the whole skill:

| The gap | When it's this | Fix |
|---|---|---|
| **Gap in the tests** - C was genuinely required, you just never asserted it | C is part of the task you intend to set | Add the test for C |
| **Gap in the prompt** - C is not really intended, it drifted into the description | C is scope you don't actually want graded | Cut C from `meta.md` |

Default to adding the test: if you wrote C down, you probably meant it, and cutting real scope shrinks the task. Cut only when C was never intended as a requirement - motivation prose, a stray design note, an aspiration.

**The trap:** cutting C from `meta.md` while a test still asserts it does not fix anything - it converts an FP into a hidden requirement, which is a harder reject. Whichever side you cut, cut both sides together.

---

## What counts as a requirement

The check reads `meta.md` at clause granularity, not paragraph granularity. All of these are requirements, and each needs its own test:

- Exported names, signatures, return types, option/config fields
- Behaviors ("returns the last match", "preserves insertion order")
- Error/edge semantics ("throws on empty input", "returns null when the key is absent")
- Interaction rules ("flag X overrides flag Y", "applies before normalization")
- Breadth claims ("supports all N variants") - a claim of N members needs coverage of the members, not one representative

A sentence can carry two or three requirements. Split it before you map it.

---

## Catch it early: the 💡 under Test Fairness

**This is the cheapest iteration you will ever get.** The Test Fairness check carries a 💡 icon that surfaces suggested coverage improvements **before the agents run at all**. Those suggestions are the FP panel's findings, delivered early and for free.

The agent runs and the FP panel take far longer to complete. Every gap you close at the 💡 stage is an entire review round you don't spend.

Working the 💡 list:
- Read it before every submit, not after a rejection.
- Triage each item into **noise** (already covered elsewhere, or not a real requirement) vs **true gap** (a described behavior with no assertion).
- Add a real test for every true gap. Do not rationalize one as "minor" or "edge" - if the check named it, it will name it again in the FP panel, and by then you have burned a round.
- When in doubt, add the test. It is cheap, it almost always traces to a behavior you already described, and it never hurts (CLAUDE.md; `olympus-address-coverage-suggestions`).

A 💡 item has also been known to surface a real bug in the solution or the oracle - the suggested case is one you never fuzzed (`olympus-coverage-suggestion-finds-oracle-bug`). Verify the case against the oracle rather than assuming your implementation is right.

---

## The mapping pass (do this before every submit)

Build the table. One row per clause of `meta.md`, in order:

| meta.md clause | Test function(s) | Assertion that pins it |
|---|---|---|
| `parse()` returns `Result<Ast, ParseError>` | `test_parse_returns_result_xyz` | matches on `Err` variant |
| empty input yields an empty node list | `test_parse_empty_input_xyz` | `assert_eq!(nodes.len(), 0)` |
| ... | ... | ... |

Two exit conditions, and you need both:

1. **No empty Test column.** An empty cell is an FP flag waiting to fire. Add the test, or cut the clause if it was never a real requirement.
2. **No test that fails to trace back.** Any assertion that pins behavior absent from `meta.md` is the *other* failure - a hidden requirement, Test Fairness FAIL. See below.

---

## The mirror failure

FP is one half of the bidirectional alignment law (CLAUDE.md, "Revision-cycle lessons"). Both halves reject:

| Direction | Name | Fix |
|---|---|---|
| Described, not tested | **False positive** / `over_specification` | Add the test (or cut the clause + its scope) |
| Tested, not described | **Hidden requirement** / Test Fairness FAIL | Relax the test, or document the contract |

Adding a clause to `meta.md` to close a hidden requirement is fine - as long as you stay under the tier word cap. An API-heavy meta lives at the ceiling; pay for the new clause by trimming a redundant restatement, not by dropping a different mapped clause.

---

## Common FP sources

- **Breadth claims.** "Handles all comparison operators" tested on `==` and `<` only. The unasserted operators are orphans. Either test the family exhaustively or narrow the claim to what you test.
- **Error paths.** The happy path gets tests; "raises on malformed input" gets a sentence. Classic orphan.
- **Interaction/precedence rules.** Each rule is asserted in isolation; the stated *interaction* between them ("A takes precedence over B") never gets its own test.
- **Prose that leaked in from the design doc.** Motivation, rationale, and "why this matters" read as requirements to the check. Cut them - they are unmappable by construction (WHAT not HOW; see `DESCRIPTION.md`).
- **Coverage suggestions dismissed as advisory.** A 💡 or WARNING naming a missing case IS an FP report in soft language. Add the test.

---

## Checklist

- [ ] 💡 suggestions under Test Fairness read and triaged; every true gap has a new test
- [ ] `meta.md` split into atomic clauses; each clause has >=1 named test
- [ ] Each test traces back to a named clause
- [ ] Every clause with no test is either given one, or cut as never-intended scope
- [ ] Breadth claims covered member-by-member, not by representative
- [ ] Every stated error/edge case has an assertion
- [ ] Every stated interaction/precedence rule has an assertion
- [ ] Non-requirement prose (motivation, rationale) removed from `meta.md`
- [ ] Mapping table recorded in `feedback.md` for the reviewer's re-check
