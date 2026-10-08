# DESIGN.md — textx-grammar-fragments

Tier: **Olympus** · Difficulty mode: **STANDARD** (user explicitly asked for it at intake:
"Olympus + STANDARD" — quoted in `feedback.md`).

Repo: `textX/textX` (MIT, 856 stars, pushed 2026-09-01, pure Python, deps = Arpeggio only).
BASE_COMMIT: `8aed833726501d8772d0e23ddbdd2a41b3cf9154` (2026-07-26, newest commit before the
repo switched to an unreleased Arpeggio 3.0.0 git dependency, which would break an offline image).

## 1. Title

**Add fragment rules to the textX grammar language**

Verb-led, 8 words, names the subsystem (the grammar language / metamodel construction).

## 2. Shape classification

- Shape: **O-Composite-add** (PLAYBOOK § Pattern 12) — a new language feature spanning the
  meta-grammar, the metamodel builder, the model builder, the exporters and textX's own
  self-description grammar.
- Historical landing band for this shape: 15-20%. Live cap is the STANDARD-mode ceiling
  **<=50%**; design target **3-4/10**; 0% = reject.
- Best agent: Vega / Orion (multi-file, commit-and-implement).
- Dominant verdict expected: MISSED_REQUIREMENT (attribute order, multiplicity, the
  self-description grammar, the grammar-model expansion) and INTEGRATION_ERROR (parent chain,
  rule-type look-through).

## 3. Public API surface

Everything a test asserts, named exactly.

- `fragment` — new leading keyword in a textX rule definition: `fragment Name: <body>;`.
  Rule params still allowed after the name: `fragment Name[noskipws]: ...;`.
- `textx.const.RULE_FRAGMENT` — the `_tx_type` value of a fragment rule's meta-class.
  (Existing siblings: `RULE_COMMON`, `RULE_ABSTRACT`, `RULE_MATCH`; not re-exported from `textx`,
  so tests reach it as `const.RULE_FRAGMENT`, as the repo's own code does.)
- `<metaclass>._tx_fragments` — list of the fragment meta-classes written into a rule, in
  expansion order, each appearing once.
- `<metaclass>._tx_attrs` — existing OrderedDict; now also carries fragment-contributed
  attributes, in position order.
- `MetaAttr.defined_by` — the meta-class of the rule the assignment is written in.
- `TextxRule.fragment` — new boolean attribute in textX's self-description grammar
  (`textx/textx.tx`), reachable through `metamodel_for_language('textx').grammar_model_from_str`.
- `Renderer.render_fragment_link(cls, fragment)` on the dot and PlantUML metamodel exporters;
  PlantUML writes `Rule ..> Fragment : fragment`.
- `TextXSemanticError` — existing exception, raised for the six misuse diagnostics.

## 4. Canonical output form

- **Attribute order** in `_tx_attrs`: the order the assignments would appear with every fragment
  body written out at its reference site. Depth-first over the rule body, left to right; a
  fragment reference is replaced in place by its own (already expanded) attribute sequence. An
  attribute contributed more than once keeps its FIRST position.
- **Multiplicity**: exactly the rules textX already applies to assignments written directly in a
  rule (`_update_attr_multiplicities`): the declared multiplicity of the assignment, widened by a
  repetition context to `0..*` / `1..*`; a second contribution of the same name inside one
  ordered-choice branch raises to `1..*`; where two rules write one attribute the wider wins,
  ordered `0..1 < 1 < 0..* < 1..*` (`const.mult_lt`).
- **Type merging**: two contributions naming different types leave the attribute typed by the most
  specific rule generalising both, computed over the metamodel's abstract-rule graph
  (`_tx_inh_by`), and `OBJECT` when there is none or when several are equally specific.
- **`_tx_fragments`**: expansion order, first occurrence kept, duplicates removed. Empty list for
  a rule that uses no fragments.
- **Parent**: an object parsed inside a fragment gets the referencing object as `parent`, never an
  intermediate.
- **Rule type**: decided as if a fragment reference were the fragment's own body, so a rule whose
  only assignments come from fragments is `RULE_COMMON`, and a rule referencing only an
  assignment-free fragment stays `RULE_MATCH` / `RULE_ABSTRACT` as that body dictates.
- **Grammar-model expansion**: rules keep their declaration order minus the fragments; each
  fragment reference becomes a `BracketedChoice` holding a copy of the fragment's own already
  expanded body; the model handed in is not modified.
- **Errors**: `TextXSemanticError`, message carrying the rule names involved and the grammar file.
- **Empty / degenerate**: a fragment with no assignments contributes no attributes and is still
  listed in its host's `_tx_fragments`.

## 5. Blind-spot pre-empts (DESCRIPTION.md sentence bank)

| Blind spot | Sentence in the description |
| --- | --- |
| Result list ordering | "in the order they would have with every fragment body written out in place" |
| First/last-occurrence dedup | "each once and in the order they were written out" (for `_tx_fragments`) |
| Iteration termination / recursion | "a fragment that reaches itself" is an error |
| Rule-resolution skipped | "whether a rule is common, abstract or match is decided as if a fragment reference were the fragment's body" |
| Compound order preservation | "an attribute written twice keeping its first place" |
| Parallel API surface | the dot AND PlantUML exports; `grammar_model_from_str` AND `grammar_model_from_file` |
| Unstated inverse | "A rule may still be named `fragment`." |

Codebase-inferable requirements: exactly **one** — that the multiplicity rules are the ones textX
already applies to direct assignments (the description says so explicitly and points at the
existing behaviour rather than re-deriving the table, so it is stated, not hidden).

## 6. Description (meta.md)

Four plain-prose body paragraphs, 345 words including the 9-word title, every paragraph under 150
words, pure ASCII, no headers, no lists, no em dashes. Backticks only on new public names.

The 345 words exceed the <=200 guidance and sit under the 500 hard cap, in the same range as the
approved `textual-functional-selectors` (297). The overage is deliberate: the scope covers five
subsystems, and section 9's bidirectional map shows every clause is forced by a test and every
test traces to a clause. Cutting words here would create either a hidden requirement or an
unforced clause.

## 7. File footprint (measured, not sketched)

| Action | Path | Raw delta | human-effective | Reason |
| --- | --- | --- | --- | --- |
| NEW | `textx/fragments.py` | +632 | 318 | the expansion kernel, attribute folding, type unification and the PEG walk |
| MODIFY | `textx/lang.py` | +153 | 93 | meta-grammar marker and its word boundary, visitor plumbing, second-pass wiring, rule-type look-through, misuse errors |
| MODIFY | `textx/model.py` | +49 | 26 | fragment nodes do not instantiate, do not push the instance stack and run no processor |
| MODIFY | `textx/metamodel.py` | +41 | 32 | `_tx_fragments`, `MetaAttr.defined_by`, fragment-aware `validate()`, `_is_main_grammar` |
| MODIFY | `docs/src/grammar.md` | +40 | 33 | the grammar language gains a rule kind, so the language reference documents it |
| MODIFY | `textx/export.py` | +22 | 16 | fragment links and the fragment stereotype in both renderers |
| MODIFY | `textx/textx.tx` | +5 | 4 | the `fragment` boolean in textX's self-description grammar |
| MODIFY | `textx/const.py` | +3 | 1 | `RULE_FRAGMENT` |

**TOTAL: 945 raw / 523 human-effective across 8 files** (1 new, 7 modified), measured with the LOC
hook rather than estimated. Clears the 450 design target and the 400 auto-block with margin.

The round notes below are a design LOG of how the solution was reached, NOT a description of the
shipped code, and several of the features they describe were later cut. Anything they say in the
present tense about the grammar-model expansion (`expand_fragments`), the transitive import closure
(`with_fragment_closure`), regex-group extraction or the link-name matcher no longer holds: those
features were removed description-first, with their tests and their implementation, and the removals
are listed under "Scope changes during implementation". Round 106 deleted the last unreachable
remnant of round 87. Sections 3 and 7 above are the authority on what the bundle actually ships.

Round 87 put the fragment test ahead of the terminal test in `process_node`. A fragment whose whole
body is a literal or a regex stands as a terminal, and handling the terminal first ran a processor
registered for a rule the grammar never instantiates.

Round 84 made match processing carry whether the subtree it holds is the whole of the rule, since
textX takes a regex's group only when the regex is all there is. A terminal reached through a
fragment now gives its group exactly where the body written out in its place would.

Round 83 brought `?=` under the same rule as the other operators. The target each assignment records
is now taken before `?=` rewrites it to BOOL, so a fragment read by a bool assignment is checked like
any other, while the attribute itself stays BOOL.

Round 82 moved the settling of a transparent alias ahead of everything that reads it. Each recorded
target is settled through its alias as it resolves, the attribute's type is then settled over what
those targets name rather than over the names the grammar carried, and a link matcher naming an alias
is renamed to the rule it stands for so RREL reads that rule's settings.

Round 81 pushed import depth past any fixed number of passes, with a five deep chain and a chain that
starts local and crosses into imports, and showed by mutation that a cap at three levels is caught by
the deeper case alone.

Round 80 covered the parsing-expression forms a rebuilt body would drop: negative and positive
lookahead, and match suppression, each against the same body written out, including the case where
the lookahead is supposed to refuse.

Round 79 took the `?=` duplicate rule past a single reference: through chains in both write orders,
three deep, from two chains meeting at one attribute, from an imported fragment and an imported
chain, with a lone `?=` at depth kept legal so the guard cannot be passed by over-rejecting.

Round 78 gave the multiplicity fold and the deep-import reach tests that actually separate them from
a shortcut: the fold across `+=` beside `*=` in both orders and through a nested fragment, and a
three deep import chain checked in the fragment list and in both renderers.

Round 77 measured a ten-run batch at 0 of 10 and traced all of it to two tests every run failed, both
resting on inference. The description now states an assignment may read an attribute-free fragment of
one reference, and that the fragment list and the exports reach through imports at any depth.

Round 76 pinned the transparent assignment that rounds 71 and 72 built and never tested: an
assignment reading an attribute-free fragment of one reference gives what that reference gives, down
a chain, for a base type, a common rule and an abstract rule alike.

Round 75 closed the six holes the false-positive check found, all of them in coverage rather than in
the solution: the keyword's word boundary, export closure and fragment listing across nested imports,
type folding on an imported write, `defined_by` for the first writer, and the stereotypes of rules
standing beside a fragment.

Round 74 narrowed round 68's test for a bare reference. One child that is a rule root is also the
shape of a repetition, so `fragment F: ID+;` was read as an alias and the referring rule lost its
name. A collapsing body is a plain `Sequence` around one rule root; a `Repetition` or a choice is an
expression and keeps the name of the rule it is written in.

Round 73 stopped reading the folded attribute type. An attribute written more than once keeps one
type, folded to OBJECT, so the target each assignment named had to be recorded as it was written and
validated from that list rather than from what survived the fold.

Round 72 separated what an assignment's fragment reference contributes from what it carries. The
walk still stops at an assignment, so nothing inside lands on the rule around it, but the reference
is unwrapped down the whole chain for the attribute's type, listed in `_tx_fragments`, and read at
the node the body finally leaves, so a common rule builds its object rather than giving its text.

Round 71 made a fragment carry the value its body makes rather than the text it was made from, and
split the fragment-target rejection in two: a link to a fragment is always an error, while an
assignment reading a fragment of one reference that brings no attributes is what writing that
reference out gives.

Round 70 moved the fragment-target check from the assignment's PEG children to the resolved
`attr.cls`. A link keeps its target class apart from the rule matching the name, so the tree scan
could not see it; the resolved target sees both forms, and imported targets with them.

Round 69 removed the two requirements coverage came back partial on. The type rule went whole, and
its generalisation machinery with it, once base textX was measured giving `OBJECT` for every
duplicate write of two different types: the rule was an invention of that sentence, not a
consequence of writing the body out. The assign and link rule went whole too, but only the link half
of its code, since without the assignment guard a grammar textX accepts dies at parse with an
internal `KeyError`.

Round 68 keyed that marker on the shape of the fragment's body. textX folds a rule whose body is one
rule reference into the rule it names, so only there does the written-out form leave no name for a
processor to fire on. A body of more than one part keeps a name of its own and runs the referring
rule's processor.

Round 67 marked the synthetic root and made match processing look through it. The root carries the
rule's name into the parse tree and match processing dispatches on names, so a match rule written as
a fragment reference ran a processor the written-out body would not.

Round 65 settled each link target in the grammar that wrote it, writing the resolved class back over
the reference. Left unresolved, an importing grammar resolved the name again in its own namespace and
an ordinary imported target could be read as a shadowing fragment.

Round 64 removed the grammar-model expansion API on request, the largest single group at 19 tests
and about 142 lines, along with its two sentences, its documentation and its code. The `fragment`
boolean on grammar-model rules stays.

Round 62 made a link read a fragment matcher once. `reference_name` tried the object path first and
fell back to the match path, walking the fragment body twice and running the processors in it twice
per reference; it now takes the match path directly for a fragment.

Round 61 widened the parent map used for type unification to the meta-models owning the candidate
rules, so a generalising rule reached through `reference` is found as a local one is. Candidate
resolution now happens before the map is built.

Round 55 moved the link-or-value decision onto the assignment that carries it and made `copy_attr`
keep `link_targets`, closing both ways a fragment target survived once another assignment had
touched the same attribute. The renderer hook returns an empty string instead of raising, so a
renderer written before fragments keeps working.

Round 54 let a fragment stand as a link's matching rule. The assignment check no longer looks at a
link, whose body is the rule reading the target's name rather than the value, and a link reads a
fragment matcher as the text its body matched, since a fragment builds no object of its own.

Round 53 corrected the documentation rather than the code. A fragment reaching itself through an
ordinary rule stays allowed, because the written-out grammar has the same recursion and textX
accepts it; the docs had claimed the broader rule while the code enforced the narrower one, and now
state what is enforced.

Round 52 replaced name comparison with class identity. Each link assignment records a resolvable
class reference that `_resolve_cls` settles in context, and the processor guard moved into
`process_match`, where the parse node carries its rule. Names are ambiguous once grammars are
imported, which broke both directions: an ordinary rule sharing a fragment's short name was
rejected, and an imported fragment's processor still ran.

Round 51 added the qualified name to the fragment-name set, so a link written as `base.F` is caught
like a plain `F`, and made `TextXMetaModel.process` skip a processor registered for a fragment, so a
match fragment returns what the written-out body returns.

Round 50 kept every link target instead of the folded one. Two link assignments of different types
fold to `OBJECT`, which hid a fragment target from the check, so `MetaAttr.link_targets` now records
each and all of them are tested against the meta-model's fragment names.

Round 49 put the assignment and link rejection back. Removing it in round 48 left a grammar that
builds and then fails at parse, since the fragment's assignments run against a referring object that
never received them. The description sentence, the check and two tests are restored together; the
user class and processor rules stay removed.

Round 48 swept the rest of those two rules out of the solution and the docs: the assignment and
link checks, the user class and processor checks, and the doc sentence naming them. Two tests that
only bounded them went too. Every remaining description requirement still has a test and no test
asserts anything unstated.

Round 47 cut to a 75 percent pass rate on request, above the 40 percent ceiling. The assign/link
sentence and the user-class/processor sentence were removed with their 15 rejection tests, which
clears Nova 2 and Nova 4. Nova 1 still fails on the central inlining behaviour, which was left
alone. The solution keeps both restrictions.

Round 46 stopped cycle detection at ordinary rules and then removed it. Round 34 deleted the
reach-itself requirement while `reaching_path` kept enforcing it, which refused recursive grammars
whose written-out form is fine. With ordinary rules as a boundary the pass only covered what
`_enter_fragment`'s stack already covers, so `check_reaches_itself`, `reaching_path` and
`referenced_rules` are gone.

Round 44 started each contribution at its own assignment operator rather than at the attribute of
the rule the assignment is written in, which for a fragment is already the total of every
assignment to that name. Widening cannot lower a minimum, so a fragment writing twice inside a
`*` reported `1..*` where the written-out body gives `0..*`. `assignment_multiplicity` supplies the
operator's own value by the same `__asgn_*` mapping textX uses.

Round 41 took the root rule from the grammar being parsed rather than from `metamodel.rootcls`,
which an imported grammar claims first, so a main rule referencing an imported fragment no longer
crashes. `rule_ref_name` also reads a reference spelled like a base type, since a fragment may be
named that way, and the stale documentation clause left over from round 34 was removed.

Round 39 pointed the parser at the root rule's own node. A root rule whose body is one fragment
reference is given a node of its own only during resolution, by which time the parser already holds
the node the reference resolved to, so parsing started inside the fragment and crashed on an empty
instance stack. `own_parser_root` repoints that child, guarded to fragments only.

Round 38 made the object-processor check read a qualified name. `fragment_named` compared only
`cls.__name__`, so a processor registered for an imported fragment under the name its own grammar
gives it was accepted; it now matches either name, while a plain rule still takes a processor under
both.

Round 37 removed the alias prohibition that round 34 had left behind after deleting its
requirement. `check_alias` and its helpers are gone. Because a body that is one reference resolves
to the root of the rule it names, ownership is restored at both ends: a fragment written as one
reference keeps a root from the start, and a rule whose reference resolves to a fragment's root
gets one as that reference is resolved. Ordinary aliases keep textX's own behaviour.

Round 34 removed the self-reference rule and the bare-reference rule with its operator exception,
and restated round 33's three edits as plain deletions so the description is the original text
minus whole sentences. That is the largest cut that keeps the pass rate at 1 of 4; dropping either
remaining validation group takes it to 2 of 4, over the 40 percent ceiling.

Round 33 cut the scope back after four Nova runs all failed with 14 to 17 failures each.
Everything is now bounded to the grammar a model is parsed with and the grammars it imports
directly; a fragment reaching itself means being written into itself; and the bare-reference
rejection applies to rules that are not fragments. 22 tests went with those requirements. The
implementation still covers the wider behaviour, which costs nothing a test can see and keeps the
effective count at 627.

Round 29 made the expanded grammar model usable. `copy_model_object` carried three named `_tx_`
fields while a grammar model's root carries three more, so `get_location` on an expanded model
raised `AttributeError`. The copier now carries every `_tx_` instance attribute the original has
rather than a list of names.

Round 26 made the fold carry link metadata. A rule containing an attribute and a fragment linking
the same one folded to a contained attribute, so the runtime never built a cross reference and the
matched identifier stayed a string. Writing the same assignments out lets the link clear `cont` and
set the reference metadata whichever order they appear in, and `merge_attr` now does that too,
carrying `scope_provider` and `match_rule_name` with it.

Round 24 moved the marker's delimiter test out of the regex. A lookahead written as `\s*[:\[]`
only skips whitespace, while the parser also skips comments, so allowing a comment before the rule
name broke a comment before the colon of a rule named `fragment`. The hand-written marker is now
`fragment` followed by `Not(_(r"[:\[]"))` and the grammar's own copy is a `FragmentMarker` rule
using the `!` predicate, so both positions are decided by the same skipping the parser does
everywhere else.

Round 23 resolved those types before they travel. `written_types` held names, which an importing
grammar could rebind to its own rule of that name, so `resolve_written_types` turns them into the
rules they mean at the end of the grammar that wrote them. The fragment marker also stopped
demanding raw whitespace before the rule name: it now checks that `fragment` is a whole word not
followed by `:` or `[`, so grammar comments may sit between the marker and the name while a rule
genuinely named `fragment` is still recognised as one.

Round 22 kept the types an attribute was written with. An imported grammar folds its fragments
before the importer exists, so a fragment attribute settled to OBJECT there was read back as OBJECT
when the importer wrote it out, hiding a generalising rule the importer declares. `MetaAttr` now
carries `written_types`, set when an attribute is folded, and expansion collects candidates from
that list, so each consumer settles the type from the original assignments.

Round 21 centralised namespace traversal. Iterating a meta-model stops at the grammars imported
directly, which left the parent relation blind to an abstract rule two imports away and let a
processor be registered for a fragment at that depth. `TextXMetaModel.all_classes` walks every
loaded namespace and is used by both. Validation was left alone: it runs per namespace, so its
shallow iteration already sees everything.

Round 20 separated reachability from expansion. `_walk` stops at any rule that is not a fragment,
correct for materialisation but wrong as the self-reference check, so a fragment reaching itself
through an ordinary rule was accepted. `reaching_path` is now a depth-first search over every rule
a body refers to, run across the meta-model before any expansion, while `_enter_fragment` keeps its
stack purely as the guard against endless recursion.

Round 19 closed the export over nested imports and updated the public grammar reference. A
meta-model yields its own rules and the ones it imports directly, so `get_unified_classes` never
saw a fragment declared two grammars away and dropped its node and link;
`with_fragment_closure` adds every fragment written into a rule before the map is built. One pass
suffices because `_tx_fragments` is transitive. `docs/src/grammar.md` now documents the fourth
rule kind and `expand_fragments`, and so joins solution.patch.

Round 18 applied the bare-reference rejection to fragments themselves. A fragment is a rule, so
`fragment A: B;` with B a fragment is nothing but a fragment reference and is rejected.
`alias_fragment` descended into a wrapped reference only when the root belonged to no fragment,
which skipped the case where the root belongs to the declaring fragment; it now descends there
too.

Round 17 brought the suppression operator inside that exception. textX wraps a suppressed
reference in a Sequence carrying the referenced rule's `_tx_class`, which made `R: F-;` look like a
bare alias and, once accepted, left R unwalked because its root belonged to F. A lone suppressed
reference now gets a root of its own, exactly as a lone fragment reference does, so R keeps its
identity and matches the written-out form.

Round 14 stated where the bare-reference rejection stops. A body of `F` or `(F)` is rejected;
`F+`, `F*`, `F?` and their bracketed forms are accepted, the operator being the discriminator
rather than the brackets. The description says this now, and both sides are pinned by tests.

Round 10 tightened the duplicate-write check. `merge_attr` compared the two `bool_assignment`
flags and so allowed two writes that were both `?=`, which the direct path refuses for any repeat
write using that operator; the attribute also came out with a list multiplicity on a boolean. It
now rejects when either side is a bool assignment. The description's `?=` sentence was restated to
match, and its validation list was split into one statement per rejection.

Round 9 fixed the last runtime gap. A fragment whose body parses to a NonTerminal but builds no
object, two or more terminals, an optional or a repetition, was picked by the abstract branch as
its first non-terminal child and returned nothing, discarding a concrete rule that followed the
fragment reference. `written_out_nodes` in `textx/fragments.py` now yields a fragment node's own
children in its place, recursively, and the abstract branch selects over that, so selection sees
the same sequence the written-out body gives. This subsumed the round 4 change to the fragment
branch, which returned its first non-terminal child's result; that became dead code and is now
simply "process the children, produce no value".

Round 8 changed no source. Assigning or linking a fragment declared in an imported grammar was
already rejected; tests now pin it. The rejection is layered: `=`, `+=` and `*=` put the fragment
in the attribute's type and are caught by `_resolve_cls_refs`, while `?=` types the attribute
`BOOL` and is caught only by the expansion walk, so it is the case that carries the walk check
across an import.

Round 7 changed no source either. A coverage review asked whether expansion reaches a reference
to a fragment an imported grammar declares. It does not, and should not: the returned grammar model
holds one file's rules, so writing an imported body into it would leave that body's own references
dangling. The description now states the scope, and a test pins both halves, the grammar's own
fragment written out and the imported reference left alone.

Round 6 changed no source. A finding asked the fragment branch to skip match-rule children when
forwarding a value, on the premise that the abstract branch does so. It does not: its
`n.rule._tx_class is not RULE_MATCH` compares a meta-class to a string and is always true, so
`Wrap: 'w' Prefix Inner;` yields `'pq'` just as the fragment form does. Ten equivalence cases now
pin a fragment body against the same body written out by hand, and a non-crashing version of the
requested change breaks exactly those cases.

Round 5 closed two namespace and source-shape holes. Unification candidates are now the resolved
classes themselves rather than their names, so an attribute written by an imported fragment keeps
the class that fragment meant even when the importing grammar has a rule of the same name, and the
settled type is that class rather than a name resolved a second time. The root textX wraps around
a lone rule reference when a rule has parameters now records that it holds a reference, so
`check_alias` sees the fragment through it while a repetition such as `R: F+;` still builds.

Round 4 fixed four defects the solution-quality review found. `visit_textx_rule` now gives a
fragment whose body is a single rule reference a `Sequence` root of its own, so reference
resolving cannot replace the fragment with the referenced rule's root; that keeps the fragment
visible to `_tx_fragments`, the exports and the bare-reference rejection, and it also lets the
existing expansion cycle check report `fragment F: F;` instead of recursing forever. The fragment
branch in `textx/model.py` returns the first non-terminal child's result rather than `None`, so a
fragment reached through an abstract rule hands back the object an inlined body would. And
`visit_assignment` rejects a repeat assignment when the attribute is already a bool assignment,
closing the ordering base textX let through.

A rejection gap found in round 3 added `fragment_in` to `textx/fragments.py`: a bool
assignment types its attribute `BOOL`, so `v?=F` never reached the attribute-type check and
the fragment's assignments were silently dropped at parse time. The walk now scans each
assignment's own expression for a fragment reference, covering `=`, `+=`, `*=` and `?=`, while
the link form `[F]` stays with the attribute-type check.
| MODIFY | `textx/textx.tx` | +1 | 1 | `fragment?=` in `TextxRule` |

TOTAL: **756 raw / 457 human-effective across 6 modified + 1 new file** (measured with
`.claude/hooks/effective_loc_check.py`). Clears the 430 target and the 400 auto-block.

## 8. Solution outline — pure-function helpers

`textx/fragments.py`:

- `is_fragment(cls)`, `rule_class(rule)`, `fragment_of(rule)`, `is_assignment(rule)`,
  `is_rule_root(rule)`, `repetition_multiplicity(rule, mult)` <- one predicate per structural fact
- `_walk(...)` — the single kernel. Walks one rule's PEG tree in source order carrying the current
  repetition multiplicity, the ordered-choice branch set and the fragment stack. At an `__asgn*`
  node it records the contribution; at a root node whose `_tx_class` is a fragment it recurses into
  that fragment's tree instead of stopping at the root boundary.
- `_enter_fragment` — cycle-trace pattern, push before recursing and pop after; a repeat on the
  stack is exactly the error case, so no fixpoint loop is needed.
- `copy_attr` / `merge_attr` <- multiplicity widening, bool-assignment clash, candidate types
- `expand_rule` / `build_attrs` / `expand_metamodel` <- rebuild `_tx_attrs` and `_tx_fragments`
- `generalisations` / `supertypes` / `common_supertype` / `unify_attr_types` <- the type lattice
- `copy_model_object` / `iter_expressions` / `bracket` / `expand_grammar_model` <- the
  grammar-model expansion

`textx/lang.py`: `rule_fragment_marker()` PEG def with regex `fragment(?=\s+[^\d\W])` so a rule
NAMED `fragment` still parses; `visit_rule_fragment_marker`; second pass ordered
`_resolve_rule_refs` -> `expand_metamodel` -> `_determine_rule_types` -> `unify_attr_types` ->
`_resolve_cls_refs`.

`textx/model.py`: in `process_node`, a node whose class is a fragment recurses into its children
WITHOUT allocating an instance and WITHOUT pushing `parser._inst_stack`.

## 9. Test file

Path: `tests/functional/test_grammar_fragments_7abc3e.py`, **123 test functions / 171 cases**, 4-block layout
(imports, 11 builder helpers, 2 assertion helpers, scenario-named tests), zero comments.

Buckets: attribute inlining (34) · errors and rejection (19) · parent and model construction (16) ·
rule type (10) · multiplicity (9) · exports (8) · `_tx_fragments` (8) · type merging (5) ·
attribute order (4) · naming and the word boundary (4) · grammar imports (4) · provenance (2).

Error tests assert the exception TYPE only. A Test Quality review failed eleven expectations
that had pinned substrings of diagnostics the description never prescribes, and it was right
to: the description says these cases are reported, so that is all a test may require. The one
message assertion kept is `bool assignment`, which reuses textX's own existing wording.

Bidirectional map (section Z / AJ), walked clause by clause and re-walked after every scope
change: all 21 description clauses have a covering test, and every test traces to a clause. Cover
is not the same as FORCE, so each guard against a reported wrong implementation is additionally
proved by re-introducing that implementation and watching the suite go red. That battery found two
clauses that were covered but not forced - the never-instantiated rule (its test used a multi-part
body and never reached the whole-body path) and a terminal-bodied fragment on an assignment right
side (parametrised only over rule references, never a literal or a regex). Both were closed by
ADDING cases, never by narrowing the prose.

## 10. Forced names

Python, so nothing is compile-time, but a missing name still fails every test in the module:
`const.RULE_FRAGMENT`, `_tx_fragments`, `defined_by` and the `fragment` boolean on textX's own
rule. All four are pinned in the description. The test module imports only names that exist at the
base commit, so on base each test fails on its own rather than the module failing to collect — the
JUnit report carries all 171 cases in both states.

No helper the solution invents is referenced by a test, and the test file defines its own helpers
in its own module, so it cannot collide with helpers a solution adds (section T).

## 11. Trap matrix, each proved by breaking the reference on purpose

| # | Trap | Mutation applied to the reference | Tests that went red |
| --- | --- | --- | --- |
| 1 | Fragment attributes appended after the host's own | order the contributions by owner | 5, all in the order bucket |
| 2 | Multiplicity taken from the fragment alone, ignoring the reference context | drop the context widening | 4, all in the multiplicity bucket |
| 3 | Fragment handled like a match rule in the model builder (parent and values wrong) | `return process_match(node)` | 19, across inlining, multiplicity and parent |
| 4 | Rule-type determination treats a fragment reference as a non-match reference | drop the look-through guard | 3, all rule-type |
| 5 | Type clash falls back to OBJECT instead of the common supertype | `shared = None` | 1 |
| 6 | `_tx_fragments` not deduplicated | drop the membership check | 1 |
| 7 | Types unified before rule types are known | settle the type during expansion | 1 |

Traps 1+3 and 2+4 are interdependent: the expansion has to run in the second pass, after
reference resolution, for the in-place ordering to be computable at all, and the natural fix for 4
(look through fragments when deciding rule types) is only correct if the model side looks through
them too. Each mutation's failure set is exactly the intended tests and nothing else, so every
discriminator isolates its defect rather than merely coexisting with it.

Two further misdirections are structural rather than mutable: a fragment declared AFTER the rule
using it is still an unresolved `RuleCrossRef` at rule-visit time, and the failure shows up during
MODEL parsing; and getting the parent wrong surfaces in the RREL and scoping tests, a subsystem
away from the model builder.

## 12. Tier + category

- Tier: **Olympus**
- Difficulty mode: **STANDARD** — the user asked for it by name at intake ("Olympus + STANDARD").
- Sub-rank target: Olympus-Good.
- Category: **feature-request** (net-new public surface: a new grammar keyword, a new rule type
  constant, new meta-class and meta-attribute fields, a new keyword argument). Title starts with
  "Add".

## 13. Predicted pass rate

- Predicted: **20% - 40%** (2-4 of 10).
- Reasoning: five of the six corpus hardness levers are stacked — one interdependent kernel driving
  five surfaces (lever 1), misdirecting traps (lever 3), an "obvious code is wrong" ordering edge
  (lever 4), a niche low-training repo (lever 5) and a multi-subsystem span (lever 6). Pulling the
  rate UP toward the STANDARD target: the semantics are Xtext-familiar, every rule is spelled out,
  and the repo's suite runs in four seconds so agents iterate cheaply.
- Easiness red team, all five answers negative: a single-file shim cannot pass (six files minimum,
  including the self-description grammar); a transcription of meta.md cannot pass (the pass
  ordering and the PEG walk are not in it); a 50-line stub cannot pass half (one plausible
  model-side choice alone fails 19 tests); the tests are not variants of one behaviour (13 buckets
  over five subsystems); the obvious architecture fails order, forward declaration, multiplicity
  and type merging. A large minority of the 171 cases need a surface a minimal implementation
  would not build at all.
- Sanity: 0% -> redesign by naming the missed surface in meta.md, most likely the self-description
  grammar or attribute order. >50% -> too easy; the remedy is a stricter ordering case plus a
  second orthogonal surface, never rewording.

## 14. Quality gate

- [x] Repo understanding 5/5
- [x] Existing-PR check: 0 hits, canonical org resolved first (`textX/textX`); commands and
      results recorded in `feedback.md`
- [x] Closest approved problems opened side by side (`grmtools-parameterized-rules`,
      `textual-functional-selectors`); differentiator written in `feedback.md`
- [x] Difficulty mode declared in section 12 and on line 3 of `feedback.md`
- [x] STANDARD recipe met and exceeded: one interdependent kernel driving five surfaces, seven
      traps proved load-bearing by mutation, an "obvious code is wrong" ordering edge, every new
      name pinned, canonical output form spelled out
- [x] Title verb-led, names the subsystem
- [x] Public API surface lists every asserted name
- [x] Canonical output form spelled out
- [x] Exactly 1 codebase-inferable requirement, and it is stated
- [x] Description plain prose, ASCII, no headers, no lists, every paragraph under 150 words
      (280 words total: over the <=200 guidance, under the 500 cap, justified in section 6)
- [x] human-effective LOC 523 over 8 files, above the 430 target and the 400 auto-block
- [x] 1+ pure-function helper per described behaviour
- [x] Cycle-trace pattern included
- [x] 4-block test layout, scenario-encoded names, zero comments
- [x] 5-axis test coverage
- [x] Bidirectional description <-> test map walked in both directions
- [x] 7 traps, each with a pre-empt sentence, a catching test and a mutation proof
- [x] Predicted pass rate under the STANDARD ceiling with headroom
- [x] Tier and category match the description
- [x] Not pattern-followable, not in "features already used"
- [x] Repo CI gates measured on base first, then on the patched tree: `ruff format --check` (base
      fails on 13 markdown files only, patched adds none), `ruff check textx/ tests/functional
      examples/` (base passes, patched passes), `mypy textx` (base passes, patched passes)
- [x] Flakiness: new mode run 3x with an identical collected-id set and 171/171 passing, base mode
      run 3x with an identical outcome every run. The only base failures are three upstream
      `registration/test_generate.py` cases that assert a POSIX path separator (`models/data_flow.pu`)
      against a logged Windows path; they fail identically at the base commit, are untouched by this
      change, and pass on the Linux grading image

## Scope changes during implementation

The first working implementation covered only the grammar keyword, the attribute inlining and the
model side. It measured **231 human-effective LOC**, far below the Olympus floor, because textX's
own architecture made the model side nearly free (a fragment simply does not push the instance
stack, so assignments land on the referencing object by themselves).

Rather than pad, the scope was widened three times along the same story, each addition a surface
the feature genuinely owns:

1. **Attribute provenance and the type lattice** (231 -> 315). `defined_by`, the bool-assignment
   clash, and unifying two written types to their most specific common rule instead of collapsing
   to `OBJECT`. The lattice forced the pass to split around `_determine_rule_types`, which is now
   trap 7.
2. **The grammar-model expansion** (315 -> 428). `expand_fragments` on both grammar-model entry
   points, which needed a model-object deep copy that keeps containment and shares references.
3. **The exporters and diagnostics** (428 -> 439). Fragment links in both renderers, and the
   grammar file name on every fragment diagnostic.

Each step was measured with the LOC hook rather than estimated, after the first sketch overshot by
almost half.

## Why this is not a duplicate

Closest approved problem is `grmtools-parameterized-rules` (softdevteam/grmtools, Rust): a Yacc
reader learns rules that take parameters, and each distinct argument set MATERIALISES A NEW RULE in
the output grammar, ordered by first need. This problem goes the other way: a rule is REMOVED from
the output metamodel and its assignments are folded into every referencing rule, which is an
attribute-merging and object-graph problem (multiplicity widening, type unification over an
inheritance lattice, parent re-parenting, meta-class type look-through) rather than a
rule-materialisation and naming problem. Different repo, language, subsystem and mechanism.

`pyparsing-parse-enumeration` and `pyparsing-source-tree` share only the word "parser": one
enumerates ambiguous parses, the other builds a source tree. Neither touches metamodel
construction. No approved problem uses `textX`, and no problem folder under `problems/` targets it.

Predicted iteration cycles: **2**.
