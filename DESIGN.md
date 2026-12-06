# Product design — accepted v1.2

Independent analytics prototype, not official Attribuly UI. Read [PRD](PRD.md) for scope and [final screenshots](docs/mvp-v1.2-owner-polish-acceptance.md#desktop-screenshots) for actual UI.

## Merchant information principles

Intuitive, trust-calibrated, relevant to business decisions, actionable and risk-aware. Minimize cognitive load. Group related information into semantic blocks; avoid unnecessary nesting. Keep warnings visible and technical detail collapsed. Use text alongside status colors. No causal claims from observational estimates.

## Workspace and page hierarchy

- Persistent neutral sidebar: Data, Channel Analysis, Budget Planning; active source and breadcrumb.
- Pale borders, restrained green accent, clear type and consistent spacing; Search blue and Social amber. Streamlit theme plus scoped styles; no proprietary assets.
- Data: observed totals, spend allocation, weekly preview, readiness block with score for eligible data and concrete Problem / How to fix for blockers and cautions.
- Channel Analysis: separate readiness/sampling statuses in one block, four summary metrics, contribution table, revenue breakdown with signed fallback, separate collapsed Model Assumptions and Advanced Model Settings. Merchant fitting chart removed; engineering evidence retained.
- Budget Planning: inputs grouped, one-decimal share and symmetric steps, exact reset; allocation blocks, prominent range warnings, modeled difference with neutral interval marks and labeled directional shading; concise Decision Insights, collapsed guidance/details.

## Formatting and interaction

Currency uses grouping and cents on readouts; percentage one decimal, ratios two decimals, count/score integer, diagnostics retain precision. Native budget field remains ungrouped with adjacent formatted readout. No rounding on display, no slider, no automatic fitting or spend execution. [Technical reference](docs/technical-reference.md) describes exact behavior.

## Public design references (historical inspection)

[Attribution-all help](https://support.attribuly.com/en/articles/9005651-attribution-all), [channel walkthrough](https://app.arcade.software/share/pLMeMY5MiVtfN3ZJkrw7), [Shopify listing](https://apps.shopify.com/attribuly), [attribution product](https://attribuly.com/product/attribution/), [MMM offering](https://attribuly.com/features/mmm/). Public attribution walkthroughs informed neutral navigation, green active item, compact reporting and chart/table structure. Actual private MMM screens, theme tokens and navigation remain unverified; the layout is an approximation.

[Original design reference and observations](https://github.com/shijie-lu/MMM-project-demo/blob/16e5bc81add7eccab7a1d39e0df0313c71262664/DESIGN.md).
