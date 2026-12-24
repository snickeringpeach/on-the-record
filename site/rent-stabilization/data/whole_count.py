#!/usr/bin/env python3
"""whole_count.py: every home on Providence's 2025 property tax roll, sorted under the rent stabilization text vetoed on April 17, 2026.

Writes whole_count.csv (one line per parcel: homes, and the answer at each end of the range) and whole_count.json (the totals). No owner names.
Replaces the count of Dec. 23, 2026, which left out buildings taxed as commercial property or under tax agreements, dropped parcels whose
unit number has a letter in it (mostly condominiums), and undercounted subsidized homes.

The two ends:
  top     no owner whose tax bill goes to a small building lives there; apartments the records do not settle are covered
  bottom  every one of them lives there; apartments the records do not settle are exempt
Reads the 2025 roll, the Assessor's parcel database, merged_v2.csv (the match to HUD's list) and big_buildings.csv (buildings of five or more
homes on commercial and tax-agreement parcels, looked at one by one).
"""
import collections, csv, json, os, re
import owner_at_home as O, wards
HERE = os.path.dirname(os.path.abspath(__file__)); at = lambda f: os.path.join(HERE, f)
RES = ("OO01", "NO01", "OO2-5", "NOO2-5", "C610", "C11")
NEW = 2022                      # 13-78(m): buildings the Assessor dates this year or later count as new
STATE = dict(rental=10165, special=702)      # RIHousing, Low and Moderate Income Housing, 2024, Providence: rental homes; of them, homes for people with special needs (its list of buildings; 217 group-home beds are counted apart)
n = lambda s: int(float(s)) if str(s or "").strip().replace(".", "", 1).isdigit() else 0

def who(r):
    co = re.sub(r"[^A-Z0-9 ]", " ", r["OWNER_COMPANY"].upper()).strip()
    return ("E", " ".join(co.split())) if co else ("P", re.sub(r"[^A-Z|]", "", (r["OWNER_LAST_NAME"] + "|" + r["OWNER_FIRST_NAME"]).upper()))

def may_live_there(r, companies):
    """the owner is a person, not a company or trust by name, and the tax bill is mailed to the building itself (the tests in owner_at_home.py)"""
    full = O.flat(r["OWNER_COMPANY"].strip() or r["OWNER_FIRST_NAME"] + " " + r["OWNER_LAST_NAME"])
    if not full or O.CORP.search(full) or full in companies or r["OWNER_CITY"].strip().upper() not in ("PROVIDENCE", "PROV"): return False
    mail = " ".join([r["OWNER_CIVIC"], r["OWNER_STREET"], r["OWNER_S_SUFFIX"]] + (["Unit " + r["OWNER_UNIT"]] if r["OWNER_UNIT"].strip() else []))
    return O.comes_here(O.parse(r["FORMATED_ADDRESS"].strip()), O.parse(mail))

COV, MAY, UNS = "covered", "owner may live there", "not settled"
OWN, SEC, SECB = "exempt 13-78(n) owner-occupied 1-4", "exempt 13-78(n) second property", "exempt 13-78(n) second property if the owner lives in the other"
YNG, HUD, HUDQ = "exempt 13-78(m) built 2022+", "exempt 13-78(j) HUD project-based", "unknown 13-78(j) owner on HUD's list"
CARE, PHA, LAW8 = "exempt 13-78(a) assisted living", "exempt 13-78(j) public housing", "exempt 13-78(i) 8 Law"
VAC, NOT, OUT, ZERO, OWNHOME = "homes on a parcel taxed as vacant land", "not a home", "not counted", "no homes on record", "owner's own home"

def sort_all():
    roll = {}
    for r in csv.DictReader(open(at("2025_Property_Tax_Roll_20260910.csv"), encoding="utf-8-sig", errors="replace")): roll.setdefault(r["P_ID"], r)
    companies = {O.flat(r["OWNER_COMPANY"]) for r in roll.values() if r["OWNER_COMPANY"].strip()}
    db = collections.defaultdict(list)
    for c in csv.DictReader(open(at("CAMA_table(CAMA2).csv"), encoding="utf-8-sig", errors="replace")):
        if c["PROPID"].strip(): db[c["PROPID"].strip().upper()].append(c)
    v2 = {r["TAX_MAP"]: r["CLASS_V2"] for r in csv.DictReader(open(at("merged_v2.csv")))}
    big = {r["parcel"]: r["class"] for r in csv.DictReader(open(at("big_buildings.csv")))}
    X = []
    for r in roll.values():
        cs = db.get(r["TAX_MAP"].strip().upper(), []); c = max(cs, key=lambda q: n(q["ResidentialUnits"])) if cs else {}
        h = n(c.get("ResidentialUnits")) or (1 if r["SHORT_DESC"] == "Residential Condo" else 0)         # a residential condominium is one home, whatever the unit field says
        X.append(dict(r=r, c=c, tm=r["TAX_MAP"], h=h, lv=r["LEVY_CODE_1"], sd=r["SHORT_DESC"], who=who(r), here=may_live_there(r, companies), yb=n(c.get("YearBuilt")), rec=n(c.get("BedRooms")) + n(c.get("FullBath")) > 0))
    resid = [x for x in X if x["lv"] in RES and x["sd"] != "Residential Vacant Land"]
    port = collections.Counter(x["who"] for x in resid); lives = {x["who"] for x in resid if x["lv"].startswith("OO")}

    def cls(x):
        lv, h, tm, sd = x["lv"], x["h"], x["tm"], x["sd"]
        if h == 0: return HUDQ if v2.get(tm, "").startswith("unknown") else ZERO
        if lv in RES:
            if sd == "Residential Vacant Land": return VAC
            oo = lv.startswith("OO"); hud = v2.get(tm, "")
            if oo and h == 1: return OWNHOME
            if oo and h <= 4: return OWN
            if not oo and h <= 4 and x["who"][0] == "P" and port[x["who"]] <= 2 and x["who"] in lives: return SEC
            if x["yb"] >= NEW: return YNG
            if hud.startswith("exempt 13-78(j)"): return HUD
            if hud.startswith("unknown"): return HUDQ
            return MAY if not oo and h <= 4 and x["here"] else COV
        if lv == "8LAW": return LAW8
        if lv in ("C01", "TSA"):
            k = big.get(tm)
            if k: return NOT if k.startswith("not a home") else CARE if "assisted" in k else YNG if k.startswith("exempt") else COV if k.startswith("covered") else UNS
            if tm == "019-0143-H001": return NOT          # 1 West Exchange St., a hotel with 364 rooms
            mixed = sd.lower().startswith("combo")
            if h >= 5: return UNS
            if h == 1 and not mixed and not x["rec"]: return OUT          # a "1" on an office or store with no bedroom or bath on record is not read as an apartment
            if x["who"][0] == "P" and port[x["who"]] <= 1 and x["who"] in lives: return SEC
            if x["here"]: return MAY
            return UNS if h == 1 and not (mixed and x["rec"]) else COV
        if lv == "E01" and "HOUSING AUTH" in (x["r"]["OWNER_COMPANY"] + " " + x["c"].get("Owner1", "") + " " + x["c"].get("Owner2", "")).upper(): return PHA
        return OUT
    for x in X: x["cls"] = cls(x)
    res = lambda x: x["lv"] in RES
    G = {x["who"] for x in X if x["cls"] == MAY and res(x)}
    for x in X:
        k, h = x["cls"], x["h"]; rent = 0 if k in (ZERO, NOT, OUT, OWNHOME, LAW8, PHA) else h - 1 if x["lv"].startswith("OO") else h
        second = k == COV and res(x) and h <= 4 and x["who"][0] == "P" and x["who"] in G and port[x["who"]] == 2
        x["top"] = (COV if k in (MAY, UNS) else k, rent)
        x["bottom"] = (("exempt 13-78(n) owner's bill goes to the building", h - 1) if k == MAY else (SECB, rent) if second else (k, rent))
    return X

def main():
    X = sort_all(); T = {e: collections.Counter() for e in ("top", "bottom")}
    for x in X:
        for e in T: T[e][x[e][0]] += x[e][1]
    hud = T["top"][HUD]; sub = dict(top=STATE["rental"] - STATE["special"] - hud, bottom=STATE["rental"] - hud)
    out = {}
    for e in T:
        t = {k: v for k, v in T[e].items() if v}; base = sum(t.values()); cov = t[COV]
        out[e] = dict(covered=cov, rental_homes=base + sub[e], share=round(100 * cov / (base + sub[e]), 1), subsidized_added=sub[e], without_subsidized=base, by_class=t)
    out["may"] = dict(buildings=sum(x["cls"] == MAY for x in X), homes=sum(x["h"] for x in X if x["cls"] == MAY)); out["unsettled"] = sum(x["h"] for x in X if x["cls"] == UNS)
    out["tax_exempt_not_sorted"] = sum(x["h"] for x in X if x["lv"] == "E01" and x["cls"] == OUT); out["state"] = STATE
    assert [out[e][k] for e in ("top", "bottom") for k in ("covered", "rental_homes")] == [30796, 52353, 20860, 47667], out          # the published ends
    json.dump(out, open(at("whole_count.json"), "w"), indent=1)
    with open(at("whole_count.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow("TAX_MAP LEVY_CODE_1 SHORT_DESC HOMES YearBuilt CLASS TOP_CLASS TOP_HOMES BOTTOM_CLASS BOTTOM_HOMES WARD ZIP".split())
        for x in sorted(X, key=lambda x: x["tm"]):
            w.writerow([x["tm"], x["lv"], x["sd"], x["h"], x["yb"] or "", x["cls"], *x["top"], *x["bottom"], wards.ward(x["tm"]) or "", (x["r"]["ZIP_POSTAL"] or "")[:5]])
    print(json.dumps(out, indent=1))

if __name__ == "__main__": main()
