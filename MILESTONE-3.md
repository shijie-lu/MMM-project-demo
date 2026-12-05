# Milestone 3 — Channel Analysis

## Goal
Turn validated weekly data into a real, understandable MMM report. Preserve the existing Attribuly-inspired shell and onboarding. Budget planning remains deferred.

## Merchant workflow
- Channel Analysis shows an empty state without valid data, and a clear Run analysis button with the selected source, dates, channel names and readiness warnings when data exists.
- Fit only on explicit user action; use the tested PyMC-Marketing stack and four-chain configuration as default. Show honest status (running/completed/failed), elapsed time, retry action and plain-language errors. No fake progress or hidden automatic fitting on reruns.
- Keep fitted model and summaries in session state tied to a deterministic fingerprint of the validated dataset and model settings. Invalidate on source change; do not cache/share private uploaded data across sessions. Prevent stale results after failure or rerun.
- Present a concise merchant-first overview: observed revenue, modeled paid-media contribution, other modeled components, plus channel table with spend, modeled contribution, contribution share (explicit denominator), average modeled revenue per dollar spent and 90% posterior credible intervals. Clearly distinguish this ratio from platform ROAS, marginal response and experimentally measured incrementality.
- Display observed versus fitted weekly revenue (posterior mean and clearly defined 90% interval), and weekly decomposition or total contribution breakdown including baseline and optional control. Use supported library APIs and verify original USD units, signs, date alignment and accounting identity at draw level. Do not assign residuals to channels; if using posterior predictive observations rather than latent expected revenue, label the interval accordingly. Compute totals per posterior draw before summarizing, not by summing interval endpoints.
- Provide model quality section: divergences, max R-hat, min bulk ESS, model settings, in-sample fit limitations and data warnings. Suggested demo thresholds R-hat >1.01, ESS <400 or any divergence trigger caution; nonfinite/missing diagnostics must be shown as unavailable, never passed. Do not imply convergence proves causal validity. Flag poor diagnostics prominently; do not present actionable budget conclusions when fit is unreliable.
- Explain carryover and saturation in plain language; optionally display channel response curves only if supported and correctly scaled. Keep advanced details collapsed.
- Preserve model state needed for M4 scenarios, without implementing optimizer or budget recommendations now.

## Engineering requirements
- Separate fit, summary and visualization layers; preserve standalone spike compatibility. Optional promo must be genuinely optional, no fabricated control. Block all-zero/constant revenue before fit and test this case. Detect invalid/degenerate model outputs and handle errors gracefully. Document how historical controls, intercept, noise and adstock initial conditions are handled.
- Use same pinned environment unless tested compatibility demands change. Avoid persistent customer-data storage. Use stable public APIs or document any unavoidable version-specific access.
- Continue DESIGN.md styles; prioritize dense readable channel table and clean report hierarchy rather than adding decorative cards.
- Follow current AGENTS.md, including [Codex] prefix for commits and PR title.

## Acceptance
1. Synthetic onboarding -> explicit actual Bayesian fit -> populated Channel Analysis report on tested Mac; record elapsed time and diagnostics, browser screenshot and actual evidence.
2. Valid uploaded CSV with and without promo follows supported fit path; exercise at least one real non-sample fit, verify optional control path (real fit or clearly labeled test evidence).
3. Model outputs use original currency, match input weeks/channels, reconcile modeled components to expected outcome within numerical tolerance; tests verify draw-wise aggregation, intervals, contribution denominator and zero-spend handling.
4. All-zero/constant revenue rejected with helpful message; invalid data and model errors cannot display stale results; navigation does not cause refit; switching data clears results.
5. Report displays uncertainty, observed vs fitted, channel contribution, diagnostics, caveats; no hard-coded result numbers. Label synthetic data throughout. Explain in-sample fit is not causal or out-of-sample validation.
6. Existing tests and spike regression pass; add targeted tests and browser smoke for fit, result rendering, failure or invalidation. Clearly distinguish actual real-fit evidence from test doubles.
7. Update README, STATUS, and DESIGN if needed. Open feature-branch PR for review; do not merge.

## Non-goals
Production training infrastructure, experiment calibration, automated budget execution, causal guarantees, advanced model tuning, scenario optimization.
