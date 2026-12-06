# MVP v1.2 final integration acceptance

**Status:** Historical integration evidence; Product Lead approved and PR #13 merged. Owner subsequently accepted after polish and share fix; see STATUS for final state. [Current status](../STATUS.md) · [Original record](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/docs/mvp-v1.2-acceptance.md).


Engineering verification on 2026-12-06. The integration branch starts at `1f79e7f0918f092ffc3b970dc1f66f408db62dea`, which includes the Product Lead–approved work packages from PRs #10, #11 and #12. The comparison baseline is accepted v1.1 at `e84bb595d79456178fb13d88f7930c3fba9ee108`. At the time of this run, final Product Lead review and Owner acceptance were pending.

## Approved fine-tuning items

| Item | Result and evidence |
| --- | --- |
| FT-001 | Pass. The Data page uses validated active data for four cards, dates and weeks, and a labeled spend share bar. The synthetic example showed $758,762.45 observed revenue, $161,870.55 included spend, 4.69x and two channels. Search and social shares were 62.0% and 38.0%. The ratio is labeled separately from ROAS. A targeted test checks unavailable ratios for zero and invalid denominators. |
| FT-004 | Pass. Chrome showed a score of 90 for ready data and 58 for the 60-week fixture with four cautioned dimensions. Repeated findings within a dimension count once. The blocked state hides all scores, shows blockers first and offers actions. Chrome verified cautionary admission, recovery, and clearing the assessment on source reset. The readiness unit tests cover all six possible scores and suppression on unavailable data. |
| FT-005 | Pass. Channel Analysis showed all four cards and both central 90% intervals. The built-in fit showed $280,205.83 modeled paid-media revenue ($260,078.75 to $300,709.75) and 1.73x modeled iROAS (1.61x to 1.86x). A targeted test verifies aggregate paid-media draws are divided by included spend within each draw before summarizing. The copy explains the conditional historical meaning. |
| FT-006 | Pass. The channel table showed spend, contribution and modeled iROAS with intervals. Expanding contribution details showed contribution intervals and paid-media share using the within-draw total as denominator. Channel order stayed fixed and the table carries no ranking or spend recommendation. |
| FT-007 | Pass. The merchant fitting chart was absent in Chrome. The original weekly fitted series, interval bounds, USD checks and reconciliation matched v1.1 on the same fitted object. |
| FT-008 | Pass. Readiness and sampling appeared as separate outcomes. Technical diagnostics were collapsed. Chrome verified caution above estimates and the Budget Planning gate. Existing tests cover absent diagnostics, sampler failure, retry and invalidation. |
| FT-009 | Pass. The built-in fit showed one breakdown of modeled component means. The ordinary 60-week upload without promotions omitted that component. The signed fixture showed a promotion contribution of −$20,151.79 in a signed amount table. Unit tests cover invalid and zero totals and intervals extending below zero. Baseline is labeled as a modeled component and explained separately from organic revenue. |
| FT-010 | Pass. Baseline and Proposed bars used actual channel allocations. The numeric budget and four-decimal share input remain the sole inputs. Chrome verified exact reset, zero budget and the one-cent comparison. Planning tests cover full-history fallback and the four-week horizon. |
| FT-011 | Pass. The four-week modeled paid-media revenue delta, relative change and central 90% interval appeared together with a dashed zero reference. Chrome exercised negative, positive, crossing-zero and all-zero intervals, and opened channel details. Targeted tests cover degenerate domains and undefined relative change. Material limitations remained visible. |
| FT-012 | Pass. Decision Insights showed the conclusion, rationale and next step. Chrome covered unavailable, model caution, matching allocations, both directions and inconclusive. Both plans' warnings remained visible when extrapolating. Distinct comparisons with extrapolation retained the hold action. The in-range proposed-favored case offered bounded evaluation. |
| FT-013 | Pass. Desktop review across all pages checked grouping, cents, one-decimal percentages, two-decimal ratios with x, integer counts and four-decimal R-hat. Tests verify unavailable and signed-zero formatting. The one-cent comparison showed the note explaining the use of unrounded endpoints. The existing budget and share input precision was preserved. |

FT-002 remains deferred. FT-003 stays closed with one weekly performance chart, the CSV import and the preview.

## Functional parity against v1.1

`model_fit.py`, `spike.py`, `readiness.py`, `planning.py`, `decision_insights.py`, `requirements.txt` and `requirements-spike.txt` matched accepted v1.1 byte for byte. All original tests and lifecycle checks remain. The report has one approved additive summary for combined modeled iROAS.

Both versions summarized the same real four-chain synthetic fit in an engineering check. Every pre-existing report field matched exactly, including the fitted weekly frame, channel and component summaries, diagnostics and reconciliation error. The maximum absolute draw-by-week reconciliation error was $3.64 × 10⁻¹².

The v1.1 and v1.2 planning views used that same verified response evaluator with rendering stubbed and the actual planning and decision functions wrapped for comparison. Both allocations, both sets of spend-range flags, all posterior summaries and classifier outputs matched exactly for reset, all-search, all-social, 80% search, dual extrapolation, zero budget and a one-cent budget. The historical replay maximum absolute error was $1.36 × 10⁻¹².

| Built-in sample, $7,102.85 budget | Mean change and central 90% interval | Decision |
| --- | --- | --- |
| 100% search | −$522.09 (−$1,049.90 to $4.80) | Inconclusive. Proposed social spend warning remains visible. |
| 0% search | −$5,651.39 (−$6,302.21 to −$5,017.58) | Baseline favored. Hold because of extrapolation. |
| 80% search | $628.93 ($382.61 to $874.91) | Proposed favored. Candidate for bounded evaluation. |

## Final checks

The existing pinned Python 3.12.6 environment on the Apple M2 Mac running macOS 14.6.1 passed `pip check` and all 45 tests in 1.543 s with zero skips. Installed Google Chrome ran all four workflows sequentially using synthetic fixtures.

| Workflow | Integrated coverage |
| --- | --- |
| Readiness | Ready, cautions, blocked, mixed blockers and cautions, preview, recovery and source reset. |
| Planning-only smoke | Real sample fit, zero and one-cent budgets, share precision, exact reset, retained fit, replay and invalid replacement. |
| Decision Insights | Two real fits, paired outcomes, both plans' warnings, action override, valid replacement, blocked comparison and invalidation. The 56-week replacement recorded 86 divergences, max R-hat 1.1591 and min bulk ESS 17.24. |
| Full smoke | Four real fits. The sample fit and report took 6.88 s with 0 divergences, max R-hat 1.0050 and min bulk ESS 1,046.81. The sample and three valid synthetic uploads covered sorting, optional and signed promotion effects, analysis reuse, missing-column invalidation and sample recovery. |

## Desktop visual review

At 1440 px desktop width, the landing, Data, Channel Analysis and Budget Planning captures were reviewed for readable amounts and labels, consistent hierarchy, and visibility of material warnings. Paid search uses blue and paid social uses ochre wherever the channel colors encode spend. Data readiness, sampling quality and extrapolation remain visually distinct and carry explicit text. The final changes enlarged the readiness score digits, aligned the five desktop badges (all five at the same vertical position in Chrome), replaced the emoji with an accessible blocked glyph, used neutral slate for the interval and mean, and increased the contrast and weight of the dashed zero reference. The chart domain, interval values and quality states were preserved.

- **Data** · [Source selection](screenshots/mvp-v1.2/01-source-selection.png), [Ready](screenshots/mvp-v1.2/02-ready.png), [Ready with cautions](screenshots/mvp-v1.2/03-ready-with-cautions.png), [Blocked](screenshots/mvp-v1.2/04-blocked.png)
- **Channel Analysis** · [Summary](screenshots/mvp-v1.2/05-channel-analysis.png), [Expanded diagnostics and channel details](screenshots/mvp-v1.2/06-channel-details.png), [Signed breakdown](screenshots/mvp-v1.2/07-signed-breakdown.png), [Sampling caution](screenshots/mvp-v1.2/08-channel-sampling-caution.png)
- **Budget Planning** · [Identical plans](screenshots/mvp-v1.2/09-identical.png), [Inconclusive](screenshots/mvp-v1.2/10-inconclusive.png), [Baseline favored and channel results](screenshots/mvp-v1.2/11-baseline-favored.png), [Proposed favored](screenshots/mvp-v1.2/12-proposed-favored.png), [Both plans extrapolate](screenshots/mvp-v1.2/13-both-plans-extrapolate.png), [Zero budget](screenshots/mvp-v1.2/14-zero-budget.png), [Cent-rounding boundary](screenshots/mvp-v1.2/15-cent-rounding.png), [Comparison blocked](screenshots/mvp-v1.2/16-model-caution.png)

## Reproduce

Use the pinned app and separate Playwright environments from the [README](../README.md). Run these from the repository root.

```sh
python -m pip check
python -m unittest discover -s tests -v
python spike.py --data-only synthetic_weekly.csv
python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8525
```

In a second shell, run each workflow after the previous one completes.

```sh
export MMM_APP_URL=http://127.0.0.1:8525
MMM_READINESS_SCREENSHOTS=.spike-cache/v1.2-acceptance/readiness .spike-cache/browser/bin/python tools/browser_readiness.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/v1.2-acceptance/planning .spike-cache/browser/bin/python tools/browser_smoke.py --planning
MMM_DECISION_SCREENSHOTS=.spike-cache/v1.2-acceptance/decision .spike-cache/browser/bin/python tools/browser_decision_insights.py
MMM_SMOKE_SCREENSHOTS=.spike-cache/v1.2-acceptance/full .spike-cache/browser/bin/python tools/browser_smoke.py
```

## Limitations and handoff

No open engineering blocker on the tested desktop environment. Fit times and diagnostics can vary. This is synthetic, desktop-only verification. Merchant usability, predictive accuracy on real data, causal lift and realized profit remain unverified. Final Product Lead review and Owner acceptance have since passed; see current STATUS.
