"""
Entry point for the Scrapling demo project.

Usage:
    python main.py basic      # HTTP fetcher  → output/quotes_basic.json
    python main.py stealth    # Stealth browser → output/books_stealth.json
    python main.py dynamic    # Playwright     → output/quotes_dynamic.json
    python main.py spider     # Spider (quotes) → output/spider_quotes.json
    python main.py all        # Run all of the above in sequence

Each scraper can also be run directly:
    python -m scrapers.basic_fetcher
    python -m scrapers.stealth_fetcher
    python -m scrapers.dynamic_fetcher
    python -m scrapers.spider_example
"""

import sys
from pathlib import Path


def cmd_basic():
    from scrapers.basic_fetcher import run
    run()


def cmd_stealth():
    from scrapers.stealth_fetcher import run
    run()


def cmd_dynamic():
    from scrapers.dynamic_fetcher import run
    run()


def cmd_spider():
    from scrapers.spider_example import run_quotes_spider
    run_quotes_spider()


COMMANDS = {
    "basic": cmd_basic,
    "stealth": cmd_stealth,
    "dynamic": cmd_dynamic,
    "spider": cmd_spider,
}


def main():
    Path("output").mkdir(exist_ok=True)

    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(0)

    cmd = args[0].lower()

    if cmd == "all":
        for name, fn in COMMANDS.items():
            print(f"\n{'='*60}")
            print(f"  Running: {name}")
            print(f"{'='*60}")
            fn()
    elif cmd in COMMANDS:
        COMMANDS[cmd]()
    else:
        print(f"Unknown command: {cmd!r}")
        print(f"Available commands: {', '.join(COMMANDS)} all")
        sys.exit(1)


if __name__ == "__main__":
    main()
