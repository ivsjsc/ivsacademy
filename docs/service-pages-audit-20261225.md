# IVS Academy – Rà soát các trang dịch vụ (25/12/2026)

Base: production `f0b97a6`. Scope: 102 HTML source files at the root and within Pages; this includes auxiliary applications, verification pages and legacy snapshots, not 102 live routes individually inspected.

## Design and functional repairs

- 12 redesigned pages: Solutions, Education, EdTech, STEAM, Language programmes, Upskill, Teacher quotation, Teacher directory, Legal overview, PSB, Civil disputes and Education interiors. Reused the Consulting visual language with a shared scoped stylesheet; Vietnamese static fallback plus VI/EN/ZH translations.
- Three literal placeholder aliases (Pages/education, Pages/edtech and Pages/consulting) redirect to the corresponding active content, retaining old URLs. Restored Language programmes and the previously blank STEAM page from existing service content.
- Both desktop wide menus are viewport-centred; mobile group headings follow the existing language switch. Equipment and educational interior links go to relevant local content instead of the generic IVS Tech home page. The distinct IVS Tech external website and web-design service remain linked; that separate repository is not deployed by this change.
- Teacher directory retains original data, search and modal behaviour; improved search label, error/loading states, keyboard focus and contrast. Quote choices retain the three existing packages without publishing unverified prices. Contact interest context stays allowlisted and does not prefill personal data or alter endpoint.
- Corrected incorrect kindergarten metadata on five unrelated pages; repaired unambiguous local image paths; replaced unavailable web-design example screenshots with illustrative icons while retaining actual demo links. No new stock claims, prices, teacher availability or partnerships invented.
- Existing CenterCare/IVS Learn consultation destination retained. No real enquiry, purchase, authentication or data write tests.

## Static source audit
Run `python scripts/audit-public-html.py` to repeat the scan. Counts are source occurrences, not HTTP errors or certified accessibility results.

| Metric | Before | After |
| --- | ---: | ---: |
| HTML source files | 102 | 102 |
| Literal placeholder files | 4 | 0 |
| Files with translation gaps | 28 | 24 |
| Files with missing local references | 36 | 14 |
| Missing local reference occurrences | 140 | 91 |

## Remaining backlog (not claimed as fixed)

- Larger legacy editorial pages: English placement, LifeMinds, R&D curriculum, teacher certificates and centre establishment require multilingual content review. Health articles contain mixed mojibake/legacy claims; metadata and images repaired, body content still requires editorial review. No medical/legal advice or assertions were independently validated.
- Remaining local references include story/game/app assets and legacy served-index snapshots; do not remove routes or replace assets without checking their purpose.
- IVS Tech external service and the laptop product catalogue are separate commerce experiences; keep prices, product availability, existing order flow and policies until verified. No broad rewrite of those flows.
- External product links, actual form delivery and physical-device testing remain separate verification tasks.
- Production must be explicitly approved; GitHub main remains behind the directly deployed branch. Do not deploy stale main.
