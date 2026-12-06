# Final interview delivery — MVP v1.2

Accepted 2026-12-06 by Owner and Product Lead. Application baseline `98f424cefe8ab972f1914314d959598e82dff860`. Independent interview prototype, not an official Attribuly product. No v1.3 development authorized.

## Demo
Run using pinned instructions in [README](../README.md) at http://127.0.0.1:8512. Load the synthetic example, show observed data and readiness, run Channel Analysis, show model quality, channel estimates and uncertainty, then Budget Planning. With default four-week budget $7,102.85, compare 80% search (historical synthetic fit +$628.93, central 90% interval $382.61–$874.91), then 100% search (inconclusive and extrapolation warning). Reset to baseline. Use original CSV 06 to show actionable data blocker; optionally CSV 03 to demonstrate sampling gate using actual diagnostics. Fit times and outputs may vary. See [DEMO-GUIDE](../DEMO-GUIDE.md).

## Evidence and limits
Codex reported 49 passing tests, pip check and four sequential Chrome workflows after final share fix; seven original synthetic CSV checks in PR #16 and exact same-fit parity for seven scenarios. Fresh Chrome at 8512 verified 44.5 share display; earlier discrepancy did not reproduce. Product Lead reviewed code and screenshots, did not independently rerun tests. Owner accepted. Desktop synthetic verification only; no claim of real merchant usability, predictive accuracy, causal lift, profit or production concurrency.

## Delivery index
- [README](../README.md): run instructions and model contract
- [PRD](../PRD.md), [research](../RESEARCH.md), [strategy](../PRODUCT-STRATEGY.md), [decisions](../DECISIONS.md), [status](../STATUS.md)
- [v1.2 integration acceptance](mvp-v1.2-acceptance.md), [Owner polish evidence](mvp-v1.2-owner-polish-acceptance.md), [final share fix PR #17](https://github.com/shijie-lu/MMM-project-demo/pull/17)
- [Original seven fixtures](../tests/fixtures/owner-csv/README.md)
- [Inactive future research](mvp-v1.3-planning.md)

Focus of interview discussion: why MMM is useful despite uncertainty, merchant experience and risk gates, product trade-offs and validation roadmap, and cross-model decision support as future hypothesis. Do not imply an optimizer, response curves, automatic execution or AI decision agent has shipped.
