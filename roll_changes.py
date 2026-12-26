"""Off the Roll's section "What changed from 2025 to 2026, and who owns it": the 2025 and 2026 rolls set against each other, parcel by parcel.
x-untaxed-2026-page, Dec 25 2026 (claude-opus-5-6). CHECKS, the recount in other code, and the old and new text: ../plan/cold65/untaxed-2026-page/.
The shorter form is the cold reader's (../plan/cold65/untaxed-2026-cold/SHORT.md): ten owners, and no private company named.

One rule for owners on both rolls: owner_table.names_for (hand-checked lists only), so the 2025 column is the published 2025 owner table's own.
Every parcel fully exempt on either roll is in exactly one kind, and the kinds add to the change in the total, or the build stops:
  hospital   Roger Williams Medical Center's lots, under an agreement in 2025, fully exempt in 2026
  valued     the same parcel number, fully exempt on both rolls, whoever owns it: the change is the assessment's
  sold       became exempt or became taxed, and the owner is another one
  recoded    became exempt or became taxed, same owner (or the 2025 roll gives none)
  lots       the parcel number is on one roll only: some lots were split or joined, for others the roll does not show it
A name written another way is not a sale: SAME_NAME, and read by eye Dec 25 2026. The roll gives no dates of sale and no reasons.
The 12 lots in the names of the City and Children's Friend are on the City's row in both years (owner_table.CITY_SCHOOL_LOTS). owners26() does the
same to ../untaxed's owners-2026.csv, and changes nothing once ../untaxed has them there itself.
"""
import collections, csv, functools, io, json, re
import offroll, owner_table as ot
DAY = "Dec. 25, 2026"                       # the day the section went up: the update notice
FIXED = "Dec. 26, 2026"                     # the day its words were corrected (x-untaxed-words): the correction and the page's dateline. ../plan/cold65/untaxed-words/publish.sh sets it
UPDATED = f"PROVIDENCE · UPDATED {FIXED.upper()}"
HOSPITAL = "CharterCARE Roger Williams Medical Center"
ROWS, SHOWN = 16, 10                        # owners in the CSV, and on the page
PLAN = "https://www.providenceri.gov/wp-content/uploads/2025/10/25-059-MA-1655-Westminster-Street-Asa-Messer-Master-prelim-Plan-staff-report.pdf"
LABS = "https://www.ri.gov/press/view/49928"
# exempt lots the text names: tax map -> what the page calls it
SCHOOLS = ("044-0552-0000", "035-0091-0000", "069-0215-0000", "048-0002-0000")      # 160 Bucklin, 1655 Westminster, 60 Camden, 199 Oxford
PBA = "Providence Public Buildings Authority"
HOPE, BATTERSON, RICHMOND = "011-0133-0000", "127-0047-0000", "020-0411-00EX"
FILLER = {"THE", "INC", "OF", "LLC", "INCORPORATED", "CORP", "A", "FOR"}
# one owner under two names that the word test does not see
SAME_NAME = {("CAPSTONE MINIDTRIES INC", "CAPSTONE MINISTRIES INC")}
def stop(m): raise SystemExit("build stopped (roll_changes.py): " + m)


@functools.lru_cache(None)
def data():
    on, pub, vintage = ot._untaxed(); label = ot.names_for(on, pub.may_print)
    raw = {r["P_ID"].replace(",", ""): ot.spellings(r) for r in csv.DictReader(open(vintage.ROLLS / "2025_Property_Tax_Roll_20260910.csv", newline=""))}
    O, N = vintage.load("2025_Property_Tax_Roll_20260910.csv"), vintage.load("2026_Property_Tax_Roll_20261216.csv")
    E5, E6 = ({p for p, r in R.items() if r["levy"] == "E01"} for R in (O, N))
    def row(p, sp, lot):
        o, named = label(sp) if sp else ("", False)
        if o == ot.CITY_SCHOOLS and lot in ot.CITY_SCHOOL_LOTS: o = "City of Providence"
        return (ot.PAGE[o][1] if o in ot.PAGE else o) if named else None              # None: not named, may be a private person
    W5 = {p: row(p, raw[p] or ([N[p]["owner"]] if p in N else []), O[p]["tax_map"]) for p in E5}
    W6 = {p: row(p, [N[p]["owner"]], N[p]["tax_map"]) for p in E6}
    words = lambda s: set(on.norm(s).split()) - FILLER
    def another(p):
        """The parcel is on both rolls under two different owners. None: the 2025 roll gives no owner."""
        if not raw[p]: return None
        a, b = label(raw[p]), label([N[p]["owner"]]); x, y = words(raw[p][0]), words(N[p]["owner"])
        if a[1] and b[1] and a[0] == b[0] or on.owner(raw[p][0]) == on.owner(N[p]["owner"]): return False
        if any((on.norm(s), on.norm(N[p]["owner"])) in SAME_NAME for s in raw[p]): return False
        return len(x & y) < .6 * max(1, min(len(x), len(y)))
    K = {k: [] for k in ("hospital", "valued", "sold", "recoded", "lots")}; moved = []
    for p in E5 | E6:
        v = (N[p]["exempt"] if p in E6 else 0) - (O[p]["exempt"] if p in E5 else 0)
        if p not in O or p not in N: k = "lots"
        elif p in E5 and p in E6:
            k = "valued"
            if another(p): moved.append((N[p]["exempt"], p))
        elif W6.get(p) == HOSPITAL and O[p]["levy"] == "TSA": k = "hospital"
        else: k = "sold" if another(p) else "recoded"
        K[k].append((v, p))
    total = sum(N[p]["exempt"] for p in E6) - sum(O[p]["exempt"] for p in E5)
    if abs(sum(v for l in K.values() for v, _ in l) - total) > .5: stop("the kinds do not add to the change")
    # the owners, both years
    T = collections.defaultdict(lambda: dict(n5=0, n6=0, v5=0.0, v6=0.0, new=0.0))
    for W, R, a in ((W5, O, "5"), (W6, N, "6")):
        for p, o in W.items():
            if o: T[o]["n" + a] += 1; T[o]["v" + a] += R[p]["exempt"]
    for p in E5 & E6:
        if W5[p] and W5[p] == W6[p]: T[W5[p]]["new"] += N[p]["exempt"] - O[p]["exempt"]
    top = sorted(T, key=lambda o: (-T[o]["v6"], o))[:ROWS]
    return dict(W5=W5, W6=W6, O=O, N=N, K=K, total=total, both=E5 & E6, blank=sum(not raw[p] for p in E5), blank_value=sum(O[p]["exempt"] for p in E5 if not raw[p]), T=T, top=top, moved=sorted(moved, reverse=True), E5=E5, E6=E6)


def owners26(path):
    """../untaxed's owners-2026.csv with the 12 school lots on the City's row."""
    rows = list(csv.DictReader(open(path, newline=""))); two = [r for r in rows if r["owner"] == ot.CITY_SCHOOLS]
    city = next(r for r in rows if r["owner"] == "City of Providence")
    if two:
        for k in ("exempt_parcels", "exempt_value", "agreement_parcels", "agreement_value", "other_parcels", "other_value"): city[k] = str(int(city[k]) + int(two[0][k]))
        for k in ("agreement_billed", "other_billed"): city[k] = str(float(city[k]) + float(two[0][k]))
        rows = [r for r in rows if r is not two[0]]
        rows = sorted(rows[:-1], key=lambda x: (-int(x["exempt_value"]), -int(x["agreement_value"]), x["owner"])) + rows[-1:]
    if (city["exempt_parcels"], city["exempt_value"]) != ("350", "812708100"): stop(f"the City's row in owners-2026.csv is {city['exempt_parcels']} parcels, {city['exempt_value']}")
    b = io.StringIO(); w = csv.DictWriter(b, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    return b.getvalue(), {r["owner"]: r for r in rows}


KIND = [("hospital", "Roger Williams Medical Center, from a tax agreement to full exemption"),
        ("valued", "New assessments, on parcels fully exempt on both rolls"),
        ("recoded", "Other parcels that became exempt or became taxed, same owner"),
        ("sold", "The same, under another owner"),
        ("lots", "Parcels on only one of the two rolls")]


def table_csv():
    d = data(); b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
    w.writerow(["owner", "exempt_parcels_2025", "exempt_parcels_2026", "exempt_value_2025", "exempt_value_2026", "change", "change_from_new_assessments", "change_from_lots_in_or_out"])
    for o in d["top"]:
        t = d["T"][o]; c = round(t["v6"]) - round(t["v5"]); w.writerow([o, t["n5"], t["n6"], round(t["v5"]), round(t["v6"]), c, round(t["new"]), c - round(t["new"])])
    return b.getvalue()


def check(owners, S):
    """The section's figures against the two published owner files and roll-2026.json, and every fact its words state."""
    d = data(); O, N, K = d["O"], d["N"], d["K"]; lot = {r["tax_map"]: p for p, r in N.items()}; full = S["regimes"]
    if abs(d["total"] - (full["2026"]["fully exempt"]["exempt"] - full["2025"]["fully exempt"]["exempt"])) > 1: stop("the change is not roll-2026.json's")
    was = {r["name"]: r for r in ot.rows()}
    for o in d["top"]:
        t, a, b = d["T"][o], was.get(o, dict(exempt_parcels=0, exempt_value=0)), owners[o]
        if (t["n5"], round(t["v5"])) != (a["exempt_parcels"], a["exempt_value"]): stop(f"{o}: {t['n5']}, {t['v5']:.0f} here, {a['exempt_parcels']}, {a['exempt_value']} in the 2025 owner table")
        if (str(t["n6"]), str(round(t["v6"]))) != (b["exempt_parcels"], b["exempt_value"]): stop(f"{o}: {t['n6']}, {t['v6']:.0f} here, {b['exempt_parcels']}, {b['exempt_value']} in owners-2026.csv")
    ch = [(v, p) for v, p in K["valued"] if abs(v) > .5]
    want = {"parcels, by kind": ({k: len(l) for k, l in K.items()}, dict(hospital=30, valued=2454, sold=8, recoded=27, lots=29)), "changed": ((len(ch), sum(v > 0 for v, _ in ch)), (84, 56)),
            "schools": ([N[lot[x]]["bldg"] for x in SCHOOLS], [0, 128600, 0, 0]), "school class": ({N[lot[x]]["class_desc"] for x in SCHOOLS}, {"School"}),
            "largest": ([N[p]["tax_map"] for _, p in sorted(ch, reverse=True)[:2]], [HOPE, BATTERSON]), 
            "150 Richmond": ((N[lot[RICHMOND]]["exempt"], lot[RICHMOND] in O, N[lot["020-0411-00TX"]]["levy"]), (27175400, False, "TSA")), "no owner in 2025": (d["blank"], 134),
            "whose the schools are": ([(d["W5"][lot[x]], d["W6"][lot[x]]) for x in SCHOOLS], [(PBA, PBA), (PBA, PBA), ("City of Providence",) * 2, (PBA, PBA)]),
            "the Authority's new lot": ([(N[p]["address"], N[p]["exempt"], O[p]["exempt"], O[p]["levy"]) for p in d["E6"] if d["W6"][p] == PBA and d["W5"].get(p) != PBA], [("444 Westminster St", 7001300, 7001300, "E01")]),
            "the Authority's lots gone": ([p for p in d["E5"] if d["W5"][p] == PBA and d["W6"].get(p) != PBA], []),
            "Johnson & Wales": ([(d["T"]["Johnson & Wales"][k]) for k in ("n5", "n6")], [52, 50]),
            "the hospital's bills": ((round(S["chartercare"]["billed_2025"], -4), S["chartercare"]["billed_2026"]), (2_420_000, 0))}
    for k, (got, w) in want.items():
        if got != w: stop(f"the words and the rolls disagree on {k}: {got}, the page says {w}")


def parts(S):
    """The change in the whole exempt column, by what it is under. The four add to it; so do the rounded figures the page prints."""
    a, b = S["regimes"]["2025"], S["regimes"]["2026"]; g = lambda k: b[k]["exempt"] - a[k]["exempt"]
    x = dict(full=g("fully exempt"), agreements=g("tax stabilization agreement"), homes=g("owner-occupied homes")); total = S["totals"]["2026"]["exempt"] - S["totals"]["2025"]["exempt"]
    x["rest"] = total - sum(x.values()); out = S["outside_the_four"]
    if abs(x["rest"] - g("8% affordable-housing law") - out["2026"]["exempt"] + out["2025"]["exempt"]) > 2: stop("the rest is not the affordable-housing law and the parcels outside the four kinds")
    if round(sum(round(v / 1e6, 1) for v in x.values())) != round(total / 1e6): stop("the figures as printed do not add to the total as printed")
    if not (x["agreements"] < 0 < x["homes"] and x["rest"] < 0): stop("a part changed its sign: read the sentence")
    return x, total


def render(money, e, S):
    d = data(); O, N, K, T = d["O"], d["N"], d["K"], d["T"]; lot = {r["tax_map"]: p for p, r in N.items()}
    def sg(v): return "$0" if abs(v) < 50000 else ("&#8722;" if v < 0 else "+") + f"${abs(v)/1e6:,.1f}M"
    add = {k: sum(v for v, _ in l) for k, l in K.items()}; dv = lambda x: N[lot[x]]["exempt"] - O[lot[x]]["exempt"]
    up, down = [v for v, _ in K["valued"] if v > .5], [v for v, _ in K["valued"] if v < -.5]; ch = len(up) + len(down)
    mil = lambda v: f"${abs(v)/1e6:,.1f} million"; P, total = parts(S); a, b = S["totals"]["2025"]["exempt"], S["totals"]["2026"]["exempt"]
    hos = add["hospital"]
    if not (hos > d["total"] / 2 and hos > -P["agreements"] / 2 and add["valued"] > (d["total"] - hos) / 2): stop("more than half, most of the rest: no longer so")
    out = ['<h2 id="changed">What changed from 2025 to 2026, and who owns it</h2>']
    out.append(f'<p><b>In total, almost nothing.</b> The exempt part of the roll is ${b/1e9:.2f} billion, up ${total/1e6:.0f} million, or {100*total/a:.1f} percent. Fully exempt property rose {mil(d["total"])}. '
               f'More than half of that is one hospital. The 2025 roll listed its value as exempt too, but under a tax agreement that billed it ${S["chartercare"]["billed_2025"]/1e6:.2f} million. The 2026 roll bills it nothing. Most of the rest of the rise is new assessments by the City.</p>')
    out.append('<div class="tablewrap"><table><tr><th>Why fully exempt value rose</th><th class="n">Parcels</th><th class="n">Change</th></tr>')
    for k, say in KIND: out.append(f'<tr><td>{say}</td><td class="n">{ch if k == "valued" else len(K[k]):,}</td><td class="n">{sg(add[k])}</td></tr>')
    out.append(f'<tr class="total"><td>All fully exempt property</td><td class="n">{len(d["E5"]):,} &#8594; {len(d["E6"]):,}</td><td class="n">{sg(d["total"])}</td></tr></table></div>')
    out.append(f'<p>Exempt value under tax agreements fell {mil(P["agreements"])}, more than half of it the same hospital. Homeowners&#8217; exemptions rose {mil(P["homes"])}, and all other exemptions, mostly under the affordable-housing law, fell {mil(P["rest"])}. '
               f'With the {mil(d["total"])} above, that makes the ${total/1e6:.0f} million.</p>')
    out.append('<div class="tablewrap"><table><tr><th>Ten largest owners, fully exempt</th><th class="n">2025 roll</th><th class="n">2026 roll</th><th class="n">Change</th></tr>')
    for o in d["top"][:SHOWN]:
        t = T[o]; out.append(f'<tr><td>{e(o)}</td><td class="n">${t["v5"]/1e6:,.1f}M</td><td class="n">${t["v6"]/1e6:,.1f}M</td><td class="n">{sg(t["v6"] - t["v5"])}</td></tr>')
    out.append('</table></div>')
    out.append('<p class="cite">By the owner&#8217;s name on the roll. Brown University Health is Rhode Island and Miriam hospitals; Care New England is Women and Infants and Butler. The State&#8217;s row includes its departments. Authorities, boards, agencies and corporations with property in their own names are in neither the State&#8217;s row nor the City&#8217;s. '
               'The City&#8217;s row has the 12 lots the roll lists as &#8220;City of Providence/Children&#8217;s Friend.&#8221; '
               f'A row also changes when a lot goes under another name. The Public Buildings Authority&#8217;s fell {mil(T[PBA]["new"])} on lots it had both years, and gained {mil(T[PBA]["v6"] - T[PBA]["v5"] - T[PBA]["new"])} with 444 Westminster St., exempt on both rolls and under another name in 2025. '
               'Parcel counts and six more owners: <a href="data/largest-owners-2025-2026.csv">largest-owners-2025-2026.csv</a>.</p>')
    out.append(f'<p><b>Where the City changed the assessment.</b> It raised {len(up)} exempt parcels by {mil(sum(up))} and lowered {len(down)} by {mil(sum(down))}. The largest rises are Brown&#8217;s 235 Hope St., {mil(dv(HOPE))}, and the State&#8217;s 100 Batterson, {mil(dv(BATTERSON))}. '
               f'Four school parcels fell {mil(sum(dv(x) for x in SCHOOLS))} together: the Public Buildings Authority&#8217;s 160 Bucklin St., 1655 Westminster St. and 199 Oxford St., and the City&#8217;s 60 Camden Ave. The 2026 roll shows no building on three of the four. '
               f'At the fourth, 1655 Westminster, a <a href="{PLAN}">City planning report</a> of October 2025 says the old elementary school will be demolished for a new one.</p>')
    out.append(f'<p><b>One new building.</b> The State&#8217;s row also gained {mil(N[lot[RICHMOND]]["exempt"])} at 150 Richmond St., <a href="{LABS}">a new building</a>. The State&#8217;s part is now a separate, exempt parcel; the rest is still under a tax agreement.</p>')
    out.append(f'<p><b>What the rolls leave out.</b> They do not say why an assessment changed or whether a parcel was sold. The 2025 roll names no owner for {d["blank"]} exempt parcels, {mil(d["blank_value"])}; they are counted under their 2026 owner. '
               'Assessed value is the City&#8217;s estimate, not a price or a tax bill. What exempt owners pay the City is further down this page.</p>')
    return "".join(out)


NOTICE = ('<p class="cite" style="border-left:3px solid var(--ink);padding-left:10px">' + f'Update, {DAY}: This page now shows the ten largest owners of fully exempt property on the 2025 and 2026 rolls side by side, and why the exempt total changed. '
          'In the 2026 owner file, the 12 lots the roll lists as &#8220;City of Providence/Children&#8217;s Friend&#8221; are now on the City&#8217;s row, as they are for 2025. That row is $812.7 million; it was $648.4 million.</p>')

# x-untaxed-words, Dec 26 2026, from the cold read of the live page (../plan/cold65/untaxed-live-cold/READ.md, W1)
CORRECTION = (offroll.OPEN.replace("Dec. 23, 2026", FIXED) + 'This page said Roger Williams Medical Center was &#8220;already exempt&#8221; before the 2026 roll. The 2025 roll listed its value as exempt, '
              'but under a tax agreement that billed it $2.42 million. The 2026 roll bills it nothing. No total on this page changes.</p>')
