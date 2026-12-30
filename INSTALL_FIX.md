# Gearhart Terminal SEC pipeline path correction

This patch is arranged from the repository root. Extract its contents directly into your existing local `gearhart-terminal` clone, preserving folders. Do not replace or remove `.git/` or `LICENSE`.

After copying, verify these exact paths exist:

- `scripts/fetch_sec_facts.py`
- `src/financials.js`
- `.github/workflows/sec-financials.yml`
- `.github/workflows/tests.yml`
- `tests/test_sec_facts.py`
- `docs/sec-data-pipeline.md`
- `data/financials/.gitkeep`
- `index.html`

Then remove only these misplaced root-level duplicates if they exist:

- `fetch_sec_facts.py`
- `financials.js`
- `sec-financials.yml`
- `test_sec_facts.py`
- `sec-data-pipeline.md`
- `tests.yml`

Keep the correctly placed files in their folders. Keep root files such as `index.html`, `README.md`, `build.py`, `.gitignore`, and `LICENSE`.

Run or verify GitHub Actions tests, then commit and push. The SEC job requires a repository Actions secret named `SEC_USER_AGENT`, with value format `Gearhart Terminal contact: you@example.com`. Use an email address you monitor. Do not commit the value to source control.
