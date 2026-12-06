# Project status

## Current phase
MVP v1.1 is the accepted baseline. All three v1.2 work packages have merged and final engineering verification passed. Product Lead approved the integration PR. The bounded Owner polish is ready for Product Lead review, with Owner re-acceptance pending.

Post-MVP product strategy and session handoff: [PRODUCT-STRATEGY.md](PRODUCT-STRATEGY.md). The seven opportunities are exploratory hypotheses, not an approved production roadmap. Limited demo implementations of opportunities #2 and #3 are now accepted in v1.1.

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

## Milestone 3 results · 2026-12-05

Based on `origin/main` at `485c4d1`. Channel Analysis runs on explicit request, displays original-dollar estimates with 90% credible intervals, and preserves the fitted model in the active session. Constant revenue blocks fitting. See [README.md](README.md) for setup and reproduction and [DECISIONS.md](DECISIONS.md) for engineering decisions.

On the Apple M2 Mac with Python 3.12.6 and the existing pins, Chrome verified three real four-chain fits. Both upload fixtures were synthetic 60-week histories. The second fixture omitted the promotion control and scaled revenue by 1.15.

| Browser workflow | Fit and report time | Divergences | Max R-hat | Min bulk ESS |
| --- | ---: | ---: | ---: | ---: |
| Built-in synthetic example, 78 weeks | 7.16 s | 0 | 1.0050 | 1,046.8 |
| Uploaded CSV with promo | 7.77 s | 0 | 1.0044 | 675.0 |
| Uploaded CSV without promo | 8.43 s | 1 | 1.0130 | 587.4 |

The no-promo report displayed a prominent sampling caution. This fixture differs in both revenue and control inputs, so the runs do not isolate the cause of the diagnostic differences. The sample's paid media, baseline and promotion components reconciled to expected USD revenue with a maximum observed error of $3.64 × 10⁻¹² across draws and weeks. The historical report supports in-sample interpretation. Predictive accuracy and causal validity require further evidence.

- All 19 unit and Streamlit tests passed in 1.412 s. Tests cover per-draw arithmetic, date and channel alignment, invalid output, zero denominators, constant revenue, diagnostic thresholds and invalidation. The failure and retry test injected a sampler error. Browser navigation, invalid upload and three completed reports used the real app.
- The standalone spike passed in 9.77 s end to end, including 6.99 s inside `MMM.fit`, with zero divergences, maximum R-hat 1.0050 and minimum bulk ESS 1,046.8. `pip check` passed.
- Browser captures include the [sample report](docs/screenshots/05-channel-analysis.png), [revenue breakdown and diagnostics](docs/screenshots/07-model-quality.png) and [uploaded report with caution](docs/screenshots/08-uploaded-analysis.png).
- No Milestone 3 execution blocker on the tested Mac. All fit evidence uses synthetic histories. Sampling behavior with representative merchant data remains unverified.

## Milestone 4 results · 2026-12-05

Based on origin/main at ad2e85a. Fresh Chrome session on the same M2 with the pinned M3 environment. Loading the synthetic example, fitting once, switching to Budget Planning and inspecting the changed scenario took 15.98 s, including 11.32 s for fit and report. Zero divergences, max R-hat 1.0050, min bulk ESS 1,046.8. Historical replay across two channels, 78 dates and 2,000 samples matched the library with maximum absolute error $1.36 × 10⁻¹² (absolute tolerance $0.000001 plus relative tolerance 1e-9).

Moving the same four-week budget to 100% search produced a mean paired difference of −$522 (−3.79%), with a central 90% interval of −$1,050 to +$5. Social weekly spend triggered an extrapolation warning. Direction was uncertain. Chrome checked matching allocations, reset, retained fit on navigation and cleared results on source replacement. [Planning inputs](docs/screenshots/09-planning.png) and [result and assumptions](docs/screenshots/10-planning-result.png) are synthetic captures taken before a summary text-formatting correction.

All 19 prior tests passed in the suite run. Two of three new calculation tests passed initially. The spend-range helper failed on list input, was corrected, and all three passed on targeted rerun. A fourth new test passed for quality gating, failed calculation and mismatched fingerprint. pip check found no broken requirements. The focused Chrome smoke used one fit. Prior upload fits and installation were reused as evidence. No execution blocker.

### PRD acceptance review

| Criterion | Status | Evidence |
| --- | --- | --- |
| AC1 local install and startup | Passed | M2 fresh pinned install, M4 app startup on the same Mac |
| AC2 repeatable synthetic history | Passed | Generator regression tests and labeled browser sample |
| AC3 CSV acceptance and errors | Passed | Readiness suite and M2/M3 browser imports |
| AC4 real fit and progress | Passed | M4 explicit four-chain sample fit, M3 failure and retry test |
| AC5 historical results and diagnostics | Passed | M3 report screenshots, accounting tests and M4 Chrome diagnostics |
| AC6 equal-budget scenarios | Passed | Conservation and carryover tests, M4 Chrome changed allocation and range warning |
| AC7 caveats | Passed | Channel Analysis limitations, planning uncertainty and assumptions |
| AC8 repeatable checks | Passed | README commands for unit tests and one-fit browser flow |
| AC9 pinned dependencies and privacy | Passed | Existing lock and pip check, session-local model, synthetic captures only |
| AC10 owner Mac | Passed | Local Apple M2 execution in existing Python 3.12 environment |

## Final acceptance · 2026-12-05

Based on `origin/main` at `96643b8`. On the Apple M2 Mac with Python 3.12.6 and the pinned environment, all **23 tests passed in one suite run** (2.166 s) and `pip check` found no broken requirements. PRD AC1–AC10 retain the passed assessments above. This run reused the earlier clean-install and valid-upload fit evidence.

- One fresh Chrome workflow loaded the synthetic store and ran one real fit. Fit and report took 10.60 s. The second scenario and replay verification were visible at 17.08 s from browser start. The fit had zero divergences, maximum R-hat 1.0050 and minimum bulk ESS 1,046.8. Historical replay's maximum absolute difference was $1.36 × 10⁻¹².
- Both scenarios used $7,102.85 over four weeks. At 100% search, combined modeled change was −$522 (central 90% interval −$1,050 to +$5), leaving the direction uncertain. At 100% social, the modeled change was −$5,651 (−$6,302 to −$5,018). The interface described the latter as lower modeled paid-media revenue under the scenario assumptions.
- Chrome verified literal negative currency in the table and summary, labeled warnings for both plans, reset, retained fit on navigation, and cleared planning results after replacement with a synthetic CSV missing required columns.
- Refreshed the landing, weekly overview, Channel Analysis, model quality and both planning captures in [the screenshot gallery](docs/screenshots/). Prior upload captures remain as milestone evidence. No execution blocker. Merchant performance and causal calibration remain unverified.

## Next action (historical v1.0 record)

PR #5 merged at 344922f after static review and inspection of the refreshed planning screenshot. All 23 tests and one-fit Chrome workflow passed as reported by Codex; ChatGPT did not independently rerun local tests. No additional feature development planned. Owner should sync main, rehearse the live synthetic demo using DEMO-GUIDE.md, and prepare to explain product tradeoffs and limitations. Real merchant validation remains future work.

## Outstanding risks / decisions

- No remaining technical blocker for this spike on the tested Mac. These benchmarks use one synthetic series with independent spend and a known response shape. Real merchant data may have correlated channels, confounding and different response shapes. Causal incrementality requires additional evidence.
- Model identifiability, sampling latency, synthetic-data quality and what-if uncertainty remain open engineering/statistical risks.
- User has not explicitly approved production integration, advanced optimization or marketing execution; these remain excluded.

## MVP v1.1 final acceptance · 2026-12-05

- PR #6 (Data Readiness) merged at `e785474`; PR #7 (Decision Explainability) merged at `2bca148`. Integration head `187f16b` was verified by Codex. ChatGPT reviewed both feature diffs, compared integration changes and read the acceptance report; it did not rerun local tests or independently inspect screenshots.
- All 32 automated tests passed, no skips; pip check and full/planning-only Chrome smoke, readiness, decision insights and integrated two-fit browser workflows passed as reported by Codex. No integration fixes or changes to dependencies, core model or scenario calculations.
- [Acceptance report and seven screenshots](docs/mvp-v1.1-acceptance.md); [Data Readiness](docs/data-readiness.md); [Decision Insights](docs/decision-insights.md).
- The 56-week synthetic replacement was technically eligible with cautions but had 86 divergences, max R-hat 1.1591 and min bulk ESS 17.2 in the integrated run; Budget Planning correctly blocked comparison. These diagnostics are run-specific, not evidence that 56 weeks necessarily causes poor sampling.
- Scope frozen. Merchant usability, real-data predictive performance, causal lift and realized profit remain unverified. No production experimentation, automated deployment or cross-model agent has been implemented.
- Next: owner fast-forward local main, restart demo on port 8512, confirm the merged version locally, then resume CEO interview preparation. Historical v1.0 records above remain intact.


## MVP v1.2 scope approval · 2026-12-06
Owner approved UI/UX refinement with functional parity following page-by-page design review. See [approved specification, backlog, acceptance criteria and handoff](docs/mvp-v1.2-fine-tuning.md). Eleven items approved; dynamic channels deferred and weekly chart split closed. Merchant fitting chart removal supersedes color-only proposal. No application changes or tests executed in this documentation task. Accepted running baseline remains v1.1; merchant validation remains pending. Next: Codex sync latest main and implement WP-01 only, with applicable formatting, then open a PR for Product Lead review. Interview preparation paused.

## MVP v1.2 WP-01 · 2026-12-06

- Implemented FT-001, FT-004 and Data-page FT-013 on `codex/wp-01` from `origin/main` at `ed879401d0ddacd02b9db7b73aae88baea92c95a`. Readiness is derived on display from the active report. Dependency pins, validation, modeling, planning and decision code match the base.
- Baseline `pip check` and all 32 original tests passed. WP-01 `pip check`, all 36 tests and the separate four-test targeted run passed with zero skips. Chrome full smoke, planning-only smoke, readiness and Decision Insights passed on synthetic data. The displayed analysis and planning values matched the baseline for the same fixtures.
- [Acceptance evidence, commands and screenshots](docs/wp-01-acceptance.md). No execution blocker in the tested environment. Product Lead review is next. Merge and WP-02 are pending that review.

## MVP v1.2 WP-02 · 2026-12-06

- WP-01 passed Product Lead review and merged in PR #10. WP-02 started from `origin/main` at `51809fee918e3d7285917ed7e54b5fcee3a5299c`.
- Implemented FT-005 through FT-009 and Channel Analysis formatting from FT-013. Merchant results use existing verified posterior draws, show signed amounts when proportions would obscure a subtraction, and display readiness and sampling separately. The weekly fit and reconciliation remain available for engineering. Validation, fitting, planning, decision rules and pins match the base.
- Baseline `pip check` and all 36 original tests passed. Branch `pip check` and all 41 tests passed with zero skips. Chrome full smoke, planning-only, readiness and Decision Insights passed sequentially. The initial concurrent Chrome fits timed out, with no remaining blocker after the sequential rerun. Comparing both report functions against the same real synthetic fit gave exact parity for every pre-existing field.
- [Acceptance results, commands and screenshots](docs/wp-02-acceptance.md). Product Lead review is next. WP-03 is pending that review.

## MVP v1.2 WP-03 · 2026-12-06

- WP-02 passed Product Lead review and merged in PR #11. WP-03 started from `origin/main` at `7d8eab81c6ea4657a1769899932c6ae4ca6d0f22`.
- Implemented FT-010, FT-011, FT-012 and remaining Budget Planning formatting from FT-013. The numeric inputs still drive the existing allocation and comparison. Validation, fitting, planning calculations, decision rules and dependency pins match the base.
- Baseline `pip check` and all 41 tests passed. Branch `pip check`, all 45 tests and the separate four-test targeted run passed with zero skips. Full smoke, planning-only smoke, readiness and Decision Insights passed in Chrome, with model-bearing workflows run in series. On one shared real synthetic fit, seven cases matched the baseline exactly at raw precision across both allocations, range flags, posterior summaries and decisions.
- [Acceptance results, reproducible commands and screenshots](docs/wp-03-acceptance.md). No remaining execution blocker. The next action is Product Lead review of WP-03, followed by separately authorized final integration and acceptance.


## MVP v1.2 final integration · 2026-12-06

- Started from merged `origin/main` at `1f79e7f0918f092ffc3b970dc1f66f408db62dea` after Product Lead approval of PRs #10–#12. Verified all 11 approved items. Final code changes cover only readiness typography, badge alignment, the blocked glyph and credible interval styling.
- The accepted v1.1 model fitting, validator, planning calculations, classifier and dependency pins matched byte for byte. On one shared real synthetic fit, all pre-existing report fields and the raw outputs of seven planning scenarios matched exactly.
- `pip check` and all 45 tests passed with zero skips. Readiness, planning-only smoke, Decision Insights and full smoke passed sequentially in installed Chrome. Desktop visual review covered all pages and relevant warnings.
- [Final integration report, commands and 16 screenshots](docs/mvp-v1.2-acceptance.md). No open engineering blocker in the tested desktop environment. Merchant usability, real-data predictive performance, causal lift and realized profit remain unverified. Next is Product Lead review of the acceptance PR and Owner product acceptance.


## MVP v1.2 Owner acceptance feedback · 2026-12-06
- PR #13 merged at cdaeedb3; final integrated engineering review passed, Owner product acceptance remains pending. Owner exercised seven synthetic CSVs and authorized a bounded final polish after design alignment. CSV 02 fit took 43s and planning was blocked; CSV 03 planning likewise blocked after fitting. CSV 04 signed table and CSV 06 missing-column blocker were observed. No core defect reported.
- [Owner polish scope and acceptance](docs/mvp-v1.2-owner-polish.md): eight P1 items and one conditional P2 loading item. Preserve precision and all existing gates; escalate unsafe control changes. No application code edited or tests run in this documentation task. Next: Codex implement only this scope after documentation merge, then Product Lead review and Owner re-acceptance. v1.3 stays deferred until v1.2 freeze.


## Owner CSV fixture archive · 2026-12-06
- The seven original synthetic Owner acceptance CSVs are archived in [tests/fixtures/owner-csv](tests/fixtures/owner-csv/README.md), with byte-for-byte Git blob verification and intended checks. Reuse them for the Owner polish acceptance; compare planning gates to actual diagnostics. No application code changed or new tests run.

## MVP v1.2 Owner polish verification · 2026-12-06

- Started from `origin/main` at `568625a14360d5558e4d82f4bfadf501fcdf6821`. Implemented OA-001, OA-002, OA-004–009 and the approved precision-safe OA-003 fallback. The conditional OA-007 change uses the existing synchronous spinner.
- The pinned Streamlit number input rejected grouped formatting and its native stepper used the rounded share text. Editable fields retain safe precision. Adjacent readouts supply grouped USD and one-decimal share, while ± buttons use the existing authoritative keys with decimal steps and clamping. The requested in-field resting format remains for Product Lead review.
- Baseline `pip check` and all 45 tests passed. Final `pip check` and all 49 tests passed with zero skips. All four Chrome workflows passed sequentially with equivalent synthetic inputs. Main advanced to `5c0c0f4` with the original CSV archive. After incorporating it, all 49 tests passed again and Chrome verified all seven original CSVs sequentially. Original CSV 02 and 03 completed fits, then correctly blocked planning based on their actual diagnostics. A separate Chrome harness verified sanitized sampler failure, real retry and the missing-diagnostic gate. One shared real fit produced exact parity for the existing report fields and all seven planning comparisons. Frozen core files and pins match accepted v1.1 and integrated v1.2.
- [Acceptance report, commands and screenshots](docs/mvp-v1.2-owner-polish-acceptance.md). Next is Product Lead review of the polish PR and the OA-003 fallback, then Owner re-experience and explicit re-acceptance.

## OA-003 proposed share display · 2026-12-06

- Based on merged PR #16 at `2d76ec52023bc102eb8e4ab05b33a5cbd9435eac`. The Proposed search share field displays one decimal and rounds committed manual entries to one decimal. The separate percentage readout is removed. No-op rendering, focus and blur preserve allocations, and Reset and ±5 percentage-point buttons retain full stored precision.
- All seven targeted Budget Planning tests, `pip check`, and all 49 regression tests passed. Planning-only and full Chrome smoke, Data readiness, and Decision Insights passed sequentially. The focused PR is pending Product Lead review.


## MVP v1.2 final freeze · 2026-12-06
- Owner re-acceptance confirmed (LGTM). PR #17 merged at `98f424cefe8ab972f1914314d959598e82dff860`, the accepted application-code baseline. Codex verified local HEAD/origin/main, correct serving checkout, restart on port 8512 and actual fresh Chrome input `44.5` after a synthetic fit. The earlier Owner-session `44.5026` did not reproduce; root cause remains unconfirmed. Clean working tree, no code changes during verification.
- Product Lead approved all nine Owner polish items and the final share-only fix. Codex reported 49 passing regression tests, seven targeted tests, pip check, four sequential Chrome workflows; original seven CSVs were checked in PR #16. No independent test rerun by Product Lead. All core gates and math remain frozen. No open blocker in the tested desktop environment. Merchant usability, real-data predictive accuracy, causal lift, profit and production concurrency remain unverified.
- v1.2 is accepted and frozen. Next: Owner-directed v1.3 planning or interview preparation, not feature implementation. Reconcile pending PR #9 with current main and unique decision IDs before merging; planned saturation/adstock visualizations must receive detailed scope and acceptance before development.


## Final interview delivery · 2026-12-06
Owner explicitly deferred v1.3 and ended feature development. v1.2 at application baseline `98f424cefe8ab972f1914314d959598e82dff860` is the final accepted interview demo. See [final delivery guide](docs/final-delivery.md). Future ideas are archived in [inactive planning notes](docs/mvp-v1.3-planning.md); PR #9 is superseded, not to be merged. Next: demo rehearsal and interview discussion, no further development without explicit approval. Documentation-only closeout; no tests rerun or local app action.
