# Project status — v1.2.9 development branch

**Release candidate on `feature/v1.2.9`.** Main remains frozen at v1.2, accepted by Owner and Product Lead on 2026-12-06. D022 authorized v1.2.9 development. v1.3 remains deferred.

- Accepted application baseline: [98f424c](https://github.com/shijie-lu/MMM-project-demo/commit/98f424cefe8ab972f1914314d959598e82dff860). Later documentation changes do not change runtime.
- Local app: http://127.0.0.1:8512. Codex verified the correct checkout and fresh Chrome share display `44.5` at the accepted baseline. Earlier four-decimal display did not reproduce; cause unknown. The M1 kickoff checkout matched the accepted runtime.
- 11 FT and nine OA refinements accepted. Latest reported 49 regression tests, seven targeted tests, pip check and four sequential Chrome workflows passed. Seven original CSV cases verified in PR #16. Same-fit parity for previous report fields and seven planning scenarios; model, validator, planner, decision classifier and dependency pins unchanged.
- No known engineering blocker in tested desktop Chrome on Apple M2/Python 3.12.6. Merchant usability, real-data predictive accuracy, causal lift, profit, production concurrency and other environments remain unverified. Codex ran tests; Product Lead reviewed evidence without independent rerun.

## v1.2.9 M1 handoff

The Product Lead approved M1 at `fee6fb5` on 2026-12-06, as confirmed by the Owner. The clean development checkout started at `3557ff0` and matched the accepted v1.2 runtime. Baseline pip check and all 49 tests passed. The completed M1 suite passed all 61 tests. The synthetic real-fit benchmark met both warm latency targets, and seven same-fit manual comparisons matched the accepted evaluator exactly.

M1 delivers the shared response evaluator, marginal iROAS, saturation and adstock summaries, and constrained exact-cent search with joint-support screening. See the [M1 engineering acceptance report](docs/acceptance.md#v129-m1-engineering-acceptance) and [technical reference](docs/technical-reference.md#v129-m1-calculation-layer). That review authorized M2 product integration.

## v1.2.9 M2 handoff

M2 integrates all six approved features into the existing pages. It uses the M1 verified evaluator, keeps applied candidate cents separate from the editable share, and withholds action advice when support or uncertainty gates fail. All 68 tests passed with zero skips. See the [M2 engineering acceptance report](docs/acceptance.md#v129-m2-engineering-acceptance) for the actual sequential Chrome results and screenshots. The Product Lead approved M2 at `412d78e` before M3.

## Product Lead M2 review and M3 handoff

M2 approved for M3 at `412d78e13eaa921a0822d7fe28024e4a0f5137ee` on 2026-12-06. Static review of integration code, tests, browser workflow and reported evidence; no independent runtime rerun or visual inspection of screenshot binaries. D024 accepted. Reported 68 tests and five Chrome workflows passed. Static type checker unavailable; not an existing release gate. M3 authorized under D022: rerun all regression checks and seven original Owner CSVs, benchmark warm search, verify all AC01–AC10 including blocked/unsupported/inconclusive states, exact-cent and lifecycle behavior, and check that model-favored wording cannot obscure hold-action guidance. Verify manual comparison outside search limits is clearly distinguished from actionable advice; check no-op, constraint changes and source replacement. Fix material defects within scope and rerun affected checks. No new features/dependencies. Prepare release evidence and Owner walkthrough; no merge or final release acceptance until separate approval.

## v1.2.9 M3 release candidate

Release validation on `feature/v1.2.9` is complete. Seventy tests, pip check, five sequential Chrome workflows, all seven original synthetic Owner CSV cases, and the ten-run warm optimization benchmark passed. Decision Insights now leads with a hold when either plan is outside the applicable limits, while retaining the modeled result for comparison. See the [release validation report](docs/acceptance.md#v129-m3-release-validation) for AC01–AC10, actual diagnostics and timing, and the Owner walkthrough.

Product Lead release review and Owner Acceptance are pending. The accepted `main` remains at v1.2.

## Product Lead M3 review

M3 engineering acceptance approved at `eaf4b1eeeba6a4cde9f0b439d44a54d597648603` on 2026-12-06 after static review of the M3 code and test diffs, D025 and AC01–AC10 evidence. D025 accepted: hold-first guidance and both-plan share checks preserve manual numerical comparisons. Reported 70 tests, pip check, five sequential Chrome workflows, seven original synthetic CSVs and warm-search benchmark passed; AC10 Owner walkthrough remains pending. No independent runtime rerun or screenshot visual inspection by Product Lead. Standalone type checker unavailable, not a release gate; real merchant usability, causal lift and production validation remain unverified. No new feature work authorized. Owner should review the candidate using the acceptance walkthrough; actual fitted values may vary, so verify exact cents against the live candidate rather than insisting on historical example dollars. Main remains frozen at v1.2; no merge until explicit Owner acceptance and authorization.


## Owner walkthrough — final UI polish authorized

2026-12-07: Owner completed the UI walkthrough and reported all five functional checks passed (constraints, candidate invalidation, manual override, risk guardrails, reset). AC10 functional walkthrough complete; final visual acceptance pending after polish. D026 authorizes the seven bounded [UI polish items](docs/acceptance.md#frozen-final-ui-polish-scope-d026). Codex may implement on `feature/v1.2.9` only, then provide full regression and browser evidence. Product Lead review and Owner final acceptance are required before any merge. No independent Product Lead runtime rerun. No v1.3 development, no new features or dependencies, and no main changes authorized.

## v1.2.9 final UI polish handoff

Implemented OA-129-001 through OA-129-007 under D026. Release calculations, model and decision logic match the approved baseline. See the [final UI polish verification](docs/acceptance.md#final-ui-polish-verification) for the full regression, Chrome, original CSV, numerical parity and benchmark evidence. Product Lead review and final Owner visual acceptance are pending. Main remains frozen.

## Product Lead final UI polish review

2026-12-07: Product Lead approves final UI polish at `01fb175da495ccf934fb29eb12b823aa97bae344` for final Owner visual acceptance. Reviewed actual application and unit-test diffs against all seven D026 requirements, current rendering/state paths and the [final verification report](docs/acceptance.md#final-ui-polish-verification). Application changes confined to budget_view.py and channel_view.py; model, planning arithmetic, optimizer, decision classifier, validator and dependency pins unchanged. Applied candidate compact presentation retains scenario support warnings and risk-first decision logic. Codex reports 70 tests, pip check, five sequential Chrome workflows, seven original CSV cases, exact same-fit parity and ten warm searches (median 0.335 s, max 0.342 s). No blocking engineering issue identified in static review. Product Lead did not independently rerun tests or visually inspect screenshot binaries. Synthetic desktop evidence only; real merchant, causal, production and narrow-screen validation remain unverified. Main verified unchanged at fcae997; feature head verified at 01fb175 before this documentation update. Owner final visual acceptance and explicit merge authorization remain pending. No additional feature work or merge authorized.
