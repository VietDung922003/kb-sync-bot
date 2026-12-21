import sys

from dotenv import load_dotenv

from src.scraper import scrape_articles
from src.uploader import sync_to_gemini

def main() -> None:
    load_dotenv()
    print("1) Scraping articles from support.optisigns.com...")
    articles = scrape_articles(limit=35)
    print(f"   Fetched {len(articles)} articles.")

    print("2) Detecting delta & syncing to Vector Store...")
    counts = sync_to_gemini(articles)

    print(
        f"3) Done! Summary -> "
        f"added: {counts['added']}, "
        f"updated: {counts['updated']}, "
        f"skipped: {counts['skipped']}"
    )
    sys.exit(0)

if __name__ == "__main__":
    main()
