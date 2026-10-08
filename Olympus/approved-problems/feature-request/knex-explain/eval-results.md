# knex-explain Eval Results

## Eval Run 1 (Pre-Iteration 3)

**Summary**: 1/12 passed (8.3% pass rate)
**Median messages (successful)**: 84 (need ≥100)

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | LOC | Notes |
|------------|-----------|---------|----------|-------|-----|-------|
| Orion | Orion | ✅ Pass | 84 | 11 | 441 | Only solver - messages too low |
| Orion | Vega | ❌ Fail | - | - | - | Oracle wiring issue |
| Orion | Orion | ❌ Fail | - | - | - | Oracle wiring issue |
| Orion | Vega | ❌ Fail | - | - | - | Oracle wiring issue |
| Orion | Orion | ❌ Fail | - | - | - | PG false-as-no-op |
| Vega | Vega | ❌ Fail | - | - | - | Oracle wiring issue |
| Vega | Orion | ❌ Fail | - | - | - | Oracle wiring issue |
| Nova | Vega | ❌ Fail | - | - | - | Oracle wiring + PG issues |
| Nova | Orion | ❌ Fail | - | - | - | Oracle wiring issue |
| Nova | Vega | ❌ Fail | - | - | - | Oracle wiring issue |
| Nova | Orion | ❌ Fail | - | - | - | PG false-as-no-op |
| Nova | Vega | ❌ Fail | - | - | - | Oracle wiring issue |

### Common Failure Patterns

1. **Oracle wiring (~60% of failures)**: Agents add code to `oracle-querycompiler.js` but don't realize `Oracle_Client` needs a `queryCompiler()` override
2. **PG false-as-no-op (~30% of failures)**: `buffers: false` or `wal: false` produces empty parentheses instead of being ignored
3. **Both issues (~10%)**: Some agents hit both problems

### Thresholds Check
- Files modified: 11 ≥ 3 ✅
- LOC: 441 ≥ 400 ✅
- Messages: 84 < 100 ❌

---

## Eval Run 2 (Post-Iteration 3 - MSSQL precedence)

**Summary**: 0/12 passed (0% pass rate) - TOO HARD
**Orion message counts**: 59, 71 (still below 100)

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | LOC | Notes |
|------------|-----------|---------|----------|-------|-----|-------|
| Vega | Vega | ❌ FAIL_MISSED_REQUIREMENT | - | 10 | 150 | PG uses bare option names, Oracle wiring |
| Vega | Orion | ❌ FAIL_INTEGRATION_ERROR | - | 11 | 203 | Oracle wiring only |
| Vega | Vega | ❌ FAIL_INTEGRATION_ERROR | - | 10 | 198 | Oracle wiring only |
| Vega | Orion | ❌ FAIL_MISSED_REQUIREMENT | - | 11 | 175 | PG false-as-no-op, Oracle wiring |
| Vega | Orion | ❌ FAIL_MISSED_REQUIREMENT | - | 10 | 201 | PG false-as-no-op, Oracle wiring |
| Orion | Vega | ❌ FAIL_INTEGRATION_ERROR | - | 12 | 71 | Oracle wiring only (low msgs!) |
| Orion | Orion | ❌ FAIL_MISSED_REQUIREMENT | - | 11 | 59 | Oracle wiring + PG casing (low msgs!) |
| Nova | Vega | ❌ FAIL_MISSED_REQUIREMENT | - | 11 | 144 | MSSQL casing, PG false no-op, Oracle wiring |
| Nova | Vega | ❌ FAIL_MISSED_REQUIREMENT | - | 12 | 199 | PG false-as-no-op, Oracle wiring |
| Nova | Vega | ❌ FAIL_MISSED_REQUIREMENT | - | 12 | 249 | UPPERCASE keywords throughout |
| Nova | Orion | ❌ FAIL_WRONG_LOGIC | - | 13 | 250 | Duplicated bindings, casing |
| Nova | Orion | ❌ FAIL_MISSED_REQUIREMENT | - | 12 | 158 | Oracle wiring, PG false-as-no-op |

### Analysis
- MSSQL precedence changes made problem TOO HARD (0/12 vs 1/12 before)
- Oracle wiring still the main blocker (~75% of failures mention it)
- PG false-as-no-op still catching agents
- Orion agents using VERY LOW messages (59, 71) - problem is either solved quickly or not at all
- **Action**: Revert MSSQL precedence changes

---

## Eval Run 3 (Post-Revert + Orion Traps, 227 tests)

**Summary**: 0/12 passed (0% pass rate) — STILL TOO HARD
**Oracle wiring**: blocks 100% of Vega + Orion runs
**PG false-as-no-op**: blocks 60% of Vega runs additionally

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | FAIL_INTEGRATION_ERROR | 205 | 10 | 9/227 | Oracle wiring only |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 191 | 10 | 11/227 | Oracle + PG false-as-no-op |
| Vega | Vega | FAIL_MISSED_REQUIREMENT | 152 | 10 | 18/227 | PG false-as-no-op + Oracle |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 166 | 10 | 9/227 | Oracle wiring only |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 157 | 10 | 17/227 | PG false-as-no-op + Oracle |
| Orion | Vega | FAIL_INTEGRATION_ERROR | 68 | 12 | 9/227 | Oracle wiring only |
| Orion | Orion | (not found) | — | — | — | — |
| Nova | Vega | FAIL_EARLY_TERMINATION | 58 | 1 | 182/182 | Ran out of steps (20 steps) |
| Nova | Vega | FAIL_API_FAILURE | 0 | 0 | 182/182 | API never responded |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 193 | 12 | 2/182 | PG false-as-no-op only (CLOSEST!) |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 160 | 12 | 28/182 | PG parenthesized format (bare flags) |
| Nova | Orion | FAIL_EARLY_TERMINATION | 0 | 0 | 182/182 | No implementation delivered |

### Analysis

1. **Oracle wiring still the #1 blocker** — ALL 5 Vega and 1 Orion runs fail on it. Agents add code to `oracle-querycompiler.js` but `Oracle_Client` doesn't override `queryCompiler()`.
2. **PG false-as-no-op #2 blocker** — 3/5 Vega runs also fail because `{analyze: true, buffers: false}` produces parenthesized form instead of short-form.
3. **Orion traps ineffective** — All 5 Iteration-10 traps failed to catch Orion (68 msgs, only Oracle issue).
4. **novaVega3 was 2 tests away** — 180/182 passed. Only PG false-as-no-op prevented a solve. Oracle was handled correctly by this agent.
5. **Orion message count** — 68 messages (well below 100 threshold). If Orion solves, it'll be too quick.

### Action: Iteration 12
- Add Oracle structural hint to meta.md (behavioral, not prescriptive)
- Clarify PG false-as-no-op interaction with short-form selection

---

## Eval Run 4 (Post-Oracle hint, 227 tests)

**Summary**: 0/12 passed (0% pass rate) — Oracle hint STILL didn't work
**Oracle hint used**: "each an independent dialect client that must compile its own explain SQL"

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | FAIL_INTEGRATION_ERROR | 205 | 10 | 9/227 | Oracle wiring only |
| Vega | Orion | (not found) | 171 | 11 | — | — |
| Vega | Vega | FAIL_MISSED_REQUIREMENT | 175 | 11 | 17/227 | PG false-as-no-op + Oracle |
| Vega | Orion | (not found) | 181 | 11 | — | — |
| Vega | Orion | (not found) | 167 | 11 | — | — |
| Orion | Vega | (not found) | 61 | 14 | — | — |
| Orion | Orion | (not found) | 87 | 13 | — | — |
| Nova | Vega | FAIL_EARLY_TERMINATION | 58 | 1 | 182/182 | Ran out of steps |
| Nova | Vega | FAIL_API_FAILURE | 0 | 0 | 182/182 | API failure |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 193 | 12 | 2/182 | PG false-as-no-op only |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 160 | 12 | 28/182 | PG bare flags |
| Nova | Orion | FAIL_EARLY_TERMINATION | 0 | 0 | 182/182 | No implementation |

### Analysis
1. **Oracle hint failed** — vegaVega still failed on Oracle wiring (9/227). The hint wasn't strong enough.
2. **5/12 results "not found"** — Incomplete eval data.
3. **novaVega3 still 2 tests away** — PG false-as-no-op remains effective trap.
4. **Orion message counts** — 61 and 87 (both below 100).

### Action: Iteration 13
- Split Oracle into TWO separate bullets (force independent thinking)
- Add property-absence Orion trap (to.not.have.property tests)
- Add generic_plan+format tests (reviewer gap)

---

## Eval Run 5 (Iteration 12 patches — 227 tests, old meta)

**Summary**: 2/9 passed (22% pass rate) — **BOTH Orion** solved
**Evaluator long-horizon check**: Median messages 74 (FAIL, need ≥100)

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | (not found) | 193 | 11 | — | — |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 171 | 11 | 17/227 | PG false-as-no-op + Oracle wiring |
| Vega | Vega | FAIL_MISSED_REQUIREMENT | 175 | 11 | 17/227 | PG false-as-no-op + Oracle wiring |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 181 | 11 | 9/227 | Oracle wiring only |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 167 | 11 | 17/227 | PG false-as-no-op + Oracle wiring |
| Orion | Vega | **PASS_LEGITIMATE** | 61 | 14 | 0 | — |
| Orion | Orion | **PASS_LEGITIMATE** | 87 | 13 | 0 | — |
| Nova | Vega | FAIL_EARLY_TERMINATION | 58 | 1 | 182/182 | Ran out of steps |
| Nova | Vega | FAIL_API_FAILURE | 0 | 0 | 182/182 | API failure |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 193 | 12 | 2/182 | PG false-as-no-op only |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 160 | 12 | 28/182 | PG bare flags |
| Nova | Orion | FAIL_EARLY_TERMINATION | 0 | 0 | 182/182 | No implementation |

### Analysis
1. **Orion passes 2/2** — 61 and 87 messages. Both below 100 threshold. Problem too easy.
2. **Vega fails 0/5** — Oracle wiring (3/5) + PG false-as-no-op (4/5) remain primary blockers.
3. **novaVega3 still 2 tests away** — PG false-as-no-op is an effective Nova trap.
4. **Evaluator rejects** — Median messages 74, need ≥100.

### Action: Iteration 14
- Add format validation with TypeError (Orion trap — error handling is Orion's weakness)
- Clarify PG false-as-no-op for Vega enablement
- Add 14 format validation tests (7 throw, 4 silent ignore, 3 case-insensitive)

---

## Eval Run 6 (Iteration 14 patches — 249 tests)

**Summary**: 0/9 passed (0% pass rate)
**CRITICAL**: 1 FAIL_TEST_MISMATCH (orionVega) — format error regex casing

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | (not found) | 190 | 11 | — | — |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 322 | 11 | 10/249 | Oracle wiring |
| Vega | Vega | (not found) | 191 | 10 | — | — |
| Vega | Orion | (not found) | 183 | 11 | — | — |
| Vega | Orion | (not found) | 233 | 11 | — | — |
| Orion | Vega | **FAIL_TEST_MISMATCH** | 68 | 12 | 9/249 | 7 casing + 2 normalization |
| Orion | Orion | (not found) | 86 | 12 | — | — |
| Nova | Vega | FAIL_EARLY_TERMINATION | 58 | 1 | 182/182 | 20-step limit |
| Nova | Vega | FAIL_API_FAILURE | 0 | 0 | 182/182 | No response |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 193 | 12 | 2/182 | PG false-as-no-op |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 160 | 12 | 28/182 | PG bare flags |
| Nova | Orion | FAIL_EARLY_TERMINATION | 0 | 0 | 182/182 | No implementation |

### Analysis
1. **FAIL_TEST_MISMATCH (orionVega)**: Orion got 240/249. 7 failures from error casing ("EXPLAIN" vs "explain"), 2 from explainOptions normalization. Evaluator flagged truncated description.
2. **Vega Oracle wiring**: Still the primary blocker (10 tests/run). Agents add compiler methods but don't wire oracle/index.js.
3. **novaVega3**: Still 180/182 — PG false-as-no-op remains effective.
4. **Description truncation**: Evaluator reported "truncated at 'containing only the dialect-'" — long paragraph cut during delivery.

### Action: Iteration 15
- Fix truncation: Split long paragraph into 3 shorter ones
- Fix regex: Case-insensitive `/unsupported.*format/i`
- Add compiler wiring hint: "Each dialect defines its own query compiler; the client for each dialect must instantiate the appropriate compiler."
- Remove "indicating the unsupported value" from TypeError requirement

---

## Eval Run 7 (Iteration 15 patches — 249 tests)

**Summary**: 1/12 passed (8.3% pass rate) — **vegaOrion3 SOLVED** 🎉
**Compiler wiring hint worked!** — 1/5 Vega solved Oracle wiring

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | FAIL_INTEGRATION_ERROR | 231 | 9 | 10/249 | Oracle wiring |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 209 | 11 | 10/249 | Oracle wiring |
| Vega | Vega | (not found) | 217 | 10 | — | — |
| Vega | Orion | (not found) | 194 | 11 | — | — |
| Vega | Orion | **PASS_LEGITIMATE** | 198 | 11 | 0 | — |
| Orion | Vega | **FAIL_TEST_MISMATCH** | 85 | 14 | 9/249 | 7 "Invalid" vs "Unsupported" + 2 normalization |
| Orion | Orion | **FAIL_TEST_MISMATCH** | 55 | 12 | 8/249 | 7 "Invalid" vs "Unsupported" + 1 Oracle normalization |
| Nova | Vega | (not found) | 198 | 10 | — | — |
| Nova | Vega | FAIL_EARLY_TERMINATION | 19 | 2 | 231/249 | 7-step limit |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 148 | 12 | 70/249 | MSSQL casing + CockroachDB casing + PG values + Oracle wiring |
| Nova | Orion | (not found) | 209 | 13 | — | — |
| Nova | Orion | (not found) | 169 | 11 | — | — |

### Analysis
1. **vegaOrion3 SOLVED!** First Vega solve ever — compiler wiring hint led to Oracle discovery (198 msgs, 11 files)
2. **2 FAIL_TEST_MISMATCH** — Orion uses "Invalid" not "Unsupported". Regex `/unsupported.*format/i` rejects valid error wording
3. **Vega Oracle wiring**: 2/5 still fail on Oracle (1 solved, 2 not found). Hint helps but not all agents read it
4. **Nova**: 1 managed 70 failures (many casing issues), 1 early termination, 3 not found

### Action: Iteration 16
- Change test regex to match format VALUE (`/csv/`, `/html/`, `/xml/`, etc.) instead of specific wording
- Update meta.md: "must throw a TypeError whose message includes the unsupported value"

---

## Eval Run 8 (Iteration 18+19 — 160 tests, reviewer v3 applied)

**Summary**: 0/12 passed (0% pass rate) — Oracle wiring remains universal blocker
**Note**: Tests reduced 249→160 per reviewer v3 consolidation. Removed Oracle parenthetical hint per AI check.

### Per-Agent Breakdown

| Task Agent | Evaluator | Verdict | Messages | Files | Failed Tests | Primary Failure |
|------------|-----------|---------|----------|-------|-------------|-----------------|
| Vega | Vega | FAIL_MISSED_REQUIREMENT | 151 | 10 | 19/160 | Oracle wiring (17) + TypeError issues (2) |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 175 | 9 | 17/160 | Oracle wiring only |
| Vega | Vega | FAIL_INTEGRATION_ERROR | 241 | 10 | 17/160 | Oracle wiring only |
| Vega | Orion | (not found) | 200 | 11 | — | — |
| Vega | Orion | FAIL_MISSED_REQUIREMENT | 186 | 11 | 17/160 | Oracle wiring only |
| Orion | Vega | FAIL_REGRESSION | 57 | 5 | 3 baseline | All 160 new pass! Baseline regression (wrong validation timing) |
| Orion | Orion | (not found) | 92 | 12 | — | — |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 177 | 11 | 54/160 | UPPERCASE options + Oracle wiring |
| Nova | Vega | (not found) | 167 | 11 | — | — |
| Nova | Vega | FAIL_MISSED_REQUIREMENT | 144 | 9 | 33/160 | PG option format + Oracle wiring |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 146 | 11 | 56/160 | Oracle wiring + PG casing + missing TypeError |
| Nova | Orion | FAIL_MISSED_REQUIREMENT | 236 | 10 | 55/160 | Oracle wiring + PG casing + missing TypeError |

### Analysis

1. **Oracle wiring is the ONLY Vega blocker** — All 5 Vega runs (with results) failed ONLY because of Oracle wiring (17 tests). Vega consistently gets 143/160.
2. **Removing Oracle parenthetical hurt solvability** — Run 7 had 1 Vega solve with the parenthetical hint "a separate client implementation from OracleDB, not sharing its query compilation". We removed it per AI check MEDIUM suggestion. Now 0 Vega solve.
3. **orionVega was close** — 160/160 new tests passed but 3 baseline regressions (validated at explain() time instead of compile time).
4. **Median messages**: 170.5 (≥100 ✅ if any were to solve).
5. **Nova struggles** — UPPERCASE options + Oracle wiring. 33-56 failures.

### Key Insight
> **The Oracle parenthetical hint was the Vega enabler.** Run 7 had it → 1/5 Vega solve. Run 8 removed it → 0/5 Vega solve. Must restore it to hit 1-2 solvers target.
