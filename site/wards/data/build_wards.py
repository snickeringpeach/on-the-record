"""build_wards.py: per-ward figures for Providence's 15 City Council wards (2022 lines).
Draft by Claude, Oct 6 2026. Writes wards.json. Nothing published until Liam says deploy.

Ward lines: City GIS Hosted/2022_PVD_Wards, in full (ward_lines_2022.geojson, a copy of ../rent-coverage/rings/data/geo/wards2022.geojson).
Dec 26 2026: crashes and cameras were placed on ward_polys.txt, the same lines simplified to about 8 m. Ward lines run down streets and crash points
sit on streets, so about 1,600 crashes were in the wrong ward (../plan/cold65/ward-placement). Do not place anything on a street with ward_polys.txt.
Parcel -> ward: ../rent-coverage/wards.py (City GIS Parcels_with_Ward_and_Zoning).
Inputs: 2025 tax roll (../untaxed/data/roll), rent coverage (../rent-coverage/merged_v2.csv),
RIDOT crash extract 26-373 via ../bulletin/scripts/crash_hotspots_373.py, hotspot corners (intersections.csv),
tax-sale lists (../tax-sale/data/sale_lists.csv; counts only, never names), speed cameras (../speed-cameras/data).
"""
import csv, json, sys, collections, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P / "rent-coverage")); import wards as W
sys.path.insert(0, str(P / "bulletin" / "scripts")); import crash_hotspots_373 as CH

POLY = {}; BOX = {}
for f in json.load(open(P / "wards" / "ward_lines_2022.geojson"))["features"]:
    k = int(f["properties"]["districtn"]); g = f["geometry"]
    POLY[k] = [[tuple(pt[:2]) for pt in r] for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]) for r in p]
    xs, ys = zip(*(pt for r in POLY[k] for pt in r)); BOX[k] = (min(xs), min(ys), max(xs), max(ys))
assert sorted(POLY) == list(range(1, 16))

def inside(x, y, ring):
    c = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

def ward_at(lon, lat):
    for w, rings in POLY.items():
        x0, y0, x1, y1 = BOX[w]
        if x0 <= lon <= x1 and y0 <= lat <= y1 and sum(inside(lon, lat, r) for r in rings) % 2: return w
    return None

M = lambda s: float(str(s).replace("$", "").replace(",", "") or 0)
out = {w: {"ward": w} for w in range(1, 16)}

# --- property: assessed, exempt (all regimes), fully exempt (E01) and top fully exempt owners
roll = list({r["P_ID"]: r for r in csv.DictReader(open(P / "untaxed/data/roll/2025_Property_Tax_Roll_20260910.csv", encoding="utf-8-sig", errors="replace"))}.values())  # dedup by P_ID, as Off the Roll does
own = collections.defaultdict(collections.Counter); disp = {}; miss = 0
# Dec 23 2026: fully exempt records with no owner on the 2025 roll are named from the 2026 roll, same plat and lot
new = {r["tax_map"]: r["owner"].strip() for r in csv.DictReader(open(P / "untaxed/data/roll/2026_Property_Tax_Roll_20261216.csv", encoding="utf-8-sig", errors="replace"))}
SAME = {}; SHOW = {"SWAN POINT CEMETARY PROPRIETORS OF": "Swan Point Cemetery"}   # one owner under several spellings; the roll's misspelling
for show, spellings in {
        "RI School of Design": ("RI SCHOOL OF DESIGN", "RHODE ISLAND SCHOOL OF DESIGN"),
        "RI Convention Center Authority": ("RI CONVENTION CENTER AUTHORITY", "CONVENTION CENTER AUTHORITY"),
        "Providence Public Buildings Authority": ("PROVIDENCE PUBLIC BUILDINGS AUTHORITY", "PROVIDENCE PUBLIC BLDG AUTHORITY"),
        "Providence Housing Authority": ("PROVIDENCE HOUSING AUTHORITY", "HOUSING AUTHORITY OF THE", "HOUSING AUTHORITY", "HOUSING AUTHORITY OF CITY OF PROVIDENCE"),
        "City of Providence": ("CITY OF PROVIDENCE", "CITY PROVIDENCE", "THE CITY OF PROVIDENCE"),
        "Women and Infants Hospital": ("WOMEN AND INFANTS HOSPITAL OF RI", "WOMEN AND INFANTS HOSPITAL"),
        "Church of the Blessed Sacrament": ("CHURCH OF THE BLESSED SACRAMENT", "CHURCH OF THE BLESSED SACREMENT"),
        "RI Public Transit Authority": ("RI PUBLIC TRANSIT AUTHORITY", "RHODE ISLAND PUBLIC TRANSIT AUTHORITY"),
        "Narragansett Bay Commission": ("NARRAGANSETT BAY COMMISSION", "NARRAGANSETT BAY WATER QUALITY MGT DIST COM"),
        "State of Rhode Island": ("STATE OF RHODE ISLAND", "STATE OF RI", "STATE OF RI DEPARTMENT OF ADMINSTRATION", "STATE OF RHODE ISLAND & PROV PLANTATIONS")}.items():
    SHOW[spellings[0]] = show
    SAME.update({x: spellings[0] for x in spellings[1:]})
blank = [0, 0.0, 0]
for w in out: out[w].update(assessed=0, exempt=0, full_exempt=0, parcels=0)
for r in roll:
    w = W.ward(r["TAX_MAP"])
    if not w: miss += 1; continue
    a, e = M(r["TOTAL_ASSMT"]), M(r["TOTAL_EXEMPT"]); o = out[w]
    o["assessed"] += a; o["exempt"] += e; o["parcels"] += 1
    if r["LEVY_CODE_1"] == "E01":
        o["full_exempt"] += e
        name = (r["OWNER_COMPANY"] or f'{r["OWNER_FIRST_NAME"]} {r["OWNER_LAST_NAME"]}').strip()
        if not name:
            blank[0] += 1; blank[1] += e; name = new.get(r["TAX_MAP"], ""); blank[2] += not name
            name = name or "(no owner name on the roll)"
        k = " ".join(name.upper().replace(",", " ").replace(".", " ").split()); k = SAME.get(k, k); disp.setdefault(k, SHOW.get(k, name))
        own[w][k] += e
for w in out: out[w]["top_exempt_owners"] = [[disp[n], round(v)] for n, v in own[w].most_common(3)]
print(f"roll: {len(roll):,} records, {miss} without a ward")
print(f"fully exempt with no owner on the 2025 roll: {blank[0]} records, ${blank[1]:,.0f}; {blank[2]} of them not named on the 2026 roll either")

# --- rent coverage
for w in out: out[w].update(rent_covered=0, rent_exempt=0)
for r in csv.DictReader(open(P / "rent-coverage/merged_v2.csv")):
    if r["CAMA_MATCH"] != "Y": continue
    w = W.ward(r["TAX_MAP"]); u = int(float(r["RENTAL_UNITS"] or 0))
    if r["CLASS_V2"].startswith("unknown"): continue          # Dec 23 2026: owner on HUD's list, address not: neither covered nor exempt
    if w: out[w]["rent_covered" if r["CLASS_V2"] == "covered" else "rent_exempt"] += u

# --- crashes 2019-2025 with a point, freeways out (same rules as the hotspot ranking)
recs, _, _ = CH.main()
for w in out: out[w].update(crashes=0, injury=0, ksi=0, ped=0, bike=0)
nopt = unw = 0
for x in recs:
    if x["y"] not in CH.FULL_YEARS or x["fwy"]: continue
    if x["la"] is None: nopt += 1; continue
    w = ward_at(x["lo"], x["la"])
    if not w: unw += 1; continue
    o = out[w]; o["crashes"] += 1; o["injury"] += x["sev"] >= 1; o["ksi"] += x["sev"] >= 3; o["ped"] += x["ped"]; o["bike"] += x["bike"]
print(f"crashes: {sum(o['crashes'] for o in out.values()):,} placed, {nopt:,} without a point, {unw} outside the ward lines")
corners = collections.defaultdict(list)
for r in csv.DictReader(open(P / "bulletin/data/crash-hotspots-373/intersections.csv")):
    try: w = ward_at(float(r["lon"]), float(r["lat"]))
    except ValueError: continue
    if w: corners[w].append((int(r["within_40m"]), r["location"], int(r["ksi"]), int(r["ped"]), int(r["bike"]), float(r["lat"]), float(r["lon"])))
for w in out:   # Dec 23 2026: a corner within 80 m of a higher one is folded into it, as the city ranking does (same place, another spelling)
    kept = []
    for c in sorted(corners[w], reverse=True):
        if all(CH.meters(c[5], c[6], k[5], k[6]) >= 80 for k in kept): kept.append(c)
    out[w]["top_corners"] = [list(c[:5]) for c in kept[:3]]

# --- tax sale (counts only)
lists = collections.defaultdict(set); oo = collections.defaultdict(lambda: collections.defaultdict(set))
for r in csv.DictReader(open(P / "tax-sale/data/sale_lists.csv")):
    w = W.ward(r["key"])
    if not w: continue
    lists[r["key"]].add(r["year"])
    if r["levy"].startswith("OO"): oo[w][r["year"]].add(r["key"])
for w in out:
    keys = [k for k in lists if W.ward(k) == w]
    out[w]["tax_sale_2026"] = sum("2026" in lists[k] for k in keys)
    out[w]["tax_sale_2026_owner_occ"] = len(oo[w]["2026"])
    out[w]["tax_sale_all_three"] = sum(len(lists[k]) == 3 for k in keys)

# --- speed cameras (2022 list, placed by geocode or crash median)
for w in out: out[w]["cameras"] = []
for r in csv.DictReader(open(P / "speed-cameras/data/cameras_vs_crashes.csv")):
    w = ward_at(float(r["lon"]), float(r["lat"]))
    if w: out[w]["cameras"].append(r["school"])

# --- people (B1749): 2020 census blocks in the 2022 ward lines, from ward_pop.py
for r in csv.DictReader(open(P / "wards/ward_pop.csv")):
    out[int(r["ward"])].update(pop=int(r["pop"]), adults=int(r["adults"]), housing_units=int(r["housing_units"]))

json.dump(list(out.values()), open(P / "wards/wards.json", "w"), indent=1)
for o in out.values():
    print(o["ward"], f'{o["exempt"]/max(o["assessed"],1):.0%} exempt', o["rent_covered"], o["crashes"], o["ksi"], o["tax_sale_2026"], len(o["cameras"]))
