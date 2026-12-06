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
