# Carpet Hero pSEO — Design Spec
**Date:** 2026-03-17
**Status:** Build complete. Deployment pending.

---

## Overview

A programmatic SEO microsite hosted at `guides.carpethero.ca` (GitHub Pages). Targets local carpet cleaning searches across Calgary neighbourhoods and service-specific queries. Built as a static site separate from the main GoDaddy site at carpethero.ca.

---

## Architecture

**Repo:** `github.com/aeothis/carpet-hero-seo` (under the `aeothis` GitHub org)
**Live URL:** `guides.carpethero.ca` (GitHub Pages, CNAME file already in repo root)
**Generator:** Python/Jinja2 (`seo/generate.py`) — run locally, commit output
**Pages source:** GitHub Pages is configured to serve from `main` branch, root `/` (not `/docs` or a separate branch)

The 40 service pages and 20 guide pages are already generated and committed. Each JSON file in `seo/data/` produces exactly one HTML page.

```
carpet-hero-seo/
├── seo/
│   ├── generate.py
│   ├── data/
│   │   ├── services/    # 40 JSON files (1 JSON = 1 page)
│   │   └── guides/      # 20 JSON files (1 JSON = 1 page)
│   └── templates/
│       ├── service.html
│       └── guide.html
├── services/{slug}/index.html    # 40 generated pages
├── guides/{slug}/index.html      # 20 generated pages
├── sitemap.xml
├── robots.txt                    # Allow: all crawlers. Sitemap: guides.carpethero.ca/sitemap.xml
├── CNAME                         # guides.carpethero.ca
└── index.html                    # Meta-refresh redirect to carpethero.ca
```

---

## Running the Generator

Run from repo root. Requires Python 3.8+ and jinja2 (auto-installed on first run):

```bash
python3 seo/generate.py
```

Output is written to `services/`, `guides/`, `sitemap.xml`, and `robots.txt`. Commit and push to deploy.

---

## Page Types

### Service pages (`/services/{slug}/`)
Three subtypes, all using the same template:
- **Neighbourhood pages** — "carpet cleaning in [neighbourhood]" — location-specific content and FAQs
- **Service variation pages** — "pet stain removal Calgary", "move-out cleaning Calgary" — process and outcome focused
- **Competitor comparison pages** — "Carpet Hero vs [competitor]" — higher HCU risk; content must be factual and genuinely helpful, not thin marketing copy. No unverified claims about competitors.

### Guide pages (`/guides/{slug}/`)
Targets informational queries:
- "How to remove [stain] from carpet"
- "How much does carpet cleaning cost in Calgary"
- "How to choose a carpet cleaner Calgary"
- Seasonal and maintenance guides

---

## Design

Matches carpethero.ca exactly:
- **Primary colour:** `#00A588` (teal)
- **Dark accent:** `#005141`
- **Footer:** `#161616`
- **Fonts:** Archivo Black (headings), Montserrat (body) — loaded from Google Fonts
- **Nav links** point back to carpethero.ca (Home, Carpet Cleaning, Testimonials, About, Book Now)
- All CTAs link to `carpethero.ca/book-now`

---

## Schema

Every page includes (consistent with carpethero.ca):
- `LocalBusiness` — name, address, phone, service area, geo coordinates
- `BreadcrumbList` — Home > [Services or Guides] > [Page Name]
- `FAQPage` — from each page's FAQ data block

Service pages also include `Service` schema (name, description, provider linking to LocalBusiness).

---

## HCU Compliance Rules

These rules apply to all content in this repo. No exceptions.

1. **No thin pages.** Every page must have a minimum of ~400 words of real, useful content. Swapping a neighbourhood name alone does not make a page.
2. **Genuine local context.** Each neighbourhood/location page must include 2-3 sentences of specific, accurate local detail (housing type, area character, relevant logistics).
3. **Unique FAQs per page.** Location page FAQs cover local logistics. Service page FAQs cover process and outcomes. Guide FAQs address the specific question being answered. No copy-pasting FAQ blocks across pages.
4. **No keyword stuffing.** Primary keyword in: title, H1, first paragraph, one FAQ question. Nowhere else by force.
5. **Clear purpose.** Every page answers a real question a real person would ask. If a page exists only for the keyword and not for the reader, it does not get built.
6. **Strong CTA to the real site.** Every page links to `carpethero.ca/book-now`.
7. **Competitor comparison pages.** Content must be factual and fair. No unverified claims. These pages carry higher HCU risk and must be spot-checked manually before going live.

**Compliance verification:** Spot-check at least 5 pages per page type before every deploy — one neighbourhood, one service, one comparison, one guide, one how-to. Confirm word count, unique FAQ content, and schema presence in page source.

---

## Deployment Steps (To Go Live)

**Pre-requisites:**
- GitHub repo admin access: Johnny (via `aeothis` org)
- DNS access: Adam Browne (carpethero.ca owner) — GoDaddy account (carpethero.ca DNS is managed through GoDaddy)
- Google Search Console: confirm whether Carpet Hero already has a GSC account. If not, create one and verify ownership via DNS TXT record (also in GoDaddy).

**Steps:**
1. Enable GitHub Pages on `aeothis/carpet-hero-seo` (Settings > Pages > Source: Deploy from branch > Branch: `main`, folder: `/root`)
2. Adam adds DNS CNAME record in GoDaddy: host `guides` → value `aeothis.github.io`
3. HTTPS is handled automatically by GitHub Pages once DNS propagates (allow up to 24 hours)
4. Spot-check 5 representative pages via browser before announcing live
5. Add `guides.carpethero.ca` as a property in Google Search Console (use DNS verification)
6. Submit `https://guides.carpethero.ca/sitemap.xml`
7. Manually request indexing for 5-10 high-priority pages — start with top neighbourhood pages (beltline, nw-calgary, sw-calgary) and top service pages (pet-stain, move-out, upholstery)

---

## Adding New Pages

1. Add a JSON file to `seo/data/services/` or `seo/data/guides/` following the schema of existing files
2. All new content must pass HCU compliance rules above
3. Run `python3 seo/generate.py` from repo root
4. Spot-check the new page output in the browser
5. Commit and push to `main` — GitHub Pages deploys automatically
