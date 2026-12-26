"""Providence in stages: what changes who pays, and when. Stage 1, 2028. B186, Oct 8 2026.
From ../who-pays/cliffs/EVENTS.md, each line checked against its record before it went on the page.
Called from build.py: cliffs.render(page, e, SITE, DATELINE). Not published until Liam says deploy.
Left out on purpose: EVENTS.md's [C] readings (that the stages stack, which stage is 'the real cliff'),
and its own computed $26.8M mall bill. The full bill is the 2025 roll's: $730.8M at $29.20, $21.3M (Dec 23 2026; it had been
Rhode Island Current's $24.9M, which no rate on the roll gives).
Dec 23 2026 (x-otr-cliffs-final): the years agreements end are read at the ordinances, never at the Auditor's tables, which often stop
early or late. data/tsa-ordinance-terms.csv is a copy of ../untaxed/ordinance-years/ordinance-terms.csv without its notes; RULE.md there says
how a term is read. data/cliffs-agreements.json is what the page names, with the Auditor's dollars. agreements() stops the build if any of them disagree."""
import csv, json, pathlib
import offroll, year_turn   # the mall's payment, one figure for the whole site; the day of the newest correction
HERE = pathlib.Path(__file__).parent
U = HERE.parent / "untaxed" / "data"
TERMS, SOURCE = HERE / "data" / "tsa-ordinance-terms.csv", HERE.parent / "untaxed" / "ordinance-years" / "ordinance-terms.csv"
LISTED = HERE / "data" / "cliffs-agreements.json"
LARGE = 200_000   # abated in tax year 2024: every agreement ending in 2029 or 2030 above this is named with its amount
WORD = dict(enumerate("zero one two three four five six seven eight nine".split()))
word = lambda n: WORD.get(n, str(n))
MONTH = "Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.".split()
day = lambda s: f"{MONTH[int(s[5:7]) - 1]} {int(s[8:])}, {s[:4]}"
from moa import DUE as MOA   # Brown's own agreement: the date each payment is due

def stop(why): raise SystemExit(f"build stopped: /cliffs/ and the ordinances' years disagree: {why}\nOpen the ordinance, then correct "
                                "../untaxed/ordinance-years and its copy, or data/cliffs-agreements.json and the page's words, and date a correction.")

def agreements(listed=LISTED, terms=TERMS, source=SOURCE):
    """What the page names, by last tax year, or stops the build."""
    if not source.exists(): stop(f"{source} is not there")
    rows = list(csv.DictReader(open(terms)))
    if rows != [{k: v for k, v in r.items() if k != "note"} for r in csv.DictReader(open(source))]: stop(f"{terms.name} is not a copy of {source}")
    T, by = json.load(open(listed)), {r["agreement"]: r for r in rows}
    basis = lambda r: "SIGNED" if r["file"].startswith("signed agreements") and r["basis"] == "WORKED OUT" else r["basis"]
    for y in ("2028", "2029", "2030"):
        ends = {k for k, r in by.items() if r["last_tax_year"] == y}
        large = {k for k in ends if r_2024(by[k]) > LARGE}
        page = {a["agreement"]: a for a in T[y]}
        if len(page) != len(T[y]) or (set(page) != ends if y != "2029" else set(page) != large): stop(f"{y}: page {sorted(page)}, ordinances {sorted(ends)}, large {sorted(large)}")
        for k, a in page.items():
            r = by[k]
            if basis(r) != a["basis"]: stop(f"{k} is {basis(r)}, the page treats it as {a['basis']}")
            if a["basis"] != "SIGNED" and a.get("amended", a["passed"]) != r["finally_passed"]: stop(f"{k}: passed {r['finally_passed']}, the page says {a['passed']}")
            if y != "2028" and (k in large) != ("abated_2024" in a): stop(f"{k}: an amount is missing or not called for")
            if "abated_2024" in a and r["abated_tax_year"] == "2024" and abs(a["abated_2024"] - int(r["abated"])) > 1: stop(f"{k}: abated {r['abated']}, the page says {a['abated_2024']}")
    full = {k for k, r in by.items() if r["last_tax_year"] == "2030" and r["last_year_below_full_tax"] == "2029"}
    if full != {"80 Smith Street Admin", "241 Pocasset Avenue", "381 Wickenden Street"}: stop(f"at full tax in 2030: {sorted(full)}")
    share = [r["schedule"] for r in csv.DictReader(open(source.with_name("ordinance-steps.csv"))) if (r["agreement"], r["tax_year"]) == ("25 Holden Street", "2029")]
    if share != ["99.9"]: stop(f"25 Holden Street in 2029: {share}, the page says 99.9% of full")
    corrected = {"11 Point Street": "2029", "342 (330) Eddy Street": "2029", "180 GMC Blvd": "2033"}   # as the correction states them
    if any(by[k]["last_tax_year"] != v or by[k]["basis"] != "CONFIRMED" for k, v in corrected.items()): stop("the correction's three years")
    return T

def r_2024(r): return int(r["abated"]) if r["abated_tax_year"] == "2024" else 0

def render(page, e, SITE, DATELINE):
    col = {r["fy"]: r for r in json.load(open(U / "college-schedule.json"))["rows"]}
    T = agreements(); A = {a["agreement"]: a for y in ("2028", "2029", "2030") for a in T[y]}
    pages = sorted(a["page"] for a in A.values() if "page" in a)
    M = lambda x: f"${x/1e6:,.1f} million" if x >= 1e6 else f"${x:,.0f}"
    amt = lambda k: M(A[k]["abated_2024"])
    names = lambda keys: (lambda n: ", ".join(n[:-1]) + " and " + n[-1])([e(A[k]["name"]) for k in keys])
    printed30, signed30, worked30 = ([a["agreement"] for a in T["2030"] if a["basis"] == b] for b in ("CONFIRMED", "SIGNED", "WORKED OUT"))
    def text_of(a):
        d = day(a["passed"]) + (f', amended {day(a["amended"])}' if "amended" in a else "")
        n = f'<a href="{e(a["url"])}">{e(a["name"])}</a>' if "url" in a else e(a["name"])
        return f'{n}, {a["where"]} ({d})'
    # The correction's figures are the ones it was published with, Dec 23 2026: typed, so a later change to the data cannot rewrite it.
    b = ['<main><div class="dateline">PROVIDENCE · ' + year_turn.UPDATED + '</div>',
         year_turn.NOTE % 'This page&#8217;s headline, and its line on the home page, said two institutional payments change in 2028. One does: Brown University&#8217;s. Brown University Health&#8217;s last scheduled payment was for fiscal 2026, as the table here says.',
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page said four tax-stabilization agreements end in 2028. None of those four does. 11 Point Street and 330 Eddy Street (listed here as 342) run through 2029 and 180 GMC Blvd through 2033, by their ordinances; 122 Fountain Street had its final year in 2025, by the City Internal Auditor&#8217;s newer report. The page also said twenty end in fiscal 2030; at least nine have 2030 as their last tax year. This site had copied the last years in the Auditor&#8217;s tables, which often are not the years the agreements end, and three versions posted early on Dec. 23 were also wrong or unconfirmed. Each year now comes from the ordinance or the signed agreement, and the page says where one is worked out or unclear. The drop in Brown&#8217;s own payment comes July 1, 2028, in fiscal 2029, not fiscal 2028. The mall pays about $1.2 million a year, not $500,000, and its full bill would be $21.3 million, not $24.9 million.</p>',
         '<h1>2028: The Mall Agreement Ends, Every Assessment Resets, and Brown&#8217;s Payment Steps Down</h1>',
         '<p class="deck">The events that change who pays for Providence arrive on dates, not on a smooth curve. This page lists them by stage, starting with the nearest. Each line names its record.</p>',
         '<p class="byline">By Liam Freaney · from the City&#8217;s ordinances and agreements, the Internal Auditor&#8217;s tax-stabilization report, state law and published reporting</p>',
         '<h2>Stage 1: 2028</h2>',
         '<div class="tablewrap"><table><tr><th>What</th><th>When</th><th>What it moves</th><th>Record</th></tr>']
    rows = [
        ("Providence Place&#8217;s tax agreement ends", "2028",
         f"The 30-year agreement expires. The mall pays the City {offroll.MALL_TEXT} under it: $500,000, and a second payment that was $682,562 in June 2026. At the 2025 roll&#8217;s commercial rate, $29.20 per $1,000, its $730.8 million assessment would be billed $21.3 million. It sold in August 2026 for $133 million; the buyer&#8217;s bid did not depend on a new tax deal. At the $133 million sale price, the same rate would bill about $3.9 million.",
         '<a href="https://rhodeislandcurrent.com/2026/04/30/providence-place-in-line-for-a-makeover-under-133m-sale-and-maybe-a-costco/">Rhode Island Current, Apr. 30, 2026</a>; City receipts, records request 26-2544; 2025 tax roll'),
        ("Citywide revaluation", "Values as of Dec. 31, 2027; likely first billed in fiscal 2029",
         "Every assessment resets, the mall&#8217;s included. The City&#8217;s contract board approved Vision Government Solutions for the full revaluation, at up to $2,044,000.",
         '<a href="https://ProvidenceRI.IQM2.com/Citizens/Detail_Meeting.aspx?ID=15735">Board of Contract and Supply, Oct. 5, 2026, item #53977</a>'),
        ("Brown University Health: the payment agreement runs out", "No payment scheduled after fiscal 2026",
         "The 2024 agreement pays $1.5 million: $750,000 in fiscal 2025 and $750,000 in fiscal 2026. Brown Health agreed to negotiate a successor in the agreement&#8217;s third year, fiscal 2027, which ends June 30, 2027. No payment is scheduled after that.",
         '<a href="https://www.providenceri.gov/mayor-smiley-signs-pilot-agreement-with-brown-university-health/">City of Providence, 2024</a>; <a href="https://www.browndailyherald.com/article/2024/10/lifespan-soon-brown-university-health-agrees-to-pay-15-million-to-city-in-lieu-of-taxes">Brown Daily Herald, Oct. 2024</a>'),
        ("Brown&#8217;s separate agreement steps down", "July 1, 2028",
         f"Brown&#8217;s yearly payment under its own 10-year agreement falls from {M(MOA['2027-07-01'])}, due July 1, 2027, to {M(MOA['2028-07-01'])}, due July 1, 2028. The four colleges&#8217; scheduled payments under the 2023 memorandum rise to {M(col[2028]['total'])} in fiscal 2028.",
         '<a href="https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf">2023 Memorandum of Agreement</a>; <a href="https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf">2023 MOU, Exhibit A</a>'),
        ("Two tax-stabilization agreements end; larger ones follow", "Tax year 2028, then 2029 and 2030",
         f"Two agreements print 2028 as their last tax year: 1290 Westminster Street, abated {amt('1290 Westminster Street')} in tax year 2024, and 1836 Westminster Street, a new one with nothing abated that year. "
         "Two more may end then: 225 Weybosset Street, worked out from a 12-year term and the City&#8217;s bills, and 8 Hewitt Street, whose ordinance prints 2028 but grants ten years. "
         "Larger ones follow, by the same measure. In 2029: " + ", ".join(f"{e(a['name'])} ({M(a['abated_2024'])})" for a in T["2029"] if a["basis"] == "CONFIRMED")
         + f" and, worked out from a 15-year term and the City&#8217;s bills, 25 Holden Street ({amt('25 Holden Street')}). In 2030: "
         + ", ".join(f"{e(a['name'])} ({M(a['abated_2024'])})" for a in T["2030"] if "abated_2024" in a).replace("), 5 Ex", ") and 5 Ex") + ".",
         f'Years: the ordinances and signed agreements listed under this table. Dollars only: <a href="{e(T["url"])}">City of Providence Internal Auditor, tax stabilization agreement report, fiscal 2026</a> (a 125 MB scan), pages {", ".join(map(str, pages[:-1]))} and {pages[-1]}, the tax-year 2024 line'),
    ]
    for w, t, m, s in rows:
        b.append(f"<tr><td><b>{w}</b></td><td>{t}</td><td>{m}</td><td>{s}</td></tr>")
    b.append("</table></div>")
    b.append('<p class="cite">Abated is the Auditor&#8217;s figure for tax year 2024: the tax at that year&#8217;s full rate, less the tax billed. It is one year&#8217;s figure, not what the City would gain when an agreement ends. The last tax year is the last one an agreement covers; full tax starts the next year. The table names every agreement found to end in 2029 or 2030 that was abated more than $200,000 in tax year 2024. When an agreement ends, an owner may seek an extension; each end date is also a date for that request.</p>')
    b.append('<p class="cite">Where each term is printed, with the date of the City Council meeting that passed the ordinance or received the signed agreement: ' + "; ".join(text_of(a) for a in A.values()) + '. For 1836 Westminster Street the text is the City&#8217;s page for the item; for the other ordinances it is the Council&#8217;s minutes.</p>')
    b.append(f"<h2>Later stages</h2><p>Later stages will be added here as each is checked against its records: tax year 2030, fiscal 2034 (Brown&#8217;s separate agreement ends), the pension plan&#8217;s target year, and the end of the colleges&#8217; agreement after fiscal 2043. "
             f"At least {word(len(T['2030']))} tax-stabilization agreements have 2030 as their last tax year: {names(printed30)} by their ordinances, {names(signed30)} by the terms printed in their signed agreements (their ordinance prints no years), and 55 Cromwell Street, worked out from a 15-year term and the City&#8217;s bills. At 80 Smith Street, 241 Pocasset Avenue and 381 Wickenden Street the tax is already in full in 2030, and at 25 Holden Street it is 99.9% of full in 2029, so the last real step at each comes in the agreement&#8217;s last year, not the year after. "
             "Events with no date, such as a storm, a FEMA remap or a change in the barrier&#8217;s certification, will be listed with what sets them off.</p>")
    b.append("</main>")
    out = SITE / "cliffs"; out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("2028 — Providence, on the record",
        "What changes who pays for Providence in 2028: the mall agreement, the revaluation, Brown's agreement, and two tax-stabilization agreements, with larger ones to follow in 2029 and 2030.", "../", "".join(b), "cliffs/"))
    return {"n_tsa": len(T["2028"])}
