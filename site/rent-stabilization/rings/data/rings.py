#!/usr/bin/env python3
"""rings.py — every number in RINGS.md that comes from data on this machine.
Inputs: ../merged_v2.csv + ../wards.py (coverage, final text), data/acs_censusreporter.json (ACS 2024 1-year, Providence city,
pulled Nov 4 2026 from api.censusreporter.org). Benchmarks are cited in RINGS.md, not computed here.
"""
import csv, json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import wards

rows = list(csv.DictReader(open(os.path.join(HERE, "..", "merged_v2.csv"))))
units = lambda r: int(float(r["RENTAL_UNITS"] or 0))
cov = sum(units(r) for r in rows if r["CLASS_V2"] == "covered")
ex = collections.Counter()
for r in rows:
    if r["CLASS_V2"] != "covered": ex[r["CLASS_V2"]] += units(r)
tot = cov + sum(ex.values())
unk = sum(v for k, v in ex.items() if k.startswith("unknown"))      # owner on HUD's list, address not: neither covered nor exempt
print(f"rental units {tot:,}: covered {cov:,} ({cov/tot:.1%}), exempt {sum(ex.values()) - unk:,}, not settled {unk:,}")
for k, v in ex.most_common(): print(f"   {k}: {v:,}")

w = collections.defaultdict(lambda: [0, 0])
for r in rows:
    wd = wards.ward(r["TAX_MAP"]) if hasattr(wards, "ward") else None
    if wd is None: continue
    if not r["CLASS_V2"].startswith("unknown"): w[wd][0 if r["CLASS_V2"] == "covered" else 1] += units(r)
for wd in sorted(w, key=lambda x: int(x)):
    c, e = w[wd]; print(f"ward {wd:>2}: covered {c:>6,} exempt {e:>6,}  exempt share {e/(c+e):.0%}")

a = json.load(open(os.path.join(HERE, "data", "acs_censusreporter.json")))
g = a["data"]["16000US4459000"]; rel = a["release"]["name"]
B = g["B25038"]["estimate"]; C = g["C16002"]["estimate"]
rent = B["B25038009"]; recent = B["B25038010"]
print(f"\n{rel}: renter households {rent:,.0f}; moved in 2023 or later {recent:,.0f} ({recent/rent:.1%})")
per_year = recent / rent / 1.5   # survey year 2024: interviews run through 2024, so 'Jan 2023 or later' averages ~1.5 years (as dark.py)
print(f"  ~{per_year:.1%} of renter households move in per year (window of ~1.5 years) -> ~{cov*per_year:,.0f} covered units turn over a year")
lep = {"Spanish": C["C16002004"], "Other Indo-European": C["C16002007"], "Asian and Pacific Island": C["C16002010"], "Other": C["C16002013"]}
hh = C["C16002001"]
print(f"  limited-English households (all tenures) {sum(lep.values()):,.0f} of {hh:,.0f} ({sum(lep.values())/hh:.1%}); non-Spanish {sum(lep.values())-lep['Spanish']:,.0f}")

for lo, hi, name in [(130, 130, "Mountain View FY26"), (137, 137, "Oakland FY26"), (344, 344, "Berkeley FY26 full")]:
    print(f"  at {name} ${lo}/unit: ${cov*lo/1e6:,.1f}M a year for {cov:,} covered units")
