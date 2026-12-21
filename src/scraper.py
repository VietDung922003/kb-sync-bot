import hashlib
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

ZENDESK_API = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"
ARTICLES_DIR = Path("data/articles")

def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[\s_-]+", "-", text)[:80]

def clean_html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "iframe"]):
        tag.decompose()
    markdown = md(str(soup), heading_style="ATX", strip=["img"])
    return re.sub(r"\n{3,}", "\n\n", markdown).strip()

def scrape_articles(limit: int = 35) -> list[dict]:
    ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    articles = []
    url = f"{ZENDESK_API}?per_page=100"

    while url and len(articles) < limit:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        data = resp.json()

        for item in data.get("articles", []):
            if item.get("draft"):
                continue

            article_id = str(item["id"])
            title = item["title"]
            html_url = item["html_url"]
            updated_at = item["updated_at"]
            body_md = clean_html_to_markdown(item.get("body", ""))

            full_md = (
                f"# {title}\n"
                f"Article URL: {html_url}\n"
                f"Updated At: {updated_at}\n\n"
                f"---\n\n"
                f"{body_md}\n"
            )

            content_hash = hashlib.sha256(full_md.encode()).hexdigest()
            slug = f"{slugify(title)}-{article_id}"
            file_path = ARTICLES_DIR / f"{slug}.md"
            file_path.write_text(full_md, encoding="utf-8")

            articles.append({
                "id": article_id,
                "title": title,
                "url": html_url,
                "updated_at": updated_at,
                "hash": content_hash,
                "path": str(file_path),
            })

            if len(articles) >= limit:
                break

        url = data.get("next_page")

    return articles
