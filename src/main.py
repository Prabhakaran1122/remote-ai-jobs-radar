"""Entrypoint: orchestrates Scout -> Worker -> Verifier -> Packager."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from packager import package_outputs
from scout import scout_remote_jobs
from verifier import verify_jobs
from worker import enrich_jobs


def main() -> int:
    print("=== Remote AI & Dev Jobs Radar: Starting Run ===")
    raw = scout_remote_jobs()
    if not raw:
        print("[main] No raw jobs returned from public APIs.")
        return 1

    enriched = enrich_jobs(raw)
    verified, rejected = verify_jobs(enriched)
    if not verified:
        print("[main] No jobs passed verification threshold.")
        return 1

    paths = package_outputs(verified, rejected)
    print("\n=== Run Complete! Generated Deliverables ===")
    for label, p in paths.items():
        print(f"  - {label:12s}: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
