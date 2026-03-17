# Carpet Hero pSEO — CLAUDE.md

Programmatic SEO microsite for Carpet Hero Carpet Cleaning (Adam Browne, Calgary AB).
Live at: `guides.carpethero.ca` (GitHub Pages)
Main site: `carpethero.ca` (GoDaddy Website Builder — separate, do not touch)

## Running the Generator

From repo root:
```bash
python3 seo/generate.py
```

Reads all JSON files from `seo/data/services/` and `seo/data/guides/`, renders HTML, writes to `services/`, `guides/`, `sitemap.xml`, and `robots.txt`. Commit and push to deploy.

## HCU Compliance Rules

**These rules apply to all content in this repo. No exceptions.**

1. **No thin pages.** ~400 word minimum of real, useful content per page. Swapping a neighbourhood name is not enough.
2. **Genuine local context.** Neighbourhood/location pages must include 2-3 sentences of specific, accurate local detail (housing type, area character, logistics).
3. **Unique FAQs per page.** No copy-pasting FAQ blocks. Location FAQs = local logistics. Service FAQs = process/outcomes. Guide FAQs = the specific question being answered.
4. **No keyword stuffing.** Primary keyword in: title, H1, first paragraph, one FAQ question. Nowhere else by force.
5. **Clear purpose.** Every page answers a real question a real person would ask.
6. **Strong CTA to the real site.** Every page links to `carpethero.ca/book-now`.
7. **Competitor comparison pages.** Factual and fair only. No unverified claims about competitors.

**Before every deploy:** Spot-check at least 5 pages (1 neighbourhood, 1 service, 1 comparison, 1 guide, 1 how-to). Check word count, unique FAQs, and schema in page source.

## Schema Requirements

Every page must include (consistent with carpethero.ca):
- `LocalBusiness` — name, address, phone, service area, geo coordinates
- `BreadcrumbList` — Home > [Services or Guides] > [Page Name]
- `FAQPage` — from the page's FAQ data

Service pages also include `Service` schema (name, description, provider).

Do not add schema types not already present on carpethero.ca without checking first.

## Design Rules

Matches carpethero.ca exactly:
- Primary colour: `#00A588` (teal). Hover: `#005141`.
- Footer background: `#161616`
- Fonts: Archivo Black (headings), Montserrat (body) — Google Fonts
- All CTAs and nav links point back to carpethero.ca

## Contact

- **Client:** Adam Browne — carpetheroyyc@gmail.com — 403-400-4026
- **DNS:** Adam manages carpethero.ca DNS through GoDaddy
- **GitHub admin:** Johnny (aeothis org)
- **AEOthis account manager:** Johnny Tran — hello@aeothis.com
