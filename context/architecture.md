# TradeGate Website — Architecture

## Stack

- Django 5.0.2, Python 3; gunicorn behind nginx on the VPS; PostgreSQL in production (env-configured), SQLite locally (`db.sqlite3`, never committed).
- Settings: `tradegate/settings/{base,dev,prod}.py`, values from environment (`env`, `env_bool`).
- Styling: Tailwind compiled to `website/static/website/css/site.css` (config in `tailwind/`, rebuild with `bash scripts/build_css.sh`, commit the CSS). `DJANGO_USE_TAILWIND_CDN=true` switches back to the old CDN script without a code change.
- Fonts: Google Fonts (Sora, DM Sans). No JS framework; small inline scripts.

## Deployment

`.github/workflows/deploy-prod.yml` on push to `main`: fetch + `reset --hard origin/main`, pip install, then `scripts/deploy_manage.sh` (loads the live settings from `/srv/tradegate/.env`, backs up the live PostgreSQL database `tradegate_db` to `/srv/tradegate/backups/`, `makemigrations --check`, `check --deploy`, `migrate`, `collectstatic`), restart gunicorn, reload nginx. Never run `manage.py` on the server without the live settings: it falls back to development settings and a local SQLite file. Media: `/srv/tradegate/media` (outside the app folder, public via nginx). Protected files: `/srv/tradegate/private` (`PRIVATE_MEDIA_ROOT`, never served by nginx; created by `deploy_manage.sh`). Static: `/srv/tradegate/staticfiles`.

**Pushing to `main` = going live.** Only with the owner's go-ahead.

Backups: branches `backup/pre-overhaul-2026-11-14` (site before the overhaul, 045e7a4) and `backup/pre-seo-2026-11-14` (3a9e81d). Tags cannot be pushed from the assistant environment; use backup branches. Every change is a separate commit, revertable on its own.

## App `website`

| Area | Files |
| --- | --- |
| Models | `models.py`: SiteSettings, NavigationItem, Inquiry, LegalPage, Service/Industry/ProcessStep, **TradeFair** (kind `germany`/`represented`, materials_permission, logo, cover_image, brochure, packages_text, packages_image, packages_note, is_published, show_in_carousel), **ServicePackage**, **TeamProfile**, **PartnerProfile** (Partner Hub: status pending/approved/introduced/paused/archived; partner_types and target_regions stored as comma-separated codes) |
| Static content | `content.py`: SERVICE_PAGES, SERVICE_NAV, ORGANISER_NAV, FOUNDER, FAIR_DISCLAIMER, FAIR_CATEGORIES (DB packages/team override these when present) |
| Views | `views.py`: home, service_landing, trade_fairs, trade_fair_detail, trade_fair_ics, contact (saves Inquiry, emails CONTACT_RECIPIENT_EMAIL, spam/rate-limit checks), partner_pool (`/partner-hub/`: saves PartnerProfile as pending, emails owner with match suggestions), about, faq, legal_page |
| Partner Hub | `partner_pool.py`: regions, countries, sectors, partner types and the rule-based matcher (`score`, `suggestions_for`: regions must fit both ways; needs same sector or ≥2 shared terms). Admin shows suggested matches on each company. Texts translated via `scripts/i18n_partner_hub.py` (country names from CLDR/Babel, script-time only) |
| SEO | `seo.py` (Organization/ProfessionalService + WebSite schema on every page, breadcrumbs, FAQPage), `sitemaps.py` (static, services, legal, trade fairs, translated versions), robots.txt, `/favicon.ico`, `/site.webmanifest` in `tradegate/urls.py` |
| Languages | `i18n.py` + `middleware.py` (LanguageMiddleware) + `locale/{de,fr,pt,es}.json`; picker `templates/website/partials/lang_picker.html` |
| Admin | `admin.py` + `templates/admin/` + `static/website/admin/tradegate-admin.css`. Top menu bar in `base_site.html` (left nav sidebar disabled), dashboard `tradegate_index.html` (figures from `_tradegate_index`), menu badges from `_tradegate_each_context` |
| Seeds | migrations 0013/0015/0016/0018 seed fairs, packages, founder, partner events; seed logos in `website/seed/` |

## Invariants

- Partner events (`kind=represented`): published only with `materials_permission`; `official_url` is cleared on save; organiser name and links never rendered.
- Partner event materials (`TradeFairMaterial`): shown only when `contacts_removed` is ticked; files must be TradeGate editions without organiser phones, emails, websites, QR codes, social media or company names. Images/floor plans: public `file` (watermarked). Brochures: `private_file` (PrivateStorage, no URL), delivered only by `brochure_download` (`/brochure/<signed token>/`, `website/brochures.py`): token = inquiry + material, 14 days, 10 downloads, every page stamped with company/email via pypdf, each download logged in `DocumentDownload` (no IP). `/brochure/` is disallowed in robots.txt. Application forms and contracts stay off the website.
- The GitHub repository is public: never commit brochures, contracts or anything organiser-confidential (`website/seed/**/*.pdf` is git-ignored). Upload protected PDFs in admin.
- Partner event page (`partials/partner_event_body.html`) is separate from German calendar pages; German fair pages are unchanged.
- SEO for events: `seo_title`/`seo_description`/`faq_text` in admin; FAQ and Event JSON-LD translated server-side (`_tr` in views.py) because the page translator never touches JSON-LD; partner event JSON-LD never contains the organiser. IndexNow runs on every deploy (`manage.py indexnow`).
- German fairs: link to the official site only if `official_url` is set, otherwise "Official link not available".
- Contact form: every valid enquiry is saved; email failure never loses the enquiry; emails stay English.
- Translations happen on finished HTML; scripts, styles, JSON-LD and `translate="no"` elements are never touched. Admin, static, media, sitemap are never translated.
- Partner Hub: profiles are never public; contact details are passed on only after the company agrees in each case; no automatic emails to companies; matches are suggestions for us to check. Privacy policy section 10 (DE+EN) covers it (migration 0025, append-only).
- CSS links must keep `?v={{ asset_v }}` (nginx caches /static/ for 30 days).
- Visitor statistics never store IP addresses; owner/staff visits, bots, DNT/GPC are excluded; retention 400 days.
- Founder photo is a CSS background (not downloadable by right-click).
- Migrations must not fail on a read-only media folder.
