"""
Spider example using Scrapling's built-in Spider framework.

The Spider class provides a Scrapy-like async crawler with:
- Configurable concurrency and per-domain rate limiting
- Automatic deduplication of visited URLs
- Checkpoint-based pause/resume (pass crawldir="./crawl_data")
- Multi-session routing (fast vs stealth per URL pattern)

Three spiders are defined here:
1. QuotesSpider   – single-session paginated crawl
2. BooksSpider    – crawls category + detail pages (two callbacks)
3. MultiSessionSpider – routes some URLs through a stealth session
"""

from scrapling.spiders import Spider, Request, Response


# ---------------------------------------------------------------------------
# 1. Quotes spider – simple pagination
# ---------------------------------------------------------------------------

class QuotesSpider(Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com/"]
    concurrent_requests = 5

    async def parse(self, response: Response):
        for quote in response.css(".quote"):
            yield {
                "text": quote.css(".text::text").get(),
                "author": quote.css(".author::text").get(),
                "tags": quote.css(".tags .tag::text").getall(),
                "source_url": response.url,
            }

        next_page = response.css(".next a")
        if next_page:
            yield response.follow(next_page[0].attrib["href"])


# ---------------------------------------------------------------------------
# 2. Books spider – category listing → detail page
# ---------------------------------------------------------------------------

class BooksSpider(Spider):
    name = "books"
    start_urls = ["https://books.toscrape.com/catalogue/page-1.html"]
    concurrent_requests = 8
    domain_delay = 0.5   # seconds between requests to the same domain

    async def parse(self, response: Response):
        """Parse catalogue listing – follow each book detail link."""
        for article in response.css("article.product_pod"):
            relative = article.css("h3 a").attrib.get("href", "")
            # catalogue links are like "../../../book-title/index.html"
            yield Request(
                url=response.urljoin(relative),
                callback=self.parse_book,
            )

        next_btn = response.css("li.next a")
        if next_btn:
            yield response.follow(next_btn[0].attrib["href"])

    async def parse_book(self, response: Response):
        """Parse individual book detail page."""
        product = response.css("article.product_page")
        if not product:
            return

        # Build a dict from the product-information table
        rows = product[0].css("table.table tr")
        info = {}
        for row in rows:
            key = row.css("th::text").get("").strip()
            val = row.css("td::text").get("").strip()
            if key:
                info[key] = val

        yield {
            "title": product[0].css("h1::text").get(),
            "price": product[0].css(".price_color::text").get(),
            "rating": product[0].css(".star-rating").attrib.get("class", "").split()[-1],
            "description": product[0].css("#product_description ~ p::text").get("").strip(),
            "upc": info.get("UPC"),
            "availability": info.get("Availability"),
            "url": response.url,
        }


# ---------------------------------------------------------------------------
# 3. Multi-session spider – fast session for normal pages,
#    stealth session for "protected" pages
# ---------------------------------------------------------------------------

class MultiSessionSpider(Spider):
    name = "multi_session"
    start_urls = ["https://quotes.toscrape.com/"]
    concurrent_requests = 4

    def configure_sessions(self, manager):
        from scrapling.fetchers import FetcherSession, StealthySession

        manager.add("fast", FetcherSession(impersonate="chrome"))
        # lazy=True means the stealth browser only starts if a request needs it
        manager.add("stealth", StealthySession(headless=True), lazy=True)

    async def parse(self, response: Response):
        for quote in response.css(".quote"):
            author_url = quote.css(".author + a").attrib.get("href", "")
            yield {
                "text": quote.css(".text::text").get(),
                "author": quote.css(".author::text").get(),
            }
            # Demonstrate routing an author-page request through stealth session
            if author_url:
                yield Request(
                    url=response.urljoin(author_url),
                    sid="stealth",
                    callback=self.parse_author,
                )

        next_page = response.css(".next a")
        if next_page:
            yield Request(
                url=response.urljoin(next_page[0].attrib["href"]),
                sid="fast",
            )

    async def parse_author(self, response: Response):
        yield {
            "type": "author",
            "name": response.css(".author-title::text").get("").strip(),
            "born": response.css(".author-born-date::text").get("").strip(),
            "description": response.css(".author-description::text").get("").strip(),
        }


# ---------------------------------------------------------------------------
# Runner helpers
# ---------------------------------------------------------------------------

def run_quotes_spider(output_path: str = "output/spider_quotes.json"):
    print("[spider] Running QuotesSpider...")
    result = QuotesSpider().start()
    print(f"  Scraped {len(result.items)} quotes.")
    result.items.to_json(output_path)
    print(f"  Saved to {output_path}")
    return result


def run_books_spider(output_path: str = "output/spider_books.json", max_pages: int = 2):
    """
    Run BooksSpider but stop after `max_pages` catalogue pages to keep
    the demo fast.  Remove the page cap for a full crawl.
    """
    print(f"[spider] Running BooksSpider (first {max_pages} catalogue pages)...")

    class _LimitedBooksSpider(BooksSpider):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self._pages_seen = 0

        async def parse(self, response: Response):
            self._pages_seen += 1
            async for item in super().parse(response):
                if isinstance(item, dict):
                    yield item
                elif self._pages_seen <= max_pages:
                    yield item

    result = _LimitedBooksSpider().start()
    print(f"  Scraped {len(result.items)} books.")
    result.items.to_json(output_path)
    print(f"  Saved to {output_path}")
    return result


if __name__ == "__main__":
    run_quotes_spider()
