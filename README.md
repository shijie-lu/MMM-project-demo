# MMM Project Demo — v1.2.9

An independent merchant-facing Marketing Mix Modeling project jointly developed by the Owner and ChatGPT, with Codex supporting implementation and testing. MVP v1.2.9 accepted on 2026-12-07 (application baseline [01fb175](https://github.com/shijie-lu/MMM-project-demo/commit/01fb175da495ccf934fb29eb12b823aa97bae344)). Main is the accepted release source of truth; v1.3 remains deferred.

## Start locally

Tested Apple Silicon Mac, Python 3.12.6, PyMC-Marketing 1.5.0 and Streamlit 1.68.0. Use the pinned environment; Apple Command Line Tools may be needed for compilation.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python -m unittest discover -s tests -v
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8512
```

Open [the local app](http://127.0.0.1:8512). Load the synthetic example or upload a CSV → review readiness → explicitly run Channel Analysis → inspect modeled results, sampling diagnostics and channel response → compare two four-week allocations in Budget Planning. You can search using channel share limits, review the candidate’s support and uncertainty, and apply its exact cents to Proposed. No refit on allocation edits; changing data invalidates downstream results.

## Input contract

UTF-8 CSV (BOM accepted), up to 5 MB, one consecutive Monday per row, at least 52 weeks. Exact headers and plain numbers; unordered rows are sorted with a notice. Extra fields are excluded.

| Field | Requirement |
| --- | --- |
| date | YYYY-MM-DD, unique Monday, no gaps |
| revenue | Weekly USD, finite, nonnegative, varying |
| search_spend, social_spend | Weekly USD, finite, nonnegative, varying per channel |
| promo | Optional finite numeric control |

Download the template inside the app or use the [seven synthetic fixtures](tests/fixtures/owner-csv/README.md). See [readiness](docs/technical-reference.md#data-readiness) for exact thresholds and score semantics.

## Scope and limits

Real Bayesian fitting with normalized geometric adstock and logistic saturation. See [pinned priors, sampler and synthetic generator](docs/technical-reference.md#standalone-technical-spike). Reported channel contributions and central 90% credible intervals use posterior draws. Four-week equal-budget comparison uses the last four observed weeks as default (full-history split fallback), exact cents, baseline reset and ±$100/±5 percentage-point steps. The share field shows one decimal; budget input preserves cents without a redundant readout. Poor/missing sampling diagnostics block comparisons; out-of-range spend flags override action advice. No causal guarantee, total-sales forecast, profit optimizer, live integrations or automatic ad spend execution.

## Verify

Run the unit suite above, then Chrome workflows sequentially in a separate Playwright environment. Start the app first. These commands write new screenshots to the ignored cache rather than replacing historical evidence.

```sh
python3.12 -m venv .spike-cache/browser
.spike-cache/browser/bin/python -m pip install playwright==1.65.3
export MMM_APP_URL=http://127.0.0.1:8512
MMM_READINESS_SCREENSHOTS=.spike-cache/final/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/final/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_DECISION_SCREENSHOTS=.spike-cache/final/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/final/full .spike-cache/browser/bin/python tools/browser_smoke.py
MMM_M2_SCREENSHOTS=.spike-cache/final/integration .spike-cache/browser/bin/python tools/browser_v129_m2.py
.spike-cache/browser/bin/python tools/browser_owner_csv.py
```

See the [release validation report](docs/acceptance.md#v129-m3-release-validation) for the regression results, original Owner CSVs, screenshots and limitations.

### v1.2.9 verification

Use the pinned environment above and run `python -m tools.benchmark_v129` from the repository root. The benchmark fits the built-in synthetic sample, times cold response verification separately, and measures ten warm searches with the default budget and constraints. See the [M3 benchmark and acceptance matrix](docs/acceptance.md#v129-m3-release-validation) for historical M3 results; see [final verification](docs/acceptance.md#final-ui-polish-verification) for accepted release evidence.

## Documentation

- [STATUS](STATUS.md): current baseline and next action.
- [AGENTS](AGENTS.md): collaboration rules.
- [PRD](PRD.md): product scope, design and research references.
- [DECISIONS](DECISIONS.md): material product and engineering choices.
- [Technical reference](docs/technical-reference.md): model, data rules and decision logic.
- [Acceptance](docs/acceptance.md): test evidence and reproducible demo.
- [Planning](docs/mvp-v1.3-planning.md): v1.2.9 scope and deferred v1.3 handoff.
- [Fixtures](tests/fixtures/owner-csv/README.md): seven synthetic CSV cases.
