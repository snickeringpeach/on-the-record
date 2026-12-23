"""Providence by ward: the site's records cut by the 15 City Council wards (2022 lines).
Reads ../wards/wards.json (build_wards.py). Draft by Claude, Oct 6 2026.
Corrected Dec 23 2026 (x-bike-wards-fix; plan/cold65/audit-bike-wards/AUDIT.md).
Tax-sale figures are counts only; owner names never appear. Nothing from council staff or the Sept 17 call.
"""
import json, pathlib, shutil
WD = pathlib.Path(__file__).parent.parent / "wards"
N = lambda x: f"{x:,}"
B = lambda x: f"${x/1e9:.1f} billion" if x >= 1e9 else f"${x/1e6:,.0f} million"

# One dated note for the page. Its figures are typed: they are the ones it was published with.
CORRECTION = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: '
    'This page did not say that the rent stabilization ordinance was vetoed on April 17, 2026, and is not in force. '
    'Its rent figures also misread the federal list of assisted housing: the covered count changes in wards 3, 4, 8, 9, 10, 11 and 14, most of all in Ward 14, which is 1,692 homes, not 1,798. Four parcels the records do not settle are counted as neither. '
    'In wards 3, 6, 8, 11 and 15 it listed one corner twice, under two names; the corners are now folded together. '
    'It gave no owner for $730 million in exempt property. The owners are named now: RISD, which was missing, is among the three largest in Ward 2. Owners the roll spells more than one way are added together. It also said 311 reports could not yet be placed; this site has counted them by ward since Dec. 7.</p>')

def render(page, e, SITE, DATELINE):
    D = json.load(open(WD / "wards.json"))
    if any(n.startswith("(no owner") for o in D for n, _ in o["top_exempt_owners"]):
        raise SystemExit("../wards/wards.json is from before Dec 23 2026 (unnamed owners, corners listed twice): merge its branch bike-wards into local master")
    b = ['<main><div class="dateline">PROVIDENCE · UPDATED DEC. 23, 2026</div>', CORRECTION]
    b.append('<h1>Providence, Ward by Ward</h1>')
    b.append('<p class="deck">The records on this site, cut along the 15 City Council wards: who the vetoed rent stabilization ordinance would reach, where the crashes are, how much property is exempt from the property tax, and how many parcels are on the tax-sale list.</p>')
    b.append('<p class="byline">From the City&#8217;s 2025 property tax roll and GIS ward lines, RIDOT crash records (request 26-373), the Tax Collector&#8217;s tax-sale lists and the City&#8217;s school-zone camera list</p>')
    b.append('<p class="jump">' + " ".join(f'<a href="#ward-{o["ward"]}">{o["ward"]}</a>' for o in D) + '</p>')
    b.append('<h2>All 15 wards</h2>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Rental units the vetoed ordinance would cover</th><th class="n">Covered share</th>'
             '<th class="n">Crashes 2019&#8211;25</th><th class="n">Crashes with a death or serious injury</th><th class="n">Pedestrian</th><th class="n">Bicycle</th>'
             '<th class="n">Property fully exempt</th><th class="n">On 2026 tax-sale list</th></tr>')
    for o in D:
        rc, rx = o["rent_covered"], o["rent_exempt"]
        b.append(f'<tr><td><a href="#ward-{o["ward"]}">{o["ward"]}</a></td><td class="n">{N(rc)}</td><td class="n">{rc/(rc+rx):.0%}</td>'
                 f'<td class="n">{N(o["crashes"])}</td><td class="n">{N(o["ksi"])}</td><td class="n">{N(o["ped"])}</td><td class="n">{N(o["bike"])}</td>'
                 f'<td class="n">{o["full_exempt"]/o["assessed"]:.0%}</td><td class="n">{N(o["tax_sale_2026"])}</td></tr>')
    b.append('</table></div>')
    # ppd_by_year: every report the Providence police filed in RIDOT's extract, whatever the road or place
    pp = json.load(open(WD.parent / "bulletin/data/crash-hotspots-373/top.json"))["ppd_by_year"]
    b.append(f'<p class="cite">Read the crash columns with care. Providence police filed {N(pp["2025"])} crash reports in the State&#8217;s file for 2025, against {N(pp["2023"])} for 2023. '
             'The drop may be missing reports rather than fewer crashes. And these are counts, not risk: they do not say how many people walk, ride or drive in a ward.</p>')
    for o in D:
        w = o["ward"]; rc, rx = o["rent_covered"], o["rent_exempt"]
        b.append(f'<h2 id="ward-{w}">Ward {w}</h2><ul>')
        b.append(f'<li><b>Rent stabilization.</b> The vetoed ordinance, which is not in force, would cover {N(rc)} of the ward&#8217;s {N(rc+rx)} rental units, {rc/(rc+rx):.0%}. <a href="../rent-stabilization/">How it was counted</a>.</li>')
        c = "; ".join(f'{x[1].title().replace(" @ ", " at ")} ({N(x[0])})' for x in o["top_corners"])
        b.append(f'<li><b>Crashes.</b> Police reported {N(o["crashes"])} crashes off the highways from 2019 through 2025: {N(o["ksi"])} killed or seriously hurt someone, {N(o["ped"])} involved a pedestrian, {N(o["bike"])} a bicycle. Corners with the most crashes within 40 meters: {c}.</li>')
        own = "; ".join(f'{n} ({B(v)})' for n, v in o["top_exempt_owners"])
        b.append(f'<li><b>Untaxed property.</b> {B(o["full_exempt"])} of the ward&#8217;s {B(o["assessed"])} in assessed property is fully exempt, {o["full_exempt"]/o["assessed"]:.0%}. Largest: {own}. <a href="../off-the-roll/">Off the Roll</a>.</li>')
        b.append(f'<li><b>Tax sale.</b> {N(o["tax_sale_2026"])} parcels on the 2026 list, {N(o["tax_sale_2026_owner_occ"])} of them taxed as owner-occupied; {N(o["tax_sale_all_three"])} {"has" if o["tax_sale_all_three"] == 1 else "have"} been on all three lists, 2024 through 2026.</li>')
        cams = ", ".join(o["cameras"]) if o["cameras"] else "None on the 2022 list"
        b.append(f'<li><b>School-zone speed cameras.</b> {cams}.</li></ul>')
    b.append('<h2>How it was counted</h2><ul>'
             '<li>Wards are the City Council wards drawn in 2022. Parcels take the ward the City&#8217;s GIS server assigns them (layer Parcels_with_Ward_and_Zoning); crash points and cameras take the ward whose line, from the City&#8217;s 2022 ward layer simplified to about 8 meters, they fall inside. Both read Oct. 6, 2026.</li>'
             '<li>Property: the 2025 tax roll, one record per property ID; 48 of 44,062 have no ward. Fully exempt means the roll&#8217;s E01 levy code. It counts property whose owners make payments to the City instead of taxes, Providence Place among them. Owner names as the roll prints them, with different spellings of one public body or institution added together. 132 fully exempt records, $730 million in all, carry no owner on the 2025 roll; they are named here from the 2026 roll. That newer roll moves the exempt share most in Ward 5, from 16 percent to 23, and by about 2 points or less in any other ward.</li>'
             '<li>Rent: covered shares leave out buildings under the State&#8217;s 8 Law, which are affordable housing and exempt. With them the citywide share is 60 to 65 percent, not 69.</li>'
             '<li>Crashes: every crash in RIDOT&#8217;s extract for request 26-373 with a point inside Providence, 2019 through 2025, leaving out interstates, expressways and their ramps. 942 crashes without a point and 202 just outside the simplified lines are not placed. Corners come from the 300 street pairs police named most, each counted by the crashes within 40 meters whatever name the report gave; a corner within 80 meters of a higher one is folded into it. In Ward 14 only five corners are in that pool, so a busier one may be missing.</li>'
             '<li>Tax sale: the Tax Collector&#8217;s published lists for the 2024, 2025 and 2026 sales, joined to the roll by plat and lot. Owner-occupied means an owner-occupied levy code. No names are published here.</li>'
             '<li>Cameras: the City&#8217;s 2022 list of 20 school-zone camera sites, 12 placed by address and 8 by the crashes recorded at the listed streets. 311 reports are not on this page. They are counted by ward, from the case export the City released, on <a href="../311/vote/">Providence&#8217;s 311 vote, counted</a>.</li></ul>')
    b.append('<p class="cite">Code and data: <a href="data/wards.json">wards.json</a>, <a href="data/build_wards.py">build_wards.py</a>, <a href="data/ward_polys.txt">ward lines</a>.</p></main>')
    out = SITE / "wards"; (out / "data").mkdir(parents=True, exist_ok=True)
    for f in ("wards.json", "build_wards.py", "ward_polys.txt"): shutil.copy(WD / f, out / "data" / f)
    # the downloaded rent counts say it too
    (out / "data" / "wards.json").write_text(json.dumps([dict(o, rent_note="rent_covered and rent_exempt: what the vetoed rent stabilization ordinance would do; it is not in force") for o in D], indent=1))
    (out / "index.html").write_text(page("Providence, ward by ward — Providence, on the record",
        "Rent coverage, crashes, untaxed property and the tax-sale list for each of Providence's 15 City Council wards.", "../", "".join(b), "wards/"))
    sh = sorted(D, key=lambda o: o["rent_covered"] / (o["rent_covered"] + o["rent_exempt"]))
    pc = lambda o: round(100 * o["rent_covered"] / (o["rent_covered"] + o["rent_exempt"]))
    return {"hi_ward": sh[-1]["ward"], "hi": pc(sh[-1]), "lo_ward": sh[0]["ward"], "lo": pc(sh[0])}
