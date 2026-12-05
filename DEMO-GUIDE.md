# Interview demo guide — draft until final acceptance

## Goal
Demonstrate product judgment, independent delivery with AI, and a realistic understanding of MMM. Do not imply official Attribuly access or production readiness.

## Suggested 6–8 minute flow
1. 30–60 sec: Positioning. "I treated this as a greenfield MMM assignment inside Attribuly. I focused on the merchant's budget decision, rather than building another statistical dashboard."
2. 1 min: Data. Open a fresh local app, load the clearly labeled synthetic store. Explain weekly spend/revenue inputs, readiness checks and why clean data does not guarantee identifiability. Show CSV template if useful.
3. 1–2 min: Channel Analysis. Explicitly run real Bayesian fit; explain aggregate data, adstock, saturation and uncertainty while it runs. Show observed vs fitted, historical paid media contribution, channel metrics and quality diagnostics. Avoid saying this proves causality.
4. 2 min: Budget Planning (only once M4 passes). Compare baseline and alternate allocation at the same budget over four weeks. Explain conditional paired difference, range warnings, uncertainty and whether the model supports a directional conclusion. Do not claim optimizer capability unless implemented and validated.
5. 1 min: Scope and roadmap. Explain why no live integrations, auto-execution or advanced model calibration in MVP. Present next validation steps with real merchants and experiment calibration.
6. 30 sec: Engineering delivery. Show private GitHub history, PRs, tests, product docs and agent handoff; explain personal ownership of decisions, ChatGPT product/research support, and Codex implementation honestly. No claim that the user personally wrote all code.

## Demo checklist
- Confirm final accepted commit, clean checkout and reproducible pinned environment.
- Start local app; run fresh synthetic flow and a second valid/invalid data flow before meeting.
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
M1/M2 merged. M3 progress reported by Codex but not yet reviewed or merged when this draft was written. M4 not implemented. Replace any planned capability with actual verified evidence before delivery. No internal Attribuly product access or merchant interviews. No claim of measured commercial impact.
