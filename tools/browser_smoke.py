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
    def shot(name, *, entire_report=False):
        viewport = page.viewport_size
        if entire_report:
            main = page.get_by_role("main")
            height = main.evaluate("(el) => el.scrollHeight")
            page.set_viewport_size({"width": viewport["width"], "height": max(viewport["height"], height)})
            main.evaluate("(el) => el.scrollTo(0, 0)")
        page.mouse.move(0, 0)
        page.wait_for_timeout(650)
        page.screenshot(path=screens / (name+".png"), animations="disabled")
        if entire_report:
            page.set_viewport_size(viewport)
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
    metrics = page.get_by_test_id("stMetricValue")
    diagnostic_toggle = page.get_by_text("Technical diagnostics", exact=True)
    diagnostic_panel = page.get_by_test_id("stExpander").filter(has=diagnostic_toggle)

    def fit(label):
        expect(page.get_by_text("Not run", exact=True)).to_be_visible()
        expect(button("Run analysis")).to_be_visible()
        expect(page.get_by_text("Analysis completed in", exact=False)).to_have_count(0)
        button("Run analysis").click()
        completed = page.get_by_text("Analysis completed in", exact=False)
        expect(completed).to_be_visible(timeout=180000)
        expect(page.get_by_role("heading", name="Channel contribution")).to_be_visible()
        expect(page.get_by_text("Observed and fitted weekly revenue", exact=True)).to_have_count(0)
        expect(page.get_by_role("heading", name="Modeled revenue breakdown")).to_be_visible()
        expect(page.get_by_role("columnheader", name="Modeled iROAS (central 90% interval)")).to_be_visible()
        expect(diagnostic_panel.locator("details")).not_to_have_attribute("open", "")
        amounts = metrics.filter(visible=True).all_text_contents()
        assert len(amounts) == 4 and amounts[3].endswith("x"), amounts
        revenue, spend, paid = [float(value.replace("$", "").replace(",", "")) for value in amounts[:3]]
        assert abs(float(amounts[3][:-1]) - paid / spend) <= 0.0051, amounts
        diagnostic_toggle.click()
        diagnostic_metrics = diagnostic_panel.get_by_test_id("stMetricValue")
        expect(diagnostic_metrics).to_have_count(3)
        quality = diagnostic_metrics.all_text_contents()
        diagnostic_toggle.click()
        print(label, completed.inner_text(), amounts, "diagnostics", quality, flush=True)
        return completed.inner_text(), quality

    sample_status, _ = fit("Synthetic example")
    expect(page.get_by_text("Passed sampling checks", exact=True)).to_be_visible()
    expect(page.get_by_text("Ready for Modeling", exact=True)).to_be_visible()
    expect(page.get_by_test_id("stVegaLiteChart")).to_have_count(1)
    shot("05-channel-analysis", entire_report=True)
    diagnostic_toggle.click()
    details_toggle = page.get_by_text("Contribution intervals and paid-media share", exact=True)
    details_toggle.click()
    expect(page.get_by_role("columnheader", name="Paid-media share (central 90% interval)")).to_be_visible()
    shot("07-model-quality", entire_report=True)
    details_toggle.click()
    diagnostic_toggle.click()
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
    result = page.locator(".st-key-scenario_result")
    mean = result.get_by_test_id("stMetricValue")
    bounds = result.get_by_text("Central 90% interval", exact=False)
    details = page.get_by_text("Channel results", exact=True)
    combined_cell = page.get_by_role("row").filter(has_text="Combined").get_by_role("cell").last

    def planning_output(label):
        expect(result.get_by_test_id("stVegaLiteChart")).to_be_visible()
        details.click()
        expect(combined_cell).to_be_visible()
        interval = bounds.inner_text().split(" · ")[-1].replace(" to ", " – ")
        expect(combined_cell).to_have_text(f"{mean.inner_text()} ({interval})")
        assert combined_cell.locator(".katex").count() == 0
        relative = result.get_by_text("Relative to Baseline", exact=False).inner_text().split(" · ")[-1]
        print(f"{label} Combined modeled change {combined_cell.inner_text()} · {relative} of baseline modeled media revenue.", flush=True)

    expect(mean).to_contain_text("−$")
    planning_output("All-search scenario")
    details.click()
    shot("09-planning", entire_report=True)
    input_share.fill("0")
    input_share.press("Enter")
    expect(page.get_by_text("indicates lower modeled paid-media revenue", exact=False)).to_be_visible()
    planning_output("All-social scenario")
    page.get_by_text("Scenario assumptions", exact=True).click()
    replay = page.get_by_text("Historical replay maximum", exact=False)
    print(replay.inner_text(), "elapsed", round(perf_counter()-start, 2), flush=True)
    shot("10-planning-result", entire_report=True)
    details.click()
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
    expect(page.get_by_text("A zero budget has no spend shares.", exact=True)).to_have_count(2)
    expect(mean).to_have_text("$0.00")
    expect(bounds).to_contain_text("$0.00 to $0.00")
    shot("12-zero-budget", entire_report=True)
    budget.fill("0.01")
    budget.press("Enter")
    input_share.fill("52.3456")
    input_share.press("Enter")
    expect(input_share).to_have_value("52.3456")
    expect(page.get_by_text("Search · $0.01 · 100.0%")).to_be_visible()
    expect(page.get_by_text("Social · $0.01 · 100.0%")).to_be_visible()
    expect(result.get_by_text("unrounded endpoints", exact=False)).to_be_visible()
    shot("13-cent-rounding", entire_report=True)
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
        expect(result).to_have_count(0)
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
    _, values = fit("60-week uploaded CSV without promo")
    expect(page.get_by_text("Promotions", exact=True)).to_have_count(0)
    caution = page.get_by_text("Model quality needs review.", exact=False)
    divergent, rhat, ess = [float(v.replace(",", "")) for v in values]
    if divergent or rhat > 1.01 or ess < 400:
        expect(caution).to_be_visible()
    shot("08-uploaded-analysis", entire_report=True)
    button("Data").click()

    # Lower synthetic revenue in promo weeks so the signed-control display is exercised.
    negative = io.StringIO()
    rows = csv.DictReader(io.StringIO(b"\n".join(lines).decode()))
    writer = csv.DictWriter(negative, fieldnames=rows.fieldnames)
    writer.writeheader()
    for row in rows:
        row["revenue"] = round(float(row["revenue"]) - 1600 * float(row["promo"]), 2)
        writer.writerow(row)
    page.locator('input[type=file]').set_input_files({
        "name": "synthetic-negative-promo.csv", "mimeType": "text/csv", "buffer": negative.getvalue().encode(),
    })
    button("Channel Analysis").click()
    fit("78-week uploaded CSV with negative modeled promo contribution")
    control = page.get_by_role("row").filter(has_text="Promotions").get_by_role("cell").last
    expect(control).to_contain_text("−$")
    assert control.locator(".katex").count() == 0
    expect(page.get_by_test_id("stVegaLiteChart")).to_have_count(0)
    shot("11-signed-breakdown", entire_report=True)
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
    print("PASS: landing, sample, four real fits and Budget Planning, retained sample, switch, valid upload, sort, warning, invalid replacement, sample recovery")
    browser.close()
