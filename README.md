# MMM Project Demo

## Mission
Act as an Attribuly product manager tasked with delivering a new Marketing Mix Modeling product from zero to one. Deliver a runnable, merchant-oriented MVP using PyMC-Marketing, with transparent assumptions and evidence of testing.

This is an independent interview prototype, not an official Attribuly product. Treat the absence of an existing MMM product as a working scenario, not a factual claim.

## Working plan
1. Business and competitor research.
2. Product definition and MVP scope.
3. UX and technical design.
4. Implementation and validation.
5. Demo and delivery.

See [STATUS.md](STATUS.md) for the current handoff, [AGENTS.md](AGENTS.md) for collaboration rules, and the [v1.2 integration report](docs/mvp-v1.2-acceptance.md) for the integrated engineering checks and the [Owner polish report](docs/mvp-v1.2-owner-polish-acceptance.md) for the latest evidence.

## Run the merchant interface

From the repository root on the tested Apple Silicon Mac with Python 3.12:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8512
```

Open [the local app](http://127.0.0.1:8512). Select **Load synthetic example** for a 78-week report, or expand **CSV format & sample download** for an editable template. **Upload a CSV** checks a single store's aggregate weekly data. Accepted data shows observed revenue, included ad spend, revenue divided by included ad spend, and paid channel count. Dates and week count sit above the cards. The channel split shows spend amounts and percentages. The report also shows a weekly chart, a data preview, and the readiness assessment. Revenue divided by included ad spend uses total store revenue and does not measure ROAS. Source changes clear the previous report and any downstream results. Uploaded records are held in session memory. Open **Channel Analysis** and select **Run analysis** to fit the validated dataset. After a completed fit, open **Budget Planning** to compare two four-week allocations.

| CSV field | Prototype contract |
| --- | --- |
| `date` | One Monday per row, formatted YYYY-MM-DD, with no duplicates or gaps |
| `revenue` | Weekly store revenue in USD, finite, nonnegative and varying across the period |
| `search_spend`, `social_spend` | Weekly USD spend per channel, finite and nonnegative |
| `promo` | Optional finite numeric control, e.g. 1 for a promotion week and 0 otherwise |

Use comma-separated UTF-8 (a BOM is accepted), exact column names and plain numeric amounts. The upload limit is 5 MB. Extra fields are excluded from the report. At least 52 consecutive weeks and changing spend in each channel are required. Unordered rows are sorted with a notice. Invalid rows require correction in the source file.

Readiness warnings cover 52–77 weeks of history, missing promotion data, spend with a population standard deviation below 5% of its mean, and absolute Pearson correlation of at least 0.85 between channels. These are prototype heuristics. Passing them cannot establish causal effects or separate channels with confounded spending patterns. For accepted data, the Data page averages five display scores. A dimension with any caution scores 50 and otherwise scores 90. A rejected upload shows blockers first and suppresses all scores. See [Data Readiness](docs/data-readiness.md) for the checks and [WP-01 browser evidence](docs/wp-01-acceptance.md) for reproduction.

**Rehearse the one-fit demo.** Start the app on port 8512 and use Google Chrome with a separate test environment. The script uses one real fit to check the synthetic journey, planning edits, navigation and replacement with an invalid CSV. The command below saves fresh evidence separately from the historical screenshots. Set `MMM_APP_URL` for a different local port.

```sh
python3.12 -m venv .spike-cache/browser
.spike-cache/browser/bin/python -m pip install playwright==1.65.3
MMM_SMOKE_SCREENSHOTS=.spike-cache/browser-smoke .spike-cache/browser/bin/python tools/browser_smoke.py --planning
```

Run the same script without `--planning` to also fit three synthetic uploads and exercise both signed and unsigned revenue breakdowns. Run the four acceptance workflows sequentially using the [integration report](docs/mvp-v1.2-acceptance.md). See [DEMO-GUIDE.md](DEMO-GUIDE.md) for the live walkthrough.

## Compare four-week allocations

Load the synthetic example, run Channel Analysis once, then open Budget Planning. Start with the last four weeks’ spend and search/social split. Enter a total budget in cents or a proposed search share with one decimal place and press Enter. The adjustment buttons step by $100 or five percentage points and clamp at the bounds. The budget readout uses thousands grouping. The share field displays one decimal place. Reset restores the original split at full precision. Both plans use the same total, and the social allocation receives the remaining cents. Reset restores the recent split and budget. If recent spend is zero, the split uses full history. The demo accepts $0–$10 million in whole cents. The Baseline and Proposed bars use the actual cent-rounded amounts. A zero budget shows both amounts as $0.00 and has no spend shares.

Each future week receives one quarter of each channel allocation, including fractional weekly cents where needed. Each posterior draw uses fitted channel scaling, normalized four-lag geometric adstock and logistic saturation, in that order. The final three observed weeks initialize both plans. The calculation sums contributions in USD across the horizon and pairs proposed minus baseline within each draw before computing intervals. Percent change divides the mean difference by mean baseline media revenue. With zero baseline revenue the percentage is unavailable.

The result card shows Proposed minus Baseline modeled paid-media revenue, relative change when defined, and the central 90% credible interval against a zero reference. Expand **Channel results** for the per-channel estimates. Decision Insights summarizes the conclusion, its basis and the next step. The interval shows conditional parameter uncertainty for modeled media revenue. Observation noise, other store revenue and carryover after week four are excluded. An interval that includes zero leaves the direction uncertain. An interval entirely above or below zero indicates higher or lower modeled paid-media revenue for the proposed plan under the scenario assumptions. Poor or missing diagnostics block comparison. Weekly spend outside a channel’s observed range triggers a visible warning for each affected plan and channel. For distinct allocations, any extrapolation puts the suggested action on hold. See [WP-03 acceptance](docs/wp-03-acceptance.md) for the Chrome scenarios and parity evidence.

## Interpret a Channel Analysis report

The Data page blocks constant revenue, including all-zero revenue. Channel Analysis shows the selected source, dates and input warnings before sampling. Clicking **Run analysis** starts the same four-chain configuration as the standalone spike. A failed run offers **Retry analysis**. Changing the source clears downstream state. Navigation reuses the fitted MMM object and report held only in the active Streamlit session. Their SHA-256 key covers validated rows, headers, transformations, package version and sampler settings.

The merchant report shows four period totals and ratios: observed revenue, observed included ad spend, modeled paid-media revenue, and modeled iROAS. The modeled cards show their central 90% posterior intervals. The model retains the weekly 5th–95th percentile band for engineering verification. This band represents expected revenue in USD and excludes observation noise. The baseline repeats each week, and each supplied historical promotion value has a signed linear contribution. With no promotion column, the model omits the control. Normalized geometric adstock includes the current week and three previous weeks, with zero prehistory. The spike section below gives priors and sampler settings.

The pinned PyMC-Marketing 1.5.0 API provides original-unit draws through `model.data.get_contributions(original_scale=True)` and `model.data.to_original_scale("mu")`. The report checks that the scaled observed target converts back to input USD. It verifies date and channel alignment and reconciles baseline, media and optional control against expected revenue at every week and draw (absolute tolerance $0.000001 plus relative tolerance 1e-9). Historical residuals remain unexplained.

Modeled iROAS divides historical modeled contribution by observed included ad spend. The combined card sums paid-media contribution before dividing by total included spend within each draw. Each channel’s iROAS divides its period contribution by its own spend. Open **Contribution intervals and paid-media share** for the contribution intervals and each channel’s share of modeled paid media within the same draw. Undefined ratios display as unavailable. These estimates are conditional on the historical inputs and model. Marginal return and experimentally verified incrementality require separate evidence.

The breakdown shows the existing additive components. It uses each component mean as a share of their total when the component estimates and intervals are nonnegative and the total is finite and positive. Otherwise it shows signed amounts and intervals. The baseline can absorb other drivers of revenue, so it should not be read as organic revenue.

Model quality reports data readiness and the sampling outcome separately. Warnings appear above the estimates. Expand **Technical diagnostics** to see the diagnostic summaries at display precision. Open **Model Assumptions** for a plain-language explanation or **Advanced Model Settings** for the fixed technical details. Missing diagnostics, any divergence, maximum R-hat above 1.01 or minimum bulk ESS below 400 block Budget Planning comparison. Threshold checks use unrounded values. Passing input checks does not guarantee stable sampling. Predictive accuracy and causal validity require additional evidence. See [WP-02 acceptance](docs/wp-02-acceptance.md) for Chrome evidence.

## Milestone 1 · Standalone technical spike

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
known decay values. See STATUS.md for measured results and limitations.

[PyMC-Marketing MMM quickstart](https://www.pymc-marketing.io/en/latest/getting_started/quickstart/mmm/index.html)
