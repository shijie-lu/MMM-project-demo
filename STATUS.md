# Project status — MVP v1.2.9 accepted and frozen

Owner and Product Lead accepted the application at [01fb175](https://github.com/shijie-lu/MMM-project-demo/commit/01fb175da495ccf934fb29eb12b823aa97bae344) on 2026-12-07. D027 authorizes release to main. After merge, committed main is the sole accepted source of truth. No further development authorized; v1.3 remains inactive.

- Delivered: data readiness, real Bayesian fit, revenue contribution, marginal iROAS, saturation, adstock, constrained budget optimization, exact-cent scenario comparison and risk-first Decision Insights.
- Final engineering evidence: 70 regression tests, pip check, five sequential Chrome workflows, seven original synthetic CSV cases; exact same-fit numerical parity; warm search median 0.335 s, max 0.342 s.
- Owner functional walkthrough 5/5 and visual polish 7/7 passed. Minor applied-state emphasis and revenue chart presentation observations accepted as non-blocking.
- Product Lead reviewed code and reported evidence, not an independent runtime rerun. Synthetic desktop evidence only; real merchant usability, causal lift, production operation and narrow screens remain unverified.
- Local app: http://127.0.0.1:8512. After merge, Codex must sync local main and verify startup; do not assume local sync from remote merge.

See [acceptance evidence](docs/acceptance.md#final-ui-polish-verification), [Owner acceptance](docs/acceptance.md#final-owner-acceptance-and-release), [decisions](DECISIONS.md), and [deferred planning](docs/mvp-v1.3-planning.md). Previous v1.2 runtime baseline 98f424c remains in Git history. No implementation or experiment until Owner reopens scope.
