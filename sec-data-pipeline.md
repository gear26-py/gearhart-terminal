# SEC Company Facts pipeline (Micron pilot)

## What this adds

`Financial Statements` is the first company-fundamentals module. The browser reads `data/financials/MU.json`, a small normalized file generated from the SEC's XBRL Company Facts API. The browser does not call `data.sec.gov` directly because the SEC API does not support browser CORS.

## Data source

- Official endpoint: `https://data.sec.gov/api/xbrl/companyfacts/CIK0000723125.json`
- Company: Micron Technology, Inc. (MU)
- CIK: `0000723125`
- No API key is required.
- Every automated request must use a descriptive User-Agent identifying the application and a contact email. Keep the email in a GitHub Actions secret; do not hard-code it in public source files.

## Configure GitHub Actions

1. Open the repository's **Settings → Secrets and variables → Actions**.
2. Choose **New repository secret**.
3. Set the name to `SEC_USER_AGENT`.
4. Set the value to `Gearhart Terminal contact: your-monitored-email@example.com` (replace the example with an email you monitor).
5. Save the secret.
6. Open **Actions → Refresh SEC financial data → Run workflow**.
7. When the job succeeds, it commits `data/financials/MU.json`. GitHub Pages then republishes the Financial Statements tab.

A scheduled refresh runs weekly on Monday at 09:17 UTC. The workflow can also be run manually. GitHub Actions requires repository Actions to be enabled and the workflow token to have contents-write permission; the workflow requests that permission explicitly.

## Run locally

```bash
# Set an identifiable User-Agent in your shell; never commit it.
# PowerShell:
$env:SEC_USER_AGENT = "Gearhart Terminal contact: your-monitored-email@example.com"
python scripts/fetch_sec_facts.py --ticker MU --output data/financials/MU.json
```

## Normalization rules

- Annual periods use 10-K duration facts between 330 and 400 days.
- Quarterly periods use directly reported 10-Q duration facts between 70 and 120 days.
- Q4 is not reverse-engineered from annual less the first three quarters in this version.
- Balance-sheet facts are point-in-time values from the most recently filed 10-Q/10-K.
- Free cash flow = operating cash flow minus absolute capital expenditures, only when both facts exist.
- Margin calculations require both the numerator and revenue. Gross profit is derived as revenue minus cost of revenue only when the SEC does not provide a gross-profit fact for that period; this is flagged in the normalized data.
- Missing tags remain `null`; they are never turned into zero.
- The selected XBRL tag is recorded in `tag_map` for auditability.
- Company-specific XBRL extensions are not yet mapped. Inspect the filing when a value is missing or appears inconsistent.

## Validation

Run:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
python build.py
node --test tests/*.test.js
```

The tests use a synthetic fixture and verify normalization logic. They do not claim that a live SEC retrieval has succeeded. Confirm the workflow log, filing accession, filed date and selected facts before relying on values in research.
