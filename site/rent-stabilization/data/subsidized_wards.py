#!/usr/bin/env python3
"""subsidized_wards.py: the State's subsidized rental homes in Providence, by City Council ward (2022 lines).

Writes subsidized_wards.csv. Reads subsidized/state_placed.csv, one line per development and ward: which wards a development on RIHousing's
2024 list stands in, from matching each one to parcels of the 2025 tax roll by address or by the organization that owns it (Dec 24 2026).
Populations and homes are the State's own; no addresses and no names. With --from-match DIR it first rewrites that file from the match.

Rules, the same as whole_count.py's, so that the wards add to the published totals:
  - Rental lines only: 10,165 homes. Two lines the State calls "Mixed", 4 homes, are matched but left out, as they are of the 10,165.
  - A development in more than one ward is divided by the homes the Assessor has on file at its parcels (at least one a parcel), in whole homes.
  - whole_count.csv already holds 358 homes on parcels matched to HUD's list. They are netted ward by ward, as whole_count.py nets them once.
  - Homes for people with special needs, 702, are left out at the high end and counted at the low end.
Homes on the State's list that whole_count.csv also calls covered, probably 9 (low end) to 14 (high end), are not netted here or citywide.
"""
import collections, csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); at = lambda *f: os.path.join(HERE, *f)
HUD = "exempt 13-78(j) HUD project-based"

def from_match(d):
    dev = [r for r in csv.DictReader(open(os.path.join(d, "developments.csv"))) if r["type"] in ("Rental", "Mixed")]; wt = collections.defaultdict(collections.Counter)
    for m in csv.DictReader(open(os.path.join(d, "matches.csv"))): wt[m["id"]][m["ward"]] += max(int(m["homes_on_file"]), 1)
    with open(at("subsidized", "state_placed.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow("id type population homes how_placed ward homes_on_file".split())
        for r in dev:
            c = wt[r["id"]]
            if not c:
                assert r["grade"] == "street" and r["wards"].isdigit(), r          # no parcel: the ward of the nearest house number on the street
                c = {r["wards"]: 1}
            for k in sorted(c, key=int): w.writerow([r["id"], r["type"], r["population"], r["homes"], r["grade"], k, c[k]])

def by_ward():
    dev = collections.defaultdict(list); out = {w: collections.Counter() for w in range(1, 16)}; left = 0
    for r in csv.DictReader(open(at("subsidized", "state_placed.csv"))): dev[r["id"]].append(r)
    for rs in dev.values():
        h = int(rs[0]["homes"])
        if rs[0]["type"] != "Rental": left += h; continue
        s = sum(int(r["homes_on_file"]) for r in rs); parts = [(h * int(r["homes_on_file"]) / s, int(r["ward"])) for r in rs]
        whole = {w: int(x) for x, w in parts}
        for x, w in sorted(parts, key=lambda p: (-(p[0] - int(p[0])), p[1]))[:h - sum(whole.values())]: whole[w] += 1          # the homes left by rounding down, to the largest fractions
        for w, k in whole.items():
            out[w]["rental"] += k
            if rs[0]["population"] == "Special Needs": out[w]["special"] += k
    for r in csv.DictReader(open(at("whole_count.csv"))):
        if r["TOP_CLASS"] == HUD: assert r["TOP_HOMES"] == r["BOTTOM_HOMES"]; out[int(r["WARD"])]["hud"] += int(r["TOP_HOMES"])
    return out, left

def main():
    if sys.argv[1:2] == ["--from-match"]: from_match(sys.argv[2])
    W, left = by_ward(); Z = json.load(open(at("whole_count.json"))); t = lambda k: sum(c[k] for c in W.values())
    assert (t("rental"), t("special"), left) == (Z["state"]["rental"], Z["state"]["special"], 4), (t("rental"), t("special"), left)
    assert t("rental") - t("hud") == Z["bottom"]["subsidized_added"] and t("rental") - t("special") - t("hud") == Z["top"]["subsidized_added"]
    with open(at("subsidized_wards.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow("ward subsidized_rental_homes of_them_special_needs already_in_the_count_from_hud_list added_low_end added_high_end".split())
        for k, c in sorted(W.items()): w.writerow([k, c["rental"], c["special"], c["hud"], c["rental"] - c["hud"], c["rental"] - c["special"] - c["hud"]])
    print(open(at("subsidized_wards.csv")).read())

if __name__ == "__main__": main()
