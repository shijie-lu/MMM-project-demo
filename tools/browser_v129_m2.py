"""Run the v1.2.9 real-fit product workflow in desktop Chrome."""

import os
import re
from decimal import Decimal
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def run_workflow(page, screens):
    def button(label):
        return page.get_by_role("button", name=label, exact=True)

    def text(value):
        return page.get_by_text(value, exact=False)

    def edit(label, value):
        field = page.get_by_role("spinbutton", name=label)
        field.fill(str(value))
        field.press("Enter")

    def capture(panel, name):
        panel.screenshot(path=screens / f"{name}.png", animations="disabled")

    button("Load synthetic example").click()
    button("View Channel Analysis").click()
    button("Run analysis").click()
    completed = text("Analysis completed in")
    expect(completed).to_be_visible(timeout=180000)
    status = completed.inner_text()
    expect(text("Passed sampling checks")).to_be_visible()

    expect(page.get_by_role("heading", name="Revenue Contribution Analysis", exact=True)).to_be_visible()
    expect(page.get_by_role("table", name="Historical paid-media spend, modeled revenue, iROAS and share by channel")).to_have_count(1)
    response = page.locator(".st-key-channel_response")
    adstock = page.locator(".st-key-adstock_weights")
    expect(response.get_by_text("Reference spend · $3,160.95", exact=True)).to_be_visible()
    expect(response.get_by_text("Marginal iROAS at reference", exact=True)).to_be_visible()
    expect(response.get_by_test_id("stMetricValue")).to_have_text(re.compile(r"^\d+\.\d{2}x$"))
    expect(response.get_by_role("img")).to_be_visible()
    expect(response.get_by_role("button", name=re.compile("Fullscreen: Paid search modeled four-week revenue"))).to_be_visible()
    expect(response.get_by_test_id("stAlert")).to_contain_text("extrapolation")
    expect(adstock.get_by_role("row")).to_have_count(5)
    capture(response, "01-search-response")
    response.get_by_text("Paid social", exact=True).click()
    expect(response.get_by_text("Reference spend · $3,941.90", exact=True)).to_be_visible()
    expect(adstock.get_by_role("img")).to_be_visible()
    expect(adstock.get_by_role("table", name=re.compile("Paid social exposure weight estimates"))).to_be_visible()
    capture(adstock, "02-social-adstock")
    settings = page.get_by_test_id("stExpander").filter(has_text="Model Settings & Assumptions")
    settings.get_by_text("Model Settings & Assumptions", exact=True).click()
    expect(settings.get_by_text("Read-only configuration", exact=True)).to_be_visible()
    expect(settings.get_by_text("Assumptions and limits", exact=True)).to_be_visible()
    assert settings.locator("input, select, textarea").count() == 0
    capture(settings, "03-model-settings")

    button("Budget Planning").click()
    candidate = page.locator(".st-key-optimization")
    insights = page.locator(".st-key-decision_insights")
    expect(candidate.get_by_text("Model-best candidate", exact=True)).to_have_count(0)
    button("Find Best Allocation").click()
    expect(candidate.get_by_text("Candidate for bounded evaluation", exact=False)).to_be_visible()
    candidate.get_by_text("Search details", exact=True).click()
    expect(candidate.get_by_text("803 feasible allocations checked", exact=False)).to_be_visible()
    candidate.get_by_text("Search details", exact=True).click()
    print(status, candidate.get_by_text("Mean modeled change", exact=False).inner_text(),
          candidate.get_by_text("Central 90% interval", exact=False).inner_text(), flush=True)
    capture(candidate, "04-supported-candidate")

    page.get_by_text("Allocation Constraints", exact=True).click()
    edit("Search maximum share (%)", "55.13")
    expect(candidate.get_by_text("Model-best candidate", exact=True)).to_have_count(0)
    button("Find Best Allocation").click()
    expect(candidate.get_by_text("Search $3,915.80 (55.1%) · Social $3,187.05 (44.9%)", exact=True)).to_be_visible()
    selected_mean = candidate.get_by_text("Mean modeled change", exact=False).inner_text().split(" · ")[-1]
    selected_interval = candidate.get_by_text("Central 90% interval", exact=False).inner_text()
    button("Apply to Proposed").click()
    expect(candidate.get_by_text("Candidate applied to Proposed", exact=False)).to_be_visible()
    expect(candidate.get_by_text("Model-best candidate", exact=True)).to_have_count(0)
    share = page.get_by_role("spinbutton", name="Proposed search share (%)")
    expect(share).to_have_value("55.1")
    share.focus()
    share.blur()
    expect(text("Proposed uses the model-best candidate’s exact cents")).to_be_visible()
    expect(text("Search · $3,915.80 · 55.1%")).to_be_visible()
    rounded_search = Decimal("7102.85") * Decimal("0.551")
    assert rounded_search.quantize(Decimal(".01")) != Decimal("3915.80")
    result = page.locator(".st-key-scenario_result")
    change = result.locator(".st-key-scenario_change")
    expect(change.get_by_test_id("stMetricValue")).to_have_text(selected_mean)
    expect(change.get_by_text("Central 90% interval", exact=False)).to_have_text(selected_interval)
    for plan in ("baseline", "proposed"):
        summary = result.locator(f".st-key-scenario_{plan}")
        expect(summary.get_by_test_id("stMetricValue")).to_have_text(re.compile(r"^\$[\d,]+\.\d{2}$"))
        expect(summary.get_by_text("Central 90% interval", exact=False)).to_be_visible()
    capture(result, "10-modeled-scenario")
    capture(candidate, "11-compact-applied")
    carryover = text("Both plans start with the previous three observed weeks’ carryover")
    replay = text("Historical replay maximum difference")
    expect(carryover).to_be_hidden()
    expect(replay).to_be_hidden()
    page.get_by_text("Planning assumptions", exact=True).click()
    expect(carryover).to_be_visible()
    page.get_by_text("Technical details", exact=True).click()
    expect(replay).to_be_visible()
    insights.get_by_text("Verification Guidance", exact=True).click()
    expect(insights.get_by_text("minimum meaningful effect", exact=False)).to_be_visible()
    capture(insights, "05-decision-insights")
    capture(page.locator(".st-key-allocation_proposed"), "07-proposed-exact-cents")
    button("Channel Analysis").click()
    expect(page.get_by_text(status, exact=True)).to_be_visible()
    button("Budget Planning").click()
    expect(text("Search · $3,915.80 · 55.1%")).to_be_visible()
    edit("Proposed search share (%)", "55.2")
    expect(text("Proposed is a manual scenario.")).to_be_visible()
    expect(candidate.get_by_text("Model-best candidate", exact=True)).to_be_visible()
    expect(text("Proposed falls outside the search limits for share")).to_be_visible()
    expect(insights.get_by_text("Reallocation on hold", exact=False)).to_be_visible()
    expect(insights.get_by_text("candidate for a bounded evaluation", exact=False)).to_have_count(0)
    capture(insights, "08-manual-share-limit-hold")
    button("Apply to Proposed").click()
    expect(text("Search · $3,915.80 · 55.1%")).to_be_visible()
    expect(candidate.get_by_text("Candidate applied to Proposed", exact=False)).to_be_visible()
    edit("Four-week budget (USD)", "7200")
    expect(candidate.get_by_text("Candidate applied to Proposed", exact=False)).to_have_count(0)
    expect(candidate.get_by_text("Model-best candidate", exact=True)).to_have_count(0)
    button("Reset to baseline").click()
    expect(page.get_by_role("spinbutton", name="Four-week budget (USD)")).to_have_value("7102.85")
    expect(text("No allocation change")).to_be_visible()
    edit("Proposed search share (%)", "20")
    expect(text("Proposed is outside historical joint support")).to_be_visible()
    expect(page.locator(".st-key-scenario_risk")).to_have_count(0)
    expect(insights.get_by_text("Keep spend decisions on hold", exact=False)).to_be_visible()
    expect(insights.get_by_text("Reallocation on hold", exact=False)).to_be_visible()
    capture(insights, "09-joint-support-hold")
    print("20% Search: individually in range, outside joint support; action withheld", flush=True)

    if not page.get_by_role("spinbutton", name="Search minimum share (%)").is_visible():
        page.get_by_text("Allocation Constraints", exact=True).click()
    edit("Search minimum share (%)", "60")
    expect(candidate.get_by_text("Active limits · Search 60%–55.13%", exact=False)).to_be_visible()
    button("Find Best Allocation").click()
    expect(candidate.get_by_text("minimum shares do not exceed", exact=False)).to_be_visible()
    edit("Search maximum share (%)", "100")
    expect(candidate.get_by_text("Active limits · Search 60%–100%", exact=False)).to_be_visible()
    button("Find Best Allocation").click()
    expect(candidate.get_by_text("Baseline falls outside the search limits", exact=False)).to_be_visible()
    expect(candidate.get_by_text("Candidate for bounded evaluation", exact=False)).to_have_count(0)
    button("Apply to Proposed").click()
    expect(insights.get_by_text("Keep spend decisions on hold", exact=False)).to_be_visible()
    capture(insights, "06-baseline-outside-constraints")

    button("Data").click()
    button("Change data source").click()
    button("Upload a CSV").click()
    page.locator('input[type="file"]').set_input_files({
        "name": "synthetic-invalid.csv", "mimeType": "text/csv",
        "buffer": b"date,revenue\n2025-01-06,100\n",
    })
    expect(text("Add the required columns")).to_be_visible()
    button("Budget Planning").click()
    expect(insights.get_by_text("Assessment unavailable", exact=False)).to_be_visible()
    expect(button("Apply to Proposed")).to_have_count(0)
    print("PASS: response, lag weights, configuration, exact apply, manual override, invalidation and gates", flush=True)


if __name__ == "__main__":
    screens = Path(os.environ.get("MMM_M2_SCREENSHOTS", ".spike-cache/v129-m2"))
    screens.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        print(f"Chrome {browser.version}", flush=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        expect.set_options(timeout=15000)
        page.goto(os.environ.get("MMM_APP_URL", "http://127.0.0.1:8529"))
        run_workflow(page, screens)
        browser.close()
