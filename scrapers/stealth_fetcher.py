"""
Stealth fetcher example using Scrapling's StealthyFetcher / StealthySession.

StealthyFetcher launches a real Chrome browser in the background (via
Camoufox) to bypass Cloudflare, DataDome, and similar bot-detection
systems.

Targets: https://books.toscrape.com (public sandbox, no real protection)
         – swap the URL for a Cloudflare-protected target as needed.

Demonstrates:
- Headless stealth browser session
- Solving Cloudflare Turnstile (solve_cloudflare=True)
- Reusing a single browser across multiple requests
- CSS / XPath selectors on the parsed response
"""

import json
from pathlib import Path

from scrapling.fetchers import StealthyFetcher, StealthySession


BASE_URL = "https://books.toscrape.com"
OUTPUT_FILE = Path("output/books_stealth.json")


def scrape_single_stealth() -> list[dict]:
    """One-shot stealth fetch – opens a browser, gets the page, closes it."""
    page = StealthyFetcher.fetch(BASE_URL, headless=True)

    books = []
    for article in page.css("article.product_pod"):
        books.append(
            {
                "title": article.css("h3 a").attrib.get("title"),
                "price": article.css(".price_color::text").get(),
                "rating": article.css(".star-rating").attrib.get("class", "").split()[-1],
                "availability": article.css(".availability::text").get("").strip(),
            }
        )
    return books


def scrape_with_stealth_session() -> list[dict]:
    """
    Reuse a single stealth browser session across multiple catalogue pages.
    solve_cloudflare=True enables automatic Turnstile solving when needed.
    """
    books = []

    with StealthySession(headless=True, solve_cloudflare=False) as session:
        next_url: str | None = BASE_URL
        page_num = 1

        while next_url and page_num <= 3:   # limit to first 3 pages for demo
            print(f"  [stealth_fetcher] Fetching page {page_num}: {next_url}")
            page = session.fetch(next_url)

            for article in page.css("article.product_pod"):
                books.append(
                    {
                        "title": article.css("h3 a").attrib.get("title"),
                        "price": article.css(".price_color::text").get(),
                        "rating": article.css(".star-rating").attrib.get("class", "").split()[-1],
                        "availability": article.css(".availability::text").get("").strip(),
                    }
                )

            next_btn = page.css("li.next a")
            if next_btn:
                href = next_btn[0].attrib.get("href", "")
                # href is relative to the current page's directory
                base = next_url.rsplit("/", 1)[0]
                next_url = f"{base}/{href}"
            else:
                next_url = None

            page_num += 1

    return books


def run():
    print("[stealth_fetcher] One-shot stealth fetch...")
    single = scrape_single_stealth()
    print(f"  Found {len(single)} books on first page.")

    print("[stealth_fetcher] Multi-page stealth session...")
    all_books = scrape_with_stealth_session()
    print(f"  Found {len(all_books)} books across first 3 pages.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(all_books, indent=2, ensure_ascii=False))
    print(f"  Saved to {OUTPUT_FILE}")

    return all_books


if __name__ == "__main__":
    run()
