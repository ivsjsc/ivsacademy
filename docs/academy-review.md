## CenterCare customer link correction (25 December 2026)

The owner confirmed the new Firebase migration login is not the correct customer-facing destination. Until the customer URL is approved, all Academy CenterCare links use the existing `/#edtech-consultation` route with EdTech preselection; application and demo labels now describe consultation. The migration hostname is excluded from navigational links. The CenterCare project, customer data and rollout stay unchanged. The previous reachability observations below are historical and do not authorize customer cutover.

# IVS Academy · Release review

**HOLD** pending owner confirmation of publication rights, active contact channels and enquiry delivery. Draft PR #68 remains isolated from production. [Branch preview](https://design-institutional-journey.ivsacademy.pages.dev/) · [Tested application preview](https://3aa01caf.ivsacademy.pages.dev/) · [Inventory](academy-inventory.md).

## Follow-up from 191adee

The homepage, directory, shared navigation, footer, IVS Tech, web design and company profile link to the same EdTech consultation anchor. The shared experience script selects the existing EdTech option only when the service is blank. Generic #contact links and form payloads are unchanged. Pytest covers direct entry and keyboard activation with a prior choice. The branch preview tracks the latest deployment. The comparison below records the preceding application build.

## Product destinations

Existing hostnames failed DNS resolution during testing. This does not establish discontinuation. The static anchors remain usable without client JavaScript. scripts/academy-products.json defines the expected destinations and check:ux validates marked anchors, known retired link patterns and both dynamic recruitment paths.

| Product | Repository evidence | Browser evidence and action |
|---|---|---|
| CenterCare | IVSJSC-VN/centercare firebase.json hosting site centercareivs, also local checkout 70fb4c4b | [CenterCare login](https://centercareivs.web.app/login) returned 200 with the centre login. Includes a new CTA on lkttnn. |
| LearningCare | ivsjsc/learningcare cdc8ff7d8 firebase.json and README | [LearningCare](https://learningcare.web.app/) returned 200 and displayed the parent and student login. |
| Aivy TeacherMatch | ivsjsc/aivy-teachermatch 56b986f54 firebase.json | [Aivy TeacherMatch](https://aivy-teachermatch.web.app/) returned 200 with ESL recruitment branding. School consultation remains separate. |
| IVS Learn | ivsjsc/ivslearning bd973107a firebase.json names ivs-159a7 | Firebase site returned 404. The old io.vn hostname did not resolve. Use /#edtech-consultation with the EdTech option until the owner confirms hosting. |
| IVS LMS | Pages/ivstech.html LMS card and ivslearning repository review | No independent production target established. lms.ivslearning.io.vn did not resolve. Use /#edtech-consultation. |

No login, application or enquiry submitted. Availability beyond public entry screens remains untested. Legacy analytics domain attribution was retained. Links in the web-design portfolio referring to learning content were not treated as teaching jobs.

## Evidence against 943eb35

The preview reproduced six Vietnamese cards under an English heading in Pages/lkttnn.html lines 71–102. Twelve hardcoded nodes now use six title/description pairs. The original sixth card describes franchising, so the translation follows that content. A regression test switches locale, navigates and checks all twelve strings. The directory controller now uses localized profile fields without changing names or profile URLs. The Teacher Hub main content stays English.

On 191adee, Chromium checked 390, 768, 1024 and 1440 px across home, contact, preschool, primary, secondary, language centres, teacher services, pricing, directory, teacher training, international partnerships and Teacher Hub. All 48 loads returned 200. VI, EN and ZH switches produced no detected visible keyed-text mismatch, unexpected Vietnamese prose in the sampled EN/ZH views or horizontal overflow. No first-party resource or script errors observed on that preview. Automated string checks are not a native editorial review. Blocked tracking and YouTube requests emitted browser errors. Embedded content, third-party authentication, real devices and screen readers remain outside these results.

The four-width click test reached primary school → contact, language centre → CenterCare, international teacher → English Hub with visible TeacherMatch CTA and LMS → consultation. All three confirmed product hosts rendered at all four widths. Invalid forms were blocked. No enquiries were transmitted. Additional smoke tests covered keyboard Enter/Escape and search results, no matches and reset.

| Width | Local FCP ms, baseline → current | Resource MB | Homepage axe rule violations |
|---|---|---|---|
| 390 | 488 → 588 | 3.75 → 3.62 | 0 → 0 |
| 768 | 552 → 588 | 3.85 → 3.50 | 0 → 0 |
| 1024 | 572 → 612 | 3.97 → 3.62 | 0 → 0 |
| 1440 | 588 → 600 | 3.85 → 4.26 | 0 → 0 |

Single local Chromium runs at height 900 with analytics blocked. FCP increased 12–100 ms. Transfer rose at 1440. Lazy resources and external fonts vary between runs. These are lab observations only. No claim of field improvement or WCAG certification.

The Vite sub-app build passed in an isolated copy. Vitest passed 1/1 and pytest passed 5/5. The PR application commit passed all five GitHub checks. check:ux passed 489 critical keys and 680 asset references. check:i18n remains a global diagnostic with 346 missing VI keys (403 at baseline) and 7 empty VI values. Static scanning flags 27 HTML files beyond the critical scope. Unreferenced keys were not deleted or filled with placeholders.

## Owner verification register

Locations refer to 943eb35 unless stated. Archived claims should remain off the public journeys until evidence is approved.

| Source and location | Verification needed and treatment |
|---|---|
| b878a34 index.html 422, 426, 430 | 50+ partners, 200+ teachers, 15,000+ students. Counters remain unpublished. |
| Pages/international-partnership.html 282–333, metadata 9–18 | The Power to Inspire, Kinderlink25, IU English Academy camps, university scholarships and cross-industry collaborations. Featured claims and metadata removed pending agreement and logo permissions. |
| Pages/international-partnership.html 275–276 and Pages/lkthcsthpt.html 255 | IIVSA membership withheld pending confirmation. |
| Pages/teachertrain.html 140–165 and teachertrain_vn_obj_6 | Three named testimonials and credential claims withheld pending consent and certificate criteria. |
| Pages/lkttnn.html 76–102, lang/vi.json 2650 and 2668, lkmamnon_why_feature2_desc at 2577 | Confirm franchise terms, proprietary materials and 22 rooms. Replaced promises with descriptions of scope. |
| Pages/bang-gia-tham-khao-gvnn-ivs.html 61–67 | 2025 school and centre rates of USD 15–25 and 18–32 hourly and monthly USD 900–1700 and 1700–2700. Retained packages and quotation links, withheld outdated amounts. |
| learning-materials.html 353, 421, 573, 580 and Pages/webdesign.html 755–784 | Growth, workload, market size, enrolment and cost-saving percentages removed in the affected product blocks. Review the rest of the legacy portfolio separately. |
| curriculum/data/teachers.json entries 1–3 | Confirm consent, qualifications, images, links and availability before release. Profiles are reference only. No current placement guarantee. |
| index.html academy-intro and academy-projects, Pages/lkmamnon.html 63, Pages/lktieuhoc.html 114–117, Pages/lkthcsthpt.html gallery 268–301 | Confirm school attribution and consent to publish photos. Two 2025 image extensions corrected. The missing 2025 Phước Thái photo was withheld. |
| index.html JSON-LD and education-consultation-form, components/footer.html contact block and copyright registration, contact.html 71–74, Pages/international-partnership.html 426–432, Pages/teachertrain.html direct contact block | Reconcile contact vs info mailboxes, individual addresses, Zalo, phone numbers, tax ID, registration and current administrative address. Confirm Google Apps Script, Formspree and Netlify routing on the actual host without sending live leads. Personal prefill removed. Training form returned 401 and now points to the existing consultation journey. |
| contact.html legacy widget loader and Pages/international-partnership.html optional React mount | The duplicate Aivy bundle threw process is not defined and a hardcoded webapp-dist script returned 404. Shared assistant loading remains. Confirm any separate widget requirements. |

## Original redesign baseline


## Scope and decisions

The static Pages site is the source of the marketing experience. The root npm build delegates to a separate React 18 / Vite app. GitHub Pages publishes the repository on pushes to main. This branch changes neither deployment nor analytics configuration. The live homepage matched b878a34 after line-ending normalization.

The original banner mixed three calls to action and placed five expanded lists before the audience choices. The new layout uses the existing logo, navy and cyan navigation, a small orange accent, Be Vietnam Pro and a light reading surface beside the existing Tân Hiệp school photo. The photo and Phước Thái caption come from Pages/lkthcsthpt.html. They document activities without implying a current contract. Four entry points lead into six solution areas. School recruitment points to consultation. International teachers retain their English hub. Product links have a contact alternative. Secondary business apps move to a disclosure. The existing directory expands matching groups and retains its live result count.

The shared CSS and loader carry typography, focus, cards and navigation across public templates. Legacy layouts and interactive apps retain their own content structures. The searchable catalogue has 49 destinations, up from 32. The library now opens Pages/tailieu.html. The legacy learning-materials.html pitch deck remains available under the ecosystem disclosure. See [route and service inventory](academy-inventory.md).
