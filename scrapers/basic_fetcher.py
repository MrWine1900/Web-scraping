"""
Basic fetcher example using Scrapling's Fetcher and FetcherSession.

Targets: https://quotes.toscrape.com (a public scraping sandbox)
Demonstrates:
- Simple GET requests
- CSS and XPath selectors
- Session reuse with TLS impersonation
- Saving results to JSON
"""

import json
from pathlib import Path

from scrapling.fetchers import Fetcher, FetcherSession


BASE_URL = "https://quotes.toscrape.com"
OUTPUT_FILE = Path("output/quotes_basic.json")


def scrape_single_page() -> list[dict]:
    """Fetch one page and extract quotes using a one-shot Fetcher call."""
    page = Fetcher.get(BASE_URL, stealthy_headers=True)

    quotes = []
    for quote in page.css(".quote"):
        quotes.append(
            {
                "text": quote.css(".text::text").get(),
                "author": quote.css(".author::text").get(),
                "tags": quote.css(".tags .tag::text").getall(),
            }
        )
    return quotes


def scrape_with_session() -> list[dict]:
    """
    Fetch multiple pages using a persistent FetcherSession.
    The session keeps HTTP connections open and impersonates Chrome's TLS
    fingerprint to reduce blocking.
    """
    quotes = []

    with FetcherSession(impersonate="chrome", stealthy_headers=True) as session:
        next_path = "/"
        while next_path:
            page = session.get(f"{BASE_URL}{next_path}")

            for quote in page.css(".quote"):
                quotes.append(
                    {
                        "text": quote.css(".text::text").get(),
                        "author": quote.css(".author::text").get(),
                        "tags": quote.css(".tags .tag::text").getall(),
                    }
                )

            # Follow pagination
            next_btn = page.css(".next a")
            next_path = next_btn[0].attrib.get("href") if next_btn else None

    return quotes


def run():
    print("[basic_fetcher] Scraping a single page...")
    single = scrape_single_page()
    print(f"  Found {len(single)} quotes on the first page.")

    print("[basic_fetcher] Scraping all pages with a session...")
    all_quotes = scrape_with_session()
    print(f"  Found {len(all_quotes)} quotes total.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(all_quotes, indent=2, ensure_ascii=False))
    print(f"  Saved to {OUTPUT_FILE}")

    return all_quotes


if __name__ == "__main__":
    run()
