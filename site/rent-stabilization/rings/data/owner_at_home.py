#!/usr/bin/env python3
"""owner_at_home.py: the buildings whose owner may live there although the City does not tax them as owner-occupied. Dec 23 2026.

Sec. 13-78(n) exempts a building of 1 to 4 homes when the owner lives in it as a principal residence: 185 days a year (Definitions).
It does not ask which tax rate the owner applied for. coverage.py used the City's owner-occupied levy code for that test, so it called
covered every small building whose owner lives there without the code. This finds the ones where the record leaves the question open:
  1 to 4 homes; not at an owner-occupied levy code; the owner is a person, not a company or trust by name; and the owner's tax bill is
  mailed to the building itself (same street, overlapping house numbers, same street type and same unit when both give one).
Writes owner_at_home.csv (plat-lot, homes, how coverage_v2.py classed it; no names) and owner_range.json (the range, and the estimate inside it).
The rule is x-rent-lookup-2026's rule 3; plan/cold65/rent-correction/recheck.py finds the same buildings by separate code.
"""
import collections, csv, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROLL = os.path.join(HERE, "2025_Property_Tax_Roll_20260910.csv")

SUF = {"STREET": "ST", "AVENUE": "AVE", "AV": "AVE", "ROAD": "RD", "PLACE": "PL", "COURT": "CT", "BOULEVARD": "BLVD", "DRIVE": "DR", "LANE": "LN", "TERRACE": "TER",
       "PLAZA": "PLZ", "SQUARE": "SQ", "PARKWAY": "PKWY", "HIGHWAY": "HWY", "COMMON": "CMN", "CIRCLE": "CIR"}
TYPES = set(SUF.values()) | {"WAY"}
UNITW = r"\b(?:UNIT|APT|APARTMENT|SUITE|STE|FLOOR|FLR|FL|RM|#)\b|#"
def parse(a):
    """'48 - 50 Wild Street Apt 2' -> ({48,49,50}, 'WILD', 'ST', '2'); type or unit None when the record gives none"""
    a = re.sub(r"[^A-Z0-9 ,#\-]", " ", (a or "").upper()); a = re.sub(r"\s*-\s*", "-", a); a = re.sub(r"\s+", " ", a).strip()
    m = re.match(r"^((?:\d+[A-Z]?(?:-\d+[A-Z]?)?(?:\s*,\s*|\s+(?=\d)|\s+))+)(.*)$", a)
    if not m: return set(), "", None, None
    nums = set()
    for lo, hi in re.findall(r"(\d+)[A-Z]?(?:-(\d+))?", m.group(1)): nums |= set(range(int(lo), min(int(hi or lo), int(lo) + 40) + 1))
    parts = re.split(UNITW + r"|\b(?:BLDG|REAR)\b", m.group(2), maxsplit=1)
    unit = parts[1].strip(" ,-") if len(parts) > 1 else None
    toks = [SUF.get(t, t) for t in parts[0].replace(",", " ").split()]
    at = [i for i, t in enumerate(toks) if t in TYPES and i]
    if at and at[-1] < len(toks) - 1 and any(c.isdigit() for c in toks[at[-1] + 1]):       # "Sprague St 1E"
        unit = unit or toks[at[-1] + 1]; toks = toks[:at[-1] + 1]
    ty = toks.pop() if len(toks) > 1 and toks[-1] in TYPES else None
    return nums, " ".join(toks), ty, (re.sub(r"^0+", "", re.sub(r"[^A-Z0-9]", "", unit)) or None) if unit else None
def comes_here(home, mail):
    if not mail[1] or mail[1] != home[1] or not (mail[0] & home[0]): return False
    if mail[2] and home[2] and mail[2] != home[2]: return False
    return not (home[3] and mail[3] and home[3] != mail[3])

CORP = re.compile(r"\b(LLC|LLCS|L L C|INC|INCS|INCORPORATED|CORP|CORPORATION|LP|LLP|LTD|LIMITED|RIGP|TRUST|TRST|REALTY|PROPERTIES|PROPERTY|HOLDINGS?|ASSOCIATES|ASSOC|PARTNERS|"
                  r"PARTNERSHIP|COMPANY|ESTATE|ESTATES|FOUNDATION|ASSOCIATION|CITY OF|HOUSING|INVESTMENTS?|MANAGEMENT|GROUP|ENTERPRISES|UNIVERSITY|COLLEGE|SOCIETY|AUTHORITY|FUND|"
                  r"CONDOMINIUMS?|MINISTRIES|MINISTERIO|CREDIT UNION|DEVELOPMENT|REDEVELOPMENT|AGENCY|MORTGAGE|COOPERATIVE|CONSTRUCTION|HOMES?|RENTALS?|APARTMENTS|STATE OF)\b|\d")
def flat(s):
    s = re.sub(r"\bCO[- ]?(?=TR)", "CO", (s or "").upper()); s = s.replace("'", "").replace("’", "").replace("`", "").replace(".", " ")
    return " ".join(re.sub(r"[^A-Z0-9 ]", " ", s).split())

# The 2020 comparison: a full count of people against the roll of the same time. Sources: 2020 Census, table H4, Providence city (18,147 owned with
# a mortgage + 5,162 owned free and clear); the 2020 roll, residential classes at the owner-occupied code; and, on that roll, the buildings of owners
# (people; then every owner) not so coded whose bill went to the building, counted by plan/cold65/rent-2026-check/roll2020.py; recheck.py gets 3,921 and 4,345.
CENSUS_2020, CODED_2020, GROUP_2020 = 18147 + 5162, 20942, (3999, 4378)

def main():
    roll = {}
    rows = list(csv.DictReader(open(ROLL, encoding="utf-8-sig", errors="replace")))
    for r in rows: roll.setdefault(r["TAX_MAP"], r)
    companies = {flat(r["OWNER_COMPANY"]) for r in rows if r["OWNER_COMPANY"].strip()}
    n = lambda s: int(float(s or 0))
    mv = [r for r in csv.DictReader(open(os.path.join(HERE, "merged_v2.csv"))) if r["CAMA_MATCH"] == "Y"]
    group, by = [], collections.defaultdict(lambda: [0, 0])
    for m in mv:
        u, r = n(m["ResidentialUnits"]), roll[m["TAX_MAP"]]
        if m["LEVY_CODE_1"].startswith("OO") or not 1 <= u <= 4 or m["CLASS_V2"].startswith("unknown") or "HUD" in m["CLASS_V2"]: continue
        full = flat(r["OWNER_COMPANY"].strip() or r["OWNER_FIRST_NAME"] + " " + r["OWNER_LAST_NAME"])
        if not full or CORP.search(full) or full in companies: continue
        if r["OWNER_CITY"].strip().upper() not in ("PROVIDENCE", "PROV"): continue
        mail = " ".join([r["OWNER_CIVIC"], r["OWNER_STREET"], r["OWNER_S_SUFFIX"]] + (["Unit " + r["OWNER_UNIT"]] if r["OWNER_UNIT"].strip() else []))
        if not comes_here(parse(r["FORMATED_ADDRESS"].strip()), parse(mail)): continue
        group.append((m["TAX_MAP"], u, m["CLASS_V2"])); b = by[m["CLASS_V2"]]; b[0] += 1; b[1] += n(m["RENTAL_UNITS"])
    with open(os.path.join(HERE, "owner_at_home.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["TAX_MAP", "HOMES", "CLASS_V2"]); w.writerows(sorted(group))
    cov = sum(n(m["RENTAL_UNITS"]) for m in mv if m["CLASS_V2"] == "covered"); tot = sum(n(m["RENTAL_UNITS"]) for m in mv)
    unk = sum(n(m["RENTAL_UNITS"]) for m in mv if m["CLASS_V2"].startswith("unknown"))
    b, h = by["covered"]
    o8 = open(os.path.join(HERE, "output_8law.txt")).read()
    law8 = [int(re.search(p + r".*?: \+([\d,]+)", o8).group(1).replace(",", "")) for p in (r"low \(CAMA floor\)", r"high \(all Providence LIHTC units\)")]
    def at(f):                                   # f: the share of the group's owners who live there. Their own homes stop being rentals.
        c, t = cov - f * h, tot - f * len(group)
        return dict(share_who_live_there=round(f, 3), covered=round(c), rental_homes=round(t), exempt=round(t - c - unk), pct=round(100 * c / t, 1),
                    pct_with_8law=[round(100 * c / (t + law8[1]), 1), round(100 * c / (t + law8[0]), 1)])
    gap = CENSUS_2020 - CODED_2020
    out = dict(buildings=b, homes=h, group_buildings=len(group), not_settled=unk, law8=law8, none=at(0), all=at(1),
               estimate=[at(gap / g) for g in sorted(GROUP_2020, reverse=True)], census_2020=CENSUS_2020, coded_2020=CODED_2020, gap_2020=gap, group_2020=list(GROUP_2020))
    json.dump(out, open(os.path.join(HERE, "owner_range.json"), "w"), indent=1)
    print(f"{b:,} buildings, {h:,} homes counted as covered, where the owner's bill goes to the building ({len(group):,} buildings with those already exempt another way)")
    for k in ("none", "all"): print(k, out[k])
    for x in out["estimate"]: print("estimate", x)

if __name__ == "__main__": main()
