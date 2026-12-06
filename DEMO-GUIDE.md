# Interview demo guide — v1.2

Accepted, frozen independent prototype. Aim for a 6–8 minute demonstration of product judgment and delivery, not a statistics lecture. [Delivery index](docs/final-delivery.md).

## Demo sequence

1. **Positioning (30–60s):** focus on a merchant's cross-channel budget decision, not another dashboard. MMM complements attribution and experiments.
2. **Data (1 min):** load synthetic example; show observed totals, spend mix, readiness score and blocker/caution distinction. Revenue/spend ratio is not ROAS.
3. **Channel Analysis (1–2 min):** run real fit; explain carryover, saturation and uncertainty. Show separate readiness/sampling states, modeled iROAS, channel contribution and revenue breakdown. Expand assumptions or diagnostics only if useful.
4. **Budget Planning (2 min):** keep default budget $7,102.85; change search share to 80% (historical mean +$628.93, 90% interval $382.61–$874.91), then 100% (historical −$522.09, interval −$1,049.90 to +$4.80 and extrapolation). Explain model preference is not an instruction. Reset to exact baseline, return to analysis to show retained fit.
5. **Risk (optional):** upload original CSV 06 for actionable missing-column blocker, or CSV 03 for sampling gate if actual diagnostics fail. Do not assume identical fit outcome. CSV 02 took ~42s; avoid fitting it live unless useful.
6. **Wrap (1 min):** scope choices, validation roadmap and honest AI division of labor: Owner defined/approved decisions, ChatGPT research/spec/review, Codex implementation/test.

Numbers above are recorded synthetic evidence, not guaranteed live results. Use actual displayed outcomes. If live fit fails, show dated synthetic screenshots openly.

## Before the meeting

Confirm clean checkout, accepted runtime, pinned environment and fresh Chrome session on port 8512. Rehearse one fit, edits and reset. No credentials/private files on screen. Use [README](README.md) for commands, [final screenshots](docs/mvp-v1.2-owner-polish-acceptance.md#desktop-screenshots), [fixtures](tests/fixtures/owner-csv/README.md) and [STATUS](STATUS.md).

## Talking points

- Why MMM: aggregate response and what-if decisions; counterfactual not directly observed.
- Why this MVP: complete one safe journey, prove core integration early, defer optimizer/production architecture.
- How verified: real synthetic fits, diagnostics, accounting/replay tests, pinned environment, browser paths; not merchant-level causal validation.
- Why Streamlit: fast Python prototype, not production architecture commitment.
- Next: consented merchant discovery/data, holdouts and calibration, measured business decisions; then consider integrations and constrained optimization. [Strategy](PRODUCT-STRATEGY.md) and [inactive v1.3](docs/mvp-v1.3-planning.md).

[Historical demo guide](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/DEMO-GUIDE.md).
