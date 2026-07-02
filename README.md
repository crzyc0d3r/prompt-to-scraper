# prompt-to-scraper

Turn any public website into a custom, callable API from inside Claude Code, using the
[Bright Data CLI](https://github.com/brightdata/cli) and its Scraper Studio workflow.

## Why

Coding agents have weak built-in options for real web data:

- Built-in fetch tools summarize pages through a smaller model instead of returning full content.
- Search tools return ranked results, not the page itself.
- Raw HTTP fetching gets blocked by bot protection and cannot render JavaScript-heavy pages.

Bright Data's CLI adds managed scraping infrastructure (unblocking, CAPTCHA handling, browser
rendering) as agent skills. It ships pre-built extractors for 40+ major platforms, and for every
other site, **Scraper Studio** generates a custom scraper from a plain-language description,
publishes it as an API ("collector"), and can repair it when the page layout changes.

This repo captures that workflow as a reproducible scaffold:

1. A Claude Code project configured with the Bright Data skills.
2. The prompt template that drives the custom-scraper build.
3. A standalone Python client that triggers the published collector, polls for results, and
   writes the records to JSON — the same artifact the agent session produces at the end.

## CODE MAP

| File | Responsibility |
|------|----------------|
| `README.md` | What this is, setup, and run instructions. |
| `CLAUDE.md` | Project memory for Claude Code: how to approach scraping tasks in this repo. |
| `prompts/build_scraper.md` | The one-shot prompt template that makes Claude Code build, verify, and wrap a custom scraper. |
| `scripts/run_collector.py` | Standalone client: trigger a collector by ID, poll until the dataset is ready, save JSON. |
| `requirements.txt` | Python dependencies (`requests`). |
| `.gitignore` | Keeps scraped output and caches out of git. |

## Architecture

```mermaid
flowchart LR
    U[You: one-line prompt] --> CC[Claude Code]
    CC -->|scraper-builder skill| CLI[Bright Data CLI]
    CLI -->|no pre-built extractor?| SS[Scraper Studio<br/>AI-generates collector]
    SS --> API[(Published collector API)]
    CC -->|verifies against sample URL| API
    CC -->|writes| PY[scripts/run_collector.py]
    PY -->|trigger + poll| API
    API --> JSON[records.json]
```

## Setup

1. Create a [Bright Data](https://brightdata.com) account and grab an API token.
2. Install the CLI and the Claude Code skills — follow the install instructions in the
   [brightdata/cli repo](https://github.com/brightdata/cli). This registers skills for
   scraping, search, structured feeds, and the scraper builder inside Claude Code.
3. Export your token (placeholder — never commit a real token):

   ```bash
   export BRIGHTDATA_API_TOKEN="your-token-here"
   ```

4. Python client dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Build a custom scraper

Open Claude Code in this repo and paste `prompts/build_scraper.md` with your target site and
fields filled in. The session will:

1. Check whether the domain has a pre-built extractor (40+ platforms are covered).
2. If not, fetch the page, inspect its structure, and decide what maps to your fields.
3. Create the collector template via the CLI and trigger AI generation.
4. Run the collector against your sample URL to verify the extracted fields.
5. Write a Python script (like `scripts/run_collector.py`) that calls the published API.

The same generate/approve/publish/repair loop is also available in the Scraper Studio
dashboard if you prefer a UI over the terminal.

## Call the published collector

```bash
python scripts/run_collector.py \
    --collector-id <YOUR_COLLECTOR_ID> \
    --input '{"url": "https://example.com/some/page"}' \
    --out records.json
```

The script POSTs the trigger request, polls the dataset endpoint until the run finishes, and
writes the records to `records.json`. Endpoint paths follow Bright Data's collector API
conventions and can be overridden with `--trigger-url` / `--dataset-url` if your account uses
a different API surface (check their docs).

## Notes

- `BRIGHTDATA_API_TOKEN` is read from the environment only; nothing is stored in the repo.
- Scrape responsibly: only public pages, respect the target site's terms and applicable law.
