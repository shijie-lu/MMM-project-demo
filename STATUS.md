# Project status

## Current phase
Milestones 1 and 2 merged. Milestone 3 ready for implementation.

## Repository synchronization
- On 2026-12-05, Codex verified SSH fetch, local main tracking origin/main, a non-mutating push dry run, and pushed a STATUS.md-only sync update (fdba96b).
- ChatGPT and Codex can exchange committed project documents through GitHub. This is not live synchronization of uncommitted local files.

## Product baseline
- PRD.md specifies merchant-facing weekly MMM demo scope, non-goals, full journey, and AC1–AC10.
- RESEARCH.md contains preliminary external evidence and clearly labeled hypotheses.
- This is an interview prototype, not Attribuly's officially approved product scope. Attribuly publicly markets MMM early access, even though the interview assumes a greenfield assignment.

## Milestone 1 results · 2026-12-05

Tested on an Apple M2 (8 CPU cores, 8 GiB RAM), macOS 14.6.1 arm64, Apple Clang 14.0.3 and Homebrew Python 3.12.6. A wheel-only installation of PyMC-Marketing 1.5.0 and dependencies took 3 min 36 s with a partially populated pip cache. The tested stack includes PyMC 6.4.0, PyTensor 3.3.8 and ArviZ 1.3.0. A second clean virtual environment installed from the exact pins and passed `pip check` and all three data tests (0.019 s test time). No outstanding installation blocker.

The standalone script fits 78 synthetic weeks of revenue, two paid channels and a promotion control. The initial API check caught a target name mismatch. Configuring `MMM(target_column="revenue", ...)` and passing the whole frame to `fit(X=data, ...)` resolved it. An initial two-chain test had maximum parameter R-hat 1.0107. The final spike uses four sequential NUTS chains of 500 tuning steps and 500 retained draws each.

| Measured on the same M2 | Fresh project caches | Reused project caches |
| --- | ---: | ---: |
| End-to-end wall time, including imports and diagnostics | 28.08 s | 9.09 s |
| Time inside `MMM.fit` | 16.80 s | 6.67 s |
| Divergences / 2,000 retained draws | 0 | 0 |
| Maximum rank-normalized R-hat across sampled parameters | 1.0080 | 1.0050 |
| Minimum bulk effective sample size across sampled parameters | 921 | 1,047 |
| Posterior mean decay, search (generator 0.30) | 0.2774 | 0.2769 |
| Posterior mean decay, social (generator 0.60) | 0.6317 | 0.6319 |

Both runs recovered the synthetic ordering of carryover. The timings are two single-run observations. Posterior summaries varied slightly between runs with the same seed. The deterministic CSV had 78 data rows and SHA-256 `824e3dd13e65f47cc87d14ba3a6da4cf566ba9ec0b9d5a990b6c3fff24509e6c`. Automated tests cover seed reproducibility and variation, regular weekly dates, schema, finite values, nonnegative varying spend, binary promotions and positive revenue. See README.md for setup, tests, CSV export and fit commands.

## Milestone 2 results · 2026-12-05

- Started from `origin/main` at `d14b1c5`. The local Streamlit app provides synthetic onboarding, template download, CSV import, observed weekly totals, validation findings and navigation. See README.md for startup and test commands, and DESIGN.md for reference comparisons.
- Streamlit 1.68.0 installed on the M2 Mac in a fresh Python 3.12.6 environment with every spike dependency pinned. All resolved additions are in requirements.txt. `pip check` reported no broken requirements.
- `python -m unittest discover -s tests -v` passed 12 tests in 0.097 s, including all three spike tests. Cases cover calendar continuity, amount/control validity, blocking thresholds, sorting, warnings, file structure and CSV round-trip totals.
- Chrome exercised the local server on port 8512 at 1440 × 1000. The sample report showed 78 weeks, $758,762.45 revenue, $100,391.85 search spend and $61,478.70 social spend. Both upcoming pages returned to the active report. The downloadable CSV provided the upload fixture. A reversed 60-week subset produced a sorting notice and a short-history warning. Replacing it with a missing-column CSV cleared the metrics and displayed the fix. Reloading the synthetic example restored the valid report. Screenshots are in [the review gallery](docs/screenshots/).
- Re-ran the original four-chain spike in the combined environment. The fit took 9.62 s (35.37 s end to end), with zero divergences, maximum parameter R-hat 1.0050 and minimum bulk ESS 1,047.
- No outstanding Milestone 2 execution blocker on the tested Mac. The 5% low-variation warning threshold is a prototype choice. Browser evidence uses synthetic data. Real merchant usability and statistical reliability remain unverified.

## Next action

PR #2 merged at 30b1a15 after static review of code/tests/design and inspection of two committed UI screenshots. Codex's runtime/browser evidence was not independently rerun. Execute MILESTONE-3.md on a fresh branch from latest main. Fix degenerate revenue validation and follow commit provenance rules. Open PR with real-fit evidence, screenshots and tests.

## Outstanding risks / decisions

- No remaining technical blocker for this spike on the tested Mac. These benchmarks use one synthetic series with independent spend and a known response shape. Real merchant data may have correlated channels, confounding and different response shapes. Causal incrementality requires additional evidence.
- Model identifiability, sampling latency, synthetic-data quality and what-if uncertainty remain open engineering/statistical risks.
- User has not explicitly approved production integration, advanced optimization or marketing execution; these remain excluded.
