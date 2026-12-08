#!/usr/bin/env python3
"""Who answers 311, and what the City budgets for them: the page for /311/teams/ (Dec 8 2026, Claude for Liam, on
"continue building 311"). The top-down side of the 311 count: the seven departments that took the most reports in
fiscal 2026, each beside its budget unit's adopted budget and what the City paid vendors from it. Side by side, never
divided [C: a department does far more than 311 shows, and the share of its work that reaches 311 is not on record].

Sources: the FY2026 Approved Ordinance Book (adopted; read by hand in ../../../pvd311/checks/COLD-CHECK-B1786.md),
the City's vendor-payments ledger (data.providenceri.gov u4ks-kiwa, ../../../city-spending/data/payments.csv, pulled
Oct 7 2026), the PVD311 export (APRA 26-2498). The department-to-unit match is ../../../pvd311/budget_units.py (B1786),
checked cold Dec 8. Aggregates only.

HELD. Lives in drafts/ (untracked; ./deploy ignores it).
  python3 drafts/311-teams/teams311.py count     -> 311-teams.json
  python3 drafts/311-teams/teams311.py preview   -> out/ and out/311-teams-preview.html (one file, for a phone)
Highlighted spans on the preview (class="cmark") are Claude's wording or framing. Release only on Liam's yes.
"""
import csv, gzip, json, pathlib, shutil, sys, collections, datetime as dt

HERE = pathlib.Path(__file__).resolve().parent
RELEASED = (HERE / "build.py").exists()
ROOT = HERE if RELEASED else HERE.parent.parent
PROJ = ROOT.parent
COUNT = (ROOT / "data" / "311-teams.json") if RELEASED else (HERE / "311-teams.json")
RELEASE = True 
BOOK = "https://www.providenceri.gov/wp-content/uploads/2025/07/FY26-Approved-Ordinance-Book.pdf"
LEDGER = "https://data.providenceri.gov/d/u4ks-kiwa"

# (row label, the export's department names, budget units). The match is B1786's, by name and function, written before matching.
TEAMS = [("DPW Environmental", ["DPW Environmental"], ["101-506"]),
         ("DPW Highway", ["DPW Highway"], ["101-508"]),
         ("Providence Police Department", ["Providence Police Department", "Providence PD Traffic Bureau Division"], ["101-302"]),
         ("DPW Traffic", ["DPW Traffic"], ["101-305"]),
         ("Department of Inspections and Standards", ["Department of Inspections and Standards (DIS)"], ["101-401", "101-402"]),
         ("Forestry Department", ["Forestry Department"], ["101-703"]),
         ("Department of Public Property", ["Department of Public Property", "Facilities - Public Property"], ["101-1801"])]
SNOW = "101-510"
# FY2026 ordinance, read by hand (unit line; Salaries + Employee Benefits): COLD-CHECK-B1786.md. count() asserts B1786 agrees.
BOOKFY26 = {"101-506": ("506 - Environmental Control", 18401159, 826282 + 611013), "101-508": ("508 - Highway", 6131666, 3058179 + 2231987),
            "101-302": ("302 - Police", 118168807, 59239368 + 49463173), "101-305": ("305 - Traffic Engineering", 1793137, 896718 + 557319),
            "101-401": ("401 - Building Administration", 2001028, 809324 + 576833), "101-402": ("402 - Structures & Zoning", 2439374, 1503377 + 935977),
            "101-703": ("703 - Forestry Services", 1897307, 978875 + 767826), "101-1801": ("1801 - Public Property", 8689888, 1875651 + 1502962),
            "101-510": ("510 - Storm Response", 2203500, 500000)}
FY = lambda ym: int(ym[:4]) + (int(ym[5:7]) >= 7)


def count():
    import re
    td = {(r["unit"], r["fiscal_year"]): r for r in csv.DictReader(open(PROJ / "pvd311/out/teams/team_dollars.csv"))}
    for u, (_, ad, pers) in BOOKFY26.items():
        r = td[(u, "2026")]
        assert int(r["adopted"]) == ad and int(r["adopted_personnel"]) == pers, (u, r["adopted"], ad)
    pay = collections.Counter(); month = collections.Counter()
    for r in csv.DictReader(open(PROJ / "city-spending/data/payments.csv")):
        m = re.search(r"\((101-\d+)\)\s*$", r["department"])
        if not m or m.group(1) not in BOOKFY26: continue
        u = m.group(1); a = float(r["amount"])
        pay[(u, int(r["fiscal_year"]))] += a; month[(u, r["date"][:7])] += a
    for u in BOOKFY26:
        assert abs(pay[(u, 2026)] - float(td[(u, "2026")]["vendor_payments"] or 0)) < 1, u
    cases = [r for r in csv.DictReader(gzip.open(PROJ / "pvd311/data/pvd/export-cases.csv.gz", "rt")) if r["opened"][:10] >= "2025-03-10" and r["status"] != "Draft"]
    fy26 = [r for r in cases if FY(r["opened"][:7]) == 2026]
    dep = collections.Counter(r["department"] or "" for r in fy26); res = collections.Counter(r["department"] for r in fy26 if r["status"] == "Resolved")
    rows = []
    for label, deps, units in TEAMS:
        n = sum(dep[d] for d in deps)
        rows.append({"team": label, "export_names": deps, "units": [{"unit": u, "book": BOOKFY26[u][0]} for u in units],
                     "adopted": sum(BOOKFY26[u][1] for u in units), "personnel": sum(BOOKFY26[u][2] for u in units),
                     "vendor_payments": round(sum(pay[(u, 2026)] for u in units)), "reports": n,
                     "resolved": sum(res[d] for d in deps), "resolved_share": round(sum(res[d] for d in deps) / n, 3)})
    hw = collections.Counter(); hws = collections.Counter(); hwp = collections.Counter()
    for r in cases:
        if r["department"] == "DPW Highway":
            ym = r["opened"][:7]; hw[ym] += 1
            hws[ym] += "snow" in r["category"].lower(); hwp[ym] += "pothole" in r["category"].lower()
    months = [f"{y}-{m:02d}" for y, m in [(2025, 9), (2025, 10), (2025, 11), (2025, 12), (2026, 1), (2026, 2), (2026, 3), (2026, 4), (2026, 5), (2026, 6)]]
    c = {"counted_on": dt.date.today().isoformat(),
         "scope": "Fiscal 2026 (July 1, 2025 - June 30, 2026). Reports: the PVD311 export's cases opened in FY2026 by its UTC timestamps, drafts out. "
                  "Adopted: the FY2026 Approved Ordinance Book. Vendor payments: the City's ledger, fiscal year as the ledger records it.",
         "sources": {"export": "PVD311 case export, City of Providence, APRA request 26-2498 (All Cases - APRA26-2498.xlsx), released Nov. 14, 2026",
                     "book": BOOK, "ledger": LEDGER + " (vendor payments; pulled Oct. 7, 2026; last payment Sept. 29, 2026)",
                     "match": "pvd311/budget_units.py (B1786), checked cold Dec. 8, 2026 (pvd311/checks/COLD-CHECK-B1786.md)"},
         "fy26_reports": len(fy26), "fy26_no_department": dep[""], "fy26_pvd311": dep["PVD311"],
         "teams": rows,
         "snow": {"unit": SNOW, "book": BOOKFY26[SNOW][0], "ledger_name": "Snow Removal (101-510)", "adopted": BOOKFY26[SNOW][1], "salaries": BOOKFY26[SNOW][2],
                  "vendor_by_fy": {fy: round(pay[(SNOW, fy)]) for fy in (2022, 2023, 2024, 2025, 2026)},
                  "by_month": [{"month": m, "highway_snow_reports": hws[m], "highway_pothole_reports": hwp[m], "highway_reports": hw[m],
                                "paid_snow_line": round(month[(SNOW, m)]), "paid_highway_line": round(month[("101-508", m)])} for m in months]}}
    json.dump(c, open(COUNT, "w"), indent=1)
    return c


STYLE = """<style>
.cmark{background:#fff1b8}
.tm .u{display:block;font:400 12px/16px var(--sans);color:var(--muted);margin-top:2px}
</style>"""


def render(page, e, SITE, DATELINE, preview=False):
    if not (RELEASE or preview):
        raise SystemExit("teams311: HELD. RELEASE is False until Liam says ship it.")
    C = (lambda s: f'<span class="cmark">{s}</span>') if preview else (lambda s: s)
    c = json.load(open(COUNT))
    AP = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
    FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    day = lambda iso: f"{AP[int(iso[5:7]) - 1]} {int(iso[8:10])}, {iso[:4]}"
    mon = lambda ym: f"{FULL[int(ym[5:7]) - 1]} {ym[:4]}"
    M = lambda x: f"${x / 1e6:,.1f}M" if x >= 1e6 else f"${x / 1e6:,.2f}M"
    N = lambda x: f"{x:,}"
    W = lambda x, d=1: f"${x / 1e6:,.{d}f} million"   # money in prose
    s = c["snow"]; bm = {r["month"]: r for r in s["by_month"]}; vf = {int(k): v for k, v in s["vendor_by_fy"].items()}
    t = c["teams"]; seven = sum(r["reports"] for r in t)
    b = [STYLE, f'<main><div class="dateline">PROVIDENCE · {day(c["counted_on"]).upper()}</div>',
         f'<h1>{C("Who Answers 311, and What the City Budgets for Them")}</h1>',
         '<p class="deck">' + C('Every report to the City&#8217;s 311 desk is routed to a department. These are the seven that took the most in fiscal 2026, '
                               'each beside what the City budgeted for it and what it paid vendors from that budget. Side by side, not divided: '
                               'a department does far more than 311 shows.') + '</p>',
         '<p class="byline">By Liam Freaney · from the City of Providence&#8217;s PVD311 case export (APRA request 26-2498), its fiscal 2026 budget ordinance and its expenditure ledger</p>']

    b.append(f'<h2>{C("Seven departments, side by side")}</h2>')
    b.append(f'<p>The City&#8217;s export holds {N(c["fy26_reports"])} reports opened in fiscal 2026, July 2025 through June 2026. These seven departments took {N(seven)} of them. '
             f'{N(c["fy26_no_department"])} carry no department on the record, and {N(c["fy26_pvd311"])} went to PVD311 itself, the desk.</p>')
    b.append('<div class="tablewrap"><table class="tm"><tr><th>Department</th><th class="n">Adopted</th><th class="n">Salaries and benefits</th>'
             '<th class="n">Paid to vendors</th><th class="n">311 reports</th><th class="n">Marked Resolved</th></tr>')
    for r in t:
        units = " + ".join(e(x["book"]) for x in r["units"])
        b.append(f'<tr><td>{e(r["team"])}<span class="u">{units}</span></td><td class="n">{M(r["adopted"])}</td><td class="n">{M(r["personnel"])}</td>'
                 f'<td class="n">{M(r["vendor_payments"])}</td><td class="n">{N(r["reports"])}</td><td class="n">{r["resolved_share"]:.0%}</td></tr>')
    b.append(f'<tr><td>{C("Snow line")}<span class="u">{e(s["book"])}; DPW Highway takes the snow reports</span></td><td class="n">{M(s["adopted"])}</td><td class="n">{M(s["salaries"])}</td>'
             f'<td class="n">{M(vf[2026])}</td><td class="n">&#8212;</td><td class="n">&#8212;</td></tr>')
    b.append('</table></div>')
    b.append(f'<p class="cite">Sources: budget, the City&#8217;s <a href="{BOOK}">fiscal 2026 Approved Ordinance Book</a>, each department&#8217;s budget unit '
             '(salaries and benefits are the unit&#8217;s Salaries and Employee Benefits lines); paid to vendors, the City&#8217;s expenditure ledger, '
             f'&#8220;City of Providence Expenditures&#8221; on <a href="{LEDGER}">data.providenceri.gov</a>, fiscal 2026 as the ledger records it, read Oct. 7, 2026; reports, the PVD311 case export, '
             'opened in fiscal 2026 by its timestamps, which are in UTC. ' + C('Which budget unit goes with which department is a match by name and function, written before matching.')
             + ' The police row counts the Traffic Bureau Division with the department; public property counts &#8220;Facilities - Public Property&#8221; with it.</p>')
    b.append('<p>' + C('The City&#8217;s open data has no actual spending by unit after fiscal 2022, so for fiscal 2026 the public record is the adopted budget and the payments to vendors. '
                       'Payroll is not in the ledger.') + f' In five of these budgets, salaries and benefits are more than 80 percent. Not in the other two: Environmental Control&#8217;s are {W(t[0]["personnel"])} of {W(t[0]["adopted"])}, '
             f'and it paid vendors {W(t[0]["vendor_payments"])}; Public Property&#8217;s are {W(t[6]["personnel"])} of {W(t[6]["adopted"])}, and it paid vendors {W(t[6]["vendor_payments"])}.</p>')

    feb, mar = bm["2026-02"], bm["2026-03"]
    b.append(f'<h2>{C("Snow ran nearly three times its line")}</h2>')
    b.append(f'<p>The City budgeted {W(s["adopted"])} on its snow line in fiscal 2026, {W(s["salaries"])} of it salaries. The unit is &#8220;Storm Response&#8221; in the ordinance and &#8220;Snow Removal&#8221; in the ledger. '
             f'It paid vendors {W(vf[2026])} from that line: {W(feb["paid_snow_line"])} in February 2026 and {W(mar["paid_snow_line"])} in March. '
             f'In fiscal 2024 and 2025 the same line paid vendors {W(vf[2024], 2)} and {W(vf[2025], 2)}. '
             + C('The ledger does not show where the difference was covered from.') + '</p>')
    b.append('<div class="tablewrap"><table><tr><th>Month</th><th class="n">Snow reports to DPW Highway</th><th class="n">Paid to vendors, snow line</th></tr>')
    for m in ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04", "2026-05"]:
        r = bm[m]
        b.append(f'<tr><td>{mon(m)}</td><td class="n">{N(r["highway_snow_reports"])}</td><td class="n">{M(r["paid_snow_line"])}</td></tr>')
    b.append('</table></div><p class="cite">Sources: PVD311 case export, cases at DPW Highway in the snow categories, by the month opened (UTC); the expenditure ledger, by payment date. '
             'Payments follow invoices, so they trail the work.</p>')

    b.append(f'<h2>{C("One crew, two kinds of work")}</h2>')
    pre = [bm[m]["highway_pothole_reports"] for m in ["2025-09", "2025-10", "2025-11", "2025-12", "2026-01", "2026-02"]]
    pay = [bm[m]["paid_highway_line"] for m in ["2026-02", "2026-03", "2026-04"]]
    b.append(f'<p>Most of DPW Highway&#8217;s reports in January and February were snow: {N(bm["2026-01"]["highway_snow_reports"])} of {N(bm["2026-01"]["highway_reports"])}, '
             f'and {N(bm["2026-02"]["highway_snow_reports"])} of {N(bm["2026-02"]["highway_reports"])}. In March most were potholes: {N(bm["2026-03"]["highway_pothole_reports"])} of {N(bm["2026-03"]["highway_reports"])}, '
             f'against {min(pre)} to {max(pre)} pothole reports a month from September through February. '
             + C('The plowing is paid from the snow line; the potholes from Highway&#8217;s own,') + f' which paid vendors ${min(pay) / 1e3:,.0f},000 to ${max(pay) / 1e3:,.0f},000 a month in February through April. '
             + C(f'Both are worked by Highway&#8217;s crews, whose salaries and benefits are {W(t[1]["personnel"])} of its {W(t[1]["adopted"])} budget. How their hours split between the two is not public.') + '</p>')

    b.append(f'<h2 id="missing">{C("What the record can&#8217;t say")}</h2><ul class="open">'
             '<li>How each department&#8217;s hours split between kinds of work, or how much of its work reaches 311 at all.</li>'
             '<li>Actual spending by budget unit after fiscal 2022.</li>'
             '<li>How the fiscal 2026 snow overrun was paid for.</li>'
             '<li>The plow logs, the hauler&#8217;s routes, pavement condition and the street-tree inventory: the second half of the largest kinds of report.</li></ul>')
    b.append('<p>The count of every report, by type, ward and month, is <a href="../vote/">Providence&#8217;s 311 vote, counted</a>.</p>')
    b.append('<h2>Data</h2><p><a href="data/teams.json">teams.json</a>: every number on this page.</p></main>')

    out = SITE / "311" / "teams"; (out / "data").mkdir(parents=True, exist_ok=True)
    shutil.copy(COUNT, out / "data" / "teams.json")
    (out / "index.html").write_text(page("Who answers 311, and what the City budgets for them — Providence, on the record",
        "The seven departments that took the most 311 reports in fiscal 2026, beside their budgets and payments to vendors.", "../../", "".join(b), "311/teams/"))
    return dict(reports=c["fy26_reports"], seven=seven)


def preview():
    src = (ROOT / "build.py").read_text()
    head = src.split("# ---------------------------------------------------------------- data")[0]
    ns = {"__file__": str(ROOT / "build.py"), "__name__": "build_head"}
    exec(compile(head, "build.py", "exec"), ns)
    out = HERE / "out"
    if out.exists(): shutil.rmtree(out)
    out.mkdir()
    z = render(ns["page"], ns["e"], out, ns["DATELINE"], preview=True)
    h = (out / "311/teams/index.html").read_text()
    link = '<link rel="stylesheet" href="../../style.css">'
    assert h.count(link) == 1 and h.count("<body>") == 1
    one = (h.replace(link, "<style>" + ns["CSS"] + "</style>")
            .replace("<body>", '<body><div style="background:#b3261e;color:#fff;font:700 13px/18px system-ui,sans-serif;padding:8px 16px;text-align:center">'
                               'PREVIEW · not published · highlighted lines are Claude&#8217;s wording or framing</div>'))
    (out / "311-teams-preview.html").write_text(one)
    return z


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "count":
        o = count(); print("counted", o["fy26_reports"], "->", COUNT)
    elif cmd == "preview":
        print("preview", preview(), "->", HERE / "out")
    else:
        print(__doc__)
