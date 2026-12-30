const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'src', 'market-template.html'), 'utf8');
const app = fs.readFileSync(path.join(root, 'index.html'), 'utf8');

test('market snapshot is present in source and built application', () => {
  for (const html of [source, app]) {
    assert.match(html, /id="market-data-widget"/);
    assert.match(html, /embed-widget-market-quotes\.js/);
    assert.match(html, /id="refresh-market-data"/);
    for (const ticker of ['CLS', 'ETN', 'CRDO', 'RMBS', 'COHR', 'AMKR', 'MU', 'SPY']) {
      assert.ok(html.includes(`ticker:'${ticker}'`), `Missing ${ticker} in stock configuration`);
    }
  }
});

test('market data disclosure does not claim guaranteed real-time quotes', () => {
  assert.match(source, /may be delayed depending on the exchange/i);
  assert.match(source, /does not extract prices from the widget/i);
  assert.match(source, /does not load|exchange delays may apply/i);
});


test('financial statements panel is present and reads a normalized published dataset', () => {
  assert.match(app, /id="gt-financials"/);
  assert.ok(app.includes("fetch('data/financials/'"));
  assert.ok(app.includes('encodeURIComponent(ticker)'));
  assert.match(app, /SEC EDGAR Company Facts API/);
  assert.match(app, /No published financial dataset exists yet/);
});
