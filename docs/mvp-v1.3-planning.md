# v1.3 — deferred handoff (NOT ACTIVE)

Owner decision D027, 2026-12-07: accept and freeze v1.2.9. This document is prepared for possible future use, not a release commitment. **No implementation, PR, or experiment is authorized until Owner explicitly reopens scope.**

## Starting point

- Application baseline [01fb175](https://github.com/shijie-lu/MMM-project-demo/commit/01fb175da495ccf934fb29eb12b823aa97bae344); start from latest committed main, confirm application parity.
- Read [AGENTS](../AGENTS.md), [STATUS](../STATUS.md), [PRD](../PRD.md), [technical reference](technical-reference.md), [decision log](../DECISIONS.md), [strategy](mvp-v1.3-planning.md#long-term-strategy--inactive-hypotheses) and [acceptance](acceptance.md).
- v1.2.9 already delivers geometric adstock and logistic saturation visualizations, marginal iROAS and constrained budget optimization.
- Last reported baseline: 70 tests, five sequential Chrome workflows; seven original [fixtures](../tests/fixtures/owner-csv/README.md). Re-run baseline on future kickoff; do not assume old results prove new work.

## Candidate backlog (historical priorities; all inactive)

| ID | Priority | Question / candidate |
| --- | --- | --- |
| V13-001 | Moved to v1.2.9 | Saturation response curve (V129-003); delivered. |
| V13-002 | Moved to v1.2.9 | Adstock visualization (V129-004); delivered. |
| V13-003 | Priority TBD | Configurable advanced model settings (Owner-requested candidate for v1.3); automatic estimation and safe defaults remain standard. |
| V13-004 | Moved to v1.2.9 | Constrained budget optimization (V129-001); delivered. |
| V13-005 | Priority TBD | Refine Marginal iROAS / saturation and Adstock visualization UX (Owner-requested); existing calculations unchanged. |
| V13-006 | Priority TBD | Decision Insights UX and actionable guidance refinement (Owner-requested); major redesign deferred. |
| V13-007 | Priority TBD | Risk–Reward Decision Support: compare expected return, posterior probability of improvement, downside and merchant risk tolerance. |
| V13-008 | Priority TBD | Multi-Scenario Comparison: compare merchant plans directly with model-best candidates and historical baseline. |
| V13-009 | Priority TBD | Automatic Diagnostic Recovery: reduce merchant burden through safe, bounded fitting recovery and actionable data guidance. |
| V13-010 | Priority TBD | Merchant-first Diagnosis and Recommendation information architecture; progressive disclosure of technical detail. |

Public comparison: [Attribuly MMM](https://attribuly.com/zh-CN/features/mmm/); public claims do not verify internal implementation. Broader cross-model AI, monitoring, experimentation and profit hypotheses are in the long-term strategy section below, not this potential release.

### Configurable model settings (V13-003)

Owner requested adding editable settings to the v1.3 candidate scope on 2026-12-06. Evaluate expert-only configuration of supported adstock/saturation choices, lag length, priors and sampler settings; exact editable fields, safe ranges, defaults and priority require scope review. Preserve a simple automatic default path. Validate inputs, provide reset to defaults, invalidate the active fit and downstream results on committed configuration changes, require a new explicit fit, and retain diagnostic gates. No implementation authorized.

Model comparison and automatic selection are longer-term research candidates, not approved scope. Compare predictive holdouts, response plausibility and uncertainty; prediction quality alone does not establish causal accuracy. Retain Logistic by default pending evidence.

### Channel response and Adstock UX refinement (V13-005)

Owner requested deferring UI optimization of the existing Marginal iROAS and saturation block and Adstock block to v1.3 on 2026-12-06. Review information hierarchy, channel comparison and selection, chart readability, reference-spend and uncertainty presentation, and plain-language interpretation of lag weights. These are discovery questions, not approved layout changes. Preserve the verified posterior calculations, units, risk warnings, historical support semantics and exposure-versus-revenue distinction unless a separate model change is approved. Exact design, priority and acceptance criteria to be agreed at v1.3 planning. No implementation authorized; do not add this work to v1.2.9 Owner acceptance polish.

Owner also endorsed interactive reference-spend exploration: select a hypothetical four-week channel spend directly on the saturation curve (with an accessible numeric/slider alternative), dynamically update the local marginal iROAS estimate and central 90% credible interval using the same verified posterior evaluator and forward $1 increment. Default/reset to the last four observed weeks' actual channel spend; distinguish historical reference from selected scenario. Keep the other channel at its reference and preserve prehistory, horizon, and support warnings. Do not silently change Budget Planning allocations or refit. Unsupported reference or increment must not yield actionable marginal guidance. Exact interaction and acceptance criteria remain for v1.3 planning; no implementation authorized.

Open UX issue (Owner observation, 2026-12-06): the saturation block label “Historical weekly range × 4” (example $86.68 to $9,960.60) is confusing. Users may mistake the four-week-equivalent bounds derived from weekly minimum/maximum spend for actual observed four-week totals or a recommended/safe range. Record the problem only; wording, visual treatment and any design solution remain undecided for v1.3. No v1.2.9 change authorized.

Additional candidate for V13-005: display fitted adstock decay posterior mean and central 90% credible interval; explain retention rather than revenue share. Evaluate minor non-blocking applied-state emphasis and revenue lift sign/color and interval-axis readability during future UX planning. No design or implementation commitment.

### Decision Insights UX refinement (V13-006)

Owner prefers the proposed clearer conclusion, status icon, next-step and verification-guidance hierarchy. Defer major Decision Insights UX and actionable-guidance redesign to v1.3; exact design and acceptance criteria remain open. v1.2.9 may receive minor visual status indicators and presentation polish only, without changing decision rules, risk-first precedence, support gates or verification content. Icons must not imply causal validation or guaranteed business outcomes. No v1.3 implementation authorized.

### Decision workflow additions (V13-007–009, Owner requested 2026-12-08)

All three are inactive discovery candidates, not approved designs, priorities, or implementation commitments.

- **V13-007 — Risk–Reward Decision Support.** Explore expected modeled incremental revenue, posterior probability of improvement, downside quantiles or expected downside and explicit merchant risk tolerance. Distinguish parameter uncertainty from realized business risk; do not imply calibrated real-world loss probabilities or profit without evidence. Preserve existing diagnostic, historical-range, joint-support and constraint gates; risk preference must not bypass them. Define metrics, objective, UX and acceptance criteria before implementation.
- **V13-008 — Multi-Scenario Comparison.** Preserve a merchant-authored plan separately from the historical baseline and optimizer candidate; enable direct comparison between merchant plan and candidate, not merely separate comparisons against baseline. Reuse the verified paired-draw evaluator, consistent budget/horizon and exact-cent allocations. Show differences and uncertainty, validate support for both plans, preserve manual edits and invalidate stale results when inputs change. No real spend execution.
- **V13-009 — Automatic Diagnostic Recovery.** Distinguish actionable input-data findings from internal sampling problems. Explore bounded, reproducible retries or safe sampler adjustments with explicit limits, recorded configuration and diagnostic outcomes; do not silently change model assumptions or relax acceptance thresholds. Provide plain-language data correction guidance where supported, and clear unavailable status if recovery fails. Keep Budget Planning blocked for missing or failed diagnostics. No automatic recovery currently implemented.

### Merchant-first information architecture (V13-010)

Owner-approved documentation update, 2026-12-09; inactive discovery candidate only. Evaluate a two-page default post-ingestion journey:

- **Diagnosis:** explain overall historical marketing performance and per-channel performance in plain language; distinguish observed metrics from model-estimated contribution. Surface data readiness and material model limitations where relevant.
- **Recommendation:** present a concrete budget proposal, comparison with the baseline, reasons, uncertainty, constraints, downside and next steps in merchant-friendly language. Abstain or request corrective action when existing gates fail.
- Use progressive disclosure for saturation, adstock, technical diagnostics, model settings and detailed credible intervals. Keep material uncertainty and risk visible in the default decision flow; simplification must not hide them or imply certainty.
- Retain ingestion, readiness, fit invalidation and risk gates; assess how the existing three-page workflow maps to the proposed two-page post-ingestion experience. Establish merchant journey, design states, usability evidence and acceptance criteria before implementation. No model or runtime change authorized.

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

## Delivery process improvements (apply at future authorized kickoff)

- User First / Simplicity & Trustworthiness: validate the target merchant, decision problem and information architecture before implementation; complete the end-to-end journey, high-fidelity prototypes, normal/error states, PRD and acceptance criteria. Keep material risks visible.
- Context, not Control: Owner sets direction, resources, major decisions and final acceptance; Product Lead challenges unnecessary complexity, scope creep and unsupported assumptions; delegate bounded work packages to implementation agents rather than repeatedly intervening in execution.
- Fast is slow. Slow is fast. Optimize end-to-end delivery rather than coding speed. Track actual design, implementation, rework, human intervention, first-pass acceptance and total elapsed time; distinguish estimates from commitments.
- Separate technical QA from merchant usability, model validation and commercial evidence. Seek independent non-specialist UX review; AI review is auxiliary, not evidence of real merchant comprehension. Preserve sequential real-fit browser checks; evaluate concurrency separately.
- At each milestone record problem, options, decision and decision owner, trade-offs, actual verification and unresolved risk. Never label planned work as completed. Product Lead proactively flags departures from these principles.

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

### Cross-platform modeling — separate research hypothesis

Investigate unified modeling of marketing activity across advertising platforms using aligned spend, outcome, time, currency and measurement definitions; assess data completeness, overlap, deduplication, confounding, identifiability and independent calibration. Distinguish this from cross-model decision support (reconciling MMM, attribution and other evidence) and cross-merchant learning (authorized pooling or transfer across merchants). Compare candidate model families, assumptions, temporal validation, sensitivity and experimental evidence before choosing a technical approach. No implementation, data integration, production execution or release commitment; research feasibility and merchant value first.

## Product discovery questions

Who owns budgets, decision cadence, current tools and strongest unmet need? What data, integrations, experiments and peer-data permissions exist? How should MMM fit attribution? What outcomes, risk and evidence justify adoption and price? Is the goal insight, recommendation, execution or a validated learning loop?

## Design principles

Intuitiveness, calibrated trust, business relevance, actionability and risk awareness. Keep cognitive load low; organize by semantic blocks. Do not hide material uncertainty or introduce raw parameters by default.

## v1.2.9 — Complete the Decision Loop (Owner-confirmed scope)

Owner confirmed all six features on 2026-12-06. D020 remains effective for v1.3 and main runtime freeze; v1.2.9 development is authorized on feature/v1.2.9 per D022. This section supersedes the earlier discovery backlog and scope proposal, and takes precedence over historical v1.3 candidate priorities for the six included features.

Target: ecommerce merchant or marketing manager without specialist statistical skills. Deliver a model-conditional, explainable, risk-aware budget recommendation workflow; merchant usability, causal accuracy and realized business lift require separate pilot evidence.

| ID | Feature | Priority | Static complexity estimate |
| --- | --- | --- | --- |
| V129-001 | Constrained budget optimization | P0 | Medium-high |
| V129-002 | Marginal iROAS | P1 | Low-medium |
| V129-003 | Saturation response curve | P1 | Medium |
| V129-004 | Adstock visualization | P2 | Low-medium |
| V129-006 | Consolidate Settings & Assumptions | P2 | Very low |
| V129-007 | Upgrade Decision Insights | P1 | Low-medium |

All six are in scope; priority is sequencing, not permission to drop work. V129-005 editable model settings remains v1.3 (V13-003); V129-008 custom horizon and V129-009 custom baseline deferred. Keep three pages, fixed four weeks, uniform weekly spend, two channels, same total budget between plans, exact cents, recent-four-week default baseline split (existing full-history fallback), pinned model, input contract and dependencies. No LLM, profit optimization, live integration or automated execution.

### Calculation and UX contract

- Share one verified posterior evaluator across new analysis and planning features; reuse planning.Response, verified_response(), compare(), allocation() and outside(). Preserve USD scales, chain/draw identity, historical replay, four-week horizon, last three observed weeks' carryover, and exclusion of observation noise and post-horizon effects. Do not refit on budget edits.
- Optimization: explicit Find Best Allocation action; optional channel min/max shares default to 0–100%; intersect user limits with both channels' observed weekly spend ranges. Check exact-cent allocations after rounding. Search regular 0.1 percentage-point grid plus feasible boundaries and exact baseline if feasible; boundary allocations use feasible integer cents. Maximize posterior mean four-week modeled paid-media revenue. Deduplicate, use deterministic ties (closest baseline split, then lower Search cents), document resolution and do not claim continuous/global business optimum. Reuse the identical candidate allocation for comparison and display. If recommendation needs more precision than the normal one-decimal field, preserve exact cents and disclose rounding rather than changing the candidate. No positive budget/empty feasible set/invalid constraints/failed diagnostics/failed replay: no recommendation; explain next step. If baseline violates historical bounds or business constraints, label clearly and avoid strong action advice. Preserve manual scenario comparison, including existing extrapolation warnings.
- Joint support: proposed conservative additional guardrail for automatic action advice: evaluate whether candidate and baseline weekly spend pairs are inside the convex hull of observed paired weekly spends (including hull boundary, with numerical tolerance documented). Outside or unverifiable/degenerate support means withhold strong action advice; distinguish per-channel-feasible model-best candidate from supported recommendation. Hull is a coarse screen, not causal validation or proof of adequate local density. Confirm feasibility with synthetic edge cases; escalate material implementation or usability tradeoffs rather than silently relaxing this gate.
- Marginal iROAS and saturation: Channel Analysis uses reference four-week per-channel total from latest four observed weeks, even if planning budget subsequently changes. Vary one channel total independently, hold other channel at reference, distribute evenly over four weeks with identical prehistory. Chart modeled four-week channel revenue versus four-week channel spend, central 90% posterior band, reference marker, and historical weekly range converted to four-week-equivalent spend. Nonzero revenue at zero new spend may be inherited carryover. Marginal metric: paired per-draw forward finite difference for a $1 increase in four-week channel spend divided by $1; label as local $1 increment estimate, not budget-neutral transfer or historical average; no silent backward substitution. If reference or increment lies outside supported per-channel range, mark unsupported and withhold actionable marginal interpretation. Show unavailable for invalid or failed fit. Clearly distinguish reference-specific metric from planning recommendation.
- Adstock: show fitted normalized geometric lag weights 0–3, posterior means and central 90% intervals, sum of means = 100% within numerical tolerance. Label exposure weights, not revenue shares. No future effects beyond modeled lag window.
- Settings: one read-only expandable Model Settings & Assumptions block; configuration first, assumptions/limitations below. Keep material readiness, sampling, support and decision warnings visible in context.
- Budget UI: retain existing baseline/proposed bars, manual edits and reset; add explicit candidate search and apply-to-Proposed behavior without auto-deploy. Candidate state keyed to active fit, budget and constraints; invalidate on changes, never reuse stale recommendation. Manual edits clearly distinguish manual scenario from saved candidate; no silent relabeling. Show exact channel amounts, paired difference and central 90% interval, and why candidate was selected. If interval includes zero, candidate is not an actionable recommendation; if no meaningful allocation change, say so. A positive interval supports bounded evaluation only, not guaranteed lift.
- Decision Insights: deterministic priority of invalid/blocked states, support risks, unchanged plan, uncertain or unfavorable improvement, then supported positive model comparison. Explain objective, constraints, amounts, risk and next step, including bounded evaluation with prespecified contribution-profit measure, meaningful effect, comparable spend, duration/carryover and downside limits; before/after sales alone not causal proof. Do not fabricate personalized experimental sample sizes or guarantees.

### Work packages and acceptance

M1 shared verified response calculations and constrained search; M2 integrate six features in existing pages; M3 regression, real-fit, browser and product acceptance. No new dependency or model refactor assumed; escalate if needed.

| AC | Pass condition / evidence |
| --- | --- |
| AC01 | On valid positive budget, candidate allocations sum to exact total cents; satisfy both channel share and historical weekly bounds after rounding. Test zero, contradictory bounds, boundary-only feasible solutions, cent rounding and no feasible allocation. |
| AC02 | Independent exhaustive reference search over the documented candidate set agrees on objective maximum within documented floating-point tolerance (proposed relative 1e-9, absolute USD 1e-6), with deterministic ties. Test interior, boundary and tied objectives. |
| AC03 | Candidate, baseline and manual comparisons use same posterior draws and evaluator; paired mean and 5th/95th percentiles agree with independent calculation; identical allocation gives exact zero. Historical replay maintains existing tolerance. |
| AC04 | Response chart and local $1 metric reconcile with independent same-fit calculations in USD, including carryover, zero spend and support boundary; per-draw interval calculated before summarization. Failed diagnostics/replay suppress new actionable analysis. |
| AC05 | Lag weights match normalized posterior alpha powers; means sum to one within 1e-9; intervals finite and within [0,1]; correct lag labels. |
| AC06 | Missing/failed diagnostics, infeasible or invalid inputs, unsupported/unknown joint support, extrapolated baseline, zero-crossing interval and nonfinite calculations cannot produce strong reallocation advice; old manual warning behavior preserved. |
| AC07 | Browser review shows concrete recommended allocation, baseline comparison, assumptions, risk, next step and verification guidance. No separate assumptions expander; settings read-only, configuration before assumptions, warnings visible. |
| AC08 | Re-run all 49 existing regression behaviors, pip check, four sequential Chrome flows and seven original CSV cases; add targeted tests and new real-fit/browser workflows covering six features and negative paths. Existing same-fit report and manual comparison parity preserved. Test updates for intentional UI label changes must preserve semantic assertions. |
| AC09 | Budget/constraint edits never refit; changing data/fit invalidates downstream state; search candidate invalidates on budget/constraints changes; manual override/reset behaves predictably; exact displayed dollar totals reconcile. |
| AC10 | Existing three-page workflow remains; proposed performance acceptance on baseline Apple M2 pinned environment: after verified response is ready, ten warm optimization runs on built-in synthetic data, median <=2 s, max <=5 s (record times, separate cold verification and fitting); no measured evidence yet. Owner walkthrough verifies discoverability and comprehension, not real merchant validation. |

Complexity estimates are static code-review judgments, not measured engineering hours. Proposed numerical/support/performance details above are Product Lead defaults, not separately Owner-approved technical commitments; review feasibility and escalate material changes at authorized kickoff. No runtime tests or benchmarks performed for this planning record. Product Lead reviews actual evidence, Owner accepts and authorizes merge separately.

**Historical plan: M1–M3 and final polish are complete; Owner and Product Lead accepted runtime `01fb175` on 2026-12-07 (D027).** See [STATUS](../STATUS.md) and [M3 release validation](acceptance.md#v129-m3-release-validation).
