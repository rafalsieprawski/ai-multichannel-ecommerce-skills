"""
Unit tests for the deterministic tools. Run from the repository root:

    python -m unittest discover -s tests -v

Standard library only. The schema test runs only if the optional `jsonschema` package is installed.
"""
import copy
import json
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import bundle_prices  # noqa: E402
import label_check  # noqa: E402
import validate_offer  # noqa: E402

EXAMPLE_OFFER = ROOT / "examples" / "offer_x1.example.json"
SCHEMA = ROOT / "schemas" / "offer.schema.json"


def load_offer():
    return validate_offer.strip_private(json.loads(EXAMPLE_OFFER.read_text(encoding="utf-8")))


class ValidateOfferTests(unittest.TestCase):
    def test_example_offer_is_valid(self):
        errs, _ = validate_offer.validate(load_offer())
        self.assertEqual(errs, [])

    def test_helper_fields_are_stripped(self):
        raw = json.loads(EXAMPLE_OFFER.read_text(encoding="utf-8"))
        self.assertIn("_notes", raw)
        self.assertNotIn("_notes", validate_offer.strip_private(raw))
        self.assertNotIn("_name", json.dumps(validate_offer.strip_private(raw)))

    def test_title_over_75_chars_fails(self):
        offer = load_offer()
        offer["name"] = "X" * 76
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("limit 75" in e for e in errs))

    def test_disallowed_html_tag_fails(self):
        offer = load_offer()
        offer["description"]["sections"][0]["items"][0]["content"] += "<table><tr><td>x</td></tr></table>"
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("table" in e and "td" in e for e in errs))

    def test_placeholder_blocks_upload(self):
        offer = load_offer()
        offer["productSet"][0]["product"]["parameters"][0]["values"] = ["[TO_BE_COMPLETED]"]
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("placeholder" in e for e in errs))

    def test_polish_placeholder_blocks_upload(self):
        offer = load_offer()
        offer["description"]["sections"][0]["items"][0]["content"] = "<p>[DO UZUPEŁNIENIA]</p>"
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("DO UZUPEŁNIENIA" in e for e in errs))

    def test_active_status_is_rejected(self):
        offer = load_offer()
        offer["publication"] = {"status": "ACTIVE"}
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("INACTIVE" in e for e in errs))

    def test_missing_gpsr_producer_fails(self):
        offer = load_offer()
        del offer["productSet"][0]["responsibleProducer"]
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("GPSR" in e for e in errs))

    def test_missing_sku_is_only_a_warning(self):
        offer = load_offer()
        del offer["external"]
        errs, warns = validate_offer.validate(offer)
        self.assertEqual(errs, [])
        self.assertTrue(any("SKU" in w for w in warns))

    def test_section_with_three_items_fails(self):
        offer = load_offer()
        item = copy.deepcopy(offer["description"]["sections"][0]["items"][0])
        offer["description"]["sections"][0]["items"] = [item, item, item]
        errs, _ = validate_offer.validate(offer)
        self.assertTrue(any("1 or 2 items" in e for e in errs))

    @unittest.skipUnless(__import__("importlib").util.find_spec("jsonschema"), "jsonschema not installed")
    def test_example_matches_json_schema(self):
        self.assertEqual(validate_offer.schema_errors(load_offer(), SCHEMA), [])


class LabelCheckTests(unittest.TestCase):
    def check(self, name, amount, unit, declared=None):
        n = {"name": name, "amount": amount, "unit": unit}
        if declared is not None:
            n["declared_nrv"] = declared
        return label_check.check_nutrient(n)

    def test_consistent_vitamin_d3(self):
        r = self.check("Vitamin D3 (cholecalciferol)", 50, "µg", 1000)
        self.assertEqual(r["computed_nrv"], 1000.0)
        self.assertTrue(r["claim_allowed"])
        self.assertEqual(r["findings"], [])

    def test_k2_alias_maps_to_vitamin_k(self):
        r = self.check("Vitamin K2 (menaquinone-7)", 100, "µg", 133)
        self.assertEqual(r["reference"], "vitamin k")
        self.assertEqual(r["findings"], [])

    def test_zinc_below_15_percent_gets_no_claim(self):
        r = self.check("Zinc", 1, "mg", 10)
        self.assertFalse(r["claim_allowed"])
        self.assertTrue(any("do not attach" in f for f in r["findings"]))

    def test_wrong_declared_nrv_is_flagged(self):
        r = self.check("Zinc", 10, "mg", 50)
        self.assertEqual(r["computed_nrv"], 100.0)
        self.assertTrue(any("declared 50" in f for f in r["findings"]))

    def test_unit_mix_up_is_detected(self):
        # 55 "mg" of selenium declared as 100% NRV: the label most likely means 55 µg
        r = self.check("Selenium", 55, "mg", 100)
        self.assertTrue(any("unit mix-up" in f for f in r["findings"]))

    def test_missing_declared_nrv_is_reported(self):
        r = self.check("Vitamin B12", 2.5, "µg")
        self.assertTrue(any("missing" in f for f in r["findings"]))

    def test_botanical_is_not_checked_against_nrv(self):
        r = self.check("Rose hip extract", 100, "mg")
        self.assertIsNone(r["reference"])
        self.assertIsNone(r["claim_allowed"])

    def test_tolerance_of_one_percentage_point(self):
        r = self.check("Vitamin C", 80.5, "mg", 100)  # computed 100.6% -> within tolerance
        self.assertFalse(any("declared" in f for f in r["findings"]))


class BundlePriceTests(unittest.TestCase):
    def test_default_factors(self):
        _, x2, x2_item, x3, x3_item = bundle_prices.bundle_prices("49.99")
        self.assertEqual((x2, x2_item, x3, x3_item),
                         (Decimal("94.98"), Decimal("47.49"), Decimal("137.47"), Decimal("45.82")))

    def test_custom_factors(self):
        _, x2, x2_item, x3, x3_item = bundle_prices.bundle_prices("49.99", "1.8", "2.6")
        self.assertEqual((x2, x2_item, x3, x3_item),
                         (Decimal("89.98"), Decimal("44.99"), Decimal("129.97"), Decimal("43.32")))

    def test_comma_decimal_input(self):
        self.assertEqual(bundle_prices.bundle_prices("49,99")[2], Decimal("47.49"))

    def test_round_half_up_not_bankers_rounding(self):
        # 10.05 * 1.8 / 2 = 9.045 -> 9.05 with ROUND_HALF_UP (bankers rounding would give 9.04)
        self.assertEqual(bundle_prices.bundle_prices("10.05", "1.8", "2.6")[2], Decimal("9.05"))


if __name__ == "__main__":
    unittest.main()
