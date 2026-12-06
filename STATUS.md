# Project status — v1.2.9 development branch

**Accepted 2026-12-06.** Owner and Product Lead approved. Independent MMM project. Main remains accepted v1.2; v1.2.9 development authorized on feature/v1.2.9 (D022), M1 first. v1.3 deferred.

- Accepted application baseline: [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860). Later documentation changes do not change runtime.
- Local app: http://127.0.0.1:8512. Codex verified the correct checkout and fresh Chrome share display `44.5` at the accepted baseline. Earlier four-decimal display did not reproduce; cause unknown. Current local sync after documentation changes is not verified.
- 11 FT and nine OA refinements accepted. Latest reported 49 regression tests, seven targeted tests, pip check and four sequential Chrome workflows passed. Seven original CSV cases verified in PR #16. Same-fit parity for previous report fields and seven planning scenarios; model, validator, planner, decision classifier and dependency pins unchanged.
- No known engineering blocker in tested desktop Chrome on Apple M2/Python 3.12.6. Merchant usability, real-data predictive accuracy, causal lift, profit, production concurrency and other environments remain unverified. Codex ran tests; Product Lead reviewed evidence without independent rerun.

## Handoff

Read [README](README.md), [AGENTS](AGENTS.md), [PRD](PRD.md), [DECISIONS](DECISIONS.md), [technical reference](docs/technical-reference.md) and [acceptance](docs/acceptance.md). Consult [v1.2.9 plan](docs/mvp-v1.3-planning.md). M1 only: verify clean checkout and baseline (49 existing tests, pip check), then implement and test shared verified response calculations, marginal iROAS, saturation and adstock summaries, constrained search and joint-support screening. Benchmark warm optimization on pinned environment. Report actual evidence, blockers and design tradeoffs for Product Lead review; stop before M2 UI integration. Do not merge main.

Kickoff documentation only; no application changes or new runtime tests yet. Historical test records are indexed in the consolidated acceptance report.
