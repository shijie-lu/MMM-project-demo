# Product requirements — accepted MVP v1.2

**Final independent interview prototype, accepted and frozen 2026-12-06.** Not an official Attribuly roadmap; public MMM offering exists. [Discovery evidence](RESEARCH.md). Accepted application commit 98f424c; [current status](STATUS.md).

## Problem and audience

Ecommerce growth/marketing managers need to understand historical channel contribution, uncertainty and trade-offs when reallocating spend. The product supports decisions under model assumptions; it does not establish causality or replace attribution/experiments.

## Delivered scope

One store, aggregate weekly USD revenue, two fixed paid channels (search/social), optional numeric promo. Real PyMC-Marketing model with geometric adstock and logistic saturation, fixed documented configuration. No merchant-facing fitting chart; engineering retains fitted series and reconciliation.

| Step | Merchant requirement |
| --- | --- |
| Data | Labeled synthetic example or CSV import/template; observed totals, spend split, weekly preview; five readiness dimensions, blocker/caution actions and score for eligible data |
| Channel Analysis | Explicit fit with honest progress/retry, observed totals, modeled paid-media revenue/iROAS and central 90% intervals, channel table and signed-safe breakdown; separate data readiness and sampling status |
| Budget Planning | Same total budget, four weeks, baseline vs proposed split, exact cents/reset, one-decimal share and ±$100/±5 pp controls; conditional modeled paid-media revenue difference and interval |
| Decision Insights | Conclusion, reason and next step; quality gate, both-plan spend-range warnings, cautious independent verification guidance |

Source changes invalidate downstream state; navigation reuses fit. No fabricated results. Block poor/missing sampling diagnostics; extrapolation overrides action advice. Explain baseline is not organic revenue, modeled iROAS is not experimentally measured marginal return. [Technical contract](docs/technical-reference.md), [design](DESIGN.md).

## Acceptance

Original AC1–AC10 were passed at v1.0 (historical evidence below). Updated accepted v1.2 requires reproducible setup and actual fit, actionable valid/invalid CSV paths, verified original-dollar and draw-level math, conditional uncertainty, equal-budget scenarios and exact reset, no stale output, safe warnings, pinned dependencies, synthetic evidence and desktop smoke tests. Owner approved all 11 FT and nine OA items plus final share fix. See [current status](STATUS.md) and [final delivery](docs/final-delivery.md).

## Excluded / deferred

Live integrations, identity resolution, campaign/geo/hierarchical MMM, dynamic channels, advanced parameter editing, response-curve UI, automated optimization/execution, AI agent, experiments and profit/LTV forecast. Production reliability and causal/merchant value require validation. [Future ideas](docs/mvp-v1.3-planning.md) are inactive until explicit approval.

[Original PRD with numbered AC1–AC10 and milestone scope](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/PRD.md) · [Original AC results](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md#prd-acceptance-review) · [v1.2 requirements](docs/mvp-v1.2-fine-tuning.md) · [Owner polish](docs/mvp-v1.2-owner-polish.md)
