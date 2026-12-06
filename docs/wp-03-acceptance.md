# MVP v1.2 WP-03 acceptance evidence

**Status:** Historical WP-03 evidence; Product Lead approved and PR #12 merged. Results below are from that work package. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/wp-03-acceptance.md).


Engineering verification on 2026-12-06. WP-03 starts from `7d8eab81c6ea4657a1769899932c6ae4ca6d0f22`, the merged WP-02 baseline. It implements FT-010, FT-011, FT-012 and the remaining applicable FT-013 presentation changes. Product Lead review was pending at the time of this run.

## Automated checks

The pinned Python 3.12 environment on the Apple M2 Mac passed `pip check` and 41 baseline tests before changes. Branch `pip check` passed. All 45 tests passed with zero skips, including four targeted tests. The targeted tests cover cent-rounded shares and zero budgets, the zero reference and full interval domain (including degenerate, negative and asymmetric cases), currency and rounding at the decision boundary, and unavailable relative change with the extrapolation action override.

Validation, fitting, analysis summaries, planning calculations, decision rules and dependency pins are byte-identical to the baseline.

## Exact parity on the same fitted model

One real four-chain fit of the built-in 78-week synthetic sample supplied the same verified response evaluator to both the baseline and WP-03 Budget Planning views. With rendering stubbed and the actual planning and decision functions wrapped for comparison, the raw inputs and outputs matched exactly for seven scenarios. That includes both plans' cent-rounded amounts, both sets of range flags, all channel and aggregate posterior summaries, and the decision and recommendation returned by the classifier. The historical replay maximum absolute error was $1.36 × 10⁻¹².

| Proposed search share or budget case | WP-03 decision label | Mean and central 90% interval of modeled paid-media revenue change |
| --- | --- | --- |
| Reset to baseline | No allocation change | $0.00 ($0.00 to $0.00) |
| 100% search | Inconclusive | −$522.09 (−$1,049.90 to $4.80) |
| 0% search | Baseline favored by model | −$5,651.39 (−$6,302.21 to −$5,017.58) |
| 80% search | Proposed favored by model | $628.93 ($382.61 to $874.91) |
| $100,000 and 80% search | Baseline favored by model, with a hold action | −$13.28 (−$41.15 to −$1.54) |
| $0.00 | No allocation change | $0.00 ($0.00 to $0.00) |
| $0.01 and 52.3456% search | Proposed favored by model, with a hold action | $0.01 ($0.00 to $0.01) |

In the one-cent case, the raw lower endpoint was approximately $0.00440. The on-screen note explains why the reported $0.00 lower endpoint and the classifier's direction can coexist. The Baseline allocated the cent to social and the Proposed plan to search.

## Chrome acceptance

Installed Google Chrome passed planning-only smoke, Decision Insights, full smoke and readiness, with all model-bearing workflows run sequentially. The accepted WP-02 app also passed baseline planning-only and Decision Insights smoke before the edits. Shared Chrome comparisons matched within $0.50 for the original whole-dollar outputs and 0.05 percentage points for the new one-decimal relative changes.

The planning checks exercised equal allocations, both directions, an inconclusive interval, and range warnings and action overrides. They verified zero and one-cent budgets, four-decimal share input, exact reset to $7,102.85 and the original share, fit reuse, source invalidation and the per-channel results expander. The 56-week synthetic replacement produced 86 divergences, max R-hat 1.1591 and min bulk ESS 17.24, so the comparison was blocked. The full smoke confirmed four real fits and the unchanged Channel Analysis results. Readiness covered all three states. The fixtures and conclusions are synthetic engineering evidence.

## Screenshots

- [Identical allocation](screenshots/wp-03/01-identical-allocation.png)
- [Inconclusive result and zero reference](screenshots/wp-03/02-inconclusive.png)
- [Baseline favored with channel results open](screenshots/wp-03/03-baseline-favored-channel-details.png)
- [Proposed favored with verification guidance](screenshots/wp-03/04-proposed-favored.png)
- [Both plans outside the historical range](screenshots/wp-03/05-both-plans-extrapolate.png)
- [Zero budget and zero interval](screenshots/wp-03/06-zero-budget.png)
- [One-cent budget and interval rounding at zero](screenshots/wp-03/07-cent-rounding.png)
- [Model caution blocks comparison](screenshots/wp-03/08-model-caution.png)

## Reproduce

Use the pinned app and separate Playwright environments described in the [README](../README.md). Run model-bearing Chrome workflows sequentially.

```sh
python -m pip check
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_budget_view.py -v
python spike.py --data-only synthetic_weekly.csv
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8523
```

In a second shell:

```sh
export MMM_APP_URL=http://127.0.0.1:8523
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-03/chrome/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_DECISION_SCREENSHOTS=.spike-cache/wp-03/chrome/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-03/chrome/full .spike-cache/browser/bin/python tools/browser_smoke.py
MMM_READINESS_SCREENSHOTS=.spike-cache/wp-03/chrome/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
```
