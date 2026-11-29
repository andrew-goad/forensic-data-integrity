"""Exercise workbench source changes in an actual browser with two synthetic CSVs.

Run with --page site/index.html for the extracted kit or a local HTTP URL for Pages.
Install Playwright and its Chromium browser separately from the scorecard runtime.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
MARK = "PRIOR_DRAFT_947_SYNTHETIC"
PASTED = f"old_identifier,old_note\n001,{MARK}\n002,{MARK}\n"
UPLOAD = b"new_field,new_quantity\nBLUE,31\nRED,57\nBLUE,14\n"
MALFORMED = "edit_id,edit_label\n01\n"
REPAIRED = "edit_id,edit_label\n01,fixed\n"
FLIGHT_LINK = "How did a better score invent 475 on-time arrivals?"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def paste_panel(page):
    if not page.locator("#paste-panel").is_visible():
        page.locator("#paste-open").click()


def run_paste(page, content):
    paste_panel(page)
    page.locator("#paste-text").fill(content)
    page.locator("#paste-run").click()


def fields(page):
    return page.locator("#field-results .name").all_text_contents()


def ready(page):
    page.locator("#results").wait_for()
    check(page.locator("#run-status").inner_text() == "Scorecard ready.", "Completion status missing")
    check(not page.locator("#run-error").is_visible(), "Previous error still visible")


def prior_draft(page):
    run_paste(page, PASTED)
    ready(page)
    check(fields(page) == ["old_identifier", "old_note"], "First paste did not produce its own fields")
    row = page.locator("#field-results > details").filter(has_text="old_note")
    if not row.locator("summary").first.evaluate("summary => summary.parentElement.open"):
        row.locator("summary").first.click()
    row.locator(".frequency-inspector summary").click()
    row.locator(".frequency-table").wait_for()
    check(MARK in row.inner_text(), "First draft did not expose the synthetic value for the test")


def upload(page, name, data):
    page.locator("#file").set_input_files({"name": name, "mimeType": "text/csv", "buffer": data})


def saved(page):
    with page.expect_download() as download:
        page.locator("#save").click()
    item = download.value
    check(item.suggested_filename == "forensic-scorecard.json", "Unexpected download filename")
    data = item.path().read_text(encoding="utf-8")
    check(MARK not in data, "Saved JSON contained a raw cell from the first paste")
    return json.loads(data)


def discarded(page):
    paste_panel(page)
    check(page.locator("#paste-text").input_value() == "", "Previous draft reappeared in Paste CSV")
    check(MARK not in page.locator("#run").text_content(), "Previous raw cell survived in the workbench")
    check("old_note" not in fields(page), "Previous field survived the switch")


def cleared(page):
    check(page.locator("#clear").is_visible(), "Clear unavailable")
    page.locator("#clear").click()
    check(not page.locator("#run-error").is_visible(), "Clear left the input error visible")
    check(not page.locator("#results").is_visible(), "Clear left the previous report visible")
    check(not page.locator("#save").is_visible(), "Download still offered after Clear")
    check(not fields(page), "Clear left fields from the previous input")
    check(page.locator("#file").input_value() == "", "File input retained a filename")
    discarded(page)


def check_input(report, data, expected_fields, rows):
    check(report["input_sha256"] == sha256(data).hexdigest(), "Download hash does not identify new input")
    check(report["rows"] == rows, "Download row count does not match new input")
    check([column["field"] for column in report["columns"]] == expected_fields, "Unexpected JSON fields")


def valid_upload(page):
    prior_draft(page)
    upload(page, "second.csv", UPLOAD)
    ready(page)
    check(page.locator("#results-title").inner_text() == "second.csv", "Wrong file title")
    discarded(page)
    check(fields(page) == ["new_field", "new_quantity"], "Displayed fields differ from second file")
    check_input(saved(page), UPLOAD, fields(page), 3)
    cleared(page)


def invalid_upload(page):
    prior_draft(page)
    upload(page, "invalid.csv", MALFORMED.encode("utf-8"))
    page.locator("#run-error").wait_for()
    check(not page.locator("#results").is_visible(), "Previous report still visible after bad file")
    check(not fields(page), "Previous fields still populated after bad file")
    check(not page.locator("#save").is_visible(), "Download offered for an invalid file")
    discarded(page)
    cleared(page)
    upload(page, "second.csv", UPLOAD)
    ready(page)
    check_input(saved(page), UPLOAD, ["new_field", "new_quantity"], 3)


def same_paste(page):
    run_paste(page, MALFORMED)
    page.locator("#run-error").wait_for()
    check(page.locator("#clear").is_visible(), "Clear unavailable for an invalid paste")
    paste_panel(page)
    check(page.locator("#paste-text").input_value() == MALFORMED, "Invalid paste lost before correction")
    page.locator("#paste-cancel").click()
    paste_panel(page)
    check(page.locator("#paste-text").input_value() == MALFORMED, "Same draft lost on reopening panel")
    run_paste(page, REPAIRED)
    ready(page)
    check_input(saved(page), REPAIRED.encode("utf-8"), ["edit_id", "edit_label"], 1)
    cleared(page)


def edit_after_upload(page):
    upload(page, "second.csv", UPLOAD)
    ready(page)
    paste_panel(page)
    page.locator("#paste-text").fill(REPAIRED)
    check(not page.locator("#results").is_visible(), "Previous file report still visible beside edited draft")
    check(not fields(page), "Previous file fields still present beside edited draft")
    check(not page.locator("#save").is_visible(), "Download still offered for an edited draft")
    check(page.locator("#file").input_value() == "", "Edited draft retained previous filename")
    check(page.locator("#paste-text").input_value() == REPAIRED, "Current draft was lost")
    page.locator("#paste-run").click()
    ready(page)
    check_input(saved(page), REPAIRED.encode("utf-8"), ["edit_id", "edit_label"], 1)


def example(page, selector, report_path):
    prior_draft(page)
    page.locator(selector).click()
    ready(page)
    discarded(page)
    reference = json.loads((EXAMPLES / report_path / "scorecard.json").read_text(encoding="utf-8"))
    check(fields(page) == [column["field"] for column in reference["columns"]], "Wrong example fields")
    check(saved(page) == reference, "Saved JSON differs from approved example scorecard")


def delayed_upload(page, clear_after):
    # Control when the browser completes a single file read. All UI actions stay real.
    page.evaluate("""() => {
      const original = File.prototype.arrayBuffer;
      File.prototype.arrayBuffer = async function () {
        File.prototype.arrayBuffer = original;
        const bytes = await original.call(this);
        await new Promise(resolve => {window.finishRead = resolve});
        return bytes;
      };
      const digest = crypto.subtle.digest.bind(crypto.subtle);
      window.pendingDigests = [];
      crypto.subtle.digest = (...args) => {
        const result = digest(...args);
        window.pendingDigests.push(result);
        return result;
      };
    }""")
    prior_draft(page)
    upload(page, "delayed.csv", UPLOAD)
    page.wait_for_function("typeof window.finishRead === 'function'")
    if clear_after:
        cleared(page)
    else:
        page.locator("#sample-form button").click()
        ready(page)
    # Release the read, then wait for the continuation and any real digest it started.
    page.evaluate("""async () => {
      window.finishRead();
      await new Promise(resolve => setTimeout(resolve, 0));
      await Promise.all(window.pendingDigests);
      await new Promise(resolve => setTimeout(resolve, 0));
    }""")
    if clear_after:
        check(not fields(page) and not page.locator("#results").is_visible(), "Late read restored result")
        discarded(page)
    else:
        discarded(page)
        reference = json.loads((EXAMPLES / "original/scorecard.json").read_text(encoding="utf-8"))
        check(saved(page) == reference, "Late read replaced newer example")


def flight_replay(page):
    case = EXAMPLES / "public_story"
    panel = page.locator("#public-story")
    check("85.56" in panel.inner_text() and "91.11" in panel.inner_text(), "Missing flight profile guide")
    check(panel.get_by_role("link", name="Download CSV only").get_attribute("href") == "collection/flights/input.csv",
          "The raw link opens a different file")
    upload(page, "input.csv", (case / "input.csv").read_bytes())
    ready(page)
    raw = saved(page)
    check(round(raw["score_pct"], 2) == 85.56, "Default rules produced an unexpected flight score")
    panel.get_by_role("button", name="Score with flight field rules").click()
    page.wait_for_function("document.querySelector('#metric-score').textContent.includes('91.11')")
    configured = saved(page)
    check(configured == json.loads((case / "scorecard.json").read_text()), "Flight rules differ from the published report")
    check(raw["input_sha256"] == configured["input_sha256"], "The two paths used different input")


def opening(page):
    action = page.locator(".hero").get_by_role("link", name=FLIGHT_LINK, exact=True)
    check(action.is_visible(), "The opening has no direct storm-day link")
    bounds = action.bounding_box()
    check(bounds["y"] + bounds["height"] <= page.viewport_size["height"], "Flight link below opening screen")
    action.click()
    page.wait_for_function("location.hash === '#public-story'")
    check(page.locator("#public-story").is_visible(), "Flight story did not open")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page", default="site/index.html", help="Local HTML file or local server URL")
    parser.add_argument("--chromium", help="Optional Chrome/Chromium executable")
    parser.add_argument("--width", type=int, default=390, help="Viewport width in CSS pixels")
    parser.add_argument("--receipt", type=Path, help="Write results as JSON")
    args = parser.parse_args()
    url = args.page if urlsplit(args.page).scheme in {"http", "https"} else Path(args.page).resolve().as_uri()
    checks = {
        "valid file replaces previous paste and downloads correct JSON": valid_upload,
        "invalid file discards previous paste and can be cleared": invalid_upload,
        "same rejected paste stays editable and saves after repair": same_paste,
        "editing a new paste removes the previous file report": edit_after_upload,
        "worked-example selector": lambda p: example(p, "#sample-form button", "original"),
        "weather example shortcut": lambda p: example(p, "[data-case='central_park']", "central_park"),
        "portfolio scorecard": lambda p: example(p, "button[data-study='msbf']", "portfolio/msbf"),
        "flight scorecard": lambda p: example(p, "button[data-study='flights']", "public_story"),
        "clear during pending read": lambda p: delayed_upload(p, True),
        "example during pending read": lambda p: delayed_upload(p, False),
        "opening link to the storm-day case": opening,
        "same flight CSV under default and flight-specific rules": flight_replay,
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        receipt = {"browser": browser.version, "width": args.width,
                   "surface": "offline HTML" if url.startswith("file:") else "served Pages", "checks": []}
        for label, action in checks.items():
            context = browser.new_context(viewport={"width": args.width, "height": 844}, reduced_motion="reduce")
            page = context.new_page()
            page.set_default_timeout(2500)
            try:
                page.goto(url, wait_until="load")
                requests, errors = [], []
                page.on("request", lambda request: requests.append(request.url) if urlsplit(request.url).scheme in {"http", "https"} else None)
                page.on("pageerror", lambda error: errors.append(str(error)))
                action(page)
                check(not requests, "Unexpected network requests during local scoring")
                check(not errors, "Uncaught browser error: " + ", ".join(errors))
                result = {"name": label, "passed": True}
            except Exception as exc:
                result = {"name": label, "passed": False, "reason": str(exc).split("\n")[0]}
            finally:
                context.close()
            receipt["checks"].append(result)
        browser.close()
    receipt["passed"] = all(item["passed"] for item in receipt["checks"])
    output = json.dumps(receipt, indent=2) + "\n"
    if args.receipt:
        args.receipt.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
