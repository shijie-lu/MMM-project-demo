# Milestone 2 — Merchant-facing data onboarding and UI foundation

## Goal
Create the first usable Streamlit product interface, allowing a merchant to load data and understand whether it is suitable for MMM. Preserve the verified spike. No fit or simulated results in this milestone.

## Product design
- Attribuly-inspired analytics SaaS appearance: restrained white/light neutral surfaces, compact sidebar, clear typography, consistent spacing, accessible status indicators. Independent prototype; do not claim official branding.
- Navigation: Data, Channel Analysis, Budget Planning. Data is functional; other pages are explicitly marked upcoming with useful empty states, not fake metrics.
- Default landing: MMM title, short explanation of what it does, sample-data and CSV-upload choices. Synthetic example should be one click, prominently labeled.
- After import: data source, date range, number of weeks, total revenue, spend by channel, time-series chart, schema preview (collapsible), readiness findings and a clear next-step action. Use meaningful currency and dates.
- Explain each blocking error in merchant language, with actionable fixes. Distinguish warnings from blockers. Do not equate passing checks with causal reliability.
- Use canonical schema for v0: date (Monday-start weekly dates), revenue, search_spend, social_spend; promo optional numeric control. Provide downloadable sample/template. Document that these are v0 constraints, not universal MMM requirements.
- Require unique weekly dates, no gaps, finite nonnegative revenue/spend, numeric control when provided, and >= 52 observations for this prototype. Sort unordered rows with visible notice. Reject duplicate/missing weeks; do not silently impute or aggregate. Warn for history under 78 weeks, zero/low channel variation, high absolute spend correlation (>=0.85), missing optional promo, and data quality limits; constant/zero spend channels block fitting. Thresholds are heuristic demo policy, not guarantees.
- Dataset change invalidates previous model/results state. Do not expose sensitive data in logs or commit uploaded data.
- Use responsive built-in Streamlit components, minimal custom CSS. Keep model layer separate from UI. Do not reimplement the verified spike or train automatically on page reruns.
- Resolve and pin Streamlit dependencies with existing stack; report conflicts, do not blindly upgrade working model packages.

## Acceptance criteria
1. Fresh setup starts app with documented command; existing spike tests still pass.
2. Sample loads successfully, clearly marked synthetic, and displays correct computed totals and trends.
3. CSV upload validates canonical schema and displays helpful errors for missing columns, malformed dates, duplicates, gaps, invalid numeric values, negative spend and short history.
4. Readiness warnings distinguish low variation, correlation and optional controls; no unsupported causal claims.
5. Unit tests cover valid dataset and edge cases; test actual UI flow with available tools, including valid/invalid import and dataset change. Record actual results and screenshots if feasible.
6. No placeholder numbers that look like model results, no enabled misleading fit/optimization actions.
7. README documents installation, run, sample schema, limitations, tests; STATUS.md records actual evidence.
8. Work on new branch from current main and open PR. Do not merge.

## Deferred
Real fit integration, posterior summaries and contribution visualization (Milestone 3), budget comparison (Milestone 4).

## Visual fidelity requirement (owner update)
Treat MMM as a new module within the existing Attribuly analytics product, not a standalone generic Streamlit dashboard. Before UI implementation, inspect public product UI screenshots and help-center walkthroughs at https://apps.shopify.com/attribuly and https://support.attribuly.com/; use https://attribuly.com/product/attribution/ and https://attribuly.com/features/mmm/ as secondary references for terminology and positioning. Prefer actual application screenshots over marketing website styling. Record reference URLs, observed patterns and any unverified assumptions in DESIGN.md. If public screenshots are unavailable, use a restrained approximation and explicitly say so; do not invent brand tokens. Match observed navigation grouping, typography, spacing, colors, card/table/chart treatment, button hierarchy and terminology as closely as practical. Keep MMM's Data / Channel Analysis / Budget Planning journey inside a coherent product shell. Use Streamlit theme configuration and minimal maintainable CSS; avoid framework-default appearance where feasible, without sacrificing functional accessibility or introducing fragile hacks. Do not copy proprietary assets or imply official endorsement. Include desktop screenshots in the PR and a brief comparison against the references. Apply the same design system in later milestones.
