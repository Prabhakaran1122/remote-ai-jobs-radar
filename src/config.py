"""Central configuration for Remote AI & Dev Jobs Radar ($0 stack)."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
DOCS_DIR = BASE_DIR / "docs"

MAX_JOBS_PER_SOURCE = int(os.getenv("MAX_JOBS_PER_SOURCE", "40"))
MIN_VERIFIED_SCORE = int(os.getenv("MIN_VERIFIED_SCORE", "30"))
MAX_AGE_DAYS = int(os.getenv("MAX_AGE_DAYS", "30"))
TEASER_COUNT = int(os.getenv("TEASER_COUNT", "5"))
LLM_ENRICH_LIMIT = int(os.getenv("LLM_ENRICH_LIMIT", "15"))

# Optional free-tier LLM keys (pipeline works with zero keys via deterministic fallback)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()

# Gumroad storefront details (update after creating Product #2 listing)
PRODUCT_URL = os.getenv("PRODUCT_URL", "https://caprokaran.gumroad.com/l/remote-ai-jobs")
PRODUCT_PRICE = os.getenv("PRODUCT_PRICE", "$19")
PRODUCT_TITLE = os.getenv(
    "PRODUCT_TITLE", "Weekly Verified Remote AI & Dev Jobs Pack + Application Kit"
)
