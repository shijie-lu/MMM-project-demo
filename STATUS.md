# Project status

## Current phase
MVP product scope documented. Ready for a technical feasibility spike and implementation planning.

## Repository synchronization
- On 2026-12-05, Codex verified SSH fetch, local main tracking origin/main, a non-mutating push dry run, and pushed a STATUS.md-only sync update (fdba96b).
- ChatGPT and Codex can exchange committed project documents through GitHub. This is not live synchronization of uncommitted local files.

## Product baseline
- PRD.md specifies merchant-facing weekly MMM demo scope, non-goals, full journey, and AC1–AC10.
- RESEARCH.md contains preliminary external evidence and clearly labeled hypotheses.
- This is an interview prototype, not Attribuly's officially approved product scope. Attribuly publicly markets MMM early access, even though the interview assumes a greenfield assignment.

## First engineering assignment
Milestone 1 technical spike: inspect Mac/Python environment; select supported Python and compatible pinned PyMC-Marketing dependencies; create a reproducible synthetic weekly dataset; demonstrate a *real* small Bayesian fit via supported PyMC-Marketing API in a standalone script; report runtime, output/diagnostics, limitations and any installation failures. Add tests for reproducibility and obvious data invariants, plus precise setup/run commands. Use a feature branch and PR. Do not fabricate fit results or implement the full dashboard yet.

## Next action for Codex
Pull origin/main, read PRD.md, RESEARCH.md and AGENTS.md, complete Milestone 1 in a branch and open a PR for review. Update STATUS.md in that branch with actual test outcomes.

## Outstanding risks / decisions
- Actual environment and PyMC-Marketing API compatibility not yet tested.
- Model identifiability, sampling latency, synthetic-data quality and what-if uncertainty remain open engineering/statistical risks.
- User has not explicitly approved production integration, advanced optimization or marketing execution; these remain excluded.
