# MMM product strategy — future hypotheses

Current deliverable: accepted v1.2, frozen. v1.3 is deferred (D020). This is an independent product exploration, not an approved Attribuly roadmap. See [PRD](PRD.md), [status](STATUS.md), [research](RESEARCH.md), [delivery](docs/final-delivery.md).

## Objective and evidence

Merchants need better marketing capital allocation and ultimately more contribution profit, not MMM for its own sake. The counterfactual is unobservable. Attribution describes journeys and credit; controlled experiments provide stronger local causal evidence; MMM uses aggregate variation, assumptions and priors to estimate response and uncertainty. They complement one another.

Historical average modeled iROAS is not marginal iROAS. With fixed budget, equal margins, suitable concavity and no binding constraints, an interior optimum equalizes marginal returns; with flexible budget, optimize expected incremental contribution profit net of spend. Real objectives also depend on margins, inventory, cash and downside.

Confounding, endogenous spend, omitted variables, collinearity, regime changes and model/priors can produce different decompositions even with good historical fit. Sampling diagnostics and posterior intervals are conditional evidence, not causal proof. Cross-model agreement is corroboration, not independent proof. Avoid leakage and before/after sales as sole causal evidence.

| Validation layer | Evidence needed |
| --- | --- |
| Technical | Correct ingestion, calculations, diagnostics, reproducibility, workflow; demonstrated on synthetic v1.2 |
| Model | Time holdouts, sensitivity, reasonable response, independent experiment calibration where available |
| Business | Compare MMM-assisted policy with relevant business-as-usual under comparable conditions; prespecify objective, budget, minimum meaningful effect, power, duration, spillover and downside; randomize where feasible, otherwise disclose weaker assumptions |

North star: independently validated incremental contribution profit from assisted decisions, net of relevant costs. Supporting metrics: decision time, adoption, retention, willingness to pay, risk, execution success and measured lift. Predicted lift is not realized lift.

## Seven opportunities (not approved)

| # | Direction | Product hypothesis and guardrail |
| --- | --- | --- |
| 1 | AI Decision & Execution | Reconcile MMM, attribution and other analyses across definitions, horizons and evidence; explain disagreements rather than average incompatible estimates. Constrained optimization and merchant-approved one-click execution only with authorized APIs, caps, preview, audit, rollback where supported and failure handling. |
| 2 | Explainability & Verification | Explain recommendation, uncertainty, assumptions, downside and verification; abstain when weak. v1.2 implements limited decision guidance, not validation or response-curve UI. |
| 3 | Data Readiness | Detect data coverage, variation, collinearity, controls and measurement problems; guide corrections or alternative analyses. v1.2 implements bounded weekly input checks and score; broader integration/outlier/measurement checks deferred. |
| 4 | Model Health | Monitor out-of-sample errors, drift, data quality, range and sensitivity; suspend risky advice. Retraining cannot remove missing confounders. |
| 5 | Active Learning | Bounded designed experiments for expected decision value; balance exploration/exploitation, cost, power, carryover and downside; feed independent results back. Not guaranteed gradient descent. |
| 6 | Business-aware optimization | Use margins, inventory, SKU, LTV, cash, returns and fulfillment where reliable; validate objective, not revenue/ROAS alone. |
| 7 | Cross-merchant evidence | Authorized comparable cohorts for benchmarking, outlier review, hierarchical partial pooling and prior learning; held-out merchant transfer tests, avoid leakage and negative transfer; stratified policy experiments for business value. Peers alone do not establish a control group. |

Potential data moat: authorized pooled evidence and independently measured outcomes improve decisions and adoption, contingent on data rights, confidentiality, privacy, consent and validated generalization. No raw merchant data sharing.

Conceptual architecture: ingestion/readiness + authorized peer evidence → MMM/attribution/other models → AI decision agent and constrained decision engine → explainable recommendation → approval/execution → measurement and model feedback. Risk controls throughout. Historical priorities: readiness/explainability first; cross-model decision and monitoring next; learning/profit optimization later; cross-merchant feasibility in parallel. **All inactive beyond delivered v1.2; priorities require customer discovery.**

## Discovery questions

Who owns budgets, decision cadence, current tools and strongest unmet need? What data, integrations, experiments and peer-data permissions exist? How should MMM fit attribution? What outcomes, risk and evidence justify adoption and price? Is the goal insight, recommendation, execution or a validated learning loop?

## Design principles

Intuitiveness, calibrated trust, business relevance, actionability and risk awareness. Keep cognitive load low; organize by semantic blocks. Do not hide material uncertainty or introduce raw parameters by default.

## Future handoff

Read [inactive v1.3 plan](docs/mvp-v1.3-planning.md) if Owner explicitly reopens it. It preserves saturation/adstock visualization and evaluation-only advanced configuration/optimizer. No current implementation authorization. For the final interview use [demo guide](DEMO-GUIDE.md); distinguish working demo from future hypotheses.

[Original full strategy and interview discussion record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/PRODUCT-STRATEGY.md).
