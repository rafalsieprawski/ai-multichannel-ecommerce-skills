#!/usr/bin/env python3
"""
bundle_prices.py - per-item prices for 2-packs and 3-packs, used when a multipack offer is turned
into a bundle in the ERP (each item in the bundle carries its own price).

Money is calculated with Decimal and ROUND_HALF_UP, never with floats, so the assistant does not
do the arithmetic itself. A 1-cent difference between the bundle total in the ERP and the
marketplace price is expected and accepted.

The factors are business settings, not constants. The defaults are illustrative values, not the
real price policy of any shop:
  x2 total = price * 1.90  (second item 10% off)
  x3 total = price * 2.75  (second item 10% off, third item 15% off)

Usage:
  python tools/bundle_prices.py 49.99 39.99
  python tools/bundle_prices.py 49.99 --x2-factor 1.8 --x3-factor 2.6
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def bundle_prices(price, x2_factor="1.9", x3_factor="2.75"):
    """Return (price, x2_total, x2_per_item, x3_total, x3_per_item) as Decimals."""
    p = Decimal(str(price).replace(",", "."))
    f2, f3 = Decimal(x2_factor), Decimal(x3_factor)
    return (
        p,
        (p * f2).quantize(CENT, ROUND_HALF_UP),
        (p * f2 / 2).quantize(CENT, ROUND_HALF_UP),
        (p * f3).quantize(CENT, ROUND_HALF_UP),
        (p * f3 / 3).quantize(CENT, ROUND_HALF_UP),
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description="Per-item prices for x2/x3 bundles.")
    ap.add_argument("prices", nargs="+", help="single-item gross price, e.g. 49.99 or 49,99")
    ap.add_argument("--x2-factor", default="1.9")
    ap.add_argument("--x3-factor", default="2.75")
    a = ap.parse_args(argv)
    print("price;x2_total;x2_per_item;x3_total;x3_per_item")
    for price in a.prices:
        print(";".join(str(v) for v in bundle_prices(price, a.x2_factor, a.x3_factor)))


if __name__ == "__main__":
    main()
