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
        viewport = page.viewport_size
        main = page.get_by_role("main")
        height = main.evaluate("(el) => el.scrollHeight")
        page.set_viewport_size({"width": viewport["width"], "height": max(height, viewport["height"])})
        page.mouse.move(0, 0)
        main.evaluate("(el) => el.scrollTo(0, 0)")
        page.wait_for_timeout(350)
        page.screenshot(path=screens / f"{name}.png", animations="disabled")
        page.set_viewport_size(viewport)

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

    result = page.locator(".st-key-scenario_result")

    def scenario(share, summary, evidence):
        edit("Proposed search share (%)", share)
        expect_text(summary)
        expect_text(evidence)
        details = page.get_by_text("Channel results", exact=True)
        details.click()
        paired = page.get_by_role("row").filter(has_text="Combined").get_by_role("cell").last
        mean = result.locator(".st-key-scenario_change").get_by_test_id("stMetricValue").inner_text()
        interval = result.locator(".st-key-scenario_change").get_by_text("Central 90% interval", exact=False).inner_text()
        bounds = interval.split(" · ")[-1].replace(" to ", " – ")
        expect(paired).to_have_text(f"{mean} ({bounds})")
        relative = result.get_by_text("Relative to Baseline", exact=False).inner_text().split(" · ")[-1]
        print(f"{share}% search: {summary}. Combined modeled change {paired.inner_text()} · {relative} of baseline modeled media revenue.", flush=True)
        details.click()

    button("Load synthetic example").click()
    button("View Channel Analysis").click()
    status, _ = fit("Built-in 78-week synthetic example")
    button("Budget Planning").click()
    expect_text("No allocation change")
    capture("identical-allocation")
    scenario(100, "Reallocation on hold", "direction of change is uncertain")
    expect_text("Proposed plan: Social weekly spend is outside")
    expect_text("Keep spend decisions on hold.")
    capture("inconclusive")
    scenario(0, "Reallocation on hold", "indicates lower modeled paid-media revenue")
    expect_text("Keep spend decisions on hold.")
    capture("baseline-favored")
    scenario(80, "Proposed favored by model", "candidate for a bounded evaluation")
    page.get_by_text("Verification Guidance", exact=True).click()
    expect_text("minimum meaningful effect")
    capture("proposed-favored")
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
    with (Path(__file__).resolve().parents[1] / "tests/fixtures/owner-csv/01_ready_78_weeks.csv").open() as fixture:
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
    expect(result).to_have_count(0)
    button("Open Channel Analysis").click()
    _, (divergences, rhat, ess) = fit("Replacement synthetic CSV")
    if divergences != 0 or rhat > 1.01 or ess < 400:
        expect_text("Model quality needs review.")
        expect_text("Budget Planning unavailable.")
        expect_text("Ready with Cautions")
        heading("Channel Analysis").evaluate("(el) => el.scrollIntoView({block: 'start'})")
        page.screenshot(path=screens / "channel-analysis-caution.png", animations="disabled")
    button("Budget Planning").click()
    if divergences != 0 or rhat > 1.01 or ess < 400:
        expect_text("Model caution")
        expect_text("resolve the diagnostic issues")
        expect(result).to_have_count(0)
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
    expect(result).to_have_count(0)
    print("PASS: paired outputs, risk, reset, retained fit and valid/invalid replacement", flush=True)


if __name__ == "__main__":
    main()
