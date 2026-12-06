"""Exercise Decision Insights in Chrome using only synthetic data and real fits."""

import csv
import io
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main():
    screens = Path(os.getenv("MMM_DECISION_SCREENSHOTS", "docs/screenshots/decision-insights"))
    screens.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        page.goto(os.getenv("MMM_APP_URL", "http://127.0.0.1:8514"))
        run_workflow(page, screens)


def run_workflow(page, screens):
    def button(name):
        return page.get_by_role("button", name=name, exact=True)

    def heading(name):
        return page.get_by_role("heading", name=name, exact=True)

    def expect_text(fragment):
        expect(page.get_by_text(fragment, exact=False)).to_be_visible()

    def capture(name):
        heading("Decision Insights").evaluate("(el) => el.scrollIntoView({block: 'start'})")
        page.wait_for_timeout(350)  # Let the Streamlit expander finish opening.
        page.screenshot(path=screens / f"{name}.png", animations="disabled")

    def fit(label):
        button("Run analysis").click()
        status = page.get_by_text("Analysis completed in", exact=False)
        expect(status).to_be_visible(timeout=180000)
        expect(heading("Channel contribution")).to_be_visible()
        toggle = page.get_by_text("Technical diagnostics", exact=True)
        toggle.click()
        panel = page.get_by_test_id("stExpander").filter(has=toggle)
        diagnostics = panel.get_by_test_id("stMetricValue")
        expect(diagnostics).to_have_count(3)
        quality = diagnostics.all_text_contents()
        toggle.click()
        print(label, status.inner_text(), "diagnostics", quality, flush=True)
        return status.inner_text(), [float(value.replace(",", "")) for value in quality]

    def edit(label, value):
        spinbutton = page.get_by_role("spinbutton", name=label)
        spinbutton.fill(str(value))
        spinbutton.press("Enter")

    def scenario(share, summary):
        edit("Proposed search share (%)", share)
        expect_text(summary)
        change = page.get_by_text("Combined modeled change", exact=False).inner_text()
        paired = page.get_by_role("row").filter(has_text="Combined").get_by_role("cell").last.inner_text()
        assert paired in change, (paired, change)
        print(f"{share}% search: {summary}. {change}", flush=True)

    button("Load synthetic example").click()
    button("View Channel Analysis").click()
    status, _ = fit("Built-in 78-week synthetic example")
    button("Budget Planning").click()
    expect_text("No allocation change")
    scenario(100, "Inconclusive")
    expect_text("Proposed plan: Social weekly spend is outside")
    expect_text("Keep spend decisions on hold.")
    capture("inconclusive")
    scenario(0, "Plan A favored by model")
    expect_text("Keep spend decisions on hold.")
    capture("plan-a-favored")
    scenario(80, "Plan B favored by model")
    expect_text("candidate for a bounded evaluation")
    page.get_by_text("Verification Guidance", exact=True).click()
    expect_text("minimum meaningful effect")
    capture("plan-b-favored")
    edit("Four-week budget (USD)", 100000)
    expect_text("Baseline plan: Search weekly spend is outside")
    expect_text("Proposed plan: Social weekly spend is outside")
    expect_text("Keep spend decisions on hold.")
    capture("both-plans-extrapolate")
    button("Reset to baseline").click()
    expect_text("No allocation change")
    button("Channel Analysis").click()
    expect(page.get_by_text(status, exact=True)).to_be_visible()
    button("Data").click()
    button("Change data source").click()
    button("Upload a CSV").click()

    # Short synthetic history to exercise the existing diagnostic gate.
    with Path("synthetic_weekly.csv").open() as fixture:
        rows = list(csv.DictReader(fixture))[:56]
    payload = io.StringIO()
    writer = csv.DictWriter(
        payload, fieldnames=["date", "revenue", "search_spend", "social_spend"], extrasaction="ignore"
    )
    writer.writeheader()
    for row in rows:
        row["revenue"] = round(float(row["revenue"]) * 1.15, 2)
        writer.writerow(row)
    uploader = page.locator('input[type="file"]')
    uploader.set_input_files({
        "name": "synthetic-no-promo.csv", "mimeType": "text/csv", "buffer": payload.getvalue().encode(),
    })
    expect_text("Promotion control is missing")
    button("Budget Planning").click()
    expect_text("Assessment unavailable")
    expect(page.get_by_text("Combined modeled change", exact=False)).to_have_count(0)
    button("Open Channel Analysis").click()
    _, (divergences, rhat, ess) = fit("Replacement synthetic CSV")
    if divergences != 0 or rhat > 1.01 or ess < 400:
        expect_text("Model quality needs review.")
        expect_text("Budget Planning blocks comparisons for this fit.")
        expect_text("Ready with Cautions")
        heading("Channel Analysis").evaluate("(el) => el.scrollIntoView({block: 'start'})")
        page.screenshot(path=screens / "channel-analysis-caution.png", animations="disabled")
    button("Budget Planning").click()
    if divergences != 0 or rhat > 1.01 or ess < 400:
        expect_text("Model caution")
        expect_text("resolve the diagnostic issues")
        expect(page.get_by_text("Combined modeled change", exact=False)).to_have_count(0)
        capture("model-caution")
    else:
        expect_text("No allocation change")
        print("Replacement sampling diagnostics passed this run.", flush=True)
    button("Data").click()
    uploader.set_input_files({
        "name": "synthetic-invalid.csv", "mimeType": "text/csv", "buffer": b"date,revenue\n2025-01-06,100\n",
    })
    expect_text("Add the required columns:")
    button("Budget Planning").click()
    expect_text("Assessment unavailable")
    expect(page.get_by_text("Combined modeled change", exact=False)).to_have_count(0)
    print("PASS: paired outputs, risk, reset, retained fit and valid/invalid replacement", flush=True)


if __name__ == "__main__":
    main()
