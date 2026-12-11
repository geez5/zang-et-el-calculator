"""
Search Google Scholar via SearchApi.io for multiple exact phrases
and save both per-phrase result counts and matching papers.

Run:  python MLmodel.py
"""
import os
import time
from pathlib import Path
import requests
import pandas as pd


def _load_env(env_path=".env"):
    """Load KEY=VALUE or PowerShell `$env:KEY=\"VALUE\"` entries from .env if unset."""
    path = Path(env_path)
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("$env:"):
            line = line[len("$env:"):]
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


_load_env()
API_KEY = os.environ.get("SEARCHAPI_API_KEY")
if not API_KEY:
    raise RuntimeError("SEARCHAPI_API_KEY is not set. Add it to .env or your environment.")
BASE = "https://www.searchapi.io/api/v1/search"
PHRASES = ["zangh", "zang", "zangh et al", "zang et el"]
MAX_PAGES = 5  # Up to 20 results/page (1 SearchApi credit/page; Scholar caps at 50 pages / 1,000 results).
RESULTS_CSV = "scholar_results.csv"
SUMMARY_CSV = "scholar_summary.csv"

COLUMNS = [
    "phrase",
    "title",
    "authors",
    "publication",
    "cited_by",
    "link",
    "snippet",
    "position",
]


def fetch_scholar_pages(phrase, max_pages=MAX_PAGES):
    """Paginate through Google Scholar results for a single quoted phrase via SearchApi.io."""
    reported_total = None
    rows = []

    for page in range(1, max_pages + 1):
        params = {
            "engine": "google_scholar",
            "q": f'"{phrase}"',
            "page": page,
            "num": 20,
            "hl": "en",
            "api_key": API_KEY,
        }
        r = requests.get(BASE, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()

        if reported_total is None:
            reported_total = (data.get("search_information") or {}).get("total_results")
            if reported_total is not None:
                print(f'  Total results reported for "{phrase}": {reported_total:,}', flush=True)

        results = data.get("organic_results") or []
        if not results:
            break

        for item in results:
            authors = ", ".join(
                a["name"] for a in (item.get("authors") or []) if a.get("name")
            )
            cited_by = ((item.get("inline_links") or {}).get("cited_by") or {}).get("total", 0)
            rows.append({
                "phrase": phrase,
                "title": item.get("title"),
                "authors": authors,
                "publication": item.get("publication"),
                "cited_by": cited_by,
                "link": item.get("link"),
                "snippet": item.get("snippet"),
                "position": item.get("position"),
            })

        print(f'  Fetched page {page} for "{phrase}" ({len(rows):,} collected)...', flush=True)

        if not (data.get("pagination") or {}).get("next"):
            break
        time.sleep(0.2)

    final_total = reported_total if reported_total is not None else len(rows)
    return pd.DataFrame(rows, columns=COLUMNS), final_total


def search_all_phrases(phrases=PHRASES, max_pages=MAX_PAGES):
    """Run Google Scholar searches for each phrase and combine results + counts."""
    frames = []
    summary = []
    for phrase in phrases:
        print(f'Searching Google Scholar for "{phrase}"...', flush=True)
        df, total = fetch_scholar_pages(phrase, max_pages=max_pages)
        frames.append(df)
        summary.append({
            "phrase": phrase,
            "total_results": total,
            "fetched_works": len(df),
        })
    all_results = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=COLUMNS)
    summary_df = pd.DataFrame(summary, columns=["phrase", "total_results", "fetched_works"])
    return all_results, summary_df


if __name__ == "__main__":
    results_df, summary_df = search_all_phrases(PHRASES, max_pages=MAX_PAGES)
    results_df.to_csv(RESULTS_CSV, index=False)
    summary_df.to_csv(SUMMARY_CSV, index=False)
    print("\nSummary:")
    print(summary_df.to_string(index=False))
    print(f"\nSaved {len(results_df):,} works to {RESULTS_CSV} and counts to {SUMMARY_CSV}")