# MVP v1.2 WP-02 acceptance evidence

**Status:** Historical WP-02 evidence; Product Lead approved and PR #11 merged. Results below are from that work package. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/wp-02-acceptance.md).


Engineering verification on 2026-12-06. The branch starts at `51809fee918e3d7285917ed7e54b5fcee3a5299c`, the merged WP-01 baseline. WP-02 covers FT-005 through FT-009 and Channel Analysis formatting from FT-013. Product Lead review was pending at the time of this run.

## Automated checks

On the Apple M2 Mac using Python 3.12 and the existing pins, baseline `pip check` passed and all 36 baseline tests passed with zero skips. Branch `pip check` passed. All 41 tests passed with zero skips, including five targeted tests for combined draw-level arithmetic, undefined ratios, signed or invalid breakdowns, interval formatting and diagnostic thresholds hidden by rounding. The unavailable-diagnostics test also checks that the rendered report shows a warning and the three diagnostic values as unavailable. The original tests still cover fit failure, retry, source invalidation and the planning gate.

## Exact posterior parity

Ran one real four-chain fit on the built-in 78-week synthetic sample. Ran the baseline and WP-02 report functions on the same fitted object. All pre-existing outputs compared exactly, including the weekly observed and fitted series and interval bounds, channel summaries, component totals, diagnostics and maximum reconciliation error. The maximum absolute draw-by-week reconciliation error was $3.64 × 10⁻¹². The new raw iROAS was 1.7310488805 (central 90% interval 1.6067082787 to 1.8577174972), derived by dividing each verified paid-media draw total by observed included spend.

The validator, fitting code, budget calculations, decision logic and dependency pins match the base. The weekly fitting chart was removed from the merchant report. Historical fitted values, their intervals and verification remain available to engineering.

## Real Chrome acceptance

Full smoke, planning-only smoke, Data readiness, and Decision Insights passed. The concurrent attempts at full and planning-only smoke timed out while sampling. The model-bearing workflows passed after restarting the local server and running them sequentially with the same pins and sampler settings.

| Synthetic fixture | Baseline fit and report | WP-02 fit and report | WP-02 modeled paid-media revenue | WP-02 modeled iROAS |
| --- | ---: | ---: | ---: | ---: |
| Built-in 78 weeks | 6.98 s | 9.31 s | $280,205.83 | 1.73x (1.61x to 1.86x) |
| 60-week upload with promotions | 8.19 s | 7.81 s | $211,672.76 | 1.67x |
| 60-week upload without promotions | 8.57 s | 8.43 s | $203,760.17 | 1.61x |
| 78-week upload with reduced revenue on promotion weeks | — | 9.26 s | $279,033.10 | 1.72x |

The original three fixtures matched baseline observed revenue and modeled paid-media revenue to the baseline’s dollar precision. Divergences and R-hat matched at shared display precision, and ESS was within 0.055. The shared full smoke workflows reported identical planning changes, interval endpoints and historical replay error at display precision. The 78-week sample showed $161,870.55 in observed included spend and a $260,078.75 to $300,709.75 central 90% interval for modeled paid-media revenue.

- **Channel Analysis.** Chrome showed the modeled intervals and separate readiness and sampling results. Technical diagnostics and contribution details opened on demand. The ordinary breakdown used one bar. Omitting the promotion column omitted that component. The signed synthetic fit showed modeled promotion contribution of −$20,151.79 with a central 90% interval from −$21,300.33 to −$18,982.14, in an amount table without a proportion chart.
- **Quality gate.** The 56-week replacement was ready with data cautions. Its fit had 86 divergences, max R-hat 1.1591 and min bulk ESS 17.24. Channel Analysis showed the sampling warning above estimates and Budget Planning blocked comparison.
- **Downstream regression.** Chrome verified the three readiness states, source reset and recovery, explicit fit and reuse, invalid CSV invalidation, exact budget and share reset, zero budget, identical allocations, both plans’ extrapolation warnings, and inconclusive, lower and higher modeled outcomes. These runs used synthetic fixtures.

## Screenshots

- [Channel Analysis with the component share bar](screenshots/wp-02/01-channel-analysis.png)
- [Expanded technical diagnostics and channel contribution details](screenshots/wp-02/02-diagnostics-and-channel-details.png)
- [Signed promotion contribution](screenshots/wp-02/03-signed-breakdown.png)
- [Report without a promotion control](screenshots/wp-02/04-without-promotion-control.png)
- [Sampling caution above the channel estimates](screenshots/wp-02/05-channel-sampling-caution.png)
- [Sampling caution blocks Budget Planning comparison](screenshots/wp-02/06-planning-comparison-blocked.png)

## Reproduce

Use the pinned app environment and the separate Playwright environment described in the [README](../README.md). Commands run from the repository root.

```sh
python -m pip check
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p test_channel_view.py -v
python -m unittest discover -s tests -p test_analysis.py -v
python spike.py --data-only synthetic_weekly.csv
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8520
```

In a second shell:

```sh
export MMM_APP_URL=http://127.0.0.1:8520
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-02/chrome/full .spike-cache/browser/bin/python tools/browser_smoke.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/wp-02/chrome/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_READINESS_SCREENSHOTS=.spike-cache/wp-02/chrome/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
MMM_DECISION_SCREENSHOTS=.spike-cache/wp-02/chrome/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
```
