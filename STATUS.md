# Project status — v1.2.9 development branch

**Accepted 2026-12-06.** Owner and Product Lead approved. Independent MMM project. Main remains accepted v1.2; v1.2.9 development authorized on feature/v1.2.9 (D022), M1 first. v1.3 deferred.

- Accepted application baseline: [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860). Later documentation changes do not change runtime.
- Local app: http://127.0.0.1:8512. Codex verified the correct checkout and fresh Chrome share display `44.5` at the accepted baseline. Earlier four-decimal display did not reproduce; cause unknown. The M1 kickoff checkout matched the accepted runtime.
- 11 FT and nine OA refinements accepted. Latest reported 49 regression tests, seven targeted tests, pip check and four sequential Chrome workflows passed. Seven original CSV cases verified in PR #16. Same-fit parity for previous report fields and seven planning scenarios; model, validator, planner, decision classifier and dependency pins unchanged.
- No known engineering blocker in tested desktop Chrome on Apple M2/Python 3.12.6. Merchant usability, real-data predictive accuracy, causal lift, profit, production concurrency and other environments remain unverified. Codex ran tests; Product Lead reviewed evidence without independent rerun.

## v1.2.9 M1 handoff

M1 engineering work is ready for Product Lead review. The clean development checkout started at `3557ff0` and matched the accepted v1.2 runtime. Baseline pip check and all 49 tests passed. The completed M1 suite passed all 61 tests. The synthetic real-fit benchmark met both warm latency targets, and seven same-fit manual comparisons matched the accepted evaluator exactly.

M1 delivers the shared response evaluator, marginal iROAS, saturation and adstock summaries, and constrained exact-cent search with joint-support screening. See the [M1 engineering acceptance report](docs/acceptance.md#v129-m1-engineering-acceptance) and [technical reference](docs/technical-reference.md#v129-m1-calculation-layer). Product Lead review is the next gate. M2 interface and lifecycle integration and M3 release validation remain pending.
