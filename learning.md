# Learning session 1 — Financial logic and software separation

## 1. Portfolio accounting

Two shares purchased at $100 each and marked at $120 each have $200 cost, $240 market value, $40 unrealized gain and 20% return on cost. Enter this example in the portfolio ledger, then clear the marked price. Explain why an unknown mark must not become a zero-dollar market value.

Return on cost is not a time-weighted return; contributions, dividends and realized trades need separate accounting.

## 2. Discounted cash flow

The valuation lab forecasts unlevered free cash flow (FCFF) for five years. WACC is the discount rate. The terminal value uses a perpetual-growth formula and is discounted to the present. Add cash, subtract debt, divide by diluted shares. Cash, debt, FCFF and shares must use consistent millions units.

Try base FCFF 100, growth 0%, WACC 10%, terminal growth 0%, cash 50, debt 100, shares 50. The model should produce enterprise value $1,000M, equity $950M, and $19/share. Increase WACC to 12% and explain why the value falls. Set terminal growth equal to WACC and observe the validation error.

This simple model is not suitable for every business (especially financial institutions or firms with negative current FCFF). Real valuations require normalized forecasts, non-operating assets and other claims where material.

## 3. Fundamental scoring

The current rubric weights revenue/guidance and earnings revisions 20% each, margins and valuation 15% each, and FCF, competition, concentration/balance sheet 10% each. All ratings of 3 yield 60/100, which falls into review under the existing thresholds. That is a design choice, not an empirically validated signal. Consider whether neutral should map to hold and how you would calibrate the rubric without hindsight.

## 4. Software concepts

Open `src/finance.js`. A pure function takes inputs and returns outputs without fetching data or changing browser state. This makes calculations reproducible and testable. `src/app.js` translates user inputs into numbers, calls these functions and displays results. `build.py` packages the modules. Tests check known numerical examples and invalid inputs.

## 5. Your first contribution

Add a test for a holding with a 20% loss. Then propose one financial metric to improve the rubric (e.g., net debt/EBITDA or cash conversion) and write a precise definition, data source and missing-data policy before changing the code.


# Learning session 2 — Market-data widgets and source boundaries

## 1. The quote snapshot

The Markets page now includes a TradingView Market Data / Market Quotes embed configured for the seven model holdings plus SPY. It presents the latest available price and daily change alongside session reference values (open, high, low and previous close). The widget is a third-party iframe, not a quote API.

## 2. Why the page does not calculate P&L from the widget

The quote data is rendered in a cross-origin iframe. The browser's same-origin security rules prevent Gearhart Terminal JavaScript from reading the iframe's internal DOM. This is an important boundary: the terminal does not scrape or silently repurpose the displayed quotes. Portfolio marks remain explicit user-entered inputs until we integrate a data provider that permits programmatic use.

## 3. Delayed versus real-time data

TradingView's available data level can vary by exchange and entitlement. A chart appearing on screen does not prove that the quote is exchange-real-time. Before using a quote for a decision, inspect the market-session indicator and any delay / timestamp information the provider displays. After-hours and closed-market sessions should not be mistaken for active trading.

## 4. What we have not added yet

The quote widget does not provide a programmatic feed, a reliable portfolio-level daily P&L calculation, or a verified volume field in this integration. Those require a licensed API or another provider endpoint with an appropriate redistribution and display license. We will not invent values or infer a quote timestamp from the page load time.

## 5. Practice task

Open the new Market snapshot and pick one symbol. Compare its displayed last price and daily change with the same symbol's chart. Note whether the regular session is open and record the timestamp / delay label shown by TradingView. Explain why the terminal's status text says “exchange delays may apply” instead of promising a real-time feed.


# Learning session 3 — SEC XBRL fundamentals pipeline

## 1. The source of truth

SEC Company Facts is a JSON API that aggregates standard-taxonomy XBRL facts disclosed by a company. It does not require an API key. The SEC asks automated clients to identify themselves with a descriptive User-Agent and its API does not support browser CORS, so Gearhart fetches the data in Python through a GitHub Actions workflow and publishes only a normalized JSON file to GitHub Pages.

## 2. Period flows versus point-in-time balances

Revenue, operating income, net income, operating cash flow and capex are flows measured over a period. Assets, liabilities, cash and inventory are point-in-time balances at the filing date. Do not add balance-sheet values across quarters or compare a 3-month cash flow with a 12-month revenue figure.

## 3. XBRL tags and mapping

The processor tries a documented list of US-GAAP / DEI tag aliases. It records the selected tag in `tag_map`. Different companies can use different standard tags or company-specific extensions. A blank value means the processor did not find a mapped fact; it does not mean zero. Inspect the filing and extend the mapping deliberately rather than guessing.

## 4. The normalization rules

Annual facts come from 10-K durations around a fiscal year. Quarter facts are directly reported 10-Q durations around one quarter. In this version Q4 is omitted instead of being reverse-calculated from annual and interim periods. Free cash flow is operating cash flow less capex. Gross profit is derived from revenue less cost of revenue only if the direct gross-profit fact is absent.

## 5. Your practical exercise

Open the Financial Statements tab after the SEC workflow succeeds. Select the latest quarter. Identify the period end and filing date. Then compare its revenue, operating cash flow and capex to the 10-Q. Explain why a positive net income number can coexist with negative free cash flow in a quarter with heavy investment.
