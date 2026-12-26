# Remote AI & Dev Jobs Radar + Execution Kit (Product #2, $0 Stack)

An automated multi-source pipeline that pulls live remote AI & software roles from **Remotive**, **Jobicy**, and **Arbeitnow**, removes duplicates and stale posts, scores every role (`0–100`), tags skills/region/level/salary, and bundles an **AI Job Application & Cold Outreach Kit**.

## Deliverables Generated Every Run
- `output/remote_ai_jobs_YYYY-MM-DD.csv` — Excel/Google Sheets tracker
- `output/remote_ai_jobs_YYYY-MM-DD.json` — Structured data feed
- `output/remote_ai_jobs_YYYY-MM-DD.md` — Readable report
- `output/ai_application_and_outreach_kit.md` — Execution kit (cold outreach + resume + interview prompts)
- `output/free_teaser_YYYY-MM-DD.md` — Top 5 free preview post for organic traffic
- `docs/index.html` — Live preview site for **GitHub Pages**

## Run Locally
```bash
python src/main.py
```

## Deploy for $0/month
1. Create a new GitHub repo `remote-ai-jobs-radar` and push this folder.
2. **Settings → Actions → General → Workflow permissions** → **Read and write permissions** → **Save**.
3. **Settings → Pages** → **Source: Deploy from a branch** → **`main` / `/docs`** → **Save**.
4. Create a Gumroad Digital Product (`$19`) at `https://caprokaran.gumroad.com/l/remote-ai-jobs` and upload the CSV + JSON + MD + `ai_application_and_outreach_kit.md`.
