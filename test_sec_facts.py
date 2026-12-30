import importlib.util
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "fetch_sec_facts.py"
spec = importlib.util.spec_from_file_location("sec_facts", MODULE)
sec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sec)


def fact(tag, values, unit="USD"):
    return {tag: {"label": tag, "units": {unit: values}}}


class CompanyFactsNormalizationTests(unittest.TestCase):
    def setUp(self):
        self.facts = {
            "entityName": "MICRON TECHNOLOGY INC",
            "facts": {"us-gaap": {
                **fact("RevenueFromContractWithCustomerExcludingAssessedTax", [
                    {"start":"2025-08-29","end":"2026-08-27","val":40000000000,"filed":"2026-10-09","form":"10-K","fy":2026,"fp":"FY","accn":"0000723125-26-000001"},
                    {"start":"2026-08-28","end":"2026-11-26","val":12000000000,"filed":"2026-12-18","form":"10-Q","fy":2027,"fp":"Q1","accn":"0000723125-26-000002"},
                ]),
                **fact("GrossProfit", [
                    {"start":"2025-08-29","end":"2026-08-27","val":18000000000,"filed":"2026-10-09","form":"10-K"},
                    {"start":"2026-08-28","end":"2026-11-26","val":7000000000,"filed":"2026-12-18","form":"10-Q"},
                ]),
                **fact("OperatingIncomeLoss", [
                    {"start":"2025-08-29","end":"2026-08-27","val":9000000000,"filed":"2026-10-09","form":"10-K"},
                    {"start":"2026-08-28","end":"2026-11-26","val":3500000000,"filed":"2026-12-18","form":"10-Q"},
                ]),
                **fact("NetIncomeLoss", [
                    {"start":"2025-08-29","end":"2026-08-27","val":7000000000,"filed":"2026-10-09","form":"10-K"},
                    {"start":"2026-08-28","end":"2026-11-26","val":3000000000,"filed":"2026-12-18","form":"10-Q"},
                ]),
                **fact("NetCashProvidedByUsedInOperatingActivities", [
                    {"start":"2025-08-29","end":"2026-08-27","val":15000000000,"filed":"2026-10-09","form":"10-K"},
                    {"start":"2026-08-28","end":"2026-11-26","val":6000000000,"filed":"2026-12-18","form":"10-Q"},
                ]),
                **fact("PaymentsToAcquirePropertyPlantAndEquipment", [
                    {"start":"2025-08-29","end":"2026-08-27","val":12000000000,"filed":"2026-10-09","form":"10-K"},
                    {"start":"2026-08-28","end":"2026-11-26","val":4000000000,"filed":"2026-12-18","form":"10-Q"},
                ]),
                **fact("Assets", [{"end":"2026-11-26","val":100000000000,"filed":"2026-12-18","form":"10-Q"}]),
                **fact("Liabilities", [{"end":"2026-11-26","val":45000000000,"filed":"2026-12-18","form":"10-Q"}]),
                **fact("StockholdersEquity", [{"end":"2026-11-26","val":55000000000,"filed":"2026-12-18","form":"10-Q"}]),
                **fact("CashAndCashEquivalentsAtCarryingValue", [{"end":"2026-11-26","val":12000000000,"filed":"2026-12-18","form":"10-Q"}]),
                **fact("LongTermDebtCurrent", [{"end":"2026-11-26","val":2000000000,"filed":"2026-12-18","form":"10-Q"}]),
                **fact("LongTermDebtNoncurrent", [{"end":"2026-11-26","val":8000000000,"filed":"2026-12-18","form":"10-Q"}]),
            }}
        }

    def test_annual_revenue_and_fcf(self):
        result = sec.normalize_companyfacts(self.facts, "MU", "2026-12-30")
        self.assertEqual(len(result["annual"]), 1)
        self.assertEqual(result["annual"][0]["revenue"], 40000000000)
        self.assertEqual(result["annual"][0]["free_cash_flow"], 3000000000)

    def test_quarter_revenue_and_margin(self):
        result = sec.normalize_companyfacts(self.facts, "MU", "2026-12-30")
        q = result["quarterly"][0]
        self.assertEqual(q["revenue"], 12000000000)
        self.assertAlmostEqual(q["gross_margin_pct"], 7000000000 / 12000000000 * 100)
        self.assertEqual(q["free_cash_flow"], 2000000000)

    def test_balance_sheet_and_net_debt(self):
        result = sec.normalize_companyfacts(self.facts, "MU", "2026-12-30")
        bs = result["latest_balance_sheet"]
        self.assertEqual(bs["assets"], 100000000000)
        self.assertEqual(bs["liabilities"] + bs["equity"], bs["assets"])
        self.assertEqual(bs["net_debt"], -2000000000)

    def test_missing_values_remain_null(self):
        result = sec.normalize_companyfacts(self.facts, "MU", "2026-12-30")
        self.assertIsNone(result["annual"][0]["cost_of_revenue"])
        self.assertAlmostEqual(result["annual"][0]["fcf_margin_pct"], 7.5)

    def test_rejects_unsupported_ticker(self):
        with self.assertRaises(ValueError):
            sec.normalize_companyfacts(self.facts, "XYZ", "2026-12-30")

    def test_ignores_future_filed_fact(self):
        self.facts["facts"]["us-gaap"]["RevenueFromContractWithCustomerExcludingAssessedTax"]["units"]["USD"].append(
            {"start":"2026-08-28","end":"2026-11-26","val":999,"filed":"2027-01-01","form":"10-Q"})
        result = sec.normalize_companyfacts(self.facts, "MU", "2026-12-30")
        self.assertEqual(result["quarterly"][0]["revenue"], 12000000000)


if __name__ == "__main__":
    unittest.main()
