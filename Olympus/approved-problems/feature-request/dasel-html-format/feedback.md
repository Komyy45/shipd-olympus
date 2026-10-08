# dasel-html-format — Evaluation Feedback

## Submission 1 — 8% pass (1/12)
| Solver | Eval | Verdict | Issue |
|--------|------|---------|-------|
| Vega | Vega | FAIL_MISSED_REQUIREMENT | Structured mode returns {head,body} instead of {tag:'html',children:[...]} |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | Same structured mode issue |
| Vega | Vega | FAIL_TEST_BROKEN | Helper function collision (mustRead/mustWrite) |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | tr implicit closing incomplete |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | Structured mode + writer contract |
| **Orion** | **Vega** | **PASS_LEGITIMATE** | ✅ |
| Orion | Orion | FAIL_MISSED_REQUIREMENT | Structured mode + tr closing |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | Structured mode + tr + named entities |
| Nova | Vega | FAIL_UNVERIFIED_ASSUMPTION | Writer uses Interface() returning *string pointers |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | Named entities (&#34; vs &quot;) + compact mode |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | Structured mode root shape |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | Structured mode + compact |

### Issues Fixed After Submission 1
1. **Helper function collision** → Renamed mustRead/mustWrite to harnessRead/harnessWrite
2. **Structured mode root** → Clarified "root is an html element node with tag, attrs, text, and children fields"
3. **Named entities** → Added "escapes with named entities"
4. **Compact mode** → Added "supports compact output"

---

## Submission 2 — In Progress
| Solver | Eval | Verdict | Issue | Action |
|--------|------|---------|-------|--------|
| Orion | Orion | FAIL_TEST_MISMATCH | Writer wraps in html, only processes head/body | OUR FAULT - added "writer accepts any element map" |
| Vega | Orion | FAIL_UNDOCUMENTED_REQUIREMENT | Compact mode | OUR FAULT - AI reviewer told us to remove, wrong |
| Vega | Vega | FAIL_UNDOCUMENTED_REQUIREMENT | Compact mode not in description | OUR FAULT - added back |
| Vega | Vega | FAIL_TEST_MISMATCH | Writer only handles head/body | OUR FAULT - added "accepts any element map" |

### Issues Fixed After Submission 2
1. **Writer accepts any map** → Added "writer accepts any element map"
2. **Compact mode** → Re-added "supports compact output" (AI reviewer was wrong)

---

## Submission 3 — Human Reviewer Feedback (mash3aloto)

### Description Issues (Applied)
| Issue | Fix |
|-------|-----|
| Writer entity encoding ambiguous (&#34; vs &quot;) | Changed to "escapes using numeric character references" |
| Structured mode attrs convention undocumented | Added "attrs uses plain keys without the dash prefix" |
| Void element output format unclear | Added "outputs void elements with a trailing slash" |
| Remove "supports compact output" | Removed (reviewer says discoverable) |
| Remove "writer accepts any element map" | Removed (reviewer says implies unconditional passthrough) |

### Test Issues (Applied)
| Issue | Fix |
|-------|-----|
| TestReadHTMLMalformed empty/whitespace only checks nil | Added `val.Type() != model.TypeMap` assertion |
| TestHTMLWriterVoidSelfClose only negative assertion | Added positive assertion for `<br/>` |

### Solution Issues
| Issue | Status |
|-------|--------|
| Document opt-in build tag design | Optional ("Consider") - skipped |
| rawTextElements includes textarea/title | ✅ Added to description |

---

## Current meta.md Key Phrases (Submission 3)
- **Non-structured root**: "returns head and body as top-level keys without an html wrapper"
- **Structured root**: "root is an html element node with tag, attrs, text, and children fields where attrs uses plain keys without the dash prefix"
- **Writer entities**: "escapes using numeric character references"
- **Void elements**: "outputs void elements with a trailing slash"
- **Raw text elements**: "script, style, textarea, and title"
- **Implicit closing**: p/li/td/tr/dt/dd + block elements close p + scope barriers

### Reviewer Said Can Ignore If Fails
- Remove "supports compact output" - can bypass if agents fail
- Remove "writer accepts any element map" - can bypass if agents fail

---

## Submission 3 Revision — AI Reviewer Corrections

### Human Reviewer Error Detected
- Human said "tests require &#34; (numeric)" — **WRONG**
- Tests actually expect NAMED entities (&amp;, &lt;, &quot;)
- AI reviewer caught the contradiction

### Fixes Applied
| Issue | Fix |
|-------|-----|
| Entity encoding contradiction | Removed "escapes using numeric character references" entirely |
| textarea/title in raw text | Removed (only script/style needed) |
| Scope boundaries clause | Removed (MEDIUM - optional but applied) |

### Current meta.md Key Phrases (Revised)
- **Raw text elements**: "script and style" (removed textarea/title)
- **Writer**: "outputs void elements with a trailing slash" (removed entity spec)
- **Structured attrs**: "attrs uses plain keys without the dash prefix"
- Word count: 227

---

## Submission 4 — 0% Pass Rate (Human Reviewer Removals Failed)

### Failure Summary (12 agents, 0 passed)
| Issue | Count | Verdict Type |
|-------|-------|--------------|
| Compact mode undocumented | 4+ | UNDOCUMENTED_REQUIREMENT |
| Writer only accepts head/body | 5+ | WRONG_LOGIC / MISSED_REQUIREMENT |
| TR implicit closing bug | 6+ | WRONG_LOGIC (fair - agent bug) |
| Void element `<br />` vs `<br/>` | 3+ | Underspecified |
| Entity `&#34;` vs `&quot;` | 2+ | Underspecified |

### Root Cause
Human reviewer said remove "compact mode" and "writer accepts any map" - this caused 0% pass rate.

### Fixes Applied
| Change | Description |
|--------|-------------|
| Writer accepts any map | Re-added "accepts any element map and renders it directly" |
| Named entities | Added "escapes text and attributes with named entities" |
| Void element format | Changed to "outputs void elements as self-closing tags like br/" |
| Compact mode | Re-added "supports compact output mode" |

### Current meta.md Writer Clause
"the writer accepts any element map and renders it directly, escapes text and attributes with named entities, outputs void elements as self-closing tags like br/, and supports compact output mode."

Word count: 248

---

## Submission 5 — 17% Pass Rate ✅ SUBMITTED

### Results
| Metric | Value |
|--------|-------|
| Pass rate | 17% (2/12) |
| Working runs | 12/12 |
| Fairness issues | 0 |
| Median files | 7 |
| Median messages | 180 |
| Median LOC | 1819 |

### Verdicts
- 2× Solved (Vega/Vega, Vega/Orion)
- 4× Missed Requirement
- 3× Wrong Logic  
- 1× Integration Error
- 1× Unverified Assumption

**Status**: ✅ APPROVED

### Reviewer Notes (minor, not required)
- Consider removing "supports compact output mode" (standard convention)
- Consider removing "writer accepts any element map" (default behavior)
- Consider trimming ~50 words (252 > 200 target, but justified)
- Consider adding textarea/title to description or noting as bonus
- Consider comment explaining //go:build html opt-in design

---

## Known Working Configuration
- 1 PASS (Orion/Vega) in Submission 1 proves problem is solvable
- That agent implemented: full parser, structured mode with html root, writer with any map, named entities, compact mode
