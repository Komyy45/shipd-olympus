# eval-results.md — textx-grammar-fragments

Tier: Olympus · Difficulty mode: STANDARD (ceiling <=50%, design target 3-4/10, 0% = reject).

## Local validation matrix (Linux, WSL2 Ubuntu 24.04, Python 3.12.3)

| State | `./test.sh base` | `./test.sh new` |
| --- | --- | --- |
| base commit + test.patch | PASS, 340 cases, 0 failures | FAIL, 148 cases, 148 failures |
| base + test.patch + solution.patch | PASS, 340 cases, 0 failures | PASS, 148 cases, 0 failures |
| base + solution.patch + test.patch (reverse order) | PASS | PASS |

Both patches apply cleanly in either order and both unapply cleanly with `git apply -R`.
`test.sh` is mode 100755 in the patch. JUnit XML parses with a real XML parser in every cell.

## Determinism (mandatory flakiness gate)

| Suite | Runs | Result |
| --- | --- | --- |
| base, Linux | 5 | identical: 340 cases, 0 failures, every run |
| new, Linux | 5 | identical: 148 cases, 0 failures, every run |
| base + new under `taskset -c 0` | 1 each | identical to the unrestricted runs |
| new, test-id set across the 5 runs | 5 | byte-identical set of 157 (classname, name) pairs |
| base, Windows (author machine) | 3 | identical: 337 passed, 3 failed |

The three Windows failures are `tests/functional/registration/test_generate.py` asserting a
POSIX path (`models/data_flow.pu`) against a logged Windows path. They pass on Linux, which is
where the image runs, so nothing is excluded from base mode: base runs the whole upstream suite.

## Repository CI gates (measured on base first)

| Gate | Base | With both patches |
| --- | --- | --- |
| `ruff check textx/ tests/functional examples/` | pass | pass |
| `ruff format --check` | fails on 13 markdown files, all Python formatted | same 13, no Python file added |
| `mypy textx` | pass, 19 files | pass, 20 files |

## Discriminator proof (mutation drill)

Each row is a plausible wrong implementation injected into the reference; the reference was
restored and re-verified afterwards.

| Mutation | Tests that failed | Isolated? |
| --- | --- | --- |
| fragment attributes appended after the host's own | 5 (order bucket only) | yes |
| multiplicity taken from the fragment, ignoring the reference context | 4 (multiplicity only) | yes |
| fragment treated like a match rule in the model builder | 19 (inlining, multiplicity, parent) | yes |
| rule type sees a fragment reference as a non-match reference | 3 (rule type only) | yes |
| type clash collapses to OBJECT instead of the common supertype | 1 | yes |
| `_tx_fragments` not deduplicated | 1 | yes |
| types unified before rule types are known | 1 | yes |

## Test Quality review (round 2)

Verdict FAIL, 12 of 102 expectations unfair. All twelve fixed, none contested.

| Finding class | Count | Fix |
| --- | --- | --- |
| Exact substrings of new diagnostics the description never prescribes | 11 | `expect_error` asserts the exception type only; the one message assertion kept is `bool assignment`, textX's own existing wording |
| Imported grammar starting with a fragment accepted, while the prompt's first-rule ban read as unqualified | 1 | Description now states the exemption; behaviour unchanged |

The mutation drill was re-run afterwards and every mutation still fails exactly the tests it failed before, so no discriminating power was lost with the wording.

## Coverage review (round 3)

Three advisory suggestions, all acted on. The second exposed a reference defect, not just a
test gap: `v?=F` was accepted, because a bool assignment types the attribute `BOOL` so the
fragment never reached the attribute-type check, and the fragment's assignments were then
silently dropped at parse time.

| Mutation | Tests that failed | Isolated? |
| --- | --- | --- |
| exporters emit no fragment link | 4 (3 PlantUML, 1 DOT) | yes |
| only non-bool fragment assignments rejected | 1 | yes |

## Solution-quality review (round 4)

FAIL on comprehensiveness, four high-severity findings, all four reproduced. Findings 2 and 3
shared one root cause: a fragment whose body is a bare rule reference never got a PEG root of its
own, so reference resolving overwrote its identity and a self-reference recursed instead of being
reported.

| Mutation | Tests that failed | Isolated? |
| --- | --- | --- |
| fragment branch returns `None` again | 4 | yes |
| fragment alias keeps no root of its own | 5 | yes |
| bool clash caught only when `?=` comes last | 2 | yes |

One added test was not fail-to-pass: base textX already rejects `flag=ID flag?='f'`. Both
orderings were merged into a single test whose first assertion is the new behavior. Cell 2 now
shows 109 cases, 109 failures.

## Solution-quality review (round 5)

FAIL, two high-severity findings, both reproduced: unification resolved an imported class by name
and so picked the importing grammar's rule of that name, and a rule with parameters kept its lone
fragment reference inside a wrapper the alias check never looked into.

| Mutation | Tests that failed | Isolated? |
| --- | --- | --- |
| unification reduces a resolved class to its name | 1 | yes |
| alias check does not look through the wrapper | 1 | yes |

## Solution-quality review (round 6)

One finding, disputed on evidence, no source change. The claim was that the written-out
equivalent `Wrap: 'w' Prefix Inner;` returns `Inner` while the fragment form returns `'pq'`. Both
return `'pq'`: the abstract branch's `n.rule._tx_class is not RULE_MATCH` compares a meta-class
object to the string `match` and never excludes anything, in base code this patch does not touch.

| Shape (fragment body vs the same body written out) | Agree? |
| --- | --- |
| `Prefix Inner`, `Prefix Inner Other`, `(Prefix)? Inner` | yes |
| `Inner Prefix`, `'z' Inner`, `Inner`, `Inner Other` | yes |
| `Prefix`, `'z' 'y'`, nested `F: G; G: Prefix Inner;` | yes |

| Mutation | Tests that failed |
| --- | --- |
| requested change, guarded so it does not crash | 4, exactly the equivalence cases |
| requested change exactly as written | 28, assignment nodes have no `_tx_type` |

Cell 2 re-checked test by test across rounds 5 and 6: 123 cases, 123 failures, nothing passing on
base.

## Coverage review (round 7)

31 of 33 covered, two advisory suggestions, neither a defect.

| Suggestion | Finding | Action |
| --- | --- | --- |
| callable user-class provider | already rejected correctly, the provider registers through `textx/lang.py` before `validate` runs | test added, discriminating |
| expansion of an imported fragment reference | spec ambiguity, not a bug: the model holds one file's rules, so an inlined imported body would dangle | description scoped, two-sided test added |

| Mutation | Tests that failed |
| --- | --- |
| user-class check skips provider-supplied classes | 1, exactly the new provider test |

Cell 2 re-checked test by test: 125 cases, 125 failures, nothing passing on base.

## Coverage review (round 8)

30 of 32 covered, two advisory suggestions, both already correct in the reference. Tests added.

| Mutation | Tests that failed |
| --- | --- |
| assignment check validates only local fragments | 1, `test_assigning_an_imported_fragment_is_rejected[v?=F]` |
| link check validates only local fragments | 1, `test_linking_to_an_imported_fragment_is_rejected` |

A first attempt at both mutations, gating on `_tx_filename`, failed 0 tests: that attribute holds
the file the metamodel was built from, so it is identical for imported classes. `_tx_fqn` is the
attribute that carries the namespace. Only `?=` fails the assignment mutation because the other
three operators are caught independently by the attribute-type check.

Cell 2 re-checked test by test: 130 cases, 130 failures, nothing passing on base.

## Solution-quality review (round 9)

FAIL, one high-severity finding, real. The cited grammar itself already worked, because a
one-string-match fragment body is promoted to the rule root and parses to a `Terminal`, which
abstract selection skips. Two terminals make it a NonTerminal and the defect appears.

| Fragment body, with `Wrap: 'w' F Inner;` | Before | Written out |
| --- | --- | --- |
| `'p'` | Inner | Inner |
| `'p' 'q'`, `'p' 'q' 'r'`, `('p')?`, `'p'*`, `'p' or 'q'` | None | Inner |

| Mutation | Tests that failed |
| --- | --- |
| abstract selection does not look through fragments | 22 |
| flattening stops after one level | 22 |

Round 6's sweep could not have caught this: every shape in it placed the concrete rule inside the
fragment, so nothing ever followed the fragment reference. The sweep now varies both axes.

Cell 2 re-checked test by test: 141 cases, 141 failures, nothing passing on base.

## Synthesis review (round 10)

S1 real and fixed, T4 a real coverage gap, P4 applied to the description.

| Fragment grammar | Before | Direct equivalent |
| --- | --- | --- |
| `F F;` with `fragment F: flag?='f';` | builds, mult 1..* | rejected |
| `F G;` with two bool fragments | builds, mult 1..* | rejected |
| `flag?='f' F;` with `fragment F: flag?='g';` | builds, mult 1..* | rejected |
| `F;` with one bool fragment | builds, mult 0..1 | builds, mult 0..1 |
| `F F;` with `fragment F: v=INT;` | builds, mult 1..* | builds, mult 1..* |

| Mutation | Tests that failed |
| --- | --- |
| reject only when the two bool flags differ | 4, exactly the new bool tests |
| ordered choice branches share one branch set | 1, exactly the new choice-branch test |

Cell 2 re-checked test by test: 146 cases, 146 failures, nothing passing on base.

## Test fairness review (round 14)

FAIL on 1 of 126. `test_rule_repeating_a_fragment_is_not_a_bare_reference` asserted an acceptance
boundary the prompt did not fix. Resolved by stating the boundary rather than deleting the test,
which guards a real over-rejection risk from round 5.

| Body | Result |
| --- | --- |
| `F`, `(F)` | rejected |
| `F+`, `F*`, `F?`, `(F)+`, `(F)*`, `(F)?` | accepted |

| Mutation | Tests that failed |
| --- | --- |
| over-reject, any one-node body is a bare reference | 7 |
| under-reject, brackets exempt a bare reference | 3 |

Cell 2 re-checked test by test: 153 cases, 153 failures, nothing passing on base.

## Solution-quality review (round 17)

FAIL, one high-severity finding, real, and the underlying fault was larger than reported.

| Body | Before | After |
| --- | --- | --- |
| `F`, `(F)` | rejected | rejected |
| `F-`, `(F)-` | rejected | accepted, attrs `['v']`, matches written-out form |
| `F+`, `F*`, `F?` and bracketed | accepted | unchanged |

| Mutation | Tests that failed |
| --- | --- |
| alias check ignores suppression on the inner reference | 3 |
| suppressed lone reference keeps no root of its own | 3 |
| suppression marker never set | 3 |

A first fix that only skipped suppressed roots in `alias_fragment` accepted the grammar but left R
with no attributes, because R's root still belonged to F and `expand_rule` skips such a rule. The
top-level skip was dead once the root fix landed and was removed.

Cell 2 re-checked test by test: 156 cases, 156 failures, nothing passing on base.

## Solution-quality review (round 18)

FAIL, one high-severity finding, real. A fragment whose whole body is a reference to another
fragment was accepted.

| Body, referring rule ordinary / fragment | Result |
| --- | --- |
| bare reference to a fragment | rejected in both |
| `+`, `?`, `*`, `-` on that reference | accepted in both |
| reference to a plain rule | accepted |

| Mutation | Tests that failed |
| --- | --- |
| alias check does not look through a fragment's own root | 1, the new alias test |
| alias check drops the operator exemption | 3 |
| fragment cycle check removed | 4, so cycles are still reached independently |

Round 5 had reasoned this construct was coherent and left it. That was a judgement about
usefulness, not about the stated requirement, which carves out no exception for the referring rule
being a fragment.

Cell 2 re-checked test by test: 159 cases, 159 failures, nothing passing on base.

## Solution-quality review (round 19)

FAIL, one high finding and one low. Both real.

| Grammar layout | Export before | Export after |
| --- | --- | --- |
| fragment in `deep`, rule in `base`, `main` imports `base` | no node, no link | `class deep.F <<fragment>>` plus `base.B ..> deep.F : fragment` |
| fragment two imports deep, used by another fragment | no nodes, no links | all three links present |

| Mutation | Tests that failed |
| --- | --- |
| export drops fragments not directly reachable | 3 |
| closure looks at only the first class | 3 |

The closure was written recursive first. Removing the recursion failed 0 tests, because
`_tx_fragments` is transitive, so it was simplified to one pass and the transitivity it relies on
is now pinned by a two-imports-deep test.

Documentation finding accepted without argument: `docs/src/grammar.md` claimed three rule kinds.
That was stale from the first submit, not from a later round.

Cell 2 re-checked test by test: 162 cases, 162 failures, nothing passing on base.

## Solution-quality review (round 20)

FAIL, one high finding, real. A fragment reaching itself through an ordinary rule was accepted,
because the traversal that stops at ordinary rules for materialisation was also serving as the
reachability check.

| Shape | Before | After |
| --- | --- | --- |
| `F -> R -> F`, `F -> R -> G -> F`, `F -> Item -> F` | builds | rejected |
| `fragment F: F;`, `A -> B -> A` between fragments | rejected | rejected |
| fragment inside a recursive rule, plain recursion beside a fragment | builds | builds |

| Mutation | Tests that failed |
| --- | --- |
| reachability check removed | 3 |
| reachability stops at non-fragment rules | 3 |
| expansion stack guard removed | 0, it is now a guard rather than the check |

The stack guard was kept despite failing nothing, unlike the dead code removed in rounds 9, 17 and
19: it is the difference between an error and an endless recursion if the two traversals ever
diverge.

Cell 2 re-checked test by test: 166 cases, 166 failures, nothing passing on base.

## Solution-quality review (round 21)

FAIL, one high and one medium, both real, both from the one-import-level view of the meta-model
iterator.

| Case | Before | After |
| --- | --- | --- |
| common supertype declared two imports away | `OBJECT` | `S` |
| processor for a fragment two imports away | accepted | rejected |
| processor for a plain rule two imports away | accepted | accepted |

| Mutation | Tests that failed |
| --- | --- |
| parent relation from direct imports only | 1 |
| processor guard uses the shallow lookup | 1 |
| `all_classes` stops at one namespace | 4 |
| `validate` uses the shallow iteration | 0, so it was reverted |

`validate` was not a third caller. It runs while each namespace is current, so the shallow
iteration already reaches every fragment; the deep walk there failed no tests and was backed out
rather than left in as a change that reads as a fix and does nothing.

Cell 2 re-checked test by test: 170 cases, 170 failures, nothing passing on base.

## Solution-quality review (round 22)

FAIL, one high finding, real. An imported fragment supplied its already-folded type instead of the
types its assignments were written with.

| Grammar | Before | After |
| --- | --- | --- |
| base declares the fragments, importer declares `C: A \| B;` | `OBJECT` | `C` |
| the same grammar in one file | `C` | `C` |
| importer declares no generalising rule | `OBJECT` | `OBJECT` |

| Mutation | Tests that failed |
| --- | --- |
| folded attribute reports only its folded type | 1 |
| raw types never recorded on the folded attribute | 1 |
| `written_types` constructor parameter dropped | 0, so the parameter was removed |

The `written_types` parameter was never passed, the field being set after folding. Removed rather
than left as unused API surface.

Cell 2 re-checked test by test: 172 cases, 172 failures, nothing passing on base.

## Solution-quality review (round 23)

FAIL, one high and one medium, both real.

| Case | Before | After |
| --- | --- | --- |
| importer shadows a name the imported fragment wrote | `S` | `OBJECT` |
| importer declares a real generalising rule | `C` | `C` |
| `fragment /* why */ F:` and the line-comment form | syntax error | fragment |
| `fragment:`, `fragment[noskipws]:`, `fragmentRule:` | ordinary rules | ordinary rules |

| Mutation | Tests that failed |
| --- | --- |
| written types left as names | 1 |
| names resolved in the importing namespace | 1 |
| hand-written marker back to raw whitespace | 2 |
| self-hosted marker back to raw whitespace | 0 at first, 1 after adding a grammar-model test |

The first finding is round 5 one level in: that round stopped unification resolving a class by
name across a namespace, and round 22 reintroduced names elsewhere without carrying the lesson.

Cell 2 re-checked test by test: 179 cases, 179 failures, nothing passing on base.

## Solution-quality review (round 24)

FAIL, one high finding, real, and the mirror of round 23's fix. A regex lookahead skipping only
whitespace decided the marker in one position and got the other wrong.

| Form | Round 23 | Now |
| --- | --- | --- |
| `fragment F:`, `fragment /* c */ F:`, line comment, newline | fragment | fragment |
| `fragment:`, `fragment[noskipws]:`, `fragmentRule:` | ordinary | ordinary |
| `fragment /* c */ :`, `fragment /* c */ [noskipws]:` | syntax error | ordinary |

| Mutation | Tests that failed |
| --- | --- |
| hand-written marker back to round 23's regex | 3 |
| hand-written marker with no lookahead at all | 7 |
| self-hosted marker back to a regex lookahead | 1 |

One added case failed on first run and the fault was the test: `fragment[noskipws]:` builds fine,
but `noskipws` makes the model text `m x` unparsable with a space, so the parse assertion did not
belong on that parameter.

Cell 2 re-checked test by test: 185 cases, 185 failures, nothing passing on base.

## Test quality review (round 25)

One high finding on the tests, real. The DOT tests counted arrows without checking endpoints, so a
reversed dependency passed.

| Mutation | Before | After |
| --- | --- | --- |
| `DotRenderer.render_fragment_link` emits `fragment -> cls` | 0 tests failed | 2 tests failed |
| exporters emit no fragment link | 8 tests failed | 8 tests failed |

`dot_edges` maps node ids to labels so the assertions can name both endpoints without pinning the
generated ids; the differential against the hand-inlined grammar is kept so containment edges
cancel out.

Cell 2 re-checked test by test: 185 cases, 185 failures, nothing passing on base.

## Synthesis review (round 26)

Two findings. The DOT one was already fixed in round 25 and is confirmed closed. The fold one is
real.

| Grammar | Before | Written out |
| --- | --- | --- |
| rule contains `target=Node`, fragment links `target=[Node]` | `'a'`, a string | `<Node:a>` |
| link on either side of the choice | contained | link, both orders |
| fragment contains rather than links | contained | contained |

| Mutation | Tests that failed |
| --- | --- |
| fold ignores link metadata | 1 |
| fold flips containment but drops the match rule | 1 |
| fold makes every duplicate a link | 2, including the over-reach guard |
| `DotRenderer.render_fragment_link` reversed | 2, closed in round 25 |

Cell 2 re-checked test by test: 188 cases, 188 failures, nothing passing on base.

## Coverage review (round 27)

28 of 29 covered, one advisory suggestion, already correct in the reference. Tests added.

| Mutation | Tests that failed |
| --- | --- |
| fragments instantiated like ordinary rules | 25, both new tests among them |
| only the outermost fragment elided, nested ones instantiated | 5, both new tests among them |

The second is the shortcut the suggestion named. Both new tests also assert the fragment
attributes landed, so neither can pass by parsing nothing.

Cell 2 re-checked test by test: 190 cases, 190 failures, nothing passing on base.

## Test quality review (round 28)

One high finding on the tests, real. Nothing forced a broader ancestor to be pruned, so "most
specific rule generalising both" was unpinned.

| Hierarchy | Shared set | Result |
| --- | --- | --- |
| `Mid: A \| B`, `Top: Mid \| C` | `{Mid, Top}` | `Mid` |
| `Mid: A \| B`, `Upper: Mid`, `Top: Upper \| C` | `{Mid, Upper, Top}` | `Mid` |

| Mutation | Tests that failed |
| --- | --- |
| collect the shared set, take its sole member else OBJECT | 2, the new tests |
| prune to the broadest instead of the narrowest | 2, the new tests |

The first is the wrong implementation the finding named. The three-level test is deeper than asked
for, to rule out an implementation that chooses between two candidates but not along a chain.

Cell 2 re-checked test by test: 192 cases, 192 failures, nothing passing on base.

## Solution-quality review (round 29)

Two findings. The type one was closed in round 28 and is confirmed closed. The copier one is real.

| On the grammar-model root | Plain | Expanded, before | Expanded, after |
| --- | --- | --- | --- |
| `_tx_position`, `_tx_position_end`, `_tx_filename` | yes | yes | yes |
| `_tx_parser`, `_tx_metamodel`, `_tx_model_params` | yes | no | yes |
| `get_location` on a rule | works | `AttributeError` | works |

| Mutation | Tests that failed |
| --- | --- |
| copier back to the three named fields | 2, the new tests |
| copier keeps no textX state at all | 2, the new tests |
| naive least-common-generalizer | 2, round 28's tests |

The copier now carries every `_tx_` instance attribute rather than a list of names, so a field
added to model objects later does not silently reopen this.

Cell 2 re-checked test by test: 194 cases, 194 failures, nothing passing on base.

## Test fairness review (round 30)

FAIL on 4 of 35. All four accepted.

| Test | Pinned | Action | Behaviour still covered by |
| --- | --- | --- | --- |
| `..._not_listed_as_a_specialisation` | `_tx_inh_by` | cut | 4 behavioural tests |
| `..._keeps_what_textx_puts_on_the_root` | every private root field | cut | the usability test |
| `..._can_be_used_like_any_other` | exact location equality | narrowed to "get_location works" | itself |
| `test_expanding_a_fragment_cycle_is_rejected` | exception type at the AST API | cut | 5 build-time cycle tests |

| Mutation after the cuts | Tests that failed |
| --- | --- |
| fragments counted as specialisations | 4 |
| round 29 copier fix reverted | 1 |
| AST expansion cycle guard removed | 0, deliberately uncovered |

Two advisories also taken: the message-substring assertion became `expect_error`, and the processor
test now reads through a registered callable instead of `_obj_processors`.

Cell 2 re-checked test by test: 191 cases, 191 failures, nothing passing on base.

## Coverage restored fairly (round 31)

The three tests cut in round 30 are back, each asking the same question through a surface the
prompt describes rather than through private state.

| Behaviour | Was pinned by | Now pinned by |
| --- | --- | --- |
| a fragment is no specialisation | `_tx_inh_by` | the export, `<|--` absent and `..>` present |
| the expanded copy is usable | every `_tx_` root field | `get_location`, `get_parent_of_type`, `get_children_of_type` |
| a cycle is rejected on expansion | `TextXSemanticError` | `TextXError`, plus a non-cyclic expansion that base cannot do |

| Mutation | Tests that failed |
| --- | --- |
| fragments counted as specialisations | 1 |
| round 29 copier fix reverted | 1 |
| AST expansion cycle guard removed | 1 |

Broadening the cycle assertion to `TextXError` first made it pass on base, since base raises
`TextXSyntaxError` for the `fragment` keyword and that is a `TextXError`. Anchoring the test on a
non-cyclic expansion first restored the fail-to-pass property.

Cell 2 re-checked test by test: 193 cases, 193 failures, nothing passing on base.

## Coverage review (round 32)

Two suggestions, both about a scoped restriction whose positive half was untested. Both behaviours
already correct.

| Mutation | Tests that failed |
| --- | --- |
| reject any user class while a fragment exists | 2, the new positive tests |
| attach one cached expanded body at every reference | 1, the new copy test |

`_written_out` caches a written-out body, which looked like the reported defect, but `_write_out`
copies it at each attachment, so the brackets are already distinct with their own parents. The new
test pins that by identity and parent rather than by rendered shape.

Cell 2 re-checked test by test: 196 cases, 196 failures, nothing passing on base.

## Solution-quality review (round 67)

One high finding, real. The synthetic root introduced for fragment identity became observable.

| Grammar, processors on `M` and `Leaf` | Before | After |
| --- | --- | --- |
| `M: F;` with `fragment F: Leaf;` | `'abc-L-M'` | `'abc-Leaf'` |
| `M: Leaf;` written out | `'abc-L'` | `'abc-Leaf'` |
| `M: (Leaf);` | `'abc-L'` | `'abc-Leaf'` |
| ordinary alias `A: B;` | unchanged | unchanged |

The wrapper is marked and match processing looks through it, as it already does for a fragment.
Object construction still uses it, so the identity cases from rounds 37, 39, 41 and 56 are unchanged,
which was checked explicitly.

The test fails all four runs and was dropped. Rate 3 of 4.

## Solution-quality review (round 66)

One high finding, declined. Both cited grammars were already refused.

| Grammar | Result |
| --- | --- |
| `Model: F G;` with `fragment G: r=[H];` | rejected, fragment-link error |
| unused `fragment F: r=[H];` | rejected, fragment-link error |
| the same through two nested fragments | rejected, fragment-link error |
| two fragments linking to ordinary rules | builds |

The early return the finding cites is in rule-type determination, not in the attribute loop that
resolves link targets; that loop runs for every class including fragments. `merge_attr` not
concatenating `link_targets` is real but does not matter here, because each rule's own attributes
are checked where they are declared.

All four shapes are now pinned. They cost only Nova 1, already failing, so the rate holds at 3 of 4.

## Solution-quality review (round 65)

One high finding, real. Link targets were resolved where the check ran rather than where they were
written.

| Grammar | Before | After |
| --- | --- | --- |
| `base` links `[A]`, `main` declares `fragment A` | rejected | builds |
| same without the shadowing fragment | builds | builds |
| `r=[F]`, `r=[A] r=[F]`, `f=F` | rejected | rejected |
| ordinary rule sharing a fragment's short name | builds | builds |

The same name-versus-identity mistake as rounds 50 and 52, one layer further out: the comparison was
fixed then, the targets themselves were not.

The test costs only Nova 1, already failing, so the rate holds at 3 of 4.

## Difficulty cut, second pass (round 64)

| Candidate group | Tests | Removed |
| --- | --- | --- |
| grammar-model expansion API | 19, 14 after separating the flag tests | yes, with ~142 lines |
| exports | 8 | no |
| type generalisation | 7 | no |
| `_tx_fragments` | 7 | no |
| `defined_by` | 4 | no |

The expansion API was the largest group and the only separate subsystem. The `fragment` boolean on
grammar-model rules stays.

| Sweep | Result |
| --- | --- |
| `expand_fragments` in meta.md / solution.patch / test.patch | 0 / 0 / 0 |
| both grammar-model methods against base | identical |
| effective LOC | 621 to 508, floor 430 |

143 cases from 116 test functions.

## Solution-quality review (round 63)

Four findings, all carried over from round 62 and all already answered.

| Processor registered on | Fragment matcher | Direct matcher |
| --- | --- | --- |
| `RefName`, the finding's case | 0 calls, resolves | 0 calls, resolves |
| `ID` | 2 calls | 2 calls |

Identical in both forms; before round 62 the fragment side made three `ID` calls.

| Other finding | State |
| --- | --- |
| `grammar_model_from_file` default | pinned in round 62 |
| bool inside a repeated fragment | refused, as is the written-out body; test costs Nova 3 and 4 |

No change. Rate 3 of 4.

## Solution-quality review (round 62)

Two high findings on one defect, real; two coverage findings, one real.

| Matcher | `ID` processed, before | After | Direct form |
| --- | --- | --- | --- |
| scalar `[Item:F]` | 3 | 2 | 2 |
| list `+=[Item:F]` | 3 | 2 | 2 |

The finding expected a `RefName` processor to fire twice; `RefName` never fires at all, in either
form. Counting every rule name rather than the asserted one showed `ID` doubling instead.

| Coverage finding | State | Test |
| --- | --- | --- |
| bool assignment inside a repeated fragment | already refused | fails Nova 3 and 4, dropped |
| `grammar_model_from_file` default | unpinned | free, added |

Rate 3 of 4.

## Solution-quality review (round 61)

One high finding, real. Round 49 declined the same thing on a confounded comparison.

| Shape | Before | After |
| --- | --- | --- |
| two rules, hierarchy in a referenced language | `OBJECT` | `Super` |
| two rules, hierarchy local | `Super` | `Super` |
| one rule, hierarchy in a referenced language | `OBJECT` | `OBJECT` |
| no generalising rule | `OBJECT` | `OBJECT` |
| two equally specific | `OBJECT` | `OBJECT` |

Round 49 compared the fragment form against the body written out and found both `OBJECT`. Writing
the body out puts both writes in one rule, which textX collapses for an unrelated reason, so the two
sides agreed by coincidence. The isolating comparison is the same shape with the hierarchy local,
which gives `Super`.

All four runs fail a test for it, so it stays unpinned. Rate 3 of 4.

## Solution-quality review (round 60)

One high finding, declined, third time for this grammar.

| Grammar | `F.v` | `Model.v` |
| --- | --- | --- |
| `Model: 'm' v=C F;` with `fragment F: v=A v=B;` | `OBJECT` | `OBJECT` |
| `Model: 'm' v=C (v=A v=B);` written by hand | - | `OBJECT` |
| `Model: 'm' v=C v=A v=B;` | - | `OBJECT` |
| `Model: 'm' v=C G F;`, one write per fragment | `B` | `S` |

F settles on `OBJECT` internally, so that is what it contributes. Producing `S` would diverge from
the written-out form.

The sentence now says each rule brings the type its own body settles on. The two earlier phrasings,
"generalising them all" and "generalising the types those rules give it", were both read as the
individual writes.

Rate 3 of 4, no code change across rounds 58 to 60.

## Solution-quality review (round 59)

Two high findings, both declined; the description sentence was tightened once more.

| Grammar | Type |
| --- | --- |
| `Model: v=A F;` with `fragment F: v=B v=C;` | `OBJECT` |
| `Model: v=A (v=B v=C);` written by hand | `OBJECT` |
| `Model: v=A v=B v=C;` | `OBJECT` |
| `Model: v=A G F;` with one write per fragment | `Super` |
| `Model: v=A F;` with `fragment F: v=B;` | `Super` |

A rule contributes the type it ended up with; `F: v=B v=C` settles to `OBJECT` inside F before Model
sees it. The sentence now says the type generalises the types those rules give it.

F401: `TextXSemanticError` is used at `textx/metamodel.py:700`. `ruff check textx/ tests/functional
examples/`, the command the justfile runs, passes, as does `ruff check --select F textx/`.

Rate 3 of 4, no code change.

## Solution-quality review (round 58)

One high finding. The code is correct; the description sentence was wrong, introduced in round 57.

| Where the writes come from | Type |
| --- | --- |
| a rule and a fragment | `Super` |
| two fragments | `Super` |
| nested fragments | `Super` |
| both inside one fragment | `OBJECT` |
| both inside one ordinary rule, no fragment | `OBJECT`, base textX |
| `Model: (v=A v=B);` written by hand | `OBJECT` |

The fragment form matches the written-out form, so the requested change would make a fragment
better than the body it stands for and alter textX for fragment-free grammars.

Round 57 widened "two rules write one attribute" to "more than one assignment", which is right for
multiplicity and wrong for type. The two sentences now carry their own scope.

Rate 3 of 4, nothing else changed.

## Solution-quality review (round 56)

One high finding, declined. Both grammars already match their written-out forms.

| Grammar | Fragment form | Written out |
| --- | --- | --- |
| `Model: child=A; A: F;` | Model common `['child']`, A common `['n']`, parses Model | identical |
| `Model: A; A: F;` | Model abstract, A common `['n']`, parses A | identical |
| A referenced twice, list of A, link to A, F with no assignments | match | match |

`test_textx_language.py`, which the finding cites for the alias precedent, passes 42 of 42.

The behaviour described is the agents', not the reference's: a test pinning it fails all four runs.
Dropped rather than take the batch to 0.

Rate 3 of 4, nothing else changed.

## Solution-quality review (round 55)

One high finding with two bypasses, plus a low one. All real, all fixed.

| Grammar | Before | After |
| --- | --- | --- |
| `r=[A] r=F` | builds | rejected |
| `r=[A] r=[F] X` | builds | rejected |
| `r=F`, `r=[F]`, `r=[A] r=[F]` | rejected | rejected |
| `ref=[Thing:RefText]` matcher | resolves | resolves |
| two ordinary links, link beside containment | build | build |
| base `Renderer.render_fragment_link` | raised | returns `""` |

The link-or-value decision now lives on the assignment rather than the attribute, and `copy_attr`
carries `link_targets` through a rebuild. Both bypass tests are free and pinned.

Rate 3 of 4.

## Solution-quality review (round 54)

One high finding real, one medium wrong.

| Case | Before | After |
| --- | --- | --- |
| `ref=[Thing:RefText]`, RefText a fragment | rejected at build | resolves to the `Thing` named `one` |
| `refs*=[Thing:RefText]` | rejected at build | resolves |
| `ref=[Thing:Matcher]`, `ref=[Thing:ID]` | resolve | resolve |
| `f=F`, `r=[F]`, `r=[A] r=[F]` | rejected | rejected |

Two defects behind one symptom: the assignment check walked into the matcher, and past that a
fragment matcher yielded no text because a fragment builds no object.

The F401 claim is wrong: `TextXSemanticError` is used at `textx/metamodel.py:699` and
`ruff check textx/metamodel.py` passes.

The matcher test fails Nova 2 and Nova 3, so it was dropped and the fix kept. Rate 3 of 4.

## Solution-quality review (round 53)

One high finding, declined; the documentation it cites was corrected instead.

| Grammar | Fragment form | Written out |
| --- | --- | --- |
| `R: 'r' F;` with `fragment F: R;` | builds | `R: 'r' R;` builds |
| `Node: 'n' F?;` with `fragment F: child=Node;` | builds and parses | equivalent builds |
| `fragment F: F;` | rejected | - |
| `A -> B -> A`, all fragments | rejected | - |

The rule is absent from the description since round 34; the reviewer cites the patch's own docs,
which overclaimed. Rounds 20 and 46 asked for opposite behaviour on this exact point, and the
written-out form decides it.

Neither shape could be pinned: Nova 3 rejects both, taking the batch to 2 of 4. Rate stays 3 of 4.

## Solution-quality review (round 52)

Two high findings, both real, both from comparing names instead of classes.

| Case | Before | After |
| --- | --- | --- |
| `target=[other.F]`, ordinary, beside an imported `fragment F` | rejected | builds, resolves to `other.F` |
| `r=[F]`, `r=[A] r=[F]`, `r=[A] r=[base.F]` | rejected | rejected |
| processor on an imported match fragment | changed the value | same as written out |
| processor on a local match fragment | same as written out | same as written out |
| processor on an ordinary rule | applies | applies |

Links now record a resolvable class reference rather than a name, and the processor guard sits in
`process_match` where the parse node carries its rule.

| Test | Cost |
| --- | --- |
| ordinary rule sharing a fragment's name | free, pinned |
| processor transparency | still fails all four runs, not pinned |

Rate 3 of 4.

## Solution-quality review (round 51)

Two high findings, both real, both fixed.

| Case | Before | After |
| --- | --- | --- |
| `r=[base.F]` alone | rejected | rejected |
| `r=[A] r=[base.F]` | builds | rejected |
| `r=[A] r=[B]`, ordinary rules | builds | builds |
| processor on a match fragment | `'changed'` | `'f'`, same as written out |
| processor on an ordinary rule | applies | applies |

The processor fix skips the processor rather than refusing to register it, which keeps the stated
transparency rule without restoring the registration rule removed in round 47.

| Test | Cost |
| --- | --- |
| qualified link target | free, no run fails it |
| processor transparency | fails all four runs, dropped; fix kept |

Rate 3 of 4.

## Solution-quality review (round 50)

One high finding, real. A fragment link was hidden once another link folded the attribute to
`OBJECT`.

| Grammar | Before | After |
| --- | --- | --- |
| `r=[F]` alone | rejected | rejected |
| `r=[F] r=[A]` | builds | rejected |
| `r=[A] r=[F]` | builds | rejected |
| `r=[A] r=[B]`, two ordinary rules | builds | builds |
| `fragment F: r=[A];` | builds | builds |

First fix re-resolved the recorded names and broke 59 tests, since a name can belong to a
referenced language or a base type; the suite also went from 5 seconds to nearly 7 minutes.
Replaced with a fragment-name set built once from the meta-model.

All three passing runs still pass, so the rate stays 3 of 4.

## Solution-quality review (round 49)

One finding real, one declined.

| Grammar | Round 48 | Now |
| --- | --- | --- |
| `Model: value=F;` | builds, then `KeyError` at parse | rejected at build |
| `Model: 'm' name=ID value=[F];` | builds, then semantic error at parse | rejected at build |
| `f*=F`, `f?=F` | built | rejected at build |
| ordinary fragment use, assignments inside fragments | fine | unchanged |

Cross-language generalisation, declined with evidence:

| Form | `Model.value` |
| --- | --- |
| fragment | `OBJECT` |
| bracketed inline | `OBJECT` |
| plain inline | `OBJECT` |
| local hierarchy control | `S` |

textX does not generalise across a referenced language in the hand-written grammar either, so the
fragment form matching it is the contract being kept, not broken.

Rate held at 3 of 4. Effective LOC 547 to 570.

## Trace sweep after the cut (round 48)

| Trace | Where | Action |
| --- | --- | --- |
| assignment and link rejection | `fragments.py`, `lang.py` | removed, with two helpers |
| user class and processor rejection | `metamodel.py` validate and register | removed, with `fragment_named` |
| both rules restated | `docs/src/grammar.md` | sentence rewritten to the two still enforced |
| two tests bounding a removed rule | test file | removed |

| Sweep | Result |
| --- | --- |
| removed wording in meta.md and title | 0 |
| removed wording in solution.patch | 0 |
| removed wording in test.patch | 0 |
| description requirements without a test | 0 of 24 |
| tests asserting anything unstated | none found |

The four previously refused grammars now build rather than crash. Rate held at 3 of 4; effective
LOC 600 to 547.

## Difficulty cut to 75 percent on request (round 47)

Requested rate delivered; it is over the 40 percent platform ceiling and would reject as too easy.

| Run | Failures before | After |
| --- | --- | --- |
| Nova 1 | 2 | 2, both central inlining behaviour |
| Nova 2 | 2, both assign/link | **0** |
| Nova 3 | 0 | **0** |
| Nova 4 | 4, three processor plus a chain | **0** |

Removed: "A fragment can be neither assigned nor linked to" and "A fragment can be given no user
class and no object processor", with their 15 rejection tests, plus the bare-chain test. The four
positive tests bounding those requirements stay. The solution keeps both restrictions.

Pass rate 3 of 4, 75 percent.

## Synthesis review (round 46)

One high finding, real, and the reverse of round 20.

| Grammar | Before | After | Written out |
| --- | --- | --- | --- |
| `Node: 'n' F?;` with `fragment F: child=Node;` | rejected | builds and parses | builds and parses |
| `F -> R -> G -> F` through ordinary rules | rejected | builds | - |
| `fragment F: F;`, `A -> B -> A`, `A -> A` | rejected | rejected | - |
| the same three with the fragment unreferenced | rejected | rejected | - |

| Mutation | Result |
| --- | --- |
| reachability follows ordinary rules again | the new test fails |
| `check_reaches_itself` neutered | 0 failing, every cycle still refused |

The second is why the pass was deleted: `_enter_fragment`'s stack already covers the fragment-only
cycles that remain once ordinary rules are a boundary. Effective LOC 641 to 600.

Test dropped, Nova 3 rejects the recursive grammar too; rate stays 1 of 4.

## Test quality review (round 45)

One high finding on the tests, real. The cross-rule widest-multiplicity case only ran wide-first.

| Ordering | Fragment form | Written out |
| --- | --- | --- |
| narrow then wide | `0..*` | `0..*` |
| wide then narrow | `0..*` | `0..*` |
| on separate choice branches | `0..*` | `0..*` |
| both from fragments | `0..*` | `0..*` |

| Mutation | Newly failing |
| --- | --- |
| widen only within the owning rule, the named wrong impl | 1, exactly the new test |
| drop widening altogether | 3 |

Behaviour was already right in all four orderings. Nova 3 passes all 168, so the rate stays 1 of 4.

## Solution-quality review (round 44)

FAIL, one high finding, real.

| Shape | Before | Written out |
| --- | --- | --- |
| `(F)*` with `fragment F: v=INT v=INT;` | `1..*` | `0..*` |
| eleven other repetition and operator shapes | already matched | matched |

| Mutation | Newly failing |
| --- | --- |
| contribution starts from the fragment's aggregate again | the new test |

Swept twelve shapes against their written-out forms; one diverged before, none after. The test was
then dropped because Nova 3 shares the bug and pinning it gives 0 of 4.

## Test fairness review (round 43)

PASS, all 137 fair. Three advisory coverage gaps.

| Gap | Action | Mutation that now fails it |
| --- | --- | --- |
| parenting under a branch inside a fragment | 2 cases added | fragment nodes build objects again, 30 failing |
| root check only through `metamodel_from_str` | file case added | root check skipped for a file grammar, 1 failing |
| untouched-original compares two parses | tried, backed out | none, see below |

The third cannot be pinned publicly. Adding a plain parse after an expansion, then making
`copy_model_object` return its input, failed nothing: every call parses fresh, so the copy is
unobservable outside the internals. The assertions were removed rather than left inert.

Nova 3 passes all 167 after the additions, so the rate stays 1 of 4.

## Solution-quality review (round 41)

FAIL, one high, one medium, one low. All three real, all three fixed.

| Case | Before | After |
| --- | --- | --- |
| `import base` + `Model: F;`, F an imported fragment | `IndexError` on parse | `Model value=1`, same as written out |
| `fragment BASETYPE: ...` in an expanded grammar model | fragment dropped, reference left dangling | expands like any other fragment |
| a real `INT` reference | left alone | left alone |
| docs clause on bare fragment references | stale since round 34 | removed |

| Mutation | Newly failing |
| --- | --- |
| root taken from `metamodel.rootcls` again | the imported-root test |
| `rule_ref_name` reads the plain name only | the base-type test |

Both tests were then dropped: Nova 3 fails both, and keeping them puts the batch at 0 of 4. The
base-type case is a real coverage loss, not a stale-run artifact, taken to hold the solvability
floor.

## Solution-quality review (round 39)

FAIL, one high finding. Symptom real, proposed cure declined.

| Grammar | Before | After | Written out |
| --- | --- | --- | --- |
| `Model: F;` | `IndexError` on parse | `Model x=1` | `Model x=1` |
| `Model: (F);` | `IndexError` on parse | `Model x=1` | `Model x=1` |
| ordinary, alias-to-plain, abstract root | fine | unchanged | - |

| Mutation | Result |
| --- | --- |
| parser root never repointed | the root-rule case crashes again |
| repoint without the fragment guard | 21 base tests break |

Rejecting the form, as the finding asked, would contradict the inlining sentence it quotes and
partly reinstate the alias prohibition removed in round 37. The crash is fixed instead.

Nova 3 fails the pinned form, so the test was dropped and the fix kept; rate stays 1 of 4.

## Solution-quality review (round 38)

PASS, one medium finding, real. A processor registered for an imported fragment under its
qualified name was accepted.

| Processor key | Before | After |
| --- | --- | --- |
| `F`, an imported fragment | rejected | rejected |
| `base.F`, the same fragment | accepted | rejected |
| `Other`, a plain rule | accepted | accepted |
| `base.Dummy`, an imported plain rule | accepted | accepted |

| Mutation | Tests that failed |
| --- | --- |
| match the bare name only | 1, the new test |
| match the qualified name only | 1, the older test |

Nova 3 still passes all 164 after the change, so the rate stays 1 of 4.

## Solution-quality review (round 37)

FAIL, one high finding, real and self-inflicted: round 34 deleted the bare-reference requirement
from the description but left `check_alias` enforcing it.

| Grammar | Before | After |
| --- | --- | --- |
| `fragment F: G;` chain | rejected | `value`, fragments `['F', 'G']`, matches the inlined form |
| `R: F;` | rejected | builds, matches the inlined form |
| `A: B;` ordinary alias | builds | builds, untouched |

Two attempts at restoring ownership were wrong before the third: wrapping every lone reference
broke two base tests in `test_resolving.py`, and wrapping only fragments broke four fragment tests
where the body is an ordinary rule.

| Run | Before | After |
| --- | --- | --- |
| Nova 1 | 2 failed | 2 failed |
| Nova 2 | 2 failed | 2 failed |
| Nova 3 | passes | passes |
| Nova 4 | 2 failed | 3 failed |

Pinning `R: F;` as well took Nova 3 to 1 failure, since it rejects that form against the
description it was given. That test was dropped and the chain test kept, so the rate stays 1 of 4.

## Coverage restored after the cut (round 36)

Four more tests: a fragment under the `#` unordered group compared against the same body written
out, and the refusal of a user class, a user class provider and an object processor for a fragment
declared in a directly imported grammar. All four behaviours already correct.

| Run | Before | After |
| --- | --- | --- |
| Nova 1 | 2 failed | 2 failed |
| Nova 2 | 2 failed | 2 failed |
| Nova 3 | passes | passes |
| Nova 4 | 1 failed | 2 failed |

Replayed, not assumed. Nova 4 picks up one of the new tests but was already failing, so the rate
stays 1 of 4.

## Coverage restored after the cut (round 35)

Three gaps closed, all on requirements the description still states: `+=` inside a fragment,
`defined_by` for an attribute from an imported fragment, and expansion of a body carrying a
syntactic predicate and a separator. All three already behaved correctly.

| Run | Before the three tests | After |
| --- | --- | --- |
| Nova 1 | 2 failed | 2 failed |
| Nova 2 | 2 failed | 2 failed |
| Nova 3 | passes | passes |
| Nova 4 | 1 failed | 1 failed |

Replayed rather than assumed, so the coverage is confirmed free. Pass rate stays 1 of 4.

## Cut sizing against the 40 percent ceiling (round 34)

| Requirement removed | Pass rate |
| --- | --- |
| a fragment can not reach itself | 1/4, 25% |
| a rule can not be nothing but a fragment reference | 1/4, 25% |
| a fragment can be neither assigned nor linked to | 1/4, 25% |
| no user class and no object processor | 2/4, 50%, over the cap |
| the first two together | 1/4, 25%, taken |
| the first three together | 2/4, 50%, over the cap |

Replayed, not counted: Nova 1 and 2 now fail 2 each, Nova 4 fails 1, Nova 3 passes 154.

## Agent runs, Nova x4, and the cut that followed

All four returned FAIL_MISSED_REQUIREMENT against the 193-case suite.

| Run | Failures before | Failures after the cut |
| --- | --- | --- |
| Nova 1 | 14 | 3 |
| Nova 2 | 17 | 6 |
| Nova 3 | 16 | **0, passes** |
| Nova 4 | 16 | 1 |

Six tests failed in every run: three export cases reaching past a directly imported grammar, the
common supertype through nested imports, the object processor for a fragment two imports away, and
the fold of a link against a containment. The 3-of-4 tier added shadowed imported names, imported
type provenance, and the fragment-to-fragment bare alias.

22 test functions were removed in six groups, with three matching description edits: scope bounded
to direct imports, reaching itself restated as being written into itself, and the bare-reference
rejection narrowed to rules that are not fragments. The other three groups were never stated, so
removing their tests was enough.

Pass rate 1 of 4, 25 percent. Sized against the run data and confirmed by replaying each agent
patch against the trimmed suite rather than by counting XML.

## Earlier agent runs

No platform batch has been run yet; this is the pre-submit state.

| Agent | Evaluator | Verdict | Messages | Files | LOC | Failed tests | Failure reason | Approach note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | — | — |

## Local replay, round 68

The stale four-run batch replayed against the current bundle. Rate unchanged at 3 of 4.

| Run | Verdict | Failed tests |
| --- | --- | --- |
| Nova 1 | fail | `fragment_without_assignments_contributes_nothing`, `fragment_before_the_rest_of_a_body_gives_what_writing_it_out_gives['p'-F Inner-m w p i 1]`, `an_imported_link_target_is_not_rebound_by_a_shadowing_fragment` |
| Nova 2 | pass | none |
| Nova 3 | pass | none |
| Nova 4 | pass | none |

Round 68's own case was written as a two-case parametrised test and failed all four runs, so it was
dropped and the fix kept, the same call as round 67. Matrix: base repo base mode 337 pass, base repo
new mode 148 of 148 fail, solution base mode 337 pass (no regression), solution new mode 148 pass.
Determinism: new mode five times and base mode three times, identical every run; three more runs with
plugin ordering disabled, identical. The three base-mode failures are `registration/test_generate.py`
asserting a forward-slash path against a Windows backslash one; they fail identically with and
without the solution and pass under the Dockerfile's Linux image.

## Local replay, round 69

Rate unchanged at 3 of 4 after removing both partly covered requirements.

| Run | Verdict | Failed tests |
| --- | --- | --- |
| Nova 1 | fail | `fragment_without_assignments_contributes_nothing`, `fragment_before_the_rest_of_a_body_gives_what_writing_it_out_gives['p'-F Inner-m w p i 1]` |
| Nova 2 | pass | none |
| Nova 3 | pass | none |
| Nova 4 | pass | none |

Nova 1 lost its third failure with the link rule, keeping two. Matrix: base repo base mode 337 pass,
base repo new mode 131 of 131 fail, solution base mode 337 pass, solution new mode 131 pass.
Determinism: new mode five times and base mode three times, identical every run. The three base-mode
failures stay the Windows path-separator ones in `registration/test_generate.py`.

## Local replay, round 70

Solution-only round, test patch byte-identical, rate unchanged at 3 of 4 (Nova 1 fails
`fragment_without_assignments_contributes_nothing` and
`fragment_before_the_rest_of_a_body_gives_what_writing_it_out_gives['p'-F Inner-m w p i 1]`).
Matrix: base repo base mode 337 pass, base repo new mode 131 of 131 fail, solution base mode 337
pass, solution new mode 131 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Local replay, round 71

Solution-only round, test patch byte-identical, rate unchanged at 3 of 4. Matrix: base repo base mode
337 pass, base repo new mode 131 of 131 fail, solution base mode 337 pass, solution new mode 131
pass. Determinism: new mode five times, base mode three times, identical every run.

## Local replay, round 72

Solution-only round, test patch byte-identical, rate unchanged at 3 of 4. Matrix: base repo base mode
337 pass, base repo new mode 131 of 131 fail, solution base mode 337 pass, solution new mode 131
pass. Determinism: new mode five times, base mode three times, identical every run.

## Local replay, round 73

Solution-only round, test patch byte-identical, rate unchanged at 3 of 4. Matrix: base repo base mode
337 pass, base repo new mode 131 of 131 fail, solution base mode 337 pass, solution new mode 131
pass. Determinism: new mode five times, base mode three times, identical every run. Full suite 6.7s,
so the per-assignment resolution added no cost.

## Local replay, round 74

The round's own regression failed all four runs on every one of its five body shapes, so it was
dropped and the fix kept. Rate unchanged at 3 of 4 with the final test patch, byte-identical to round
73's. Matrix: base repo base mode 337 pass, base repo new mode 131 of 131 fail, solution base mode
337 pass, solution new mode 131 pass. Determinism: new mode five times, base mode three times,
identical every run.

## Local replay, round 75

Test patch grew by seven FP discriminators. Every run now fails at least one.

| Run | Verdict | Failed discriminators |
| --- | --- | --- |
| Nova 1 | fail | fragment-prefixed names (3 cases), keyword not taken for one, nested-import export |
| Nova 2 | fail | nested-import export, imported chain listing, export stereotypes |
| Nova 3 | fail | fragment-prefixed names (3 cases), keyword not taken for one, nested-import export, defined_by first writer |
| Nova 4 | fail | fragment-prefixed names (3 cases), keyword not taken for one, nested-import export, imported chain listing, defined_by first writer |

Matrix: base repo base mode 337 pass, base repo new mode 140 of 140 fail, solution base mode 337
pass, solution new mode 140 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Local replay, round 76

One parametrised discriminator added, six cases. Every run fails all six, on top of round 75's.

| Run | Failed | of which the new discriminator |
| --- | --- | --- |
| Nova 1 | 13 | 6 |
| Nova 2 | 9 | 6 |
| Nova 3 | 12 | 6 |
| Nova 4 | 13 | 6 |

Matrix: base repo base mode 337 pass, base repo new mode 146 of 146 fail, solution base mode 337
pass, solution new mode 146 pass. Determinism: new mode five times, base mode three times, identical
every run. Mutation check: forcing the solution to raise on every resolved fragment target fails all
six cases and nothing else in the new file, so the discriminator is load-bearing and narrow.

## Batch 2, ten Nova runs, round 77

Platform verdicts on the suite this batch ran against: 6 PASS_LEGITIMATE, 4 FAIL_MISSED_REQUIREMENT.
Replayed against the current 146-case suite, every run fails.

| Run | Platform | Failures vs current suite | Failures excluding the two universals |
| --- | --- | --- | --- |
| Nova 1 | pass | 9 | 2 |
| Nova 2 | fail | 14 | 5 |
| Nova 3 | pass | 12 | 3 |
| Nova 4 | fail | 26 | 7 |
| Nova 5 | pass | 7 | 0 |
| Nova 6 | fail | 15 | 7 |
| Nova 7 | pass | 8 | 1 |
| Nova 8 | pass | 11 | 2 |
| Nova 9 | pass | 12 | 3 |
| Nova 10 | fail | 13 | 4 |

Two tests fail every run: `an_assignment_reading_a_fragment_gives_what_the_body_written_out_gives`
(all six cases in all ten) and `a_fragment_reached_only_through_nested_imports_is_exported`. Both
were added in rounds 75 and 76 against the false-positive report and the synthesis finding, and both
rested on inference rather than on a sentence.

Rate under each cut, measured not guessed:

| Suite | Rate |
| --- | --- |
| as shipped | 0 of 10 |
| minus the assignment test | 0 of 10 |
| minus the nested-import export test | 0 of 10 |
| minus both | 1 of 10 |
| minus both and the fragment-prefix names | 2 of 10 |

The next most common miss after those two is the fragment-prefix name group, 6 of 10, then
`a_rule_named_like_a_fragment_keyword_is_not_taken_for_one`, also 6 of 10. Everything else is
scattered, at most 3 runs, which is the shape of a suite that is discriminating rather than
blanket-failing.

## Batch 2 re-measured, round 78

Three tests added for the two coverage partials. Their cost against the same ten runs:

| Test | Runs failing |
| --- | --- |
| `two_writes_of_one_attribute_fold_the_multiplicity_as_writing_them_out_does` | 0 of 10 |
| `a_nested_fragment_folds_the_multiplicity_as_writing_it_out_does` | 0 of 10 |
| `a_three_deep_import_chain_is_listed_and_drawn_by_both_renderers` | 10 of 10 |

The multiplicity pair is free: every run already folds correctly. The deep-import case fails everyone
for the same reason the round 75 export test does, so it is more of one existing failure rather than
a new one. Rate stays 0 of 10; the "minus the two universals" sensitivity drops from 1 of 10 to 0 of
10 because run 5 fails this third one as well.

Matrix: base repo base mode 337 pass, base repo new mode 157 of 157 fail, solution base mode 337
pass, solution new mode 157 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 2 re-measured, round 79

| Test | Runs failing |
| --- | --- |
| `a_bool_write_reached_through_a_chain_of_fragments_is_rejected` | 1 of 10 (run 6) |
| `a_bool_write_from_an_imported_fragment_is_rejected` | 0 of 10 |
| `a_bool_write_from_an_imported_fragment_chain_is_rejected` | 0 of 10 |
| `a_lone_bool_write_reached_through_a_chain_is_allowed` | 0 of 10 |

Rate stays 0 of 10, and 1 of 10 excluding the three import and assignment universals, unchanged from
round 78. Run 6 already failed seven tests, so nothing near passing moved.

Matrix: base repo base mode 337 pass, base repo new mode 164 of 164 fail, solution base mode 337
pass, solution new mode 164 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 2 re-measured, round 80

`a_fragment_body_of_predicates_or_suppression_matches_the_body_written_out` fails 0 of 10. Rate stays
0 of 10, and 1 of 10 excluding the three import and assignment universals. Run 5 is still clean apart
from those three.

Matrix: base repo base mode 337 pass, base repo new mode 169 of 169 fail, solution base mode 337
pass, solution new mode 169 pass. Determinism: new mode five times, base mode three times, identical
every run.

One fail-to-pass slip caught here: the first form of the predicate test compared a grammar that would
not build against one that would not parse, and both answered `TextXSyntaxError`, so it passed on
base. The metamodel is now built outside the comparison.

## Batch 2 re-measured, round 81

| Test | Runs failing |
| --- | --- |
| `a_five_deep_import_chain_is_listed_and_linked_whole` | 10 of 10 |
| `a_local_fragment_reaching_imported_ones_lists_and_links_them_all` | 10 of 10 |

Both land inside the import family every run already failed. Rate stays 0 of 10, and 1 of 10
excluding that family; run 5 remains clean outside it.

Mutation evidence for the depth case: capping the fragment listing at three levels, the fixed number
of passes the suggestion names, is caught by the five deep test and by nothing else in the file. The
three deep test passes that cap.

Matrix: base repo base mode 337 pass, base repo new mode 171 of 171 fail, solution base mode 337
pass, solution new mode 171 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 2 re-measured, round 82

| Test | Runs failing |
| --- | --- |
| `an_alias_written_beside_the_rule_it_stands_for_keeps_the_type` | 10 of 10 |
| `an_alias_matching_a_link_name_keeps_the_rule_settings_it_stands_for` | 3 of 10 (runs 2, 4, 9) |

Rate stays 0 of 10, and 1 of 10 excluding the transparent-alias and import family. Run 5 is still
clean outside it.

Matrix: base repo base mode 337 pass, base repo new mode 173 of 173 fail, solution base mode 337
pass, solution new mode 173 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 2 re-measured, round 83

| Test | Runs failing |
| --- | --- |
| `a_bool_assignment_reading_an_unusable_fragment_is_rejected` | 10 of 10 |
| `a_bool_assignment_reading_an_alias_stays_a_bool` | 0 of 10 |

Rate stays 0 of 10, and 1 of 10 excluding the alias and import family. Run 5 is still clean outside
it.

Matrix: base repo base mode 337 pass, base repo new mode 179 of 179 fail, solution base mode 337
pass, solution new mode 179 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 2 re-measured, round 84

| Test | Runs failing |
| --- | --- |
| `a_regex_reached_through_a_fragment_reads_as_the_regex_written_out` | 5 of 10 (runs 1, 2, 5, 7, 9) |
| `a_regex_fragment_beside_other_matches_reads_as_it_is_written_out` | 0 of 10 |

Rate stays 0 of 10. Run 5 now fails eight tests rather than seven, the new one among them; all eight
are in the alias, import and regex families.

Matrix: base repo base mode 337 pass, base repo new mode 189 of 189 fail, solution base mode 337
pass, solution new mode 189 pass. Determinism: new mode five times, base mode three times, identical
every run.

## Batch 3, four Nova runs, round 86

Fresh batch against the current description. All four: `description_clear` true, `tests_deterministic`
true, `agent_blame_unfair` false, difficulty "challenging". Run 1 reports an environment blocker, a
missing `memory_profiler` in tests/perf, which its own assessment says did not cause the graded
failures.

Before the cut, 0 of 4:

| Run | Failing tests |
| --- | --- |
| 1 | keyword pair, three-deep import, five-deep import, local-reaching-imported, imported chain listed whole |
| 2 | keyword pair, bool alias, alias link matcher |
| 3 | keyword pair, bool alias |
| 4 | keyword pair, imported same type, assignment through a fragment (6 cases), alias type |

After removing the keyword pair and the bool alias: run 1 fails 4, run 2 fails 1, **run 3 passes**,
run 4 fails 8. **Rate 1 of 4 = 25 percent.**

Matrix: base repo base mode 337 pass, base repo new mode 183 of 183 fail, solution base mode 337
pass, solution new mode 183 pass. Flakiness: new mode three times and base mode three times,
identical. Reverse-apply clean, `--output_path` on a directory exits 1, test.sh is 100755, leak scan
clean, 524 human-effective LOC.

## Batch 3 re-priced, round 87

Solution-quality fix for the terminal-fragment processor leak. Its regressions cost run 3 its pass
(0 of 4), so the fix was kept and those two tests dropped; the positive processor test costs nothing.

| Run | Fails |
| --- | --- |
| 1 | 4 |
| 2 | 1 (alias link matcher) |
| 3 | **0 - passes** |
| 4 | 8 |

**Rate 1 of 4 = 25 percent.** Matrix: base repo base mode 337 pass, base repo new mode 184 of 184
fail, solution base mode 337 pass, solution new mode 184 pass. Flakiness identical three times in
both modes. 526 human-effective LOC, leak scan clean, test.sh 100755, all artifacts ASCII.

Platform gates before this push: fairness PASS (`unfairTestCount` 0, 23 of 23 requirements covered, 0
suggestions; 14 `internal_coupling` tags, every one cleared in its own note and all on named
deliverables `_tx_fragments`, `defined_by`, `RULE_FRAGMENT`), task quality 8 pass 0 fail 0 uncertain,
description quality PASS.

## Batch 3 re-priced, round 90

Four coverage tests added for the three fairness suggestions; the round-82 RREL link-matcher test
removed in the swap that paid for them.

| Run | Fails | Note |
| --- | --- | --- |
| 1 | 6 | keyword-boundary family gone, import family remains |
| 2 | **0 - passes** | freed by the swap |
| 3 | 1 | the new imported-chain parse |
| 4 | 11 | alias, import and assignment families |

**Rate 1 of 4 = 25 percent.** Matrix: base repo base mode 337 pass, base repo new mode 194 of 194
fail, solution base mode 337 pass, solution new mode 194 pass. Flakiness identical three times.
526 human-effective LOC, leak scan clean, test.sh 100755, artifacts ASCII.

Removal precondition checked before the swap: the removed test was cited by one requirement, "a valid
assignment RHS fragment yields what its referenced rule yields", which retains two other covering
tests, so it was nobody's sole cover. The split propagation stays in the solution.

## False-positive check

Pending the batch. The pre-checks that run without agents are done.

Description-to-test map, both directions: all 21 clauses have a covering test, and every test traces
to a clause.

Forcing battery (round 106): cover is not force, so each guard against a reported wrong
implementation was re-proved by re-introducing that implementation. Two of four did not bite - the
never-instantiated guard (its test used a multi-part body and never reached the whole-body path) and
the terminal-bodied fragment on an assignment right side (parametrised only over rule references).
Both were closed by ADDING cases. All four now bite, each caught by the tests it should be.

Fixed-point trap audit: the transformation verb in the description is "written out in place".
Writing a fragment out twice is distinguishable from once because a fragment referenced twice is
asserted to make a list and a nested fragment is asserted to keep its place inside the outer body, so
a double write-out changes both multiplicity and structure.


## Batch 2026-09-15 (10x Nova/Nova) - 0/10, and it is a FAIRNESS result, not a difficulty result

| run | verdict | new tests | baseline | failures |
| --- | --- | --- | --- | --- |
| Nova_1 | FAIL_MISSED_REQUIREMENT | 170/185 | 340/340 | 15 |
| Nova_2 | FAIL_MISSED_REQUIREMENT | 160/185 | 340/340 | 25 |
| Nova_3 | FAIL_MISSED_REQUIREMENT | 174/185 | 340/340 | 11 |
| Nova_4 | FAIL_MISSED_REQUIREMENT | 164/185 | 340/340 | 21 |
| Nova_5 | FAIL_MISSED_REQUIREMENT | 168/185 | 340/340 | 17 |
| Nova_6 | FAIL_MISSED_REQUIREMENT | 165/185 | 340/340 | 20 |
| Nova_7 | FAIL_MISSED_REQUIREMENT | 173/185 | 340/340 | 12 |
| Nova_8 | FAIL_MISSED_REQUIREMENT | 165/185 | 340/340 | 20 |
| Nova_9 | FAIL_MISSED_REQUIREMENT | 162/185 | 340/340 | 23 |
| Nova_10 | FAIL_MISSED_REQUIREMENT | 165/185 | 340/340 | 20 |

No no-signal runs: every baseline is clean, `description_clear: true`, `tests_deterministic: true`,
no unfair flag, no environment blocker. The evaluator's own note calls it "difficult but fair ... the
reference implementation demonstrates that the feature is solvable". Agents land 86-94 per cent of the
suite, so these are near-misses, not collapses. Union of failed tests: 35 of 185.

### Kill counts by SURFACE (runs killed, not tests)

| runs | surface | in meta.md? |
| --- | --- | --- |
| 10/10 | assignment with a fragment on its right | NO - the word "right" never appears |
| 10/10 | a fragment naming the rule that matches a link | NO - "link" only ever meant the PlantUML arrow |
| 10/10 | export over transitively imported fragments | NO - "import" never mentions exports, "depth" absent |
| 8/10 | no object processor runs for a fragment | NO - "processor" never appears at all |
| 7/10 | a rule whose name merely BEGINS with fragment | NO - the prose covers only the exact name |
| 3/10 | `split` read through a fragment matcher | yes, via the new clause |
| 1/10 each | eight scattered singles | yes |

### Offline pricing, from the stored JUnit

| forgiven | rate |
| --- | --- |
| as shipped | 0/10 |
| + assignment RHS | 0/10 |
| + link naming | 0/10 |
| + transitive export | 0/10 |
| + no-processor | 1/10 |
| + word boundary | 4/10 |
| + split | 5/10 (over the HARD ceiling, at the STANDARD one with no headroom) |

The three universal misses forgiven TOGETHER still give 0/10, so no single cut rescues this batch.

### Why this is unfairness and not difficulty

verifyFairness passed with 22 requirements all covered because it checks description -> test (is every
described thing tested). The failing direction is test -> description (is every tested thing
described), and five surfaces fail it. That is the direction that produces both an unfair task and a
false positive, and it is exactly what the batch exposed.


## Batch: 11 Nova runs on the 204-case bundle

| run | platform verdict | new tests | baseline | replay on corrected suite |
| --- | --- | --- | --- | --- |
| Nova_1 | FAIL_MISSED_REQUIREMENT | 203/204 | 340/340 | fail (2) |
| Nova_2 | FAIL_MISSED_REQUIREMENT | 186/204 | 340/340 | fail (12) |
| Nova_3 | FAIL_MISSED_REQUIREMENT | 186/204 | 340/340 | fail (10) |
| Nova_4 | PASS_LEGITIMATE | 204/204 | 340/340 | **fail - FALSE POSITIVE closed** (imported RHS) |
| Nova_5 | PASS_LEGITIMATE | 204/204 | 340/340 | **PASS - genuine** |
| Nova_6 | FAIL_MISSED_REQUIREMENT | 195/204 | 340/340 | fail (5) |
| Nova_7 | FAIL_MISSED_REQUIREMENT | 200/204 | 340/340 | fail (3) |
| Nova_8 | FAIL_MISSED_REQUIREMENT | 196/204 | 340/340 | fail (8) |
| Nova_9 | PASS_LEGITIMATE | 204/204 | 340/340 | **fail - FALSE POSITIVE closed** (regex group) |
| Nova_10 | (no verdict) | 198/204 | 340/340 | fail (7) |
| Nova_11 | FAIL_MISSED_REQUIREMENT | 193/204 | 340/340 | fail (7) |

Platform rate 3/11 = 27%. After closing both false positives: **1/11 = 9%**, solvable and at the
corpus-modal outcome. No run flagged the task unfair; no environment blockers; every baseline clean.
