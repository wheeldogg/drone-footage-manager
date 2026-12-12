# Current State

_Updated: 2026-09-06_

## Just completed: `drone-website/` rebuild

The public site was rebuilt from a single 973-line `index.html` into a five-page static site.
No build step, no dependencies — it is served as files.

**Shipped**
- `index.html`, `services.html`, `licensing.html`, `portfolio.html`, `privacy.html`
- `css/site.css` (design tokens + components), `js/site.js` (progressive enhancement only)
- `images/` — 10 photographs at 4 widths in JPEG + WebP, EXIF stripped, plus an OG card
- `favicon.svg`, `site.webmanifest`, `robots.txt`, `sitemap.xml`
- `README.md` rewritten, `SETUP.md` added

**Key decisions**
- *Kept plain static HTML.* The site is small, changes rarely, and must stay hand-editable. A
  framework would have cost more than it returned.
- *Replaced all Unsplash stock with the owner's own Kerry photography*, sourced from
  `drone-parser-django/media/photos/web/` (Feb 2026 coastal shoot) and
  `photo-processor/static/uploads/` (Nov 2025 Gap of Dunloe shoot). Frames containing identifiable
  people were deliberately excluded.
- *Contact details, domain, form endpoint and compliance credentials are placeholders on purpose.*
  A localhost-only banner in `js/site.js` lists whatever is unfilled. This exists so no fabricated
  contact details or unverified credentials can be published by accident. See `SETUP.md`.
- *Corrected a factual error*: the old site advertised a **DJI Mini 4 Pro**. Every session row in
  `drone-parser-django/db.sqlite3` records a **DJI Mini 3 Pro**. The site now says Mini 3 Pro.
- *Removed unverified trust claims.* The old site asserted "Fully Licensed & Insured" and
  "licensed IAA operator". `GETTING_STARTED.md` lists registration and insurance as pending setup
  tasks, so those claims were replaced with placeholders the owner fills in once true.

**Site facts, and where they came from**
- 48 MP stills at 8064×4536 — measured from the originals in `photo-processor/static/uploads/`
- DJI Mini 3 Pro, 8 shoots, 168 catalogued frames, Nov 2025 – Feb 2026 — from `db.sqlite3`
- Service prices (€120–€250) — from `drone-website/BUSINESS_ANALYSIS.md`
- Licensing rate card and package prices — **drafted, not sourced.** Flagged in `SETUP.md` §3.

## Not touched

`scripts/`, `drone-parser-django/`, `photo-processor/` and the top-level planning documents were
left exactly as found.
