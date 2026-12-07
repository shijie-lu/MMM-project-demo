# Consolidated acceptance — MVP v1.2

Accepted and frozen 2026-12-06, application baseline `98f424cefe8ab972f1914314d959598e82dff860`. Owner and Product Lead approved. Codex reported execution evidence; Product Lead reviewed code and screenshots, not independent test execution. See [STATUS](../STATUS.md) for current state.

## Delivered refinement scope

| ID | Final disposition |
| --- | --- |
| FT-001 | Observed totals, included spend ratio and channel spend split |
| FT-002 | Dynamic channels deferred |
| FT-003 | Weekly chart split closed; existing preview retained |
| FT-004 | Five-dimension heuristic readiness score and three states; blockers decide eligibility |
| FT-005 | Four analysis KPI cards; modeled paid-media revenue and iROAS intervals use per-draw aggregation |
| FT-006 | Channel spend, modeled contribution and iROAS table; detail expander |
| FT-007 | Merchant observed/fitted chart removed; engineering calculations retained |
| FT-008 | Separate readiness/sampling outcomes, visible warnings and collapsed diagnostics |
| FT-009 | One revenue breakdown; signed fallback prevents misleading proportions (D014) |
| FT-010 | Baseline/Proposed bars, numeric inputs, exact same-budget four-week comparison; no slider |
| FT-011 | Prominent paired modeled revenue change and interval against zero; material warnings visible |
| FT-012 | Concise deterministic conclusion, reason and next action; risk overrides unchanged |
| FT-013 | Consistent display formats, raw precision preserved; input exceptions resolved in D017–D018 |

| ID | Accepted outcome |
| --- | --- |
| OA-001 | One Model Quality block, separate statuses, actual diagnostic failure reason and planning gate |
| OA-002 | Block-first semantic grouping; signed revenue means and intervals in separate columns |
| OA-003 | PR #17: share displays/accepts one decimal; no extra share readout; reset retains original precision. Budget native field keeps cents with grouped readout (D017/D018). |
| OA-004 | Symmetric ±$100 and ±5 pp, exact stored state, clamped bounds and reset |
| OA-005 | Decision Insights conclusion, reason and next action; structured collapsed verification guidance |
| OA-006 | Neutral interval marks, directional regions, raw-position mean/endpoints/zero and labels |
| OA-007 | Existing synchronous spinner, actual elapsed time and variable-runtime explanation; no async |
| OA-008 | Plain-language model assumptions separate from read-only advanced settings |
| OA-009 | Specific Problem / How to fix, blockers first, unchecked dimensions Not assessed; no unrelated causal caveat in blocked view |

## Final share fix (PR #17)

One-decimal display and manual entry; display/no-op does not alter allocations, exact baseline reset and ±5 percentage-point steps from stored values. Budget retains native cents field and grouped readout. Seven targeted tests, 49 regression tests, pip check, four sequential Chrome workflows reported passed. Fresh Chrome on port 8512 verified `44.5` after restart. Prior four-decimal discrepancy did not reproduce; root cause unknown.

## Tests and functional parity

Pinned Python 3.12.6 on Apple M2. Baseline `pip check` and all 45 tests passed with zero skips. Branch `pip check` and all 49 tests passed with zero skips. Four added tests cover specific missing or failing diagnostics, sub-cent chart labels, precise clamped steps, and exact widget state on step and Reset. Existing chart geometry and quality-gate tests were adapted to the intended display changes while retaining the assertions on raw positions and gate behavior.

Validation, fitting, diagnostic functions, planning, decision rules, the generator and both requirement files are byte-identical to accepted v1.1 and integrated v1.2. The analysis report and app lifecycle are byte-identical to the merged Owner-polish base. Current and merged v1.2 report functions evaluated the same real synthetic fit. The planning views were traced with rendering stubbed, the evaluator shared, and the actual planning and decision functions called. All report fields, both allocations, range flags, posterior summaries and classifier output matched exactly for reset, all search, all social, 80% search, both plans extrapolating, zero budget and one-cent budget. The maximum historical replay difference was $1.36 × 10⁻¹².

## Sequential real Chrome workflows

Readiness, planning-only smoke, Decision Insights, and full smoke all passed in order. The planning flow tested ±$100 and ±5 percentage points independently, exact round trips and range clamping, including a one-cent budget and a manual 52.3456% share. It restored the initial $7,102.85 budget and original share. Previewing or blurring inputs left outputs unchanged. Model-bearing workflows were run one at a time. The 78-week sample in the full smoke completed in 6.77 s with 0 divergences, max R-hat 1.0050 and min bulk ESS 1,046.81.

The readiness suite also verified blockers before cautions, duplicate cautions in one dimension, sample download, preview, replacement and reset.

In a separate temporary Chrome harness, the first sampler call raised a test error and the retry used a real fit. The UI sanitized the error and exposed Retry. The harness omitted max R-hat from the completed report to verify the missing-diagnostic message and blocked downstream comparison. That omission was injected for testing and did not occur on the ordinary sample. The real retry also showed the native fitting text and elapsed time.

### Original Owner CSV 01–07

Main advanced to `5c0c0f4a7f13d959d4dd52b508cf2a656e4db38a` with the original synthetic files during this work. The branch incorporates the archive, and a separate sequential Chrome run exercised all seven unchanged files. All 49 tests and `pip check` passed again after incorporating the archive.

| Original CSV | Observed result |
| --- | --- |
| 01 · Ready, 78 weeks | Fit completed in 6.75 s. 0 divergences, max R-hat 1.0050, min bulk ESS 1,046.81. Planning available. |
| 02 · Cautions, 60 weeks | Fit completed in 41.99 s. 101 divergences, max R-hat 1.0089, min bulk ESS 511.54. [Planning blocked by divergences](screenshots/mvp-v1.2-owner-polish/20-original-02-divergences.png). |
| 03 · No promo, 56 weeks | Fit completed in 8.36 s. 0 divergences, max R-hat 1.0163, min bulk ESS 488.76. [Planning blocked by R-hat](screenshots/mvp-v1.2-owner-polish/21-original-03-rhat.png). |
| 04 · Negative promotion effect | Fit completed in 7.07 s. 0 divergences, max R-hat 1.0028, min bulk ESS 874.75. The signed table displayed a bold negative promotion mean and planning was available. |
| 05 · Short history | [40 distinct dated weeks](screenshots/mvp-v1.2-owner-polish/22-original-05-short-history.png). Modeling blocked. |
| 06 · Missing column | Missing `social_spend`. Modeling blocked. |
| 07 · Duplicate week | [Duplicate weekly record](screenshots/mvp-v1.2-owner-polish/23-original-07-duplicate.png). Modeling blocked. |

## Desktop screenshots

- Data · [Source selection](screenshots/mvp-v1.2-owner-polish/01-source-selection.png), [Ready](screenshots/mvp-v1.2-owner-polish/02-data-ready.png), [Cautions](screenshots/mvp-v1.2-owner-polish/03-data-cautions.png), [Missing social spend](screenshots/mvp-v1.2-owner-polish/04-missing-social-spend.png), [Under 52 weeks](screenshots/mvp-v1.2-owner-polish/05-under-52-weeks.png)
- Channel Analysis · [Summary](screenshots/mvp-v1.2-owner-polish/06-channel-analysis.png), [Sampling caution](screenshots/mvp-v1.2-owner-polish/07-sampling-caution.png), [Signed breakdown](screenshots/mvp-v1.2-owner-polish/08-signed-breakdown.png), [Expanded assumptions and settings](screenshots/mvp-v1.2-owner-polish/09-expanded-assumptions.png), [Injected failure](screenshots/mvp-v1.2-owner-polish/10-fit-failure.png), [Injected missing diagnostic](screenshots/mvp-v1.2-owner-polish/11-missing-diagnostic.png), [Real retry fitting indicator](screenshots/mvp-v1.2-owner-polish/12-fitting.png)
- Budget Planning · [Crossing zero](screenshots/mvp-v1.2-owner-polish/13-cross-zero.png), [Baseline favored](screenshots/mvp-v1.2-owner-polish/14-baseline-favored.png), [Proposed favored and guidance](screenshots/mvp-v1.2-owner-polish/15-expanded-guidance.png), [Zero budget](screenshots/mvp-v1.2-owner-polish/16-zero-budget.png), [One-cent roundoff](screenshots/mvp-v1.2-owner-polish/17-cent-rounding.png), [Input bounds](screenshots/mvp-v1.2-owner-polish/18-input-bounds.png), [Planning blocked](screenshots/mvp-v1.2-owner-polish/19-planning-blocked.png)


## Scenario evidence and demo

Start via [README](../README.md). Load labeled 78-week synthetic example, review observed totals/readiness, explicitly fit Channel Analysis, inspect uncertainty and sampling quality, then compare same-budget plans. Historical synthetic fit at $7,102.85 four-week budget:

| Search share | Mean change | Central 90% interval | Interpretation |
| --- | ---: | --- | --- |
| 80% | +$628.93 | $382.61 to $874.91 | Proposed favored by model |
| 100% | −$522.09 | −$1,049.90 to $4.80 | Inconclusive; extrapolation warning |
| Reset | $0.00 | $0.00 to $0.00 | Matching allocations |

Use actual live values; historical fit metrics can vary. Upload original CSV 06 for missing-column recovery; CSV 03 for sampling-gate illustration only if actual diagnostics fail. No causal or guaranteed commercial benefit. Reproduction commands are centralized in [README](../README.md).

## Historical evidence index

| Stage | Reported tests | Immutable record |
| --- | ---: | --- |
| M1–M4 | 3 / 12 / 19 / 23 | [Milestone measurements and AC1–AC10](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md) |
| v1.1 | 32 | [Integration](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/mvp-v1.1-acceptance.md) |
| v1.2 WP-01/02/03 | 36 / 41 / 45 | [Data](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/wp-01-acceptance.md), [Analysis](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/wp-02-acceptance.md), [Planning](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/wp-03-acceptance.md) |
| v1.2 integration | 45 | [PR #13 evidence](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/mvp-v1.2-acceptance.md) |
| Owner polish | 49 | [PR #16 evidence](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/mvp-v1.2-owner-polish-acceptance.md) |
| Final share fix | 49 | [PR #17](https://github.com/shijie-lu/MMM-project-demo/pull/17) |

Original requirements and full criteria: [FT](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/mvp-v1.2-fine-tuning.md), [OA](https://github.com/shijie-lu/MMM-project-demo/blob/8e09b4e5ee2774943473aa495694e306b91d4f7e/docs/mvp-v1.2-owner-polish.md). All screenshots remain in the repository. Earlier equivalent fixtures and historical commands remain in the original records; they are not substitutes for the seven original CSV checks above.

## Limits

Synthetic desktop verification only. Merchant usability, real-data prediction, causal lift, realized profit, concurrent production and other environments remain unverified. No new runtime tests were executed for documentation consolidation.

## v1.2.9 M1 engineering acceptance

**Ready for Product Lead review.** D022 authorized M1 on `feature/v1.2.9`. The isolated checkout started clean at `3557ff0`. Every tracked non-Markdown path matched the accepted application at `98f424c` before implementation. The original checkout had an untracked `.agents/` directory and was left intact.

| Check | Observed evidence |
| --- | --- |
| Accepted baseline | All 49 baseline regression tests passed with zero skips. Pinned environment `pip check` passed. |
| AC01–AC02 search | Independent exhaustive grid search agreed on interior and constrained-boundary optima. Coverage includes ties, contradictory limits, rounding, fractional historical cent bounds, a single feasible cent allocation, absent/zero budgets and infeasible budgets. |
| AC03 manual and paired response | Seven manual same-fit comparisons matched accepted v1.2 exactly, including reset, all Search, all Social, 80% Search, extrapolation, zero budget and one cent. Independent paired summaries passed. Historical replay maximum absolute difference was $1.36e-12. |
| AC04–AC05 channel response and adstock | Against an independent logistic calculation on a real synthetic fit, the largest curve summary difference was $3.64e-12 and the largest marginal iROAS summary difference was 3.46e-12. Tests cover carryover at zero spend, the forward $1 boundary, normalized lag intervals and failed replay/diagnostics. |
| AC06 support and risk gates | Synthetic cases covered hull edges, vertices, points immediately around the tolerance, individually in-range but jointly unsupported allocations, and degenerate support. Missing or failed diagnostics, failed replay, nonfinite calculations, an infeasible baseline, unchanged allocation or a paired interval touching/crossing zero suppress action. The current manual warning tests passed. |
| AC08 M1 regression | All 61 tests passed with zero skips, including the original 49 and 12 M1 tests. The existing model, validator, report, UI and dependency pins are unchanged. |
| AC10 M1 performance | Ten warm runs on Apple M2, Python 3.12.6, PyMC-Marketing 1.5.0 and Streamlit 1.68.0. Final median 0.336 s, max 0.337 s, below the 2 s and 5 s targets. Cold verification took 0.012 s. The fit call took 8.64 s with the compiler cache populated and 35.97 s in the first run with a fresh cache. |

Warm times in seconds, in order, were 0.3367, 0.3365, 0.3375, 0.3368, 0.3343, 0.3370, 0.3355, 0.3295, 0.3352 and 0.3346. The first ten-run benchmark also passed (median 0.334 s, max 0.335 s). Run `python -m tools.benchmark_v129` in the pinned environment for a fresh measurement and `python -m unittest discover -s tests -v` for the independent and regression checks.

The built-in **synthetic** fit had 0 divergences, max R-hat 1.0050 and min bulk ESS 1,046.81 in the final run. At a $7,102.85 total, the baseline allocated $3,160.95 to Search and $3,941.90 to Social. Across 803 feasible allocations, the model-best allocated $4,822.84 and $2,280.01. Both were inside the joint hull. The paired modeled change was +$841.23 with a central 90% interval of $667.77 to $1,016.20. The fresh-cache run produced a different posterior fit and selected $4,829.94 Search. This observed variation across fits does not affect the search's deterministic selection on a fixed posterior.

The engineering choices and limits are described in [D023](../DECISIONS.md#d023--search-the-exact-cent-grid-and-screen-both-plans-for-joint-support) and the [calculation reference](technical-reference.md#v129-m1-calculation-layer). The search covers the specified discrete points. The hull does not measure local evidence density or establish causal effects. Identical amounts count as no allocation change. The approved scope gives no separate minimum dollar or percentage threshold.

At M1 handoff, UI and state behavior, sequential Chrome and release verification remained pending. The M2 report below records the integration evidence. Owner acceptance remains a separate gate.

## v1.2.9 M2 engineering acceptance

**Ready for Product Lead review.** M1 was approved at `fee6fb5`. M2 integrates the six approved features in Data, Channel Analysis and Budget Planning on `feature/v1.2.9`. The model, data validator, dependency pins and four-week planning contract retain the accepted behavior.

| Check | Observed evidence |
| --- | --- |
| Pinned regression suite | 68 passed, zero skips. This includes all 61 M1 behaviors and seven new integration tests. `pip check` and `git diff --check` passed. |
| Channel response, adstock and settings | A real built-in synthetic fit showed Search marginal iROAS of 1.55x (central 90% interval 1.46x to 1.64x) at $3,160.95. Switching to Social updated the curve and lag weights and showed its $3,941.90 reference. Charts expose accessible labels and the settings expander has no editable controls. |
| Search and exact cents | The final built-in synthetic fit took 9.08 s. The default search reviewed 803 allocations. It selected $4,822.84 Search and $2,280.01 Social at $7,102.85 total, with a paired modeled change of +$841.23 (central 90% interval $667.77 to $1,016.20). A 55.13% Search cap produced $3,915.80 and $3,187.05. Proposed retained these exact cents with a displayed share of 55.1%, including after navigation and a no-op focus/blur. |
| Provenance and invalidation | Manual share edit returned Proposed to a manual comparison with the saved candidate still visible. Budget and constraint edits invalidated the candidate. Tests also exercised reset, replacing the source, replacing the fit with the same data fingerprint, infeasible limits and a zero budget. Browser navigation and budget edits reused a single fit within each source. |
| Decision gates | A 60% Search minimum made the baseline infeasible and withheld action advice even with a positive interval. A 20% manual Search share passed each channel's spend range and failed joint support, so action remained on hold. An 80% manual Search share stayed supported and showed bounded-evaluation guidance. In the Decision Insights Chrome flow, the replacement fit had 86 divergences, max R-hat 1.1591 and min bulk ESS 17.24, and planning was blocked. The Channel Analysis test also verifies suppression of the new response views for failed diagnostics. |
| Browser regressions | Readiness, planning-only smoke, Decision Insights and full smoke ran sequentially in Chrome 158.0.8127.108 on Apple M2. They covered valid and invalid data, warning states, exact manual steps and reset, paired intervals and the signed promotion display. |

### Desktop Chrome evidence

- [Search marginal iROAS, saturation and extrapolation](screenshots/v1.2.9-m2/01-search-response.png)
- [Social adstock lag weights](screenshots/v1.2.9-m2/02-social-adstock.png)
- [Read-only Model Settings & Assumptions](screenshots/v1.2.9-m2/03-model-settings.png)
- [Supported model-best candidate](screenshots/v1.2.9-m2/04-supported-candidate.png)
- [Decision Insights and verification guidance](screenshots/v1.2.9-m2/05-decision-insights.png)
- [Action withheld when Baseline violates constraints](screenshots/v1.2.9-m2/06-baseline-outside-constraints.png)
- [Proposed displays exact applied cents](screenshots/v1.2.9-m2/07-proposed-exact-cents.png)

Run `python -m unittest discover -s tests -v` in the pinned app environment and `python tools/browser_v129_m2.py` in the Playwright environment with the app running. See [README](../README.md) for the four browser regression commands. The [M1 calculation reference](technical-reference.md#v129-m1-calculation-layer) records the grid and hull tolerance. [D024](../DECISIONS.md#d024--keep-the-applied-allocation-with-the-fit-and-store-its-cents-separately) records the state and precision decisions.

All M2 evidence uses synthetic inputs and desktop Chrome. Fit diagnostics and posterior outputs can vary between runs. Joint support is a coarse historical screen. Real merchant utility, causal lift, production behavior and release verification with the seven archived Owner CSV cases remain outside this M2 acceptance.

## v1.2.9 M3 release validation

**Release candidate for Product Lead review and Owner Acceptance.** M3 began from clean branch head `29be80f`, which recorded review of M2 at `412d78e`. The model, validator, dependency pins and historical analysis report matched accepted v1.2. The seven archived synthetic CSVs matched the Git archive byte for byte.

M3 fixed two acceptance defects in [D025](../DECISIONS.md#d025--give-the-hold-decision-precedence-over-modeled-direction). Decision Insights now leads with **Reallocation on hold** and explains the applicable risk before showing modeled direction. Manual scenarios still show valid numerical comparisons outside search limits, while action guidance requires both actual allocations to meet those limits.

### AC01–AC10 acceptance matrix

| AC | Engineering result | Evidence |
| --- | --- | --- |
| AC01 | Pass | Exact-cent totals and rounded share and weekly spend bounds verified. The suite covers zero or invalid budget, contradictory limits, no feasible allocation, fractional historical bounds and single-cent boundaries. Chrome applied $3,915.80 Search + $3,187.05 Social = $7,102.85 under a 55.13% cap, while the share displayed 55.1%. |
| AC02 | Pass | An independent exhaustive reference checked the interior, boundary and tie cases in the suite and all 803 feasible candidates on one real synthetic fit. It matched the winning cents and objective exactly on the real fit, within the $1e-6 absolute and 1e-9 relative objective tolerances. |
| AC03 | Pass | The same-draw independent calculation agreed with paired means and interval endpoints. Identical plans returned exact zeros. Seven manual scenarios gave exact parity with accepted v1.2 on the same fit. The historical replay difference was $1.36e-12. |
| AC04 | Pass | Independent real-fit and fixture checks reconciled four-week USD curve and forward-$1 summaries, including zero-new-spend carryover and the historical support boundary. The largest real-fit differences were $3.64e-12 for the curve and 3.46e-12 for marginal iROAS. Failed or missing diagnostics and replay failures suppressed new response outputs and planning. |
| AC05 | Pass | Independently normalized posterior alpha powers agreed exactly at lags 0–3 on the same fit. Means summed to one within 1e-9, interval endpoints stayed in [0,1], and Chrome showed the lag labels and intervals. |
| AC06 | Pass | Invalid, infeasible, out-of-range, joint-unsupported, unknown, nonfinite, and zero-touching/crossing cases withheld action guidance. In real Chrome, 20% Search was in each channel range but outside joint support, and a 55.2% manual split under the 55.13% cap held action despite a positive interval. A 60% Search minimum made Baseline ineligible and withheld action on the model-best candidate. |
| AC07 | Pass | Chrome and screenshot review verified exact allocations, paired uncertainty, limits, risk-first wording, bounded verification guidance and one read-only settings expander with configuration first. Material warnings were visible on the page. |
| AC08 | Pass | 70 tests passed with zero skips, including the 49 v1.2 regression behaviors. Pip check, five sequential Chrome workflows and all seven original CSV cases passed. Selector adjustments preserved chart, state and interval assertions. |
| AC09 | Pass | Chrome verified one-decimal no-op focus/blur, applied cents, manual override, budget and constraint invalidation, reset, navigation without refit and replacement by an invalid source. AppTest covered replacing a fit with the same fingerprint and resetting inputs, bounds edits while a candidate was applied, and invalid/zero budgets. |
| AC10 | Engineering pass. Owner walkthrough pending. | The three pages remained usable in the desktop engineering walkthrough. The ten warm searches met both timing targets on Apple M2. The Owner walkthrough below remains the discoverability and comprehension gate. |

### Reproduction and review

Run `python -m unittest discover -s tests -v`, `python -m pip check`, and `python -m tools.benchmark_v129` in the pinned app environment. Run the Chrome and archived CSV commands in [README](../README.md) sequentially with the app running. The browser version was Chrome 158.0.8127.108. The Streamlit agent API returned ready, and the server logs showed no new application error, chart override or deprecation.

In the merchant workflow review, the Data page made upload recovery visible, Channel Analysis distinguished the historical summary from the local $1 estimate, and Budget Planning kept manual and model-best plans distinguishable through edits. Screenshot review found the hold explanation needed to name the risk before the modeled direction. The final Decision Insights does so. No further material defect was found in the tested desktop path.

### Owner walkthrough

1. In Data, load the synthetic example and review readiness. In Channel Analysis, run the fit and compare Search and Social response, the local $1 estimate, adstock, and read-only settings.
2. In Budget Planning, find the default candidate and read the exact split, interval and verification guidance. Set Search maximum to 55.13%, search again, and apply the result.
3. Check that Proposed retains $3,915.80 for Search with 55.1% displayed. Enter 55.2% manually and confirm that you can still compare the plan while the hold takes precedence. Reset the baseline, then replace the data source and confirm the prior result is gone.

Evidence is synthetic and desktop-only. The convex hull can include sparse combinations. Posterior fits and their recommendations can vary. This validation does not establish causal lift, realized profit, production behavior or discoverability with real merchants. The standalone type checker remained unavailable and was not a release gate.

### Warm optimization benchmark

On Apple M2 with Python 3.12.6, PyMC-Marketing 1.5.0 and Streamlit 1.68.0, the final warm median was **0.312 s** and the maximum **0.334 s**, below the 2 s and 5 s targets. The ten runs in seconds were 0.3189, 0.3343, 0.3173, 0.3092, 0.3098, 0.3103, 0.3131, 0.3206, 0.3113 and 0.3095. The fit took 8.367 s with a populated compiler cache. Historical replay and hull preparation took 0.0117 s. Each search checked 803 feasible allocations at $7,102.85, selecting $4,822.84 Search and $2,280.01 Social.

### Original archived CSVs

Each file was uploaded in its original form. Passing fits exercised channel response, adstock, optimization and exact apply. Sampling failures left search disabled. Input blockers stopped before fitting.

| Original synthetic CSV | Integrated outcome |
| --- | --- |
| 01 · Ready, 78 weeks | Fit passed. 0 divergences, max R-hat 1.0050, min bulk ESS 1,046.81. Candidate applied. Mean modeled change $841.23, central 90% interval $667.77 to $1,016.20. |
| 02 · Cautions, 60 weeks | Ready with Cautions. 101 divergences, max R-hat 1.0089, min bulk ESS 511.54. Planning and search blocked. |
| 03 · No promo, 56 weeks | Ready with Cautions. 0 divergences, max R-hat 1.0163, min bulk ESS 488.76. Planning and search blocked. |
| 04 · Negative promotion effect | Fit passed. 0 divergences, max R-hat 1.0028, min bulk ESS 874.75. The signed promotion table rendered. Candidate applied. Mean modeled change $831.70, central 90% interval $654.18 to $1,008.94. |
| 05 · Short history | 40 distinct dated weeks. Modeling and search blocked. |
| 06 · Missing column | Missing `social_spend`. Modeling and search blocked. |
| 07 · Duplicate week | Duplicate dated week. Modeling and search blocked. |

### Release candidate screenshots

- [Data readiness blocker on original CSV 05](screenshots/v1.2.9-m3/owner-05-blocked-data.png)
- [Saturation and marginal iROAS](screenshots/v1.2.9-m3/search-response.png) and [adstock exposure weights](screenshots/v1.2.9-m3/social-adstock.png)
- [Supported model-best candidate](screenshots/v1.2.9-m3/supported-candidate.png) and [exact applied cents](screenshots/v1.2.9-m3/proposed-exact-cents.png)
- [Manual comparison outside share limits](screenshots/v1.2.9-m3/manual-share-limit-hold.png) and [joint support overrides the comparison](screenshots/v1.2.9-m3/joint-support-hold.png)
- [Sampling blocked Budget Planning on original CSV 02](screenshots/v1.2.9-m3/owner-02-planning-blocked.png) and [signed promotion summary on original CSV 04](screenshots/v1.2.9-m3/owner-04-signed-breakdown.png)


## v1.2.9 Owner walkthrough and final UI polish

Owner completed the synthetic desktop walkthrough and reported five functional checks passed on 2026-12-07. These are Owner-reported observations, not a new independent Product Lead runtime test. Final UI acceptance remains pending.

| Check | Owner result |
| --- | --- |
| Budget constraints | Pass; $7,102.85 budget, Search max 55%; reported mean change +$585.79. |
| Candidate invalidation | Pass; changed budget to $8,000, stale applied candidate cleared, default split restored and constraints retained. |
| Manual scenario | Pass; reoptimized/applied then edited Search to 50%, saved candidate retained and applied state cleared. |
| Risk guardrails | Pass; manual Search 80% under 55% cap, comparison retained and hold takes precedence. |
| Reset | Pass; default budget/split, cleared candidate, zero change; constraints retained by existing reset semantics. |

### Frozen final UI polish scope (D026)

| ID | Priority | Acceptance requirements |
| --- | --- | --- |
| OA-129-001 | P1 | Show actual posterior mean modeled paid-media baseline and proposed revenue and their central 90% intervals in primary scenario comparison, alongside paired lift and its interval. Same budget and four-week horizon clear; distinguish scenario lift from optimized candidate lift; no duplicate headline/plot labels where redundant. Keep zero reference and legible interval visualization; label modeled revenue, not total sales. |
| OA-129-002 | P2 | Negative modeled contribution amounts in signed revenue breakdown visually red, with explicit minus sign and accessible contrast; no causal interpretation. Preserve signed fallback and values/intervals. |
| OA-129-003 | P1 | One Revenue Contribution Analysis section: overall revenue breakdown followed by paid-media channel contribution; merge duplicate channel tables into one with ad spend, modeled revenue and interval, historical modeled iROAS and interval, paid-media share and interval. Keep distinct denominators, signed fallback, baseline caveat and uncertainty semantics. Avoid duplicate channel chart if table suffices. |
| OA-129-004 | P2 | Remove redundant Current budget readout, retain native input and existing step controls; no precision/state changes. |
| OA-129-005 | P1 | Group Allocation Constraints and Find Best Allocation in Budget Optimization. Constraints may be collapsed by default but discoverable and active limits visible. Before apply, show concise candidate exact amounts/shares, lift/interval, applicable risk and Apply; after apply, compact applied status rather than duplicate candidate result. Manual edit restores candidate display/reapply; invalidation unchanged. Scenario Comparison shows shared total once, baseline/proposed allocations and existing manual control. Technical search count/rounding explanation accessible without repetition. No Undo. |
| OA-129-006 | P2 | Move prior-three-week carryover explanation to assumptions accessible from planning and replay maximum difference to technical details; keep replay verification and material risk warnings intact. |
| OA-129-007 | P2 | Minor Decision Insights status icon and layout polish; accessible textual status retained, positive icon denotes model direction only. Preserve all existing decision wording semantics, hold-first precedence and verification guidance; major redesign deferred V13-006. |

Use existing components and verified posterior summaries; no new dependency, model, calculation, diagnostic gate, optimizer objective, risk rule, data contract or new feature. Preserve exact applied cents, native input precision, lifecycle/reset, uncertainty and material warnings. Do not implement v1.3 candidates. If native UI cannot meet a presentation criterion safely, report the limitation for review rather than weakening correctness. No changes to main or merge.

Re-run all 70 existing regression behaviors (add targeted UI/state tests as needed), pip check, five sequential Chrome workflows, seven original synthetic CSVs and warm search benchmark. Compare same-fit pre/post numerical outputs including candidate cents, scenario means/intervals and signed breakdown; verify default, constrained, applied/manual/reapply, invalidated, reset, unsupported, diagnostic-blocked and negative-promotion states. Capture fresh screenshots of the revised sections at desktop size, check labels/contrast/overflow and report actual commands, counts, diagnostics, timings, limitations and changed files. Product Lead static review and final Owner visual acceptance remain separate; no release or merge before explicit Owner approval.

### Final UI polish verification

Implemented on `feature/v1.2.9` from `cd53928` on 2026-12-07. The Owner's five functional walkthrough checks were already complete. Product Lead review and final Owner visual acceptance remain pending.

| ID | Implementation and verification |
| --- | --- |
| OA-129-001 | The primary scenario result shows the actual posterior means and central 90% intervals for Baseline, Proposed and their paired change at the shared four-week budget. The plot retains the unrounded positions, zero reference and hover details. The mean and interval amounts appear once above the plot. Candidate change is separately labeled Candidate minus Baseline. |
| OA-129-002 | The signed fallback remains a table. Negative means and interval endpoints retain an explicit minus sign and use scoped dark red. Chrome checked the computed color on the negative promotion mean. The dark red has 7.53:1 contrast against white. |
| OA-129-003 | Revenue Contribution Analysis presents the overall breakdown first, then one paid-media table with spend, modeled revenue, historical modeled iROAS, paid-media share and their applicable intervals. Captions distinguish denominators and preserve the baseline caveat. |
| OA-129-004 | The native budget field is the single shared total. The redundant Current budget readout is gone. Chrome verified cents, share precision, no-op blur, step sizes and clamping. |
| OA-129-005 | Budget Optimization groups Allocation Constraints, the visible active limits and Find Best Allocation. Before apply it shows exact channel amounts, rounded shares, paired change and relevant risks. After apply only a compact status is shown. A manual edit recovers the candidate and Apply action, and budget/constraint changes clear stale candidates. Search details retain the search count and rounding explanation. |
| OA-129-006 | Planning assumptions contains the prior-three-week carryover explanation. Technical details contains the verified historical replay difference. Scenario warnings remain visible in the main flow. |
| OA-129-007 | Decision Insights has a text-labeled status icon. The positive direction uses an upward trend icon. Chrome verified that unsupported and out-of-limit scenarios still lead with Reallocation on hold, ahead of the modeled comparison. Verification Guidance is unchanged. |

#### Regression and parity

- `python -m unittest discover -s tests -v` passed all 70 tests. `python -m pip check` and `git diff --check` passed.
- Five sequential real Chrome checks used the README commands for readiness, planning-only smoke, Decision Insights, full smoke and integrated v1.2.9 behavior. The updated assertions cover single-table placement, raw interval geometry, primary plan means and intervals, exact apply, compact applied status, manual override and reapply, hidden technical details, invalidation, reset and risk-first guidance.
- A same-fit AppTest comparison loaded both renderers and reused one real synthetic fit. Exact outputs matched for nine stages covering the default, both searches, exact apply, manual override, reapply, budget invalidation, reset and joint-support hold. Baseline, Proposed and paired per-channel and combined posterior summaries matched across stages. At a 55.13% Search cap, the exact result remained $3,915.80 Search and $3,187.05 Social, with 55.1% displayed. A second same-fit comparison found exact signed-breakdown values and interval parity for the negative promotion case.
- A Git comparison confirmed identical model, validation, planning arithmetic, posterior optimizer, decision classifier and dependency files. Application changes are in `budget_view.py` and `channel_view.py`; test and browser changes reflect the approved presentation.

#### Original CSVs and performance

The seven original synthetic files were exercised sequentially with `python tools/browser_owner_csv.py`. The CSV blobs matched the original archive. Cases 01 and 04 supported candidate application. Case 04 retained the signed promotion mean of −$20,151.79 and interval −$21,300.33 to −$18,982.14. Cases 02 and 03 blocked planning and search. Cases 05, 06 and 07 blocked at input validation for short history, a missing spend column and a duplicate week respectively.

| CSV | Fit | Divergences | Max R-hat | Min bulk ESS |
| --- | --- | --- | --- | --- |
| 01 | 6.81 s | 0 | 1.0050 | 1,046.81 |
| 02 | 41.11 s | 101 | 1.0089 | 511.54 |
| 03 | 8.38 s | 0 | 1.0163 | 488.76 |
| 04 | 6.92 s | 0 | 1.0028 | 874.75 |

`python -m tools.benchmark_v129` on Apple M2, Python 3.12.6, PyMC-Marketing 1.5.0 and Streamlit 1.68.0 gave a ten-run warm median of **0.335 s** and maximum of **0.342 s**, below the 2 s and 5 s targets. The fit took 8.84 s and cold verification 0.0124 s. The 803-candidate search returned $4,822.84 Search and $2,280.01 Social with a paired change of $841.23 and central 90% interval of $667.77 to $1,016.20. Replay error remained $1.36e-12.

#### Desktop screenshots

- [Revenue Contribution Analysis](screenshots/v1.2.9-final-polish/revenue-contribution.png) and [signed negative promotion](screenshots/v1.2.9-final-polish/signed-promotion.png)
- [Budget Optimization before apply](screenshots/v1.2.9-final-polish/optimization.png) and [compact applied state](screenshots/v1.2.9-final-polish/applied-status.png)
- [Scenario means, paired interval and zero reference](screenshots/v1.2.9-final-polish/scenario-result.png) and [exact Proposed cents](screenshots/v1.2.9-final-polish/proposed-cents.png)
- [Decision Insights hold state](screenshots/v1.2.9-final-polish/decision-hold.png) and [full positive model comparison](screenshots/v1.2.9-final-polish/positive-comparison.png)

Visual review at 1440 px checked readable labels, explicit signs, textual status and card/table overflow. Evidence uses synthetic data in Chrome 158.0.8127.108. Narrow-screen layout, real merchant usability, causal lift and production operation were outside this polish check.

## Final Owner acceptance and release

2026-12-07: Owner completed all five functional checks and all seven D026 visual checks (OA-129-001–007), through direct feedback and screenshots. Technical Details showed historical replay maximum difference 1.36e-12 USD; positive and hold Decision Insights states verified visually. Applied status emphasis and revenue lift sign/color and chart-axis presentation accepted as minor non-blocking UX observations. Product Lead approved the reviewed runtime 01fb175; Owner authorized release (D027). No new runtime changes after final review. Local main sync and launch verification follow merge. Evidence remains synthetic desktop, not merchant or causal validation.
