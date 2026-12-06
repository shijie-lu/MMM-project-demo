# MVP v1.1 integration acceptance

**Status:** Historical v1.1 integration report; accepted and superseded by v1.2. Results below are from that run. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.1-acceptance.md).


Verified on December 5, 2026, in Chrome on the Apple M2 Mac with the pinned Python 3.12 environment. The integration merge at `1f7d7e8` includes Data Readiness from `origin/main` at `e785474` and Decision Explainability from PR #7. The merge completed without conflicts.

## Automated and browser checks

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests -v` | 32 passed, no skips |
| `python -m pip check` | No broken requirements |
| `tools/browser_smoke.py` | Passed. Three real synthetic fits, including uploads with and without the promotion control. Verified navigation, CSV replacement and sample recovery. |
| `tools/browser_smoke.py --planning` | Passed. One real synthetic fit. Verified equal-budget edits, replay, reset, fit reuse and invalidation. |
| `tools/browser_readiness.py` | Passed. Verified Ready, Ready with Cautions, Not Ready, recovery and source reset. |
| `tools/browser_decision_insights.py` | Passed. Two real synthetic fits. Verified paired outputs, warnings for both plans, Model caution, reset, fit reuse and invalidation. |
| Integrated Chrome journey | Passed. In one session, checked the Data, Channel Analysis and Budget Planning pages and both new modules, then replaced the data and checked invalidation. |

## Integrated journey and screenshots

1. Load the built-in 78-week example. Check the four observed totals and the Ready result before starting analysis. [Data overview and Readiness Assessment](screenshots/mvp-v1.1/01-data-and-readiness.png)
2. Run Channel Analysis. The fit and report took 6.76 seconds. The run had 0 divergences, maximum R-hat 1.0050 and minimum bulk ESS 1,046.8. [Channel Analysis](screenshots/mvp-v1.1/02-channel-analysis.png) · [Model quality](screenshots/mvp-v1.1/03-model-quality.png)
3. Open Budget Planning. Matching allocations showed No allocation change. On the same $7,102.85 budget, 100% search produced −$522 (central 90% interval −$1,050 to +$5), 0% produced −$5,651 (−$6,302 to −$5,018), and 80% produced +$629 (+$383 to +$875). The explanations matched the paired scenario table. [Decision Insights](screenshots/mvp-v1.1/04-decision-insights.png)
4. Raise the scenario budget to $100,000. Both plans showed extrapolation warnings and Decision Insights advised holding off. Reset and return to Channel Analysis to verify reuse of the completed fit. [Warnings for both plans](screenshots/mvp-v1.1/05-extrapolation-both-plans.png)
5. Replace the data with the 56-week synthetic CSV used by the Decision Insights browser workflow. Readiness showed Ready with Cautions and the prior scenario disappeared. The replacement fit had 86 divergences, maximum R-hat 1.1591 and minimum bulk ESS 17.2. Budget Planning blocked the comparison and showed Model caution. [Model caution](screenshots/mvp-v1.1/06-model-caution.png)
6. Replace that CSV with an invalid upload. Data showed Not Ready, Channel Analysis cleared its previous report and fit action, and Decision Insights showed Assessment unavailable with no stale values. [Downstream invalidation](screenshots/mvp-v1.1/07-invalidated-decision-insights.png)

## Review notes

Both modules use the existing page hierarchy and warning styles. Readiness addresses input quality, Model quality addresses sampling, and extrapolation addresses the proposed spend ranges. The explanatory copy was readable in the 1440 × 1200 desktop captures. Shared sampling and range checks continued to drive the existing outputs and the new decision text. No integration fixes were needed.

Synthetic runs verify the workflow and conditional model interpretation. Sampling diagnostics can vary by environment. Merchant usability, predictive accuracy on real data, realized profit and causal lift remain unverified. The branch was ready for review at the time of this run.
