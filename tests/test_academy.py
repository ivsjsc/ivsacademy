import re

from playwright.sync_api import expect, sync_playwright


def test_academy_directory_and_consultation():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        submissions = []

        def block_submission(route):
            submissions.append(route.request.method)
            route.abort()

        page.route("https://formspree.io/**", block_submission)
        page.goto("http://localhost:8000/", wait_until="domcontentloaded")
        menu = page.locator(".desktop-nav-dropdown-toggle").first
        expect(menu).to_be_visible()
        menu.press("Enter")
        expect(menu).to_have_attribute("aria-expanded", "true")
        page.keyboard.press("Escape")
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(menu).to_be_focused()

        search = page.locator("#service-directory-search")
        links = page.locator(".ivs-service-link")
        expect(page.locator(".ivs-service-directory__status")).to_have_text(
            re.compile(r".*\d+.*")
        )
        total = links.count()
        assert total >= 49
        search.fill("CenterCare")
        expect(page.locator(".ivs-service-link:visible")).to_have_count(1)
        search.fill("zzz-no-results")
        expect(page.locator(".ivs-service-directory__empty")).to_be_visible()
        search.fill("")
        expect(page.locator(".ivs-service-link:not([hidden])")).to_have_count(total)
        form = page.locator("#education-consultation-form")
        form.evaluate("form => form.requestSubmit()")
        expect(form.locator("input:invalid").first).to_be_attached()
        assert not submissions
        browser.close()
