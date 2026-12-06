# MVP v1.2 Owner polish acceptance

**Status:** Historical PR #16 evidence; Product Lead approved and merged. PR #17 subsequently resolved the share-only OA-003 issue; one-decimal share is now accepted, budget fallback remains. Owner accepted v1.2. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.2-owner-polish-acceptance.md).


Engineering verification on 2026-12-06 from `568625a14360d5558e4d82f4bfadf501fcdf6821`. The bounded [Owner scope](mvp-v1.2-owner-polish.md) follows merged v1.2 engineering acceptance. At the time of this run, Product Lead review and Owner re-acceptance were pending.

## Approved items

| Item | Engineering result |
| --- | --- |
| OA-001 | One Model quality block distinguishes Data readiness from sampling. A completed fit can still need review. The gate lists actual missing or failed diagnostics, says Budget Planning is unavailable, and gives a relevant next action. Technical diagnostics are collapsed. |
| OA-002 | Data totals and spend share, Channel Analysis summaries and breakdown, and Budget Planning inputs, risk and decisions use semantic blocks. Signed breakdown uses separate mean and central 90% interval columns and bold negative means. The positive share chart still uses the existing switch. |
| OA-003 | **Precision-safe fallback for Product Lead review.** The editable budget retains two decimals without grouping. The editable share retains four decimals. Adjacent readonly amounts show the requested grouped budget and one-decimal share. Streamlit 1.68.0 rejects `%,.2f` in a native number input. With a one-decimal share format, a Chrome probe verified that focus and blur alone preserved the exact value, but stepping changed 44.50255742300625 to 49.5. No separate authoritative input state was introduced. |
| OA-004 | Standard Streamlit buttons apply ±$100 and ±5 percentage points to the committed value through the existing keys, preserving cents and four-decimal edits and clamping at the bounds. Chrome verified both directions, round trips, no-op focus/blur, bounds, manual entry, exact Reset and fit reuse. Native keyboard editing remains available. |
| OA-005 | Decision Insights shows the existing conclusion, reason and next step in one block. Guidance opens into data checks, controlled evaluation when usable, and review of measured business outcomes. Material warnings remain visible and extrapolation retains the hold action. |
| OA-006 | One linear chart uses raw positions for zero, mean and both endpoints. Neutral marks, subdued directional regions, and separate label lanes cover negative, positive, crossing-zero, zero and sub-cent comparisons. A degenerate interval uses one endpoints label. When a nonzero endpoint rounds to zero, the decision note remains visible. The shading only indicates direction. |
| OA-007 | Implemented with the existing synchronous spinner and native elapsed-time display. It names the fit and explains variable runtime. |
| OA-008 | Separate collapsed Model Assumptions and read-only Advanced Model Settings. The technical details preserve the sampler, adstock and saturation, zero prehistory, signed control, identity link, Gaussian noise, and README priors reference. |
| OA-009 | Blockers appear before cautions. Findings retain the validator’s specific Problem and How to fix. The blocked state shows Not assessed for unchecked dimensions, suppresses scores and focuses on CSV recovery. Modeling caveats remain on the eligible screens. |

## Tests and functional parity

Pinned Python 3.12.6 on Apple M2. Baseline `pip check` and all 45 tests passed with zero skips. Branch `pip check` and all 49 tests passed with zero skips. Four added tests cover specific missing or failing diagnostics, sub-cent chart labels, precise clamped steps, and exact widget state on step and Reset. Existing chart geometry and quality-gate tests were adapted to the intended display changes while retaining the assertions on raw positions and gate behavior.

Validation, fitting, diagnostic functions, planning, decision rules, the generator and both requirement files are byte-identical to accepted v1.1 and integrated v1.2. The analysis report and app lifecycle are byte-identical to the merged Owner-polish base. Current and merged v1.2 report functions evaluated the same real synthetic fit. The planning views were traced with rendering stubbed, the evaluator shared, and the actual planning and decision functions called. All report fields, both allocations, range flags, posterior summaries and classifier output matched exactly for reset, all search, all social, 80% search, both plans extrapolating, zero budget and one-cent budget. The maximum historical replay difference was $1.36 × 10⁻¹².

## Sequential real Chrome workflows

Readiness, planning-only smoke, Decision Insights, and full smoke all passed in order. The planning flow tested ±$100 and ±5 percentage points independently, exact round trips and range clamping, including a one-cent budget and a manual 52.3456% share. It restored the initial $7,102.85 budget and original share. Previewing or blurring inputs left outputs unchanged. Model-bearing workflows were run one at a time. The 78-week sample in the full smoke completed in 6.77 s with 0 divergences, max R-hat 1.0050 and min bulk ESS 1,046.81.

### Equivalent synthetic CSV 01–07

The Owner’s seven individual files were unavailable at the initial implementation base. The table records equivalents built from the existing seed-812 generator. Where the Owner’s description did not specify fixture contents, the equivalent exercises a representative path rather than asserting the same original result.

| CSV | Fixture | Observed result |
| --- | --- | --- |
| 01 | Unchanged 78-week template uploaded in readiness. The built-in generator produced the same rows for the fitted smoke sample. | Ready, score 90. Built-in equivalent fit passed sampling and supported planning. |
| 02 | First 56 weeks, no `promo`, revenue scaled by 1.15 and rounded to cents. | Eligible with cautions. Real fit completed in 8.13 s. 86 divergences, R-hat 1.1591 and bulk ESS 17.24 blocked planning. |
| 03 | Reversed first 60 weeks, no `promo`, revenue scaled by 1.15 and rounded to cents. | Real fit completed in 8.17 s. 0 divergences, R-hat 1.0081 and ESS 500.55 passed, so planning remained available in this run. |
| 04 | 78 weeks with $1,600 removed from each promotion week’s revenue. | Real fit completed in 6.84 s. Promotions showed a negative mean of −$20,151.79 and central 90% interval −$21,300.33 to −$18,982.14 in separate columns without a share bar. |
| 05 | Reversed first 60 weeks with `promo` retained. | Sort notice and short-history caution. Real fit completed in 7.70 s, with 0 divergences, R-hat 1.0045 and ESS 696.91. |
| 06 | 78-week template with `social_spend` removed. | Exact missing-column problem and correction displayed. Scores and fitting action suppressed. |
| 07 | First 51 weeks of the unchanged template. | Exact 51-week blocker and recommendation to supply 52 consecutive weeks. Scores and fitting action suppressed. |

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

## Reproduce

Use the pinned app and Playwright environments from the [README](../README.md). Run from the repo root.

```sh
python -m pip check
python -m unittest discover -s tests -v
python spike.py --data-only synthetic_weekly.csv
python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8527
```

Run each Chrome workflow after the previous one completes.

```sh
export MMM_APP_URL=http://127.0.0.1:8527
MMM_READINESS_SCREENSHOTS=.spike-cache/owner-polish/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/owner-polish/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_DECISION_SCREENSHOTS=.spike-cache/owner-polish/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/owner-polish/full .spike-cache/browser/bin/python tools/browser_smoke.py
.spike-cache/browser/bin/python tools/browser_owner_csv.py
```

## Limitations and handoff

The OA-003 editable resting format was the open presentation decision at this stage; PR #17 later resolved the share display. The fallback keeps exact state and cent arithmetic. Sampling diagnostics and fit time can vary. Acceptance evidence is synthetic and the visual review covers desktop Chrome at 1440 px. Merchant usability, real-data predictive accuracy, causal lift and realized profit remain unverified. Product Lead review and Owner re-acceptance have since passed.
