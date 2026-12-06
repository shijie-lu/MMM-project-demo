# MMM product strategy — post-MVP memo

Date: 2026-12-05  
Status: exploratory product hypotheses; customer validation pending. Limited demo implementations of #2 (explainability and verification guidance) and #3 (readiness) accepted in MVP v1.1; all other opportunities remain unimplemented.  
Context: Attribuly AI Product Manager interview assignment. This is the candidate's product exploration, not an approved Attribuly roadmap. The accepted MVP scope remains frozen. See PRD.md, STATUS.md, DECISIONS.md, RESEARCH.md and DEMO-GUIDE.md for the actual project baseline.

## 1. Executive summary and first principles

Merchants do not fundamentally need MMM; they need better marketing capital allocation and ultimately more contribution profit. The question is where the next dollar creates the greatest additional profit, not which channel receives the most historical attribution credit.

The counterfactual (what would have happened under a different marketing strategy) is unobservable. Conventional attribution describes observed journeys and allocates credit, but does not by itself establish incrementality. Well-designed randomized experiments provide stronger causal evidence but are costly, local and difficult to run continuously across all channels and spend levels. MMM uses aggregate historical variation, assumptions and prior information to estimate response curves, carryover, saturation, baseline and uncertainty. It is a pragmatic complement to experiments and attribution, not inherently the optimal solution.

Average iROAS describes historical average incremental revenue per advertising dollar; marginal iROAS describes the incremental return to additional spend. At a fixed budget with equal contribution margins and no additional constraints, an interior optimum equalizes marginal returns across active channels under suitable concavity assumptions. With flexible spend, optimize expected incremental contribution profit net of marketing cost, not simply ROAS. Real objectives must reflect margins, inventory, cash and risk.

## 2. Fundamental limitations

- Omitted variables, confounding, endogenous spend decisions, correlated channels and insufficient independent variation can make causal effects poorly identified.
- The weather forecasting analogy captures uncertainty and complex dynamics, but MMM lacks comparably stable physical laws. The financial quantitative-model analogy better captures non-stationarity and regime change. Unlike a passive forecaster, a merchant can intervene in its own marketing system to generate evidence.
- Different decompositions can fit the same historical revenue while giving materially different recommendations. Priors and posterior intervals are conditional on model assumptions; convergence, R-hat, no divergences and good fit do not establish causal validity.
- Time-based holdouts can test prediction under observed spend; synthetic recovery can test known simulated effects; historical replay can verify calculation consistency. None directly establishes the realized return of a budget allocation never executed. Avoid leakage and do not use the model's own counterfactual prediction as proof of its value.
- A simple before/after comparison is confounded by demand, competition, promotions, creative and other changes. Cross-model agreement is corroboration, not independent causal proof, especially when inputs or biases overlap.

## 3. Product acceptance and evidence

The product need not find a global optimum or guarantee each cycle improves. It should demonstrate that its decision policy outperforms a relevant existing policy over time, net of implementation and experimentation costs, within acceptable downside risk. The benchmark is the original strategy under comparable conditions, not the previous period's raw sales.

Three levels:
1. Technical: correct ingestion, calculations, diagnostics, reproducibility and stable workflows. The accepted synthetic MVP demonstrates this level and some model diagnostics; it does not establish merchant-level causal or commercial validity.
2. Model: time-based holdouts, reasonable response curves, sensitivity to assumptions and priors, uncertainty disclosure, calibration against independent experiments where available.
3. Business: compare MMM-assisted decisions against business-as-usual using randomized geo/market or merchant-level policy tests where feasible. Predefine outcome, budget constraints, eligibility, minimum commercially meaningful effect, sample size/power, duration, spillover risks and guardrails. Estimate effects and uncertainty; no guarantee for every merchant. If randomization is infeasible, matched comparisons or quasi-experiments can provide weaker evidence with explicit assumptions.

North star: validated incremental contribution profit attributable to product-assisted decisions, net of relevant costs. Supporting metrics: decision time, adoption, execution success, retention, willingness to pay, risk and experimental lift. Predicted lift is not realized lift.

## 4. Seven product opportunities

These are strategic hypotheses, not approved production features. Limited demo implementations of #2 and #3 were accepted in v1.1; see the implementation note below.

### 1. AI Decision & Execution (candidate-originated)
Compare MMM, attribution and other available Attribuly analyses horizontally through an AI Agent. Reconcile metric definitions, time horizons, evidence quality and disagreements instead of averaging incompatible estimates. Produce an explainable next-period budget plan and one-click deployment after merchant approval. Use deterministic constrained optimization and authorized execution APIs; enforce spend caps, previews, audit logs, rollback where supported and failure handling. Value: shorter analysis-to-action workflow.

### 2. Explainability & Verification
Explain why a recommendation differs from current spend, supporting and conflicting evidence, expected incremental outcome, uncertainty, assumptions, risks and how to test it. Example: a channel may be near saturation even though its average ROAS is high. Show downside and abstain when evidence is weak. Build trust before use with credible case studies, during use with bounded changes and approval, and after use with independent outcome measurement. Explanation alone is not proof.

### 3. Data Readiness Assessment
Assess history length, completeness, channel variation and collinearity, controls, outliers, measurement consistency and suitability before fitting. Explain what is missing and how to improve readiness. Automate data integration where authorized. Route unsuitable merchants to simpler analytics or experiments rather than forcing MMM. Thresholds require validation.

### 4. Model Health Monitoring
Monitor out-of-sample residuals, data quality, spend extrapolation, drift and parameter sensitivity. Distinguish data problems from regime changes; predictive error is a warning, not a causal diagnosis. Reassess or recalibrate as appropriate; suspend risky execution when evidence deteriorates. Retraining alone cannot fix missing confounders.

### 5. Active Learning & Experimentation
Use bounded, gradual budget adjustments and designed experiments to learn response curves and validate important decisions. Balance exploitation of expected profit with exploration for information value; choose experiments by expected decision value, cost and risk. Small changes are not automatically informative or causal; design controls, power and timing around carryover. Feed independent evidence back into the model. This is analogous to iterative optimization, not guaranteed gradient descent on a stationary objective.

### 6. Business-Aware Optimization
Include contribution margins, SKU availability, inventory, cash constraints, LTV, returns, fulfilment and merchant goals where reliable data exist. Optimize expected business profit subject to practical constraints rather than maximizing revenue or ROAS in isolation. Validate the chosen objective with customers.

### 7. Cross-Merchant Benchmarking & Validation (candidate-originated)
Use authorized, comparable merchant data for three distinct purposes:
- Benchmark model estimates against similar merchants by category, scale, geography, season and channel mix. Investigate outliers rather than treating the peer median as truth.
- Explore hierarchical Bayesian partial pooling and empirically informed priors to improve sparse-data estimates; test transferability on held-out merchants, avoid leakage and negative transfer. This cannot create causal identification from absent evidence.
- Test product value across merchants: stratified random assignment to MMM-assisted versus existing decision policy, with prespecified profit metrics and follow-up. If only observational data are available, disclose selection bias and limitations. Comparable merchants alone are not a control experiment.

A potential data moat arises from accumulated authorized data and independent experimental results improving decisions and attracting more merchants. This is contingent on data rights, privacy, commercial confidentiality, comparability and demonstrated generalization. Use access controls, aggregation and appropriate consent; do not expose another merchant's raw data.

## 5. Architecture and prioritization

Data ingestion/readiness + authorized peer evidence -> MMM / attribution / other models -> AI decision agent and constrained decision engine -> explainable recommendation -> merchant approval and deployment -> measurement, experimentation and model feedback. Monitoring and risk controls span the entire pipeline.

Preliminary priorities (not validated estimates):
- P0: #2 explainability/verification and #3 readiness.
- P1: #1 cross-model decision/execution and #4 health monitoring. Stage execution behind safety and permissions.
- P2: #5 active learning and #6 business-aware optimization.
- Strategic: #7 cross-merchant evidence; investigate feasibility early, implement in stages.

The accepted v1.1 demo is frozen; do not reopen it to implement additional ideas. First establish customer problem and fit: who owns budget allocation, how often decisions occur, what existing tools or agencies already do, whether sufficient data and budget variation exist, and what incremental value justifies adoption and price. Priorities may change after discovery.

## 6. Questions for the CEO

- Which merchant segment has the strongest unmet cross-channel allocation problem? What are current workflows and decision cadence?
- What actual data, integrations, experimental tools and cross-merchant permissions are available?
- What is the intended MMM scope and relationship to existing attribution and other products?
- What evidence would convince customers and the company that MMM improves decisions? What business metric and risk tolerance matter?
- Is the near-term goal insight, recommendation, execution or a validated learning loop? What deployment and commercial constraints apply?

## 7. Interview cheat sheet

- Why MMM: counterfactual problem; experiments strong but costly; historical modeling scales under assumptions.
- Why not trust fit alone: prediction is not causation; priors, confounding, drift and identifiability.
- Acceptance: outperform business-as-usual in expected long-term contribution profit, not every period or theoretical global optimum.
- Three discussion anchors: cross-model AI decision and one-click execution; explainability and independent validation; cross-merchant benchmarking, pooling and policy experiments.
- Strategic thesis: don't build a better MMM alone; build a better marketing decision system.
- Separate demonstrated synthetic MVP capabilities from unvalidated future product hypotheses.

## 8. Session handoff

Read PRD.md, STATUS.md, DECISIONS.md, RESEARCH.md, DEMO-GUIDE.md and this memo from the repository. Act as Product Lead and interview coach. Continue product walkthrough, MMM first principles and business value, design/decision review, strategy discussion, CEO demo rehearsal and mock interview. Use concise, practical coaching and challenge assumptions. No feature development or modification of the accepted MVP unless explicitly requested.

## 9. Accepted v1.1 demonstration update · 2026-12-05

The candidate authorized two narrowly scoped extensions to the previously accepted v1.0: #3 Data Readiness Assessment (PR #6) and #2 Decision Explainability with verification guidance only (PR #7). Both are merged and the demo is frozen again. See [integration acceptance](docs/mvp-v1.1-acceptance.md) and STATUS.md. Codex reported 32 passing tests and integrated Chrome verification on synthetic data. The broader strategic opportunities, actual experimentation and commercial validation remain hypotheses. No AI agent, automatic deployment or cross-merchant model has been implemented.


## 10. Merchant-facing information principles and v1.3 review trigger · 2026-12-06

Owner emphasizes intuitive presentation and merchant trust. Product Lead proposes five review criteria: intuitiveness (easy to understand), trustworthiness (transparent evidence and appropriately calibrated trust), relevance (serves a merchant business question), actionability (clear next step where appropriate), and risk awareness (material uncertainty and limitations remain visible). Use progressive disclosure for technical details; do not manufacture certainty or add information simply because it is available.

**Deferred candidate — v1.3 planning reminder:** Before defining MVP v1.3 scope, remind Owner to evaluate a merchant-facing saturation/response curve for explaining diminishing marginal returns and budget trade-offs. The existing model already estimates geometric adstock decay and logistic saturation parameters; this candidate concerns presentation, not adding those mechanisms. Evaluate usefulness, cognitive load, posterior uncertainty, spend support, carryover assumptions, and honest labeling before approving implementation. Raw adstock/saturation parameters and adstock curve remain deferred. This is a review trigger, not a release commitment or authorization to implement. Do not reopen frozen v1.2 scope; complete its functional-parity acceptance first. See docs/mvp-v1.2-fine-tuning.md for active scope.


## 11. v1.3 planned scope update · 2026-12-06
Owner agreed to add saturation response visualization (P1) and adstock effect visualization (P2) to v1.3 planning; advanced model configuration (P3) is evaluation-only and automatic budget optimization requires separate assessment. This supersedes the earlier reminder-only/deferred visualization record in section 10. See [v1.3 planning](docs/mvp-v1.3-planning.md). No v1.2 scope change or implementation authorization before its acceptance.
