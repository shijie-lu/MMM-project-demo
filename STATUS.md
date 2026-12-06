# Current project status — v1.2 frozen

**Final interview deliverable accepted 2026-12-06.** Owner LGTM; Product Lead approved. v1.3 deferred (D020); no active engineering tasks. Next: demo rehearsal and interview preparation only unless Owner explicitly authorizes new work.

- Accepted application baseline: [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860). Documentation commits after that do not change runtime.
- Local app: http://127.0.0.1:8512. Codex verified local HEAD/origin/main at the application baseline, restarted the correct checkout and read `44.5` in fresh Chrome after a real synthetic fit. Earlier `44.5026` did not reproduce; root cause unknown. Latest local synchronization after documentation commits is not independently verified.
- All 11 FT and nine OA items accepted. Share display fix supersedes D017's share fallback; budget readout fallback remains.
- Last reported tests: 49 regression, seven targeted, pip check and four sequential Chrome workflows passed (PR #17). Seven exact original CSV cases checked in PR #16. Same-fit report fields and seven planning comparisons matched exactly; core math, validator, classifier and pins unchanged from accepted v1.1.
- No engineering blocker in tested desktop Chrome on Apple M2, Python 3.12.6. Real merchant usability, predictive accuracy, causal lift, realized profit, production concurrency and other environments remain unverified. Codex ran tests; Product Lead reviewed evidence, not an independent rerun.

## Evidence index

| Stage | Reported tests | Evidence |
| --- | ---: | --- |
| M1 feasibility | 3 | [Original status](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md#milestone-1-results--2026-12-05) |
| M2 data / M3 fit / M4 planning | 12 / 19 / 23 | [Original milestone results](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md), [M2](MILESTONE-2.md), [M3](MILESTONE-3.md), [M4](MILESTONE-4.md) |
| v1.1 | 32 | [Integration](docs/mvp-v1.1-acceptance.md) |
| v1.2 WP-01 / WP-02 / WP-03 | 36 / 41 / 45 | [Data](docs/wp-01-acceptance.md), [analysis](docs/wp-02-acceptance.md), [planning](docs/wp-03-acceptance.md) |
| v1.2 integration | 45 | [PR #13 evidence](docs/mvp-v1.2-acceptance.md) |
| Owner polish | 49 | [PR #16 evidence](docs/mvp-v1.2-owner-polish-acceptance.md), [fixtures](tests/fixtures/owner-csv/README.md) |
| Share fix and freeze | 49 | [PR #17](https://github.com/shijie-lu/MMM-project-demo/pull/17), D018–D020, [delivery](docs/final-delivery.md) |

Original CSV 01/02/03/04 fit times reported: 6.75/41.99/8.36/7.07 s. CSV 02 (101 divergences) and 03 (R-hat 1.0163) blocked planning; CSV 04 showed negative promotion contribution; CSV 05–07 blocked invalid inputs. These results are run-specific.

## Handoff

Read [AGENTS](AGENTS.md), [README](README.md), this file, [PRD](PRD.md), [technical reference](docs/technical-reference.md), [delivery guide](docs/final-delivery.md) and [strategy](PRODUCT-STRATEGY.md). For a future explicitly authorized v1.3, read [inactive planning](docs/mvp-v1.3-planning.md) and establish a new approved scope before coding. PR #9 closed, superseded by PR #19. No hidden work or automated deployment.

Full pre-cleanup chronology, commands and milestone measurements remain at [immutable original STATUS](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/STATUS.md). This cleanup is Markdown-only; no new tests or local runtime actions.
