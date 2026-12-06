# Interview demo guide

## Goal
Demonstrate product judgment, independent delivery with AI, and a realistic understanding of MMM. Do not imply official Attribuly access or production readiness.

## Suggested 6–8 minute flow
1. 30–60 sec: Positioning. "I treated this as a greenfield MMM assignment inside Attribuly. I focused on the merchant's budget decision, rather than building another statistical dashboard."
2. 1 min: Data. Open a fresh local app, load the clearly labeled synthetic store. Show observed revenue, included ad spend, and the paid search and paid social split. Explain that the revenue-to-spend ratio uses total store revenue. Open **How readiness is scored** to explain the five input dimensions and why technical readiness cannot guarantee stable sampling or causal identification. Show CSV template if useful.
3. 1–2 min: Channel Analysis. Explicitly run real Bayesian fit; explain aggregate data, adstock, saturation and uncertainty while it runs. Show data readiness and sampling separately, then read the paid-media revenue and modeled iROAS cards with their intervals. Open the channel contribution details, show the modeled revenue breakdown, and expand **Model Assumptions** or **Technical diagnostics** if asked. Explain that historical modeled contribution per dollar is conditional on the inputs and assumptions.
4. 2 min: Budget Planning. Keep the default four-week budget and set proposed search share to 100%. Compare the Baseline and Proposed allocation bars, then show the modeled change against the dashed zero reference and read the proposed social spend warning. Set search to 0% to show how the interpretation changes when the interval excludes zero. Open **Channel results** for the detailed estimates. Reset and return to Channel Analysis to show the retained fit.
5. 1 min: Scope and roadmap. Explain why no live integrations, auto-execution or advanced model calibration in MVP. Present next validation steps with real merchants and experiment calibration.
6. 30 sec: Engineering delivery. Show private GitHub history, PRs, tests, product docs and agent handoff; explain personal ownership of decisions, ChatGPT product/research support, and Codex implementation honestly. No claim that the user personally wrote all code.

## Demo checklist
- Confirm the commit accepted for the demo, a clean checkout and the pinned environment. The [Owner polish evidence](docs/mvp-v1.2-owner-polish-acceptance.md) is ready for Product Lead review before Owner re-acceptance.
- Start the app and rehearse the one-fit flow in README.md. Use the [Owner polish captures](docs/mvp-v1.2-owner-polish-acceptance.md#desktop-screenshots) for the ready, cautious and blocked CSV walkthrough.
- Use actual screenshots and latest verified metrics, no placeholder numbers.
- If fit fails, show clearly dated previously captured synthetic evidence, not fake live results.
- Have concise architecture, assumptions, model quality and known limitations ready.
- Avoid showing credentials, private merchant data or irrelevant local files.

## Likely interview questions
**Why MMM when attribution already exists?** Attribution is valuable for touchpoint-level visibility; MMM adds aggregate response and scenario analysis under explicit assumptions, not an automatic replacement.
**Why this MVP?** Complete the essential data-to-decision journey, validate model integration early, and defer expensive/risky features until usefulness and reliability are demonstrated.
**How do you know the model works?** Synthetic generator with known structure, real sampling, diagnostic and accounting tests, reproducible environment, browser flow. These support implementation correctness, not proven merchant-level causal accuracy.
**What if model fit looks good but channels are correlated?** Data and diagnostic checks flag risks, but identification requires variation, controls, domain knowledge and ideally experimental evidence. Avoid confident allocation recommendations in weakly identified cases.
**What would you build next?** Validate with a small set of consenting merchants, determine actual data coverage and decisions, add data integrations and calibrated priors/experiments, assess out-of-sample and decision quality, then consider constrained optimization and operational automation.
**Why Streamlit?** Fast, maintainable local prototype on Python statistical stack; not a commitment to production UI architecture. Use evidence from MVP to define integration into existing product.
**What did AI do versus you?** Describe actual division of labor and personal decisions. Owner approved goal and design direction; ChatGPT researched/spec'd/reviewed; Codex implemented and tested. Discuss assumptions and tradeoffs you can explain yourself.

## Proposed production roadmap (hypotheses)
- Discovery: interview growth managers, verify existing product/integration contracts and data availability; measure time-to-first-useful-analysis and decision comprehension.
- Pilot: consented merchant data, data quality workflows, controls and seasonality, prior sensitivity, backtesting and lift-test calibration; quantify failure rates and decision uncertainty.
- Productization: secure multi-tenant data connections, background job execution, model versioning/reproducibility, monitoring, user education.
- Expansion: constrained budget optimization, experimentation workflow, appropriate attribution comparisons, contribution-margin objectives only with reliable cost data. Automated execution only after validation and explicit approval.

## Current evidence and caveats
The final acceptance run uses the built-in synthetic store. Use [STATUS.md](STATUS.md) for measured results and [the screenshot gallery](docs/screenshots/) for fallback evidence. The demo measures model behavior on synthetic data. Real merchant performance and causal calibration require separate evidence.
