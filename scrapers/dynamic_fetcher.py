"""
Dynamic fetcher example using Scrapling's DynamicFetcher / DynamicSession.

DynamicFetcher drives Playwright + Chromium to render JavaScript-heavy
pages fully before parsing.

Targets: https://quotes.toscrape.com/js/ (JS-rendered version of the quotes
         sandbox – content only appears after JS executes)

Demonstrates:
- Waiting for network idle before parsing
- Async multi-page session for concurrent fetching
- CSS / XPath selectors
- Saving results to JSON
"""

import asyncio
import json
from pathlib import Path

from scrapling.fetchers import DynamicFetcher, DynamicSession, AsyncDynamicSession


BASE_URL_JS = "https://quotes.toscrape.com/js/"
OUTPUT_FILE = Path("output/quotes_dynamic.json")


def scrape_js_page() -> list[dict]:
    """
    Fetch a JavaScript-rendered page.
    network_idle=True waits until all network activity stops before parsing.
    """
    page = DynamicFetcher.fetch(
        BASE_URL_JS,
        headless=True,
        network_idle=True,
        disable_resources=True,   # block images/fonts to speed up loading
    )

    quotes = []
    for quote in page.css(".quote"):
        quotes.append(
            {
                "text": quote.css(".text::text").get(),
                "author": quote.css(".author::text").get(),
                "tags": quote.css(".tag::text").getall(),
            }
        )
    return quotes


def scrape_with_dynamic_session() -> list[dict]:
    """Reuse a Playwright browser across multiple sequential fetches."""
    quotes = []

    with DynamicSession(headless=True, network_idle=True) as session:
        for page_num in range(1, 4):   # pages 1-3
            url = f"https://quotes.toscrape.com/js/page/{page_num}/"
            print(f"  [dynamic_fetcher] Fetching page {page_num}")
            page = session.fetch(url, disable_resources=True)

            for quote in page.css(".quote"):
                quotes.append(
                    {
                        "text": quote.css(".text::text").get(),
                        "author": quote.css(".author::text").get(),
                        "tags": quote.css(".tag::text").getall(),
                        "page": page_num,
                    }
                )

    return quotes


async def scrape_concurrent() -> list[dict]:
    """
    Fetch several pages concurrently inside a single async browser session.
    max_pages controls how many browser tabs are opened simultaneously.
    """
    urls = [f"https://quotes.toscrape.com/js/page/{i}/" for i in range(1, 6)]

    async with AsyncDynamicSession(headless=True, max_pages=3) as session:
        tasks = [session.fetch(url, network_idle=True, disable_resources=True) for url in urls]
        pages = await asyncio.gather(*tasks)

    quotes = []
    for page in pages:
        for quote in page.css(".quote"):
            quotes.append(
                {
                    "text": quote.css(".text::text").get(),
                    "author": quote.css(".author::text").get(),
                    "tags": quote.css(".tag::text").getall(),
                }
            )
    return quotes


def run():
    print("[dynamic_fetcher] Fetching JS-rendered page...")
    single = scrape_js_page()
    print(f"  Found {len(single)} quotes.")

    print("[dynamic_fetcher] Sequential dynamic session...")
    sequential = scrape_with_dynamic_session()
    print(f"  Found {len(sequential)} quotes across 3 pages.")

    print("[dynamic_fetcher] Concurrent async session...")
    concurrent = asyncio.run(scrape_concurrent())
    print(f"  Found {len(concurrent)} quotes across 5 pages (concurrent).")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(concurrent, indent=2, ensure_ascii=False))
    print(f"  Saved to {OUTPUT_FILE}")

    return concurrent


if __name__ == "__main__":
    run()
