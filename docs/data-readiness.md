# MMM Data Readiness Assessment

The Data page evaluates the active weekly CSV or built-in synthetic example before fitting. The assessment reports five input checks and shows actions tied to the findings. Switching sources, removing an upload, or replacing an upload replaces the assessment with the active dataset’s result.

| Overall status | Meaning |
| --- | --- |
| Ready for Modeling | The existing input contract passes and the assessment found no cautions. |
| Ready with Cautions | The input contract passes. Modeling is available, and the findings explain limitations to consider. |
| Not Ready for Modeling | The existing validator found a blocker. Correct the identified export issues before fitting. |

On the Data page, accepted inputs display a heuristic score ring and five dimension indicators. Each dimension starts at 90 and drops to 50 if any finding cautions on that dimension. The overall integer score averages the five values. Repeated cautions in a dimension do not reduce it further. These scores describe technical input readiness. The validator's findings determine whether modeling is available.

Rejected inputs show a blocked icon, blockers before cautions, and recommendations based on the findings. Errors and cautions use Problem / How to fix; the blocked view focuses on CSV recovery. Scores are suppressed and unchecked dimensions are marked Not assessed. Without an active source, the assessment is hidden.

## Checks and thresholds

| Check | What the assessment looks for |
| --- | --- |
| Historical Coverage | Fewer than 52 dated weeks blocks fitting. At 52–77 weeks the demo cautions that the window may capture fewer seasonal patterns. The weekly calendar must also pass completeness checks. |
| Data Completeness | The existing CSV contract checks structure, required fields, one consecutive Monday per row, finite numeric values, nonnegative revenue and spend, and varying revenue. |
| Spend Variation | Constant spend blocks fitting. A channel whose population standard deviation divided by its mean is below 5% gets a caution. |
| Channel Spend Correlation | The existing absolute Pearson correlation threshold of 0.85 is inclusive. An unavailable coefficient on otherwise accepted inputs also produces a caution. High correlation in either direction can make it harder to estimate separate channel contributions. |
| Control Variables | The demo supports a single optional numeric promotion control. Missing promotion data and a control with only one distinct value are cautions. An invalid value in a supplied promotion column is an existing blocker. |

The constant-control advisory uses exact equality among validated numeric values. It adds no cutoff and does not change model inputs. The correlation availability check adds no cutoff. Existing blockers take precedence, and unchecked dimensions are marked Not assessed on rejected inputs. Pearson correlation describes contemporaneous weekly spend in the two supplied channels. The checks do not measure predictive performance or establish causal impact. Causal interpretation requires additional assumptions and independent evidence, such as controlled experiments. The thresholds are demo heuristics with synthetic acceptance evidence.

## Verification

Run the current readiness browser workflow from [README](../README.md). See [final evidence](mvp-v1.2-owner-polish-acceptance.md), [original fixtures](../tests/fixtures/owner-csv/README.md) and [WP-01 historical evidence](wp-01-acceptance.md). The earlier reproduction and screenshot links are retained in [original document](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/data-readiness.md).
