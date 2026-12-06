"""Exercise the archived synthetic Owner CSVs against the running local app."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main():
    fixtures = Path("tests/fixtures/owner-csv")
    screenshots = Path(os.getenv("MMM_OWNER_SCREENSHOTS", ".spike-cache/owner-polish/originals"))
    screenshots.mkdir(parents=True, exist_ok=True)
    url = os.getenv("MMM_APP_URL", "http://127.0.0.1:8527")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        page.goto(url)

        def click(name):
            page.get_by_role("button", name=name, exact=True).click()

        click("Upload a CSV")
        upload = page.locator('input[type="file"]')
        assessment = page.locator(".st-key-readiness_assessment")
        result = page.locator(".st-key-scenario_result")
        quality = page.locator(".st-key-model_quality")
        blockers = {
            "05": "Only 40 distinct dated weeks found.",
            "06": "Required columns are missing (social_spend).",
            "07": "Duplicate weeks found.",
        }
        for file in sorted(fixtures.glob("*.csv")):
            index = file.name[:2]
            upload.set_input_files(file)
            if index in blockers:
                expect(assessment.get_by_text(blockers[index], exact=False)).to_be_visible()
                expect(assessment.get_by_text("How to fix", exact=True).first).to_be_visible()
                expect(page.get_by_role("button", name="View Channel Analysis")).to_have_count(0)
                page.screenshot(path=screenshots / f"{index}-blocked-data.png", animations="disabled")
                click("Budget Planning")
                expect(page.get_by_text("Assessment unavailable", exact=False)).to_be_visible()
                expect(result).to_have_count(0)
                print(file.name, "blocked:", blockers[index], flush=True)
            else:
                status = "Ready with Cautions" if index in {"02", "03"} else "Ready for Modeling"
                expect(assessment.get_by_text(status, exact=True)).to_be_visible()
                click("View Channel Analysis")
                click("Run analysis")
                completed = page.get_by_text("Analysis completed in", exact=False)
                expect(completed).to_be_visible(timeout=180000)
                duration = completed.inner_text()
                if index == "04":
                    mean = page.get_by_role("row").filter(has_text="Promotions").get_by_role("cell").nth(1)
                    expect(mean.locator("strong")).to_contain_text("−$")
                    expect(page.locator(".st-key-modeled_breakdown").get_by_test_id("stVegaLiteChart")).to_have_count(0)
                passed = quality.get_by_text("Passed sampling checks", exact=True).is_visible()
                if not passed:
                    expect(quality.get_by_text("Needs review", exact=True)).to_be_visible()
                page.get_by_text("Technical diagnostics", exact=True).click()
                metrics = quality.get_by_test_id("stMetricValue")
                expect(metrics).to_have_count(3)
                values = metrics.all_text_contents()
                page.get_by_text("Technical diagnostics", exact=True).click()
                page.screenshot(path=screenshots / f"{index}-analysis.png", animations="disabled")
                click("Budget Planning")
                if passed:
                    expect(result).to_be_visible()
                else:
                    expect(page.get_by_text("Budget Planning unavailable.", exact=False)).to_be_visible()
                    expect(result).to_have_count(0)
                page.screenshot(path=screenshots / f"{index}-planning.png", animations="disabled")
                print(file.name, status, duration, values, "planning available" if passed else "planning blocked", flush=True)
            click("Data")
        browser.close()
    print("PASS: all seven archived Owner CSVs in Chrome")


if __name__ == "__main__":
    main()
