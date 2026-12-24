#!/usr/bin/env python3
"""low_end.py: every figure on the rings page that rests on the count of covered homes, at both ends of the range, into data/low_end.json.
Run ../whole_count.py, ../exemption_distribution.py and dark.py first. Dec 24 2026: moved to the whole count.
  high  no owner whose tax bill goes to a small building lives there, and the 811 homes the records do not settle are covered
  low   every one of those owners lives there, and the 811 are not covered
Subsidized homes are exempt: they are in the citywide shares only, never in a covered figure. Homes above shops and in buildings under tax
agreements are in the counts, the registry costs and the moves; their value and taxes are kept apart (tax_side.py)."""
import csv, json, os
import tax_side
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); D = lambda f: json.load(open(os.path.join(HERE, "data", f)))
T = json.load(open(os.path.join(UP, "whole_count.json"))); dark, curve = D("dark.json"), D("exemption_curve.json"); FEE = (130, 344)
roll, rows = tax_side.load(); p90 = next(c for c in curve["curve"] if c["p"] == 90); rate = dark["anchor"]["annual_rate"]; out = {}
for k, end, add, city in (("high", "TOP", p90["units"], dark["city"]), ("low", "BOTTOM", p90["units_low"], dark["city"]["low"])):
    homes, other = tax_side.side(roll, rows, end); t = T[end.lower()]; n = t["covered"]
    assert homes["units"] + other["units"] == n == city["covered"], (k, homes["units"], other["units"], n, city["covered"])
    out[k] = dict(units=n, parcels=homes["parcels"] + other["parcels"], rental_homes=t["rental_homes"], share=t["share"], residential_codes=homes, commercial_and_agreements=other,
                  ring1_added=add, ring1_units=n + add, ring1_cost=[(n + add) * f for f in FEE], movers_per_year=city["movers_per_year"], dark_3yr=n * (1 - (1 - rate) ** 3),
                  placeholder_tax_share=homes["tax_per_unit"] / (12 * 1429))
    assert abs(out[k]["movers_per_year"] - n * rate) < n * .005
out["wards"] = {w: [v["covered"], v["exempt"], v["low"]["covered"], v["low"]["exempt"]] for w, v in dark["wards"].items()}
for i, k in ((0, "high"), (2, "low")):
    assert sum(v[i] for v in out["wards"].values()) == out[k]["units"] and sum(v[i] + v[i + 1] for v in out["wards"].values()) == T["top" if i == 0 else "bottom"]["without_subsidized"]
json.dump(out, open(os.path.join(HERE, "data", "low_end.json"), "w"), indent=1)
for k in ("high", "low"): print(k, json.dumps(out[k]))
for w, v in out["wards"].items(): print(f"ward {w:>2}: covered {v[2]:,} to {v[0]:,}; exempt or not settled {v[1] / (v[0] + v[1]):.0%} to {v[3] / (v[2] + v[3]):.0%}")
