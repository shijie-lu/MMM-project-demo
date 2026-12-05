"""Exercise readiness with synthetic CSVs against the running app on port 8513."""

import csv
import io
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def caution_csv(sample: bytes) -> bytes:
    rows = list(csv.DictReader(io.StringIO(sample.decode())))[:60]
    output = io.StringIO()
    columns = ["date", "revenue", "search_spend", "social_spend"]
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for week, row in enumerate(rows):
        row["search_spend"] = 1000 + 5 * (week % 2)
        row["social_spend"] = 2 * row["search_spend"]
        writer.writerow(row)
    return output.getvalue().encode()


def main():
    screens = Path("docs/screenshots/data-readiness")
    screens.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page.goto(os.getenv("MMM_APP_URL", "http://127.0.0.1:8513"))
        page.get_by_text("CSV format & sample download", exact=True).click()
        with page.expect_download() as download:
            page.get_by_role("button", name="Download synthetic sample CSV").click()
        sample = download.value.path().read_bytes()

        page.get_by_role("button", name="Upload a CSV").click()
        uploader = page.locator('input[type="file"]')
        assessment = page.locator(".st-key-readiness_assessment")
        model = page.get_by_role("button", name="View Channel Analysis")

        def upload(name, content):
            uploader.set_input_files({"name": name, "mimeType": "text/csv", "buffer": content})

        def capture(status, filename):
            expect(assessment.get_by_text(status, exact=True)).to_be_visible()
            expect(assessment.get_by_text("Estimating causal impact", exact=False)).to_be_visible()
            assessment.screenshot(path=screens / filename, animations="disabled")

        upload("synthetic-ready.csv", sample)
        expect(model).to_be_visible()
        capture("Ready", "01-ready.png")

        upload("synthetic-cautions.csv", caution_csv(sample))
        expect(assessment.get_by_text("Ready", exact=True)).to_have_count(0)
        for finding, recommendation in [
            ("Short history (60 weeks)", "Include 78 or more weeks"),
            ("varies very little", "Include weeks with a wider range of spend"),
            ("strongly correlated (1.00)", "Include weeks when budgets changed independently"),
            ("Promotion control is missing", "Add a numeric promo column"),
        ]:
            expect(assessment.get_by_text(finding, exact=False)).to_be_visible()
            expect(assessment.get_by_text(recommendation, exact=False)).to_be_visible()
        expect(model).to_be_visible()
        capture("Ready with Cautions", "02-ready-with-cautions.png")
        model.click()
        expect(page.get_by_role("button", name="Run analysis")).to_be_visible()
        page.get_by_role("button", name="Data", exact=True).click()

        upload("synthetic-invalid.csv", b"date,revenue\n2025-01-06,100\n")
        expect(assessment.get_by_text("Add the required columns", exact=False)).to_be_visible()
        expect(assessment.get_by_text("Short history (60 weeks)", exact=False)).to_have_count(0)
        expect(page.locator('[data-testid="stMetricValue"]')).to_have_count(0)
        expect(model).to_have_count(0)
        capture("Not Ready", "03-not-ready.png")

        upload("synthetic-recovered.csv", sample)
        expect(assessment.get_by_text("Ready", exact=True)).to_be_visible()
        expect(assessment.get_by_text("Add the required columns", exact=False)).to_have_count(0)
        page.get_by_role("button", name="Change data source").click()
        expect(assessment).to_have_count(0)
        browser.close()
    print("PASS: valid, cautionary, invalid, recovery and source reset in Chrome")


if __name__ == "__main__":
    main()
