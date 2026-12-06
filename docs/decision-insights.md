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

## Reproduce the checks

Use the pinned environment from the [README](../README.md). Start the app at port 8514, then run the Chrome workflow from the repository root in a separate shell.

```sh
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8514
```

```sh
python spike.py --data-only synthetic_weekly.csv
python3.12 -m venv .spike-cache/browser
.spike-cache/browser/bin/python -m pip install playwright==1.65.3
MMM_DECISION_SCREENSHOTS=.spike-cache/wp-03/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
```

The browser check requires Google Chrome. It runs the pinned model twice, using the built-in synthetic example and an uploaded synthetic 56-week replacement that omits promotions and scales revenue by 1.15. The second fit's diagnostic outcome can vary by environment. Set `MMM_APP_URL` to change the app URL or `MMM_DECISION_SCREENSHOTS` to redirect the captures.

See [WP-03 acceptance and newer screenshots](wp-03-acceptance.md).

## Acceptance evidence · 2026-12-05

The pinned environment passed all 28 tests, including 5 focused interpretation tests and the Streamlit quality-gate and invalidation assertions. The existing one-fit Chrome planning smoke test also passed. Historical replay in that run matched the fitted model to a maximum absolute difference of $1.36 × 10⁻¹².

The real 78-week synthetic browser fit had 0 divergences, maximum R-hat 1.0080 and minimum bulk ESS 921.3. Both plans used a $7,102.85 budget for the comparisons below.

| Proposed search share | Decision summary | Mean paired change and central 90% interval |
| --- | --- | --- |
| Reset to baseline | No allocation change | $0 ($0 to $0) |
| 100% | [Inconclusive](screenshots/decision-insights/inconclusive.png) | −$502 (−$1,028 to +$35) |
| 0% | [Plan A favored by model](screenshots/decision-insights/plan-a-favored.png) | −$5,634 (−$6,266 to −$4,989) |
| 80% | [Plan B favored by model](screenshots/decision-insights/plan-b-favored.png) | +$636 (+$388 to +$881) |

At $100,000, Chrome checked the [warnings for both plans](screenshots/decision-insights/both-plans-extrapolate.png) and the recommendation to hold off. Navigation preserved the active fit. Both a valid synthetic replacement before refitting and an invalid replacement cleared the previous comparison and displayed Assessment unavailable.

The 56-week synthetic replacement fit had 0 divergences, maximum R-hat 1.0232 and minimum bulk ESS 197.3. Chrome verified that [Model caution](screenshots/decision-insights/model-caution.png) replaced the scenario estimates and directed the user to review sampling diagnostics. These synthetic runs verify the workflow and conditional interpretation. Merchant usability and causal calibration remain untested.
