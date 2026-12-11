# Zang Et El Calculator

Searches **Google Scholar** (via [SearchApi.io](https://www.searchapi.io/)) for exact citation/name phrases and exports both per-phrase result counts and matching paper metadata.

## Default Search Phrases

Configured in `MLmodel.py` (`PHRASES`):
- `"zangh"`
- `"zang"`
- `"zangh et al"`
- `"zang et el"`

## Setup

1. Activate the virtual environment (or use a Python environment with `requests` and `pandas` installed):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   If installing packages fresh:
   ```powershell
   pip install requests pandas
   ```

2. Set your SearchApi key via environment variable (PowerShell):
   ```powershell
   $env:SEARCHAPI_API_KEY="your_searchapi_key"
   ```
   (A local `.env` file is ignored by git via `.gitignore`.)

## Usage

Run the script:

```powershell
python MLmodel.py
```

### Configuration (`MLmodel.py`)

- `PHRASES`: List of exact phrases to search (each wrapped in double quotes when queried).
- `MAX_PAGES`: Maximum pages to fetch per phrase (`20` results per page; `1` SearchApi credit per page). Google Scholar caps pagination at `50` pages (`1,000` results) per query.
- `RESULTS_CSV`: Output path for collected works (default: `scholar_results.csv`).
- `SUMMARY_CSV`: Output path for per-phrase counts (default: `scholar_summary.csv`).

## Output Files

- **`scholar_summary.csv`**: Columns `phrase,total_results,fetched_works` — Google Scholar's reported `total_results` and the number of works downloaded per phrase.
- **`scholar_results.csv`**: Columns `phrase,title,authors,publication,cited_by,link,snippet,position` — combined results across all configured phrases.

## Results

![Google Scholar total_results by search phrase](results.png)
