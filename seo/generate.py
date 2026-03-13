#!/usr/bin/env python3
"""
Carpet Hero pSEO Generator
Reads JSON files from seo/data/ and renders them into static HTML pages.
Run from the repo root: python3 seo/generate.py
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

try:
    from jinja2 import Environment, FileSystemLoader
except ImportError:
    print("Installing jinja2...")
    os.system(f"{sys.executable} -m pip install jinja2 -q")
    from jinja2 import Environment, FileSystemLoader

REPO_ROOT = Path(__file__).parent.parent
TEMPLATE_DIR = Path(__file__).parent / "templates"
DATA_DIR = Path(__file__).parent / "data"
BASE_URL = "https://guides.carpethero.ca"

env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)


def normalize_faq(page):
    """Normalize FAQ keys to q/a regardless of whether source uses question/answer."""
    faq = page.get("content", {}).get("faq", [])
    for item in faq:
        if "question" in item and "q" not in item:
            item["q"] = item.pop("question")
        if "answer" in item and "a" not in item:
            item["a"] = item.pop("answer")
    return page


def render_service_pages():
    data_dir = DATA_DIR / "services"
    out_dir = REPO_ROOT / "services"
    template = env.get_template("service.html")
    pages = []

    for json_file in sorted(data_dir.glob("*.json")):
        with open(json_file) as f:
            page = json.load(f)
        page = normalize_faq(page)

        slug = page["slug"]
        output_path = out_dir / slug / "index.html"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        html = template.render(page=page)
        output_path.write_text(html, encoding="utf-8")
        print(f"  [service] {slug}")
        pages.append({"url": f"{BASE_URL}/services/{slug}/", "priority": "0.8"})

    return pages


def render_guide_pages():
    data_dir = DATA_DIR / "guides"
    out_dir = REPO_ROOT / "guides"
    template = env.get_template("guide.html")
    pages = []

    for json_file in sorted(data_dir.glob("*.json")):
        with open(json_file) as f:
            page = json.load(f)

        slug = page["slug"]
        output_path = out_dir / slug / "index.html"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        html = template.render(page=page)
        output_path.write_text(html, encoding="utf-8")
        print(f"  [guide]   {slug}")
        pages.append({"url": f"{BASE_URL}/guides/{slug}/", "priority": "0.7"})

    return pages


def generate_sitemap(all_pages):
    today = datetime.today().strftime("%Y-%m-%d")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    lines.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    lines.append(f'  <url><loc>{BASE_URL}/</loc><priority>1.0</priority><lastmod>{today}</lastmod></url>')
    for page in all_pages:
        lines.append(f'  <url><loc>{page["url"]}</loc><priority>{page["priority"]}</priority><lastmod>{today}</lastmod></url>')
    lines.append('</urlset>')
    sitemap_path = REPO_ROOT / "sitemap.xml"
    sitemap_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n  [sitemap] {len(all_pages) + 1} URLs written to sitemap.xml")


def generate_robots():
    content = f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n"
    (REPO_ROOT / "robots.txt").write_text(content)
    print("  [robots]  robots.txt written")


def generate_index():
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Carpet Cleaning Calgary | Carpet Hero Guides</title>
  <meta name="description" content="Expert carpet cleaning guides, tips, and local service information for Calgary and surrounding areas. From Carpet Hero Carpet Cleaning.">
  <link rel="canonical" href="{BASE_URL}/">
  <meta http-equiv="refresh" content="0; url=https://www.carpethero.ca">
</head>
<body>
  <p>Redirecting to <a href="https://www.carpethero.ca">carpethero.ca</a>...</p>
</body>
</html>"""
    (REPO_ROOT / "index.html").write_text(html, encoding="utf-8")
    print("  [index]   index.html written")


if __name__ == "__main__":
    print("Carpet Hero pSEO Generator")
    print("=" * 40)

    print("\nRendering service pages...")
    service_pages = render_service_pages()

    print("\nRendering guide pages...")
    guide_pages = render_guide_pages()

    all_pages = service_pages + guide_pages

    print("\nGenerating sitemap and robots.txt...")
    generate_sitemap(all_pages)
    generate_robots()
    generate_index()

    print(f"\nDone. {len(all_pages)} pages generated.")
