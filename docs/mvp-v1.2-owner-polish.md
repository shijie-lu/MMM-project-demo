# v1.2 Owner acceptance polish — completed

Historical bounded polish approved 2026-12-06, merged PR #16 and corrected in PR #17. Owner accepted and froze v1.2 (D019). **Not an active implementation plan.** See [current status](../STATUS.md) and [design](../DESIGN.md).

| ID | Accepted outcome |
| --- | --- |
| OA-001 | One Model Quality block, separate statuses, actual diagnostic failure reason and planning gate |
| OA-002 | Block-first semantic grouping; signed revenue means and intervals in separate columns |
| OA-003 | PR #17: share displays/accepts one decimal; no extra share readout; reset retains original precision. Budget native field keeps cents with grouped readout (D017/D018). |
| OA-004 | Symmetric ±$100 and ±5 pp, exact stored state, clamped bounds and reset |
| OA-005 | Decision Insights conclusion, reason and next action; structured collapsed verification guidance |
| OA-006 | Neutral interval marks, directional regions, raw-position mean/endpoints/zero and labels |
| OA-007 | Existing synchronous spinner, actual elapsed time and variable-runtime explanation; no async |
| OA-008 | Plain-language model assumptions separate from read-only advanced settings |
| OA-009 | Specific Problem / How to fix, blockers first, unchecked dimensions Not assessed; no unrelated causal caveat in blocked view |

Owner original synthetic walkthrough: CSV 02 completed in 43s and planning blocked; 03 likewise blocked after fit; 04 negative promotion displayed as signed table; 06 missing social_spend blocked. 05–07 reviewed by Owner, with all seven originals subsequently tested by Codex. No core defect reported. See [fixtures](../tests/fixtures/owner-csv/README.md).

[PR #16 acceptance](mvp-v1.2-owner-polish-acceptance.md) records 49 tests, four Chrome workflows, original CSV checks and exact same-fit parity. [PR #17](https://github.com/shijie-lu/MMM-project-demo/pull/17) reported 49 tests and four workflows again and final fresh Chrome display verification. No new model, validator, thresholds, calculation, classifier or dependencies. Real merchant/causal validation pending.

[Original approved nine-item specification and detailed acceptance criteria](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.2-owner-polish.md).
