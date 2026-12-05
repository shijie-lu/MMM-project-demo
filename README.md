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

See STATUS.md for the current handoff and AGENTS.md for collaboration rules.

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
