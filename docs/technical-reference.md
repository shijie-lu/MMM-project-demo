# Technical reference — accepted v1.2

Current application baseline: `98f424cefe8ab972f1914314d959598e82dff860`. Development is frozen. See [STATUS](../STATUS.md) for evidence and [README](../README.md) for startup.

## Architecture and invariants

| Module | Responsibility |
| --- | --- |
| app.py | Source selection, validation lifecycle, sidebar/navigation; replace() clears downstream state |
| readiness.py / data_view.py | Input contract, findings and presentation-only readiness score |
| model_fit.py | Explicit fit, diagnostics, fingerprint of data/settings |
| spike.py | Deterministic synthetic generator and independent fit |
| analysis_report.py | Original-unit posterior summaries and draw-level reconciliation |
| channel_view.py | Model quality, analysis and assumptions |
| planning.py | Exact cent allocations, fitted response replay, paired comparison |
| budget_view.py / decision_insights.py | Numeric controls, risk-aware comparison presentation and deterministic decision classifier |

Model and report are session-local. No production storage or external integrations. Use [data readiness](#data-readiness) and [decision insights](#decision-insights) for specific policies.

## Channel Analysis

The Data page blocks constant revenue, including all-zero revenue. Channel Analysis shows the selected source, dates and input warnings before sampling. Clicking **Run analysis** starts the same four-chain configuration as the standalone spike. A failed run offers **Retry analysis**. Changing the source clears downstream state. Navigation reuses the fitted MMM object and report held only in the active Streamlit session. Their SHA-256 key covers validated rows, headers, transformations, package version and sampler settings.

The merchant report shows four period totals and ratios: observed revenue, observed included ad spend, modeled paid-media revenue, and modeled iROAS. The modeled cards show their central 90% posterior intervals. The model retains the weekly 5th–95th percentile band for engineering verification. This band represents expected revenue in USD and excludes observation noise. The baseline repeats each week, and each supplied historical promotion value has a signed linear contribution. With no promotion column, the model omits the control. Normalized geometric adstock includes the current week and three previous weeks, with zero prehistory. The standalone spike section below gives priors and sampler settings.

The pinned PyMC-Marketing 1.5.0 API provides original-unit draws through `model.data.get_contributions(original_scale=True)` and `model.data.to_original_scale("mu")`. The report checks that the scaled observed target converts back to input USD. It verifies date and channel alignment and reconciles baseline, media and optional control against expected revenue at every week and draw (absolute tolerance $0.000001 plus relative tolerance 1e-9). Historical residuals remain unexplained.

Modeled iROAS divides historical modeled contribution by observed included ad spend. The combined card sums paid-media contribution before dividing by total included spend within each draw. Each channel’s iROAS divides its period contribution by its own spend. Open **Contribution intervals and paid-media share** for the contribution intervals and each channel’s share of modeled paid media within the same draw. Undefined ratios display as unavailable. These estimates are conditional on the historical inputs and model. Marginal return and experimentally verified incrementality require separate evidence.

The breakdown shows the existing additive components. It uses each component mean as a share of their total when the component estimates and intervals are nonnegative and the total is finite and positive. Otherwise it shows signed amounts and intervals. The baseline can absorb other drivers of revenue, so it should not be read as organic revenue.

Model quality reports data readiness and the sampling outcome separately. Warnings appear above the estimates. Expand **Technical diagnostics** to see the diagnostic summaries at display precision. Open **Model Assumptions** for a plain-language explanation or **Advanced Model Settings** for the fixed technical details. Missing diagnostics, any divergence, maximum R-hat above 1.01 or minimum bulk ESS below 400 block Budget Planning comparison. Threshold checks use unrounded values. Passing input checks does not guarantee stable sampling. Predictive accuracy and causal validity require additional evidence. See [acceptance](acceptance.md) for Chrome evidence.


## Four-week scenarios

Load the synthetic example, run Channel Analysis once, then open Budget Planning. Start with the last four weeks’ spend and search/social split. Enter a total budget in cents or a proposed search share with one decimal place and press Enter. The adjustment buttons step by $100 or five percentage points and clamp at the bounds. The budget readout uses thousands grouping. The share field displays one decimal place. Reset restores the original split at full precision. Both plans use the same total, and the social allocation receives the remaining cents.  If recent spend is zero, the split uses full history. The demo accepts $0–$10 million in whole cents. The Baseline and Proposed bars use the actual cent-rounded amounts. A zero budget shows both amounts as $0.00 and has no spend shares.

Each future week receives one quarter of each channel allocation, including fractional weekly cents where needed. Each posterior draw uses fitted channel scaling, normalized four-lag geometric adstock and logistic saturation, in that order. The final three observed weeks initialize both plans. The calculation sums contributions in USD across the horizon and pairs proposed minus baseline within each draw before computing intervals. Percent change divides the mean difference by mean baseline media revenue. With zero baseline revenue the percentage is unavailable.

The result card shows Proposed minus Baseline modeled paid-media revenue, relative change when defined, and the central 90% credible interval against a zero reference. Expand **Channel results** for the per-channel estimates. Decision Insights summarizes the conclusion, its basis and the next step. The interval shows conditional parameter uncertainty for modeled media revenue. Observation noise, other store revenue and carryover after week four are excluded. An interval that includes zero leaves the direction uncertain. An interval entirely above or below zero indicates higher or lower modeled paid-media revenue for the proposed plan under the scenario assumptions. Poor or missing diagnostics block comparison. Weekly spend outside a channel’s observed range triggers a visible warning for each affected plan and channel. For distinct allocations, any extrapolation puts the suggested action on hold. See [acceptance](acceptance.md) for the Chrome scenarios and parity evidence.


## Standalone technical spike

From the repository root on an Apple Silicon Mac with Python 3.12 and Apple
Command Line Tools (C++ compiler), create an isolated environment. The pins in
`requirements-spike.txt` describe the tested Python 3.12 macOS environment.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-spike.txt
python -m pip check
```

Run the generator tests, export the sample for inspection, and time a real fit.
The fit regenerates the same data in memory. Put compiler and plotting caches in
the project so subsequent runs can reuse them.

```sh
mkdir -p .spike-cache
export PYTENSOR_FLAGS="base_compiledir=$PWD/.spike-cache/pytensor"
export XDG_CACHE_HOME="$PWD/.spike-cache/xdg"
export MPLCONFIGDIR="$PWD/.spike-cache/matplotlib"
export NUMBA_CACHE_DIR="$PWD/.spike-cache/numba"
python -m unittest discover -s tests -v
python spike.py --data-only synthetic_weekly.csv
time python spike.py
```

**Synthetic data.** Seed 812 generates 78 Monday-start weeks for one fictional
store. Search and social spend vary independently between zero and USD 2,500 and
1,500 respectively. Promotions occur with probability 0.25 each week. For each
channel, exposure is a normalized four-week weighted average of spend, with
decay 0.30 for search and 0.60 for social and zero prehistory. Weekly revenue
in USD is 6,000 plus 700 during a promotion, plus
`3200 × tanh(search exposure / 1200) + 1800 × tanh(social exposure / 900)`,
plus independent Gaussian noise with standard deviation 120.

**Fit.** The standalone script passes both spend columns and the promotion
control to PyMC-Marketing's `MMM.fit`. It uses normalized four-week geometric
adstock, logistic saturation and the pinned library's default priors on the
model scale. Channel decay has a Beta(1, 3)
prior, saturation steepness a Gamma(shape=3, rate=1) prior and saturation
amplitude a HalfNormal(2) prior. The intercept and promotion coefficient use
Normal(0, 2) priors, and the Gaussian likelihood uses a HalfNormal(2) noise
scale prior. The script runs four sequential NUTS chains with 500 tuning steps
and 500 retained draws each, with target acceptance 0.9 and seed 812. The JSON output includes fit time,
divergences, the worst parameter R-hat and bulk effective sample size, and
posterior mean decay by channel. Compare those estimates with the generator's
known decay values. See [historical milestone measurements](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md#milestone-1-results--2026-12-05) for measured results and limitations.

[PyMC-Marketing MMM quickstart](https://www.pymc-marketing.io/en/latest/getting_started/quickstart/mmm/index.html)


## Data readiness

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


## Decision Insights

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

## v1.2.9 M1 calculation layer

`VerifiedPlanning.from_fit(model, data, quality)` takes the active fit, validated rows and that fit's sampling diagnostics. It checks diagnostics before replay, uses `planning.verified_response()` with the existing coordinate and USD replay checks, and binds the resulting evaluator to a copy of the active spend history. M2 will own session lifecycle integration. Both the existing manual comparison and the new calculations use `Response.week()` and `Response.total()`. A batch dimension evaluates multiple plans while preserving chain and draw pairing. Search processes bounded batches of up to 64 candidates.

- Channel response uses raw four-week per-channel spend from the most recent four observations as reference. Both channels receive one quarter of their scenario total each week, after three observed weeks of carryover. The curve uses 51 evenly spaced points from zero to the four-week-equivalent observed maximum and inserts the observed minimum and reference, deduplicated. Each point includes a posterior mean, central 90% interval, channel-range flag and joint-support status. Zero future spend can still yield carryover revenue.
- Marginal iROAS is the per-draw channel contribution difference from a forward $1 increase at reference. The result is USD modeled four-week channel revenue per USD added. The result is unavailable when either spend falls outside the channel's observed weekly range. Other-channel spend and prehistory are held fixed.
- Adstock reports each channel's normalized posterior exposure weights at lags 0–3. The weight means sum to one. Each lag has a central 90% interval.
- Search intersects both channels' percentage limits and observed weekly spend ranges, converting each endpoint to integer four-week cents with ceiling/floor bounds. The candidate set is the half-up-rounded 0.1 percentage-point Search grid, the first and last feasible cent allocations, and the exact cent-rounded baseline if feasible. Search deduplicates after rounding, assigns Social the remainder, and maximizes the mean of total paid-media revenue over four weeks. Objective values within absolute $1e-12 plus relative 1e-14 of the maximum tie. Choose the closest to baseline Search cents, then lower Search cents. Paired reporting reuses the winning exact cents with `compare()` for both channels and the combined total.
- Joint support uses the convex hull of observed weekly Search/Social pairs. Each axis is scaled to [0,1] over its observed range. Distances to normalized hull facets of at most 1e-9 count as inside, including edges and vertices. Zero range, hull construction failure, normalized area at most 1e-9 or nonfinite geometry produce unknown support. A per-channel-feasible winner remains available as a model comparison. Bounded evaluation requires a baseline within channel and business constraints, both plans inside the hull, distinct cent allocations and a paired interval strictly above zero. The hull screens geometric extrapolation and can contain sparse combinations.

## v1.2.9 M2 product integration

Channel Analysis offers one channel selector for marginal iROAS, the saturation curve and fitted lag weights. Its reference remains the raw last-four-week channel total. Curve tooltips report channel-range and joint-support status and the posterior interval. The read-only Model Settings & Assumptions expander shows sampler and model configuration first. Diagnostic and range warnings appear in the surrounding page content.

Budget Planning explicitly searches within both channel share limits and observed weekly ranges. It keeps the per-channel-feasible model-best candidate with its support status and paired interval. Apply to Proposed uses the exact cent amounts and the search’s paired summaries even when the visible share rounds. A committed manual share edit returns Proposed to manual calculation on the same posterior. Manual comparisons allow any split and retain their historical-range warnings. Guidance also requires both actual cent-rounded allocations to satisfy configured share limits and verified historical joint support.

Candidates are scoped to the current fit, budget and constraints. Changing the budget or constraints invalidates the saved result. If an allocation was applied, those edits restore the baseline split. Reset restores the default budget and split and clears the candidate. It retains the entered search bounds. Navigation within the three pages preserves the current inputs while the same fit remains active. A source change or replacement fit starts fresh. The fit and verified replay are reused on allocation edits.

Decision Insights displays the model’s direction and keeps risk warnings visible. Baseline feasibility for an applied search result, per-channel range and joint support, allocation change and the sign of the unrounded paired interval determine action guidance. An interval wholly below zero favors retaining Baseline. A supported positive interval permits a bounded evaluation with comparable budgets, a prespecified contribution-profit outcome and minimum meaningful effect, duration accounting for carryover, and downside limits.

### M3 decision precedence

A blocked fit or unavailable comparison stops interpretation. For a valid comparison, a risk from channel spend, joint support, or the configured share limits makes **Reallocation on hold** the conclusion. The numerical comparison and its explanation remain visible. With no risk flags, identical allocations report no change, an interval touching or crossing zero is inconclusive, and a negative interval favors keeping Baseline. Only a distinct, supported positive comparison warrants considering a bounded evaluation. The optimizer still returns its per-channel-feasible winner when Baseline or joint support prevents action.
