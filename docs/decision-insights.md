# Decision Insights

Budget Planning compares two allocations of the same four-week total. The Baseline and Proposed bars describe the actual amounts allocated to each channel. Decision Insights uses the combined paid-media revenue difference, computed as Proposed minus Baseline within each posterior draw. The display uses the existing posterior mean and 5th and 95th percentiles. It evaluates the unrounded endpoints and compares the actual cent-rounded channel allocations.

| Evidence | Decision summary | Suggested action |
| --- | --- | --- |
| Matching allocations | No allocation change | Compare two distinct allocations. |
| Both endpoints above zero | Proposed favored by model | Consider Proposed for a bounded evaluation if both plans are within range. |
| Both endpoints below zero | Baseline favored by model | Consider Baseline for a bounded evaluation if both plans are within range. |
| Either endpoint equals zero, or the interval crosses zero | Inconclusive | Hold off on reallocating based on this comparison. |
| Sampling diagnostics unavailable or outside existing thresholds | Model caution | Resolve the diagnostic issues before using the fit for a comparison. |
| No current, verified scenario results | Assessment unavailable | Complete an analysis on the active data and enter a valid budget. |

Spend-range flags are evaluated for each channel in both plans. For a distinct comparison, any flagged plan changes the suggested action to holding off and testing an in-range scenario. Diagnosis uses the existing sampling thresholds. Decision text is rendered from the current comparison on each rerun, so changing or invalidating the active fit clears the numeric result.

The result card shows the mean change and central 90% interval against zero. Its dollar amounts use cents. If an interval excludes zero but a displayed endpoint rounds to $0.00, a note explains that the decision uses unrounded values. Decision Insights gives the conclusion, why, and the next step. The interval describes parameter uncertainty conditional on the model and excludes observation noise. Spend inside observed channel ranges can still be poorly supported as a joint allocation. The estimates address modeled paid-media revenue within the four-week horizon. Total sales, contribution profit, realized incrementality and causal lift need separate evidence. The guidance suggests a bounded, independently measured comparison when feasible. No experimentation or deployment is performed.

## Verification

Use current sequential Chrome commands in [README](../README.md). [WP-03 evidence](wp-03-acceptance.md) and [Owner polish evidence](mvp-v1.2-owner-polish-acceptance.md) contain scenario checks, raw-precision parity and screenshots. The earlier v1.1 numbers and screenshots remain in [original document](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/decision-insights.md); those are historical fits, not expected live results.
