# Project status

## Current phase
Milestone 1 reviewed and merged into main (96fe199). Milestone 2 ready for implementation.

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

## Next action

Execute MILESTONE-2.md on a new feature branch. Pull latest main, preserve the spike, implement and test merchant-facing data onboarding and Streamlit navigation, update STATUS.md and open a PR. Static review of PR #1 passed; reported benchmarks were not independently rerun.

## Outstanding risks / decisions

- No remaining technical blocker for this spike on the tested Mac. These benchmarks use one synthetic series with independent spend and a known response shape. Real merchant data may have correlated channels, confounding and different response shapes. Causal incrementality requires additional evidence.
- Model identifiability, sampling latency, synthetic-data quality and what-if uncertainty remain open engineering/statistical risks.
- User has not explicitly approved production integration, advanced optimization or marketing execution; these remain excluded.
