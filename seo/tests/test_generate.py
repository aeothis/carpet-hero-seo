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
