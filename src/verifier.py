"""Verifier module: deduplicates and drops stale or low-signal job listings."""

from __future__ import annotations

from typing import Any

from config import MAX_AGE_DAYS, MIN_VERIFIED_SCORE


def verify_jobs(items: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    verified: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    seen_keys: set[tuple[str, str]] = set()
    rejected = {
        "duplicate": 0,
        "missing_fields": 0,
        "too_old": 0,
        "low_score": 0,
    }

    for row in items:
        url = (row.get("url") or "").strip()
        title = (row.get("title") or "").strip()
        company = (row.get("company") or "").strip()
        if not url or not title or not company:
            rejected["missing_fields"] += 1
            continue

        dedup_key = (company.lower(), title.lower())
        if url in seen_urls or dedup_key in seen_keys:
            rejected["duplicate"] += 1
            continue
        if int(row.get("age_days", 999)) > MAX_AGE_DAYS:
            rejected["too_old"] += 1
            continue
        if int(row.get("score", 0)) < MIN_VERIFIED_SCORE:
            rejected["low_score"] += 1
            continue

        seen_urls.add(url)
        seen_keys.add(dedup_key)
        verified.append(row)

    print(
        f"[verifier] Passed: {len(verified)} | "
        f"Rejected -> duplicate={rejected['duplicate']}, "
        f"missing={rejected['missing_fields']}, "
        f"too_old={rejected['too_old']}, "
        f"low_score={rejected['low_score']}"
    )
    return verified, rejected
