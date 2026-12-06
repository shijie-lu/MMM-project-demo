# Marketing Mix Modeling in the analytics workspace

## Public references inspected

The help center groups reporting into Attribution and task-specific views. Its linked channel walkthrough shows a narrow neutral left rail with an expanded report family and green active accent. The report uses a white top strip, compact dark sans-serif labels, pale borders, a table with right-aligned monetary amounts and a separately framed chart. These observations come from a public walkthrough of the attribution report. [Attribution-all guide](https://support.attribuly.com/en/articles/9005651-attribution-all) · [Channel walkthrough](https://app.arcade.software/share/pLMeMY5MiVtfN3ZJkrw7)

The Shopify listing's multi-touch gallery image uses green for the customer journey and labels interactions by channel. It is an explanatory illustration. The report walkthrough supplied the layout reference. [Shopify listing and image gallery](https://apps.shopify.com/attribuly)

The product pages distinguish channel attribution from aggregate marketing mix modeling and use weekly reporting, contribution and budget terminology. This prototype uses those terms and displays observed revenue and spend during onboarding. [Attribution product](https://attribuly.com/product/attribution/) · [MMM offering](https://attribuly.com/features/mmm/)

## Application decisions

- Group Data, Channel Analysis and Budget Planning under Marketing Mix Modeling in one persistent analytics sidebar. Keep the current data source visible across pages. A breadcrumb locates each page within the module.
- Use a pale rail, dark type, a muted green active item, a stronger green primary action and outlined secondary actions. Bordered summary cells and a separately framed trend chart follow the report structure. Native preview tables support inspecting the underlying weekly figures.
- Readiness messages include the condition and corrective action. The sample and upcoming pages carry explicit text labels. Data navigation never starts a fit.
- Keep theme choices in the Streamlit configuration. Component-specific styling is scoped to named containers. Later milestones can reuse the shell, source label, chart colors and status hierarchy.

## Channel Analysis

The report puts the source, date range, data readiness and sampling outcome above four KPI cards. The two modeled cards display central 90% posterior intervals. The channel table keeps iROAS intervals visible and exposes modeled revenue intervals and paid-media share in an expander. The modeled revenue breakdown uses one proportion bar for nonnegative component estimates and a signed table when a component is negative, its interval crosses zero, or shares are undefined. Engineering keeps the weekly fit and reconciliation. A sampling caution appears above the estimates when diagnostics fail or are unavailable. Technical diagnostics and model assumptions are collapsed.

## Fidelity limits

The public material shows attribution reports from a particular release. The private application, official theme tokens and exact MMM navigation placement were unavailable for comparison. Typography, colors, spacing and the three-page arrangement are prototype choices. The shell identifies the independent prototype and uses original controls and charts. It omits account actions, integrations and report selectors outside the demo scope.

[Desktop screenshots of the implemented flows](docs/screenshots/)

## Budget Planning

The numeric four-week budget and proposed search share sit above the Baseline and Proposed allocations. The bars use the same channel colors as the Data page and display actual cent-rounded shares. Range warnings sit above the modeled paid-media revenue change. A single chart shows the paired mean and central 90% interval against zero. Decision Insights gives the conclusion, its basis and the next step. Channel results, verification guidance and scenario assumptions remain available in expanders.
