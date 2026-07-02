# Prompt template: build a custom scraper

Fill in the placeholders and paste this into Claude Code (with the Bright Data skills
installed):

---

Build me a custom scraper for `<SITE, e.g. a blog archive page>`.

Sample URL: `<SAMPLE_URL>`

Fields I want per record:

- `<field_1>` (e.g. title)
- `<field_2>` (e.g. author)
- `<field_3>` (e.g. published_date)
- `<field_4>` (e.g. url)

Steps:

1. First check if Bright Data already has a pre-built extractor for this domain. If yes,
   use it and skip to step 5.
2. Fetch the sample URL and inspect the page structure to confirm the fields exist.
3. Create a custom collector with the Bright Data CLI, generate the scraper for exactly
   these fields, and publish it.
4. Verify the collector by running it against the sample URL and show me the parsed
   records.
5. Write a Python script that triggers the collector API, polls until the dataset is
   ready, and writes the records to `data/records.json`. Read the API token from the
   `BRIGHTDATA_API_TOKEN` env var.
