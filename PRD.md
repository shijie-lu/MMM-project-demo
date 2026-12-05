# Product Requirements — MMM Demo v0.1

## Status
**Proposed MVP baseline** for a self-contained interview demo. This is not an officially approved Attribuly roadmap. Owner may change scope at review.

## Product problem and audience
Target user: ecommerce growth/marketing manager spending across Google, Meta, and other channels who needs a defensible view of marketing contribution and a way to compare next-month budget scenarios.

Core question: "Given my historical marketing data, what can I learn about channel impact, how uncertain is it, and what happens if I reallocate budget?"

## Positioning
An understandable, merchant-facing MMM decision workflow, powered by PyMC-Marketing. Not a replacement for user-level attribution, not an automated causal oracle, and not an ads execution tool.

## Evidence and caveats
- Attribuly publicly markets MMM as an early-access offering (https://attribuly.com/features/mmm/ and https://attribuly.com/pricing/). The "new product" premise is an interview scenario.
- PyMC-Marketing offers MMM primitives and fitted-model budget optimization (https://github.com/pymc-labs/pymc-marketing and https://www.pymc-marketing.io/en/stable/api/generated/pymc_marketing.mmm.budget_optimizer.html).
- Causal interpretations require modeling assumptions and potentially experiments; historical fit alone does not establish channel incrementality. Reference: https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration.
- We have not interviewed target merchants or verified Attribuly's internal UX, APIs or data pipeline. Treat customer hypotheses as provisional.

## V0 user journey
1. Open demo and select a clearly labeled **synthetic example dataset** (required path); optional CSV upload using documented schema.
2. Inspect dataset: date granularity, revenue KPI, media spend columns, optional controls, coverage, missing values, negative spend, duplicate dates, spend variability and high channel correlation warnings.
3. Run a Bayesian MMM fit through PyMC-Marketing (must be real fitting, not mocked). Display progress and errors; permit an explicit demo-safe configuration.
4. Inspect historical decomposition with channel contributions and a labeled uncertainty interval. Present assumptions, fit diagnostics/limitations and data quality flags in plain language.
5. Set next-period total budget and channel allocations, then compare at least two scenarios under the fitted model. Show modeled outcome difference, uncertainty when computable, and warnings about extrapolation. An optimizer is optional **after** functional scenario simulation; never claim optimality without a valid optimization run.
6. Export or display a concise summary of assumptions and insights. No automated media buying.

## MVP scope (must-have)
- One store, national aggregate weekly time series; 2–3 paid channels; one dependent KPI (revenue or orders, consistently).
- Reproducible synthetic dataset whose generation method and seed are documented, with a known underlying ground truth for qualitative validation.
- CSV schema validator with actionable error messages.
- Real PyMC-Marketing MMM fitting with adstock and saturation, fixed, documented priors/defaults. Pin compatible versions after testing.
- Honest fitted-model visualization: observed vs predicted, channel contributions and uncertainty, convergence/diagnostic indicators if available.
- What-if spend allocation: hold total budget constant by default; clearly separate historical contribution/average ROI from modeled marginal response.
- README setup/run/test instructions; minimal automated tests; updated STATUS with reproducible evidence.

## Excluded from v0
- Live Shopify, Google Ads or Meta integrations; authentication or multi-tenant architecture.
- Campaign-level MMM, geo hierarchical models, identity resolution or attribution reconciliation.
- Automated budget execution, production recommendations, custom advanced priors editor, AI chat agent.
- Profit/LTV optimization without corresponding reliable outcome data.

## Acceptance criteria
AC1. A fresh local install following README starts the Streamlit interface, or a documented blocker is explicitly reported.
AC2. The synthetic weekly dataset loads, is visibly labeled synthetic, and contains repeatable historical revenue, 2–3 media channels and controls.
AC3. A valid CSV is accepted; missing required columns, invalid dates, duplicate weeks, negative spend, and insufficient observations produce clear failures/warnings rather than silently fitting.
AC4. User can launch an actual PyMC-Marketing Bayesian fit and inspect meaningful progress/status; the app never reports invented fitted results.
AC5. A completed fit displays observed vs modeled KPI, channel contributions, uncertainty summary, and at least one diagnostic/limitation.
AC6. Two spend scenarios with an identical total budget generate a modeled comparison; any extrapolation beyond observed spend range is flagged.
AC7. Dashboard explicitly distinguishes model-estimated channel impacts from experimentally verified causal effects; surfaces key caveats.
AC8. Unit tests run for data validation and scenario-budget conservation, and a repeatable smoke test or documented manual steps cover the end-to-end demo.
AC9. Dependencies are pinned or locked after compatibility testing, and no secrets/user data are committed.
AC10. Implementation works on user's Mac environment when verified; record hardware/OS incompatibilities rather than guessing.

## Delivery / definition of done
A usable local demo, reproducible setup, demonstrated real model fitting and scenario comparison, tests with actual outcomes, and short product rationale explaining scope cuts.

## Implementation sequence
- Milestone 1: technical spike — confirm Python version, PyMC-Marketing supported API, small reproducible fit, performance and environment constraints; **no fake results**.
- Milestone 2: sample data, validator, Streamlit UX skeleton, tests.
- Milestone 3: model fit, diagnostics and contribution.
- Milestone 4: what-if comparison and UX/acceptance review.

## Decision log
- Optimize for a credible, understandable full journey, not advanced modeling breadth.
- Synthetic data is the reliable interview-demo starting point; real upload is secondary.
- Start with budget scenarios; optimization is stretch scope.
- Unknowns: representative merchant data availability, practical model fit latency and actual API version.
