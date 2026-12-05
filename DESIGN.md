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

The report keeps the source and date range above three period totals. A compact channel table pairs each estimate with its 90% credible interval and labels the denominator. The weekly chart uses blue for observed revenue and green for fitted revenue, with a shaded interval around the fitted mean. The breakdown and sampling diagnostics remain visible below it. A caution appears above the estimates whenever a diagnostic fails or is unavailable. Detailed settings and assumptions are collapsed.

## Fidelity limits

The public material shows attribution reports from a particular release. The private application, official theme tokens and exact MMM navigation placement were unavailable for comparison. Typography, colors, spacing and the three-page arrangement are prototype choices. The shell identifies the independent prototype and uses original controls and charts. It omits account actions, integrations and report selectors outside the demo scope.

[Desktop screenshots of the implemented flows](docs/screenshots/)
