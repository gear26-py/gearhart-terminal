#!/usr/bin/env python3
"""Fetch and normalize SEC Company Facts for a supported public company.

The SEC Company Facts endpoint is server-side only (no browser CORS). Set
SEC_USER_AGENT to an identifiable application name plus a monitored contact
email, e.g. 'Gearhart Terminal contact: analyst@example.com'.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

COMPANIES = {
    "MU": {"name": "Micron Technology, Inc.", "cik": "0000723125", "exchange": "NASDAQ"},
}

# SEC standard-taxonomy tags differ between filers. These aliases are tried
# in order; the dataset records the selected tag so the mapping is auditable.
FACTS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenues"],
    "cost_of_revenue": ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization"],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"],
    "capital_expenditures": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "depreciation_amortization": ["DepreciationDepletionAndAmortization", "DepreciationDepletionAndAmortizationPropertyPlantAndEquipment"],
    "assets": ["Assets"],
    "liabilities": ["Liabilities"],
    "equity": ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "inventory": ["InventoryNet"],
    "current_debt": ["LongTermDebtCurrent", "ShortTermBorrowings"],
    "long_term_debt": ["LongTermDebtNoncurrent", "LongTermDebt"],
    "shares_outstanding": ["EntityCommonStockSharesOutstanding"],
}

FLOW_KEYS = {
    "revenue", "cost_of_revenue", "gross_profit", "operating_income", "net_income",
    "operating_cash_flow", "capital_expenditures", "depreciation_amortization",
}


def fetch_companyfacts(cik: str, user_agent: str, timeout: int = 40) -> Dict[str, Any]:
    if not user_agent or "@" not in user_agent:
        raise ValueError("Set SEC_USER_AGENT to an identifiable app name and contact email.")
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    req = urllib.request.Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "application/json",
        # Identity avoids relying on optional decompression behavior in urllib.
        "Accept-Encoding": "identity",
    })
    with urllib.request.urlopen(req, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"SEC returned HTTP {response.status}")
        raw = response.read()
    return json.loads(raw.decode("utf-8"))


def _fact_bucket(companyfacts: Dict[str, Any], tag: str) -> Optional[Dict[str, Any]]:
    facts = companyfacts.get("facts", {})
    for taxonomy in ("us-gaap", "dei"):
        bucket = facts.get(taxonomy, {}).get(tag)
        if bucket:
            return bucket
    return None


def _select_unit(bucket: Dict[str, Any], key: str) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    units = bucket.get("units", {})
    if not units:
        return None
    preferred = ["USD"]
    if key == "shares_outstanding":
        preferred = ["shares"]
    for unit in preferred:
        if unit in units:
            return unit, units[unit]
    # Never silently mix currencies or per-share measures. Unknown unit is skipped.
    return None


def _valid_form(row: Dict[str, Any]) -> bool:
    return row.get("form") in {"10-K", "10-Q"} and row.get("filed") and row.get("end")


def _days(row: Dict[str, Any]) -> Optional[int]:
    if not row.get("start"):
        return None
    try:
        return (dt.date.fromisoformat(row["end"]) - dt.date.fromisoformat(row["start"])).days + 1
    except ValueError:
        return None


def _rows_for_metric(companyfacts: Dict[str, Any], key: str) -> Tuple[Optional[str], List[Dict[str, Any]]]:
    for tag in FACTS[key]:
        bucket = _fact_bucket(companyfacts, tag)
        if not bucket:
            continue
        chosen = _select_unit(bucket, key)
        if not chosen:
            continue
        unit, rows = chosen
        return tag, [dict(row, _unit=unit) for row in rows if _valid_form(row)]
    return None, []


def _dedupe_duration(rows: Iterable[Dict[str, Any]], period: str, as_of: str) -> List[Dict[str, Any]]:
    selected: Dict[Tuple[str, str], Dict[str, Any]] = {}
    today = dt.date.fromisoformat(as_of)
    for row in rows:
        try:
            filed = dt.date.fromisoformat(row["filed"])
        except (KeyError, ValueError):
            continue
        if filed > today:
            continue
        days = _days(row)
        if days is None:
            continue
        if period == "annual":
            if row.get("form") != "10-K" or not 330 <= days <= 400:
                continue
        else:
            if row.get("form") != "10-Q" or not 70 <= days <= 120:
                continue
        key = (row.get("start", ""), row.get("end", ""))
        old = selected.get(key)
        if old is None or row.get("filed", "") > old.get("filed", ""):
            selected[key] = row
    return sorted(selected.values(), key=lambda x: x["end"])


def _dedupe_instant(rows: Iterable[Dict[str, Any]], as_of: str) -> List[Dict[str, Any]]:
    selected: Dict[str, Dict[str, Any]] = {}
    today = dt.date.fromisoformat(as_of)
    for row in rows:
        try:
            if dt.date.fromisoformat(row["filed"]) > today:
                continue
        except (KeyError, ValueError):
            continue
        if row.get("start"):
            continue
        end = row.get("end")
        if not end:
            continue
        old = selected.get(end)
        if old is None or row.get("filed", "") > old.get("filed", ""):
            selected[end] = row
    return sorted(selected.values(), key=lambda x: x["end"])


def normalize_companyfacts(companyfacts: Dict[str, Any], ticker: str, as_of: Optional[str] = None) -> Dict[str, Any]:
    ticker = ticker.upper()
    if ticker not in COMPANIES:
        raise ValueError(f"Unsupported pilot ticker: {ticker}. Supported: {', '.join(COMPANIES)}")
    as_of = as_of or dt.date.today().isoformat()
    company = COMPANIES[ticker]
    entity_name = companyfacts.get("entityName") or company["name"]
    metric_rows: Dict[str, List[Dict[str, Any]]] = {}
    tags: Dict[str, Optional[str]] = {}
    units: Dict[str, Optional[str]] = {}
    for key in FACTS:
        tag, rows = _rows_for_metric(companyfacts, key)
        tags[key] = tag
        units[key] = rows[0].get("_unit") if rows else ("shares" if key == "shares_outstanding" else "USD")
        metric_rows[key] = rows

    annual_maps: Dict[str, Dict[str, Dict[str, Any]]] = {}
    quarterly_maps: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for key, rows in metric_rows.items():
        if key in FLOW_KEYS:
            annual_maps[key] = {r["end"]: r for r in _dedupe_duration(rows, "annual", as_of)}
            quarterly_maps[key] = {r["end"]: r for r in _dedupe_duration(rows, "quarterly", as_of)}
        else:
            annual_maps[key] = {}
            quarterly_maps[key] = {}

    def value_for(record_map: Dict[str, Dict[str, Any]], key: str, end: str) -> Optional[float]:
        row = record_map.get(key, {}).get(end)
        if not row:
            return None
        return float(row["val"])

    annual_ends = sorted({end for records in annual_maps.values() for end in records})[-6:]
    quarter_ends = sorted({end for records in quarterly_maps.values() for end in records})[-8:]

    def build_period(ends: Sequence[str], records: Dict[str, Dict[str, Dict[str, Any]]], label: str) -> List[Dict[str, Any]]:
        output = []
        for end in ends:
            row: Dict[str, Any] = {"period_end": end, "period_type": label}
            row_meta = None
            for key in records:
                fact = records[key].get(end)
                if fact and (row_meta is None or fact.get("filed", "") > row_meta.get("filed", "")):
                    row_meta = fact
            row["filed"] = row_meta.get("filed") if row_meta else None
            row["form"] = row_meta.get("form") if row_meta else None
            row["accession"] = row_meta.get("accn") if row_meta else None
            for key in FLOW_KEYS:
                row[key] = value_for(records, key, end)
            # Capital expenditure is reported as a positive cash outflow in SEC facts.
            ocf, capex = row.get("operating_cash_flow"), row.get("capital_expenditures")
            row["free_cash_flow"] = ocf - abs(capex) if ocf is not None and capex is not None else None
            revenue, gross = row.get("revenue"), row.get("gross_profit")
            if gross is None and revenue is not None and row.get("cost_of_revenue") is not None:
                gross = revenue - row["cost_of_revenue"]
                row["gross_profit"] = gross
                row["gross_profit_derived"] = True
            row["gross_margin_pct"] = gross / revenue * 100 if gross is not None and revenue not in (None, 0) else None
            op = row.get("operating_income")
            row["operating_margin_pct"] = op / revenue * 100 if op is not None and revenue not in (None, 0) else None
            row["net_margin_pct"] = row["net_income"] / revenue * 100 if row.get("net_income") is not None and revenue not in (None, 0) else None
            row["fcf_margin_pct"] = row["free_cash_flow"] / revenue * 100 if row["free_cash_flow"] is not None and revenue not in (None, 0) else None
            output.append(row)
        return output

    latest_balance: Dict[str, Any] = {"period_end": None, "filed": None}
    for key in ("assets", "liabilities", "equity", "cash", "inventory", "current_debt", "long_term_debt", "shares_outstanding"):
        tag = tags.get(key)
        if not tag:
            latest_balance[key] = None
            continue
        bucket = _fact_bucket(companyfacts, tag)
        chosen = _select_unit(bucket or {}, key)
        rows = chosen[1] if chosen else []
        valid = [r for r in rows if _valid_form(r) and not r.get("start") and r.get("form") in {"10-K", "10-Q"} and r.get("filed", "") <= as_of]
        valid.sort(key=lambda x: (x.get("end", ""), x.get("filed", "")))
        latest = valid[-1] if valid else None
        latest_balance[key] = float(latest["val"]) if latest else None
        if latest and (not latest_balance["period_end"] or latest["end"] > latest_balance["period_end"]):
            latest_balance["period_end"] = latest["end"]
            latest_balance["filed"] = latest.get("filed")
    if latest_balance.get("current_debt") is not None or latest_balance.get("long_term_debt") is not None:
        latest_balance["total_debt"] = (latest_balance.get("current_debt") or 0) + (latest_balance.get("long_term_debt") or 0)
    else:
        latest_balance["total_debt"] = None
    if latest_balance.get("cash") is not None and latest_balance.get("total_debt") is not None:
        latest_balance["net_debt"] = latest_balance["total_debt"] - latest_balance["cash"]
    else:
        latest_balance["net_debt"] = None

    return {
        "schema_version": "1.0",
        "ticker": ticker,
        "company_name": entity_name,
        "cik": company["cik"],
        "exchange": company["exchange"],
        "source": "SEC EDGAR Company Facts API",
        "source_url": f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company['cik']}.json",
        "retrieved_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "as_of_date": as_of,
        "currency": "USD",
        "units": "USD unless otherwise noted; amounts are raw dollars, not millions",
        "tag_map": tags,
        "annual": build_period(annual_ends, annual_maps, "annual"),
        "quarterly": build_period(quarter_ends, quarterly_maps, "quarterly"),
        "latest_balance_sheet": latest_balance,
        "data_notes": [
            "Only standard SEC us-gaap and dei facts are mapped; company-specific extensions may be omitted.",
            "Quarterly values use directly reported 10-Q duration facts; the Q4 value is not derived from annual less prior quarters.",
            "Missing values are null, not zero. SEC facts can be restated; compare accession number and filed date.",
            "Cash flow and income statement values are period flows; balance sheet values are point-in-time stocks.",
            "Free cash flow is calculated as operating cash flow minus absolute capital expenditures when both are present.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticker", default="MU", choices=sorted(COMPANIES))
    parser.add_argument("--output", default="data/financials/MU.json")
    parser.add_argument("--user-agent", default=os.environ.get("SEC_USER_AGENT", ""))
    parser.add_argument("--as-of", default=dt.date.today().isoformat(), help="Override report date for reproducible tests")
    args = parser.parse_args()
    try:
        facts = fetch_companyfacts(COMPANIES[args.ticker]["cik"], args.user_agent)
        payload = normalize_companyfacts(facts, args.ticker, args.as_of)
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {out}: {len(payload['annual'])} annual periods, {len(payload['quarterly'])} reported quarters")
        print(f"SEC filing data retrieved: {payload['company_name']} ({payload['ticker']})")
        return 0
    except (OSError, ValueError, RuntimeError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
