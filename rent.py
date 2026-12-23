"""Rent stabilization coverage section for providenceontherecord.org. Rendered from ../rent-coverage
(coverage_v2.py -> merged_v2.csv; coverage_8law.py -> output_8law.txt). Called from build.py:
rent.render(page, e, SITE, DATELINE). Draft by Claude, Oct 6 2026; not published until Liam says deploy.
Left out on purpose: anything from council staff's review (not for quoting) and the Sept 17 call (off the record).
"""
import csv, collections, json, os, pathlib, re, shutil, sys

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
CORR = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: %s</p>'
LABEL = {"exempt 13-78(n) owner-occupied 1-4": "Owner lives in the building, 1 to 4 units (13-78(n))",
         "exempt 13-78(n) second property": "Small landlord&#8217;s second building, 1 to 4 units (13-78(n))",
         "exempt 13-78(j) HUD project-based": "Federally assisted housing on HUD&#8217;s list (13-78(j))",
         "exempt 13-78(m) built 2022+": "New construction (13-78(m))"}

def render(page, e, SITE, DATELINE):
    DATELINE = "PROVIDENCE · UPDATED DEC. 23, 2026"
    rows = [r for r in csv.DictReader(open(RC / "merged_v2.csv")) if r["CAMA_MATCH"] == "Y"]
    zips = {}; law8 = collections.Counter(); seen8 = set(); n8 = 0
    for r in csv.DictReader(open(_src("2025_Property_Tax_Roll_20260910.csv"), encoding="utf-8-sig", errors="replace")):
        zips.setdefault(r["TAX_MAP"], (r["ZIP_POSTAL"] or "")[:5])
        n8 += r["LEVY_CODE_1"] == "8LAW"
        if r["LEVY_CODE_1"] == "8LAW" and r["TAX_MAP"] not in seen8:
            seen8.add(r["TAX_MAP"]); law8[wards.ward(r["TAX_MAP"])] += 1
    u = lambda r: int(float(r["RENTAL_UNITS"] or 0))
    cls = collections.Counter()
    for r in rows: cls[r["CLASS_V2"]] += u(r)
    UNK = lambda r: r["CLASS_V2"].startswith("unknown")          # the owner is on HUD's list, the address is not: neither covered nor exempt
    cov = cls["covered"]; tot = sum(cls.values()); unk = sum(u(r) for r in rows if UNK(r)); ex = tot - cov - unk
    n_unk = sum(1 for r in rows if UNK(r) and u(r)); n_hud = sum(1 for r in rows if r["CLASS_V2"] == "exempt 13-78(j) HUD project-based")
    assert (cov, ex, unk, tot, n_unk, n_hud) == (26030, 11633, 40, 37703, 4, 11), (cov, ex, unk, tot, n_unk, n_hud)      # the correction names these
    # The text's test is where the owner lives, not the tax code (Dec 23 2026; ../rent-coverage/owner_at_home.py): two ends, and an estimate between them
    G = json.load(open(RC / "owner_range.json")); HOME = {r["TAX_MAP"]: r["CLASS_V2"] for r in csv.DictReader(open(RC / "owner_at_home.csv"))}
    LO = lambda r: ("exempt", u(r) - 1) if r["TAX_MAP"] in HOME else (r["CLASS_V2"], u(r))          # if every one of those owners lives there: exempt, and the owner's own home is no rental
    A = G["all"]; hb, hh = G["buildings"], G["homes"]; gone = collections.Counter(HOME.values())
    cov_lo = sum(LO(r)[1] for r in rows if LO(r)[0] == "covered"); tot_lo = sum(LO(r)[1] for r in rows); ex_lo = tot_lo - cov_lo - unk
    assert (cov_lo, tot_lo, hb, hh) == (A["covered"], A["rental_homes"], 5033, 8371) == (17659, 32319, hb, hh), (cov_lo, tot_lo, hb, hh)
    E1, E2 = G["estimate"]          # the 2020 share by owners who are people, and by every owner
    assert 50 <= min(E1["pct_with_8law"] + E2["pct_with_8law"]) and max(E1["pct_with_8law"] + E2["pct_with_8law"]) <= 60, "the estimate has left 50 to 60"
    RG = lambda a, b, f="{:,}": f.format(a) if f.format(a) == f.format(b) else f"{f.format(min(a, b))}&#8211;{f.format(max(a, b))}"
    SH = lambda c, x, cl, xl: f"{c/(c+x):.0%}" if f"{c/(c+x):.0%}" == f"{cl/(cl+xl):.0%}" else f"{100*cl/(cl+xl):.0f}&#8211;{c/(c+x):.0%}"
    o8 = open(RC / "output_8law.txt").read()
    lo = int(re.search(r"low \(CAMA floor\): \+([\d,]+)", o8).group(1).replace(",", ""))
    hi = int(re.search(r"high \(all Providence LIHTC units\): \+([\d,]+)", o8).group(1).replace(",", ""))
    p_lo, p_hi = cov / (tot + hi), cov / (tot + lo); q_lo, q_hi = cov_lo / (tot_lo + hi), cov_lo / (tot_lo + lo)
    N = lambda x: f"{x:,}"; P = lambda x: f"{x*100:.0f}"

    def bucket(n):
        n = int(float(n or 0))
        return "1" if n <= 1 else "2" if n == 2 else "3" if n == 3 else "4" if n == 4 else "5 to 10" if n <= 10 else "11 to 49" if n <= 49 else "50 or more"
    by_size, by_zip, by_ward = (collections.defaultdict(lambda: [0, 0, 0, 0]) for _ in range(3))       # covered, exempt; the same if those owners live there
    for r in rows:
        if UNK(r): continue
        k = 0 if r["CLASS_V2"] == "covered" else 1
        k2, u2 = (2 if LO(r)[0] == "covered" else 3), LO(r)[1]
        z = zips.get(r["TAX_MAP"], ""); w = wards.ward(r["TAX_MAP"])
        for t in [by_size[bucket(r["ResidentialUnits"])]] + ([by_zip[z]] if re.fullmatch(r"029\d\d", z) else []) + ([by_ward[w]] if w else []):
            t[k] += u(r); t[k2] += u2

    b = [f'<main>{NOTICE}<div class="dateline">{DATELINE}</div>']
    b.append(CORR % (f'This page said the vetoed text would cover {N(cov)} rental homes, 69 percent, and roughly 60 to 65 percent once affordable buildings taxed under the state&#8217;s 8 Law are counted. '
        f'Those figures are the top of the range, not the middle, and the mistake was this site&#8217;s. The text exempts a building of one to four homes when the owner lives there, whatever tax rate the City bills. This page used the tax rate. '
        f'It counted as covered {N(hh)} homes in {N(hb)} buildings that the City does not tax as owner-occupied but where it mails the owner&#8217;s bill to the building. If every one of those owners lives there, the text would cover {N(cov_lo)}. The corrected figure is a range, {P(q_lo)} to {P(p_hi)} percent, most likely 50 to 60. '
        'The page also did not say at first that the ordinance was vetoed on April 17, 2026, and is not in force, and it misread the federal list of assisted housing: its first count was 26,165.'))
    b.append(f'<h1>The Vetoed Rent Stabilization Ordinance Would Reach {P(q_lo)} to {P(p_hi)} Percent of Providence&#8217;s Rental Homes, Most Likely 50 to 60</h1>')
    b.append('<p class="deck">The City&#8217;s chief financial officer told the Council fewer than 44 percent; the City&#8217;s worksheet, released in November, shows that figure is buildings with two or more homes as a share of all residential buildings, not rental homes. The Council&#8217;s consultant assumed 60 percent. This is a count, parcel by parcel, from the City&#8217;s own property records, against the final text of the ordinance, which the mayor vetoed.</p>')
    b.append('<p class="byline">By Liam Freaney · from the 2025 property tax roll, the Assessor&#8217;s parcel database and HUD&#8217;s subsidized-housing files</p>')
    b.append('<div class="big">'
             f'<div><b>{RG(cov_lo, cov)}</b><span>rental units the vetoed text would cover, depending on how many owners live in their buildings</span></div>'
             f'<div><b>{RG(ex, ex_lo)}</b><span>rental units its exemptions would take out</span></div>'
             f'<div><b>{N(lo)}&#8211;{N(hi)}</b><span>more in deed-restricted affordable buildings, also exempt <span class="tag model">MODEL</span></span></div>'
             f'<div><b>{P(q_lo)}&#8211;{P(p_hi)}%</b><span>of rental units would be covered; most likely 50 to 60 <span class="tag model">MODEL</span></span></div></div>')

    b.append('<p><a href="lookup/"><b>Would my building be covered? Look up an address &#8594;</b></a></p>')
    b.append('<p><a href="rings/"><b>Three versions of the ordinance, side by side: who is in, who is in the dark, what each costs to run &#8594;</b></a></p>')
    b.append('<h2>The count</h2>')
    b.append(f'<p>The vetoed text would cover between {N(cov_lo)} and {N(cov)} rental homes, {cov_lo/tot_lo:.1%} to {cov/tot:.1%} of those outside the state&#8217;s 8 Law affordable-housing program. The range is about one question: who lives where. '
             'The text exempts a building of one to four homes when the owner lives in one as a principal residence, at least 185 days a year. It does not ask which tax rate the owner pays.</p>')
    b.append(f'<p><b>The top.</b> Take the City&#8217;s owner-occupied tax rate as the test, and its records place {N(tot)} rental units: {N(cov)} covered and {N(ex)} exempt. For the other {N(unk)}, on four parcels, the owner is on HUD&#8217;s list of assisted housing but the address is not, and the records do not settle it. '
             'A rental unit here is every unit in a residential building, less one in a building whose owner lives there, since the owner&#8217;s own apartment isn&#8217;t rented.</p>')
    b.append(f'<p><b>The bottom.</b> Of the {N(cov)}, {N(hh)} are in {N(hb)} buildings of one to four homes that the City does not tax as owner-occupied, although it mails the owner&#8217;s bill to the building itself. An owner who lives there may never have applied for the lower rate, or bought too recently to have it. '
             f'An owner who does not may still get mail there. No record the City publishes says which. If every one of them lives there, the text would cover {N(cov_lo)} of {N(tot_lo)}.</p>')
    b.append(f'<p><b>In between.</b> The best estimate is about {min(E1["pct"], E2["pct"]):.0f} to {max(E1["pct"], E2["pct"]):.0f} percent <span class="tag model">MODEL</span>. It is an inference, not a count. The 2020 Census counted {N(G["census_2020"])} owner-occupied homes in Providence; the City&#8217;s 2020 roll taxed {N(G["coded_2020"])} as owner-occupied. '
             f'The gap, about 2,400, is a little over half of the 4,000 or so buildings of this kind on that roll. The estimate assumes that the missing owners live in those buildings, and that the same share of owners do on the 2025 roll. That compares 2020 with 2025: the group has grown since, to {N(G["group_buildings"])}, and the share may have changed. So 50 to 60 is a judgment, not a measurement: the comparison moves by several points if the parcels the City taxes as owner-occupied hold slightly more or fewer than one owner household each.</p>')
    b.append(f'<p><b>With 8 Law.</b> All of that leaves out buildings the Assessor taxes under the state&#8217;s affordable-housing rule, known as 8 Law, which the ordinance would also exempt as deed-restricted housing. The roll carries 659 such records, but not how many apartments are in them. Counting the units the Assessor&#8217;s database lists for them adds {N(lo)}; counting every low-income tax-credit unit HUD lists in Providence adds {N(hi)}. '
             f'With them, the covered share runs from {q_lo:.1%} to {q_hi:.1%} if every one of those owners lives there, and from {p_lo:.1%} to {p_hi:.1%} if none does. The estimate in between comes to {min(E1["pct_with_8law"][0], E2["pct_with_8law"][0]):.0f} to {max(E1["pct_with_8law"][1], E2["pct_with_8law"][1]):.0f} percent. The true number of 8 Law apartments has been requested from the Assessor; until it arrives, read the figure as {P(q_lo)} to {P(p_hi)} percent, most likely 50 to 60.</p>')
    cell = lambda c, t: f'<td class="n">{N(c)} ({c/t:.1%})</td>'
    low = lambda k: cls[k] - gone[k]                              # one home fewer in each: the owner's own
    b.append(f'<div class="tablewrap"><table><tr><th>Rental units</th><th class="n">If none of those owners lives there</th><th class="n">If all do</th></tr>')
    b.append(f'<tr><td>Would be covered</td>{cell(cov, tot)}{cell(cov_lo, tot_lo)}</tr>')
    for k, lab in LABEL.items():
        b.append(f'<tr><td>Would be exempt: {lab}</td>{cell(cls[k], tot)}{cell(low(k), tot_lo)}</tr>')
        if "owner-occupied" in k: b.append(f'<tr><td>Would be exempt: owner&#8217;s tax bill goes to the building, 1 to 4 units (13-78(n))</td><td class="n">0</td>{cell(hh - hb, tot_lo)}</tr>')
    b.append(f'<tr><td>Not settled: owner on HUD&#8217;s list, address not</td>{cell(unk, tot)}{cell(unk, tot_lo)}</tr>')
    assert cov_lo + sum(low(k) for k in LABEL) + hh - hb + unk == tot_lo
    b.append(f'<tr><td><b>Total</b></td><td class="n"><b>{N(tot)}</b></td><td class="n"><b>{N(tot_lo)}</b></td></tr></table></div>')
    b.append('<p class="cite">Section numbers are the vetoed ordinance&#8217;s, Chapter 13, Article IV, final text. The 8 Law range is a model: its low end undercounts (the Assessor&#8217;s database lists a median of one unit per 8 Law parcel) and its high end overcounts (some tax-credit projects carry no 8 Law record).</p>')

    b.append('<h2 id=by-size>By building size</h2>')
    b.append(f'<p>The exemptions would fall almost entirely on small buildings. Apartment buildings of five units or more would be covered unless they are new or federally assisted. The {N(unk)} units not settled are left out of this table and the two after it. Where a cell is a range, it runs from every owner whose tax bill goes to the building living there to none.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Units in the building</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th></tr>')
    for k in ["1", "2", "3", "4", "5 to 10", "11 to 49", "50 or more"]:
        c, x, cl, xl = by_size[k]
        if c + x: b.append(f'<tr><td>{k}</td><td class="n">{RG(cl, c)}</td><td class="n">{RG(x, xl)}</td><td class="n">{SH(c, x, cl, xl)}</td></tr>')
    b.append('</table></div>')

    b.append('<h2>By ward</h2>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th><th class="n">8 Law parcels</th></tr>')
    for w in sorted(by_ward):
        c, x, cl, xl = by_ward[w]
        b.append(f'<tr><td>{w}</td><td class="n">{RG(cl, c)}</td><td class="n">{RG(x, xl)}</td><td class="n">{SH(c, x, cl, xl)}</td><td class="n">{N(law8[w])}</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">Wards are the City Council wards drawn in 2022, as the City&#8217;s GIS server assigns them to each parcel (layer Parcels_with_Ward_and_Zoning, read Oct. 6, 2026); all {N(sum(sum(v[:2]) for v in by_ward.values()))} rental units in the table place in a ward. 8 Law parcels are the {N(len(seen8))} distinct parcels behind the roll&#8217;s {N(n8)} records taxed under the state&#8217;s affordable-housing rule, which would also be exempt; the roll does not say how many apartments each holds, so they are counted as parcels, not units, and are not in the covered share.</p>')

    b.append('<h2>By ZIP code</h2>')
    b.append('<div class="tablewrap"><table><tr><th>ZIP</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th></tr>')
    for z in sorted(by_zip, key=lambda z: -sum(by_zip[z][:2])):
        c, x, cl, xl = by_zip[z]
        if c + x >= 100: b.append(f'<tr><td>{z}</td><td class="n">{RG(cl, c)}</td><td class="n">{RG(x, xl)}</td><td class="n">{SH(c, x, cl, xl)}</td></tr>')
    b.append('</table></div>')
    left = sum(sum(v[:2]) for v in by_ward.values()) - sum(sum(v[:2]) for v in by_zip.values() if sum(v[:2]) >= 100)
    b.append(f'<p class="cite">ZIP codes as the 2025 roll records each property&#8217;s location. {N(left)} rental homes on parcels with no ZIP code, or an unusual one, on the roll are not shown. 8 Law buildings are not in this table or the one by building size.</p>')

    import rent_night                     # held additions (Dec 8 night build); off until RELEASE, see rent_night.py
    if rent_night.on(): b.append(rent_night.cfo_section(SITE / "rent-stabilization"))
    b.append('<h2>How it was counted</h2>')
    b.append('<ul>'
             '<li>The 2025 property tax roll, from the City&#8217;s open-data portal (dataset 6ub4-iebe, downloaded Sept. 10, 2026), joined to the Assessor&#8217;s parcel database export (provided Sept. 10, 2026) on plat, lot and unit. 96 percent of residential parcels match; the rest, mostly condominiums, are left out of both counts.</li>'
             '<li>Residential parcels are the roll&#8217;s owner-occupied and non-owner-occupied residential and apartment levy codes, excluding vacant land. The owner-occupied code is a lower tax rate; it says which rate the City bills, and the vetoed text does not mention it. A building without the code is counted as covered at the top of the range.</li>'
             f'<li>At the bottom of the range, {N(G["group_buildings"])} buildings of 1 to 4 units without the code are counted as exempt because the owner, a person and not a company, has the tax bill mailed to the same address. {N(hb)} of them were covered at the top; the rest were already exempt another way. The owner&#8217;s own home in each stops counting as a rental.</li>'
             '<li>The estimate between the ends: 2020 Census, table H4, Providence city, against the residential parcels at the owner-occupied code on the 2020 roll. Counting only owners who are people, the gap is 59 percent of the buildings of this kind on that roll; counting companies and trusts too, 54 percent.</li>'
             '<li>Buildings of 1 to 4 units whose owner lives there would be exempt, as would a small landlord&#8217;s second building of 1 to 4 units when the owner holds no more than two parcels and lives in one. Owners are matched by name, so that test is approximate.</li>'
             '<li>New construction would be exempt for 10 years from its certificate of occupancy, reaching back 5 years from the effective date. Assuming the ordinance takes effect in 2027, buildings the Assessor dates 2022 or later are counted as exempt; that year field is the database&#8217;s weakest.</li>'
             f'<li>Federally assisted buildings are matched to the 69 Providence properties in HUD&#8217;s Multifamily Assistance and Section 8 database, 202/811 housing for older and disabled tenants included. The full street address has to agree, or the owner and the number of homes. That takes out {n_hud} parcels; most of the rest of HUD&#8217;s list is taxed under 8 Law and counted there. For four parcels only the owner agrees, and they are counted as neither. State subsidies, and federal ones outside that database, are not matched.</li>'
             '<li>Not modeled: the 20-year exemption for new projects built with prevailing wages and apprentices; state subsidy programs; and student overlay districts, where the vetoed text gives new buildings no exemption.</li></ul>')
    if rent_night.on(): b.append(rent_night.mixed_use_note())
    b.append('<p class="cite">Code and data: <a href="data/coverage-by-parcel.csv">coverage by parcel (CSV)</a>; the scripts that produce it, <a href="data/coverage.py">coverage.py</a>, <a href="data/coverage_v2.py">coverage_v2.py</a>, <a href="data/coverage_8law.py">coverage_8law.py</a> and <a href="data/owner_at_home.py">owner_at_home.py</a>; the range, <a href="data/owner_range.json">owner_range.json</a>; the ward lookup, <a href="data/wards.py">wards.py</a> with <a href="data/ward_runs.txt">ward_runs.txt</a>. The CFO&#8217;s figure and the consultant&#8217;s 60 percent: Boston Globe, Feb. 20, 2026; the City&#8217;s worksheet, records request 26-2542: 14,654 of 33,785 parcels, 43.4 percent. HUD Multifamily Assistance and Section 8 database; HUD Low-Income Housing Tax Credit database, placed in service through 2024.</p>')
    b.append('</main>')

    out = SITE / "rent-stabilization"; (out / "data").mkdir(parents=True, exist_ok=True)
    for s in ("coverage.py", "coverage_v2.py", "coverage_8law.py", "owner_at_home.py", "wards.py"):
        (out / "data" / s).write_text((RC / s).read_text().replace("from David Dos Reis", "from the Assessor's office"))
    shutil.copy(RC / "ward_runs.txt", out / "data" / "ward_runs.txt"); shutil.copy(RC / "owner_range.json", out / "data" / "owner_range.json")
    # a downloaded row has to say it too: the class is what the vetoed text would do
    IF_LAW = lambda c: (c.replace("covered", "would be covered") if c == "covered" else "would be " + c if c.startswith("exempt") else c) + ("" if c.startswith("no CAMA") else " (vetoed text, not in force)")
    MAY = "may be exempt 13-78(n): exempt if the owner lives there, covered if not (vetoed text, not in force)"
    cols = ["TAX_MAP", "LEVY_CODE_1", "SHORT_DESC", "OWNER_TYPE", "ResidentialUnits", "YearBuilt", "RENTAL_UNITS", "CLASS_V2"]
    with open(out / "data" / "coverage-by-parcel.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols + ["WARD"])
        for r in csv.DictReader(open(RC / "merged_v2.csv")): w.writerow([(MAY if r[c] == "covered" and r["TAX_MAP"] in HOME else IF_LAW(r[c])) if c == "CLASS_V2" else r[c] for c in cols] + [wards.ward(r["TAX_MAP"]) or ""])
    (out / "index.html").write_text(page("Rent stabilization coverage — Providence, on the record",
        "How many of Providence's rental homes the vetoed rent stabilization ordinance would cover, counted parcel by parcel. It is not in force.", "../", "".join(b), "rent-stabilization/"))
    import rent_lookup; rent_lookup.render(page, SITE, DATELINE, _src("2025_Property_Tax_Roll_20260910.csv"), P(q_lo), P(p_hi))
    return {"low": round(q_lo * 100), "high": round(p_hi * 100), "covered": cov, "covered_low": cov_lo}
