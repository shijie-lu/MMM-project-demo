# v1.3 — deferred handoff (NOT ACTIVE)

Owner decision D020, 2026-12-06: stop development at accepted v1.2. This document is prepared for possible future use, not a release commitment. **No implementation, PR, or experiment is authorized until Owner explicitly reopens scope.**

## Starting point

- Application baseline [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860); start from latest committed main, confirm application parity.
- Read [AGENTS](../AGENTS.md), [STATUS](../STATUS.md), [PRD](../PRD.md), [technical reference](technical-reference.md), [decision log](../DECISIONS.md), [strategy](mvp-v1.3-planning.md#long-term-strategy--inactive-hypotheses) and [acceptance](acceptance.md).
- v1.2 already estimates geometric adstock and logistic saturation. No need to add these mechanisms or merchant inputs merely to visualize them.
- Last reported baseline: 49 tests, four sequential Chrome workflows; seven original [fixtures](../tests/fixtures/owner-csv/README.md). Re-run baseline on future kickoff; do not assume old results prove new work.

## Candidate backlog (historical priorities; all inactive)

| ID | Priority | Question / candidate |
| --- | --- | --- |
| V13-001 | P1 | Saturation response curve: where do additional spend dollars yield diminishing modeled returns? |
| V13-002 | P2 | Adstock visualization: how does modeled exposure carry across weeks? |
| V13-003 | Priority TBD | Configurable advanced model settings (Owner-requested candidate for v1.3); automatic estimation and safe defaults remain standard. |
| V13-004 | Separate assessment | Automatic budget optimization: objective, constraints, risk and evidence before implementation. |

Public comparison: [Attribuly MMM](https://attribuly.com/zh-CN/features/mmm/); public claims do not verify internal implementation. Broader cross-model AI, monitoring, experimentation and profit hypotheses are in the long-term strategy section below, not this potential release.

### Configurable model settings (V13-003)

Owner requested adding editable settings to the v1.3 candidate scope on 2026-12-06. Evaluate expert-only configuration of supported adstock/saturation choices, lag length, priors and sampler settings; exact editable fields, safe ranges, defaults and priority require scope review. Preserve a simple automatic default path. Validate inputs, provide reset to defaults, invalidate the active fit and downstream results on committed configuration changes, require a new explicit fit, and retain diagnostic gates. No implementation authorized.

## Technical entry points (existing, not new interfaces)

| Area | Reuse / inspect |
| --- | --- |
| model_fit.py | fit_model(), diagnostics(), fingerprint(), CHANNELS, LAGS, SAMPLER |
| analysis_report.py | model_report(), summarize(), interval(), quality_caution(); original-scale and draw alignment |
| planning.py | Response.week(), Response.total(), verified_response(), compare(); historical replay and paired draw IDs |
| channel_view.py | Model Quality, contribution and assumption presentation; candidate placement to be decided |
| budget_view.py / decision_insights.py | Existing budget state, risk gates and decision priority; preserve them |
| app.py / readiness.py | Active source, fit invalidation, admission findings; no stale/private shared results |

## Design and validation gates

- First establish merchant question, placement, units, data support and uncertainty requirements. Keep UI intuitive, trust-calibrated, relevant, actionable and risk-aware. Avoid raw model parameters by default.
- Response curve: define raw spend vs effective ad exposure, time period, carryover/history scenario and USD scale explicitly. Use real fitted posterior parameters, normalization/scales and verified response implementation; calculate uncertainty per draw. Mark extrapolation and joint-support limitations. Do not imply a Hill curve, a precise hard saturation threshold, observed revenue or causal return.
- Adstock: show normalized exposure weights or labeled relative lag weights, not revenue percentages; four lags (current + previous three), uncertainty and truncation. Earlier spend is assumed zero in historical fit; future planning carries observed prehistory.
- Respect sampling gates, active fit fingerprint, range policy, reset/invalidation, exact arithmetic and dependency pins. Do not manufacture values or strong action advice from weak evidence. No new dependencies or model refactor assumed; assess if required before approval.
- On approval, record explicit design/AC and work packages, baseline SHA and risks. Implement on reviewable branch, preserve existing test behaviors, add targeted posterior/replay and edge-case tests, run real synthetic browser flows sequentially, document actual evidence and limitations, Product Lead then Owner acceptance. Do not merge own PR.

## Open decisions before kickoff

Placement, response-curve spend/horizon semantics, uncertainty and support display, diagnostic failure behavior, business utility and cognitive load, effort/risk, release scope. Advanced settings and optimizer require independent assessment; no production execution.


## Long-term strategy — inactive hypotheses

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

## Product discovery questions

Who owns budgets, decision cadence, current tools and strongest unmet need? What data, integrations, experiments and peer-data permissions exist? How should MMM fit attribution? What outcomes, risk and evidence justify adoption and price? Is the goal insight, recommendation, execution or a validated learning loop?

## Design principles

Intuitiveness, calibrated trust, business relevance, actionability and risk awareness. Keep cognitive load low; organize by semantic blocks. Do not hide material uncertainty or introduce raw parameters by default.

## v1.2.9 — product discovery backlog (planning only)

Owner requested recording these ideas on 2026-12-06. The accepted v1.2 runtime remains frozen. This backlog does not authorize implementation or activate v1.3. Candidate priorities below are preliminary, not approved delivery scope.

| ID | Candidate | Proposed priority |
| --- | --- | --- |
| V129-001 | Constrained budget optimization | P0 |
| V129-002 | Marginal iROAS | P1 |
| V129-003 | Saturation response curve | P1 |
| V129-004 | Adstock decay visualization | P2 |
| V129-005 | Advanced model configuration | Deferred to v1.3 (V13-003) |
| V129-006 | Consolidate Model Settings & Assumptions | P2 |

Product rationale: move from manual scenario comparison toward model-conditional budget recommendations. Evaluate expected incremental modeled paid-media revenue under fixed total budget, explicit channel constraints and a specified horizon; compare against the baseline and disclose uncertainty. Preserve sampling gates, range warnings, exact allocation arithmetic and active-fit validity. Assess joint support and downside; abstain when evidence or feasible allocations are insufficient. Do not equate a model-optimal allocation with a business-optimal allocation. No automatic spend execution. Marginal iROAS needs explicit spend, perturbation, carryover and horizon semantics. Response/adstock visualizations reuse existing fitted mechanisms; no new model configuration is required for visualization.

V129-006: consolidate the current read-only technical configuration and Model Assumptions into a single expandable Model Settings & Assumptions block, with assumptions/limitations below configuration. Keep material data, sampling and extrapolation warnings visible beside affected results; this is presentation-only, not editable settings or model changes.

Continue collecting ideas before defining scope, effort, acceptance criteria and implementation approval. The seven long-term strategic opportunities remain separate and inactive. No runtime changes or tests are required for this documentation-only record.
