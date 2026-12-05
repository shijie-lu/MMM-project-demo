# Product & Engineering Decision Log

Purpose: record why material decisions were made, alternatives, trade-offs, evidence and revisit triggers. This is an objective project record, not a private interview memo. Dates below indicate initial log entry (2026-12-05), not necessarily original decision date. Evidence from Codex's local runs is reported evidence unless independently reproduced.

## D001 — Reuse PyMC-Marketing
- Origin: CEO's requested PyMC direction, as reported by Owner; ChatGPT proposed PyMC-Marketing.
- Problem / alternatives: implement MMM ourselves, use another framework such as Meridian, or reuse PyMC-Marketing.
- Decision / trade-off: reuse PyMC-Marketing to focus on product workflow and established model components; accept library/version constraints and the need to understand statistical assumptions.
- Evidence: M1 real four-chain fit on synthetic data, pinned environment; [PR #1](../../pull/1), README, STATUS.
- Revisit if supported APIs, performance, calibration or production constraints become inadequate.

## D002 — Streamlit for prototype
- Origin: ChatGPT proposal within Owner's Python/Codex workflow.
- Alternatives: custom frontend/API or Streamlit.
- Decision / trade-off: use Streamlit for a fast local end-to-end Python demo; accept UI flexibility and production architecture limitations.
- Evidence: M2 local app and reported Chrome smoke tests; [PR #2](../../pull/2).
- Revisit after merchant pilot or when existing product integration requires a different architecture.

## D003 — Validate technical feasibility before UI
- Origin: ChatGPT milestone planning; Codex implementation.
- Problem: model runtime, installation and actual fit uncertain on target Mac.
- Alternatives: build UI first, run parallel spike, or validate core engine first.
- Decision / trade-off: first build a small standalone fit; defer visible UI until core feasibility established.
- Evidence: M1 reported cold/warm runtime 28.08/9.09 s, zero divergences, max R-hat 1.0080/1.0050, qualitative decay recovery, clean environment tests. One synthetic process only; not independent replication or causal proof.
- Revisit performance assumptions on larger real datasets.

## D004 — Synthetic-first data with CSV import
- Origin: ChatGPT MVP design; Codex implementation.
- Alternatives: live integrations, real merchant-only data, synthetic-only demo.
- Decision / trade-off: seeded synthetic dataset plus validated CSV input; known generating process and reproducibility, but limited realism and no production connector validation.
- Evidence: M1 generator tests; M2 12 tests and reported browser flows. See PRD, MILESTONE-2, STATUS.
- Revisit with consented representative merchant data; validate schema and onboarding needs.

## D005 — Fit existing Attribuly product style
- Origin: Owner explicitly requested stronger visual alignment; Codex researched public references.
- Alternatives: generic Streamlit dashboard, standalone branding, approximate existing product shell.
- Decision / trade-off: approximate public Attribuly application patterns, consistent green theme, sidebar and reporting hierarchy; no access to internal tokens or exact navigation.
- Evidence: DESIGN.md and M2 screenshots; ChatGPT inspected two screenshots during review.
- Revisit with actual product access and official design system.

## D006 — Expose model uncertainty and quality
- Origin: Owner challenged MMM reliability and omitted variables; ChatGPT translated concerns into requirements.
- Alternatives: point estimates only, technical diagnostics only, merchant-first estimates with uncertainty and quality caveats.
- Decision / trade-off: readiness checks, posterior intervals, diagnostic warnings and limits on interpretation; more UI/engineering complexity, no promise of causal identification.
- Evidence: M2 readiness tests merged. M3 reported a no-promo run with one divergence and max R-hat 1.0130, and failure-path tests; M3 code/PR not yet reviewed at entry.
- Revisit thresholds, messaging and calibration after real merchant pilot; good convergence is not causal validation.

## D007 — Scenario comparison before automatic optimization
- Origin: ChatGPT proposed MVP scope in response to uncertainty concerns.
- Alternatives: automated budget optimization, fixed-budget scenario comparison, historical report only.
- Decision / trade-off: compare two allocations with equal total budget over four weeks, paired posterior differences and explicit assumptions; no optimizer or automatic spend execution in v0.
- Evidence: PRD and MILESTONE-4 specification only; M4 implementation and validation pending.
- Revisit after reliable scenario calculations, user comprehension and experiment-calibrated evidence.

## D008 — GitHub as shared project state
- Origin: Owner requested reduced cognitive load and created private repo; ChatGPT and Codex configured workflow.
- Alternatives: manually copy prompts/context, shared files, GitHub-backed handoffs.
- Decision / trade-off: committed project documents and PRs are shared source of truth; local uncommitted work is not visible and Owner still triggers Codex. SSH resolved local HTTPS authentication blocker.
- Evidence: sync commit fdba96b; STATUS; successful subsequent PRs. Commit prefixes distinguish workflow, not authenticated identities.
- Revisit if manual handoff cost materially increases; avoid building orchestration prematurely.

## D009 — Milestones, acceptance criteria and PR review
- Origin: ChatGPT proposed workflow, Owner adopted it, Codex executes.
- Alternatives: one-shot generation, continuous informal edits, staged review.
- Decision / trade-off: requirements and acceptance criteria before implementation, feature branches, tests, review before merge; modest documentation overhead in exchange for traceability and reduced rework.
- Evidence: M1/M2 merged after static review and reported tests; M3 in progress locally, paused by usage limit. No claim of independently rerunning local tests.
- Revisit if process overhead outweighs value for small reversible tasks.

## Entry template
### Dxxx — Decision title
- Date / status / responsible role:
- Problem / alternatives:
- Decision / trade-off:
- Evidence (link to PR, test, document; label unverified reports):
- Revisit trigger:

Append material decisions only; reference earlier IDs when superseding. Do not silently rewrite history. No routine bug-fix diary, personal interview scripts, credentials or private merchant data.
