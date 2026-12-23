"""Providence in stages: what changes who pays, and when. Stage 1, 2028. B186, Oct 8 2026.
From ../who-pays/cliffs/EVENTS.md, each line checked against its record before it went on the page.
Called from build.py: cliffs.render(page, e, SITE, DATELINE). Not published until Liam says deploy.
Left out on purpose: EVENTS.md's [C] readings (that the stages stack, which stage is 'the real cliff'),
and its own computed $26.8M mall bill (the page uses RI Current's published $24.9M).
Corrected Dec 23 2026 (x-otr-cliffs-2028). The agreements ending in 2028 and 2030 are data/tsa-ends.json, from the Auditor's
fiscal 2026 report. ends() stops the build if that list and the years typed from the same report in ../untaxed disagree. Do not
read ../untaxed/data/tsa-terms.csv here: it is the older, fiscal 2025 report, which still has 122 Fountain Street running to 2028."""
import csv, json, pathlib
U = pathlib.Path(__file__).parent.parent / "untaxed" / "data"
ENDS = pathlib.Path(__file__).parent / "data" / "tsa-ends.json"
WORD = dict(enumerate("zero one two three four five six seven eight nine".split()))
word = lambda n: WORD.get(n, str(n))
# Brown's own agreement (2023 MOA, section II): the date each payment is due. A July 1 payment falls in the fiscal year that starts that day.
MOA = {"2024-08-01": 6e6, "2025-07-01": 6e6, "2026-07-01": 5e6, "2027-07-01": 5e6, "2028-07-01": 4e6, "2029-07-01": 4e6,
       "2030-07-01": 4e6, "2031-07-01": 4e6, "2032-07-01": 4e6, "2033-07-01": 4e6}
assert sum(MOA.values()) == 46e6

def ends(page_list, terms_csv):
    """The page's agreements for 2028 and 2030 must be the ones whose last tax year in the Auditor's report is 2028 or 2030, by lot."""
    if not terms_csv.exists(): raise SystemExit(f"build stopped: cliffs.py checks its agreements against {terms_csv}, which is not there")
    lots = lambda s: tuple(sorted(x.strip() for x in s.split(";") if x.strip()))
    rows = list(csv.DictReader(open(terms_csv)))
    for y in ("2028", "2030"):
        ours = {lots(r["lots"]): r["address"] for r in page_list[y]}
        theirs = {lots(r["lots"]): r["header"] for r in rows if r["last"] == y}
        if len(ours) != len(page_list[y]) or set(ours) != set(theirs):
            raise SystemExit(f"build stopped: /cliffs/ and the Auditor's report disagree on the agreements ending in {y}.\n"
                             f"  only on the page: {[ours[k] for k in ours if k not in theirs]}\n  only in the report: {[theirs[k] for k in theirs if k not in ours]}\n"
                             "Read the exhibit, then correct data/tsa-ends.json (and date a correction on the page) or ../untaxed/data/tsa-terms-fy2026.csv.")
    return page_list["2028"], page_list["2030"]

def render(page, e, SITE, DATELINE):
    col = {r["fy"]: r for r in json.load(open(U / "college-schedule.json"))["rows"]}
    T = json.load(open(ENDS))
    tsa, t30 = ends(T, U / "tsa-terms-fy2026.csv")
    t30 = [r for r in t30 if r.get("ordinance_end", 2030) == 2030]   # the Auditor's table for 161 Gano is a copy of another; its ordinance governs
    ab = sum(r["abated_2024"] for r in tsa)
    M = lambda x: f"${x/1e6:,.1f} million" if x >= 1e6 else f"${x:,.0f}"
    # The correction's figures are the ones it was published with, Dec 23 2026: typed, so a later change to the data cannot rewrite it.
    b = ['<main><div class="dateline">PROVIDENCE · OCT. 8, 2026</div>',
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page said four tax-stabilization agreements end in 2028, abated $1.9 million in tax year 2024, and twenty end in fiscal 2030. The City Internal Auditor&#8217;s fiscal 2026 report lists five that end in 2028, abated $3.3 million that year (350 Eddy Street and 25 Holden Street were missing here; 122 Fountain Street, listed here, had its final year in 2025), and 22 that end in tax year 2030. One of those, 161 Gano Street, runs through 2034 under its ordinance, so the count here is 21. This page also put the drop in Brown&#8217;s own payment in fiscal 2028; its agreement dates it July 1, 2028, which is fiscal 2029.</p>',
         '<h1>2028: The Mall Agreement Ends, Every Assessment Resets, and Two Institutional Payments Change</h1>',
         '<p class="deck">The events that change who pays for Providence arrive on dates, not on a smooth curve. This page lists them by stage, starting with the nearest. Each line names its record.</p>',
         '<p class="byline">By Liam Freaney · from the City&#8217;s agreements, the Internal Auditor&#8217;s tax-stabilization report, state law and published reporting</p>',
         '<h2>Stage 1: 2028</h2>',
         '<div class="tablewrap"><table><tr><th>What</th><th>When</th><th>What it moves</th><th>Record</th></tr>']
    rows = [
        ("Providence Place&#8217;s tax agreement ends", "2028",
         "The 30-year agreement expires. The mall pays $500,000 a year in City property tax; at fiscal 2026 commercial rates its $730.8 million assessment would bill about $24.9 million. It sold this year for $133 million; the buyer&#8217;s bid did not depend on a new tax deal.",
         '<a href="https://rhodeislandcurrent.com/2026/04/30/providence-place-in-line-for-a-makeover-under-133m-sale-and-maybe-a-costco/">Rhode Island Current, Apr. 30, 2026</a>'),
        ("Citywide revaluation", "Values as of Dec. 31, 2027; likely first billed in fiscal 2029",
         "Every assessment resets, the mall&#8217;s included. The City contracted Vision Government Solutions for the full revaluation at $2,044,000.",
         '<a href="https://ProvidenceRI.IQM2.com/Citizens/Detail_Meeting.aspx?ID=15735">Board of Contract and Supply, Oct. 5, 2026, item #53977</a>'),
        ("Brown University Health: the payment agreement runs out", "No payment scheduled after fiscal 2026",
         "The 2024 agreement pays $1.5 million: $750,000 in fiscal 2025 and $750,000 in fiscal 2026. Brown Health agreed to negotiate a successor in the agreement&#8217;s third year. No payment is scheduled after that.",
         '<a href="https://www.providenceri.gov/mayor-smiley-signs-pilot-agreement-with-brown-university-health/">City of Providence, 2024</a>; <a href="https://www.browndailyherald.com/article/2024/10/lifespan-soon-brown-university-health-agrees-to-pay-15-million-to-city-in-lieu-of-taxes">Brown Daily Herald, Oct. 2024</a>'),
        ("Brown&#8217;s separate agreement steps down", "July 1, 2028",
         f"Brown&#8217;s yearly payment under its own 10-year agreement falls from {M(MOA['2027-07-01'])}, due July 1, 2027, to {M(MOA['2028-07-01'])}, due July 1, 2028. The four colleges&#8217; scheduled payments under the 2023 memorandum rise to {M(col[2028]['total'])} in fiscal 2028.",
         '<a href="https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf">2023 Memorandum of Agreement</a>; <a href="https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf">2023 MOU, Exhibit A</a>'),
        (f"{word(len(tsa)).capitalize()} tax-stabilization agreements end", "Tax year 2028",
         f"Together they were abated {M(ab)} in tax year 2024. " + "; ".join(f"{e(r['address'])} ({e(r['holder'])})" for r in tsa) + ".",
         f'<a href="{e(T["url"])}">City of Providence Internal Auditor, tax stabilization agreement report, fiscal 2026</a> (a 125 MB scan), pages {", ".join(str(r["page"]) for r in tsa[:-1])} and {tsa[-1]["page"]}: the last tax year each agreement lists, and the tax-year 2024 line'),
    ]
    for w, t, m, s in rows:
        b.append(f"<tr><td><b>{w}</b></td><td>{t}</td><td>{m}</td><td>{s}</td></tr>")
    b.append("</table></div>")
    b.append('<p class="cite">Tax-year 2024 dollars for the tax-stabilization agreements, at 2024 rates, before the revaluation. An agreement&#8217;s end year is the last year the Auditor&#8217;s table lists for it, with one exception: the table for 161 Gano Street repeats the figures for 241 Pocasset Avenue, and its ordinance, in the City Council&#8217;s minutes of Jan. 16, 2025, runs through tax year 2034. Not every other ordinance has been checked. When an agreement ends, an owner may seek an extension; each end date is also a date for that request.</p>')
    b.append(f"<h2>Later stages</h2><p>Later stages will be added here as each is checked against its records: tax year 2030 ({word(len(t30))} tax-stabilization agreements end), fiscal 2034 (Brown&#8217;s separate agreement ends), the pension plan&#8217;s target year, and the end of the colleges&#8217; agreement after fiscal 2043. Events with no date, such as a storm, a FEMA remap or a change in the barrier&#8217;s certification, will be listed with what sets them off.</p>")
    b.append("</main>")
    out = SITE / "cliffs"; out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("2028 — Providence, on the record",
        "What changes who pays for Providence in 2028: the mall agreement, the revaluation, Brown Health, Brown's agreement, and " + word(len(tsa)) + " tax-stabilization agreements.", "../", "".join(b), "cliffs/"))
    return {"n_tsa": len(tsa)}
