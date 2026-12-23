#!/usr/bin/env python3
"""Coverage under the ordinance text as passed (Rent-Stabilization-Ordinance-Updated-040126.pdf), as a variant of coverage.py.
Does not change coverage.py or merged.csv; writes merged_v2.csv and prints both counts side by side. Draft by Claude, Oct 1 2026, for Liam to check.

Two changes from coverage.py:
 1. 13-78(m) new construction: 10 years from certificate of occupancy, and only units whose CO is on/after the effective date or
    not more than five years before it. With an effective date in 2027, that reaches COs from 2022 on. Proxy: CAMA YearBuilt >= 2022.
    (coverage.py used 15 years, YearBuilt >= 2011, the introduced text.)
 2. 13-78(j) project-based subsidized housing: parcels matched by address to HUD's Multifamily Assistance & Section 8 database
    (every Providence property on it; the rule is above hud_match). 13-78(i) deed-restricted LIHTC/LMIH units are NOT yet modeled beyond what the
    8LAW levy code already removes from the residential count.
"""
import csv, re, os, openpyxl, collections
HERE = os.path.dirname(os.path.abspath(__file__))
# ---- 13-78(j): HUD's list against the roll (rewritten Dec 23 2026) ----
# The first version read only HUD's "Subsidized" categories, so it skipped the 202/811 properties (housing for older and disabled
# tenants), and it dropped St/Ave before comparing, so 245 Washington AVE took the answer for 245 Washington STREET. Now:
#   every Providence property on HUD's list counts, 202/811 included;
#   a street type (St, Ave ...) is part of the address: two different ones never match on address alone;
#   SETTLED (exempt) if the full address agrees; or number and street agree, one side gives no street type, and the owner is HUD's
#     owner; or the owner is HUD's owner and the homes on that owner's parcels add up to exactly HUD's count;
#   NOT SETTLED ("unknown") if only the owner agrees. Those homes are counted as neither covered nor exempt.
HUD_X, HUD_U = "exempt 13-78(j) HUD project-based", "unknown 13-78(j) owner on HUD's list"
SUF = {"STREET": "ST", "AVENUE": "AVE", "ROAD": "RD", "PLACE": "PL", "COURT": "CT", "BOULEVARD": "BLVD", "DRIVE": "DR", "LANE": "LN",
       "TERRACE": "TER", "PLAZA": "PLZ", "SQUARE": "SQ", "PARKWAY": "PKWY", "HIGHWAY": "HWY", "COMMON": "CMN"}
TYPES = set(SUF.values()) | {"WAY"}
def parse(a):
    """'48 - 50 Wild Street' -> ({48..50}, 'WILD', 'ST'); street type None when the record gives none"""
    a = re.sub(r"[^A-Z0-9 ,\-]", " ", (a or "").upper()); a = re.sub(r"\s*-\s*", "-", a); a = re.sub(r"\s+", " ", a).strip()
    m = re.match(r"^((?:\d+[A-Z]?(?:-\d+[A-Z]?)?(?:\s*,\s*|\s+(?=\d)|\s+))+)(.*)$", a)
    if not m: return set(), "", None
    nums = set()
    for lo, hi in re.findall(r"(\d+)[A-Z]?(?:-(\d+))?", m.group(1)):
        nums |= set(range(int(lo), min(int(hi or lo), int(lo) + 40) + 1))
    toks = re.split(r"\b(?:UNIT|APT|BLDG|REAR)\b", m.group(2))[0].replace(",", " ").split()
    toks = [SUF.get(t, t) for t in toks]
    ty = toks.pop() if len(toks) > 1 and toks[-1] in TYPES else None
    return nums, " ".join(toks), ty
LEGAL = {"INC", "LLC", "LP", "L", "P", "LTD", "CORP", "CORPORATION", "CO", "COMPANY", "LIMITED", "PARTNERSHIP", "THE"}
def oname(s):
    s = re.sub(r"[^A-Z0-9 ]", " ", (s or "").upper()).replace("RHODE ISLAND", "RI")
    return " ".join(w for w in s.split() if w not in LEGAL)

wb = openpyxl.load_workbook(os.path.join(HERE, "subsidized/hud-mf-properties.xlsx"), read_only=True); ws = wb.active
it = ws.iter_rows(values_only=True); h = next(it); ix = {k: i for i, k in enumerate(h)}
g = lambda r, k: str(r[ix[k]] if r[ix[k]] is not None else "").strip()
hud = []
for r in it:
    if g(r, "state_code") == "RI" and g(r, "city_name_text").upper() == "PROVIDENCE":
        cat = g(r, "property_category_name").upper(); assert "SUBSIDIZED" in cat or "202/811" in cat, cat
        hud.append(dict(name=g(r, "property_name_text"), at=g(r, "address_line1_text"), units=int(float(g(r, "property_total_unit_count") or 0)),
                        cat=cat, key=parse(g(r, "address_line1_text")), owners={oname(g(r, "owner_organization_name")), oname(g(r, "property_name_text"))} - {""}))

addr = {}; own = {}
for r in csv.DictReader(open(os.path.join(HERE, "2025_Property_Tax_Roll_20260910.csv"), encoding="utf-8-sig", errors="replace")):
    addr.setdefault(r["TAX_MAP"], []).append(r["FORMATED_ADDRESS"]); own.setdefault(r["TAX_MAP"], oname(r["OWNER_COMPANY"]))
homes = collections.Counter()
for r in csv.DictReader(open(os.path.join(HERE, "merged.csv"))):
    if own.get(r["TAX_MAP"]): homes[own[r["TAX_MAP"]]] += int(r["ResidentialUnits"] or 0)

def hud_match(tm):
    """(class, property, why) or None"""
    keys, o = [parse(a) for a in addr.get(tm, [])], own.get(tm, "")
    maybe = None
    for p in hud:
        same_owner = bool(o) and o in p["owners"]
        for n, st, ty in keys:
            if st and st == p["key"][1] and n & p["key"][0]:
                if ty and ty == p["key"][2]: return HUD_X, p, "address"
                if (ty is None or p["key"][2] is None) and same_owner: return HUD_X, p, "address without a street type, same owner"
        if same_owner and p["units"] and homes[o] == p["units"]: return HUD_X, p, "same owner, same number of homes"
        if same_owner: maybe = maybe or (HUD_U, p, "same owner only")
    return maybe

rows = list(csv.DictReader(open(os.path.join(HERE, "merged.csv"))))
matched = {}; out = []
for r in rows:
    c = r["CLASS"]; yb = int(r["YearBuilt"]) if (r["YearBuilt"] or "").isdigit() else None
    if c == "exempt 13-78(m) built 2011+": c = "covered"
    if c == "covered" and yb and yb >= 2022: c = "exempt 13-78(m) built 2022+"
    if c == "covered" or c.startswith("no CAMA"):
        hit = hud_match(r["TAX_MAP"])
        if hit: c = hit[0]; matched[r["TAX_MAP"]] = hit[1:] + (hit[0],)
    r = dict(r, CLASS_V2=c); out.append(r)

with open(os.path.join(HERE, "merged_v2.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
def tally(key):
    t = collections.Counter()
    for r in out:
        if r["CAMA_MATCH"] != "Y": continue
        t[r[key]] += int(r["RENTAL_UNITS"] or 0)
    return t
a, b = tally("CLASS"), tally("CLASS_V2")
for name, t in (("coverage.py (published)", a), ("coverage_v2.py (text as passed)", b)):
    cov = t["covered"]; tot = sum(t.values()); print(f"{name}: covered {cov:,} of {tot:,} = {cov/tot:.1%}")
    for k, v in sorted(t.items()): print(f"   {k:40s} {v:7,}")
print(f"HUD's list, Providence: {len(hud)} properties, {sum('202/811' in p['cat'] and 'SUBSIDIZED' not in p['cat'] for p in hud)} of them 202/811; "
      f"exempt by the match: {sum(v[2] == HUD_X for v in matched.values())} parcels, {len({v[0]['name'] for v in matched.values() if v[2] == HUD_X})} properties; not settled: {sum(v[2] == HUD_U for v in matched.values())} parcels")
open(os.path.join(HERE, "subsidized/hud-matches.txt"), "w").write("\n".join(
    f"{k} {addr[k][0]} -> {v[2][:7].strip()}: {v[0]['name']}, {v[0]['at']} ({v[0]['units']} homes): {v[1]}" for k, v in sorted(matched.items())) + "\n")
