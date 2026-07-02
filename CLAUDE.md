# Project instructions

This repo builds custom web scrapers with the Bright Data CLI and publishes them as APIs.

## Rules of engagement

- Before building anything custom, check whether the target domain is covered by a
  pre-built Bright Data extractor. Use the custom scraper path only when it is not.
- When building a custom collector:
  1. Fetch the sample URL through the Bright Data scraping skill (never raw HTTP).
  2. Inspect the page structure and map it to the user's requested fields.
  3. Create the collector template with the CLI, trigger AI generation, and wait for it.
  4. Verify by running the collector against the sample URL; show the extracted record.
  5. Wrap the published collector in a Python script modeled on
     `scripts/run_collector.py` (trigger, poll, write JSON).
- Read the API token from the `BRIGHTDATA_API_TOKEN` environment variable. Never write
  tokens into files.
- Save scraped output under `data/` (gitignored).
