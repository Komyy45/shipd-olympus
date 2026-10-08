# trustfall-tag-export — eval results

## 10-sonnet calibration (2026-06-12, meta.md-only, isolated per-clone targets, vs 15-test suite)

| Solver | new (15) | base (871) | Miss |
|--------|----------|------------|------|
| 51,52,53,54,56,59,60 | 15/15 PASS | ok | - (7 clean passes) |
| 55 | 5/15 | ok | broad miss - export value mechanism not implemented |
| 57 | 14/15 | ok | source-vertex ordering trap |
| 58 | 14/15 | ok | source-vertex ordering trap |

- Pass rate: 7/10 = 70%. No base regressions. All fair (clean passes, genuine near-misses).
- Only real discriminator: the source-vertex ordering trap (use tag before fold runs -> must reject), catches 2/10. Otherwise agents implement it straight from the extend-style meta.

## Verdict: NOT Olympus-viable (too easy + too small)
- DIFFICULTY: 70% sonnet pass vs ~10% target (>2/10 = too easy). Simple "collect a list, expose it" feature; the clear "like a fold @output" meta makes it straightforward.
- LOC: 181 effective (314 raw) << 400 floor. Irreducibly compact.
- QUALITY (all green): correct, complete, no dead code, optimizer-complete, fair (FieldValue-output tests via public execution path -> no hidden requirement / no API-shape trap), 15 comprehensive tests, 871 lib pass, Docker 4-cell green offline+non-root (12 fail-to-pass), meta 180w extend-style ASCII (necessary-info-safe by construction).
- CONCLUSION: a clean, correct, fair, well-tested feature that is genuinely too small AND too easy for Olympus. Best fit: Lite tier or upstream PR.
