# Product & Engineering Decision Log

**Current status:** v1.2 accepted and frozen (D019); v1.3 deferred (D020). Entries preserve their original decision-time status, not open tasks. D013–D018 were implemented and accepted; D018 supersedes only the share portion of D017. See [STATUS](STATUS.md) for current evidence and [historical measurements](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md) for historical evidence cited below.

Purpose: record why material decisions were made, alternatives, trade-offs, evidence and revisit triggers. This is an objective record of the independent project. Dates below indicate initial log entry (2026-12-05), not necessarily original decision date. Evidence from Codex's local runs is reported evidence unless independently reproduced.

## D001 — Reuse PyMC-Marketing
- Origin: PyMC-based modeling direction selected for the project; ChatGPT proposed PyMC-Marketing.
- Problem / alternatives: implement MMM ourselves, use another framework such as Meridian, or reuse PyMC-Marketing.
- Decision / trade-off: reuse PyMC-Marketing to focus on product workflow and established model components; accept library/version constraints and the need to understand statistical assumptions.
- Evidence: M1 real four-chain fit on synthetic data, pinned environment; [PR #1](https://github.com/shijie-lu/MMM-project-demo/pull/1), README, STATUS.
- Revisit if supported APIs, performance, calibration or production constraints become inadequate.

## D002 — Streamlit for prototype
- Origin: ChatGPT proposal within Owner's Python/Codex workflow.
- Alternatives: custom frontend/API or Streamlit.
- Decision / trade-off: use Streamlit for a fast local end-to-end Python demo; accept UI flexibility and production architecture limitations.
- Evidence: M2 local app and reported Chrome smoke tests; [PR #2](https://github.com/shijie-lu/MMM-project-demo/pull/2).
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
- Evidence: M1 generator tests; M2 12 tests and reported browser flows. See PRD, STATUS and acceptance.
- Revisit with consented representative merchant data; validate schema and onboarding needs.

## D005 — Fit existing Attribuly product style
- Origin: Owner explicitly requested stronger visual alignment; Codex researched public references.
- Alternatives: generic Streamlit dashboard, standalone branding, approximate existing product shell.
- Decision / trade-off: approximate public Attribuly application patterns, consistent green theme, sidebar and reporting hierarchy; no access to internal tokens or exact navigation.
- Evidence: PRD design section and M2 screenshots; ChatGPT inspected two screenshots during review.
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
- Evidence: Original scope specification only; M4 implementation and validation pending.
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

## D010 — Reconcile historical revenue in original units before reporting
- Date / status / responsible role: 2026-12-05 · Implemented in Milestone 3 · Codex, following the milestone's reporting requirements.
- Problem / alternatives: use a posterior predictive band with observation noise, report point estimates, or summarize posterior draws of latent expected revenue and its additive components.
- Decision / trade-off: use the pinned PyMC-Marketing original-scale APIs. Verify date and channel alignment, original USD and draw-level accounting before publishing results. Aggregate revenue before computing intervals. The band expresses uncertainty about expected historical revenue. Forecast or observation uncertainty needs a separate calculation.
- Evidence: the real 78-week sample reconciled to within $3.64 × 10⁻¹² across weeks and draws. Targeted tests cover within-draw share and ratio arithmetic, signed controls, unavailable ratios and invalid output. See [STATUS.md](STATUS.md) and [README.md](README.md).
- Revisit if the model adds nonlinear links, interactions, a new target scale or prediction intervals.

## D011 — Keep explicit fits in the active session
- Date / status / responsible role: 2026-12-05 · Implemented in Milestone 3 · Codex, following the milestone's session requirements.
- Problem / alternatives: refit on rerun, share cached fits across sessions, queue jobs in a separate service, or retain the model after an explicit local fit.
- Decision / trade-off: reuse a completed model and summary within the active session under a fingerprint of validated rows and model settings. Clear them on source changes and publish only after fit and summary succeed. This preserves the fitted state for future scenario work. Closing the session loses results, and an active fit occupies the session's run.
- Evidence: Chrome verified that navigation reused a fit and an invalid upload cleared it. A Streamlit test with an injected sampler failure verified sanitized errors, manual retry and reset.
- Revisit if fit latency, cancellation needs or multi-user workloads justify a job service.

## Entry template
### Dxxx — Decision title
- Date / status / responsible role:
- Problem / alternatives:
- Decision / trade-off:
- Evidence (link to PR, test, document; label unverified reports):
- Revisit trigger:

Append material decisions only; reference earlier IDs when superseding. Do not silently rewrite history. No routine bug-fix diary, unrelated personal material, credentials or private merchant data.

## D012 — Verify the four-week response against each active fit
- Date / status / responsible role: 2026-12-05 · Implemented on the Milestone 4 branch · Codex.
- Alternatives: repeated library predictions for each edit, or deterministic evaluation with a fitted-output cross-check.
- Decision: evaluate normalized adstock then logistic saturation with fitted scales and posterior parameters. Replay the complete history against the library in original USD once per planning session fit. Reuse the verified evaluator for edits, with identical prehistory and draw IDs on both sides. This adds verification work on first entry and makes subsequent comparisons deterministic.
- Evidence: the real synthetic replay and paired comparison are recorded in STATUS.md. Poor diagnostics or a failed replay block comparison.
- Revisit when the fitted model changes its transformation, lag convention, units, or when larger histories make full verification expensive.


## D013 — UI refinement with functional parity
- Date / status / responsible role: 2026-12-06 · Owner approved; ChatGPT specification, implementation pending.
- Alternatives: retain v1.1 unchanged, extend model/features, or refine merchant presentation only.
- Decision: approve eleven bounded UI items, remove merchant-facing historical fitting chart while preserving engineering evidence, retain three-state admission and separate sampling gates, use display-only heuristic readiness scores and existing posterior summaries, keep numeric budget input to avoid dual-state risk. See [v1.2 scope](docs/acceptance.md#delivered-refinement-scope). No model, dependency, validator or scenario logic changes.
- Evidence: Owner feedback and design review, not real merchant testing. No new implementation evidence yet.
- Revisit after integrated technical and Owner product acceptance, or if any proposed UI change requires core changes.

## D014 — Use a signed breakdown when modeled revenue shares would mislead
- Date / status / responsible role: 2026-12-06 · Implemented in WP-02, pending Product Lead review · Codex, following D013 and FT-009.
- Problem / alternatives: a share bar can conceal a subtractive component. A table throughout would show amounts but make the positive mix harder to scan.
- Decision / trade-off: show each component mean over the sum of modeled component means when all displayed estimates and interval endpoints are nonnegative and the total is finite and positive. Otherwise show signed amounts with intervals. A component whose central interval extends below zero triggers the table even when its mean is positive.
- Evidence: a real synthetic upload produced a negative promotion contribution and showed the signed table. The built-in fit and the upload with no promotion control showed a single share bar. Targeted tests cover invalid and zero totals and intervals that cross zero. [WP-02 acceptance](docs/acceptance.md#historical-evidence-index)
- Revisit if future model components interact, use a non-additive link, or require a different representation for signed estimates.

## D015 — Keep monetary display precision separate from the planning decision
- Date / status / responsible role: 2026-12-06 · Implemented in WP-03, pending Product Lead review · Codex, following D013 and FT-011–013.
- Problem / alternatives: cent-formatted intervals can look as if they touch zero even when the raw interval excludes it. Formatting every result at greater precision would reduce readability.
- Decision / trade-off: use cent-formatted monetary results and plot the raw mean, endpoints and zero in a shared domain. For a truly all-zero result, the chart uses a fixed axis around zero. If an endpoint rounds to zero and the interval excludes zero, explain that decision direction uses unrounded endpoints.
- Evidence: targeted tests cover both sides of the boundary and the all-zero case. A one-cent comparison is part of the Chrome acceptance workflow. [WP-03 acceptance](docs/acceptance.md#historical-evidence-index)
- Revisit if display currency precision or the uncertainty interval changes.


## D016 — Bounded Owner acceptance UI polish
- Date / status / responsible role: 2026-12-06 · Owner authorized; ChatGPT scope; implementation pending.
- Problem / alternatives: freeze integrated v1.2 as-is, broaden modeling capability, or address observed merchant-facing UX friction with limited presentation changes.
- Decision: eight P1 refinements and conditional loading improvement per [Owner polish specification](docs/acceptance.md#delivered-refinement-scope). Semantic grouping, concise status/error/action/assumption explanations, signed table readability, interval labels and symmetric input steps. Refines D013/D015 presentation requirements only: prefer one-decimal share resting display but exact input/reset precision takes precedence; escalate unsupported controls. No model, validator, diagnostic gate, decision classifier, dependency or arithmetic changes.
- Evidence: Owner synthetic walkthrough and screenshots, not independent real merchant validation. Integrated engineering acceptance remains historical evidence; rerun after polish.
- Revisit on final Product Lead and Owner acceptance or if requested display/input behavior requires broader changes.

## D017 — Keep exact planning fields with formatted readouts
- Date / status / responsible role: 2026-12-06 · Implemented for Product Lead review · Codex, applying the precision priority in D016.
- Evidence: the pinned Streamlit number input rejected grouped formatting. Native Chrome stepped from rounded display text when a one-decimal share format was applied. A no-op blur preserved the precise value in the probe.
- Decision / trade-off: retain native precision-safe fields and show grouped USD and one-decimal shares beside them. Standard Streamlit buttons update only the committed widget keys using decimal steps and clamp at bounds. This meets the step requirement while the editable fields retain their precision-friendly format.
- Revisit if a later supported native widget offers independent resting and editing formats with precision-safe stepping, or the Owner authorizes a broader control design. [Owner polish evidence](docs/acceptance.md)

## D018 — Format proposed search share without rounding the baseline

- Owner requested one-decimal display and entry for proposed search share, refining the share-only portion of D017.
- The native field formats the share to one decimal. Committed edits round to one decimal. Reset and the existing ±5 percentage-point buttons still use the full stored value. The budget input and readout use the prior behavior.


## D019 — Accept and freeze MVP v1.2
- Date / status / responsible role: 2026-12-06 · Owner accepted (LGTM); Product Lead approved; frozen.
- Decision: accept application baseline `98f424cefe8ab972f1914314d959598e82dff860` after bounded UI refinement and Owner polish. D018 share formatting supersedes the share portion of D017. Keep budget native precision fallback. No further UI or feature work absent new Owner direction.
- Evidence: PRs #13, #16, #17, engineering reports, seven original synthetic cases and Codex fresh Chrome verification of 44.5 on port 8512. Earlier display discrepancy not reproduced; root cause unknown. Product Lead static review, not independent execution.
- Revisit only for material defects or separately approved future scope. Real merchant and production validation remain pending.


## D020 — End development at v1.2 and defer v1.3
- Date/status/role: 2026-12-06 · Owner directed; final delivery.
- Decision: retain D019 accepted baseline, do not open v1.3. Archive saturation/adstock visualization, advanced configuration and optimizer as inactive future research; supersede earlier planned scope and pending PR #9, without deleting its history. No additional feature development.
- Evidence: accepted synthetic demo and Owner LGTM, not commercial validation. Revisit only on explicit Owner authorization.

## D021 — Owner confirms v1.2.9 planning scope
- Date/status/role: 2026-12-06 · Owner confirmed planning scope only; Product Lead specification. D019 and D020 remain effective for runtime freeze and implementation authorization.
- Alternatives: keep manual comparison only, expand planning flexibility, or complete the bounded recommendation workflow.
- Decision: include constrained budget optimization, marginal iROAS, saturation response curve, adstock visualization, settings/assumptions consolidation, and upgraded Decision Insights. Retain fixed four weeks and default baseline; defer editable settings to v1.3, custom horizon and custom baseline. See [final plan](docs/mvp-v1.3-planning.md#v129--complete-the-decision-loop-owner-confirmed-scope-implementation-not-authorized).
- Evidence: Owner walkthrough and scope selection, static code review; no implementation, runtime test, performance benchmark or commercial validation. Numerical, support and performance criteria are Product Lead proposals for kickoff review.
- Revisit: explicit Owner implementation authorization, material feasibility or scope tradeoffs, or pilot evidence. No feature implementation or release authorized.

## D022 — Authorize v1.2.9 development on a dedicated branch
- Date/status/role: 2026-12-06 · Owner explicitly authorized development; Product Lead kickoff. Supersedes D020/D021 only for authorized v1.2.9 work. D019 accepted v1.2 runtime remains frozen on main; v1.3 remains deferred.
- Decision: create feature/v1.2.9 from confirmed documentation head 2709baba99fadda45a79cc2257a9b8dc5eb5620c (PR #22 contains documentation only, base main fcae997). Implement M1 first under the six-feature approved plan; M2 and M3 proceed only after preceding milestone review. Preserve core model, data contract and pins; escalate material changes. Do not merge main or PR #22 without separate Owner authorization.
- Evidence: Owner kickoff instruction, PR metadata and changed filenames. No new runtime tests, benchmarks or implementation yet; Codex must verify baseline before editing.
- Revisit: M1 evidence review, material feasibility concerns, or Owner scope change.

## D023 — Search the exact-cent grid and screen both plans for joint support

- Date / status / role — 2026-12-06, implemented in M1 for Product Lead review, Codex.
- Alternatives — Continuous optimization would need a separate search and cent-rounding policy. Restricting the objective search to the hull would conceal the distinction between the per-channel-feasible model maximum and support for taking action. A hull in raw dollar coordinates is sensitive to differences in channel scale.
- Decision — Evaluate the specified discrete candidates in batches with the existing verified posterior kernel. Derive feasibility in integer cents and use the fitted mean as the objective. Use a two-dimensional hull of paired observed weekly spends after rescaling each axis to its observed range. Gate automatic advice on both plans with explicit unknown support for degenerate hulls. Record the candidate and its support separately.
- Tradeoff and evidence — The grid has finite resolution, and the hull can include sparse regions. The normalized tolerance accepts numerical boundary cases and excludes effectively collinear history. Independent exhaustive tests covered the optimum, cent boundaries and ties. Synthetic triangle and collinearity cases exercised the advice gate. Ten warm searches passed the latency target. See [M1 acceptance](docs/acceptance.md#v129-m1-engineering-acceptance).
- Revisit if Product Lead review or pilot evidence identifies material grid resolution, hull sparsity, near-collinearity or actionability concerns, or if the model or channel count changes.

## D024 — Keep the applied allocation with the fit and store its cents separately

- Date / status / role — 2026-12-06, integrated in M2 for Product Lead review, Codex.
- Alternatives — Rebuild Proposed from the displayed share, which can change the allocation by several dollars. Use a separate permanent planning mode, which adds another workflow and more synchronization.
- Decision — Keep the search result in the active fit, indexed by budget and both channels’ limits. Apply copies the exact allocation into Proposed and preserves its paired comparison. The share control displays one decimal and can still be edited. A committed share edit switches Proposed to manual and keeps the saved candidate for comparison or reapplication. Budget or limit changes clear the candidate and restore the baseline split if it was applied. Navigation within the same source and fit preserves current inputs. Source or fit replacement clears them.
- Tradeoff and evidence — Manual comparisons remain available outside search limits and show their range and joint-support risks. A model-best allocation is visible even when an action is withheld. The application tests assert exact cents, provenance and invalidation. See [M2 acceptance](docs/acceptance.md#v129-m2-engineering-acceptance).
- Revisit if there are more channels, saved plans across sessions, or a request to edit exact per-channel spend.

## D025 — Give the hold decision precedence over modeled direction

- Date / status / role — 2026-12-06, included in the release candidate for Product Lead review, Codex. Refines D024 action guidance.
- Problem — M2 could headline a model-favored plan while the next-step text advised holding. A manual scenario could also receive bounded-evaluation guidance despite violating entered search limits.
- Decision — For a valid paired comparison, make a breached historical or configured limit the primary conclusion. Keep modeled direction and paired results visible as evidence. Evaluate both cent-rounded plans against share limits using the optimizer's limit validation. Manual comparisons remain available at any split.
- Evidence — Regression and real Chrome checks cover individually in-range but jointly unsupported spends, a positive manual scenario outside entered limits, and a model-best candidate with an infeasible Baseline. See [M3 release validation](docs/acceptance.md#v129-m3-release-validation).
- Revisit if the Owner walkthrough finds merchants still interpret a numerical comparison as permission to reallocate.


## D026 — Freeze bounded v1.2.9 final UI polish

- Date/status/role: 2026-12-07 · Owner authorized continuation after walkthrough and five reported functional checks passed; Product Lead specification; implementation pending.
- Decision: implement only OA-129-001 through OA-129-007 in [final UI polish scope](docs/acceptance.md#frozen-final-ui-polish-scope-d026). Preserve exact-cent and lifecycle rules (D024), risk-first precedence (D025), current model, dependency pins and verified computations. No Undo, new features or v1.3 implementation. Main stays frozen.
- Evidence: Owner live synthetic walkthrough and reported pass results; no independent runtime rerun by Product Lead. M3 remains prior engineering evidence, not evidence for unimplemented polish.
- Revisit: final UI/engineering regression evidence, Product Lead review and explicit Owner final acceptance/merge authorization.

## D027 — Accept and freeze MVP v1.2.9
- Date/status/role: 2026-12-07 · Owner acceptance and release authorized; Product Lead approved.
- Decision: accept runtime at 01fb175da495ccf934fb29eb12b823aa97bae344, merge the reviewed release branch to main, consolidate current documentation, and sync/verify local main. Supersedes the v1.2 runtime freeze in D019; D024–D026 remain effective. No further feature work, v1.3 remains deferred.
- Evidence: Owner 5/5 functional checks and 7/7 visual checks, Codex final engineering report, Product Lead static review. Applied status emphasis and revenue direction/axis presentation accepted as non-blocking; no independent Product Lead test rerun.
- Revisit only for material defects or explicitly approved scope. Real merchant, causal and production validation remain outstanding.
