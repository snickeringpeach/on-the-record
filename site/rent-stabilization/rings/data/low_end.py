#!/usr/bin/env python3
"""low_end.py: every figure on the rings page that rests on the count of covered homes, at both ends of the range. Dec 23 2026.
High: the published method, which takes the City's owner-occupied tax code as the test. Low: every owner in ../owner_at_home.csv lives in the
building. Same methods as rings.py, tax_side.py, exemption_distribution.py and dark.py (run dark.py first). Writes data/low_end.json, and the
homes above each owner line at the low end into data/exemption_curve.json. Prints no names."""
import collections, csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
rd = lambda f: list(csv.DictReader(open(os.path.join(UP, f), encoding="utf-8-sig", errors="replace")))
num = lambda s: float(re.sub(r"[^0-9.]", "", s or "") or 0)
roll = {}
for r in rd("2025_Property_Tax_Roll_20260910.csv"): roll.setdefault(r["TAX_MAP"], r)
HOME = {r["TAX_MAP"] for r in rd("owner_at_home.csv")}; RG = json.load(open(os.path.join(UP, "owner_range.json"))); dark = json.load(open(os.path.join(HERE, "data", "dark.json")))
mv = [m for m in rd("merged_v2.csv") if m["CAMA_MATCH"] == "Y"]
u = lambda m: int(float(m["RENTAL_UNITS"] or 0))
levy = sum(num(r["TOTAL_TAXES"]) for r in roll.values())
def side(low):
    c = [m for m in mv if m["CLASS_V2"] == "covered" and u(m) and not (low and m["TAX_MAP"] in HOME)]
    n, av, tx = sum(map(u, c)), sum(num(roll[m["TAX_MAP"]]["TOTAL_ASSMT"]) for m in c), sum(num(roll[m["TAX_MAP"]]["TOTAL_TAXES"]) for m in c)
    onto = lambda d: (levy - tx) * (levy / (levy - tx * d) - 1)            # tax_side.py: what lands on everyone else at a fixed levy
    return dict(units=n, parcels=len(c), assessed=av, taxes=tx, levy_share=tx / levy, tax_per_unit=tx / n, off_1pct=tx * .01, onto_1pct=onto(.01), off_6_7=[tx * .06, tx * .07], onto_6_7=[onto(.06), onto(.07)])
out = dict(high=side(False), low=side(True))
assert out["high"]["units"] == RG["none"]["covered"] and out["low"]["units"] == RG["all"]["covered"]

# Ring 1's owner line: combined assessed holdings, exemption_distribution.py's way; the dollar lines stay where the page has them
def owner(r):
    co = (r["OWNER_COMPANY"] or "").strip().upper()
    return ("E", re.sub(r"[^A-Z0-9]", "", co)) if co else ("I", re.sub(r"[^A-Z0-9|]", "", ((r["OWNER_LAST_NAME"] or "") + "|" + (r["OWNER_FIRST_NAME"] or "")).upper()))
def holdings(low):
    val, un = collections.Counter(), collections.Counter()
    for m in rd("merged.csv"):
        h = low and m["TAX_MAP"] in HOME; r = roll[m["TAX_MAP"]]; o = owner(r)
        if not (m["CLASS"].startswith("exempt 13-78(n)") or h) or o[1] in ("", "|"): continue
        val[o] += num(r["TOTAL_ASSMT"]); un[o] += int(m["RENTAL_UNITS"] or 0) - h
    return [(val[o], un[o]) for o in val if un[o] > 0]
P = os.path.join(HERE, "data", "exemption_curve.json"); C = json.load(open(P)); hi, lo = holdings(False), holdings(True)
for c in C["curve"]:
    assert sum(n for v, n in hi if v > c["threshold"]) == c["units"], c
    c["units_low"] = sum(n for v, n in lo if v > c["threshold"]); c["owners_low"] = sum(v > c["threshold"] for v, n in lo)
json.dump(C, open(P, "w"))
p90 = next(c for c in C["curve"] if c["p"] == 90); FEE = (130, 344)
for k, add, city in (("high", p90["units"], dark["city"]), ("low", p90["units_low"], dark["city"]["low"])):
    d = out[k]; d["ring1_added"] = add; d["ring1_units"] = d["units"] + add; d["ring1_cost"] = [d["ring1_units"] * f for f in FEE]
    d["movers_per_year"] = city["movers_per_year"]; rate = dark["anchor"]["annual_rate"]; d["dark_3yr"] = d["units"] * (1 - (1 - rate) ** 3)
    d["placeholder_tax_share"] = d["tax_per_unit"] / (12 * 1429)
out["wards"] = {w: [v["covered"], v["exempt"], v["low"]["covered"], v["low"]["exempt"]] for w, v in dark["wards"].items()}
json.dump(out, open(os.path.join(HERE, "data", "low_end.json"), "w"), indent=1)
for k in ("high", "low"): print(k, json.dumps(out[k]))
for w, v in out["wards"].items(): print(f"ward {w:>2}: covered {v[2]:,} to {v[0]:,}; exempt share {v[1]/(v[0]+v[1]):.0%} to {v[3]/(v[2]+v[3]):.0%}")
