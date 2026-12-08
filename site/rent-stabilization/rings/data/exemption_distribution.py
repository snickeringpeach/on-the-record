#!/usr/bin/env python3
"""Distribution of exempt owner-occupied holdings by combined assessed value.

Reads merged.csv (from coverage.py) and the 2025 roll. For every owner who
holds a 13-78(n) parcel, sums TOTAL_ASSMT across their 13-78(n) parcels
(own building + exempt second property). Landlords = owners with >=1 exempt
rental unit. Prints percentiles and how many exempt rental units sit above
each line.
"""
import csv, collections, os, re
HERE = os.path.dirname(os.path.abspath(__file__))

def owner(r):
    co = (r["OWNER_COMPANY"] or "").strip().upper()
    if co:
        return ("ENTITY", re.sub(r"[^A-Z0-9]", "", co))
    nm = ((r["OWNER_LAST_NAME"] or "") + "|" + (r["OWNER_FIRST_NAME"] or "")).upper()
    return ("INDIV", re.sub(r"[^A-Z0-9|]", "", nm))

roll = {}
for r in csv.DictReader(open(os.path.join(HERE, "2025_Property_Tax_Roll_20260910.csv"))):
    roll.setdefault(r["TAX_MAP"], r)

val = collections.Counter(); units = collections.Counter(); parcels = collections.Counter()
for m in csv.DictReader(open(os.path.join(HERE, "merged.csv"))):
    if not m["CLASS"].startswith("exempt 13-78(n)"):
        continue
    r = roll[m["TAX_MAP"]]
    o = owner(r)
    if o[1] in ("", "|"):          # blank owner name: can't aggregate
        continue
    v = float(re.sub(r"[^0-9.]", "", r["TOTAL_ASSMT"] or "") or 0)
    val[o] += v; units[o] += int(m["RENTAL_UNITS"] or 0); parcels[o] += 1

land = [o for o in val if units[o] > 0]
vs = sorted(val[o] for o in land)
n = len(vs); tot_u = sum(units[o] for o in land)
def pct(p): return vs[min(n - 1, int(p * n))]
print(f"owners holding exempt 13-78(n) rentals: {n:,}   exempt rental units: {tot_u:,}")
print(f"median combined assessed value: ${pct(.5):,.0f}\n")
print(f"{'line':<10}{'threshold':>14}{'owners above':>14}{'units above':>13}{'share of units':>16}")
for p in (.75, .9, .95, .975, .99):
    t = pct(p)
    above = [o for o in land if val[o] > t]
    ua = sum(units[o] for o in above)
    print(f"p{p*100:<9g}{'$'+format(t,',.0f'):>14}{len(above):>14,}{ua:>13,}{ua/tot_u:>16.1%}")
print()
for t in (1e6, 1.5e6, 2e6, 3e6, 5e6):
    above = [o for o in land if val[o] >= t]
    print(f">= ${t/1e6:g}M combined: {len(above):>5,} owners, {sum(units[o] for o in above):>5,} exempt units")
print("\ntop 10 combined:")
for o in sorted(land, key=lambda o: -val[o])[:10]:
    print(f"  ${val[o]:>12,.0f}  {parcels[o]} parcel(s)  {units[o]} rental unit(s)")
