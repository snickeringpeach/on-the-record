"""Rent stabilization coverage section for providenceontherecord.org. Rendered from ../rent-coverage
(whole_count.py -> whole_count.csv, whole_count.json; Dec 24 2026). Called from build.py:
rent.render(page, e, SITE, DATELINE). Draft by Claude, Oct 6 2026; not published until Liam says deploy.
Left out on purpose: anything from council staff's review (not for quoting) and the Sept 17 call (off the record).
"""
import csv, collections, json, os, pathlib, re, shutil, sys
import corrections_fold

RC = pathlib.Path(__file__).parent.parent / "rent-coverage"
sys.path.insert(0, str(RC)); import wards

def _src(name):
    """A file in ../rent-coverage; follows its symlink into ~/Downloads, also when run from the Cowork shell (~/mnt/Downloads)."""
    p = RC / name
    if p.exists(): return p
    t = pathlib.Path(os.readlink(p)).parts
    return pathlib.Path.home() / "mnt" / pathlib.Path(*t[3:]) if t[:2] == ("/", "Users") else p
# Dec 23 2026: the first thing on this page and on the lookup, above the search box. When the Council acts again, change it here.
NOTICE = ('<div class="notinforce" role="note"><b>This ordinance is not in force.</b> The City Council passed it in April 2026, Mayor Brett Smiley vetoed it on '
          'April 17, and on May 15 the Council fell one vote short of overriding him. No citywide rent limit applies in Providence today. Council leaders are expected '
          'to bring rent stabilization back in January 2027, and the new text may differ. This page applies the vetoed text. '
          '<span class="src">(<a href="https://council.providenceri.gov/housinghub/rentalmarketregulation/">City Council</a>; '
          '<a href="https://www.oceanstatemedia.org/housing/rent-control-falls-one-vote-short-of-passing-in-providence">Ocean State Media</a>; '
          '<a href="https://www.bostonglobe.com/2026/11/03/metro/ri-general-election-results-providence-mayor-david-morales/">Boston Globe</a>)</span></div>'
          '<style>.notinforce{border:2px solid var(--record);background:var(--record-soft);padding:12px 14px;margin:0 0 16px;font:400 16px/23px var(--sans)}'
          '.notinforce .src{font-size:13px}</style>')
CORR = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 24, 2026: %s</p>'
CORRECTIONS = [
    CORR % ('An earlier version of this page, published this morning, took 919 homes for people with special needs out of the high end of the range. The number is 702. The other 217 are group-home beds, which the State counts apart, and the mistake was this site&#8217;s. '
        'The high end is now 30,796 of 52,353 rental homes, not 52,136; it is still 59 percent.'),
    CORR % ('This page said the vetoed text would cover 46 to 65 percent of Providence&#8217;s rental homes, most likely 50 to 60. The count behind that was incomplete in two ways, and the mistake was this site&#8217;s. '
        'It left out homes in buildings the City taxes as commercial property or under tax agreements, and about 1,100 condominiums; those add between about 3,400 and 4,700 covered homes. It also undercounted the subsidized homes the text exempts. '
        'It left out public housing, and it took the rest from tax records that list the buildings but not all of their apartments: between 2,700 and 6,400 homes, where the State counts 10,165. '
        'With both fixed, the text would cover about half of the city&#8217;s rental homes: 44 percent if every owner whose tax bill goes to a small building lives there, 59 percent if none does. '
        'The page no longer gives a &#8220;most likely&#8221; figure inside the range; the records don&#8217;t support one.'),
    CORR.replace("Dec. 24", "Dec. 23") % ('This page said the vetoed text would cover 26,030 rental homes, 69 percent, and roughly 60 to 65 percent once affordable buildings taxed under the state&#8217;s 8 Law are counted. '
        'Those figures are the top of the range, not the middle, and the mistake was this site&#8217;s. The text exempts a building of one to four homes when the owner lives there, whatever tax rate the City bills. This page used the tax rate. '
        'It counted as covered 8,371 homes in 5,033 buildings that the City does not tax as owner-occupied but where it mails the owner&#8217;s bill to the building. If every one of those owners lives there, the text would cover 17,659. The corrected figure is a range, 46 to 65 percent, most likely 50 to 60. '
        'The page also did not say at first that the ordinance was vetoed on April 17, 2026, and is not in force, and it misread the federal list of assisted housing: its first count was 26,165.')]
COUNTED = "covered"
UPDATE = CORR.replace("Correction, ", "Update, ") % ('The ward table now counts subsidized homes. It left them out, and said so, because the State&#8217;s list of them had not been matched to parcels. '
    'With them counted, the ward with the lowest covered share is Ward 11, at 22 to 34 percent. With them left out, it was Ward 8. The citywide range is the same, 44 to 59 percent.')

def ward_shares():
    """{ward: covered, all rental homes and the share at each end, with subsidized homes (whole_count.py's rules, ../rent-coverage/subsidized_wards.py) and without}.
    The build stops unless the wards add to the citywide totals."""
    Z = json.load(open(RC / "whole_count.json")); W = {w: {} for w in range(1, 16)}
    for r in csv.DictReader(open(RC / "subsidized_wards.csv")): W[int(r["ward"])].update(subsidized=int(r["subsidized_rental_homes"]), special=int(r["of_them_special_needs"]), add_low=int(r["added_low_end"]), add_high=int(r["added_high_end"]))
    c = collections.Counter()
    for r in csv.DictReader(open(RC / "whole_count.csv")):
        for end, k in (("TOP", "high"), ("BOTTOM", "low")):
            h = int(r[end + "_HOMES"])
            if h: c[int(r["WARD"]), k, "base"] += h; c[int(r["WARD"]), k, "covered"] += h * (r[end + "_CLASS"] == COUNTED)
    for w, o in W.items():
        for k in ("low", "high"):
            cov, base = c[w, k, "covered"], c[w, k, "base"]; tot = base + o["add_" + k]
            o.update({"covered_" + k: cov, "homes_" + k: tot, "base_" + k: base, "share_" + k: 100 * cov / tot, "without_" + k: 100 * cov / base})
    for k, end in (("low", "bottom"), ("high", "top")):
        if [sum(o[f"{x}_{k}"] for o in W.values()) for x in ("covered", "homes", "base")] != [Z[end][x] for x in ("covered", "rental_homes", "without_subsidized")]: raise SystemExit(f"the wards do not add to the citywide {k} end")
    if (sum(o["subsidized"] for o in W.values()), sum(o["special"] for o in W.values())) != (Z["state"]["rental"], Z["state"]["special"]): raise SystemExit("subsidized_wards.csv does not add to the State's count")
    mid = lambda a: min(W, key=lambda w: W[w][a + "_low"] + W[w][a + "_high"]); o = W[11]          # UPDATE and the page name these
    if (mid("share"), mid("without"), f'{o["share_low"]:.0f} to {o["share_high"]:.0f}') != (11, 8, "22 to 34"): raise SystemExit("the lowest ward has moved: rent.py UPDATE, wards_page.py UPDATE")
    return W

def render(page, e, SITE, DATELINE):
    DATELINE = "PROVIDENCE · UPDATED DEC. 24, 2026"
    Z = json.load(open(RC / "whole_count.json")); T, L = Z["top"], Z["bottom"]          # ../rent-coverage/whole_count.py
    rows = list(csv.DictReader(open(RC / "whole_count.csv")))
    tc, tt, lc, lt = T["covered"], T["rental_homes"], L["covered"], L["rental_homes"]
    assert (round(100 * lc / lt), round(100 * tc / tt), Z["state"]["rental"]) == (44, 59, 10165), "the correction names these"
    N = lambda x: f"{x:,}"
    RG = lambda a, b: N(a) if a == b else f"{N(min(a, b))}&#8211;{N(max(a, b))}"
    def SH(c, x, cl, xl):
        a, b = sorted((100 * c / (c + x), 100 * cl / (cl + xl))); a, b = f"{a:.0f}", f"{b:.0f}"
        return f"{a}%" if a == b else f"{a}&#8211;{b}%"
    def bucket(n): return str(n) if n <= 4 else "5 to 10" if n <= 10 else "11 to 49" if n <= 49 else "50 or more"
    by_size, by_zip, by_ward = (collections.defaultdict(lambda: [0, 0, 0, 0]) for _ in range(3))       # covered, exempt at the top; the same at the bottom
    law8 = collections.Counter(r["WARD"] for r in rows if r["LEVY_CODE_1"] == "8LAW")
    for r in rows:
        for i, end in ((0, "TOP"), (2, "BOTTOM")):
            h = int(r[end + "_HOMES"])
            if not h: continue
            for t in [by_size[bucket(int(r["HOMES"]))]] + ([by_zip[r["ZIP"]]] if re.fullmatch(r"029\d\d", r["ZIP"]) else []) + ([by_ward[int(r["WARD"])]] if r["WARD"] else []):
                t[i + (r[end + "_CLASS"] != COUNTED)] += h
    assert [sum(v[i] for v in by_size.values()) for i in range(4)] == [tc, T["without_subsidized"] - tc, lc, L["without_subsidized"] - lc]
    F = json.load(open(RC / "second_building.json")); assert [round(F[k]["share"]) for k in ("bottom", "top")] == [46, 61], F          # "If none did", below
    MAYB, MAYH = Z["may"]["buildings"], Z["may"]["homes"]

    foot = corrections_fold.foot(CORRECTIONS)
    b = [f'<main>{NOTICE}<div class="dateline">{DATELINE}</div>', UPDATE]          # quiet.py moves the update to the foot
    b.append('<h1>The Vetoed Rent Ordinance Would Cover About Half of Providence&#8217;s Rental Homes</h1>')
    b.append('<p class="deck">Between 44 and 59 percent, depending on how many small landlords live in their own buildings.</p>')
    b.append('<p><a href="lookup/"><b>Would my building be covered? Look up an address &#8594;</b></a></p>')
    b.append('<p class="byline">By Liam Freaney · from the 2025 property tax roll, the Assessor&#8217;s parcel database, HUD&#8217;s subsidized-housing files and the State&#8217;s count of subsidized homes</p>')
    b.append('<div class="big">'
             f'<div><b>{100*lc/lt:.0f}&#8211;{tc/tt:.0%}</b><span>of rental homes would be covered <span class="tag model">MODEL</span></span></div>'
             f'<div><b>{RG(lc, tc)}</b><span>rental homes the vetoed text would cover</span></div>'
             f'<div><b>{RG(tt - tc, lt - lc)}</b><span>it would exempt or the records leave open, subsidized homes included</span></div></div>')
    b.append('<p>The City&#8217;s chief financial officer told the Council fewer than 44 percent (Boston Globe, Feb. 20, 2026). That figure counted buildings, not homes: the City&#8217;s worksheet, released in November 2026, divides buildings with two or more homes by all residential buildings, and applies none of the ordinance&#8217;s exemptions. '
             'The low end here comes out at 44 percent too, by a different route. The Council&#8217;s consultant assumed 60 percent, about the top of this range.</p>')
    b.append('<p><a href="rings/"><b>Three versions of the ordinance, side by side: who is in, who is in the dark, what each costs to run &#8594;</b></a></p>')

    b.append('<h2>The count</h2>')
    b.append('<p>This is a count, parcel by parcel, from the City&#8217;s tax records, with the State&#8217;s count of subsidized homes added, set against the final text of the ordinance. Most of the range is about one question: who lives where. The text exempts a building of one to four homes when the owner lives in one as a principal residence, at least 185 days a year. It does not ask which tax rate the owner pays.</p>')
    b.append(f'<p><b>What the records leave open.</b> In {N(MAYB)} buildings of one to four homes, {N(MAYH)} homes in all, the City does not tax the building as owner-occupied but mails the owner&#8217;s bill there. An owner who lives there may never have applied for the lower rate. An owner who does not may still get mail there. No record the City publishes says which.</p>')
    b.append(f'<p><b>The high end.</b> If none of those owners lives there, the text would cover {N(tc)} of {N(tt)} rental homes, {tc/tt:.0%}. <b>The low end.</b> If all of them do, it would cover {N(lc)} of {N(lt)}, {lc/lt:.0%}. '
             f'Another {N(Z["unsettled"])} homes in buildings taxed as commercial property or under tax agreements could not be sorted; they are counted as covered at the high end and not at the low end.</p>')
    b.append(f'<p><b>Subsidized homes.</b> The text exempts public housing and homes whose rents are held down by deed. RIHousing, the State&#8217;s housing agency, counts {N(Z["state"]["rental"])} such rental homes in Providence, public housing included. The low end takes out all of them. The high end leaves {Z["state"]["special"]} of them, homes for people with special needs, out of the count altogether, because some may be rooms and not apartments.</p>')

    ROWS = [("Owner lives in the building, 1 to 4 units (13-78(n))", ["exempt 13-78(n) owner-occupied 1-4"]),
            ("Owner&#8217;s tax bill goes to the building, 1 to 4 units (13-78(n))", ["exempt 13-78(n) owner's bill goes to the building"]),
            ("Small landlord&#8217;s second building, 1 to 4 units, if the owner files proof (13-78(n))", ["exempt 13-78(n) second property", "exempt 13-78(n) second property if the owner lives in the other"]),
            ("New construction (13-78(m))", ["exempt 13-78(m) built 2022+"]), ("Assisted living, if read as an institution (13-78(a))", ["exempt 13-78(a) assisted living"])]
    cell = lambda x, t: f'<td class="n">{N(x)} ({x/t:.1%})</td>' if x else '<td class="n">0</td>'
    hud = "exempt 13-78(j) HUD project-based"; g = lambda E, ks: sum(E["by_class"].get(k, 0) for k in ks); used = [0, 0]
    b.append('<div class="tablewrap"><table><tr><th>Rental homes</th><th class="n">If none of those owners lives there</th><th class="n">If all do</th></tr>')
    def row(lab, x, y): b.append(f'<tr><td>{lab}</td>{cell(x, tt)}{cell(y, lt)}</tr>'); used[0] += x; used[1] += y
    row("Would be covered", tc, lc)
    for lab, ks in ROWS: row("Would be exempt: " + lab, g(T, ks), g(L, ks))
    row("Would be exempt: public and deed-restricted housing, the State&#8217;s count (13-78(i) and (j))", T["subsidized_added"] + g(T, [hud]), L["subsidized_added"] + g(L, [hud]))
    LEFT = ["not settled", "unknown 13-78(j) owner on HUD's list", "homes on a parcel taxed as vacant land"]; row("Not settled by the records", g(T, LEFT), g(L, LEFT))
    assert used == [tt, lt], used
    b.append(f'<tr><td><b>Total</b></td><td class="n"><b>{N(tt)}</b></td><td class="n"><b>{N(lt)}</b></td></tr></table></div>')
    b.append('<p class="cite">Section numbers are the vetoed ordinance&#8217;s, Chapter 13, Article IV, final text. The totals differ because an owner&#8217;s own home is not a rental, and because of the homes for people with special needs.</p>')
    b.append('<p><b>What is left out.</b> This count leaves out homes on tax-exempt land other than public housing (about 1,300 in the Assessor&#8217;s records, mostly college and church property), apartments too new to be in those records, and any check that a home counted as a rental is in fact rented. Together these could move the figure a point or two, more likely down than up.</p>')
    assert round(Z["tax_exempt_not_sorted"], -2) == 1300

    share = f'{100*lc/L["without_subsidized"]:.0f} to {100*tc/T["without_subsidized"]:.0f} percent'
    b.append('<h2 id=by-size>By building size</h2>')
    b.append(f'<p>This table leaves subsidized homes out. The tax records show far fewer homes in many subsidized buildings than the State counts, so those homes cannot be sorted by building size. The covered shares here therefore run higher than the citywide figure: without subsidized homes, the whole city would be {share}. Each range runs from every owner whose tax bill goes to the building living there to none.</p>')
    head = lambda k, extra="": f'<div class="tablewrap"><table><tr><th>{k}</th><th class="n">Would be covered</th><th class="n">Would be exempt, or not settled</th><th class="n">Covered share, subsidized homes left out</th>{extra}</tr>'
    def line3(k, v, extra=""): c, x, cl, xl = v; b.append(f'<tr><td>{k}</td><td class="n">{RG(cl, c)}</td><td class="n">{RG(x, xl)}</td><td class="n">{SH(c, x, cl, xl)}</td>{extra}</tr>')
    b.append(head("Homes in the building"))
    for k in ["1", "2", "3", "4", "5 to 10", "11 to 49", "50 or more"]: line3(k, by_size[k])
    b.append('</table></div>')
    W = ward_shares(); top = max(W, key=lambda w: W[w]["subsidized"]); assert top == 11 and [[o["covered_high"], o["base_high"] - o["covered_high"], o["covered_low"], o["base_low"] - o["covered_low"]] for o in W.values()] == [by_ward[w] for w in W]
    RP = lambda a, b: f"{min(a, b):.0f}&#8211;{max(a, b):.0f}%"
    b.append('<h2 id="by-ward">By ward</h2>')
    b.append(f'<p>This table counts subsidized homes, as the citywide figure does. Ward {top} has {N(W[top]["subsidized"])} of the State&#8217;s {N(Z["state"]["rental"])}, the most of any ward, and the lowest covered share. The next column gives the share with subsidized homes left out.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Would be covered</th><th class="n">Covered share</th><th class="n">Covered share, subsidized homes left out</th><th class="n">Would be exempt, or not settled</th><th class="n">8 Law parcels</th></tr>')
    for w, o in W.items():
        b.append(f'<tr><td>{w}</td><td class="n">{RG(o["covered_low"], o["covered_high"])}</td><td class="n"><b>{RP(o["share_low"], o["share_high"])}</b></td><td class="n">{RP(o["without_low"], o["without_high"])}</td>'
                 f'<td class="n">{RG(o["homes_high"] - o["covered_high"], o["homes_low"] - o["covered_low"])}</td><td class="n">{N(law8[str(w)])}</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">Wards are the City Council wards drawn in 2022, as the City&#8217;s GIS server assigns them to each parcel (layer Parcels_with_Ward_and_Zoning, read Oct. 6, 2026). 8 Law parcels are taxed under the state&#8217;s affordable-housing rule and would be exempt. The roll does not say how many apartments each holds, so that column counts parcels; the subsidized homes in the shares come from the State&#8217;s list. The wards add to the citywide totals. The 4 homes on two developments the State lists as &#8220;Mixed&#8221; are not in its {N(Z["state"]["rental"])} and are not counted.</p>')
    b.append('<h2>By ZIP code</h2>')
    b.append('<p>This table leaves subsidized homes out. About 800 of them stand on parcels with no ZIP code on the roll, too many to give a fair share for each ZIP code.</p>')
    b.append(head("ZIP"))
    shown = [z for z in sorted(by_zip, key=lambda z: -sum(by_zip[z][:2])) if sum(by_zip[z][:2]) >= 100]
    for z in shown: line3(z, by_zip[z])
    b.append('</table></div>')
    b.append(f'<p class="cite">ZIP codes as the 2025 roll records each property&#8217;s location. {N(T["without_subsidized"] - sum(sum(by_zip[z][:2]) for z in shown))} rental homes on parcels with no ZIP code, or an unusual one, on the roll are not shown.</p>')

    import rent_night                     # held additions (Dec 8 night build); off until RELEASE, see rent_night.py
    if rent_night.on(): b.append(rent_night.cfo_section(SITE / "rent-stabilization"))
    big = collections.Counter(r["class"].split(":")[0] for r in csv.DictReader(open(RC / "big_buildings.csv")))
    b.append('<h2>How it was counted</h2>')
    b.append('<ul>'
             '<li>The 2025 property tax roll, from the City&#8217;s open-data portal (dataset 6ub4-iebe, downloaded Sept. 10, 2026), joined to the Assessor&#8217;s parcel database export (provided Sept. 10, 2026) on plat, lot and unit. All 44,062 parcels on the roll are sorted. A residential condominium counts as one home even where the database shows none.</li>'
             '<li>A rental home here is every home in a building, less one where the owner lives there, since the owner&#8217;s own home isn&#8217;t rented. A building taxed as owner-occupied is taken to have its owner living in it.</li>'
             f'<li>Commercial property and tax agreements: {sum(big.values())} buildings listed with five or more homes were sorted one by one; {big["covered"]} are apartments the text would cover, and the others are hotels, nursing homes, assisted living, new, or not settled. Smaller ones are counted as apartments when they are mixed-use or have more than one home on record. '
             'About 1,200 offices, stores and other commercial parcels list a single &#8220;home&#8221; with no bedroom or bath; those are not counted as homes.</li>'
             '<li>At the low end, a building counts as exempt when its owner is a person, not a company or trust by name, and the tax bill is mailed to the same address. If that owner has one other building of one to four homes, it is exempt at the low end too.</li>'
             '<li>A small landlord&#8217;s second building of one to four homes may be exempt when the owner holds no more than two residential properties, lives in one and files proof with the City&#8217;s rent board. This count assumes that every such owner files. If none did, the range would be about 46 to 61 percent. Owners are matched by name, so that test is approximate.</li>'
             '<li>New construction would be exempt for 10 years from its certificate of occupancy, reaching back 5 years from the effective date. Buildings the Assessor dates 2022 or later are counted as exempt, assuming a 2027 effective date; that year field is the database&#8217;s weakest. Had the text taken effect on passage in 2026, buildings from 2021 could be exempt too, about 0.3 of a point.</li>'
             '<li>Subsidized homes: RIHousing&#8217;s Low and Moderate Income Housing count for 2024. Of its homes, 358 are already identified parcel by parcel from HUD&#8217;s list; the rest are added to the total. RIHousing&#8217;s list of buildings includes 15 Providence public housing developments, 2,606 homes. For the ward table, each rental development on that list was matched to parcels by street address or by the organization that owns it, which placed 98 percent of the homes; the rest take the ward of a nearby address or of the development&#8217;s other buildings. About 3,800 of the homes are placed by their owner&#8217;s parcels and not by their own address. By the address on the State&#8217;s list, about 1,160 homes would change ward, and the covered share would move by up to about five points in Wards 4, 7, 12 and 15. Ward 11 is lowest either way. '
             'A few homes on the State&#8217;s list, probably 9 to 14, are also counted here as covered; counting them once would leave both 44 and 59 percent unchanged. One building could move it more. Beneficent House, at 1 Chestnut St., has 180 homes and is run by a nonprofit that says it provides low- and moderate-income housing, but it is on neither the State&#8217;s list nor HUD&#8217;s. It is counted as covered. If all of it were exempt, the range would be 43 to 58 percent.</li>'
             '<li>Not modeled: the 20-year exemption for new projects built with prevailing wages and apprentices; cooperatives; short-term rentals; and student overlay districts, where the vetoed text gives new buildings no exemption.</li></ul>')
    if rent_night.on(): b.append(rent_night.mixed_use_note())
    b.append('<p class="cite">Code and data: <a href="data/coverage-by-parcel.csv">coverage by parcel (CSV)</a>; <a href="data/whole_count.py">whole_count.py</a>, <a href="data/owner_at_home.py">owner_at_home.py</a>, <a href="data/coverage.py">coverage.py</a> and <a href="data/coverage_v2.py">coverage_v2.py</a> (the match to HUD&#8217;s list); the totals, <a href="data/whole_count.json">whole_count.json</a>; subsidized homes by ward, <a href="data/subsidized_wards.csv">subsidized_wards.csv</a>, made by <a href="data/subsidized_wards.py">subsidized_wards.py</a>; the range if no owner files for a second building, <a href="data/second_building.py">second_building.py</a>; the ward lookup, <a href="data/wards.py">wards.py</a> with <a href="data/ward_runs.txt">ward_runs.txt</a>. '
             'The CFO&#8217;s figure and the consultant&#8217;s 60 percent: Boston Globe, Feb. 20, 2026; the City&#8217;s worksheet, records request 26-2542: 14,654 of 33,785 parcels, 43.4 percent. HUD Multifamily Assistance and Section 8 database. '
             'RIHousing: <a href="https://www.rihousing.com/wp-content/uploads/2026/01/Low-mod-2024-Providence-Municipal-Sheet-Final.pdf">its list of Providence buildings, 2024</a>.</p>')
    b.append(foot + '</main>')

    out = SITE / "rent-stabilization"; (out / "data").mkdir(parents=True, exist_ok=True)
    for s in ("coverage_8law.py", "owner_range.json"): (out / "data" / s).unlink(missing_ok=True)          # the count they made is replaced
    for s in ("coverage.py", "coverage_v2.py", "owner_at_home.py", "wards.py", "whole_count.py", "subsidized_wards.py", "second_building.py"):
        (out / "data" / s).write_text((RC / s).read_text().replace("from David Dos Reis", "from the Assessor's office"))
    for s in ("ward_runs.txt", "whole_count.json", "subsidized_wards.csv", "second_building.json"): shutil.copy(RC / s, out / "data" / s)
    # a downloaded row has to say it too: the class is what the vetoed text would do
    SAY = {"covered": "would be covered", "owner may live there": "may be exempt 13-78(n): exempt if the owner lives there, covered if not", "not settled": "not settled by the records",
           "exempt 13-78(m) built 2022+": "may be exempt 13-78(m): built 2022 or later"}
    LAW = lambda c: (SAY.get(c) or ("would be " + c if c.startswith("exempt") else c)) + (" (vetoed text, not in force)" if c in SAY or c.startswith(("exempt", "unknown")) else "")
    with open(out / "data" / "coverage-by-parcel.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("TAX_MAP LEVY_CODE_1 SHORT_DESC HOMES YearBuilt UNDER_THE_VETOED_TEXT COVERED_HOMES_HIGH COVERED_HOMES_LOW WARD".split())
        for r in rows: w.writerow([r[k] for k in ("TAX_MAP", "LEVY_CODE_1", "SHORT_DESC", "HOMES", "YearBuilt")] + [LAW(r["CLASS"])] + [r[E + "_HOMES"] if r[E + "_CLASS"] == COUNTED else 0 for E in ("TOP", "BOTTOM")] + [r["WARD"]])
    (out / "index.html").write_text(page("Rent stabilization coverage — Providence, on the record",
        "The vetoed rent stabilization ordinance would cover about half of Providence's rental homes, counted parcel by parcel. It is not in force.", "../", "".join(b), "rent-stabilization/"))
    import rent_lookup; rent_lookup.render(page, SITE, DATELINE, _src("2025_Property_Tax_Roll_20260910.csv"))
    return {"low": round(100 * lc / lt), "high": round(100 * tc / tt), "covered": tc, "covered_low": lc}
