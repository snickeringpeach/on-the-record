#!/usr/bin/env python3
"""exemption_distribution.py: owner-occupiers whose rentals the text would exempt, by combined assessed value. Writes rings/data/exemption_curve.json.

Reads whole_count.csv and the 2025 roll. For every owner who holds a parcel exempt under 13-78(n), adds up the assessed value of those parcels
(their own home or building, and an exempt second property) and the exempt rental homes in them. Landlords are owners with at least one. The
dollar lines are percentiles of the landlords on the record. The bottom of the range adds the owners whose tax bill goes to the building,
held to the same dollar lines. A second property taxed as commercial counts at its whole value, since Ring 1's line is drawn on what the
owner holds, shops included. Dec 24 2026: moved to the whole count. Prints no names.
"""
import collections, csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); RES_OWN = "owner's own home"
num = lambda s: float(re.sub(r"[^0-9.]", "", s or "") or 0)
def owner(r):
    co = (r["OWNER_COMPANY"] or "").strip().upper()
    return ("E", re.sub(r"[^A-Z0-9]", "", co)) if co else ("I", re.sub(r"[^A-Z0-9|]", "", ((r["OWNER_LAST_NAME"] or "") + "|" + (r["OWNER_FIRST_NAME"] or "")).upper()))
roll = {}
for r in csv.DictReader(open(os.path.join(HERE, "2025_Property_Tax_Roll_20260910.csv"), encoding="utf-8-sig", errors="replace")): roll.setdefault(r["TAX_MAP"], r)
rows = list(csv.DictReader(open(os.path.join(HERE, "whole_count.csv"))))
def holdings(end):
    val, un = collections.Counter(), collections.Counter()
    for m in rows:
        k = m[end + "_CLASS"]
        if not (k == RES_OWN or k.startswith("exempt 13-78(n)")): continue
        r = roll[m["TAX_MAP"]]; o = owner(r)
        if o[1] in ("", "|"): continue           # no owner name: cannot be added up
        val[o] += num(r["TOTAL_ASSMT"]); un[o] += int(m[end + "_HOMES"])
    return [(val[o], un[o]) for o in val if un[o] > 0]
def main():
    hi, lo = holdings("TOP"), holdings("BOTTOM"); vs = sorted(v for v, _ in hi); n = len(vs); curve = []
    for p in range(50, 100):
        t = vs[min(n - 1, p * n // 100)]
        a, b = [u for v, u in hi if v > t], [u for v, u in lo if v > t]
        curve.append(dict(p=p, threshold=t, owners=len(a), units=sum(a), units_low=sum(b), owners_low=len(b)))
    out = dict(owners=n, exempt_units_held=sum(u for _, u in hi), curve=curve)
    json.dump(out, open(os.path.join(HERE, "rings", "data", "exemption_curve.json"), "w"))
    print(f"owners on the record with exempt rentals: {n:,}; exempt rental homes: {out['exempt_units_held']:,}; median combined value ${vs[n // 2]:,.0f}")
    for c in curve:
        if c["p"] in (75, 90, 95, 99): print(c)
if __name__ == "__main__": main()
