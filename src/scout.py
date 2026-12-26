"""Scout module: aggregates live remote AI & software roles from free public JSON APIs."""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from typing import Any

from config import MAX_JOBS_PER_SOURCE

HTML_TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def _strip_html(raw: str) -> str:
    text = HTML_TAG_RE.sub(" ", raw or "")
    return WS_RE.sub(" ", text).strip()


def _fetch_json(url: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "remote-ai-jobs-radar/1.0 (+https://github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _scout_remotive() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    urls = [
        "https://remotive.com/api/remote-jobs?category=software-dev&limit=50",
        "https://remotive.com/api/remote-jobs?category=data&limit=30",
    ]
    for url in urls:
        try:
            data = _fetch_json(url)
            jobs = data.get("jobs", [])[:MAX_JOBS_PER_SOURCE]
            print(f"[scout] Remotive returned {len(jobs)} jobs from {url}")
            for j in jobs:
                items.append(
                    {
                        "source": "Remotive",
                        "title": (j.get("title") or "").strip(),
                        "company": (j.get("company_name") or "").strip(),
                        "url": (j.get("url") or "").strip(),
                        "location": (j.get("candidate_required_location") or "Worldwide").strip(),
                        "salary": (j.get("salary") or "").strip(),
                        "job_type": (j.get("job_type") or "full_time").strip(),
                        "published_at": (j.get("publication_date") or "").strip(),
                        "tags": [str(t) for t in (j.get("tags") or [])],
                        "description": _strip_html(j.get("description") or "")[:1800],
                    }
                )
        except Exception as exc:  # noqa: BLE001
            print(f"[scout] Remotive error ({url}): {exc}")
    return items


def _scout_jobicy() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    url = "https://jobicy.com/api/v2/remote-jobs?count=50&tag=python"
    try:
        data = _fetch_json(url)
        jobs = data.get("jobs", [])[:MAX_JOBS_PER_SOURCE]
        print(f"[scout] Jobicy returned {len(jobs)} jobs")
        for j in jobs:
            sal_min = j.get("annualSalaryMin")
            sal_max = j.get("annualSalaryMax")
            cur = j.get("salaryCurrency") or "USD"
            salary = ""
            if sal_min and sal_max:
                salary = f"{cur} {sal_min}-{sal_max}"
            elif sal_min:
                salary = f"{cur} {sal_min}+"
            items.append(
                {
                    "source": "Jobicy",
                    "title": (j.get("jobTitle") or "").strip(),
                    "company": (j.get("companyName") or "").strip(),
                    "url": (j.get("url") or "").strip(),
                    "location": (j.get("jobGeo") or "Worldwide").strip(),
                    "salary": salary,
                    "job_type": ", ".join(j.get("jobType") or ["full_time"]),
                    "published_at": (j.get("pubDate") or "").strip(),
                    "tags": [str(t) for t in (j.get("jobIndustry") or [])],
                    "description": _strip_html(j.get("jobDescription") or "")[:1800],
                }
            )
    except Exception as exc:  # noqa: BLE001
        print(f"[scout] Jobicy error: {exc}")
    return items


def _scout_arbeitnow() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    url = "https://www.arbeitnow.com/api/job-board-api"
    try:
        data = _fetch_json(url)
        raw_jobs = data.get("data", [])
        remote_jobs = [j for j in raw_jobs if j.get("remote")][:MAX_JOBS_PER_SOURCE]
        print(f"[scout] Arbeitnow returned {len(remote_jobs)} remote jobs (of {len(raw_jobs)})")
        for j in remote_jobs:
            ts = j.get("created_at")
            pub = ""
            if isinstance(ts, (int, float)):
                pub = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
            items.append(
                {
                    "source": "Arbeitnow",
                    "title": (j.get("title") or "").strip(),
                    "company": (j.get("company_name") or "").strip(),
                    "url": (j.get("url") or "").strip(),
                    "location": (j.get("location") or "Remote / EU").strip(),
                    "salary": "",
                    "job_type": ", ".join(j.get("job_types") or ["full_time"]),
                    "published_at": pub,
                    "tags": [str(t) for t in (j.get("tags") or [])],
                    "description": _strip_html(j.get("description") or "")[:1800],
                }
            )
    except Exception as exc:  # noqa: BLE001
        print(f"[scout] Arbeitnow error: {exc}")
    return items


def scout_remote_jobs() -> list[dict[str, Any]]:
    """Fetch remote jobs from all free public sources."""
    all_jobs: list[dict[str, Any]] = []
    all_jobs.extend(_scout_remotive())
    all_jobs.extend(_scout_jobicy())
    all_jobs.extend(_scout_arbeitnow())
    print(f"[scout] Total raw remote jobs fetched: {len(all_jobs)}")
    return all_jobs
