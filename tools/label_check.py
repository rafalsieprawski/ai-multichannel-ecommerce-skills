#!/usr/bin/env python3
"""
label_check.py - deterministic consistency check of vitamin/mineral data read from a supplement label.

The listing assistant copies label data 1:1 and never "fixes" it. Instead it reports possible
label errors to a human. This script is the deterministic version of that check, so the
arithmetic is not left to the language model:

  * recompute % NRV from the amount and the EU reference intake (Reg. 1169/2011, Annex XIII)
  * flag a declared % NRV that differs from the computed value by more than 1 percentage point
  * flag a missing % NRV for a vitamin or mineral
  * decide whether an authorised health claim may be attached (>= 15% NRV per daily portion,
    the "source of" threshold used for food supplements)

Input JSON (amounts per maximum daily portion, as printed on the label):
  {
    "product": "Example Vitamin D3 + K2",
    "nutrients": [
      {"name": "Vitamin D3 (cholecalciferol)", "amount": 50, "unit": "µg", "declared_nrv": 1000},
      {"name": "Zinc", "amount": 1, "unit": "mg", "declared_nrv": 10}
    ]
  }

Usage:
  python tools/label_check.py examples/label_d3_k2.example.json
Exit code: 0 = no findings, 2 = findings to show the user (the label text itself is never changed).
Python 3.9+, standard library only. Not legal advice.
"""
import json
import sys
from pathlib import Path

# EU reference intakes for adults, Reg. (EU) 1169/2011, Annex XIII part A.1 - value, unit
NRV = {
    "vitamin a": (800, "µg"), "vitamin d": (5, "µg"), "vitamin e": (12, "mg"), "vitamin k": (75, "µg"),
    "vitamin c": (80, "mg"), "thiamin": (1.1, "mg"), "riboflavin": (1.4, "mg"), "niacin": (16, "mg"),
    "vitamin b6": (1.4, "mg"), "folic acid": (200, "µg"), "vitamin b12": (2.5, "µg"), "biotin": (50, "µg"),
    "pantothenic acid": (6, "mg"), "potassium": (2000, "mg"), "chloride": (800, "mg"), "calcium": (800, "mg"),
    "phosphorus": (700, "mg"), "magnesium": (375, "mg"), "iron": (14, "mg"), "zinc": (10, "mg"),
    "copper": (1, "mg"), "manganese": (2, "mg"), "fluoride": (3.5, "mg"), "selenium": (55, "µg"),
    "chromium": (40, "µg"), "molybdenum": (50, "µg"), "iodine": (150, "µg"),
}

# Common label spellings mapped to the reference names above (first match wins).
ALIASES = [
    ("vitamin d", "vitamin d"), ("cholecalciferol", "vitamin d"),
    ("vitamin k", "vitamin k"), ("menaquinone", "vitamin k"), ("phylloquinone", "vitamin k"),
    ("vitamin b12", "vitamin b12"), ("cobalamin", "vitamin b12"),
    ("vitamin b6", "vitamin b6"), ("pyridoxine", "vitamin b6"), ("pyridoxal", "vitamin b6"),
    ("vitamin b1", "thiamin"), ("thiamin", "thiamin"), ("vitamin b2", "riboflavin"), ("riboflavin", "riboflavin"),
    ("vitamin b3", "niacin"), ("niacin", "niacin"), ("vitamin b5", "pantothenic acid"),
    ("pantothen", "pantothenic acid"), ("vitamin b7", "biotin"), ("biotin", "biotin"),
    ("folate", "folic acid"), ("folic", "folic acid"), ("methylfolate", "folic acid"),
    ("vitamin a", "vitamin a"), ("retinol", "vitamin a"), ("vitamin c", "vitamin c"), ("ascorbic", "vitamin c"),
    ("vitamin e", "vitamin e"), ("tocopherol", "vitamin e"),
]
for key in NRV:
    ALIASES.append((key, key))

UNIT_TO_UG = {"µg": 1, "ug": 1, "mcg": 1, "mg": 1000, "g": 1_000_000}
TOLERANCE_PP = 1.0      # allowed difference between declared and computed % NRV, in percentage points
CLAIM_THRESHOLD = 15.0  # % NRV per daily portion needed before an authorised claim is attached


def reference_name(label_name):
    low = label_name.lower()
    for alias, ref in ALIASES:
        if alias in low:
            return ref
    return None


def to_ug(amount, unit):
    factor = UNIT_TO_UG.get(unit.strip().lower().replace("μ", "µ"))
    if factor is None:
        raise ValueError(f"Unknown unit '{unit}'")
    return amount * factor


def check_nutrient(n):
    """Return a result dict for one nutrient; 'findings' lists anything to show the user."""
    ref = reference_name(n["name"])
    result = {"name": n["name"], "reference": ref, "computed_nrv": None,
              "declared_nrv": n.get("declared_nrv"), "claim_allowed": None, "findings": []}
    if ref is None:
        result["findings"].append("not a vitamin/mineral with an EU NRV - no % NRV check, no authorised vitamin/mineral claim")
        return result
    ref_value, ref_unit = NRV[ref]
    computed = round(to_ug(n["amount"], n["unit"]) / to_ug(ref_value, ref_unit) * 100, 1)
    result["computed_nrv"] = computed
    result["claim_allowed"] = computed >= CLAIM_THRESHOLD
    declared = n.get("declared_nrv")
    if declared is None:
        result["findings"].append(f"% NRV missing on label (computed {computed}%) - report, do not add it to the description")
    elif abs(declared - computed) > TOLERANCE_PP:
        hint = ""
        for wrong_unit in ("mg", "µg"):
            if wrong_unit != n["unit"]:
                alt = round(to_ug(n["amount"], wrong_unit) / to_ug(ref_value, ref_unit) * 100, 1)
                if abs(declared - alt) <= TOLERANCE_PP:
                    hint = f"; declared value matches {wrong_unit} - possible unit mix-up"
        result["findings"].append(f"declared {declared}% vs computed {computed}%{hint}")
    if not result["claim_allowed"]:
        result["findings"].append(f"{computed}% NRV < {CLAIM_THRESHOLD:g}% - do not attach an authorised claim to this nutrient")
    return result


def check_label(data):
    return [check_nutrient(n) for n in data.get("nutrients", [])]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 1
    data = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    results = check_label(data)
    print(f"Label check: {data.get('product', argv[0])}")
    any_findings = False
    for r in results:
        claim = {True: "claim OK", False: "no claim", None: "n/a"}[r["claim_allowed"]]
        if r["claim_allowed"] and any(f.startswith("declared") for f in r["findings"]):
            claim = "claim unverified - resolve the label value first"
        comp = "-" if r["computed_nrv"] is None else f"{r['computed_nrv']}%"
        decl = "-" if r["declared_nrv"] is None else f"{r['declared_nrv']}%"
        print(f"  {r['name']}: declared {decl}, computed {comp}, {claim}")
        for f in r["findings"]:
            print(f"    -> {f}")
            any_findings = True
    if not any_findings:
        print("  Label data is consistent.")
    return 2 if any_findings else 0


if __name__ == "__main__":
    sys.exit(main())
