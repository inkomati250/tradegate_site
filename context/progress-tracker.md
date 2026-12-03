# TradeGate Website — Progress Tracker

Last updated: 2026-11-30 (evening) · Owner: Ivan Nkomati

Update after every meaningful change. Record evidence; do not turn plans into completion claims.

## Current state

Live on `main` (deploy 2026-11-14 08:06, commit 61fda3f). Live PostgreSQL now at migration 0022. All tests pass. Branch `feature/service-packages` mirrors `main`.

## Live 2026-11-15 (from branch `feature/partner-hub`)

- **HUB-001 TradeGate Partner Hub, phase 1** (2026-11-15): `/partner-hub/` registration page (5 languages), PartnerProfile model (0024), admin review + suggested matches + dashboard card, owner email per registration, menu/footer links, CTA on partner-search and distributor-search pages, sitemap entry, privacy policy section 10 DE+EN + language-cookie note (0025). Desktop nav made to fit one line at 1024px (language name shown from 1280px). Evidence: 57 tests pass; screenshots desktop/mobile/DE/admin checked. Round 2 (owner feedback): worldwide wording (no Africa/Middle East/Asia examples: footer badge, FAQ, About chips, market-entry meta), Partner Hub vs "Partner with us" cross-links, lighter hub link on service pages. Preview artifact: https://claude.ai/artifact/SvGfRyXhbjwiLg8cigSDJ1. Round 3: admin redesign (top menu instead of left sidebar, new dashboard: KPIs, open enquiries, newest hub companies with match counts, fairs in next 4 months), hub admin with tick-boxes and status badges, optional confirmation email to registering companies in their language (Site Settings → Partner Hub, OFF by default until owner approves the text, 0026). Owner approved push 2026-11-15. 60 tests pass.

- **FIX-CACHE-001** (2026-11-15): after the Partner Hub deploy the owner saw an unstyled admin and cramped menu. Cause: nginx serves /static/ with 30-day browser caching and the CSS URLs never changed, so browsers kept the old CSS. Fix: CSS links carry `?v=<hash of the CSS files>` (context processor `asset_v`), so every CSS change reaches visitors immediately. Partner Hub icons also have fixed width/height.
- **STATS-001 Visitor statistics** (2026-11-15): cookieless first-party statistics (`analytics.py`, `PageVisit`, `VisitStatsMiddleware`): daily unique visitors, page views, countries (DB-IP Country Lite, downloaded monthly by `deploy_manage.sh` to /srv/tradegate/geo/), sources (Google, LinkedIn, AI assistants…), pages, devices, languages, visit-to-lead rates. No IP stored, daily-rotating visitor hash, staff/bots/DNT/GPC not counted, 13-month retention (`prune_visits` on every deploy). Admin: "Visitors" menu + dashboard panels. Privacy policy section 11 DE+EN (migration 0028).

- **UI-HDR-001** (2026-11-15, owner request): header background made fully solid navy (#07111F). It was 95% opaque since June, so at the top of the page the cream page background showed through and the logo looked duller than when scrolled. Logo file and size unchanged (verified pixel-identical).

- **STATS-002** (2026-11-15): first hours of statistics were inflated by scanners (103 "visitors", 1 view each, 27 countries, all direct). Counting now happens only when a real browser runs a tiny script and reports the view to `/v/` (headless/automation, bot user agents, DNT/GPC, staff excluded); one person = one visitor per day. Old rows reset (0029). Inquiry list: Save button readable, company column.

- **WA-001** (2026-11-15, owner request): footer WhatsApp opens a window with a QR code (scan with the phone; WhatsApp opens with a ready greeting) instead of an external link; on phones it opens WhatsApp directly. QR made with segno from Site Settings → WhatsApp URL; verified the rendered code decodes to the right link.
- **SPAM-002** (2026-11-15): both forms: signed start time (bots can no longer fake an old form), keyboard-mash detection (German compounds safe), more spam keywords, rate limit now shared by all gunicorn workers (file cache in prod). Existing honeypot, CSRF, timing and link checks kept.

- **SOC-001** (2026-11-15): footer "Get in touch" now shows Facebook, Instagram and X when filled in under Site Settings (only LinkedIn was ever shown; the other fields were stored but not displayed). Direct links, no QR window (decided: QR only for WhatsApp, where the chat lives on the phone).

- **MAIL-001** (2026-11-15, owner request): info@tradegateconsultants.com replaces ivan.nkomati@tradegateconsultants.com in all stored website text (privacy policy, Impressum, any settings), migration 0030. Phone number in Impressum kept (owner decision: § 5 DDG needs email plus a second fast channel).

- **PRIV-002** (2026-11-15): phone numbers and email addresses on legal pages, footer and About are written as HTML character codes (people see/copy them normally; harvesting bots don't find them); WhatsApp number no longer in page source (base64 in script, QR as image); new `/whatsapp/` page (noindex) for email signatures. Email signature images hosted at /static/website/email/.

## Live 2026-12-03 (owner request: "update it fully")

- **LEGAL-002 Impressum: business ID number.** BZSt letter of 29 Oct 2026 (Drive, Company docs) assigned the Wirtschafts-Identifikationsnummer **DE466155370-00001**. As a Kleinunternehmer we have no USt-IdNr., so § 5 Abs. 1 Nr. 6 DDG requires the W-IdNr. in the Impressum. Migration 0035 inserts it after the § 19 UStG sentence in the German and English part (nothing else changed; skipped if already there). Shown via `protect_contacts` (character codes in the source, normal text on screen). The tax number (Steuernummer) stays off the website on purpose. 97 tests pass.

## Open (owner decision): calendar date check of 2026-11-30

- **FAIR-002 Date check of the whole calendar** (30 Nov 2026, organiser sites and trade-fair databases): 38 of 39 German fairs match. **Control** moved to 11–14 May 2027 (was 27–30 April; organiser site and news of 18 June 2026) → fix prepared but **not live**, waiting for owner go-ahead (or change in admin). **MEDICA 2027** still unconfirmed (sources disagree: 8–11 or 15–18 Nov) → stays "dates to be confirmed". Partner events match the organisers' materials (Aviana 22–24 June, Azerbaijan 8–10 Sept 2027). Re-check dates every few months (FAIR-001).

## Live 2026-11-30 20:55 (owner approved)

- **UI-HERO-001** (owner request: page tops "aligned left, leave much space"): the four pages whose hero had an empty right half now use the same two-column hero as Home, Partner Hub, services and event pages: Trade fair calendar ("Coming up next": both partner events + next German fairs, from the database), About ("At a glance" facts), FAQ ("Ask us directly" with request + WhatsApp), Contact ("Other ways to reach us": reply time, languages, office, WhatsApp, email obfuscated). Text stays left-aligned (readability, consistent with the rest of the site). Mobile: card below the text, no horizontal overflow (checked 390 px on 6 pages). Translations DE/FR/PT/ES. 95 tests pass.

## Live 2026-11-30, round 3: SEO for partner events (owner: "be found as high as possible")

- **SEO-004**: new admin fields per trade fair (Google section): `seo_title`, `seo_description`, `faq_text` (Question | Answer per line). Seeded for both partner events (migration 0033 schema, 0034 content, only fills empty fields): titles/descriptions with exhibitor search terms ("Exhibit at …: Stand Prices & Booking", dates, place, price from); 5 questions and answers each, shown in the Overview tab and given to Google as FAQPage data, translated in DE/FR/PT/ES (title pattern + keys in `scripts/i18n_partner_materials.py`; JSON-LD translated server-side).
  - Event JSON-LD for partner events: images (banner, materials, logo), Offer (url to our packages, TradeGate as seller; no single price figure to avoid misleading per-m² values), never the organiser; `inLanguage` on translated pages.
  - Event banner as og:image/twitter:image (LinkedIn/WhatsApp previews); og:image size tags only for the default image.
  - Sitemap: partner events priority 0.9 (German fairs 0.6).
  - IndexNow: key file `/<INDEXNOW_KEY>.txt`; `manage.py indexnow` submits home, calendar and partner event pages (all languages) to Bing/Yandex/Seznam/Naver after every deploy (never blocks a deploy).
  - Facts checked 2026-11-30: Google did not yet show any TradeGate page for "Azerbaijan Mining Expo 2027" (results: organiser's LinkedIn, tradefairdates.com, expomap, UzDaily).
  - **Owner to do:** Search Console → URL inspection → "Request indexing" for both event pages (EN); ask both organisers to list TradeGate with a link to our event page; post the pages on LinkedIn.
  - 95 tests pass.

## Live 2026-11-30 (owner go-ahead "update GitHub and the server")

- **EVT-002 Partner agreements signed; event materials** (owner request 2026-11-30). Gmail evidence: Aviana countersigned by us 23 Nov, prices confirmed unchanged 25 Nov, approved materials 27 Nov; Azerbaijan agency agreement countersigned 30 Nov (Germany from 1 Jan 2027), organiser allows listing now if the page says German sales start 1 Jan 2027.
  - `TradeFair.booking_notice` shown on the event page, lead card, home partner cards and calendar cards. Azerbaijan: "Sales activities for companies based in Germany start on 1 January 2027. Companies from other countries can book now."
  - `TradeFairMaterial` (admin inline): images/floor plans (public, watermarked) and protected PDFs; shown only with materials permission AND "Organiser contacts removed".
  - Migrations 0031 (schema: materials, downloads, Inquiry.source/trade_fair, booking_notice) + 0032 (seed: publish both, Azerbaijan notice, official banners, watermarked images; idempotent, read-only-media tolerant).
  - Materials are TradeGate editions: organiser contact page replaced, website footers, cover logos/social row, links, PDF structure tree/metadata removed (all objects/streams checked); floor plans cropped above organiser contacts; Aviana QR replaced by "Stand bookings via TradeGate", contact bar cropped. Not used: Aviana brochure (61 MB), Aviana video, both application forms (bank details).
- **LEAD-001 Protected brochure + compact partner page** (owner request 2026-11-30): tabs, image viewer with full-screen view, sticky lead form, mobile "Get the brochure" bar; brochure request creates an Inquiry (source "Brochure request", event linked), emails us (Germany note when relevant) and the company (5 languages) with a personal signed link (14 days, 10 downloads); PDF stamped per company (pypdf, new dependency) and logged; PDFs in PRIVATE_MEDIA_ROOT, never in Git (public repo). Expired-link page; `/brochure/` disallowed in robots.txt. German fair pages unchanged. 91 tests pass.
  - **Owner to do:** upload the Azerbaijan prospectus once in admin (Trade fairs → Azerbaijan Mining Expo 2027 → Event materials → kind "Document", file under "Protected PDF", tick "Organiser contacts removed"). Until then requests are answered personally ("we send within one working day").
  - Privacy policy does not yet mention brochure requests explicitly (contact-form section covers storing enquiries); owner to decide on wording.

## Completed (all live)

| Date | Change | Evidence |
| --- | --- | --- |
| 2026-11-13/14 | Service packages, detailed service cards, organiser page, founder section, LinkedIn, view-only founder photo (v3), new gateway logo and favicons | Commits 37b2ae4 … 90693ca; owner reviewed in preview |
| 2026-11-14 | Trade fair calendar (39 German fairs 2027, by month, sector filter), homepage marquee, fair detail pages, .ics, Event schema | a6e9d9e, f1f4e79 |
| 2026-11-14 | Partner events separated; admin-editable packages, team and fairs; branded admin | 5fa5d41 |
| 2026-11-14 | Two partner events (Aviana, Azerbaijan) with descriptions, organiser prices, logos, "banner coming soon" placeholder, price-list image field | 1a257c3 |
| 2026-11-14 | Partner events never show organiser link/name; German fairs show "Official link not available" when no link; Asia-Pacific Sourcing URL fixed | ee2dcea, 3a9e81d |
| 2026-11-14 | SEO: compiled CSS (faster), full meta/OG/Twitter tags, business/service/FAQ/breadcrumb/event schema, complete sitemap, new social image | fd0577b |
| 2026-11-14 | Five languages (EN/DE/FR/PT/ES) with flag picker; favicon fix for Google results | 62d99d8; coverage script showed only identical words/company names untranslated |
| 2026-11-14 | Six context files + entry files | c388056 |
| 2026-11-14 | Deploy now migrates the LIVE database (with backup first); partner events published as in the approved preview | this commit |

## Known issues / open questions

| ID | Issue | Status |
| --- | --- | --- |
| EVT-001 | Live calendar empty and partner section missing. Root cause (read-only server diagnostics 2026-11-14): the deploy ran `migrate` without the live settings, so it migrated a local SQLite file; live PostgreSQL `tradegate_db` stayed at migration 0008 (0009–0021 never applied, no TradeFair/ServicePackage/TeamProfile tables). Fix: `scripts/deploy_manage.sh` loads `/srv/tradegate/.env`, backs up the live DB to `/srv/tradegate/backups/` before migrating, then migrates the live DB. Owner asked to show the two partner events as in the preview (migration 0022). | Fixed and verified 2026-11-14 08:07: live home shows partner section (both logos) + German carousel; /trade-fairs/ lists all fairs; DE/FR versions; logos/CSS/favicon served (200); 0 organiser links/names; backup db-20261114-070630.dump |
| SEO-001 | Google still shows grey globe until it recrawls; owner to request indexing in Search Console | Waiting for Google |
| SEO-003 | Sitemap listed all 267 URLs under example.com (Django Sites default) → Search Console "URL not allowed". Fixed 15 Nov 2026: sitemaps use DJANGO_SITE_URL / Site domain / www.tradegateconsultants.com; migration 0023 sets the Site domain. Resubmitted: Success, 267 pages discovered | Done |
| SEO-002 | Search Console / Bing verification codes not yet set (`GOOGLE_SITE_VERIFICATION`, `BING_SITE_VERIFICATION`) | Owner |
| MEDIA-001 | nginx serves `/media/` | Verified 2026-11-14 (logos 200 image/webp) |
| FAIR-001 | MEDICA 2027 dates unconfirmed (Team France lists 15–18 Nov 2027) | Watch organiser |
| I18N-001 | Text added later in admin (new fairs, prices) stays English in other languages until added to `website/locale/*.json` | By design; translate on request |

## Next steps (owner's order)

1. Resolve EVT-001.
2. When Aviana is countersigned: tick materials permission + published; upload official logo/banner/brochure (no organiser contacts on them).
3. Search Console + Google Business Profile.
4. Optional: FAQ editable in admin.
