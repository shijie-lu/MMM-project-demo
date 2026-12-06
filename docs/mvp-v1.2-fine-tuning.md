# v1.2 refinement scope — completed

Historical specification, approved 2026-12-06 and delivered in PRs #10–13. All eleven approved items accepted, with subsequent Owner polish and share-only correction. **Not an active implementation plan.** Current scope: [PRD](../PRD.md), [technical reference](technical-reference.md), [STATUS](../STATUS.md).

| ID | Final disposition |
| --- | --- |
| FT-001 | Observed totals, included spend ratio and channel spend split |
| FT-002 | Dynamic channels deferred |
| FT-003 | Weekly chart split closed; existing preview retained |
| FT-004 | Five-dimension heuristic readiness score and three states; blockers decide eligibility |
| FT-005 | Four analysis KPI cards; modeled paid-media revenue and iROAS intervals use per-draw aggregation |
| FT-006 | Channel spend, modeled contribution and iROAS table; detail expander |
| FT-007 | Merchant observed/fitted chart removed; engineering calculations retained |
| FT-008 | Separate readiness/sampling outcomes, visible warnings and collapsed diagnostics |
| FT-009 | One revenue breakdown; signed fallback prevents misleading proportions (D014) |
| FT-010 | Baseline/Proposed bars, numeric inputs, exact same-budget four-week comparison; no slider |
| FT-011 | Prominent paired modeled revenue change and interval against zero; material warnings visible |
| FT-012 | Concise deterministic conclusion, reason and next action; risk overrides unchanged |
| FT-013 | Consistent display formats, raw precision preserved; input exceptions resolved in D017–D018 |

Readiness score is display-only: each dimension 90 or 50 if cautioned, overall average; blockers suppress scores and disable fitting. [Current policy](data-readiness.md).

WP-01 (Data) [evidence](wp-01-acceptance.md); WP-02 (Analysis) [evidence](wp-02-acceptance.md); WP-03 (Planning) [evidence](wp-03-acceptance.md). [Integrated acceptance](mvp-v1.2-acceptance.md) reported 45 passing tests and exact same-fit parity. Later [Owner polish](mvp-v1.2-owner-polish.md) and PR #17 supersede UI details. Core model, validation, planning and decision rules remain frozen.

[Original approved specification, full requirements, acceptance criteria and guardrails](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.2-fine-tuning.md).
