"""Worker module: extracts skills, salary, region, seniority, and relevance score."""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from typing import Any

from config import (
    GEMINI_API_KEY,
    GROQ_API_KEY,
    LLM_ENRICH_LIMIT,
    OPENROUTER_API_KEY,
)

SKILL_MAP = {
    "AI / LLM": ["ai ", "llm", "machine learning", "gpt", "claude", "gemini", "agent", "rag", "nlp", "pytorch", "tensorflow"],
    "Python": ["python", "fastapi", "django", "flask", "pandas", "pytest"],
    "TypeScript": ["typescript", "nextjs", "next.js", "nest.js", "nestjs"],
    "JavaScript / React": ["javascript", "react", "node.js", "nodejs", "vue", "angular"],
    "Data / SQL": ["sql", "postgres", "bigquery", "snowflake", "dbt", "airflow", "etl", "data engineer", "analytics"],
    "Cloud / DevOps": ["aws", "gcp", "azure", "kubernetes", "docker", "terraform", "devops", "sre"],
    "Go / Rust": ["golang", "rust", "microservices"],
    "Automation / No-Code": ["n8n", "zapier", "make.com", "automation", "workflow"],
}

HIGH_SIGNAL_KEYWORDS = (
    "ai",
    "llm",
    "machine learning",
    "python",
    "data",
    "engineer",
    "developer",
    "software",
    "backend",
    "fullstack",
    "full-stack",
    "automation",
    "ml",
    "agent",
    "cloud",
    "devops",
)

SALARY_RE = re.compile(
    r"(?:\$|€|£|USD\s?|EUR\s?|GBP\s?)\s?\d{2,3}(?:,\d{3}|\s?[kK])(?:\s?[-–to]+\s?(?:\$|€|£)?\s?\d{2,3}(?:,\d{3}|\s?[kK]))?",
    re.IGNORECASE,
)


def _extract_skills(text: str) -> list[str]:
    low = f" {text.lower()} "
    skills = [name for name, keys in SKILL_MAP.items() if any(k in low for k in keys)]
    return skills[:4] if skills else ["General Tech"]


def _detect_level(title: str) -> str:
    low = title.lower()
    if any(k in low for k in ["staff", "principal", "lead", "head of", "director", "vp "]):
        return "Lead / Staff"
    if any(k in low for k in ["senior", "sr.", "sr "]):
        return "Senior"
    if any(k in low for k in ["junior", "jr.", "entry", "intern", "graduate"]):
        return "Junior / Entry"
    return "Mid-Level"


def _normalize_region(location: str) -> str:
    low = (location or "").lower()
    if not low or any(k in low for k in ["worldwide", "anywhere", "global"]):
        return "Worldwide"
    if "usa" in low or "united states" in low or low == "us":
        return "US Remote"
    if any(k in low for k in ["europe", "emea", "eu", "germany", "uk", "berlin"]):
        return "EU / UK Remote"
    if any(k in low for k in ["india", "apac", "asia"]):
        return "APAC / India Remote"
    return location[:32]


def _days_ago(pub: str) -> int:
    if not pub:
        return 30
    try:
        cleaned = pub.replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return max(0, (datetime.now(timezone.utc) - dt).days)
    except Exception:  # noqa: BLE001
        return 30


def _extract_salary(stated: str, description: str) -> str:
    if stated and len(stated.strip()) >= 3:
        return stated.strip()
    match = SALARY_RE.search(description[:900])
    if match:
        return match.group(0).strip()
    return "Not listed"


def _compute_score(
    title: str,
    skills: list[str],
    region: str,
    salary: str,
    age_days: int,
) -> int:
    score = 20
    low_title = title.lower()

    # Tech / AI relevance bonus
    if any(k in low_title for k in HIGH_SIGNAL_KEYWORDS):
        score += 20
    if "AI / LLM" in skills:
        score += 15
    elif "Python" in skills or "Data / SQL" in skills:
        score += 10

    # Transparency bonus
    if salary != "Not listed":
        score += 18
    if region == "Worldwide":
        score += 12
    else:
        score += 5

    # Freshness bonus
    if age_days <= 2:
        score += 15
    elif age_days <= 7:
        score += 10
    elif age_days <= 14:
        score += 5

    return min(100, score)


def _deterministic_note(company: str, level: str, region: str, skills: list[str], salary: str) -> str:
    skill_str = ", ".join(skills[:3])
    sal_part = f"Salary: {salary}." if salary != "Not listed" else "Salary unlisted — ask in screen."
    return f"{level} · {region} · Stack: {skill_str}. Apply directly at {company}. {sal_part}"


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _llm_summarize(prompt: str) -> tuple[str | None, str]:
    if GEMINI_API_KEY:
        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
            )
            res = _post_json(
                url,
                {"contents": [{"parts": [{"text": prompt}]}]},
                {"Content-Type": "application/json"},
            )
            return res["candidates"][0]["content"]["parts"][0]["text"].strip(), "gemini"
        except Exception:  # noqa: BLE001
            pass

    if GROQ_API_KEY:
        try:
            res = _post_json(
                "https://api.groq.com/openai/v1/chat/completions",
                {
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 110,
                    "temperature": 0.2,
                },
                {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                },
            )
            return res["choices"][0]["message"]["content"].strip(), "groq"
        except Exception:  # noqa: BLE001
            pass

    if OPENROUTER_API_KEY:
        try:
            res = _post_json(
                "https://openrouter.ai/api/v1/chat/completions",
                {
                    "model": "meta-llama/llama-3.1-8b-instruct:free",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 110,
                },
                {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                },
            )
            return res["choices"][0]["message"]["content"].strip(), "openrouter"
        except Exception:  # noqa: BLE001
            pass

    return None, "deterministic"


def enrich_jobs(raw_jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Score, tag, and optionally enrich top roles with free LLM summaries."""
    enriched: list[dict[str, Any]] = []
    has_llm = bool(GEMINI_API_KEY or GROQ_API_KEY or OPENROUTER_API_KEY)

    for j in raw_jobs:
        full_text = f"{j['title']} {' '.join(j['tags'])} {j['description']}"
        skills = _extract_skills(full_text)
        level = _detect_level(j["title"])
        region = _normalize_region(j["location"])
        salary = _extract_salary(j["salary"], j["description"])
        age_days = _days_ago(j["published_at"])
        score = _compute_score(j["title"], skills, region, salary, age_days)

        enriched.append(
            {
                "score": score,
                "title": j["title"],
                "company": j["company"],
                "level": level,
                "region": region,
                "salary": salary,
                "skills": ", ".join(skills),
                "job_type": j["job_type"],
                "age_days": age_days,
                "source": j["source"],
                "summary": _deterministic_note(j["company"], level, region, skills, salary),
                "summary_source": "deterministic",
                "url": j["url"],
            }
        )

    enriched.sort(key=lambda x: (x["score"], -x["age_days"]), reverse=True)

    if has_llm:
        for idx, row in enumerate(enriched[:LLM_ENRICH_LIMIT]):
            raw_desc = next((r["description"] for r in raw_jobs if r["url"] == row["url"]), "")
            prompt = (
                "Write ONE crisp sentence (max 24 words) explaining what this candidate will build "
                "and the single strongest skill to highlight when applying. No fluff.\n\n"
                f"Role: {row['title']} at {row['company']}\nDescription: {raw_desc[:700]}"
            )
            txt, provider = _llm_summarize(prompt)
            if txt:
                row["summary"] = txt.replace("\n", " ")
                row["summary_source"] = provider
            if idx == 0:
                print(f"[worker] LLM enrichment active via: {provider}")
    else:
        print("[worker] No LLM API key detected — using zero-cost deterministic enrichment.")

    return enriched
