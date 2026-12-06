"""Run against the local app on port 8512. Captures synthetic-only review evidence."""

import csv
import io
import os
import sys
from time import perf_counter
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

expect.set_options(timeout=30000)
screens = Path(os.getenv("MMM_SMOKE_SCREENSHOTS", "docs/screenshots"))
screens.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width":1440, "height":1000}, device_scale_factor=1)
    page.set_default_timeout(15000)
    start = perf_counter()
    page.goto(os.getenv("MMM_APP_URL", "http://127.0.0.1:8512"))
    def button(text):
        return page.get_by_role("button", name=text, exact=True)
    def shot(name):
        page.wait_for_timeout(650)
        page.screenshot(path=screens / (name+".png"), animations="disabled")
    expect(button("Load synthetic example")).to_be_visible()
    shot("01-choose-source")
    button("Load synthetic example").click()
    expect(page.get_by_text("Ready for Modeling", exact=True)).to_be_visible()
    expect(page.locator('[data-testid="stMetricValue"]')).to_have_text(
        ["$758,762.45", "$161,870.55", "4.69x", "2"]
    )
    expect(page.get_by_text("78 weeks", exact=False)).to_be_visible()
    expect(page.get_by_text("Search spend · $100,391.85 · 62.0%")).to_be_visible()
    expect(page.get_by_text("Social spend · $61,478.70 · 38.0%")).to_be_visible()
    shot("02-synthetic-overview")
    button("View Channel Analysis").click()
    def fit(label):
        expect(button("Run analysis")).to_be_visible()
        expect(page.get_by_text("Analysis completed in", exact=False)).to_have_count(0)
        button("Run analysis").click()
        completed = page.get_by_text("Analysis completed in", exact=False)
        expect(completed).to_be_visible(timeout=180000)
        expect(page.get_by_role("heading", name="Channel contribution")).to_be_visible()
        print(label, completed.inner_text(), page.locator('[data-testid="stMetricValue"]').all_text_contents(), flush=True)
        return completed.inner_text()

    sample_status = fit("Synthetic example")
    shot("05-channel-analysis")
    page.get_by_role("heading", name="Model quality").evaluate("(el) => el.scrollIntoView({block:'center'})")
    shot("07-model-quality")
    button("Budget Planning").click()
    expect(page.get_by_text("Compare budget scenarios", exact=True)).to_be_visible()
    expect(page.get_by_text("Both allocations match.", exact=False)).to_be_visible()
    input_share = page.get_by_role("spinbutton", name="Proposed search share (%)")
    budget = page.get_by_role("spinbutton", name="Four-week budget (USD)")
    initial_budget, initial_share = budget.input_value(), input_share.input_value()
    input_share.fill("100")
    input_share.press("Enter")
    expect(page.get_by_text("Proposed plan: Social weekly spend is outside", exact=False)).to_be_visible()
    expect(page.get_by_text("direction of change is uncertain", exact=False)).to_be_visible()
    summary = page.get_by_text("Combined modeled change", exact=False)
    combined_cell = page.get_by_role("row").filter(has_text="Combined").get_by_role("cell").last
    expect(combined_cell).to_contain_text("−$")
    expect(summary).to_contain_text("−$")
    assert combined_cell.inner_text() in summary.inner_text()
    assert combined_cell.locator(".katex").count() == 0
    print("All-search scenario", summary.inner_text(), flush=True)
    page.get_by_role("heading", name="Budget Planning").scroll_into_view_if_needed()
    shot("09-planning")
    input_share.fill("0")
    input_share.press("Enter")
    expect(page.get_by_text("indicates lower modeled paid-media revenue", exact=False)).to_be_visible()
    print("All-social scenario", summary.inner_text(), flush=True)
    page.get_by_text("Scenario assumptions", exact=True).click()
    replay = page.get_by_text("Historical replay maximum", exact=False)
    page.get_by_role("heading", name="Modeled paid-media revenue").evaluate(
        "(el) => el.scrollIntoView({block: 'start'})"
    )
    print(replay.inner_text(), "elapsed", round(perf_counter()-start, 2), flush=True)
    shot("10-planning-result")
    budget.fill("100000")
    budget.press("Enter")
    expect(page.get_by_text("Baseline plan: Search weekly spend is outside", exact=False)).to_be_visible()
    expect(page.get_by_text("Proposed plan: Social weekly spend is outside", exact=False)).to_be_visible()
    button("Reset to baseline").click()
    expect(page.get_by_text("Both allocations match.", exact=False)).to_be_visible()
    expect(budget).to_have_value(initial_budget)
    expect(input_share).to_have_value(initial_share)
    budget.fill("0")
    budget.press("Enter")
    expect(page.get_by_text("Both allocations match.", exact=False)).to_be_visible()
    expect(budget).to_have_value("0.00")
    button("Reset to baseline").click()
    expect(budget).to_have_value(initial_budget)
    expect(input_share).to_have_value(initial_share)
    button("Channel Analysis").click()
    expect(page.get_by_text(sample_status, exact=True)).to_be_visible()
    expect(button("Run analysis")).to_have_count(0)
    button("Budget Planning").click()
    button("Data").click()
    if "--planning" in sys.argv:
        expect(page.get_by_role("heading", name="Weekly data")).to_be_visible()
        button("Change data source").click()
        button("Upload a CSV").click()
        page.locator('input[type=file]').set_input_files({
            "name": "synthetic-invalid.csv", "mimeType": "text/csv",
            "buffer": b"date,revenue\n2025-01-06,100\n",
        })
        expect(page.get_by_text("Add the required columns:", exact=False)).to_be_visible()
        button("Budget Planning").click()
        expect(button("Open Channel Analysis")).to_be_visible()
        expect(summary).to_have_count(0)
        print("PASS: one-fit planning flow, reset, navigation and invalidation", flush=True)
        sys.exit(0)
    expect(page.get_by_role("heading",name="Weekly data")).to_be_visible()
    button("Change data source").click()
    page.get_by_text("CSV format & sample download", exact=True).click()
    with page.expect_download() as download:
        button("Download synthetic sample CSV").click()
    lines = download.value.path().read_bytes().splitlines()
    assert len(lines) == 79
    button("Upload a CSV").click()
    subset = b"\n".join([lines[0], *reversed(lines[1:61])])
    page.locator('input[type=file]').set_input_files({"name":"synthetic-60-weeks.csv","mimeType":"text/csv","buffer":subset})
    expect(page.get_by_text("Short history (60 weeks)",exact=False)).to_be_visible()
    expect(page.get_by_text("Rows were sorted",exact=False)).to_be_visible()
    page.get_by_text("Short history (60 weeks)", exact=False).evaluate(
        "(el) => el.scrollIntoView({block: 'center'})"
    )
    shot("03-upload-readiness")
    button("Channel Analysis").click()
    fit("60-week uploaded CSV with promo")
    button("Data").click()
    # Upload a different 60-week history without a promotion column.
    rows = list(csv.DictReader(io.StringIO(subset.decode())))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=["date", "revenue", "search_spend", "social_spend"], extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        row["revenue"] = round(float(row["revenue"]) * 1.15, 2)
        writer.writerow(row)
    page.locator('input[type=file]').set_input_files({"name":"synthetic-no-promo.csv","mimeType":"text/csv","buffer":out.getvalue().encode()})
    expect(page.get_by_text("Promotion control is missing",exact=False)).to_be_visible()
    button("Channel Analysis").click()
    fit("60-week uploaded CSV without promo")
    caution = page.get_by_text("Model quality needs review.", exact=False)
    values = page.locator('[data-testid="stMetricValue"]').all_text_contents()
    divergent, rhat, ess = [float(v.replace(",", "")) for v in values[-3:]]
    if divergent or rhat > 1.01 or ess < 400:
        expect(caution).to_be_visible()
    shot("08-uploaded-analysis")
    button("Data").click()
    page.locator('input[type=file]').set_input_files({"name":"synthetic-invalid.csv","mimeType":"text/csv","buffer":subset.replace(b"search_spend",b"invalid_header")})
    expect(page.get_by_text("Add the required columns:",exact=False)).to_be_visible()
    expect(page.locator('[data-testid="stMetricValue"]')).to_have_count(0)
    shot("04-blocked-upload")
    button("Channel Analysis").click()
    expect(page.get_by_text("Load a dataset that passes", exact=False)).to_be_visible()
    expect(button("Run analysis")).to_have_count(0)
    expect(page.get_by_role("heading", name="Channel contribution")).to_have_count(0)
    button("Return to Data").click()
    button("Change data source").click()
    button("Load synthetic example").click()
    expect(page.get_by_text("Ready for Modeling", exact=True)).to_be_visible()
    print("PASS: landing, sample, three real fits and Budget Planning, retained sample, switch, valid upload, sort, warning, invalid replacement, sample recovery")
    browser.close()
