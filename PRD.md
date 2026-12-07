# Product requirements — accepted MVP v1.2.9

**Independent MMM project, accepted and frozen 2026-12-07.** Joint product work by Owner and ChatGPT; implementation and testing supported by Codex. Accepted application commit 01fb175; [status](STATUS.md).

## Problem and audience

Ecommerce growth/marketing managers need to understand historical channel contribution, uncertainty and trade-offs when reallocating spend. The product supports decisions under model assumptions; it does not establish causality or replace attribution/experiments.

## Delivered scope

One store, aggregate weekly USD revenue, two fixed paid channels (search/social), optional numeric promo. Real PyMC-Marketing model with geometric adstock and logistic saturation, fixed documented configuration. No merchant-facing fitting chart; engineering retains fitted series and reconciliation.

| Step | Merchant requirement |
| --- | --- |
| Data | Labeled synthetic example or CSV import/template; observed totals, spend split, weekly preview; five readiness dimensions, blocker/caution actions and score for eligible data |
| Channel Analysis | Explicit fit with honest progress/retry, observed totals, modeled paid-media revenue/iROAS and central 90% intervals, consolidated contribution table and signed-safe breakdown; marginal iROAS, saturation response and adstock exposure weights; separate readiness and sampling status |
| Budget Planning | Same total budget, four weeks, baseline vs proposed split, exact cents/reset, one-decimal share and ±$100/±5 pp controls; constrained exact-cent budget optimization, apply candidate and manual override; modeled baseline/proposed revenues and paired difference with intervals |
| Decision Insights | Conclusion, reason and next step; quality gate, both-plan spend-range, share-limit and joint-support warnings, cautious independent verification guidance |

Source changes invalidate downstream state; navigation reuses fit. No fabricated results. Block poor/missing sampling diagnostics; extrapolation overrides action advice. Explain baseline is not organic revenue, modeled iROAS is not experimentally measured marginal return. [Technical contract](docs/technical-reference.md).

## Acceptance

Original AC1–AC10 passed at v1.0. Updated accepted v1.2 requires reproducible setup and actual fit, actionable valid/invalid CSV paths, verified original-dollar and draw-level math, conditional uncertainty, equal-budget scenarios and exact reset, no stale output, safe warnings, pinned dependencies, synthetic evidence and desktop smoke tests. Owner approved v1.2.9 six-feature scope, five functional and seven final UI checks; 70 regression tests reported passed. See [current status](STATUS.md) and [acceptance](docs/acceptance.md).

## Excluded / deferred

Live integrations, identity resolution, campaign/geo/hierarchical MMM, dynamic channels, advanced parameter editing, automated spend execution, AI agent, experiments and profit/LTV forecast. Production reliability and causal/merchant value require validation. [Future ideas](docs/mvp-v1.3-planning.md) are inactive until explicit approval.


## Product design

Intuitive, trust-calibrated, relevant to business decisions, actionable and risk-aware. Minimize cognitive load. Group related information into semantic blocks; avoid unnecessary nesting. Keep warnings visible and technical detail collapsed. Use text alongside status colors. No causal claims from observational estimates.

## Workspace and page hierarchy

- Persistent neutral sidebar: Data, Channel Analysis, Budget Planning; active source and breadcrumb.
- Pale borders, restrained green accent, clear type and consistent spacing; Search blue and Social amber. Streamlit theme plus scoped styles; no proprietary assets.
- Data: observed totals, spend allocation, weekly preview, readiness block with score for eligible data and concrete Problem / How to fix for blockers and cautions.
- Channel Analysis: separate readiness/sampling statuses in one block, four summary metrics, contribution table, revenue breakdown with signed fallback, consolidated read-only Model Settings & Assumptions, response and adstock visualizations. Merchant fitting chart removed; engineering evidence retained.
- Budget Planning: inputs grouped, one-decimal share and symmetric steps, exact reset; allocation blocks, grouped optimization, prominent range warnings, modeled revenue means and paired difference with zero-reference interval plot; concise Decision Insights, collapsed guidance/details.

## Formatting and interaction

Currency uses grouping and cents on readouts; percentage one decimal, ratios two decimals, count/score integer, diagnostics retain precision. Native budget field remains ungrouped without redundant readout. No rounding of stored values on display, no slider, no automatic fitting or spend execution. [Technical reference](docs/technical-reference.md) describes exact behavior.


## Research basis

Historical evidence scan, not a live market survey. Target-merchant hypotheses remain unvalidated.

| Reference | Relevance |
| --- | --- |
| [Attribuly MMM](https://attribuly.com/features/mmm/) and [Chinese page](https://attribuly.com/zh-CN/features/mmm/) | Public positioning includes MMM, saturation, carryover and budget optimization; not proof of private implementation |
| [Attribuly pricing](https://attribuly.com/pricing/) | MMM described as early access in the initial scan |
| [PyMC-Marketing](https://github.com/pymc-labs/pymc-marketing) | MMM modeling, adstock, saturation |
| [Budget optimizer API](https://www.pymc-marketing.io/en/stable/api/generated/pymc_marketing.mmm.budget_optimizer.html) | Fitted-model optimization reference; prototype uses verified exact-cent grid search |
| [Meridian EDA](https://developers.google.com/meridian/docs/pre-modeling/perform-eda) | Data quality and pre-modeling review |
| [Meridian calibration](https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration) | Experimental calibration and limitations |

Merchant hypotheses: data coverage, interpretability and safe budget decisions matter. The prototype prioritizes readiness, real fitted estimates and conservative comparison and bounded optimization. Technical feasibility has since been demonstrated on the pinned Mac stack and synthetic data ([technical reference](docs/technical-reference.md), [status](STATUS.md)); no validated merchant discovery, internal product access, real-data predictive or causal validation. [Future planning](docs/mvp-v1.3-planning.md) contains future hypotheses, not commitments.


Public design references: [Attribution-all help](https://support.attribuly.com/en/articles/9005651-attribution-all), [channel walkthrough](https://app.arcade.software/share/pLMeMY5MiVtfN3ZJkrw7), [Shopify listing](https://apps.shopify.com/attribuly). These informed general analytics UI patterns; private product design and exact tokens were not verified. Original components and charts only.
