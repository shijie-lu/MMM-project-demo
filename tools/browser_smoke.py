"""Run against the local app on port 8512. Captures synthetic-only review evidence."""

from pathlib import Path
from playwright.sync_api import sync_playwright, expect

expect.set_options(timeout=30000)
screens = Path("docs/screenshots")
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width":1440, "height":1000}, device_scale_factor=1)
    page.set_default_timeout(15000)
    page.goto("http://127.0.0.1:8512")
    def button(text):
        return page.get_by_role("button", name=text, exact=True)
    def shot(name):
        page.wait_for_timeout(650)
        page.screenshot(path=screens / (name+".png"), animations="disabled")
    expect(button("Load synthetic example")).to_be_visible()
    shot("01-choose-source")
    button("Load synthetic example").click()
    expect(page.get_by_text("Weekly coverage, amounts and channel variation passed", exact=False)).to_be_visible()
    expect(page.locator('[data-testid="stMetricValue"]')).to_have_text(
        ["78", "$758,762.45", "$100,391.85", "$61,478.70"]
    )
    shot("02-synthetic-overview")
    button("View Channel Analysis").click()
    expect(page.get_by_text("Channel contribution", exact=True)).to_be_visible()
    shot("05-channel-analysis")
    button("Budget Planning").click()
    expect(page.get_by_text("Compare budget scenarios", exact=True)).to_be_visible()
    shot("06-budget-planning")
    button("Return to Data").click()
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
    page.locator('input[type=file]').set_input_files({"name":"synthetic-invalid.csv","mimeType":"text/csv","buffer":subset.replace(b"search_spend",b"invalid_header")})
    expect(page.get_by_text("Add the required columns:",exact=False)).to_be_visible()
    expect(page.locator('[data-testid="stMetricValue"]')).to_have_count(0)
    shot("04-blocked-upload")
    button("Change data source").click()
    button("Load synthetic example").click()
    expect(page.get_by_text("Weekly coverage, amounts",exact=False)).to_be_visible()
    print("PASS: landing, sample, both upcoming pages, retained sample, switch, valid upload, sort, warning, invalid replacement, sample recovery")
    browser.close()
