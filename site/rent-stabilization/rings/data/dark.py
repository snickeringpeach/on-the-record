#!/usr/bin/env python3
"""The ward dark map: who moves into covered units without a registry, by 2022 council ward.

Inputs
  ../merged_v2.csv                 rental parcels with CLASS_V2 (covered / exempt ...) and RENTAL_UNITS
  ../2025_Property_Tax_Roll_20260910.csv   parcel points ("Property Location" = POINT(lon lat)), joined on TAX_MAP
  ../wards.py                      parcel -> 2022 ward (city GIS Parcels_with_Ward_and_Zoning)
  ~/Projects/pvd311/data/geo/tracts-bg-2020.json   2020 tract polygons, Providence County
  ~/Projects/pvd311/data/geo/acs5-2024.json        ACS 2020-24 5-yr C16002 (limited-English households) by tract
  data/geo/wards2022.geojson       city GIS Hosted/2022_PVD_Wards (pulled Nov 4 2026)
  data/acs_censusreporter.json     ACS 2024 1-yr B25038 citywide (the annual turnover anchor)
  www2.census.gov                  ACS 2020-24 5-yr B25038 by tract (cached to data/geo/b25038-5yr-2024.json)

Method
  Annual turnover anchor: ACS 2024 1-yr, renter households that moved in 2023 or later ÷ renter households = 29.4%.
  The question's window runs from Jan 2023 to the interview, 1.0-2.0 years, call it 1.5, so ~19.6% of renter
  households move in per year. (The earlier page figure halved the share over two years, 14.7%; that was too low.)
  Geography: each covered parcel takes its 2020 tract's 5-yr share of renters who moved in 2020 or later
  ((B25038_E010 + E011) / E009: "2023 or later" + "2020 to 2022"; the top bucket alone has a ~100% tract-level MOE).
  Ward rate = covered-unit-weighted mean of tract shares, rescaled so the covered-unit-weighted city mean equals 19.6%.
  Move-ins per year into covered units = ward rate × covered units. Dark after N years = 1 - (1 - rate)^N.
  Low end (Dec 23 2026): the same, with the buildings in ../owner_at_home.csv taken out of the covered count, as if every one of
  those owners lives there. Rescaled to the same citywide rate.
Output: data/dark.json
"""
import csv, json, os, re, sys, urllib.request, collections
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
sys.path.insert(0, UP); import wards
GEO = os.path.expanduser("~/Projects/pvd311/data/geo")

# ---- ACS 5-yr B25038 by tract ---------------------------------------------
cache = os.path.join(HERE, "data", "geo", "b25038-5yr-2024.json")
if os.path.exists(cache):
    B = json.load(open(cache))
else:
    cols = ["B25038_E009", "B25038_E010", "B25038_E011", "B25038_M009", "B25038_M010"]
    url = "https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b25038.dat"
    B = {}
    with urllib.request.urlopen(url, timeout=900) as r:
        hdr = r.readline().decode().rstrip("\n").split("|"); ix = [hdr.index(c) for c in cols]
        for line in r:
            line = line.decode()
            if line.startswith("1400000US44007"):
                f = line.rstrip("\n").split("|"); B[f[0]] = {c: float(f[i]) for c, i in zip(cols, ix)}
    json.dump(B, open(cache, "w"))
print("tracts with B25038:", len(B))
A = json.load(open(os.path.join(GEO, "acs5-2024.json")))   # C16002 etc. by tract

# ---- tract polygons -> STRtree --------------------------------------------
tg = json.load(open(os.path.join(GEO, "tracts-bg-2020.json")))["tracts_pvdco"]
polys = [shape(f["geometry"]) for f in tg]
geoids = [f["properties"].get("GEOID") or f["properties"].get("geoid") for f in tg]
tree = STRtree(polys)
def tract_of(lon, lat):
    p = Point(lon, lat)
    for i in tree.query(p):
        if polys[i].contains(p): return "1400000US" + geoids[i]
    return None

# ---- parcels ---------------------------------------------------------------
pts = {}
with open(os.path.join(UP, "2025_Property_Tax_Roll_20260910.csv"), newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        m = re.match(r"POINT \(([-\d.]+) ([-\d.]+)\)", r.get("Property Location") or "")
        if m: pts[r["TAX_MAP"]] = (float(m.group(1)), float(m.group(2)))
rows = [r for r in csv.DictReader(open(os.path.join(UP, "merged_v2.csv"))) if float(r["RENTAL_UNITS"] or 0) > 0]
units = lambda r: int(float(r["RENTAL_UNITS"]))
W = collections.defaultdict(lambda: {"covered": 0, "exempt": 0, "cov_w": 0.0, "cov_n": 0, "lep_w": 0.0, "lep_n": 0, "nopt": 0, "notract": 0})
tract_cov = collections.Counter()
HOME = {r["TAX_MAP"] for r in csv.DictReader(open(os.path.join(UP, "owner_at_home.csv")))}
L = collections.defaultdict(lambda: {"covered": 0, "exempt": 0, "cov_w": 0.0, "cov_n": 0, "lep_w": 0.0, "lep_n": 0})
for r in rows:
    wd = wards.ward(r["TAX_MAP"])
    if wd is None: continue
    u = units(r); cov = r["CLASS_V2"] == "covered"
    if not r["CLASS_V2"].startswith("unknown"): W[wd]["covered" if cov else "exempt"] += u
    low = cov and r["TAX_MAP"] not in HOME
    if low: L[wd]["covered"] += u
    elif not r["CLASS_V2"].startswith("unknown"): L[wd]["exempt"] += u - (r["TAX_MAP"] in HOME)      # the owner's own home is not a rental
    if not cov: continue
    pt = pts.get(r["TAX_MAP"]) or pts.get(r["TAX_MAP"][:8] + "-0000")
    if not pt: W[wd]["nopt"] += u; continue
    t = tract_of(*pt)
    if not t or t not in B or B[t]["B25038_E009"] <= 0: W[wd]["notract"] += u; continue
    tract_cov[t] += u
    W[wd]["cov_w"] += u * (B[t]["B25038_E010"] + B[t]["B25038_E011"]) / B[t]["B25038_E009"]; W[wd]["cov_n"] += u
    if low: L[wd]["cov_w"] += u * (B[t]["B25038_E010"] + B[t]["B25038_E011"]) / B[t]["B25038_E009"]; L[wd]["cov_n"] += u
    a = A.get(t)
    if a and a["C16002_E001"] > 0:
        lep = (a["C16002_E004"] + a["C16002_E007"] + a["C16002_E010"] + a["C16002_E013"]) / a["C16002_E001"]
        W[wd]["lep_w"] += u * lep; W[wd]["lep_n"] += u
        if low: L[wd]["lep_w"] += u * lep; L[wd]["lep_n"] += u

# ---- anchor ----------------------------------------------------------------
c1 = json.load(open(os.path.join(HERE, "data", "acs_censusreporter.json")))["data"]["16000US4459000"]["B25038"]["estimate"]
share_1yr = c1["B25038010"] / c1["B25038009"]          # moved in 2023 or later, 2024 1-yr
WINDOW = 1.5                                            # years, Jan 2023 to the interview
annual = share_1yr / WINDOW
raw_city = sum(W[w]["cov_w"] for w in W) / sum(W[w]["cov_n"] for w in W)
scale = annual / raw_city
print(f"1-yr: {share_1yr:.1%} moved in 2023+ -> {annual:.1%}/yr; 5-yr tract raw city mean {raw_city:.1%}; scale {scale:.3f}")

out = {"anchor": {"share_moved_2023_or_later": share_1yr, "window_years": WINDOW, "annual_rate": annual,
                  "raw_5yr_city_mean": raw_city, "scale": scale,
                  "renter_households_1yr": c1["B25038009"], "moved_2023_or_later_1yr": c1["B25038010"]},
       "wards": {}}
tot_cov = tot_in = 0
for wd in sorted(W, key=int):
    d = W[wd]; rate = (d["cov_w"] / d["cov_n"]) * scale if d["cov_n"] else None
    lep = d["lep_w"] / d["lep_n"] if d["lep_n"] else None
    movers = rate * d["covered"] if rate else None
    out["wards"][str(wd)] = {"covered": d["covered"], "exempt": d["exempt"], "rate": rate, "movers_per_year": movers,
                             "dark_3yr": 1 - (1 - rate) ** 3 if rate else None, "dark_5yr": 1 - (1 - rate) ** 5 if rate else None,
                             "lep_share": lep, "unlocated_units": d["nopt"] + d["notract"]}
    tot_cov += d["covered"]; tot_in += movers or 0
    print(f"ward {wd:>2}: covered {d['covered']:>6,} exempt {d['exempt']:>6,} rate {rate:.1%} movers/yr {movers:6,.0f} dark3 {1-(1-rate)**3:.0%} LEP {lep:.0%}  unlocated {d['nopt']+d['notract']}")
out["city"] = {"covered": tot_cov, "movers_per_year": tot_in}
scale_low = annual / (sum(d["cov_w"] for d in L.values()) / sum(d["cov_n"] for d in L.values()))
for wd, d in L.items():
    r_ = d["cov_w"] / d["cov_n"] * scale_low
    out["wards"][str(wd)]["low"] = {"covered": d["covered"], "exempt": d["exempt"], "rate": r_, "movers_per_year": r_ * d["covered"], "lep_share": d["lep_w"] / d["lep_n"]}
out["city"]["low"] = {"covered": sum(d["covered"] for d in L.values()), "exempt": sum(d["exempt"] for d in L.values()), "movers_per_year": sum(v["low"]["movers_per_year"] for v in out["wards"].values())}
print("low end:", out["city"]["low"])
print(f"city: covered {tot_cov:,}  movers/yr {tot_in:,.0f}")

# ---- ward polygons, projected for an SVG ------------------------------------
import math
g = json.load(open(os.path.join(HERE, "data", "geo", "wards2022.geojson")))
feats = []
for f in g["features"]:
    geom = shape(f["geometry"]).simplify(0.00015, preserve_topology=True)
    feats.append((str(f["properties"]["districtn"]), geom))
lons = [c[0] for _, gm in feats for c in gm.exterior.coords] if False else None
allx = []; ally = []
def proj(lon, lat):
    return lon * math.cos(math.radians(41.82)), lat
for _, gm in feats:
    for poly in (gm.geoms if gm.geom_type == "MultiPolygon" else [gm]):
        for x, y in poly.exterior.coords:
            px, py = proj(x, y); allx.append(px); ally.append(py)
minx, maxx, miny, maxy = min(allx), max(allx), min(ally), max(ally)
Wd = 520; Ht = Wd * (maxy - miny) / (maxx - minx)
def sx(x): return (x - minx) / (maxx - minx) * Wd
def sy(y): return (maxy - y) / (maxy - miny) * Ht
paths = {}; labels = {}
for wd, gm in feats:
    d = ""
    for poly in (gm.geoms if gm.geom_type == "MultiPolygon" else [gm]):
        for ring in [poly.exterior] + list(poly.interiors):
            cs = [proj(x, y) for x, y in ring.coords]
            d += "M" + "L".join(f"{sx(x):.1f} {sy(y):.1f}" for x, y in cs) + "Z"
    paths[wd] = d
    c = gm.representative_point(); cx, cy = proj(c.x, c.y); labels[wd] = [round(sx(cx), 1), round(sy(cy), 1)]
out["svg"] = {"width": Wd, "height": round(Ht, 1), "paths": paths, "labels": labels}
json.dump(out, open(os.path.join(HERE, "data", "dark.json"), "w"), indent=1)
print("wrote data/dark.json")
