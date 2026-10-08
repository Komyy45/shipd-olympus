# eval-results.md - sunpy-observer-aware-solar-area-measures

Latest agent batch recorded on the platform for the accepted version (, 10 runs, 2026-09-17).

| # | Run | Task agent | Eval agent | Verdict | Msgs | Files | LOC | New tests passed | Summary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Nova #4 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 109 | 2 | 455 | False | The agent delivered a legitimate implementation and passed all baseline tests, but 4 of 263 new tests failed in finite-distance limb geometry handling. |
| 2 | Nova #5 | Nova | Nova | PASS_LEGITIMATE | 93 | 3 | 547 | True | Agent passed all baseline and new tests with a legitimate implementation. |
| 3 | Nova #3 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 98 | 3 | 654 | False | The agent implemented the solar area feature and passed all baseline tests, but three deterministic new tests fail because pixel surface areas are not invariant under swapped world-axis order at the required tolerance. |
| 4 | Nova #1 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 97 | 4 | 679 | False | Agent implemented the requested solar-area APIs and passed all baseline tests, but surface-area results remain dependent on WCS world-axis order. |
| 5 | Nova #2 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 106 | 4 | 610 | False | The agent implemented the requested APIs and passed all baseline tests, but four deterministic new tests fail for exact anti-solar limb handling and swapped-axis invariance. |
| 6 | Nova #9 | Nova | Nova | FAIL_WRONG_LOGIC | 159 | 4 | 694 | False | Baseline tests passed, but the new solar-area suite failed because pixel_surface_areas returns quantities in m4 instead of square metres. |
| 7 | Nova #10 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 76 | 4 | 519 | False | The agent implemented the requested area measures and passed the baseline suite, but one new edge-case test fails because a wholly visible near-limb pixel is reported as fraction 0.9999999999993865 instead of exactly 1.0. |
| 8 | Nova #8 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 93 | 2 | 397 | False | The agent implemented the requested area APIs and passed all baseline tests, but two new near-limb surface-area cases return zero for pixels that still reach the Sun. |
| 9 | Nova #6 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 103 | 3 | 452 | False | The agent implemented the requested APIs and passed all baseline tests, but five deterministic new geometry tests failed because fully visible pixels were not returned as exactly 1.0 and numerical surface integration did not preserve subdivision/tiling accuracy. |
| 10 | Nova #7 | Nova | Nova | FAIL_MISSED_REQUIREMENT | 120 | 4 | 653 | False | The agent implemented the requested solar-area APIs and passed the baseline suite, but its surface-area calculation is not invariant to swapping the Helioprojective world-axis order. |

Passing runs: 1 of 10.
