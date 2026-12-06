# MVP v1.2 WP-01 acceptance evidence

**Status:** Historical WP-01 evidence; Product Lead approved and PR #10 merged. Results below are from that work package. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/wp-01-acceptance.md).


Engineering verification on 2026-12-06. Base was `origin/main` at `ed879401d0ddacd02b9db7b73aae88baea92c95a`, which contains the v1.2 specification on top of the accepted v1.1 app. WP-01 implements FT-001, FT-004 and Data-page formatting from FT-013. Product Lead review was pending at the time of this run.

## Automated tests

Python 3.12 with the existing pinned environment on the Apple M2 Mac. Before edits, `pip check` passed and unittest discovery passed all 32 original tests in 1.648 s with zero skips. After implementation, `pip check` passed and all 36 tests passed with zero skips. The four targeted tests passed in a separate run and cover all six possible overall scores, duplicate findings within dimensions, suppression on invalid or unavailable data, full-precision division, zero and invalid denominators, and number formatting. The original diagnostic tests also exercise missing diagnostics. The validator, model, analysis report, planning and decision code and dependency pins are byte-identical to the base.

## Chrome acceptance

Playwright drove installed Google Chrome with synthetic fixtures only. The three readiness states were inspected at a desktop width of 1440 px. The full and planning-only smoke, readiness, and Decision Insights workflows passed.

- The 78-week sample showed $758,762.45 observed revenue, $161,870.55 included spend, a 4.69x revenue-to-spend ratio, and two paid channels. The spend share was 62.0% search and 38.0% social. The unchanged weekly chart and preview remained accessible.
- The valid upload scored 90. The 60-week fixture with four cautioned dimensions scored 58, including a single deduction for two spend-variation findings. The cautionary fixture allowed analysis. An invalid upload suppressed every score, showed the blocked icon and actionable findings, and removed the analysis action. An upload with both blockers and cautions listed blockers first. A valid replacement restored the score and resetting the source cleared the assessment.
- Full smoke fit the built-in sample and two valid 60-week synthetic uploads, one with and one without promotions. It verified sorting, downstream cautions, fit reuse and invalidation after an invalid replacement. Planning-only smoke verified both plans' range warnings, zero budget, exact restoration of the original budget and share, and no stale results.
- Decision Insights exercised identical, inconclusive, lower and higher modeled outcomes, along with both plans' range warnings and the hold recommendation. The 56-week synthetic replacement had 0 divergences, max R-hat 1.0134 and min bulk ESS 345.7, and comparison was blocked. Diagnostics are specific to the run.

### Baseline comparison

The original full Chrome smoke passed before edits. The final smoke matched all three Channel Analysis totals for each fixture at displayed dollar precision and all displayed diagnostics at their original precision. Timings varied.

| Synthetic fixture | Baseline fit and report | WP-01 fit and report | Divergences | Max R-hat | Min bulk ESS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Built-in 78 weeks | 9.93 s | 8.92 s | 0 | 1.0050 | 1,046.8 |
| 60 weeks with promo | 8.26 s | 7.93 s | 0 | 1.0045 | 696.9 |
| 60 weeks without promo | 8.28 s | 8.53 s | 0 | 1.0081 | 500.5 |

The baseline and WP-01 showed the same paired planning results at displayed precision. At 100% search the modeled change was −$522 (90% interval −$1,050 to $5), and at 0% search it was −$5,651 (−$6,302 to −$5,018). Both runs reported a historical replay maximum absolute error of $1.36 × 10⁻¹². Comparisons use synthetic data and do not establish causal or predictive validity.

## Screenshots

- Data · [Ready for Modeling](screenshots/wp-01/01-ready.png), [Ready with Cautions](screenshots/wp-01/02-ready-with-cautions.png), [Not Ready for Modeling](screenshots/wp-01/03-not-ready.png)
- Downstream regression · [Channel Analysis](screenshots/wp-01/04-channel-analysis.png), [Budget Planning](screenshots/wp-01/05-budget-planning.png), [Model caution blocks comparison](screenshots/wp-01/06-model-caution.png)

## Reproduce

Use the app and separate Playwright environment described in the [README](../README.md). Run from the repo root. The Decision Insights workflow uses the standalone synthetic CSV. Output paths preserve the historical screenshot sets.

```sh
python -m pip check
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_data_view.py -v
python spike.py --data-only synthetic_weekly.csv
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8519
```

In a second shell:

```sh
export MMM_APP_URL=http://127.0.0.1:8519
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-01/full .spike-cache/browser/bin/python tools/browser_smoke.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-01/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_READINESS_SCREENSHOTS=.spike-cache/wp-01/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
MMM_DECISION_SCREENSHOTS=.spike-cache/wp-01/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
```
