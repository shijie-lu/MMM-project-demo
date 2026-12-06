# Archived future research — NOT ACTIVE

Owner decision 2026-12-06: do not open v1.3. v1.2 is the final interview deliverable. The historical proposal below is retained for reference only; all priorities and implementation gates are inactive until explicitly reauthorized. No development is approved.

---

# MVP v1.3 — planned scope (Owner agreed, implementation gated)

Date: 2026-12-06. This planning record follows the public Attribuly MMM positioning comparison (https://attribuly.com/zh-CN/features/mmm/). Public claims are not verified internal implementation. Start v1.3 planning only after v1.2 integrated technical and Owner acceptance; read latest main and revalidate feasibility. No authorization to change v1.2.

| ID | Priority | Planned scope |
| --- | --- | --- |
| V13-001 | P1 | Merchant-facing saturation/response curve by channel: show diminishing marginal returns and explain budget trade-offs using actual fitted posterior parameters. |
| V13-002 | P2 | Merchant-facing adstock/carryover visualization: explain how effects persist across weeks, using the existing fitted decay and normalized four-lag weights, with uncertainty. |
| V13-003 | P3 | Evaluate advanced model configuration for expert users only; default automatic estimation remains. No parameter editing implementation until separate Owner approval of design, semantics and risk. |
| V13-004 | Separate assessment | Automatic budget optimization: evaluate objective, constraints, reliability and incremental value independently; not authorized for implementation. |

## Design / acceptance gates for V13-001 and V13-002

- Intuitive, trust-calibrated, relevant, actionable, risk-aware; minimize cognitive burden. Prefer simple visuals and concise explanations; no raw parameters by default. Decide placement and detailed UX at v1.3 kickoff, not now.
- Existing model already fits geometric adstock and logistic saturation. Reuse posterior samples, scaling and existing verified response implementation where suitable; no model refactor or new dependencies assumed. Do not imply a Hill curve or hard saturation threshold is implemented.
- Define response curve's x-axis, USD units, period and carryover scenario explicitly. Distinguish effective ad exposure from raw spend; do not mislabel conditional revenue as observed or causal. Compute uncertainty across paired posterior samples; label extrapolation beyond supported historical inputs, and avoid unsupported precision or certainty. Do not imply individually in-range spend establishes joint support.
- Show adstock as normalized exposure weights or clearly labeled relative lag weights, not actual revenue percentages. Respect current week plus previous three weeks and clarify truncation. Show uncertainty and distinguish carryover from causal evidence.
- Respect active fit fingerprint, source invalidation, diagnostic gates and existing risk rules; no stale or fabricated values. Test against fitted contributions and existing scenario calculations with actual synthetic runs. No positive recommendations from weak evidence.
- Reassess engineering effort and acceptance criteria before implementation; do not reopen v1.2. Advanced configuration and optimizer require independent scope approval.
