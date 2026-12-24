import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def test_language_centre_cards_and_destinations():
    root = Path(__file__).resolve().parents[1]
    urls = json.loads((root / "scripts/academy-products.json").read_text(encoding="utf-8"))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto("http://localhost:8000/", wait_until="domcontentloaded")
        page.locator("#mobile-lang-main-btn").click()
        page.locator('#mobile-lang-dropdown [data-lang="en"]').click()
        expect(page.locator("h1")).to_contain_text("Education partnerships")
        page.locator('.academy-paths a[href="/Pages/lkttnn.html"]').click()
        expect(page.locator("h1")).to_contain_text("Language")
        for language in ("en", "zh", "vi"):
            if language != "en":
                page.evaluate("lang => window.changeLanguage(lang)", language)
            locale = json.loads((root / "lang" / f"{language}.json").read_text(encoding="utf-8"))
            for i in range(1, 7):
                for field in ("title", "desc"):
                    key = f"lkttnn_benefit{i}_{field}"
                    expect(page.locator(f'[data-lang-key="{key}"]')).to_have_text(locale[key])
        expect(page.locator('[data-ivs-product="center"]').first).to_have_attribute("href", urls["center"])
        page.locator('a[href*="interest=language_center_partnership"]').click()
        expect(page.locator("#contact-form")).to_be_visible()
        page.goto("http://localhost:8000/ivs-global-teacher-hub.html", wait_until="domcontentloaded")
        expect(page.locator("main")).to_have_attribute("lang", "en")
        expect(page.locator('main [data-ivs-product="teacher"]').first).to_have_attribute("href", urls["teacher"])
        browser.close()

def test_edtech_consultation_preserves_existing_choice():
    root = Path(__file__).resolve().parents[1]
    urls = json.loads((root / "scripts/academy-products.json").read_text(encoding="utf-8"))
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda route: route.continue_() if route.request.method == "GET" else route.abort())
        page.goto("http://localhost:8000" + urls["learn"], wait_until="domcontentloaded")
        service = page.locator("#form-service")
        expect(service).to_have_value("EdTech")
        expect(page.locator("#edtech-consultation")).to_be_in_viewport()
        page.goto("http://localhost:8000/#contact")
        service.select_option(index=1)
        choice = service.input_value()
        page.locator('.academy-products [data-ivs-product="lms"]').press("Enter")
        expect(page).to_have_url("http://localhost:8000" + urls["lms"])
        expect(service).to_have_value(choice)
        expect(page.locator("#education-consultation-form:invalid")).to_have_count(1)
        browser.close()


def test_contact_waits_for_validation_handler():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda route: route.continue_() if route.request.method == "GET" else route.abort())
        page.route("**/contact-page.js*", lambda route: route.abort(), times=1)
        page.goto("http://localhost:8000/contact.html", wait_until="domcontentloaded")
        button = page.locator("#contact-submit-button")
        expect(button).to_be_disabled()
        page.reload(wait_until="domcontentloaded")
        expect(button).to_be_enabled()
        button.click()
        expect(page.locator("#form-status")).not_to_be_empty()
        browser.close()
