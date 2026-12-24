"""The 2025 owner table (Dec 24 2026): the built file, added up again from the roll by its own code, and what the correction says of it."""
import collections, csv, html, json, pathlib, re, sys
import offroll, owner_table as t
H = pathlib.Path(__file__).parent; O = H / "site/off-the-roll"; UNT = H.parent / "untaxed"
T = list(csv.DictReader(open(O / "data/institutions_pvd_2025.csv"))); by = {r["name"]: r for r in T}
assert len(T) == len(by) == len({r["owner_uid"] for r in T}) and (O / "data/institutions_pvd_2025.csv").read_bytes() == (O / "boston/data" / t.NAME).read_bytes()
seen, C = {}, collections.Counter()
for r in csv.DictReader(open(UNT / "data/roll/2025_Property_Tax_Roll_20260910.csv")): seen[r["P_ID"]] = r
for r in seen.values():
    if r["LEVY_CODE_1"] in ("E01", "TSA"): C[r["LEVY_CODE_1"]] += 1; C[r["LEVY_CODE_1"] + "$"] += round(float(r["TOTAL_ASSMT"].replace("$", "").replace(",", "") or 0))
s = lambda k: sum(float(r[k] or 0) for r in T)
assert (s("exempt_parcels"), s("exempt_value"), s("agreement_parcels"), s("agreement_value")) == (C["E01"], C["E01$"], C["TSA"], C["TSA$"]) == (2488, 10583895743, 137, 1160868400)
assert s("stabilization_agreements") == 66 and abs(s("stabilization_billed") - 15921545) < 5
f = lambda n, k: float(by[n][k] or 0)
assert [f(n, "exempt_value") for n in ("Moses Brown School", "State of Rhode Island", "City of Providence", "Providence College")] == [94718400, 808904900, 808224643, 575863000]
for n in ("PROSPECT CHARTERCARE RWMC,LLC", "TOUCHDOWN REALTY GROUP LLC", "8TH INVESTMENT LLC", "CV South Street"): assert f(n, "stabilization_agreements") == 1, n
# the 12 school lots are on the City's row, and nowhere else; a different set of lots under that name stops the build
assert not any("Friend" in r["name"] and "City" in r["name"] for r in T) and f("City of Providence", "exempt_parcels") == 352 and len(t.CITY_SCHOOL_LOTS) == 12
kept = set(t.CITY_SCHOOL_LOTS); t._build.cache_clear(); t.CITY_SCHOOL_LOTS.discard("060-0184-0000")
try: t.rows(); raise AssertionError("a lot not on the list got onto the City's row")
except SystemExit: pass
finally: t.CITY_SCHOOL_LOTS.update(kept)
assert (s("named_from_2026_roll_parcels"), s("named_from_2026_roll_value")) == (135, 741455700)
Dt = (O / "data/dictionary.json").read_text(); pg = (O / "index.html").read_text()
assert "a year before the roll" in Dt and "a year before the roll" in pg and "135 parcels, $741,455,700" in Dt and "For 135 parcels the 2025 roll gives no owner" in pg
assert T[-2]["owner_uid"] == t.WITHHELD and T[-1]["owner_uid"] == t.NO_ROW and sum(r["name"].startswith("(") for r in T) == 2
# every name passes the site's rule or is on a hand-checked list; none is a withheld person's
on, pub, _ = t._untaxed(); ok = {o.upper() for o in [r["owner"] for r in on.table().values()] + [r["owner"] for r in csv.DictReader(open(H / "data/owner-joins-2025.csv"))] + [p[1] for p in t.PAGE.values()]}
assert all(r["name"].upper() in ok or pub.may_print(r["name"]) for r in T[:-2]) and not pub.hits(offroll._plain(O / "data/institutions_pvd_2025.csv"))
D = " ".join(json.load(open(O / "data/dictionary.json"))); assert all(k in D for k in T[0])
# a join that disagrees with ../untaxed's list, and a name that is a person's, are refused
class Fake:
    norm = staticmethod(on.norm); table = staticmethod(lambda: {"YWCA": dict(owner="Another Body")})
try: t.names_for(Fake, pub.may_print); raise AssertionError("a join against ../untaxed's list got through")
except SystemExit: pass
assert t.names_for(on, pub.may_print)(["QUILLONA VOSTRIKAN", "VOSTRIKAN QUILLONA"]) == ("", False)
for p in ("index.html", "boston/index.html", "terms/index.html"):
    x = html.unescape(re.sub("<[^>]+>", "", (O / p).read_text())); assert x.count("$575.5 million") == 1 and "$575.5M" not in x and "$575.9M" in x, p
for x in ("$94.7 million", "$808.9 million", "$808.2 million", "$575.9 million", "$510.7 million"): assert x in offroll.CORRECTION_OWNERS
print("owner table: the rows add to the roll, and the pages agree")
