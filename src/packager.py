"""Packager module: outputs CSV, JSON, MD, free teaser, AI Application Kit, and GitHub Pages site."""

from __future__ import annotations

import csv
import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DOCS_DIR, OUTPUT_DIR, PRODUCT_PRICE, PRODUCT_TITLE, PRODUCT_URL, TEASER_COUNT

CSV_FIELDS = [
    "score",
    "title",
    "company",
    "level",
    "region",
    "salary",
    "skills",
    "job_type",
    "age_days",
    "source",
    "summary",
    "url",
]


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _write_full_md(path: Path, date_str: str, rows: list[dict[str, Any]]) -> None:
    lines = [
        f"# {PRODUCT_TITLE} ({date_str})",
        "",
        f"**Verified Remote Roles:** {len(rows)}  ",
        f"**Generated Automatically:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "| Score | Role | Company | Level | Region | Salary | Skills |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in rows:
        safe_title = r["title"].replace("|", "\\|")
        lines.append(
            f"| {r['score']} | [{safe_title}]({r['url']}) | {r['company']} | "
            f"{r['level']} | {r['region']} | {r['salary']} | {r['skills']} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_teaser_md(path: Path, date_str: str, rows: list[dict[str, Any]]) -> None:
    top = rows[:TEASER_COUNT]
    lines = [
        f"# Free Weekly Remote AI & Dev Jobs — Top {len(top)} Verified Roles ({date_str})",
        "",
        f"Every week our automated pipeline pulls live remote roles from multiple public boards, "
        f"removes duplicates and stale posts, and ranks the best matches. **{len(rows)}** roles passed verification this week.",
        "",
    ]
    for idx, r in enumerate(top, start=1):
        lines.append(f"### {idx}. {r['title']} — {r['company']}")
        lines.append(
            f"- **Score:** {r['score']}/100 | **Level:** {r['level']} | **Region:** {r['region']} | **Salary:** {r['salary']}"
        )
        lines.append(f"- **Skills:** {r['skills']} | **Posted:** {r['age_days']}d ago")
        lines.append(f"- **Apply:** {r['url']}")
        lines.append("")

    remaining = max(0, len(rows) - len(top))
    lines.extend(
        [
            "---",
            f"### Get all {len(rows)} verified remote roles ({remaining} more) + AI Application & Outreach Kit",
            f"Instant download (CSV + JSON + MD + Kit) for **{PRODUCT_PRICE}**: {PRODUCT_URL}",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_application_kit(path: Path) -> None:
    kit = """# AI Job Application & Cold Outreach Execution Kit

> Included free inside every **Weekly Verified Remote AI & Dev Jobs Pack** to turn raw leads into interviews faster.

## 1. Tailored Cold Message to a Hiring Manager (LinkedIn / Email)
```text
Subject: Quick note re: {Role} at {Company}

Hi {Name},

I saw you're hiring a {Role} ({Region}). One problem I noticed in your job post is {Specific Problem/Requirement}.

I recently built {1-sentence relevant project/result with numbers} using {Skill 1} and {Skill 2}.

Would it be useful if I sent a quick 2-minute breakdown of how I'd approach {Specific Problem} in week one?

Best,
{Your Name}
{GitHub / Portfolio Link}
```

## 2. Prompt: Tailor Your Resume Bullet Points in 60 Seconds
Paste this into ChatGPT, Claude, or Gemini:
```text
You are a technical hiring manager. Compare my resume below against this job description.
1. List the top 5 missing or under-emphasized keywords.
2. Rewrite my 3 most relevant experience bullets to match the role's exact outcomes (keep metrics truthful — never invent numbers).
3. Draft a crisp 3-sentence cover note under 90 words.

Job Description:
{PASTE JOB DESCRIPTION}

My Resume:
{PASTE RESUME}
```

## 3. Prompt: 10-Minute Interview Prep Brief
```text
Based on this role ({Role} at {Company}), generate:
- 5 likely technical questions (with short bullet hints for strong answers)
- 3 smart questions I can ask the hiring manager that show I understand their product
- 1 tiny portfolio/mini-project idea (under 2 hours) that would stand out immediately
```

## 4. Simple Weekly Application Tracker Routine
1. Open the included `.csv` file in **Excel** or **Google Sheets**.
2. Filter `region` to your eligible zone (`Worldwide` or your country).
3. Sort by `score` descending and pick your **top 5 roles** only.
4. Send **5 tailored applications + 5 direct hiring-manager notes** instead of 50 generic clicks.
"""
    path.write_text(kit, encoding="utf-8")


def _write_landing_html(path: Path, date_str: str, rows: list[dict[str, Any]]) -> None:
    top = rows[:TEASER_COUNT]
    worldwide_count = sum(1 for r in rows if r["region"] == "Worldwide")
    salary_count = sum(1 for r in rows if r["salary"] != "Not listed")

    cards = []
    for r in top:
        cards.append(
            f"""
            <article class="card">
              <div class="meta">
                <span class="badge score">Score {r['score']}/100</span>
                <span class="badge region">{html.escape(r['region'])}</span>
                <span class="badge level">{html.escape(r['level'])}</span>
                <span class="badge salary">{html.escape(r['salary'])}</span>
              </div>
              <h3><a href="{html.escape(r['url'])}" target="_blank" rel="noopener">{html.escape(r['title'])}</a></h3>
              <p class="company">{html.escape(r['company'])} &middot; Posted {r['age_days']}d ago &middot; {html.escape(r['source'])}</p>
              <p class="summary">{html.escape(r['summary'])}</p>
            </article>
            """
        )

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(PRODUCT_TITLE)}</title>
  <style>
    :root {{ --bg:#09101f; --panel:#121c34; --text:#eef2ff; --muted:#9fb0d0; --accent:#38bdf8; --green:#4ade80; --border:#243356; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
    .wrap {{ max-width:880px; margin:0 auto; padding:48px 20px 72px; }}
    h1 {{ font-size:2rem; margin:0 0 8px; }}
    .sub {{ color:var(--muted); margin:0 0 28px; }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(175px,1fr)); gap:12px; margin-bottom:28px; }}
    .stat {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:16px; }}
    .stat b {{ display:block; font-size:1.45rem; color:var(--green); }}
    .stat span {{ color:var(--muted); font-size:0.9rem; }}
    .cta {{ display:inline-block; background:var(--accent); color:#042030; font-weight:700; text-decoration:none; padding:13px 24px; border-radius:8px; margin-bottom:32px; }}
    .card {{ background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:18px; margin-bottom:14px; }}
    .card h3 {{ margin:10px 0 4px; font-size:1.08rem; }}
    .card a {{ color:var(--text); text-decoration:none; }}
    .card a:hover {{ text-decoration:underline; }}
    .company {{ color:var(--muted); font-size:0.88rem; margin:0 0 8px; }}
    .summary {{ margin:0; font-size:0.95rem; color:#dbe5ff; }}
    .badge {{ display:inline-block; font-size:0.75rem; font-weight:600; padding:3px 8px; border-radius:999px; margin:0 6px 4px 0; border:1px solid var(--border); }}
    .score {{ color:var(--green); }}
    .region {{ color:var(--accent); }}
    .level {{ color:#d8b4fe; }}
    .salary {{ color:#fbbf24; }}
    footer {{ margin-top:36px; color:var(--muted); font-size:0.85rem; }}
  </style>
</head>
<body>
  <main class="wrap">
    <h1>{html.escape(PRODUCT_TITLE)}</h1>
    <p class="sub">Fresh, deduplicated remote AI &amp; software roles from multiple public boards + ready-to-use AI Outreach Kit. Updated {html.escape(date_str)}.</p>
    <section class="stats">
      <div class="stat"><b>{len(rows)}</b><span>Verified Remote Roles</span></div>
      <div class="stat"><b>{worldwide_count}</b><span>Worldwide Eligible</span></div>
      <div class="stat"><b>{salary_count}</b><span>With Listed Salary</span></div>
    </section>
    <a class="cta" href="{html.escape(PRODUCT_URL)}" target="_blank" rel="noopener">Unlock All {len(rows)} Roles + AI Application Kit ({html.escape(PRODUCT_PRICE)})</a>
    <h2>Top {len(top)} Verified Roles (Free Preview)</h2>
    {''.join(cards)}
    <footer>Updated automatically every Monday via GitHub Actions ($0 stack).</footer>
  </main>
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")


def package_outputs(rows: list[dict[str, Any]], rejected: dict[str, int]) -> dict[str, str]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    csv_path = OUTPUT_DIR / f"remote_ai_jobs_{date_str}.csv"
    json_path = OUTPUT_DIR / f"remote_ai_jobs_{date_str}.json"
    md_path = OUTPUT_DIR / f"remote_ai_jobs_{date_str}.md"
    teaser_path = OUTPUT_DIR / f"free_teaser_{date_str}.md"
    kit_path = OUTPUT_DIR / "ai_application_and_outreach_kit.md"
    html_path = OUTPUT_DIR / "index.html"
    docs_html_path = DOCS_DIR / "index.html"

    _write_csv(csv_path, rows)
    json_path.write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "verified_count": len(rows),
                "rejected_summary": rejected,
                "items": rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    _write_full_md(md_path, date_str, rows)
    _write_teaser_md(teaser_path, date_str, rows)
    _write_application_kit(kit_path)
    _write_landing_html(html_path, date_str, rows)
    _write_landing_html(docs_html_path, date_str, rows)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    return {
        "csv": str(csv_path),
        "json": str(json_path),
        "markdown": str(md_path),
        "teaser": str(teaser_path),
        "kit": str(kit_path),
        "landing_html": str(html_path),
        "pages_html": str(docs_html_path),
    }
