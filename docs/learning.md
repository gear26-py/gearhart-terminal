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
