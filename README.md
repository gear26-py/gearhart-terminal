# Gearhart Terminal · v0.3.0

A browser-based, open-source financial research prototype focused on AI infrastructure bottlenecks and fundamental investment analysis. No paid service or API key is required for this version. It is not an exchange or brokerage.

## Run

Open `index.html` in a modern desktop browser. The same file can be served on a static web host. The Financial Statements tab reads normalized JSON from `data/financials/`; it will show a clear not-yet-published message until the SEC workflow completes. TradingView widgets need internet access and may show delayed or unavailable quotes. The other modules run locally. No Python installation is needed to use the prebuilt app.

## Modules

- **Markets:** seven AI infrastructure stocks and SPY; a TradingView market-quote table showing the latest available price, daily change, open, high, low and previous close; date ranges, group filters, chart expansion, and light/dark theme. Embedded prices remain inside TradingView frames: the app does not scrape them or use them to calculate portfolio P&L. Exchange delays and data entitlements may apply.
- **Portfolio:** manually enter fractional shares, average cost, marked price and a shared snapshot date. Calculates market value, cost, unrealized P/L, return on cost and weights. Missing active marks suppress aggregate value and P/L. CSV export contains inputs, not market data. No historical or time-weighted returns yet.
- **Valuation lab:** five-year constant-growth FCFF DCF, WACC/terminal growth sensitivity, equity bridge and per-share value. Default inputs are fictional teaching inputs, not a company valuation.
- **Thesis monitor:** seven company theses, failure conditions, evidence notes and the existing 100-point quarterly scoring rubric. No ratings are supplied. Unknown inputs suppress the score rather than being imputed.
- **Financial statements:** SEC Company Facts viewer for the Micron pilot; populated when the SEC refresh workflow has run successfully. It shows annual and reported-quarter flows plus the latest balance sheet. Missing tags stay blank.
- **Methodology:** financial formulas, limitations and primary research links.

## Privacy and data

The portfolio and research notes are stored in browser localStorage when supported; they are not synchronized, encrypted or backed up. Storage for file:// URLs varies by browser. Export your ledger before clearing browser data. Do not enter account numbers, credentials or confidential holdings: the external chart script executes in the page context, and browser storage is not a secure vault. Use hypothetical positions for a public demo. No brokerage API or order execution is included. The source code is MIT-licensed; external data and widgets remain subject to their providers' terms. No market data is redistributed in this repository.

## Developer workflow

Requires Python 3 (standard library only) to rebuild and Node.js 20+ to run tests.

```sh
python build.py
python -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/*.test.js
node --check src/app.js
node --check src/financials.js
```

`scripts/fetch_sec_facts.py` downloads SEC Company Facts on the server side and normalizes Micron data to `data/financials/MU.json`. The SEC API requires a descriptive User-Agent with a contact email and does not support browser CORS. Add a repository Actions secret named `SEC_USER_AGENT` (format: `Gearhart Terminal contact: your-email@example.com`), then run Actions → Refresh SEC financial data → Run workflow. A weekly refresh is also scheduled. Do not commit a personal email into the source code.

`src/financials.js` displays the generated static JSON in the Financial Statements tab. `src/market-template.html` contains the original market dashboard. `src/panels.html` and `src/panels.css` define the new modules. `src/finance.js` is the pure calculation layer, and `src/app.js` handles the UI and local persistence. `build.py` combines them into `index.html` for portable use. GitHub Actions configuration is included for future commits.

## Publish when ready

Create a repository named `gearhart-terminal` on GitHub. Upload the contents of this folder (not private data). In repository Settings → Pages, select Deploy from a branch, `main`, `/ (root)` if GitHub Pages is available for the repository. The published URL will be shown by GitHub. Verify current provider terms and the public demo before sharing. This package does not create a repository or deploy a site.

## Roadmap

1. Verify chart and quote embeds on desktop and mobile; keep external widget data separate from private portfolio storage.
2. Add a licensed first-party market-data adapter with documented quote timestamps, exchange delay labels, caching and rate limits; add SEC EDGAR fundamentals.
3. Expand SEC Company Facts integration from Micron to the remaining six portfolio companies; distinguish price and total returns.
4. Add normalized valuation ratios, configurable fundamental ranking, point-in-time screening and risk analytics.
5. Add macro indicators and AI value-chain mapping; validate with reproducible test cases and publish documentation.

See `docs/learning.md` for the first learning session. The financial calculation tests cover portfolio arithmetic, DCF assumptions and score validation. Market quotes and charts are external TradingView embeds; feed availability and exchange-level latency must be checked in the live browser.
