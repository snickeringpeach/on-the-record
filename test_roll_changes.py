"""Off the Roll, 2025 to 2026 (Dec 25 2026): the built page and files say the same, either form of ../untaxed's owner file gives one result, and no private name is out."""
import csv, html, io, json, pathlib, re, tempfile
import offroll, owner_table as ot, roll_changes as rc
H = pathlib.Path(__file__).parent; O = H / "site/off-the-roll"; f26 = O / "data/owners-2026.csv"
rows = list(csv.DictReader(open(O / "data/largest-owners-2025-2026.csv"))); was = {r["name"]: r for r in csv.DictReader(open(O / "data/institutions_pvd_2025.csv"))}; now = {r["owner"]: r for r in csv.DictReader(open(f26))}
for r in rows:
    a, b, o = was.get(r["owner"], dict(exempt_value="0")), now[r["owner"]], int
    assert (r["exempt_value_2025"], r["exempt_value_2026"]) == (a["exempt_value"], b["exempt_value"]), r["owner"]
    assert o(r["change"]) == o(r["exempt_value_2026"]) - o(r["exempt_value_2025"]) == o(r["change_from_new_assessments"]) + o(r["change_from_lots_in_or_out"])
assert [r["owner"] for r in rows] == [r["owner"] for r in sorted(now.values(), key=lambda r: -int(r["exempt_value"]))][:rc.ROWS] and ot.CITY_SCHOOLS not in now
# the parcels of the fully exempt add to the roll's
S = json.load(open(O / "data/roll-2026.json")); fe = S["regimes"]["2026"]["fully exempt"]
assert (sum(int(r["exempt_parcels"]) for r in now.values()), sum(int(r["exempt_value"]) for r in now.values())) == (fe["parcels"], round(fe["exempt"]))
# ../untaxed with the 12 lots apart, and with them on the City's row, give the same file
same = rc.owners26(f26)[0]; assert same == f26.read_text()
apart = [dict(r) for r in now.values()]; c = next(r for r in apart if r["owner"] == "City of Providence"); c.update(exempt_parcels="338", exempt_value="648352400")
two = dict(c, owner=ot.CITY_SCHOOLS, exempt_parcels="12", exempt_value="164355700"); apart.insert(-1, two)
with tempfile.TemporaryDirectory() as d:
    p = pathlib.Path(d) / "x.csv"
    with open(p, "w", newline="") as f: w = csv.DictWriter(f, two.keys(), lineterminator="\n"); w.writeheader(); w.writerows(apart)
    assert rc.owners26(p)[0] == same
    two["exempt_parcels"] = "11"
    with open(p, "w", newline="") as f: w = csv.DictWriter(f, two.keys(), lineterminator="\n"); w.writeheader(); w.writerows(apart)
    try: rc.owners26(p); raise AssertionError("eleven lots got through")
    except SystemExit: pass
t = (O / "index.html").read_text(); sec = t[t.index('<h2 id="changed">'):t.index("<b>Roger Williams Medical Center is now fully exempt.")]; x = html.unescape(re.sub("<[^>]+>", " ", sec))
on, pub, _ = ot._untaxed(); assert not pub.hits(x) and " LLC" not in x and " LP" not in x
P, total = rc.parts(S); told = [float(v) for v in re.findall(r"\$([\d.]+) million", x[x.index("Exempt value under tax agreements"):x.index("Ten largest owners")])]
assert [round(abs(P[k]) / 1e6, 1) for k in ("agreements", "homes", "rest", "full")] + [round(total / 1e6)] == told and round(told[3] - told[0] + told[1] - told[2]) == told[4], told
assert sec.count(rc.PLAN) == sec.count(rc.LABS) == 1 and [html.unescape(m) for m in re.findall(r"<tr><td>([^<]*)</td><td class=\"n\">\$", sec)] == [r["owner"] for r in rows[:rc.SHOWN]]
for bad in ("unfortunately", "only paid", "wealthy", "elite", "lucrative", "windfall", "avoid", "dodge", "loophole", "tax-free", "sadly", "massive", "huge"): assert bad not in x.lower(), bad
assert t.count("Update, " + rc.DAY) == 1 and "PROVIDENCE · " + __import__("city_answers").UPDATED in t and "Read the updates and all seven corrections in full." in t and "from the 2025 roll</h2>" not in t
# what Dec 24 corrected still stands
for s in ("68 of the 137 were billed $0", "It gave Moses Brown School $1.4 million of exempt property; the roll holds $94.7 million", "$575.9M"): assert s in html.unescape(t), s
assert t.count("$898,482") == 3
# Dec 26: the hospital was billed in 2025; one place each for 150 Richmond and the four schools' owners
foot = t[t.index('id="corrections"'):]; assert "already exempt" not in t[:t.index('id="corrections"')] and foot.count("already exempt") == 1 and "Correction, " + rc.FIXED + ": " in foot
assert "agreement that billed it $2.42 million. The 2026 roll bills it nothing. Most of the rest of the rise" in x and "At 150 Richmond" not in t and t.count("$27.2 million") == 1 and "two fewer lots" not in t
f = lambda k: float(re.search(k + r" \$([\d.]+) million", x)[1]); a = next(r for r in rows if r["owner"] == rc.PBA)
assert (f("Authority’s fell"), f("both years, and gained")) == (round(-int(a["change_from_new_assessments"]) / 1e6, 1), round(int(a["change_from_lots_in_or_out"]) / 1e6, 1)) == (42.8, 7.0)
print("off the roll, 2025 to 2026: page and files agree")
