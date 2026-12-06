# Project status — v1.2 frozen

**Accepted 2026-12-06.** Owner and Product Lead approved. Independent MMM project; no active development. v1.3 deferred (D020).

- Accepted application baseline: [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860). Later documentation changes do not change runtime.
- Local app: http://127.0.0.1:8512. Codex verified the correct checkout and fresh Chrome share display `44.5` at the accepted baseline. Earlier four-decimal display did not reproduce; cause unknown. Current local sync after documentation changes is not verified.
- 11 FT and nine OA refinements accepted. Latest reported 49 regression tests, seven targeted tests, pip check and four sequential Chrome workflows passed. Seven original CSV cases verified in PR #16. Same-fit parity for previous report fields and seven planning scenarios; model, validator, planner, decision classifier and dependency pins unchanged.
- No known engineering blocker in tested desktop Chrome on Apple M2/Python 3.12.6. Merchant usability, real-data predictive accuracy, causal lift, profit, production concurrency and other environments remain unverified. Codex ran tests; Product Lead reviewed evidence without independent rerun.

## Handoff

Read [README](README.md), [AGENTS](AGENTS.md), [PRD](PRD.md), [DECISIONS](DECISIONS.md), [technical reference](docs/technical-reference.md) and [acceptance](docs/acceptance.md). For any explicitly approved future work, consult [v1.3 planning](docs/mvp-v1.3-planning.md). Establish scope, acceptance criteria and baseline before implementation. No further development authorized.

Documentation consolidation only; no application changes or new runtime tests. Historical test records are indexed in the consolidated acceptance report.
