#!/usr/bin/env python3
"""rings.py: the count behind the rings page, from ../whole_count.csv (every parcel on the 2025 roll, sorted at both ends of the range by
../whole_count.py), and the Census rates it is multiplied by: data/acs_censusreporter.json (ACS 2024 1-year, Providence city, pulled Nov 4 2026
from api.censusreporter.org). Fees are cited on the page, not computed here. Dec 24 2026: moved to the whole count; before that it read an
older file that left out commercial and tax-agreement buildings and about 1,100 condominiums.
"""
import collections, csv, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
rows = list(csv.DictReader(open(os.path.join(UP, "whole_count.csv")))); T = json.load(open(os.path.join(UP, "whole_count.json")))
a = json.load(open(os.path.join(HERE, "data", "acs_censusreporter.json"))); g = a["data"]["16000US4459000"]
B, C = g["B25038"]["estimate"], g["C16002"]["estimate"]
rent, recent = B["B25038009"], B["B25038010"]
per_year = recent / rent / 1.5         # interviews run through 2024, so "2023 or later" covers about 1.5 years (as dark.py)
for end, col in (("bottom", "BOTTOM"), ("top", "TOP")):
    n = collections.Counter(); w = collections.defaultdict(collections.Counter)
    for r in rows:
        h = int(r[col + "_HOMES"]); k = r[col + "_CLASS"]; n[k] += h; w[r["WARD"]][k == "covered"] += h
    t = T[end]; assert n["covered"] == t["covered"] and sum(n.values()) == t["without_subsidized"]
    print(f"{end}: covered {t['covered']:,} of {t['rental_homes']:,} rental homes ({t['share']}%), {t['subsidized_added']:,} of them subsidized homes added from the State's count")
    for k, v in n.most_common():
        if v: print(f"   {k}: {v:,}")
    for wd in sorted((x for x in w if x), key=int): print(f"   ward {wd:>2}: covered {w[wd][True]:>6,}  exempt or not settled {w[wd][False]:>6,}  ({w[wd][False] / sum(w[wd].values()):.0%})")
    print(f"   about {t['covered'] * per_year:,.0f} covered homes change tenants a year")
    for fee, name in ((130, "Mountain View"), (137, "Oakland"), (344, "Berkeley")): print(f"   at {name}'s 2025-26 fee, ${fee}: ${t['covered'] * fee / 1e6:,.1f}M a year")
print(f"{a['release']['name']}: renter households {rent:,.0f}; moved in 2023 or later {recent:,.0f} ({recent / rent:.1%}); about {per_year:.1%} a year")
lep = {"Spanish": C["C16002004"], "Other Indo-European": C["C16002007"], "Asian and Pacific Island": C["C16002010"], "Other": C["C16002013"]}; hh = C["C16002001"]
print(f"limited-English households (all tenures) {sum(lep.values()):,.0f} of {hh:,.0f} ({sum(lep.values()) / hh:.1%}); other than Spanish {sum(lep.values()) - lep['Spanish']:,.0f}")
