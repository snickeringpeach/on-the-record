"""Providence by ward: the site's records cut by the 15 City Council wards (2022 lines).
Reads ../wards/wards.json (build_wards.py). Draft by Claude, Oct 6 2026.
Corrected Dec 23 2026 (x-bike-wards-fix; plan/cold65/audit-bike-wards/AUDIT.md).
Tax-sale figures are counts only; owner names never appear. Nothing from council staff or the Sept 17 call.
"""
import csv, json, pathlib, shutil, sys
import rent, year_turn
WD = pathlib.Path(__file__).parent.parent / "wards"
TAX = pathlib.Path(__file__).parent / "data/tax-sale-wards.json"
N = lambda x: f"{x:,}"
B = lambda x: f"${x/1e9:.1f} billion" if x >= 1e9 else f"${x/1e6:,.0f} million"

TAXSALE = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 24, 2026: '
    'This page gave too few parcels on the City&#8217;s tax-sale lists. Its ward counts for the 2026 list added to 655; they add to 668. Parcels on all three lists, 2024 through 2026, added to 88; there are 97. '
    'The mistake was this site&#8217;s: the program that read the City&#8217;s notices skipped the first listing on each new page, and four more in 2024 that were worded or punctuated differently. '
    'The 2026 count changes in ten wards: Ward 2 (14, now 15), 4 (67, now 68), 5 (47, now 48), 6 (52, now 54), 8 (65, now 67), 9 (29, now 30), 11 (50, now 52), 12 (51, now 52), 14 (46, now 47) and 15 (36, now 37). '
    'The count on all three lists changes in seven: Ward 2 (0, now 1), 5 (4, now 5), 6 (3, now 4), 9 (6, now 7), 10 (11, now 13), 11 (8, now 10) and 15 (5, now 6). '
    'In Ward 15, two of the parcels on the 2026 list are taxed as owner-occupied, not one.</p>')          # data/tax-sale-wards.json; test_wards_tax_sale.py holds these figures to it
UPDATE = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Update, Dec. 24, 2026: '
    'The covered shares on this page now count subsidized homes. The page left them out, and said so, because the State&#8217;s list of them had not been matched to parcels. '
    'With them counted, the ward with the lowest covered share is Ward 11, at 22 to 34 percent. With them left out, it was Ward 8.</p>')          # rent.ward_shares() stops the build if this moves
# One dated note for the page. Its figures are typed: they are the ones it was published with.
NEWEST = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 24, 2026: '
    'The rent figures on this page left out homes in buildings the City taxes as commercial property or under tax agreements, and about 1,100 condominiums. The mistake was this site&#8217;s. They are counted now. '
    'The page also gave the citywide share as 46 to 65 percent, most likely 50 to 60. With subsidized homes fully counted it is about half: 44 to 59 percent.</p>')
CORRECTION = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: '
    'This page did not say that the rent stabilization ordinance was vetoed on April 17, 2026, and is not in force. '
    'Its rent figures were the most the vetoed text could cover, printed as if they were the count, and the mistake was this site&#8217;s. They are ranges now. The low end is what the text would cover if every owner whose tax bill goes to a building of one to four homes lives there; the text exempts those buildings, whatever tax rate the City bills. '
    'The rent figures also misread the federal list of assisted housing, most of all in Ward 14, where the top of the range is 1,692 homes, not 1,798. '
    'In wards 3, 6, 8, 11 and 15 it listed one corner twice, under two names; the corners are now folded together. '
    'It gave no owner for $730 million in exempt property. The owners are named now: RISD, which was missing, is among the three largest in Ward 2. Owners the roll spells more than one way are added together. That puts the Narragansett Bay Commission, on the roll under two names, third in Ward 10, where this page had the City. It also said 311 reports could not yet be placed; this site has counted them by ward since Dec. 7.</p>')

CRASHES = year_turn.NOTE % ('This page gave wrong crash counts for every ward, and the mistake was this site&#8217;s. It placed each crash on ward lines simplified to about 8 meters. '
    'Ward lines mostly run down streets, where the crashes are, so about 1,600 of 45,954 crashes were counted in the wrong ward. They are now placed on the City&#8217;s full lines. '
    'Ward 14 was given 1,150 crashes and has 1,495. Ward 5 was given 1,637 and has 1,411, Ward 6 was given 2,064 and has 2,288, and Ward 4 was given 3,612 and has 3,249. No other ward&#8217;s count moves more than 3 percent. '
    'Most of the counts of deaths and serious injuries, pedestrians and bicycles changed too; in Ward 14, crashes involving a pedestrian go from 25 to 36. '
    'Four of the busiest corners were listed under the wrong ward. So was one school-zone camera, at Hope High School on Olney Street: it is in Ward 3, not Ward 2.')

def new_homes():
    """HELD, Dec 24 2026 (x-housing-wards). New homes by ward, from ../housing/wards-nov9/by-ward.csv; every figure read from the table, the totals held to the housing page's."""
    R = list(csv.DictReader(open(WD.parent / "housing/wards-nov9/by-ward.csv"))); w = {r["ward"]: r for r in R}; T = lambda k: sum(int(r[k]) for r in R)
    if [T(f"{s}_{y}") for s in ("permitted", "finished") for y in range(2023, 2027)] != [754, 631, 781, 653, 369, 475, 699, 738]: raise SystemExit("by-ward.csv does not add up to the housing page's totals")
    n = lambda k, c="finished": int(w[k][c]); CLIFFORD = 249
    two = n("1") + n("11"); low = [n(k) for k in ("3", "5", "7", "9")]
    assert max(low) < min(n(k) for k in w if k not in ("3", "5", "7", "9", "Can't tell")) and n("1") + CLIFFORD > n("11") and n("Can't tell") == 0 and n("Can't tell", "permitted") == 2
    b = ['<h2 id="new-homes">New homes, 2023 to Oct. 1, 2026</h2>']
    b.append(f'<p>Two wards, 1 and 11, have {N(two)} of the {N(T("finished"))} homes finished in Providence from 2023 to Oct. 1, 2026. In Ward 11, two buildings, 99 Stewart St. and 220 Blackstone St., account for {n("11", "finished_two_largest")} of {n("11")}. '
             f'Wards 3, 5, 7 and 9 finished {min(low)} to {max(low)} each.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Homes permitted</th><th class="n">Homes finished</th><th class="n">Finished per 1,000 homes in 2020</th><th class="n">In the largest building</th><th class="n">Made in existing buildings</th></tr>')
    for k in map(str, range(1, 16)):
        b.append(f'<tr><td>{k}</td><td class="n">{n(k, "permitted")}</td><td class="n">{n(k)}</td><td class="n">{float(w[k]["finished_per_1000"]):.0f}</td><td class="n">{n(k, "finished_largest")}</td><td class="n">{n(k, "finished_inside")}</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">The City&#8217;s permit and certificate lists, sent Nov. 9, 2026; 2020 Census. A home can be in both columns. The last two columns count finished homes. Two permitted homes could not be placed. '
             f'Ward 1 leaves out {CLIFFORD} homes at 125 Clifford St., which opened in 2022; with them it has {n("1") + CLIFFORD}. The Housing page counts them in 2023. Demolished homes are not subtracted. Council members do not issue permits. <a href="../housing/">Citywide</a>; <a href="data/new-homes-by-ward.csv">by year</a>.</p>')
    return b

def render(page, e, SITE, DATELINE):
    D = json.load(open(WD / "wards.json"))
    if any(n.startswith("(no owner") for o in D for n, _ in o["top_exempt_owners"]):
        raise SystemExit("../wards/wards.json is from before Dec 23 2026 (unnamed owners, corners listed twice): merge its branch bike-wards into local master")
    # the rent count, both ends: ../rent-coverage/whole_count.py (Dec 24 2026), with the State's subsidized homes by ward (subsidized_wards.py)
    if [o["crashes"] for o in D] != [4995, 1411, 2911, 3249, 1411, 2288, 2658, 3293, 3319, 2899, 4021, 4201, 3639, 1495, 4080]:      # the correction names four of these
        raise SystemExit("../wards/wards.json has other crash counts than the ones corrected in Dec 2026: bring its branch year-turn into local master, or read CRASHES again")
    W = rent.ward_shares()
    TS = {o["ward"]: o for o in json.load(open(TAX))["wards"]}          # Dec 24 2026: these replace the tax-sale counts in ../wards/wards.json, which are short
    if sorted(TS) != list(range(1, 16)): raise SystemExit("data/tax-sale-wards.json does not have the 15 wards")
    for o in D: o.update(TS[o["ward"]])
    at = {o["ward"]: o for o in D}
    for o in D: o.update(rent_covered=0, rent_exempt=0, rent_covered_low=0, rent_exempt_high=0)
    for r in csv.DictReader(open(WD.parent / "rent-coverage/whole_count.csv")):
        if not r["WARD"]: continue
        o = at[int(r["WARD"])]
        o["rent_covered" if r["TOP_CLASS"] == "covered" else "rent_exempt"] += int(r["TOP_HOMES"])
        o["rent_covered_low" if r["BOTTOM_CLASS"] == "covered" else "rent_exempt_high"] += int(r["BOTTOM_HOMES"])
    for o in D:
        x = W[o["ward"]]; assert (o["rent_covered_low"], o["rent_covered"], o["rent_exempt_high"], o["rent_exempt"]) == (x["covered_low"], x["covered_high"], x["base_low"] - x["covered_low"], x["base_high"] - x["covered_high"])
        o.update(subsidized_homes=x["subsidized"], subsidized_special_needs=x["special"], rent_exempt=x["homes_high"] - x["covered_high"], rent_exempt_high=x["homes_low"] - x["covered_low"],
                 rent_share_low=round(x["share_low"], 1), rent_share_high=round(x["share_high"], 1), rent_share_low_without_subsidized=round(x["without_low"], 1), rent_share_high_without_subsidized=round(x["without_high"], 1))
    SH = lambda o: (W[o["ward"]]["share_low"], W[o["ward"]]["share_high"]); NS = lambda o: (W[o["ward"]]["without_low"], W[o["ward"]]["without_high"])
    b = ['<main><div class="dateline">PROVIDENCE · ' + year_turn.UPDATED + '</div>', CRASHES, TAXSALE, UPDATE, NEWEST, CORRECTION]
    b.append('<h1>Providence, Ward by Ward</h1>')
    b.append('<p class="deck">The records on this site, cut along the 15 City Council wards: who the vetoed rent stabilization ordinance would reach, where the crashes are, how much property is exempt from the property tax, and how many parcels are on the tax-sale list.</p>')
    b.append('<p class="byline">From the City&#8217;s 2025 property tax roll and GIS ward lines, RIDOT crash records (request 26-373), the Tax Collector&#8217;s tax-sale lists and the City&#8217;s school-zone camera list</p>')
    b.append('<p class="jump">' + " ".join(f'<a href="#ward-{o["ward"]}">{o["ward"]}</a>' for o in D) + '</p>')
    b.append('<h2>All 15 wards</h2>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Rental units the vetoed ordinance would cover</th><th class="n">Covered share</th><th class="n">Covered share, subsidized homes left out</th>'
             '<th class="n">Crashes 2019&#8211;25</th><th class="n">Crashes with a death or serious injury</th><th class="n">Pedestrian</th><th class="n">Bicycle</th>'
             '<th class="n">Property fully exempt</th><th class="n">On 2026 tax-sale list</th></tr>')
    for o in D:
        rc, rx = o["rent_covered"], o["rent_exempt"]
        b.append(f'<tr><td><a href="#ward-{o["ward"]}">{o["ward"]}</a></td><td class="n">{N(o["rent_covered_low"])}&#8211;{N(rc)}</td><td class="n"><b>{SH(o)[0]:.0f}&#8211;{SH(o)[1]:.0f}%</b></td><td class="n">{NS(o)[0]:.0f}&#8211;{NS(o)[1]:.0f}%</td>'
                 f'<td class="n">{N(o["crashes"])}</td><td class="n">{N(o["ksi"])}</td><td class="n">{N(o["ped"])}</td><td class="n">{N(o["bike"])}</td>'
                 f'<td class="n">{o["full_exempt"]/o["assessed"]:.0%}</td><td class="n">{N(o["tax_sale_2026"])}</td></tr>')
    b.append('</table></div>')
    # ppd_by_year: every report the Providence police filed in RIDOT's extract, whatever the road or place
    pp = json.load(open(WD.parent / "bulletin/data/crash-hotspots-373/top.json"))["ppd_by_year"]
    b.append(f'<p class="cite">Read the crash columns with care. Providence police filed {N(pp["2025"])} crash reports in the State&#8217;s file for 2025, against {N(pp["2023"])} for 2023. '
             'The drop may be missing reports rather than fewer crashes. And these are counts, not risk: they do not say how many people walk, ride or drive in a ward. A crash on a street between two wards is counted in one of them.</p>')
    b += new_homes()
    for o in D:
        w = o["ward"]; rc, rx = o["rent_covered"], o["rent_exempt"]
        b.append(f'<h2 id="ward-{w}">Ward {w}</h2><ul>')
        sub = (f'With the ward&#8217;s {N(o["subsidized_homes"])} subsidized homes left out, the share would be {NS(o)[0]:.0f} to {NS(o)[1]:.0f} percent.' if o["subsidized_homes"] else 'The State lists no subsidized rental homes in the ward.')
        b.append(f'<li><b>Rent stabilization.</b> The vetoed ordinance, which is not in force, would cover between {N(o["rent_covered_low"])} and {N(rc)} of the ward&#8217;s rental homes, {SH(o)[0]:.0f} to {SH(o)[1]:.0f} percent, depending on how many owners live in their buildings. {sub} <a href="../rent-stabilization/">How it was counted</a>.</li>')
        c = "; ".join(f'{x[1].title().replace(" @ ", " at ")} ({N(x[0])})' for x in o["top_corners"])
        b.append(f'<li><b>Crashes.</b> Police reported {N(o["crashes"])} crashes off the highways from 2019 through 2025: {N(o["ksi"])} killed or seriously hurt someone, {N(o["ped"])} involved a pedestrian, {N(o["bike"])} a bicycle. Corners with the most crashes within 40 meters: {c}.</li>')
        own = "; ".join(f'{n} ({B(v)})' for n, v in o["top_exempt_owners"])
        b.append(f'<li><b>Untaxed property.</b> {B(o["full_exempt"])} of the ward&#8217;s {B(o["assessed"])} in assessed property is fully exempt, {o["full_exempt"]/o["assessed"]:.0%}. Largest: {own}. <a href="../off-the-roll/">Off the Roll</a>.</li>')
        b.append(f'<li><b>Tax sale.</b> {N(o["tax_sale_2026"])} parcels on the 2026 list, {N(o["tax_sale_2026_owner_occ"])} of them taxed as owner-occupied; {N(o["tax_sale_all_three"])} {"has" if o["tax_sale_all_three"] == 1 else "have"} been on all three lists, 2024 through 2026.</li>')
        cams = ", ".join(o["cameras"]) if o["cameras"] else "None on the 2022 list"
        b.append(f'<li><b>School-zone speed cameras.</b> {cams}.</li></ul>')
    b.append('<h2>How it was counted</h2><ul>'
             '<li>Wards are the City Council wards drawn in 2022. Parcels take the ward the City&#8217;s GIS server assigns them (layer Parcels_with_Ward_and_Zoning, read Oct. 6, 2026). Crash points and cameras take the ward they fall inside, on the lines of the City&#8217;s 2022 ward layer (read Nov. 4, 2026).</li>'
             '<li>Property: the 2025 tax roll, one record per property ID; 48 of 44,062 have no ward. Fully exempt means the roll&#8217;s E01 levy code. It counts property whose owners make payments to the City instead of taxes, Providence Place among them. Owner names as the roll prints them, with different spellings of one public body or institution added together. 132 fully exempt records, $730 million in all, carry no owner on the 2025 roll; they are named here from the 2026 roll. That newer roll moves the exempt share most in Ward 5, from 16 percent to 23, and by about 2 points or less in any other ward.</li>'
             '<li>Rent: the high end takes the City&#8217;s owner-occupied tax rate as the test of where an owner lives. The low end leaves out homes the records do not settle and counts as exempt every building of one to four homes whose owner, a person, has the tax bill mailed there. The covered shares count public and deed-restricted housing, which the text would exempt: the 10,165 rental homes on the State&#8217;s list, matched to parcels by address or by the organization that owns them. The high end leaves out 702 of them, homes for people with special needs. Citywide the share is 44 to 59 percent; with subsidized homes left out, 55 to 71. <a href="../rent-stabilization/#by-ward">More on the count</a>.</li>'
             '<li>Crashes: every crash in RIDOT&#8217;s extract for request 26-373 with a point inside Providence, 2019 through 2025, leaving out interstates, expressways and their ramps. 942 crashes without a point and 84 just outside the ward lines are not placed. Ward lines mostly run down the middle of streets, and about 18 in 100 of these crashes are within 15 meters of a line between two wards; in Ward 9 it is about half. A crash on a boundary street is counted in one ward here, though it belongs to both. Corners come from the 300 street pairs police named most, each counted by the crashes within 40 meters whatever name the report gave; a corner within 80 meters of a higher one is folded into it. Only four corners in that pool are in Ward 5, so a busier one there may be missing.</li>'
             '<li>Tax sale: the Tax Collector&#8217;s published lists for the 2024, 2025 and 2026 sales, joined to the 2025 roll by plat and lot. Each listed parcel is counted once a year; one on the 2026 list has no ward. Owner-occupied means an owner-occupied levy code on that roll. No names are published here.</li>'
             '<li>Cameras: the City&#8217;s 2022 list of 20 school-zone camera sites, 12 placed by address and 8 by the crashes recorded at the listed streets. 8 of the 20 are within 15 meters of a line between two wards. 311 reports are not on this page. They are counted by ward, from the case export the City released, on <a href="../311/vote/">Providence&#8217;s 311 vote, counted</a>.</li></ul>')
    b.append('<p class="cite">Code and data: <a href="data/wards.json">wards.json</a>, <a href="data/build_wards.py">build_wards.py</a>, <a href="data/tax-sale-wards.json">tax-sale counts</a>, <a href="data/ward_lines_2022.geojson">ward lines</a>.</p></main>')
    out = SITE / "wards"; (out / "data").mkdir(parents=True, exist_ok=True)
    for f in ("wards.json", "build_wards.py", "ward_lines_2022.geojson", "ward_polys.txt"): shutil.copy(WD / f, out / "data" / f)
    shutil.copy(WD.parent / "housing/wards-nov9/by-ward.csv", out / "data" / "new-homes-by-ward.csv")
    shutil.copy(TAX, out / "data" / TAX.name)
    # the downloaded rent counts say it too
    (out / "data" / "wards.json").write_text(json.dumps([dict(o, rent_note="rent_covered and rent_exempt: what the vetoed rent stabilization ordinance would do if the City's owner-occupied tax code settles who lives where, the most it could cover; rent_covered_low and rent_exempt_high: if every owner whose tax bill goes to the building lives there. rent_exempt and rent_exempt_high include the State's subsidized rental homes; the high end leaves out homes for people with special needs. The ordinance is not in force") for o in D], indent=1))
    (out / "index.html").write_text(page("Providence, ward by ward — Providence, on the record",
        "Rent coverage, crashes, untaxed property and the tax-sale list for each of Providence's 15 City Council wards.", "../", "".join(b), "wards/"))
    sh = sorted(D, key=lambda o: sum(SH(o)))
    pc = lambda o: f"{SH(o)[0]:.0f} to {SH(o)[1]:.0f}"
    return {"hi_ward": sh[-1]["ward"], "hi": pc(sh[-1]), "lo_ward": sh[0]["ward"], "lo": pc(sh[0])}
