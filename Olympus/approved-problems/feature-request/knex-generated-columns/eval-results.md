# knex-generated-columns (Lateral Joins) — Evaluation Results

## Problem Info
| Field | Value |
|-------|-------|
| Repository | knex/knex |
| Type | Feature Request (Lite) |
| Base Commit | 1ac0e6ef50ee53934de72ccd537e28be78727871 |
| Test Count | 25 |

## Projected Agent Traps

| Trap | Target Agent | Why It Kills | Projected Kill Rate |
|------|-------------|-------------|-------------------|
| MSSQL CROSS/OUTER APPLY | All | Agents emit `join lateral` instead of `cross apply`/`outer apply` | 80% |
| MSSQL no ON clause | All | Agents add `on true` for MSSQL which is invalid with APPLY | 70% |
| MSSQL no LATERAL keyword | All | Agents include `lateral` keyword in APPLY syntax | 65% |
| SQLite unsupported throw | All | Agents try to compile lateral joins for SQLite | 55% |
| Subquery compilation | All | Agents don't compile subquery bindings into parent query | 50% |
| Alias required validation | All | Agents forget to require alias parameter | 40% |
| JoinClause lateral type | All | Agents use wrong join type string in JoinClause | 45% |
| Multiple lateral joins | All | Agents only handle single lateral join per query | 30% |

## Evaluation Runs

*No evaluation runs yet. Table will be populated after first eval.*

| Run | Date | Agent | Evaluator | Verdict | Messages | Files Touched | LOC | Failed Tests | Failure Reason |
|-----|------|-------|-----------|---------|----------|---------------|-----|-------------|----------------|
| — | — | — | — | — | — | — | — | — | — |
