# Carpet Hero pSEO Launch Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Get `guides.carpethero.ca` live on GitHub Pages with 60 pSEO pages indexed by Google.

**Architecture:** Static HTML site already generated. Python/Jinja2 generator at `seo/generate.py` reads JSON data files and writes HTML. GitHub Pages serves the output from the `main` branch root. Custom domain via CNAME file (already in repo) + DNS record Adam adds in GoDaddy.

**Tech Stack:** Python 3.8+, Jinja2, GitHub Pages, gh CLI, Google Search Console

**Note:** The `CNAME` file containing `guides.carpethero.ca` already exists in the repo root. Do not recreate it.

---

## File Map

| Action | Path | Purpose |
|--------|------|---------|
| Create | `seo/tests/__init__.py` | Makes seo/tests a package |
| Create | `seo/tests/test_generate.py` | Test suite for the generator |
| Create | `docs/adam-dns-guide.md` | Step-by-step DNS + GSC instructions for Adam (both records bundled) |
| Already exists | `CNAME` | `guides.carpethero.ca` — do not modify |
| Already exists | `services/*/index.html` | 40 generated service pages |
| Already exists | `guides/*/index.html` | 20 generated guide pages |
| Already exists | `sitemap.xml` | 61 URLs |
| Already exists | `robots.txt` | Allow all, sitemap reference |

---

## Task 1: Add Test Suite for the Generator

No tests exist. Add them now so future changes to `generate.py` are safe.

**Files:**
- Create: `seo/tests/__init__.py`
- Create: `seo/tests/test_generate.py`
- Run from: repo root

- [ ] **Step 1: Create the test files**

```bash
mkdir -p ~/carpet-hero-seo/seo/tests && touch ~/carpet-hero-seo/seo/tests/__init__.py
```

Create `seo/tests/test_generate.py`:

```python
"""Tests for Carpet Hero pSEO generator."""
import sys
from pathlib import Path

import pytest

# Make seo/ importable
sys.path.insert(0, str(Path(__file__).parent.parent))

import generate as gen
from generate import normalize_faq, DATA_DIR, REPO_ROOT


# --- normalize_faq ---

def test_normalize_faq_converts_question_answer_keys():
    page = {"content": {"faq": [{"question": "Q?", "answer": "A."}]}}
    result = normalize_faq(page)
    assert result["content"]["faq"][0] == {"q": "Q?", "a": "A."}


def test_normalize_faq_leaves_qa_keys_unchanged():
    page = {"content": {"faq": [{"q": "Q?", "a": "A."}]}}
    result = normalize_faq(page)
    assert result["content"]["faq"][0] == {"q": "Q?", "a": "A."}


def test_normalize_faq_handles_missing_faq():
    page = {"content": {}}
    result = normalize_faq(page)
    assert result == {"content": {}}


# --- service page generation ---

def test_service_pages_generate_html_files(tmp_path, monkeypatch):
    """Each service JSON file produces one index.html."""
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    json_files = list((DATA_DIR / "services").glob("*.json"))
    assert len(json_files) > 0, "No service JSON files found"

    pages = gen.render_service_pages()

    assert len(pages) == len(json_files)
    for page in pages:
        slug = page["url"].rstrip("/").split("/")[-1]
        assert (tmp_path / "services" / slug / "index.html").exists()


def test_service_page_contains_schema(tmp_path, monkeypatch):
    """Service pages include LocalBusiness, FAQPage, and BreadcrumbList schema."""
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    gen.render_service_pages()

    html_files = list(tmp_path.glob("services/*/index.html"))
    assert len(html_files) > 0

    sample = html_files[0].read_text()
    assert "LocalBusiness" in sample
    assert "FAQPage" in sample
    assert "BreadcrumbList" in sample


def test_service_page_cta_links_to_main_site(tmp_path, monkeypatch):
    """All service pages CTA links point to carpethero.ca/book-now."""
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    gen.render_service_pages()

    for html_file in tmp_path.glob("services/*/index.html"):
        content = html_file.read_text()
        assert "carpethero.ca/book-now" in content, f"Missing book-now CTA in {html_file.name}"


# --- guide page generation ---

def test_guide_pages_generate_html_files(tmp_path, monkeypatch):
    """Each guide JSON file produces one index.html."""
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    json_files = list((DATA_DIR / "guides").glob("*.json"))
    assert len(json_files) > 0, "No guide JSON files found"

    pages = gen.render_guide_pages()

    assert len(pages) == len(json_files)
    for page in pages:
        slug = page["url"].rstrip("/").split("/")[-1]
        assert (tmp_path / "guides" / slug / "index.html").exists()


# --- sitemap ---

def test_sitemap_url_count(tmp_path, monkeypatch):
    """Sitemap contains exactly 1 homepage URL + all service and guide page URLs."""
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    service_pages = gen.render_service_pages()
    guide_pages = gen.render_guide_pages()
    all_pages = service_pages + guide_pages
    gen.generate_sitemap(all_pages)

    sitemap = (tmp_path / "sitemap.xml").read_text()
    expected_count = len(all_pages) + 1  # +1 for homepage
    assert sitemap.count("<loc>") == expected_count
    assert "guides.carpethero.ca" in sitemap


# --- robots.txt ---

def test_robots_allows_all_crawlers(tmp_path, monkeypatch):
    monkeypatch.setattr(gen, "REPO_ROOT", tmp_path)

    gen.generate_robots()

    robots = (tmp_path / "robots.txt").read_text()
    assert "User-agent: *" in robots
    assert "Allow: /" in robots
    assert "sitemap.xml" in robots
```

- [ ] **Step 2: Install dependencies**

```bash
cd ~/carpet-hero-seo && pip install pytest jinja2 -q
```

- [ ] **Step 3: Run the tests**

```bash
cd ~/carpet-hero-seo && python -m pytest seo/tests/test_generate.py -v
```

Expected: All tests PASS. If any fail, fix the generator before proceeding.

- [ ] **Step 4: Commit the test suite**

```bash
cd ~/carpet-hero-seo && git add seo/tests/ && git commit -m "test: add generator test suite (normalize_faq, page generation, schema, sitemap, robots)"
```

---

## Task 2: Push Repo to GitHub

The repo is ahead of origin. Push everything.

- [ ] **Step 1: Verify what will be pushed**

```bash
cd ~/carpet-hero-seo && git log origin/main..HEAD --oneline
```

Expected: 2-3 commits (initial build, CLAUDE.md/spec, tests).

- [ ] **Step 2: Push to origin**

```bash
cd ~/carpet-hero-seo && git push origin main
```

Expected: `main -> main` with no errors.

- [ ] **Step 3: Verify on GitHub**

```bash
gh repo view aeothis/carpet-hero-seo --web
```

Confirm `CLAUDE.md`, `CNAME`, `services/`, `guides/`, `sitemap.xml` are all visible on main.

---

## Task 3: Enable GitHub Pages and Set Custom Domain

GitHub Pages is not yet enabled. Enable it and configure the custom domain in one sequence — before DNS propagates.

**Pre-requisite:** The GitHub user running these commands must have admin role on `aeothis/carpet-hero-seo`. Check first:

```bash
gh api repos/aeothis/carpet-hero-seo --jq '.permissions.admin'
```

Expected: `true`. If `false`, Johnny (org owner) must grant admin access to the GitHub user running this plan via GitHub.com > repo Settings > Collaborators, or enable Pages manually via the GitHub UI (Settings > Pages > Source: main, `/`) and skip to Step 2.

- [ ] **Step 1: Enable Pages via API**

The `source` field is a nested JSON object. Pass it as a JSON body via `--input`:

```bash
cd ~/carpet-hero-seo && gh api repos/aeothis/carpet-hero-seo/pages \
  --method POST \
  --input - <<'EOF'
{"source": {"branch": "main", "path": "/"}, "build_type": "legacy"}
EOF
```

Expected: JSON response with a `"url"` and `"status"` field. If 409 (already exists), Pages is already on — proceed to step 2.

- [ ] **Step 2: Set the custom domain**

```bash
gh api repos/aeothis/carpet-hero-seo/pages \
  --method PUT \
  --input - <<'EOF'
{"cname": "guides.carpethero.ca"}
EOF
```

Expected: JSON response containing `"cname": "guides.carpethero.ca"`.

- [ ] **Step 3: Confirm Pages configuration**

```bash
gh api repos/aeothis/carpet-hero-seo/pages
```

Expected: JSON with `"source": {"branch": "main", "path": "/"}` and `"cname": "guides.carpethero.ca"`.

- [ ] **Step 4: Check the github.io default URL builds**

Wait 1-2 minutes, then:

```bash
curl -sI https://aeothis.github.io/carpet-hero-seo/ | head -5
```

Expected: `HTTP/2 200` or `301`. If 404, wait another minute and retry.

---

## Task 4: HCU Compliance Spot-Check (Source Inspection)

The default `aeothis.github.io/carpet-hero-seo/` URL uses a different base path than the live domain, so internal links will be broken there. Do this check as source inspection, not live link-following.

- [ ] **Step 1: Open the raw HTML for 5 pages in your browser**

Navigate to these URLs and use View Source (Ctrl+U / Cmd+U) to inspect:

1. `https://aeothis.github.io/carpet-hero-seo/services/carpet-cleaning-beltline-calgary/`
2. `https://aeothis.github.io/carpet-hero-seo/services/pet-stain-carpet-cleaning-calgary/`
3. `https://aeothis.github.io/carpet-hero-seo/services/carpet-hero-vs-chemdry-calgary/`
4. `https://aeothis.github.io/carpet-hero-seo/guides/how-much-does-carpet-cleaning-cost-calgary/`
5. `https://aeothis.github.io/carpet-hero-seo/guides/how-to-remove-pet-urine-from-carpet/`

- [ ] **Step 2: For each page, verify in source:**

- Page has substantial content (search for `<p>` — are there multiple real paragraphs?)
- `carpethero.ca/book-now` appears at least once (CTA)
- `application/ld+json` blocks present with `LocalBusiness`, `FAQPage`, `BreadcrumbList`
- `<title>` is page-specific (not a default template value)

- [ ] **Step 3: Flag and fix any issues**

If any page fails the check, fix the relevant JSON file in `seo/data/`, re-run `python3 seo/generate.py`, run tests, commit, and push before proceeding to DNS.

---

## Task 5: Send DNS and GSC Instructions to Adam

Adam needs to add two DNS records in GoDaddy: one to go live, one for Google Search Console verification. Bundle both into one message so he only needs to touch DNS once.

- [ ] **Step 1: Create the guide**

Create `docs/adam-dns-guide.md`:

```markdown
# DNS Setup — guides.carpethero.ca

Hi Adam,

Two quick DNS records to add in GoDaddy. Both take about 5 minutes total
and DNS usually propagates within a few hours.

## Step 1: Log In to GoDaddy DNS

1. Go to godaddy.com and sign in
2. Go to **My Products**, find carpethero.ca, click **DNS**

## Record 1: Go Live (CNAME)

This makes guides.carpethero.ca resolve to the new pages.

Click **Add New Record** and fill in:
- **Type:** CNAME
- **Name:** guides
- **Value:** aeothis.github.io
- **TTL:** 1 hour (or default)

Click **Save**.

## When You Are Done

Reply to confirm you have added the CNAME record. DNS usually takes
1-4 hours to propagate, up to 24 hours in rare cases.

Questions? Call or text Johnny at [number].
```

- [ ] **Step 2: Commit the guide**

```bash
cd ~/carpet-hero-seo && git add docs/adam-dns-guide.md && git commit -m "docs: add DNS and GSC setup guide for Adam" && git push origin main
```

- [ ] **Step 3: Send the CNAME instructions to Adam**

Send Adam the contents of the CNAME section of `docs/adam-dns-guide.md`. Ask him to confirm once done.

---

## Task 6: Verify Custom Domain After DNS Propagates

Once Adam confirms he has added the CNAME record, verify it resolves.

- [ ] **Step 1: Check DNS propagation**

```bash
dig guides.carpethero.ca CNAME +short
```

Expected: `aeothis.github.io.`

If empty, DNS has not propagated yet. Wait and retry (up to 24 hours).

- [ ] **Step 2: Verify HTTPS is active**

```bash
curl -sI https://guides.carpethero.ca/ | head -5
```

Expected: `HTTP/2 200` with no certificate errors. GitHub provisions HTTPS automatically. If the cert is not ready yet, wait up to 30 minutes and retry.

- [ ] **Step 3: Spot-check the live site (full rendering)**

Open these in a browser and confirm they render correctly with working design:

1. `https://guides.carpethero.ca/services/carpet-cleaning-beltline-calgary/`
2. `https://guides.carpethero.ca/guides/how-much-does-carpet-cleaning-cost-calgary/`

Check: fonts load, teal colour is correct, CTA button is present, no broken layout.

---

## Task 7: Google Search Console Setup

**Important — do not use DNS TXT verification.** `guides.carpethero.ca` already has a CNAME record. DNS prohibits other record types at the same name as a CNAME (RFC 1912). Use HTML file verification instead, which works entirely within the repo.

- [ ] **Step 1: Check if Carpet Hero already has a GSC account**

Ask Adam: does he have access to Google Search Console for carpethero.ca?
- If **yes**: use that account — skip to Step 2.
- If **no**: Adam creates one at `search.google.com/search-console` with a Google account.

- [ ] **Step 2: Add `guides.carpethero.ca` as a URL prefix property**

In GSC, click **Add property** > choose **URL prefix** type > enter `https://guides.carpethero.ca/` > click Continue.

- [ ] **Step 3: Choose HTML file verification**

In the verification screen, expand **HTML file** and download the verification file (looks like `googleXXXXXXXXXXXX.html`).

- [ ] **Step 4: Add the verification file to the repo**

Copy the downloaded file to `~/carpet-hero-seo/googleXXXXXXXXXXXX.html` (use the actual filename GSC provides). Then:

```bash
cd ~/carpet-hero-seo && git add googleXXXXXXXXXXXX.html && git commit -m "chore: add GSC HTML verification file" && git push origin main
```

Wait 1-2 minutes for GitHub Pages to deploy, then click **Verify** in GSC.

Expected: "Ownership verified."

- [ ] **Step 5: Submit the sitemap**

In GSC, go to **Sitemaps** and submit:
```
https://guides.carpethero.ca/sitemap.xml
```

- [ ] **Step 6: Request indexing for priority pages**

In GSC, use **URL Inspection** > enter URL > **Request Indexing** for each:

1. `https://guides.carpethero.ca/services/carpet-cleaning-beltline-calgary/`
2. `https://guides.carpethero.ca/services/carpet-cleaning-nw-calgary/`
3. `https://guides.carpethero.ca/services/carpet-cleaning-sw-calgary/`
4. `https://guides.carpethero.ca/services/pet-stain-carpet-cleaning-calgary/`
5. `https://guides.carpethero.ca/services/move-out-carpet-cleaning-calgary/`
6. `https://guides.carpethero.ca/services/upholstery-cleaning-calgary/`
7. `https://guides.carpethero.ca/guides/how-much-does-carpet-cleaning-cost-calgary/`
8. `https://guides.carpethero.ca/guides/how-to-choose-a-carpet-cleaner-calgary/`

---

## Done

When all tasks are complete:
- `guides.carpethero.ca` is live and serving 60 pSEO pages over HTTPS
- Sitemap submitted to Google Search Console
- 8 priority pages have indexing requested
- Test suite protects the generator from future regressions
