# IVS Academy redesign review

## Scope and decisions

The static Pages site is the source of the marketing experience. The root npm build delegates to a separate React 18 / Vite app. GitHub Pages publishes the repository on pushes to main. This branch changes neither deployment nor analytics configuration. The live homepage matched b878a34 after line-ending normalization.

The original banner mixed three calls to action and placed five expanded lists before the audience choices. The new layout uses the existing logo, navy and cyan navigation, a small orange accent, Be Vietnam Pro and a light reading surface beside the existing Tân Hiệp school photo. The photo and Phước Thái caption come from Pages/lkthcsthpt.html. They document activities without implying a current contract. Four entry points lead into six solution areas. School recruitment points to consultation. International teachers retain their English hub. Product links have a contact alternative. Secondary business apps move to a disclosure. The existing directory expands matching groups and retains its live result count.

The shared CSS and loader carry typography, focus, cards and navigation across public templates. Legacy layouts and interactive apps retain their own content structures. The searchable catalogue has 49 destinations, up from 32. The library now opens Pages/tailieu.html. The legacy learning-materials.html pitch deck remains available under the ecosystem disclosure. See [route and service inventory](academy-inventory.md).

## Verification

All 120 original HTML paths remain. All 30 sitemap entries resolve to files with matching canonical and Open Graph URLs and local social images. The centre-setup metadata previously described kindergarten. Several other previews used missing assets, an old host or a placeholder.

Local Chromium at 900 px height, cold contexts, analytics requests blocked. One measurement per width. FCP and resource transfer sizes vary with external fonts, lazy loading and cache. Axe counts distinct automated rule violations on the initial homepage. These are not field metrics or accessibility certification.

| Width | FCP ms before → after | Resource MB before → after | Axe rules before → after | Horizontal overflow px before → after |
|---|---|---|---|---|
| 390 | 556 → 508 | 4.72 → 3.85 | 4 → 0 | 76 → 0 |
| 768 | 560 → 512 | 5.06 → 3.85 | 4 → 0 | 52 → 0 |
| 1024 | 564 → 496 | 4.84 → 4.14 | 4 → 0 | 52 → 0 |
| 1440 | 604 → 508 | 4.95 → 3.97 | 3 → 0 | 0 → 0 |

Home, primary partnership, international partnership, library, about, contact, news and Teacher Hub returned 200 with shared header and no horizontal overflow at each width. Tested Enter/Escape, VI → EN → ZH → VI, CenterCare, empty and cleared results, Robotics navigation and invalid consultation submission. No form data sent. Production delivery and external sign-in remain untested.

Run npm run check:ux, npm run check:i18n, npm run build and npm --prefix webapp test -- --run after npm ci --prefix webapp. Serve the root at localhost port 8000 and run pytest -q with requirements.txt and Chromium installed. UX passed for 171 keys and 679 references. Vitest passed 1 test and pytest passed 3. The build writes tracked webapp-dist output, excluded from this review.

## Owner review before release

- DNS lookup failed here for ivslearning.io.vn, its center, care and lms subdomains, and ivslearning.top. Confirm active destinations for all five products. Other homepage external URLs returned HTTP 200 on HEAD. The broader inventory is static and does not prove third-party availability.
- Confirm 50+ partners, 200+ teachers and 15,000+ learners before reinstating the counters. Validate the pitch deck's 2× growth and 70% workload claims, pricing, current recruitment availability, business address, contact mailbox, partnership status for The Power to Inspire and IU English Academy, and publication rights for school photos. No new endorsements inferred.
- The translation checker exits successfully with 403 missing Vietnamese keys (410 on main) and 7 empty values. The static per-template scan flags missing or placeholder keys in 36 files across three locales. Home and shared header/footer pass. Legacy copy, mixed IVS JSC / IVS Academy / Celestech identities and dated news require editorial review.
- 53 shared-loader files outside the sitemap lack canonical tags. Classify aliases, tools and drafts before indexing. Unresolved local hrefs remain in the LEGNAXE part 2 links, memory-match and two served_index snapshots. External placeholder assets remain in some legacy pages. No service, page or sitemap entry was removed.
- No production deployment or merge. Review on real mobile devices and with a screen reader before sign-off.

The translation workflow on main referred to an absent scripts/translation/check_translations_status.js. It now runs the repository i18n report and enforces shared translation and asset validation with check:ux.
