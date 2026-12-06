"""Exercise readiness with synthetic CSVs against the running app on port 8513."""

import csv
import io
import os
import re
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
    screens = Path(os.getenv("MMM_READINESS_SCREENSHOTS", "docs/screenshots/data-readiness"))
    screens.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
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

        score = assessment.locator('[aria-label^="Readiness score"]')
        dimensions = assessment.get_by_text(re.compile(r"^(Meets checks · 90|Caution · 50|Blocked|Caution|Not assessed)$"))

        def capture(status, filename):
            expect(assessment.get_by_text(status, exact=True)).to_be_visible()
            caveat = assessment.get_by_text("Estimating causal impact", exact=False)
            if status == "Not Ready for Modeling":
                expect(caveat).to_have_count(0)
                expect(assessment.get_by_text("How to fix", exact=True).first).to_be_visible()
            else:
                expect(caveat).to_be_visible()
            expect(dimensions).to_have_count(5)
            viewport = page.viewport_size
            main = page.get_by_role("main")
            height = main.evaluate("(el) => el.scrollHeight")
            page.set_viewport_size({"width": viewport["width"], "height": max(viewport["height"], height)})
            page.mouse.move(0, 0)
            main.evaluate("(el) => el.scrollTo(0, 0)")
            page.screenshot(path=screens / filename, animations="disabled")
            page.set_viewport_size(viewport)

        expect(assessment).to_have_count(0)
        upload("synthetic-ready.csv", sample)
        expect(model).to_be_visible()
        expect(score).to_have_text("90")
        expect(dimensions).to_have_text(["Meets checks · 90"] * 5)
        capture("Ready for Modeling", "01-ready.png")
        expect(page.get_by_role("heading", name="Weekly performance")).to_be_visible()
        preview = page.get_by_text("Preview weekly data", exact=True)
        preview.click()
        expect(page.get_by_test_id("data-grid-canvas")).to_be_visible()
        preview.click()

        upload("synthetic-cautions.csv", caution_csv(sample))
        expect(assessment.get_by_text("Ready for Modeling", exact=True)).to_have_count(0)
        for finding, recommendation in [
            ("Short history (60 weeks)", "Include 78 or more weeks"),
            ("Search spend varies very little", "Include weeks with a wider range of spend"),
            ("Social spend varies very little", "Include weeks with a wider range of spend"),
            ("strongly correlated (1.00)", "Include weeks when budgets changed independently"),
            ("Promotion control is missing", "Add a numeric promo column"),
        ]:
            item = assessment.get_by_role("listitem").filter(has_text=finding)
            expect(item).to_be_visible()
            expect(item).to_contain_text(recommendation)
        expect(model).to_be_visible()
        expect(score).to_have_text("58")
        expect(dimensions).to_have_text(["Caution · 50", "Meets checks · 90", "Caution · 50", "Caution · 50", "Caution · 50"])
        capture("Ready with Cautions", "02-ready-with-cautions.png")
        model.click()
        expect(page.get_by_role("button", name="Run analysis")).to_be_visible()
        page.get_by_role("button", name="Data", exact=True).click()

        upload("synthetic-invalid.csv", b"date,revenue\n2025-01-06,100\n")
        expect(assessment.get_by_text("Add the required columns", exact=False)).to_be_visible()
        expect(assessment.get_by_text("Short history (60 weeks)", exact=False)).to_have_count(0)
        expect(page.locator('[data-testid="stMetricValue"]')).to_have_count(0)
        expect(model).to_have_count(0)
        expect(score).to_have_count(0)
        expect(assessment.get_by_role("img", name="Modeling blocked")).to_be_visible()
        expect(dimensions).to_have_text(["Not assessed", "Blocked", "Not assessed", "Not assessed", "Not assessed"])
        capture("Not Ready for Modeling", "03-not-ready.png")

        mixed = caution_csv(sample).replace(b",1000,2000", b",-1000,2000", 1)
        upload("synthetic-blocker-with-cautions.csv", mixed)
        expect(assessment.get_by_text(re.compile(r"^(Blocking issues|Cautions)$"))).to_have_text(
            ["Blocking issues", "Cautions"]
        )
        expect(assessment.get_by_text("contains negative amounts", exact=False)).to_be_visible()
        expect(score).to_have_count(0)

        rows = list(csv.DictReader(io.StringIO(sample.decode())))
        without_social = io.StringIO()
        writer = csv.DictWriter(without_social, fieldnames=["date", "revenue", "search_spend", "promo"],
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        upload("06-missing-social-spend.csv", without_social.getvalue().encode())
        expect(assessment.get_by_text("Required columns are missing (social_spend).", exact=False)).to_be_visible()
        expect(assessment.get_by_text("Add the required columns: social_spend.", exact=False)).to_be_visible()
        capture("Not Ready for Modeling", "06-missing-social-spend.png")
        upload("07-under-52-weeks.csv", b"\n".join(sample.splitlines()[:52]))
        expect(assessment.get_by_text("Only 51 distinct dated weeks found.", exact=False)).to_be_visible()
        expect(assessment.get_by_text("Supply at least 52 consecutive weeks.", exact=False)).to_be_visible()
        expect(model).to_have_count(0)
        capture("Not Ready for Modeling", "07-under-52-weeks.png")

        upload("synthetic-recovered.csv", sample)
        expect(assessment.get_by_text("Ready for Modeling", exact=True)).to_be_visible()
        expect(score).to_have_text("90")
        expect(assessment.get_by_text("Add the required columns", exact=False)).to_have_count(0)
        page.get_by_role("button", name="Change data source").click()
        expect(assessment).to_have_count(0)
        browser.close()
    print("PASS: valid, cautionary, invalid, recovery and source reset in Chrome")


if __name__ == "__main__":
    main()
