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

Model and report are session-local. No production storage or external integrations. Use [data readiness](data-readiness.md) and [decision insights](decision-insights.md) for specific policies.

## Channel Analysis

The Data page blocks constant revenue, including all-zero revenue. Channel Analysis shows the selected source, dates and input warnings before sampling. Clicking **Run analysis** starts the same four-chain configuration as the standalone spike. A failed run offers **Retry analysis**. Changing the source clears downstream state. Navigation reuses the fitted MMM object and report held only in the active Streamlit session. Their SHA-256 key covers validated rows, headers, transformations, package version and sampler settings.

The merchant report shows four period totals and ratios: observed revenue, observed included ad spend, modeled paid-media revenue, and modeled iROAS. The modeled cards show their central 90% posterior intervals. The model retains the weekly 5th–95th percentile band for engineering verification. This band represents expected revenue in USD and excludes observation noise. The baseline repeats each week, and each supplied historical promotion value has a signed linear contribution. With no promotion column, the model omits the control. Normalized geometric adstock includes the current week and three previous weeks, with zero prehistory. The standalone spike section below gives priors and sampler settings.

The pinned PyMC-Marketing 1.5.0 API provides original-unit draws through `model.data.get_contributions(original_scale=True)` and `model.data.to_original_scale("mu")`. The report checks that the scaled observed target converts back to input USD. It verifies date and channel alignment and reconciles baseline, media and optional control against expected revenue at every week and draw (absolute tolerance $0.000001 plus relative tolerance 1e-9). Historical residuals remain unexplained.

Modeled iROAS divides historical modeled contribution by observed included ad spend. The combined card sums paid-media contribution before dividing by total included spend within each draw. Each channel’s iROAS divides its period contribution by its own spend. Open **Contribution intervals and paid-media share** for the contribution intervals and each channel’s share of modeled paid media within the same draw. Undefined ratios display as unavailable. These estimates are conditional on the historical inputs and model. Marginal return and experimentally verified incrementality require separate evidence.

The breakdown shows the existing additive components. It uses each component mean as a share of their total when the component estimates and intervals are nonnegative and the total is finite and positive. Otherwise it shows signed amounts and intervals. The baseline can absorb other drivers of revenue, so it should not be read as organic revenue.

Model quality reports data readiness and the sampling outcome separately. Warnings appear above the estimates. Expand **Technical diagnostics** to see the diagnostic summaries at display precision. Open **Model Assumptions** for a plain-language explanation or **Advanced Model Settings** for the fixed technical details. Missing diagnostics, any divergence, maximum R-hat above 1.01 or minimum bulk ESS below 400 block Budget Planning comparison. Threshold checks use unrounded values. Passing input checks does not guarantee stable sampling. Predictive accuracy and causal validity require additional evidence. See [WP-02 acceptance](wp-02-acceptance.md) for Chrome evidence.


## Four-week scenarios

Load the synthetic example, run Channel Analysis once, then open Budget Planning. Start with the last four weeks’ spend and search/social split. Enter a total budget in cents or a proposed search share with one decimal place and press Enter. The adjustment buttons step by $100 or five percentage points and clamp at the bounds. The budget readout uses thousands grouping. The share field displays one decimal place. Reset restores the original split at full precision. Both plans use the same total, and the social allocation receives the remaining cents.  If recent spend is zero, the split uses full history. The demo accepts $0–$10 million in whole cents. The Baseline and Proposed bars use the actual cent-rounded amounts. A zero budget shows both amounts as $0.00 and has no spend shares.

Each future week receives one quarter of each channel allocation, including fractional weekly cents where needed. Each posterior draw uses fitted channel scaling, normalized four-lag geometric adstock and logistic saturation, in that order. The final three observed weeks initialize both plans. The calculation sums contributions in USD across the horizon and pairs proposed minus baseline within each draw before computing intervals. Percent change divides the mean difference by mean baseline media revenue. With zero baseline revenue the percentage is unavailable.

The result card shows Proposed minus Baseline modeled paid-media revenue, relative change when defined, and the central 90% credible interval against a zero reference. Expand **Channel results** for the per-channel estimates. Decision Insights summarizes the conclusion, its basis and the next step. The interval shows conditional parameter uncertainty for modeled media revenue. Observation noise, other store revenue and carryover after week four are excluded. An interval that includes zero leaves the direction uncertain. An interval entirely above or below zero indicates higher or lower modeled paid-media revenue for the proposed plan under the scenario assumptions. Poor or missing diagnostics block comparison. Weekly spend outside a channel’s observed range triggers a visible warning for each affected plan and channel. For distinct allocations, any extrapolation puts the suggested action on hold. See [WP-03 acceptance](wp-03-acceptance.md) for the Chrome scenarios and parity evidence.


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

