"""Rent stabilization coverage section for providenceontherecord.org. Rendered from ../rent-coverage
(coverage_v2.py -> merged_v2.csv; coverage_8law.py -> output_8law.txt). Called from build.py:
rent.render(page, e, SITE, DATELINE). Draft by Claude, Oct 6 2026; not published until Liam says deploy.
Left out on purpose: anything from council staff's review (not for quoting) and the Sept 17 call (off the record).
"""
import csv, collections, os, pathlib, re, shutil, sys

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
    o8 = open(RC / "output_8law.txt").read()
    lo = int(re.search(r"low \(CAMA floor\): \+([\d,]+)", o8).group(1).replace(",", ""))
    hi = int(re.search(r"high \(all Providence LIHTC units\): \+([\d,]+)", o8).group(1).replace(",", ""))
    p_lo, p_hi = cov / (tot + hi), cov / (tot + lo)
    N = lambda x: f"{x:,}"; P = lambda x: f"{x*100:.0f}"

    def bucket(n):
        n = int(float(n or 0))
        return "1" if n <= 1 else "2" if n == 2 else "3" if n == 3 else "4" if n == 4 else "5 to 10" if n <= 10 else "11 to 49" if n <= 49 else "50 or more"
    by_size = collections.defaultdict(lambda: [0, 0])
    by_zip = collections.defaultdict(lambda: [0, 0])
    by_ward = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if UNK(r): continue
        k = 0 if r["CLASS_V2"] == "covered" else 1
        by_size[bucket(r["ResidentialUnits"])][k] += u(r)
        z = zips.get(r["TAX_MAP"], "")
        if re.fullmatch(r"029\d\d", z): by_zip[z][k] += u(r)
        w = wards.ward(r["TAX_MAP"])
        if w: by_ward[w][k] += u(r)

    b = [f'<main>{NOTICE}<div class="dateline">{DATELINE}</div>']
    b.append(CORR % ('This page did not say that the ordinance was vetoed on April 17, 2026, and is not in force. It now does. Its count also misread the federal list of '
        'assisted housing: it left out housing for older and disabled tenants, and it mistook Washington Avenue for Washington Street. Corrected, the vetoed text would cover 26,030 rental homes, '
        'not 26,165, or 69.0 percent, not 69.4; it would exempt 11,633, not 11,538; and for 40 the records do not settle it. The range of 60 to 65 percent does not change.'))
    b.append(f'<h1>The Vetoed Rent Stabilization Ordinance Would Reach Roughly 60 to 65 Percent of Providence&#8217;s Rental Homes</h1>')
    b.append('<p class="deck">The City&#8217;s chief financial officer told the Council fewer than 44 percent; the City&#8217;s worksheet, released in November, shows that figure is buildings with two or more homes as a share of all residential buildings, not rental homes. The Council&#8217;s consultant assumed 60 percent. This is a count, parcel by parcel, from the City&#8217;s own property records, against the final text of the ordinance, which the mayor vetoed.</p>')
    b.append('<p class="byline">By Liam Freaney · from the 2025 property tax roll, the Assessor&#8217;s parcel database and HUD&#8217;s subsidized-housing files</p>')
    b.append('<div class="big">'
             f'<div><b>{N(cov)}</b><span>rental units the vetoed text would cover</span></div>'
             f'<div><b>{N(ex)}</b><span>rental units its exemptions would take out</span></div>'
             f'<div><b>{N(lo)}&#8211;{N(hi)}</b><span>more in deed-restricted affordable buildings, also exempt <span class="tag model">MODEL</span></span></div>'
             f'<div><b>{P(p_lo)}&#8211;{P(p_hi)}%</b><span>of rental units would be covered</span></div></div>')

    b.append('<p><a href="lookup/"><b>Would my building be covered? Look up an address &#8594;</b></a></p>')
    b.append('<p><a href="rings/"><b>Three versions of the ordinance, side by side: who is in, who is in the dark, what each costs to run &#8594;</b></a></p>')
    b.append('<h2>The count</h2>')
    b.append(f'<p>The City&#8217;s records place {N(tot)} rental units in residential buildings outside the state&#8217;s 8 Law affordable-housing program. The vetoed text would cover {N(cov)} of them, {cov/tot:.1%}, and exempt {N(ex)}. For the other {N(unk)}, on four parcels, the owner is on HUD&#8217;s list of assisted housing but the address is not, and the records do not settle it. A rental unit here is every unit in a residential building, less one in a building whose owner lives there, since the owner&#8217;s own apartment isn&#8217;t rented.</p>')
    b.append(f'<p>That share leaves out buildings the Assessor taxes under the state&#8217;s affordable-housing rule, known as 8 Law, which the ordinance would also exempt as deed-restricted housing. The roll carries 659 such records, but not how many apartments are in them. Counting the units the Assessor&#8217;s database lists for them adds {N(lo)}; counting every low-income tax-credit unit HUD lists in Providence adds {N(hi)}. With them, the covered share falls to between {p_lo:.1%} and {p_hi:.1%}. The true count has been requested from the Assessor; until it arrives, read the figure as roughly 60 to 65 percent.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Rental units</th><th class="n">Units</th><th class="n">Share</th></tr>')
    b.append(f'<tr><td>Would be covered</td><td class="n">{N(cov)}</td><td class="n">{cov/tot:.1%}</td></tr>')
    for k, lab in LABEL.items():
        b.append(f'<tr><td>Would be exempt: {lab}</td><td class="n">{N(cls[k])}</td><td class="n">{cls[k]/tot:.1%}</td></tr>')
    b.append(f'<tr><td>Not settled: owner on HUD&#8217;s list, address not</td><td class="n">{N(unk)}</td><td class="n">{unk/tot:.1%}</td></tr>')
    b.append(f'<tr><td><b>Total</b></td><td class="n"><b>{N(tot)}</b></td><td class="n"></td></tr></table></div>')
    b.append('<p class="cite">Section numbers are the vetoed ordinance&#8217;s, Chapter 13, Article IV, final text. The 8 Law range is a model: its low end undercounts (the Assessor&#8217;s database lists a median of one unit per 8 Law parcel) and its high end overcounts (some tax-credit projects carry no 8 Law record).</p>')

    b.append('<h2 id=by-size>By building size</h2>')
    b.append(f'<p>The exemptions would fall almost entirely on small buildings. Apartment buildings of five units or more would be covered unless they are new or federally assisted. The {N(unk)} units not settled are left out of this table and the two after it.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Units in the building</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th></tr>')
    for k in ["1", "2", "3", "4", "5 to 10", "11 to 49", "50 or more"]:
        c, x = by_size[k]
        if c + x: b.append(f'<tr><td>{k}</td><td class="n">{N(c)}</td><td class="n">{N(x)}</td><td class="n">{c/(c+x):.0%}</td></tr>')
    b.append('</table></div>')

    b.append('<h2>By ward</h2>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th><th class="n">8 Law parcels</th></tr>')
    for w in sorted(by_ward):
        c, x = by_ward[w]
        b.append(f'<tr><td>{w}</td><td class="n">{N(c)}</td><td class="n">{N(x)}</td><td class="n">{c/(c+x):.0%}</td><td class="n">{N(law8[w])}</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">Wards are the City Council wards drawn in 2022, as the City&#8217;s GIS server assigns them to each parcel (layer Parcels_with_Ward_and_Zoning, read Oct. 6, 2026); all {N(sum(sum(v) for v in by_ward.values()))} rental units in the table place in a ward. 8 Law parcels are the {N(len(seen8))} distinct parcels behind the roll&#8217;s {N(n8)} records taxed under the state&#8217;s affordable-housing rule, which would also be exempt; the roll does not say how many apartments each holds, so they are counted as parcels, not units, and are not in the covered share.</p>')

    b.append('<h2>By ZIP code</h2>')
    b.append('<div class="tablewrap"><table><tr><th>ZIP</th><th class="n">Would be covered</th><th class="n">Would be exempt</th><th class="n">Covered share</th></tr>')
    for z in sorted(by_zip, key=lambda z: -sum(by_zip[z])):
        c, x = by_zip[z]
        if c + x >= 100: b.append(f'<tr><td>{z}</td><td class="n">{N(c)}</td><td class="n">{N(x)}</td><td class="n">{c/(c+x):.0%}</td></tr>')
    b.append('</table></div>')
    left = sum(sum(v) for v in by_ward.values()) - sum(sum(v) for v in by_zip.values() if sum(v) >= 100)
    b.append(f'<p class="cite">ZIP codes as the 2025 roll records each property&#8217;s location. {N(left)} rental homes on parcels with no ZIP code, or an unusual one, on the roll are not shown. 8 Law buildings are not in this table or the one by building size.</p>')

    import rent_night                     # held additions (Dec 8 night build); off until RELEASE, see rent_night.py
    if rent_night.on(): b.append(rent_night.cfo_section(SITE / "rent-stabilization"))
    b.append('<h2>How it was counted</h2>')
    b.append('<ul>'
             '<li>The 2025 property tax roll, from the City&#8217;s open-data portal (dataset 6ub4-iebe, downloaded Sept. 10, 2026), joined to the Assessor&#8217;s parcel database export (provided Sept. 10, 2026) on plat, lot and unit. 96 percent of residential parcels match; the rest, mostly condominiums, are left out of both counts.</li>'
             '<li>Residential parcels are the roll&#8217;s owner-occupied and non-owner-occupied residential and apartment levy codes, excluding vacant land. The levy code carries the City&#8217;s own determination of whether the owner lives there.</li>'
             '<li>Owner-occupied buildings of 1 to 4 units would be exempt, as would a small landlord&#8217;s second building of 1 to 4 units when the owner holds no more than two parcels and lives in one. Owners are matched by name, so that test is approximate.</li>'
             '<li>New construction would be exempt for 10 years from its certificate of occupancy, reaching back 5 years from the effective date. Assuming the ordinance takes effect in 2027, buildings the Assessor dates 2022 or later are counted as exempt; that year field is the database&#8217;s weakest.</li>'
             f'<li>Federally assisted buildings are matched to the 69 Providence properties in HUD&#8217;s Multifamily Assistance and Section 8 database, 202/811 housing for older and disabled tenants included. The full street address has to agree, or the owner and the number of homes. That takes out {n_hud} parcels; most of the rest of HUD&#8217;s list is taxed under 8 Law and counted there. For four parcels only the owner agrees, and they are counted as neither. State subsidies, and federal ones outside that database, are not matched.</li>'
             '<li>Not modeled: the 20-year exemption for new projects built with prevailing wages and apprentices; state subsidy programs; and student overlay districts, where the vetoed text gives new buildings no exemption.</li></ul>')
    if rent_night.on(): b.append(rent_night.mixed_use_note())
    b.append('<p class="cite">Code and data: <a href="data/coverage-by-parcel.csv">coverage by parcel (CSV)</a>; the scripts that produce it, <a href="data/coverage.py">coverage.py</a>, <a href="data/coverage_v2.py">coverage_v2.py</a> and <a href="data/coverage_8law.py">coverage_8law.py</a>; the ward lookup, <a href="data/wards.py">wards.py</a> with <a href="data/ward_runs.txt">ward_runs.txt</a>. The CFO&#8217;s figure and the consultant&#8217;s 60 percent: Boston Globe, Feb. 20, 2026; the City&#8217;s worksheet, records request 26-2542: 14,654 of 33,785 parcels, 43.4 percent. HUD Multifamily Assistance and Section 8 database; HUD Low-Income Housing Tax Credit database, placed in service through 2024.</p>')
    b.append('</main>')

    out = SITE / "rent-stabilization"; (out / "data").mkdir(parents=True, exist_ok=True)
    for s in ("coverage.py", "coverage_v2.py", "coverage_8law.py", "wards.py"):
        (out / "data" / s).write_text((RC / s).read_text().replace("from David Dos Reis", "from the Assessor's office"))
    shutil.copy(RC / "ward_runs.txt", out / "data" / "ward_runs.txt")
    # a downloaded row has to say it too: the class is what the vetoed text would do
    IF_LAW = lambda c: (c.replace("covered", "would be covered") if c == "covered" else "would be " + c if c.startswith("exempt") else c) + ("" if c.startswith("no CAMA") else " (vetoed text, not in force)")
    cols = ["TAX_MAP", "LEVY_CODE_1", "SHORT_DESC", "OWNER_TYPE", "ResidentialUnits", "YearBuilt", "RENTAL_UNITS", "CLASS_V2"]
    with open(out / "data" / "coverage-by-parcel.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols + ["WARD"])
        for r in csv.DictReader(open(RC / "merged_v2.csv")): w.writerow([IF_LAW(r[c]) if c == "CLASS_V2" else r[c] for c in cols] + [wards.ward(r["TAX_MAP"]) or ""])
    (out / "index.html").write_text(page("Rent stabilization coverage — Providence, on the record",
        "How many of Providence's rental homes the vetoed rent stabilization ordinance would cover, counted parcel by parcel. It is not in force.", "../", "".join(b), "rent-stabilization/"))
    import rent_lookup; rent_lookup.render(page, SITE, DATELINE, _src("2025_Property_Tax_Roll_20260910.csv"))
    return {"low": round(p_lo * 100), "high": round(p_hi * 100), "covered": cov}
