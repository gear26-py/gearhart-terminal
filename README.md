# Gearhart Terminal · v0.1

A browser-based, open-source financial research prototype focused on AI infrastructure bottlenecks and fundamental investment analysis. No paid service or API key is required for this version. It is not an exchange or brokerage.

## Run

Open `index.html` in a modern desktop browser. The same file can be served on a static web host. TradingView widgets need internet access and may show delayed or unavailable quotes. The other modules run locally. No Python installation is needed to use the prebuilt app.

## Modules

- **Markets:** seven AI infrastructure stocks and SPY; date ranges, group filters, chart expansion, light/dark market theme. External TradingView widgets supply charts; their prices are not extracted or used by other modules.
- **Portfolio:** manually enter fractional shares, average cost, marked price and a shared snapshot date. Calculates market value, cost, unrealized P/L, return on cost and weights. Missing active marks suppress aggregate value and P/L. CSV export contains inputs, not market data. No historical or time-weighted returns yet.
- **Valuation lab:** five-year constant-growth FCFF DCF, WACC/terminal growth sensitivity, equity bridge and per-share value. Default inputs are fictional teaching inputs, not a company valuation.
- **Thesis monitor:** seven company theses, failure conditions, evidence notes and the existing 100-point quarterly scoring rubric. No ratings are supplied. Unknown inputs suppress the score rather than being imputed.
- **Methodology:** financial formulas, limitations and primary research links.

## Privacy and data

The portfolio and research notes are stored in browser localStorage when supported; they are not synchronized, encrypted or backed up. Storage for file:// URLs varies by browser. Export your ledger before clearing browser data. Do not enter account numbers, credentials or confidential holdings: the external chart script executes in the page context, and browser storage is not a secure vault. Use hypothetical positions for a public demo. No brokerage API or order execution is included. The source code is MIT-licensed; external data and widgets remain subject to their providers' terms. No market data is redistributed in this repository.

## Developer workflow

Requires Python 3 (standard library only) to rebuild and Node.js 20+ to run tests.

```sh
python build.py
node --test tests/finance.test.js
node --check src/app.js
```

`src/market-template.html` contains the original market dashboard. `src/panels.html` and `src/panels.css` define the new modules. `src/finance.js` is the pure calculation layer, and `src/app.js` handles the UI and local persistence. `build.py` combines them into `index.html` for portable use. GitHub Actions configuration is included for future commits.

## Publish when ready

Create a repository named `gearhart-terminal` on GitHub. Upload the contents of this folder (not private data). In repository Settings → Pages, select Deploy from a branch, `main`, `/ (root)` if GitHub Pages is available for the repository. The published URL will be shown by GitHub. Verify current provider terms and the public demo before sharing. This package does not create a repository or deploy a site.

## Roadmap

1. Verify chart embeds and mobile interactions in real browsers; isolate third-party chart code from any private portfolio storage.
2. Add documented, licensed market-data and SEC EDGAR adapters, including timestamps, caching and rate limits.
3. Add historical portfolio/benchmark returns and financial statements; distinguish price and total returns.
4. Add normalized valuation ratios, configurable fundamental ranking, point-in-time screening and risk analytics.
5. Add macro indicators and AI value-chain mapping; validate with reproducible test cases and publish documentation.

See `docs/learning.md` for the first learning session. The initial financial unit tests pass; live chart feeds, browser rendering and hosted deployment have not been verified in the build environment.
