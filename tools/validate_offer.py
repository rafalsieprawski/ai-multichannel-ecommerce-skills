#!/usr/bin/env python3
"""
validate_offer.py - offline pre-flight check for a marketplace offer draft (Allegro product-offer format).

This is the validation step the listing assistant runs before anything is sent to the API.
It never sends anything: it only reads a JSON file, applies the same rules the upload
script enforces, and reports errors (blocking) and warnings (non-blocking).

Rules enforced:
  * title present and <= 75 characters
  * description present; each section has 1-2 items
  * description HTML uses only allowed tags: h1, h2, p, ul, ol, li, b
  * no unresolved placeholders anywhere in the offer - text, parameters or any other field
    ([TO_BE_COMPLETED], or [DO UZUPEŁNIENIA] used by the Polish working version)
  * product definition (new product: name, category, images) or an existing product id
  * responsible producer (GPSR) present; safety information recommended
  * offer images, price and SKU (external.id) present
  * publication status: the upload script always forces INACTIVE; a file asking for
    anything else is reported, because it signals a mistake upstream

Helper fields starting with "_" (e.g. "_notes") are stripped before validation,
exactly as the upload script strips them before sending.

Usage:
  python tools/validate_offer.py examples/offer_x1.example.json [more.json ...]
  python tools/validate_offer.py --schema schemas/offer.schema.json examples/offer_x1.example.json

--schema additionally checks the structure against a JSON Schema if the optional
`jsonschema` package is installed. Without it, only the rules above run.

Exit code: 0 = all files valid, 1 = at least one file has errors.
Python 3.9+, standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TITLE_LIMIT = 75
ALLOWED_TAGS = {"h1", "h2", "p", "ul", "ol", "li", "b"}
PLACEHOLDERS = ("[TO_BE_COMPLETED]", "[DO UZUPEŁNIENIA]")  # English and Polish working versions
TAG_RE = re.compile(r"</?\s*([a-zA-Z0-9]+)")


def strip_private(x):
    """Remove helper keys starting with '_' at any depth."""
    if isinstance(x, dict):
        return {k: strip_private(v) for k, v in x.items() if not k.startswith("_")}
    if isinstance(x, list):
        return [strip_private(v) for v in x]
    return x


def validate(offer):
    """Return (errors, warnings) for an offer dict (already stripped of '_' keys)."""
    errs, warns = [], []

    name = offer.get("name", "")
    if not name:
        errs.append("Missing title (name).")
    elif len(name) > TITLE_LIMIT:
        errs.append(f"Title has {len(name)} characters (limit {TITLE_LIMIT}).")

    dumped = json.dumps(offer, ensure_ascii=False)
    for placeholder in PLACEHOLDERS:
        if placeholder in dumped:
            errs.append(f"Unresolved placeholder {placeholder} - ask the user, never guess.")

    status = (offer.get("publication") or {}).get("status")
    if status and status != "INACTIVE":
        errs.append(f"publication.status is '{status}'. Drafts must be INACTIVE; publishing is done by a human.")

    sections = (offer.get("description") or {}).get("sections") or []
    if not sections:
        errs.append("Missing description.")
    for i, section in enumerate(sections, 1):
        items = section.get("items", [])
        if not 1 <= len(items) <= 2:
            errs.append(f"Section {i}: must have 1 or 2 items, has {len(items)}.")
        for item in items:
            if item.get("type") == "TEXT":
                tags = {t.lower() for t in TAG_RE.findall(item.get("content", ""))}
                bad = tags - ALLOWED_TAGS
                if bad:
                    errs.append(f"Section {i}: HTML tags not allowed: {', '.join(sorted(bad))}.")
            elif item.get("type") == "IMAGE":
                if not item.get("url"):
                    errs.append(f"Section {i}: image without URL (upload images first).")
            else:
                errs.append(f"Section {i}: unknown item type '{item.get('type')}'.")

    product_set = offer.get("productSet") or []
    if not product_set:
        errs.append("Missing productSet (product definition).")
    for p in product_set:
        product = p.get("product", {})
        if not product.get("id"):
            if not product.get("name"):
                errs.append("New product without a name.")
            if not (product.get("category") or {}).get("id"):
                errs.append("New product without a category.")
            if not product.get("images"):
                errs.append("New product without images.")
        if not p.get("responsibleProducer"):
            errs.append("Missing responsible producer (GPSR).")
        if not p.get("safetyInformation"):
            warns.append("Missing safety information (GPSR) - may be required before publishing.")

    if not offer.get("images"):
        errs.append("Missing offer images.")
    price = ((offer.get("sellingMode") or {}).get("price") or {}).get("amount")
    if not price:
        errs.append("Missing price.")
    if not (offer.get("external") or {}).get("id"):
        warns.append("Missing SKU (external.id) - the offer will be hard to match in the ERP.")

    return errs, warns


def schema_errors(offer, schema_path):
    try:
        import jsonschema  # optional dependency
    except ImportError:
        return None
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    return [f"Schema: {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
            for e in sorted(validator.iter_errors(offer), key=lambda e: list(e.path))]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline validation of marketplace offer drafts.")
    ap.add_argument("files", nargs="+", help="offer JSON files")
    ap.add_argument("--schema", help="optional JSON Schema file (needs the jsonschema package)")
    args = ap.parse_args(argv)

    failed = False
    for f in args.files:
        offer = strip_private(json.loads(Path(f).read_text(encoding="utf-8")))
        errs, warns = validate(offer)
        if args.schema:
            s_errs = schema_errors(offer, args.schema)
            if s_errs is None:
                warns.append("jsonschema not installed - structural schema check skipped.")
            else:
                errs.extend(s_errs)
        title = offer.get("name", "")
        print(f"{f}\n  title ({len(title)}/{TITLE_LIMIT}): {title}")
        for w in warns:
            print(f"  WARNING: {w}")
        for e in errs:
            print(f"  ERROR: {e}")
        print("  RESULT:", "FAIL" if errs else "OK (nothing sent - validation only)")
        failed |= bool(errs)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
