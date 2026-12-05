# Milestone 4 — Budget Planning and MVP completion

## Dependency and execution order
Prepared by ChatGPT while Milestone 3 is still in progress locally. Do not begin until M3 has passed review and merged. Preserve the real fitted model, M3 tests, and existing Attribuly-inspired design. Read current AGENTS.md and STATUS.md first. This document does not authorize changes to the active M3 worktree.

## Product objective
Help a merchant compare two feasible future paid-media allocations at the same total budget. Prioritize transparent what-if simulation over an optimizer. Never represent a model scenario as an experiment, guaranteed sales lift, or actionable recommendation when model quality is inadequate.

## Merchant journey
1. Budget Planning shows an informative empty state until a valid fit for the active data fingerprint exists. Navigate to Channel Analysis to run it.
2. Show source, fit date/settings, model quality, data warnings, and an explicit four-week planning horizon starting after the final observed week. Explain this is four weeks, not a calendar month.
3. Default total budget = four times mean combined weekly spend over the final four observed weeks. Baseline split = each channel's share of that same recent four-week spend; if recent combined spend is zero, require user input or use a visibly disclosed fallback based on the full observed period. On changing total budget, both scenarios use that budget. Baseline is a comparison plan, not a forecast of actual future spending.
4. Allow finite nonnegative total budget and search/social share, summing exactly to 100%; derive complementary allocation and reconcile dollars/cents. Uniform weekly spend across four weeks. Reset to baseline. Keep draft inputs separate from computed results; mark results stale or clear them when inputs change. Run comparison explicitly or recompute immediately if cheap, never retrain.
5. Compare baseline and proposed allocations: channel spend, modeled media-attributed revenue for each channel and combined, paired difference and 90% posterior credible interval. Provide probability of positive modeled difference only if computed from paired draws and explicitly labeled conditional on assumptions. Show dollar and percent change with explicit denominator and handle zero denominator.
6. Show spend range warnings by channel when any proposed weekly amount is outside observed min/max, with conservative explanation. Historical correlation/low variation warnings remain visible. Poor or unavailable convergence/diagnostic checks prevent budget recommendation; allow exploratory results only behind explicit caution or block comparison entirely if outputs invalid.
7. Provide concise plain-language interpretation. If difference interval spans zero, say direction is uncertain; no "winner", automatic recommendation, guaranteed incremental ROAS or "optimal" label. If two allocations match, paired difference must be exactly zero within tolerance. No automatic changes to ad platforms.
8. Keep existing design system, dense report table, chart/interval visualization and clear hierarchy. Include assumptions in an expander and a concise summary of the scenario (copyable or downloadable if cheap). Synthetic label on all relevant screens.

## Model implementation contract
- Reuse M3 posterior draws and fitted scaling, never refit on allocation edits. Use version-compatible library APIs where feasible, or documented deterministic transformation of posterior draws with tests against fitted historical contributions.
- Preserve last observed spend history and the trained adstock transformation, normalization, lag convention and saturation ordering. Apply future spending continuously from the training boundary, not zero-initialized. Apply identical history and posterior sample IDs to both plans.
- Use original USD units. Compute expected media contribution over four weeks per draw and paired delta per draw, then summarize. Exclude observation noise from media-contribution intervals and label interval as conditional parameter uncertainty, not full predictive risk.
- Scope the primary output to modeled paid-media-attributed revenue, not total store revenue, unless a correctly implemented and explicitly disclosed baseline/control projection is available. Any additional baseline/promo assumptions must be the same for both plans. Do not silently forecast promotion, trend or seasonality.
- Explicitly state that carryover beyond week four is not included; differences are horizon-dependent. Do not use historical average ROI as a marginal forecast. No need to implement a global optimizer or response curve if time limited.
- Reject nonfinite/invalid budget, invalid model state, numerical overflow, missing/mismatched draws, failed calculation. Bound UI values to a documented reasonable range for demo performance; do not silently truncate. Clear stale results after dataset/model change. Never persist uploaded records or fitted private data in shared caches.

## Acceptance criteria
AC-M4-1. Real end-to-end sample workflow from fresh session: load synthetic data, run actual M3 fit, open Budget Planning, compare two non-identical allocations with equal total budget, view credible interval and warnings. Record actual runtime and screenshots.
AC-M4-2. Tests for budget conservation (including rounding, zero budget, invalid inputs and 0/100% split), baseline fallback, identical scenario paired delta, zero denominator, out-of-range warnings, invalidation and quality gating.
AC-M4-3. Tests verify horizon and date alignment, carryover from historical spend, channel order and original dollar scales; compare historical transformation against M3 contribution results on real fitted sample, document numerical tolerance and evidence. Verify posterior draw pairing and sum-before-quantile. Test an extreme spend case and a changed allocation; no fabricated fitted outputs.
AC-M4-4. No refitting on navigation or scenario edits. Stale results never displayed after data/model change. Handle missing fit and calculation failures in UI.
AC-M4-5. Credible intervals and interpretation distinguish modeled media contribution from observed revenue, true causal incrementality, marginal ROAS and profit. Quality warning is prominent and no unsupported optimization recommendation.
AC-M4-6. Run prior tests, pip check, browser smoke and end-to-end demo; record actual outcomes and limitations. Review all PRD AC1–AC10 individually as passed, partial, or blocked with evidence. Update README and STATUS; open [Codex] PR for review, do not merge.

## Scope decisions
Four-week fixed horizon, two channels, equal budget comparison, constant weekly spending and model-conditional media contribution only. These are reversible prototype choices, not validated merchant requirements. No automatic optimization, experimentation, live integrations, production deployment, or profit/LTV forecast. 
