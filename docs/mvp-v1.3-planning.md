# v1.3 — deferred handoff (NOT ACTIVE)

Owner decision D020, 2026-12-06: stop development at accepted v1.2. This document is prepared for possible future use, not a release commitment. **No implementation, PR, or experiment is authorized until Owner explicitly reopens scope.**

## Starting point

- Application baseline [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860); start from latest committed main, confirm application parity.
- Read [AGENTS](../AGENTS.md), [STATUS](../STATUS.md), [PRD](../PRD.md), [technical reference](technical-reference.md), [decision log](../DECISIONS.md), [strategy](../PRODUCT-STRATEGY.md) and [final evidence](mvp-v1.2-owner-polish-acceptance.md).
- v1.2 already estimates geometric adstock and logistic saturation. No need to add these mechanisms or merchant inputs merely to visualize them.
- Last reported baseline: 49 tests, four sequential Chrome workflows; seven original [fixtures](../tests/fixtures/owner-csv/README.md). Re-run baseline on future kickoff; do not assume old results prove new work.

## Candidate backlog (historical priorities; all inactive)

| ID | Priority | Question / candidate |
| --- | --- | --- |
| V13-001 | P1 | Saturation response curve: where do additional spend dollars yield diminishing modeled returns? |
| V13-002 | P2 | Adstock visualization: how does modeled exposure carry across weeks? |
| V13-003 | P3 evaluation only | Expert model configuration; automatic estimation remains default. Separate approval for editing. |
| V13-004 | Separate assessment | Automatic budget optimization: objective, constraints, risk and evidence before implementation. |

Public comparison: [Attribuly MMM](https://attribuly.com/zh-CN/features/mmm/); public claims do not verify internal implementation. Broader cross-model AI, monitoring, experimentation and profit hypotheses are in [strategy](../PRODUCT-STRATEGY.md), not this candidate release.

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

[Original archived proposal](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.3-planning.md) · [D020](../DECISIONS.md#d020--end-development-at-v12-and-defer-v13).
