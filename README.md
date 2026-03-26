# Web Scraping with Scrapling

A practical demo project built on [Scrapling](https://github.com/D4Vinci/Scrapling) — an adaptive, anti-bot-aware web scraping framework for Python.

## Project structure

```
.
├── main.py                    # CLI entry point
├── config.py                  # Shared configuration / env vars
├── requirements.txt
├── output/                    # Scraped data lands here (git-ignored)
└── scrapers/
    ├── basic_fetcher.py       # HTTP requests + TLS impersonation
    ├── stealth_fetcher.py     # Headless stealth browser (Camoufox)
    ├── dynamic_fetcher.py     # Playwright / JS-rendered pages
    └── spider_example.py      # Full spider with pagination & multi-session
```

## Installation

```bash
pip install "scrapling[fetchers]"
scrapling install          # downloads browser binaries
```

## Usage

```bash
# Run a specific scraper
python main.py basic       # → output/quotes_basic.json
python main.py stealth     # → output/books_stealth.json
python main.py dynamic     # → output/quotes_dynamic.json
python main.py spider      # → output/spider_quotes.json

# Run everything
python main.py all
```

Each module can also be executed directly:

```bash
python -m scrapers.basic_fetcher
```

## Configuration

Override defaults via environment variables:

| Variable | Default | Description |
|---|---|---|
| `SCRAPLING_HEADLESS` | `true` | Run browser headless |
| `SCRAPLING_IMPERSONATE` | `chrome` | TLS fingerprint to impersonate |
| `SCRAPLING_CONCURRENCY` | `5` | Spider concurrent requests |
| `SCRAPLING_DOMAIN_DELAY` | `0.5` | Seconds between requests per domain |
| `SCRAPLING_OUTPUT_DIR` | `output` | Directory for scraped data |

## Scrapers at a glance

### `basic_fetcher.py`
Uses `Fetcher` (one-shot) and `FetcherSession` (persistent HTTP connection) to scrape [quotes.toscrape.com](https://quotes.toscrape.com) with TLS fingerprint impersonation.

### `stealth_fetcher.py`
Uses `StealthyFetcher` / `StealthySession` (headless Camoufox browser) to scrape [books.toscrape.com](https://books.toscrape.com). Supports `solve_cloudflare=True` for Turnstile bypass.

### `dynamic_fetcher.py`
Uses `DynamicFetcher` / `AsyncDynamicSession` (Playwright + Chromium) to scrape the JS-rendered version of [quotes.toscrape.com/js/](https://quotes.toscrape.com/js/). Demonstrates concurrent async fetching.

### `spider_example.py`
Three spiders:
- **QuotesSpider** – paginated single-session crawl
- **BooksSpider** – two-level crawl (listing → detail page)
- **MultiSessionSpider** – routes URLs to either a fast HTTP session or a stealth browser session
