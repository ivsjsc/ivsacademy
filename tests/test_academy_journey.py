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


def test_centercare_links_route_to_consultation():
    root = Path(__file__).resolve().parents[1]
    destination = "/#edtech-consultation"
    urls = json.loads((root / "scripts/academy-products.json").read_text(encoding="utf-8"))
    assert urls["center"] == destination
    pages = ("/", "/Pages/lkttnn.html", "/Pages/apps/ivsapps.html",
             "/Pages/ivstech.html", "/Pages/webdesign.html", "/learning-materials.html")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route("**/*", lambda route: route.continue_() if route.request.method == "GET" else route.abort())
        for path in pages:
            page.goto("http://localhost:8000" + path, wait_until="domcontentloaded")
            links = page.locator('a[data-ivs-product="center"]')
            expect(links.first).to_have_attribute("href", destination)
            assert all(href == destination for href in links.evaluate_all("(links) => links.map(a => a.getAttribute('href'))"))
            assert page.locator('[href*="centercareivs.web.app"]').count() == 0
            assert page.locator('[src*="centercareivs.web.app"]').count() == 0
        page.goto("http://localhost:8000/Pages/lkttnn.html", wait_until="domcontentloaded")
        page.locator('main a[data-ivs-product="center"]').first.press("Enter")
        expect(page).to_have_url("http://localhost:8000" + destination)
        expect(page.locator("#form-service")).to_have_value("EdTech")
        expect(page.locator('#edtech-consultation')).to_be_in_viewport()
        browser.close()


def test_consulting_cards_with_and_without_translations():
    root = Path(__file__).resolve().parents[1]
    locales = {lang: json.loads((root / "lang" / f"{lang}.json").read_text(encoding="utf-8"))
               for lang in ("vi", "en", "zh")}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        noscript = browser.new_context(java_script_enabled=False)
        fallback = noscript.new_page()
        fallback.goto("http://localhost:8000/consulting.html")
        expect(fallback.locator("main h1")).to_have_text(locales["vi"]["tuvan_hero_title"])
        expect(fallback.locator("[data-consulting-card]")).to_have_count(18)
        for title in fallback.locator("[data-consulting-card] h3").all_text_contents():
            assert title.strip()
        noscript.close()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto("http://localhost:8000/consulting.html", wait_until="domcontentloaded")
        expect(page.locator("[data-consulting-card]")).to_have_count(18)
        page.wait_for_function("window.langSystem && window.langSystem.isLoaded")
        for lang in ("vi", "en", "zh"):
            page.evaluate("lang => window.changeLanguage(lang)", lang)
            for node in page.locator("main [data-lang-key]").all():
                key = node.get_attribute("data-lang-key")
                assert locales[lang][key].strip()
                expect(node).to_have_text(locales[lang][key])
            expect(page).to_have_title(locales[lang]["tuvan_page_title"])
        for width in (390, 768, 1024, 1440):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        expect(page.locator('[data-consulting-card="languages"]')).to_have_attribute("href", "/Pages/ivslanguages.html")
        expect(page.locator(".consulting-contact a")).to_have_attribute("href", "/contact.html")
        browser.close()


def test_partnership_pages_responsive_multilingual_and_contact_context():
    root = Path(__file__).resolve().parents[1]
    locales = {lang: json.loads((root / "lang" / f"{lang}.json").read_text(encoding="utf-8"))
               for lang in ("vi", "en", "zh")}
    config = (
        ("lkmamnon", 4, "kindergarten_partnership", "nav_services_education_kindergarten"),
        ("lktieuhoc", 3, "school_partnership_primary", "nav_services_education_primary"),
        ("lkthcsthpt", 6, "school_partnership_secondary", "nav_services_education_secondary_high"),
        ("lkttnn", 6, "language_center_partnership", "nav_services_education_language_centers"),
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 390, "height": 844})
        context.route("**/*", lambda route: route.abort()
                      if route.request.method != "GET" or "youtube" in route.request.url
                      else route.continue_())
        fallback_context = browser.new_context(java_script_enabled=False)
        fallback_context.route("**/*", lambda route: route.abort()
                               if "youtube" in route.request.url else route.continue_())
        page = context.new_page()
        fallback = fallback_context.new_page()
        for name, count, interest, topic_key in config:
            url = "http://localhost:8000/Pages/" + name + ".html"
            fallback.goto(url, wait_until="domcontentloaded")
            expect(fallback.locator("main h1")).not_to_be_empty()
            expect(fallback.locator("#partnership-areas .partnership-card")).to_have_count(count)
            page.goto(url, wait_until="domcontentloaded")
            expect(page.locator("main h1")).to_be_visible()
            expect(page.locator("#ivs-main-header")).to_be_visible()
            assert page.locator(".partnership-breadcrumb").evaluate(
                "el => el.getBoundingClientRect().top >= document.querySelector('#ivs-main-header').getBoundingClientRect().bottom"
            )
            expect(page.locator("#partnership-areas .partnership-card")).to_have_count(count)
            expect(page.locator(".partnership-related-grid a")).to_have_count(3)
            page.wait_for_function("window.langSystem && window.langSystem.isLoaded")
            for lang in ("vi", "en", "zh"):
                page.evaluate("lang => window.changeLanguage(lang)", lang)
                for node in page.locator("main [data-lang-key]").all():
                    key = node.get_attribute("data-lang-key")
                    expect(node).to_have_text(locales[lang][key].strip())
                expect(page).to_have_title(locales[lang][name + "_page_title"])
                for width in (390, 768, 1024, 1440):
                    page.set_viewport_size({"width": width, "height": 900})
                    assert page.locator("main").evaluate(
                        "el => el.scrollWidth <= el.clientWidth + 1"
                    )
                    assert page.locator(".partnership-hero-copy").evaluate(
                        "el => el.scrollWidth <= el.clientWidth + 1"
                    )
            page.locator(".partnership-actions a").first.press("Enter")
            expect(page).to_have_url(url + "#partnership-contact")
            page.locator(".partnership-contact a").click()
            expect(page.locator("#partnership-contact-context")).to_be_visible()
            expect(page.locator('input[name="source_page"]')).to_have_value(
                "contact.html?interest=" + interest
            )
            expect(page.locator("#message")).to_have_value("")
            page.wait_for_function("window.langSystem && window.langSystem.isLoaded")
            page.evaluate("window.changeLanguage('en')")
            expect(page.locator("#partnership-contact-topic")).to_have_text(locales["en"][topic_key])
        page.goto("http://localhost:8000/contact.html?interest=unknown")
        expect(page.locator("#partnership-contact-context")).to_be_hidden()
        expect(page.locator('input[name="source_page"]')).to_have_value("contact.html")
        browser.close()


def test_solution_directory_pages_and_navigation():
    root = Path(__file__).resolve().parents[1]
    locales = {lang: json.loads((root / "lang" / f"{lang}.json").read_text(encoding="utf-8"))
               for lang in ("vi", "en", "zh")}
    pages = {
        "/solutions.html": 6, "/education.html": 8,
        "/Pages/ivscelestech.html": 4, "/Pages/steambyivs.html": 4,
        "/Pages/ivslanguages.html": 5, "/Pages/upskill.html": 6,
        "/Pages/psb_introduction.html": 6, "/Pages/legal_consulting.html": 6,
        "/Pages/litigation_consulting.html": 3,
        "/Pages/bang-gia-tham-khao-gvnn-ivs.html": 3,
        "/Pages/ivscelestech-tcnoithat.html": 10,
    }
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 390, "height": 844})
        context.route("**/*", lambda route: route.continue_()
                      if route.request.method == "GET" else route.abort())
        page = context.new_page()
        fallback_context = browser.new_context(java_script_enabled=False)
        fallback = fallback_context.new_page()
        for route, count in pages.items():
            url = "http://localhost:8000" + route
            fallback.goto(url, wait_until="domcontentloaded")
            expect(fallback.locator("main h1")).not_to_be_empty()
            expect(fallback.locator("[data-directory-card]")).to_have_count(count)
            page.goto(url, wait_until="domcontentloaded")
            expect(page.locator("#ivs-main-header")).to_be_visible()
            expect(page.locator("[data-directory-card]")).to_have_count(count)
            page.wait_for_function("window.langSystem && window.langSystem.isLoaded")
            for lang in ("vi", "en", "zh"):
                page.evaluate("lang => window.changeLanguage(lang)", lang)
                for node in page.locator("main [data-lang-key]").all():
                    key = node.get_attribute("data-lang-key")
                    expect(node).to_have_text(locales[lang][key].strip())
                for width in (390, 768, 1024, 1440):
                    page.set_viewport_size({"width": width, "height": 900})
                    assert page.locator("main").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
                    assert page.locator(".consulting-hero").evaluate(
                        "el => el.getBoundingClientRect().top >= document.querySelector('#ivs-main-header').getBoundingClientRect().bottom - 1"
                    )
        # Legacy aliases must lead to real pages rather than returning placeholder text.
        for source, target in [
            ("/Pages/education.html", "/education.html"),
            ("/Pages/edtech.html", "/Pages/ivscelestech.html"),
            ("/Pages/consulting.html", "/consulting.html")
        ]:
            page.goto("http://localhost:8000" + source)
            expect(page).to_have_url("http://localhost:8000" + target)
        # Quote package and new enquiry interest context, no real form submission.
        page.goto("http://localhost:8000/Pages/bang-gia-tham-khao-gvnn-ivs.html")
        page.locator('[data-directory-card="school"] a').click()
        expect(page.locator("#partnership-contact-context")).to_be_visible()
        expect(page.locator('input[name="source_page"]')).to_have_value(
            "contact.html?service=foreign-teacher-school"
        )
        expect(page.locator("#message")).to_have_value("")
        page.goto("http://localhost:8000/solutions.html")
        page.locator("#directory-contact a").click()
        expect(page.locator("#partnership-contact-context")).to_be_visible()
        expect(page.locator('input[name="source_page"]')).to_have_value("contact.html?interest=solutions")
        expect(page.locator("#message")).to_have_value("")
        # Ensure the two wide menus fit the viewport at desktop widths.
        page.goto("http://localhost:8000/solutions.html")
        for width in (1200, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            for key in ("nav_services", "nav_solutions"):
                toggle = page.locator(f'.desktop-nav-dropdown-toggle:has([data-lang-key="{key}"])')
                expect(toggle).to_be_visible()
                toggle.click()
                mega = toggle.locator("xpath=following-sibling::div[contains(@class,'desktop-mega-menu')]")
                expect(mega).to_be_visible()
                assert mega.evaluate(
                    "el => {const r=el.getBoundingClientRect(); return r.left >= -1 && r.right <= window.innerWidth + 1}"
                )
                assert mega.evaluate(
                    "el => getComputedStyle(el.firstElementChild).gridTemplateColumns.split(' ').length"
                ) == (2 if key == "nav_services" else 3)
                page.keyboard.press("Escape")
        browser.close()


def test_teacher_directory_search_details_and_error_state():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto("http://localhost:8000/Pages/teacher-lists-available.html")
        cards = page.locator("#teacher-list-container .teacher-card")
        expect(cards.first).to_be_visible()
        first_name = cards.first.locator("h2").inner_text()
        search = page.locator("#teacher-search-input")
        search.fill(first_name)
        expect(cards.first.locator("h2")).to_have_text(first_name)
        cards.first.locator(".teacher-details").click()
        expect(page.locator("#teacher-modal")).to_be_visible()
        expect(page.locator("#teacher-modal-title")).to_have_text(first_name)
        page.keyboard.press("Escape")
        expect(page.locator("#teacher-modal")).to_be_hidden()
        search.fill("unmatched-test-query-xyz")
        expect(page.locator("#no-results-state")).to_be_visible()
        page.locator("#clear-search-btn").click()
        expect(cards.first).to_be_visible()
        assert page.locator("main").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
        page.route("**/curriculum/data/teachers.json*", lambda route: route.abort())
        page.reload(wait_until="domcontentloaded")
        expect(page.locator("#teacher-load-error")).to_be_visible()
        expect(page.locator("#no-results-state")).to_be_hidden()
        browser.close()


def test_it_training_navigation_filters_faq_and_private_consultation():
    root = Path(__file__).resolve().parents[1]
    locale = {lang: json.loads((root / "lang" / f"{lang}.json").read_text(encoding="utf-8"))
              for lang in ("vi", "en", "zh")}
    routes = ["training", "software", "hardware", "network", "programming", "robotics"]
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 390, "height": 844})
        context.route("**/*", lambda route: route.continue_() if route.request.method == "GET" else route.abort())
        page = context.new_page()
        nojs = browser.new_context(java_script_enabled=False).new_page()
        for route in routes:
            url = "http://localhost:8000/Pages/it-" + route + ".html"
            nojs.goto(url, wait_until="domcontentloaded")
            expect(nojs.locator("main h1")).not_to_be_empty()
            expect(nojs.locator(".faq details").first).to_be_visible()
            page.goto(url, wait_until="domcontentloaded")
            expect(page.locator("#ivs-main-header")).to_be_visible()
            page.wait_for_function("window.langSystem && window.langSystem.isLoaded")
            for lang in ("vi", "en", "zh"):
                page.evaluate("lang => window.changeLanguage(lang)", lang)
                for node in page.locator("main [data-lang-key]").all():
                    key = node.get_attribute("data-lang-key")
                    expect(node).to_have_text(locale[lang][key].strip())
                for width in (320, 390, 768, 1024, 1440):
                    page.set_viewport_size({"width": width, "height": 900})
                    assert page.locator("main").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
                    assert page.locator(".hero-layout").evaluate("el => el.scrollWidth <= el.clientWidth + 1")
                    assert page.locator(".hero").evaluate(
                        "el => el.getBoundingClientRect().top >= document.querySelector('#ivs-main-header').getBoundingClientRect().bottom - 1"
                    )
            if route != "training":
                expect(page.locator("#it-locale-note")).to_be_visible()
                page.evaluate("window.changeLanguage('vi')")
                expect(page.locator("#it-locale-note")).to_be_hidden()
            page.locator(".faq details summary").first.press("Enter")
            expect(page.locator(".faq details").first).to_have_attribute("open", "")
        page.goto("http://localhost:8000/Pages/it-training.html")
        expect(page.locator("#course-cards-grid .course-card:visible")).to_have_count(6)
        for route in routes[1:]:
            page.locator(f'#course-filter-container [data-filter="{route}"]').click()
            expect(page.locator(f'#course-filter-container [data-filter="{route}"]')).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#course-cards-grid .course-card:visible")).to_have_count(1)
            expect(page.locator(f'#course-cards-grid [data-category="{route}"]')).to_be_visible()
            expect(page.locator("#course-filter-count")).to_have_text("1")
        page.locator('#course-filter-container [data-filter="all"]').click()
        expect(page.locator("#course-cards-grid .course-card:visible")).to_have_count(6)
        consult = page.locator("#consult-form form")
        assert consult.locator('input[name="fullname"],input[name="email"],input[name="phone"]').count() == 0
        consult.locator('select[name="topic"]').select_option("programming")
        consult.locator('button[type="submit"]').click()
        expect(page).to_have_url("http://localhost:8000/contact.html?topic=programming")
        expect(page.locator("#partnership-contact-context")).to_be_visible()
        expect(page.locator('input[name="source_page"]')).to_have_value("contact.html?topic=programming")
        expect(page.locator("#message")).to_have_value("")
        browser.close()


def test_shared_header_menu_geometry_keyboard_pointer_and_mobile():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto("http://localhost:8000/Pages/it-training.html", wait_until="domcontentloaded")
        menus = page.locator("#ivs-main-header .desktop-dropdown-container")
        expect(menus).to_have_count(4)
        # Wait for controller to materialise aria-controls.
        expect(menus.first.locator("button")).to_have_attribute("aria-expanded", "false")
        page.wait_for_function("window.IVSHeaderController && window.IVSHeaderController._ivs_initialized")
        for width in (1200, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            for index in range(4):
                menu = menus.nth(index)
                trigger = menu.locator(".desktop-nav-dropdown-toggle")
                panel = menu.locator(".desktop-dropdown, .desktop-mega-menu")
                trigger.hover()
                expect(trigger).to_have_attribute("aria-expanded", "true")
                expect(panel).to_have_attribute("aria-hidden", "false")
                expect(page.locator(".desktop-nav-dropdown-toggle[aria-expanded='true']")).to_have_count(1)
                geometry = panel.evaluate(
                    "el => {const r=el.getBoundingClientRect();return {left:r.left,right:r.right,top:r.top,headerBottom:document.querySelector('#ivs-main-header').getBoundingClientRect().bottom,viewport:document.documentElement.clientWidth};}"
                )
                assert geometry["left"] >= 0 and geometry["right"] <= geometry["viewport"] + 1 and geometry["top"] >= geometry["headerBottom"] - 1, (width, index, geometry)
                panel.locator("a").first.hover()
                expect(trigger).to_have_attribute("aria-expanded", "true")
                page.mouse.move(4, 600)
                expect(trigger).to_have_attribute("aria-expanded", "false")
        trigger = menus.nth(1).locator(".desktop-nav-dropdown-toggle")
        panel = menus.nth(1).locator(".desktop-mega-menu")
        trigger.focus()
        trigger.press("ArrowDown")
        expect(trigger).to_have_attribute("aria-expanded", "true")
        expect(panel.locator("a").first).to_be_focused()
        page.keyboard.press("End")
        expect(panel.locator("a").last).to_be_focused()
        page.keyboard.press("Escape")
        expect(trigger).to_be_focused()
        expect(trigger).to_have_attribute("aria-expanded", "false")
        page.locator("#lang-main-btn").click()
        expect(page.locator("#lang-dropdown")).to_be_visible()
        page.keyboard.press("End")
        expect(page.locator("#lang-dropdown [role='menuitem']").last).to_be_focused()
        page.keyboard.press("Escape")
        expect(page.locator("#lang-dropdown")).to_be_hidden()
        # Mobile panel remains reliable across both mobile and tablet widths
        # and has a deterministic closed state with reduced motion.
        page.emulate_media(reduced_motion="reduce")
        for width in (390, 768, 1024):
            page.set_viewport_size({"width": width, "height": 900})
            mobile_open = page.locator("#mobile-menu-open-btn")
            mobile_panel = page.locator("#ivs-mobile-menu-panel")
            mobile_open.click()
            expect(mobile_panel).to_have_attribute("aria-hidden", "false")
            try:
                expect(page.locator("#mobile-menu-close-btn")).to_be_focused()
            except AssertionError:
                print("Drawer focus state:", width, page.evaluate("""() => {
                    const p = document.querySelector('#ivs-mobile-menu-panel');
                    const b = document.querySelector('#mobile-menu-close-btn');
                    const active = document.activeElement?.id;
                    const controller = window.IVSHeaderController;
                    const state = {active,panel:p.className,inert:p.inert,
                      buttonInertAncestor:!!b.closest('[inert]'),sameButton:controller.mobileCloseBtn===b,
                      buttonTabIndex:b.tabIndex,buttonDisabled:b.disabled,
                      openInPanel:p.contains(controller.mobileOpenBtn),
                      panelStyle:getComputedStyle(p).visibility,buttonStyle:getComputedStyle(b).visibility,
                      rect:b.getBoundingClientRect().toJSON()};
                    b.focus({preventScroll:true}); state.manualFocus=document.activeElement?.id; return state;
                }"""))
                raise
            toggle = mobile_panel.locator('[aria-controls="submenu-services"]')
            toggle.click()
            expect(toggle).to_have_attribute("aria-expanded", "true")
            expect(mobile_panel.locator("#submenu-services")).to_have_attribute("aria-hidden", "false")
            expect(mobile_panel.locator('#submenu-services a[href="/Pages/it-training.html"]')).to_be_visible()
            other = mobile_panel.locator('[aria-controls="submenu-solutions"]')
            other.click()
            expect(toggle).to_have_attribute("aria-expanded", "false")
            expect(other).to_have_attribute("aria-expanded", "true")
            page.keyboard.press("Escape")
            expect(mobile_panel).to_be_hidden()
            expect(mobile_open).to_be_focused()
            assert page.evaluate("!document.body.classList.contains('menu-open')")
        browser.close()
