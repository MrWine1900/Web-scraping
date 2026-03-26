"""
Central configuration for the Scrapling demo project.

Values here can be overridden via environment variables, e.g.:
    SCRAPLING_HEADLESS=false python main.py stealth
"""

import os

# ---------- Browser / fetcher settings ----------
HEADLESS: bool = os.environ.get("SCRAPLING_HEADLESS", "true").lower() != "false"
IMPERSONATE: str = os.environ.get("SCRAPLING_IMPERSONATE", "chrome")

# ---------- Spider settings ----------
CONCURRENT_REQUESTS: int = int(os.environ.get("SCRAPLING_CONCURRENCY", "5"))
DOMAIN_DELAY: float = float(os.environ.get("SCRAPLING_DOMAIN_DELAY", "0.5"))

# ---------- Output ----------
OUTPUT_DIR: str = os.environ.get("SCRAPLING_OUTPUT_DIR", "output")
