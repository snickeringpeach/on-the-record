#!/usr/bin/env python3
"""tax_side.py — the valuation-and-tax end of the rings: how much of Providence's levy sits on parcels with covered units,
and what a given drop in their assessed value would shift onto everyone else at a fixed levy. Inputs: ../merged_v2.csv,
../2025_Property_Tax_Roll_20260910.csv. Sensitivity only; the size of the value effect is not estimated here."""
import csv, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
roll = {}
for r in csv.DictReader(open(os.path.join(UP, "2025_Property_Tax_Roll_20260910.csv"))):
    roll.setdefault(r["TAX_MAP"], r)
num = lambda s: float((s or "0").replace(",", "").replace("$", "") or 0)
tot_av = sum(num(r["TOTAL_ASSMT"]) for r in roll.values()); tot_tax = sum(num(r["TOTAL_TAXES"]) for r in roll.values())
cls = collections.defaultdict(lambda: [0, 0.0, 0.0, 0])
for m in csv.DictReader(open(os.path.join(UP, "merged_v2.csv"))):
    r = roll.get(m["TAX_MAP"]);  u = int(float(m["RENTAL_UNITS"] or 0))
    if not r or u == 0 or m["CLASS_V2"].startswith("unknown"): continue
    k = "covered" if m["CLASS_V2"] == "covered" else "exempt"
    c = cls[k]; c[0] += 1; c[1] += num(r["TOTAL_ASSMT"]); c[2] += num(r["TOTAL_TAXES"]); c[3] += u
print(f"citywide roll: assessed ${tot_av/1e9:,.2f}B, taxes ${tot_tax/1e6:,.1f}M")
for k, (n, av, tx, u) in cls.items():
    print(f"{k:8} parcels {n:,}  units {u:,}  assessed ${av/1e9:,.2f}B  taxes ${tx/1e6:,.1f}M ({tx/tot_tax:.1%} of the levy)  tax per unit ${tx/u:,.0f}")
cov_tax = cls["covered"][2]
# At a fixed levy the rate rises to make up what comes off covered parcels' bills, and covered parcels pay their share of
# the rise. If every class's rate rises alike: others pay (L - T) * g, where 1 + g = L / (L - d*T).
for pct in (1, 5, 6, 7, 10, 20):
    d = pct / 100; off = cov_tax * d; others = (tot_tax - cov_tax) * (tot_tax / (tot_tax - off) - 1)
    print(f"  a {pct}% drop in covered parcels' assessed value takes ~${off/1e6:,.2f}M off their bills at today's rates; "
          f"at a fixed levy, every rate rising alike, ~${others/1e6:,.2f}M of it lands on other taxpayers")
