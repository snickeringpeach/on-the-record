#!/usr/bin/env python3
"""Providence, on the record — the umbrella site for Liam Freaney's public-record
projects. Static build: site/index.html (home) and site/off-the-roll/ (Off the Roll),
rendered from ../untaxed/data. Design: the approved paper-and-ink system
(Source Serif 4 / Public Sans / Roboto Mono; record red only where it means something).
"""
import json, csv, html, shutil, pathlib, datetime, re
import names_out   # no private unit owner named in the published files
import moa   # Brown's own agreement; moa.load() stops the build if ../untaxed/data/college-schedule.json disagrees with it
HERE = pathlib.Path(__file__).parent
SITE = HERE / "site"
U = HERE.parent / "untaxed" / "data"
DATELINE = "PROVIDENCE · UPDATED OCT. 1, 2026"

def money(x, d=1):
    x = float(x)
    if abs(x) >= 1e9: return f"${x/1e9:.{d+1}f}B"
    if abs(x) >= 1e6: return f"${x/1e6:.{d}f}M"
    if abs(x) >= 1e3: return f"${x/1e3:,.0f}K"
    return f"${x:,.0f}"
e = html.escape
KEEP = {"LLC","LP","L.P.","CV","BAC","CVP","WCM-MP","II","III","RI","RWMC,LLC","SJHSRI","CBWC","PO","CC","EM","N"}
def tc(s):
    return " ".join(w if w in KEEP else w.capitalize() for w in s.split())

CSS = """
:root{--paper:#f7f5f0;--raised:#fff;--rule:#d9d4ca;--ink:#16181b;--muted:#5c5f66;--record:#b3261e;
--record-soft:#f6e3e0;--harbor:#1f4e6b;--harbor-soft:#e1ebf1;
--serif:"Source Serif 4",Georgia,"Times New Roman",serif;--sans:"Public Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
--mono:"Roboto Mono",ui-monospace,Menlo,monospace}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 18px/29px var(--serif)}
a{color:var(--harbor)}a:hover{color:var(--ink)}
.wrap{max-width:760px;margin:0 auto;padding:0 24px}
header.mast{border-bottom:1px solid var(--rule);padding:20px 0 14px}
header.mast a.name{font:600 24px/30px var(--serif);color:var(--ink);text-decoration:none}
header.mast .tag{font:500 13px/18px var(--sans);color:var(--muted);margin-top:2px}
nav.sections{font:500 14px/20px var(--sans);display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:10px}
nav.sections a{text-decoration:none}
.dateline{font:700 12px/16px var(--sans);letter-spacing:.06em;color:var(--record);margin:40px 0 8px}
h1{font:600 34px/40px var(--serif);margin:0 0 12px}
.deck{font:400 20px/28px var(--serif);color:var(--ink);margin:0 0 24px}
.byline{font:500 14px/20px var(--sans);color:var(--muted);margin:0 0 24px}
h2{font:600 24px/30px var(--serif);margin:40px 0 12px;padding-top:24px;border-top:1px solid var(--rule)}
p{margin:0 0 16px}
.cite{font:400 13px/20px var(--mono);color:var(--muted)}
.tag{display:inline-block;font:700 11px/16px var(--sans);letter-spacing:.06em;padding:2px 6px;border-radius:2px}
.tag.model{background:var(--harbor-soft);color:var(--harbor)}
.tablewrap{overflow-x:auto;margin:0 -24px 16px;padding:0 24px}
table{border-collapse:collapse;width:100%;font:400 14px/20px var(--sans)}
th{font-weight:700;text-align:left;border-bottom:1px solid var(--ink);padding:6px 10px 6px 0;vertical-align:bottom}
td{border-bottom:1px solid var(--rule);padding:6px 10px 6px 0;vertical-align:top}
td.n,th.n{text-align:right;font-family:var(--mono);font-size:13px;white-space:nowrap}
tr.total td{border-top:1px solid var(--ink);font-weight:700}
.big{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:0 0 24px}
.big div{border-top:1px solid var(--ink);padding-top:8px}
.big b{display:block;font:600 30px/36px var(--serif)}
.big span{display:block;font:500 13px/18px var(--sans);color:var(--muted)}
.open{background:var(--raised);border:1px solid var(--rule);padding:16px}
.open li{margin-bottom:8px}
.feed article{border-top:1px solid var(--rule);padding:24px 0}
.feed h3{font:600 26px/32px var(--serif);margin:4px 0 8px}
.feed h3 a{color:var(--ink);text-decoration:none}
.feed .kicker{font:700 12px/16px var(--sans);letter-spacing:.06em;color:var(--muted)}
details{margin:0 0 16px}details summary{font:600 15px/22px var(--sans);color:var(--harbor);cursor:pointer;padding:6px 0}
.cu{display:grid;grid-template-columns:8.5rem 1fr;gap:4px 16px;padding:14px 0;border-top:1px solid var(--rule)}.cu .when{font:500 13px/20px var(--mono);color:var(--muted);padding-top:3px}.cu h3{font:600 18px/25px var(--serif);margin:0}.cu p{margin:4px 0 0;font-size:16px;line-height:25px}.cu .cite{margin-top:4px}.tag.conf{background:#e3efe6;color:#23613b}.tag.likely{background:#f6ecd4;color:#7a5600}.kick{font:700 11px/16px var(--sans);letter-spacing:.06em;color:var(--muted)}@media (max-width:560px){.cu{grid-template-columns:1fr}}
footer{border-top:1px solid var(--rule);margin-top:40px;padding:20px 0 40px;font:400 13px/20px var(--sans);color:var(--muted)}
@media (min-width:720px){h1{font-size:44px;line-height:48px}.big{grid-template-columns:repeat(4,minmax(0,1fr))}}
header.mast .tag{display:block;letter-spacing:0;padding:0}
nav.sections{gap:0 18px}nav.sections a{display:inline-block;padding:7px 0}
@media (min-width:900px){header.mast{text-align:center}nav.sections{justify-content:center}}
th.n{font-family:var(--sans);font-size:13px;white-space:normal}
.jump{display:flex;flex-wrap:wrap;gap:8px}.jump a{display:inline-block;min-width:40px;padding:8px 0;text-align:center;border:1px solid var(--rule);background:var(--raised);text-decoration:none;font:500 15px/20px var(--sans)}
td>a:only-child{display:inline-block;padding:4px 0}
.tablewrap.scrolls::before{content:"Swipe the table for more →";display:block;position:sticky;left:0;font:500 12px/16px var(--sans);color:var(--muted);margin:0 0 4px}
@media (max-width:560px){
body{font-size:17px;line-height:27px}
.wrap{padding:0 16px}
.tablewrap{margin:0 0 16px;padding:0}
h1{font-size:30px;line-height:36px}.deck{font-size:19px;line-height:27px}
h2{font-size:22px;line-height:28px;margin-top:32px;padding-top:20px}
.feed h3{font-size:22px;line-height:28px}
.big b{font-size:26px;line-height:32px}
table{font-size:13px;line-height:18px}
th,td{padding:6px 8px 6px 0}td.n{font-size:12px}
.tablewrap.scrolls th:first-child,.tablewrap.scrolls td:first-child{position:sticky;left:0;background:var(--paper);z-index:1;box-shadow:6px 0 6px -6px rgba(0,0,0,.25)}
details summary{padding:10px 0}
.cite{font-size:12px;line-height:18px;overflow-wrap:anywhere}
}
"""
HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="author" content="Liam Freaney">
<link rel="canonical" href="https://providenceontherecord.org/{path}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:site_name" content="Providence, on the record"><meta property="og:type" content="website">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="https://providenceontherecord.org/{path}"><meta property="og:image" content="https://providenceontherecord.org/icon-512.png"><meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;700&family=Roboto+Mono&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css"></head><body>
<div class="wrap"><header class="mast"><a class="name" href="{root}">Providence, on the record</a>
<div class="tag"><a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · reporting built on the public record</div>
<nav class="sections"><a href="{root}off-the-roll/">Off the Roll</a><a href="{root}housing/">Housing</a><a href="{root}311/">311</a><a href="{root}downtown-ledger/">Downtown Ledger</a>
<a href="{root}inside-the-line/">Inside the Line</a><a href="{root}replays/">Replays</a><a href="{root}coming-up/">Coming up</a><a href="https://providenceontherecord.substack.com">Reporting</a><a href="{root}about/">About</a></nav></header>
"""
FOOT = """<footer>Every figure on this site comes from a public record, named where it is used. Corrections go at the top of the page they correct, dated.
Nothing here is opinion. Where a number is a model rather than a record, it is labeled <span class="tag model">MODEL</span>.</footer></div>
<script>function sw(){for(const t of document.querySelectorAll(".tablewrap"))t.classList.toggle("scrolls",t.scrollWidth>t.clientWidth+1)}sw();addEventListener("resize",sw)</script></body></html>"""

def page(title, desc, root, body, path=""):
    return HEAD.format(title=e(title), desc=e(desc), root=root, path=path) + body + FOOT

# ---------------------------------------------------------------- data
roll = json.load(open(U / "roll-summary.json"))
groups = json.load(open(U / "exempt-groups.json"))
tsa = json.load(open(U / "tsa-ledger.json"))
inc = json.load(open(U / "incidence.json"))
inst = list(csv.DictReader(open(U / "institutions.csv")))
sp = json.load(open(U / "state-pilot.json"))
rep = json.load(open(U / "tsa-report-fy2025.json"))
pil = json.load(open(U / "pilots.json"))
T = roll["totals"]; R = roll["by_regime"]

# Institutions now come from the records platform (../records/products), built from core by the same code
# that builds Boston. ../untaxed stays as a cross-check: the build stops if the two disagree.
REC = HERE.parent / "records" / "products" / "off-the-roll"
PV = sorted((REC / "pvd").glob("v*"), key=lambda p: [int(x) for x in p.name[1:].split(".")])[-1]
prod = {r["owner_uid"]: r for r in csv.DictReader(open(next(PV.glob("institutions_pvd_*.csv"))))}
UID = {"Brown University": "pvd:brown", "RISD": "pvd:risd", "Providence College": "pvd:pc", "Johnson & Wales": "pvd:jwu",
       "Brown University Health": "pvd:buh", "Care New England": "pvd:cne", "Providence Place": "pvd:providence-place"}
for r in inst:
    p = prod[UID[r["institution"]]]
    got = (int(p["exempt_parcels"]), int(p["exempt_value"]), float(p["agreement_cash"] or 0))
    want = (int(r["parcels"]), int(r["exempt_value"]), float(r["pilot_paid"]))
    assert got == want, f'records and untaxed disagree on {r["institution"]}: {got} vs {want}'
    r["exempt_value"], r["parcels"], r["pilot_paid"] = p["exempt_value"], p["exempt_parcels"], p["agreement_cash"] or "0"

# ---------------------------------------------------------------- untaxed page
b = []
b.append(f'<main><div class="dateline">{DATELINE}</div>')
b.append('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: The year-by-year table on this page, and its data file, put every payment under Brown&#8217;s own 10-year agreement one fiscal year early: $6 million in fiscal 2024 and 2025, $5 million in 2026 and 2027, $4 million in 2028 through 2033. <a href="https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf">The agreement</a>, section II, makes the first payment due Aug. 1, 2024, and the others each July 1 from 2025 to 2033. The City&#8217;s fiscal year starts July 1, so the payments are $6 million in fiscal 2025 and 2026, $5 million in 2027 and 2028, and $4 million in 2029 through 2034. Brown reports paying $6 million under it in <a href="https://www.brown.edu/sites/default/files/2025-11/brown-community-contributions-fy25_fnl_0.pdf">fiscal 2025</a> and again in <a href="https://www.brown.edu/sites/default/files/brown-providence/OCE_FY26_Community_Benefits_Report_MP-4691.pdf">fiscal 2026</a>. The $46 million total and the four colleges&#8217; joint payments have not changed.</p>')
b.append('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Oct. 1, 2026: An earlier version of this page got six institutions&#8217; payments wrong. It gave Brown&#8217;s fiscal 2025 payment as $7 million, the first-year figure reported in 2023; Brown reports paying $11.1 million. It listed RISD and Johnson &amp; Wales at $625,000 and Providence College at $725,000; the 2023 agreement&#8217;s schedule for fiscal 2025 sets them at $612,000, $612,000 and $739,500. It said no payment from Care New England had been found; Care New England paid $350,000 in 2024. And it gave Providence Place&#8217;s payment as about $500,000 a year; it is about $1 million.</p>')
b.append(f'<h1>${T["exempt"]/1e9:.1f} Billion of Providence&#8217;s ${T["assessed"]/1e9:.0f} Billion in Property Is Exempt From Full Taxation</h1>')
b.append(f'<p class="deck">Colleges, hospitals, government, churches, a shopping mall and 80 owners under tax agreements pay the City less than the full rate. The rest of the city&#8217;s taxpayers carry the {money(T["taxes"],1)} levy.</p>')
b.append('<p class="byline">By <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · Off the Roll · from the City&#8217;s 2025 tax roll</p>')
b.append('<div class="big">'
         f'<div><b>{T["exempt"]/T["assessed"]:.0%}</b><span>of assessed value exempt</span></div>'
         f'<div><b>{money(R["fully exempt"]["exempt"],1)}</b><span>fully exempt, {R["fully exempt"]["parcels"]:,} parcels</span></div>'
         f'<div><b>{money(tsa["abated"],1)}</b><span>abated under tax stabilization agreements, one year</span></div>'
         f'<div><b>{money(T["taxes"],1)}</b><span>levied on everyone else</span></div></div>')

b.append('<h2>Four ways property comes off the roll</h2>')
b.append('<p>The City&#8217;s 2025 roll lists every parcel with its assessed value, the part exempt from tax and the tax billed. Each reduced parcel falls under one of four regimes.</p>')
rows = [("Fully exempt: schools, hospitals, government, churches, charities", R["fully exempt"]),
        ("Tax stabilization agreements (RIGL 44-3-9)", R["tax stabilization agreement"]),
        ("8% affordable-housing law (RIGL 44-5-13.11)", R["8% affordable-housing law"]),
        ("Homestead exemption, owner-occupied homes", R["homestead exemption"])]
b.append('<div class="tablewrap"><table><tr><th>Regime</th><th class="n">Parcels</th><th class="n">Exempt value</th><th class="n">Tax billed</th></tr>')
for name, x in rows:
    b.append(f'<tr><td>{e(name)}</td><td class="n">{x["parcels"]:,}</td><td class="n">{money(x["exempt"])}</td><td class="n">{money(x["taxes"])}</td></tr>')
b.append(f'<tr class="total"><td>Whole city</td><td class="n">{T["parcels"]:,}</td><td class="n">{money(T["exempt"])}</td><td class="n">{money(T["taxes"])}</td></tr></table></div>')
b.append(f'<p class="cite">City of Providence 2025 Property Tax Roll (data.providenceri.gov), {T["parcels"]:,} parcels after removing duplicate rows. Full rate read from the roll: commercial ${roll["full_rate"]["commercial_per_1000"]:.2f}, residential ${roll["full_rate"]["residential_per_1000"]:.2f} per $1,000.</p>')

b.append('<h2>Who holds the fully exempt property</h2>')
b.append(f'<p>Of the {money(groups["total_exempt"])} that pays nothing, {money(groups["government"])} belongs to the City, the State, the federal government, public authorities and the railroad, none of which the City can tax. The other {money(groups["private"])} is private. At the full commercial rate it would owe {money(groups["private_full_rate_tax"])} a year.</p>')
b.append('<div class="tablewrap"><table><tr><th>Holder</th><th class="n">Parcels</th><th class="n">Exempt value</th><th class="n">At full rate</th></tr>')
for k, g in groups["groups"].items():
    b.append(f'<tr><td>{e(k[0].upper()+k[1:])}</td><td class="n">{g["parcels"]:,}</td><td class="n">{money(g["exempt"])}</td><td class="n">{money(g["full_rate_tax"])}</td></tr>')
b.append('</table></div>')

b.append('<h2>The institutions: full rate against what they pay</h2>')
b.append('<p>The largest private holders make voluntary payments to the City under negotiated agreements, called payments in lieu of taxes. Here is each one&#8217;s exempt property at the full rate, set against its payment.</p>')
b.append('<div class="tablewrap"><table><tr><th>Institution</th><th class="n">Exempt value</th><th class="n">At full rate</th><th class="n">Pays the City</th><th class="n">Share</th></tr>')
for r in inst:
    paid = float(r["pilot_paid"]); full = float(r["full_rate_tax"])
    ptxt = money(paid, 2) if paid else "none found"
    if r["pilot_year"] == "approx.": ptxt = "~" + ptxt
    b.append(f'<tr><td>{e(r["institution"])}</td><td class="n">{money(r["exempt_value"])}</td><td class="n">{money(full)}</td><td class="n">{ptxt}</td><td class="n">{r["share_paid"]}</td></tr>')
b.append('</table></div>')
b.append('<p class="cite">Payments: Brown, $11.1 million in direct voluntary payments in fiscal 2025, from Brown&#8217;s Community Contributions to the City of Providence report (Brown Daily Herald, Dec. 2025). RISD, Providence College and Johnson &amp; Wales, fiscal 2025 payments as scheduled in Exhibit A of the 2023 agreement. Brown University Health, agreement signed Nov. 15, 2024: $750,000 in 2024 and in 2025, with no payment scheduled for 2026, City of Providence and Boston Globe, Oct. 1, 2024. Care New England, $350,000 in 2024 under an agreement with one year left, Boston Globe, Oct. 1, 2024. Providence Place, about $1 million a year under its agreement, Boston Globe, Apr. 30 and Aug. 20, 2026. RISD&#8217;s parcels carry no owner name on the roll and are matched by RISD&#8217;s mailing address, 2 College St. Exempt value and parcels from Off the Roll&#8217;s owner-level file, <a href="data/institutions_pvd_2025.csv">institutions_pvd_2025.csv</a>, which also covers every other organization on the roll.</p>')
b.append('<p>Brown pays under two agreements. The first, a 20-year agreement signed in 2023 with RISD, Providence College and Johnson &amp; Wales, sets each college&#8217;s payment for every year through fiscal 2043. It rises 2 percent a year in years two through five, 2.5 percent in years six through ten, 2.75 percent in years eleven through fifteen and 3 percent in the last five. The second, Brown&#8217;s alone, runs 10 years: $6 million in each of the first two years, $5 million in each of the next two and $4 million in each of the last six. Brown can earn credits against it for development that adds to the tax rolls or for property returned to them.</p>')
cs = moa.load()
D = lambda v: f"${v:,}"
trs = "".join(f'<tr><td>{r["fy"]}</td><td class="n">{D(r["brown"])}</td><td class="n">{D(r["brown_moa"]) if r["brown_moa"] else "–"}</td><td class="n">{D(r["risd"])}</td><td class="n">{D(r["pc"])}</td><td class="n">{D(r["jwu"])}</td></tr>' for r in cs["rows"])
CT = cs["totals"]
b.append('<details><summary>Every year, fiscal 2024 to 2043</summary><div class="tablewrap"><table><tr><th>Fiscal year</th><th class="n">Brown, joint</th><th class="n">Brown, own</th><th class="n">RISD</th><th class="n">PC</th><th class="n">J&amp;W</th></tr>'
         + trs + f'<tr class="total"><td>Total</td><td class="n">{D(CT["brown"])}</td><td class="n">{D(CT["brown_moa"])}</td><td class="n">{D(CT["risd"])}</td><td class="n">{D(CT["pc"])}</td><td class="n">{D(CT["jwu"])}</td></tr></table></div>'
         '<p class="cite">2023 Memorandum of Understanding, Exhibit A, and Brown&#8217;s 2023 Memorandum of Agreement, both as posted by Brown University. Full schedule: <a href="data/college-schedule.json">college-schedule.json</a>.</p></details>')
b.append('<p>Providence Place was sold out of receivership on Aug. 20, 2026, to Pyramid Management Group and Paolino Properties for $133 million, less than a fifth of its $730.8 million assessment on the 2025 roll. Its agreement with the City expires in 2028.</p>')
b.append('<p class="cite">Brown University, Sept. 5 and Oct. 5, 2023; Boston Globe, Apr. 30 and Aug. 20, 2026.</p>')
b.append(f'<p>The State also pays Providence for part of what it loses on college and hospital property. The law sets the reimbursement at up to 27 percent of the tax the property would have paid. Providence reported {money(sp["reported_base"])} in such tax. The State paid the City {money(sp["fy2025_payment"])} in fiscal 2025, and the enacted budget for fiscal 2026 gives {money(sp["fy2026_enacted"])}. This is State aid to the City. It is not money from the institutions, and it does not change what they pay.</p>')
b.append('<p class="cite">House Fiscal Advisory Staff, Local Aid, 2025 edition, Appendix VII; FY 2026 Budget as Enacted: State Aid to Local Governments. RIGL 45-13-5.1. Full figures: <a href="data/state-pilot.json">state-pilot.json</a>.</p>')

b.append('<h2>Tax stabilization agreements</h2>')
b.append(f'<p>A tax stabilization agreement fixes a developer&#8217;s tax bill below the full rate for a set term, in exchange for building. The 2025 roll carries {tsa["parcels"]} parcels under these agreements, held by {tsa["owners"]} owners. They were billed {money(tsa["billed"])}; at the full rate they would owe {money(tsa["full_rate"])}. The difference is {money(tsa["abated"])} in one year.</p>')
a = tsa["city_audit_fy2025"]
b.append(f'<p>The City&#8217;s Internal Auditor counts it the same way. Its FY2025 report lists {a["agreements"]} agreements billed {money(a["billed"])} against {money(a["full_rate"])} at full rate: {money(a["abated"])} abated, at the rates before the 2025 revaluation.</p>')
b.append('<div class="tablewrap"><table><tr><th>Owner</th><th>Address</th><th class="n">Billed</th><th class="n">At full rate</th><th class="n">Abated</th></tr>')
for d in tsa["ledger"][:20]:
    b.append(f'<tr><td>{e(tc(d["owner"]))}</td><td>{e(tc(d["addresses"][0]))}</td><td class="n">{money(d["billed"])}</td><td class="n">{money(d["full_rate"])}</td><td class="n">{money(d["abated"])}</td></tr>')
b.append('</table></div><p class="cite">The 20 largest by abatement. Full list: <a href="data/tsa-ledger.json">tsa-ledger.json</a>. City of Providence, Office of the Internal Auditor, Report on Tax Stabilization Agreements, Fiscal Year 2025.</p>')
REQ = [("annual_report", "Annual report filed with the City Clerk"), ("parks_fee", "Parks fee paid"),
       ("monitoring_fee", "Monitoring fee paid"), ("first_source", "First Source hiring agreement"),
       ("mbe_wbe", "Minority- and women-owned business participation"), ("apprenticeship", "Apprenticeship requirement")]
def cnt(k, v): return sum(1 for r in rep if r["compliance_norm"][k] == v)
sav = [r["savings_to_date"] for r in rep if r.get("savings_to_date")]
b.append('<h3 style="font:600 20px/26px var(--serif);margin:28px 0 8px">Who kept the terms</h3>')
b.append(f'<p>Each agreement comes with conditions: an annual report, fees, hiring rules. The Internal Auditor checked each of the {len(rep)} agreements against its conditions. {cnt("annual_report","no")} owners did not file the required annual report. For most of the hiring conditions, the auditor could not say whether they were met. The report puts the owners&#8217; savings to date at {money(sum(sav))} across the {len(sav)} agreements where it gives a figure.</p>')
b.append('<div class="tablewrap"><table><tr><th>Condition</th><th class="n">Met</th><th class="n">Not met</th><th class="n">Could not tell</th><th class="n">Not required</th></tr>')
for k, label in REQ:
    b.append(f'<tr><td>{label}</td><td class="n">{cnt(k,"yes")}</td><td class="n">{cnt(k,"no")}</td><td class="n">{cnt(k,"unable to determine")+cnt(k,"not given")}</td><td class="n">{cnt(k,"not required")}</td></tr>')
ZERO = ('<p>On the 2025 roll, 34 parcels held by 14 owners carry the stabilization-agreement code and are billed $0. Thirteen are condominium units at 225 Weybosset St., which the auditor lists as one agreement, held by HM Ventures Group 8 LLC and billed $77,488 for 2024. By the 2025 roll the building had been split into units with new owners, and none of them is billed. Eighteen belong to Roger Williams General Hospital and Prospect CharterCare SJHSRI, covered by the City&#8217;s 2014 CharterCARE agreement, for which the auditor&#8217;s report lists no bills. Sharpe Building Associates was billed $787,718 under its agreement for 2024, according to the auditor, and shows $0 at 35 Holden St. Two owners on the list, Valley Stream Property LLC at 50 Convent St. and 45 Parade Street LLC, do not appear among the auditor&#8217;s 66 agreements at all.</p>')
b.append('</table></div><p class="cite">City of Providence, Office of the Internal Auditor, Report on Tax Stabilization Agreements, FY2025, Exhibit 1, one entry per agreement. &#8220;Could not tell&#8221; includes entries the report left blank. Every agreement, with its answers: <a href="data/tsa-report-fy2025.json">tsa-report-fy2025.json</a>.</p>')
b.append(ZERO)

# B1556: new housing in the regimes - HELD (new_housing_row.RELEASE False); NEWHOUSING_PREVIEW=1 for a local look
import os, new_housing_row
NEWHOUSING_ON = new_housing_row.RELEASE or bool(os.environ.get("NEWHOUSING_PREVIEW"))
if NEWHOUSING_ON:
    b.append(new_housing_row.render())
b.append('<h2>Who carries it</h2>')
b.append(f'<p><span class="tag model">MODEL</span> The City sets its budget first and its tax rates second, so revenue not collected from one parcel is collected from the others. Holding the {money(inc["levy"])} levy fixed, this is what each regime means for the median owner-occupied home, billed ${inc["median_homestead_bill"]:,.0f}, and the median two-to-five-family building a landlord rents out, billed ${inc["median_2to5_rental_bill"]:,.0f}.</p>')
b.append('<div class="tablewrap"><table><tr><th>If this were collected</th><th class="n">Share of levy</th><th class="n">Homeowner</th><th class="n">2–5 family rental</th></tr>')
for r in inc["regimes"]:
    b.append(f'<tr><td>{e(r["regime"])}</td><td class="n">{r["share_of_levy"]:.1%}</td><td class="n">−${r["homestead_saves"]:,}</td><td class="n">−${r["rental2_5_saves"]:,}</td></tr>')
b.append('</table></div><p class="cite">Each row is computed on its own; the rows do not add. The model assumes the levy would not rise to absorb the money.</p>')

b.append('<h2>Next to Boston</h2><p>Boston publishes what each of its colleges and hospitals is asked to pay and what it pays. '
         '<a href="boston/">Providence and Boston, side by side</a>: cash paid per $1,000 of exempt property, from both cities&#8217; tax rolls. '
         '<a href="terms/">Asked and paid</a>: Providence&#8217;s agreements on Boston&#8217;s terms, institution by institution, and the City&#8217;s 66 tax stabilization agreements.</p>')
b.append('<h2>Not yet on the record</h2><ul class="open">'
         '<li>Whether Care New England&#8217;s agreement was renewed after 2025, and for how much.</li>'
         '<li>What Brown University Health pays in 2026, a year its agreement schedules no payment.</li>'
         '<li>What Providence Place&#8217;s new owners will pay after the agreement expires in 2028, and the mall&#8217;s next assessment.</li>'
         '<li>Whether Roger Williams Medical Center&#8217;s new nonprofit owner, Centurion, has agreed to a payment in lieu of taxes. The hospital was billed $2.42 million on the 2025 roll under its 2014 agreement; as a nonprofit it owes no property tax. Its back taxes are being paid at $218,937 a quarter from Oct. 1, 2026, about $3.7 million of the $10.29 million owed for 2024 and 2025.</li>'
         '<li>Why the 34 parcels above are billed $0, and whether the two owners missing from the auditor&#8217;s list hold agreements at all. These are questions for the Tax Assessor.</li></ul>')
b.append('<h2>Data</h2><p>Every table above is built from these files: '
         '<a href="data/roll-summary.json">roll-summary.json</a> · <a href="data/exempt-groups.json">exempt-groups.json</a> · '
         '<a href="data/institutions.csv">institutions.csv</a> · <a href="data/tsa-ledger.json">tsa-ledger.json</a> · '
         '<a href="data/incidence.json">incidence.json</a> · <a href="data/state-pilot.json">state-pilot.json</a> · '
         '<a href="data/tsa-report-fy2025.json">tsa-report-fy2025.json</a> · <a href="data/college-schedule.json">college-schedule.json</a>. '
         f'Every organization on the roll, with its exempt, agreement and taxed property and what it pays: <a href="data/institutions_pvd_2025.csv">institutions_pvd_2025.csv</a> ({e(PV.name)}), '
         '<a href="data/dictionary.json">dictionary.json</a>. Free to use with credit to Providence, on the record (CC BY 4.0). Archived with a DOI: <a href="https://doi.org/10.6084/m9.figshare.35270620">doi:10.6084/m9.figshare.35270620</a>.</p></main>')

# The sections folded in from sibling projects, below: slug, old address, source folder if not the slug, body attributes.
FOLDS = [("downtown-ledger", "https://downtownledger.com"),
         ("inside-the-line", "https://insidetheline.org"),
         ("bike-crashes", None, "ri-bike-crashes", 'data-town="Providence"')]
# Dec 22 2026: stop here, before site/ is cleared, if a sibling's unreleased page would go out (fold_guard.py)
import fold_guard
_watched = fold_guard.check(HERE.resolve(), [s for a in FOLDS for s in fold_guard.sources(HERE.resolve(), a[0], *a[2:3])])

if SITE.exists(): shutil.rmtree(SITE)
(SITE / "off-the-roll/data").mkdir(parents=True, exist_ok=True)
# static/ is copied verbatim into site/ (offer PDFs live in static/offers; site/ is rebuilt from scratch each time)
_static = pathlib.Path(__file__).resolve().parent / "static"
if _static.exists(): shutil.copytree(_static, SITE, dirs_exist_ok=True)
# Housing permits product offer: HELD (B1447c). Copies the spec sheet and data dictionary from ../housing/product/v0.3
# (rebuilt by housing/specsheet.py) into /offers/housing-permits/ at build time - never a hand copy. Off until Liam
# flips OFFER_HOUSING_RELEASE; OFFER_PREVIEW=1 python3 build.py for a local look (./deploy rebuilds without it).
import os
OFFER_HOUSING_RELEASE = False
if OFFER_HOUSING_RELEASE or os.environ.get("OFFER_PREVIEW"):
    _hp = pathlib.Path(__file__).resolve().parent.parent / "housing" / "product" / "v0.3"
    _missing = [f for f in ("SPEC-SHEET.pdf", "DATA-DICTIONARY.md") if not (_hp / f).exists()]
    if _missing: raise SystemExit(f"build.py: housing offer is on but {_missing} missing in {_hp}; run housing/specsheet.py")
    (SITE / "offers/housing-permits").mkdir(parents=True, exist_ok=True)
    shutil.copy(_hp / "SPEC-SHEET.pdf", SITE / "offers/housing-permits/Housing-Permits-Data-Spec-Sheet.pdf")
    shutil.copy(_hp / "DATA-DICTIONARY.md", SITE / "offers/housing-permits/DATA-DICTIONARY.txt")
(SITE / "off-the-roll/index.html").write_text(page("Off the Roll — Providence, on the record",
    "What Providence doesn't tax: exempt property, payments in lieu of taxes and tax stabilization agreements, from the City's 2025 tax roll.",
    "../", "".join(b), "off-the-roll/"))
for f in ["roll-summary.json", "exempt-groups.json", "institutions.csv", "tsa-ledger.json", "incidence.json", "pilots.json", "state-pilot.json", "tsa-report-fy2025.json", "college-schedule.json"]:
    (names_out.ledger if f == "tsa-ledger.json" else shutil.copy)(U / f, SITE / "off-the-roll/data" / f)
names_out.owners(next(PV.glob("institutions_pvd_*.csv")), SITE / "off-the-roll/data/institutions_pvd_2025.csv")
shutil.copy(PV / "dictionary.json", SITE / "off-the-roll/data/dictionary.json")
if NEWHOUSING_ON:
    shutil.copy(U / "new-housing.csv", SITE / "off-the-roll/data/new-housing.csv")

# ---------------------------------------------------------------- housing
import housing
HZ = housing.render(page, e, SITE, DATELINE)

# ---------------------------------------------------------------- Providence and Boston
import compare
CZ = compare.render(page, e, SITE, DATELINE)
import terms
terms.render(page, e, SITE, DATELINE)
import front_door
FZ = front_door.render(page, e, SITE, DATELINE)
# The 311 vote, counted (Dec 7 2026): /311/vote/, from data/311-vote.json. python3 vote311.py count refreshes it.
import vote311
VZ = vote311.render(page, e, SITE, DATELINE)
# Write to 311 in a sentence (Dec 2026): /311/desk/, from data/311-desk.json and data/311-desk-matcher.js (tested in ../pvd311/desk).
import desk311
DZ = desk311.render(page, e, SITE, DATELINE)
# Who answers 311, and what the City budgets for them (Dec 2026): /311/teams/, from data/311-teams.json (python3 teams311.py count).
import teams311
TZ = teams311.render(page, e, SITE, DATELINE)
import rent
RZ = rent.render(page, e, SITE, DATELINE)
import sewer
SZ = sewer.render(page, e, SITE, DATELINE)
import cliffs
KZ = cliffs.render(page, e, SITE, DATELINE)
import el_nino
NZ = el_nino.render(page, e, SITE, DATELINE)
import compared
PZ = compared.render(page, e, SITE, DATELINE)
import wards_page
WZ = wards_page.render(page, e, SITE, DATELINE)
# Replays: four public-data replays under /replays/ (static bundles in static/replays; replays.py writes the index).
import replays
RPZ = replays.render(page, e, SITE, DATELINE)
# Flood: HELD (B694). Built only when flood.RELEASE is True (Liam's 'ship it'), or locally with
# FLOOD_PREVIEW=1 python3 build.py; ./deploy wipes site/ and rebuilds without it, so a preview never ships.
import flood, os
if flood.RELEASE or os.environ.get("FLOOD_PREVIEW"):
    FLZ = flood.render(page, e, SITE, DATELINE)
# Fire response: HELD (B1411b), same rule as flood: FIRE_PREVIEW=1 python3 build.py for a local look.
import fire_response
if fire_response.RELEASE or os.environ.get("FIRE_PREVIEW"):
    FRZ = fire_response.render(page, e, SITE, DATELINE)
# The sixth apartment: HELD (B1447f), same rule: APT_PREVIEW=1 python3 build.py for a local look.
import apartments
if apartments.RELEASE or os.environ.get("APT_PREVIEW"):
    APZ = apartments.render(page, e, SITE, DATELINE)
# Bike crashes: built in ../ri-bike-crashes (pipeline/build_from_373.py), folded below.
# Dec 23 2026: the build stops if that file carries a report number, a day or time on a fatal or serious-injury crash, or a house
# number, or if ../ri-bike-crashes is older than its check (merge its branch bike-wards into local master).
import sys; sys.path.insert(0, str(HERE.parent / "ri-bike-crashes" / "pipeline"))
import check_public
check_public.check(HERE.parent / "ri-bike-crashes" / "site" / "data" / "crashes.json")
_bk = json.load(open(HERE.parent / "ri-bike-crashes" / "site" / "data" / "crashes.json"))
_mo = ["January","February","March","April","May","June","July","August","September","October","November","December"]
BZ = {"n": _bk["meta"]["n"], "y0": _bk["meta"]["first"][:4],
      "last": f'{_mo[int(_bk["meta"]["last"][5:7]) - 1]} {_bk["meta"]["last"][:4]}',
      "pvd": _bk["cols"]["town"].count(_bk["dict"]["town"].index("Providence"))}

# ---------------------------------------------------------------- home
h = ['<main><div class="dateline">PROVIDENCE</div><h1>Providence, on the record</h1>'
     '<p class="deck">Reporting and public records on the City of Providence: what it owns, what it taxes, what it builds and who pays.</p>'
     '<div class="feed">']
items = [("off-the-roll/", "OFF THE ROLL", f'${T["exempt"]/1e9:.1f} billion of Providence&#8217;s ${T["assessed"]/1e9:.0f} billion in property is exempt from full taxation',
          "Colleges, hospitals, government, a mall and 80 owners under tax agreements, set against what they pay the City."),
         ("housing/", "HOUSING · NEW", f'Providence permitted {HZ["doh"]:,} new homes in 2025, or {HZ["census"]:,}, depending on which government count you read',
          f'The State wants {HZ["goal"]:,} over five years. Its count of permits and the Census Bureau&#8217;s disagree by more than two to one.'),
         ("rent-stabilization/rings/", "RENT STABILIZATION · NEW", "Three versions of a rent cap for Providence, none of them in force, and who each one leaves in the dark",
          "A full rent registry, a list of units, or the vetoed ordinance as written: who would be covered, what each would cost to run, who would pay, and a backtest of the flat 4 percent since 2015."),
         ("rent-stabilization/", "RENT STABILIZATION", f'The vetoed rent stabilization ordinance would reach roughly {RZ["low"]} to {RZ["high"]} percent of Providence&#8217;s rental homes',
          "It is not in force. Not the fewer than 44 percent the City&#8217;s finance chief told the Council: a parcel-by-parcel count from the City&#8217;s own records."),
         ("cliffs/", "2028 · NEW", "In 2028 the mall&#8217;s tax agreement ends, every assessment resets, and two institutional payments change",
          "The events that change who pays for Providence, by stage and date, each with its record."),
         ("el-nino/", "EL NIÑO · NEW", "El Niño 2026–27 and Rhode Island",
          "Providence winters, river peaks, winter flounder in the bay and heating oil, from the public record. A series to come."),
         ("sewer/", "WHO PAYS · NEW", "Providence houses of up to six units pay the Bay Commission $309.87 a year per apartment before using any water",
          "Principal and interest take 41 percent of what the Commission raises. Its sewer-overflow project, which includes a 2.2-mile tunnel, is now put at $1.4 billion. There is no discount for households that can&#8217;t pay."),
         ("wards/", "BY WARD · NEW", f'The vetoed rent ordinance would reach {WZ["hi"]} percent of rental units in Ward {WZ["hi_ward"]} and {WZ["lo"]} percent in Ward {WZ["lo_ward"]}',
          "Rent coverage, crashes, untaxed property and the tax-sale list, for each of the 15 City Council wards."),
         ("compared/", "COMPARED", "Three bills Providence pays, set against other places",
          "The sewer-overflow tunnels, the dams upstream, and the line against the sea."),
         ("311/", "311 · NEW", f'Providence&#8217;s 311 logged {FZ["web"]:,} of its {FZ["total"]:,} cases this year as &#8220;Web.&#8221; Its New Request button leads to a sign-in screen',
          f'{FZ["guest"]:,} came through the guest form. What PVD311 publishes, what its menu of {FZ["types"]} case types asks, and who files.'),
         ("downtown-ledger/", "DOWNTOWN LEDGER", "What downtown has, what it lacks, and how long the missing takes to arrive",
          "Workers, storefronts, transit and the walk between them, measured."),
         ("inside-the-line/", "INSIDE THE LINE", "Who the hurricane barrier protects",
          "Elevation, parcels, people and jobs behind the Fox Point barrier, and the water on the other side."),
         ("bike-crashes/", "BIKE CRASHES · NEW", f'Police reported {BZ["n"]:,} crashes involving a bicycle in Rhode Island from {BZ["y0"]} to {BZ["last"]}; {BZ["pvd"]:,} were in Providence',
          "Every one RIDOT produced in records request 26-373, mapped, with where they cluster and what the file leaves out."),
         ("coming-up/", "COMING UP", "What is scheduled, with a source for every date", "Hearings, deadlines, elections and agreements that run out, in Providence and at the State House."),
         ("https://providenceontherecord.substack.com", "REPORTING", "The stories", "Reporting built on the documents, on Substack.")]
for href, kicker, title, deck in items:
    h.append(f'<article><div class="kicker">{kicker}</div><h3><a href="{href}">{title}</a></h3><p>{deck}</p></article>')
h.append('</div></main>')
(SITE / "index.html").write_text(page("Providence, on the record — Liam Freaney",
    "Reporting and public records on the City of Providence, by Liam Freaney.", "", "".join(h)))
(SITE / "style.css").write_text(CSS)
shutil.copy(HERE / "fold.css", SITE / "fold.css")

# ---------------------------------------------------------------- folded sections
# Downtown Ledger and Inside the Line are built in their own folders (../downtown-ledger,
# ../inside-the-line; run their ./build first). Their built site/ is copied here under a
# path prefix, root-absolute links are re-pointed, and a one-line strip links back home.
NEW = "https://providenceontherecord.org"
ROOTS = r"(?:about|data|fonts|ledger|photos|places|streets|walks|style|og)"
LINK = re.compile(r'(["\'(`])/(?=' + ROOTS + r'\b|#|["\'])')
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;700&family=Roboto+Mono&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">'
         '<link rel="stylesheet" href="/fold.css">')
NAV = [("off-the-roll", "Off the Roll"), ("housing", "Housing"), ("311", "311"), ("downtown-ledger", "Downtown Ledger"),
       ("inside-the-line", "Inside the Line"), ("replays", "Replays"), ("coming-up", "Coming up")]
def mast(slug):
    links = "".join(f'<a href="/{h}/"' + (' class="on" aria-current="page"' if h == slug else "") + f'>{t}</a>' for h, t in NAV)
    return ('<div class="potr-mast"><a class="name" href="/">Providence, on the record</a>'
            '<div class="tagline"><a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · reporting built on the public record</div>'
            f'<nav aria-label="Providence, on the record">{links}<a href="https://providenceontherecord.substack.com">Reporting</a><a href="/about/">About</a></nav></div>')
BODYCLASS = {"downtown-ledger": "potr-dl", "inside-the-line": "potr-itl", "bike-crashes": "potr-bk"}
import fold_meta      # canonical address and share tags for the folded pages
def fold(slug, old, src_dir=None, body_attr=""):
    dst, pre = SITE / slug, f"/{slug}/"
    for src, to in fold_guard.sources(HERE.resolve(), slug, src_dir):      # held names stay out: fold_guard.HELD
        shutil.copytree(src, SITE / to, ignore=fold_guard.skip_held, dirs_exist_ok=True)
    n = 0
    for f in dst.rglob("*"):
        # never rewrite third-party code: in maplibre-gl.js "/" is an operator, not a link
        if f.suffix not in (".html", ".css", ".js") or "vendor" in f.relative_to(dst).parts: continue
        t = f.read_text()
        if old: t = t.replace(old + "/", NEW + pre).replace(old, NEW + pre[:-1])
        t, k = LINK.subn(lambda m: m.group(1) + pre, t); n += k
        if f.suffix == ".html":
            if body_attr: t = t.replace("<body>", f"<body {body_attr}>", 1)
            rel = f.relative_to(SITE).as_posix(); t = fold_meta.titled(t, rel)
            t = t.replace("</head>", FONTS + fold_meta.tags(t, rel) + "</head>", 1)
            t = re.sub(r"<body([^>]*)>", lambda m: f'<body class="{BODYCLASS[slug]}"{m.group(1)}>' + mast(slug), t, count=1)
        f.write_text(t)
    print(f"folded {slug}: {sum(1 for _ in dst.rglob('*.html'))} pages, {n} links re-pointed")
for _args in FOLDS: fold(*_args)
# Rent stabilization in rings: ../rent-coverage/rings/site under the masthead at /rent-stabilization/rings/ (rings.py)
import rings
rings.render(SITE, mast, FONTS)


# ---------------------------------------------------------------- coming up
cu = json.load(open(HERE / "data" / "coming-up.json"))
CONF = {"C": "Confirmed", "L": "Likely"}
DESKW = {"pvd": "Providence", "state": "State", "econ": "Economy"}
def host(u):
    from urllib.parse import urlparse
    return urlparse(u).netloc.replace("www.", "")
def cu_item(when, title, why, conf, src, desk=None):
    tag = f'<span class="tag {"conf" if conf == "C" else "likely"}">{CONF[conf].upper()}</span>'
    dk = f'<span class="kick">{DESKW[desk].upper()}</span> ' if desk else ""
    return (f'<article class="cu"><div class="when">{e(when)}</div><div><h3>{e(title)}</h3>'
            + (f'<p>{e(why)}</p>' if why else "")
            + f'<div class="cite">{dk}{tag} <a href="{e(src)}">{e(host(src))}</a></div></div></article>')
c = ['<main><div class="dateline">PROVIDENCE · AS OF ' + datetime.date.fromisoformat(cu["as_of"]).strftime("%b. %-d, %Y").upper() + '</div>',
     '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 23, 2026: This page gave Brown&#8217;s payments to the City for fiscal 2028 as $9,493,343. They are $10,493,343: $5,493,343 under <a href="https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf">the four colleges&#8217; 2023 memorandum</a>, Exhibit A, and $5 million under <a href="https://www.brown.edu/sites/default/files/2023_MOA_amended.pdf">Brown&#8217;s own agreement</a>, section II, due July 1, 2027. The page had counted the $4 million payment that is due a year later, July 1, 2028.</p>',
     '<h1>Coming up</h1><p class="deck">What is scheduled in Providence and at the State House through March, and further out, with the source for each date.</p>',
     '<p class="cite">Confirmed: a source states the date. Likely: a statute or a past pattern sets it. Dates move; each links to where it comes from.</p>']
cur = ""
for it in sorted(cu["items"], key=lambda x: x["d"]):
    m = datetime.date.fromisoformat(it["d"]).strftime("%B %Y")
    if m != cur:
        c.append(f'<h2>{m}</h2>'); cur = m
    c.append(cu_item(it["when"], it["title"], it["why"], it["conf"], it["src"], it["desk"]))
# further out: from Off the Roll's own documents and the Downtown Ledger's projects
cs = moa.load()
fy28 = next(r for r in cs["rows"] if r["fy"] == 2028)
MOU = "https://www.brown.edu/sites/default/files/2023_MOU_proposed.pdf"
far = [
    ("2027-07-01", "About July 1, 2027", "Colleges' fiscal 2028 payments to the City due",
     f"Brown ${fy28['brown'] + fy28['brown_moa']:,} under its two agreements; Providence College ${fy28['pc']:,}; RISD ${fy28['risd']:,}; Johnson & Wales ${fy28['jwu']:,}.", "C", MOU),
    ("2027-09-30", "Sept 30, 2027", "Colleges report their community contributions for fiscal 2027",
     "Required each year by Sept 30 under the 2023 agreement.", "C", MOU),
    ("2028-01-01", "By 2028", "Brown University Health's next payment agreement",
     "Its three-year agreement schedules no payment for 2026, and the hospital group agreed to negotiate a new one to start by 2028.", "C",
     "https://www.bostonglobe.com/2024/10/01/metro/providence-lifespan-pilot-voluntary-tax-payments/"),
    ("2028-06-30", "2028", "Providence Place's tax agreement expires",
     "The mall pays about $1 million a year under it. It sold in August for $133 million against a $730.8 million assessment.", "C",
     "https://www.bostonglobe.com/2026/08/20/metro/providence-place-mall-paolino-properties-pyramid-owners/"),
]
try:
    dl = json.load(open(HERE.parent / "downtown-ledger" / "data" / "downtown.json"))
    for it in dl["items"]:
        if it.get("kind") == "project" and it.get("years_out") is not None and it.get("sources") and it["id"] != "mall-tax-cliff":
            y = datetime.date.today().year + it["years_out"]
            basis = (it.get("years_out_basis") or "").lower()
            est = "estimate" in basis
            unver = "not a verified" in basis
            src = dl["sources"].get(it["sources"][0], {}).get("url")
            if src:
                far.append((f"{y}-12-31", str(y), it["name"],
                            "An estimate from the agency's own schedule, not a date it has stated. Details on the Downtown Ledger." if est
                            else ("The year the agency has stated; not yet confirmed." if unver else "The year the agency has stated."),
                            "L" if (est or unver) else "C", src))
except FileNotFoundError:
    pass
c.append('<h2>Further out</h2>')
for d0, when, title, why, conf, src in sorted(far):
    c.append(cu_item(when, title, why, conf, src))
c.append('</main>')
(SITE / "coming-up").mkdir(exist_ok=True)
(SITE / "coming-up/index.html").write_text(page("Coming up — Providence, on the record",
    "What is scheduled in Providence and at the State House, with the source for each date.", "../", "".join(c), "coming-up/"))

# ---------------------------------------------------------------- about, sitemap, robots
ab = ['<main><div class="dateline">ABOUT</div><h1>About this site</h1>',
      '<p class="deck">Providence, on the record publishes reporting and public records on the City of Providence, by <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a>.</p>',
      '<p><img src="../liam-freaney.jpg" width="160" height="160" alt="Liam Freaney, Providence" style="border-radius:50%"></p>',
      '<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfilePage","url":"https://providenceontherecord.org/about/","dateModified":"2026-12-22","mainEntity":{"@type":"Person","name":"Liam Freaney","alternateName":"Liam Patrick Freaney","url":"https://liamfreaney.com/","image":"https://providenceontherecord.org/liam-freaney.jpg","sameAs":["https://liamfreaney.com/","https://www.youtube.com/@liamfreaney","https://www.linkedin.com/in/lfreaney/","https://pvdeye.org/author/liam-freaney/","https://liamfreaney.substack.com/","https://quackerygazette.com/","https://bsky.app/profile/liamfreaney.com","https://adplist.org/mentors/liam-freaney-mxnzocd9","https://scholar.google.com/citations?user=b8I1lHUAAAAJ","https://www.researchgate.net/profile/Liam-Freaney","https://www.instagram.com/limapapafoxtrot/"]}}</script>',
      '<h2>Liam Freaney elsewhere</h2><ul><li><a href="https://liamfreaney.com/">liamfreaney.com</a></li><li><a href="https://www.youtube.com/@liamfreaney">Walkthroughs of these sections, on YouTube</a></li><li><a href="https://www.bostonglobe.com/2026/04/27/metro/superman-building-proposed-plan-providence-ri-commentary/">Boston Globe commentary: the Superman Building plan (April 27, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/05/13/metro/commentary-ri-providence-rent-stabilization-fight/">Boston Globe commentary: the rent stabilization fight (May 13, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/06/12/metro/commentary-ri-housing-rent-stabilization/">Boston Globe commentary: housing and rent stabilization (June 12, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/07/17/metro/commentary-ri-providence-housing-bond/">Boston Globe commentary: the housing bond (July 17, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/08/20/metro/commentary-providence-ri-rent-control-primary/">Boston Globe commentary: rent control and the primary (August 20, 2026)</a></li><li><a href="https://ecori.org/when-small-problems-are-fixed-people-can-focus-on-the-bigger-issues/">ecoRI News: When Small Problems Are Fixed, People Can Focus on the Bigger Issues</a></li><li><a href="https://ecori.org/most-people-think-a-311-is-a-number-where-you-complain/">ecoRI News: Most People Think a 311 Is a Number Where You Complain</a></li><li><a href="https://ecori.org/the-fox-point-hurricane-barrier-wont-last-forever/">ecoRI News: The Fox Point Hurricane Barrier Won&#8217;t Last Forever</a></li><li><a href="https://ecori.org/waterfires-published-environmental-statement-doesnt-mention-the-river/">ecoRI News: WaterFire&#8217;s Published Environmental Statement Doesn&#8217;t Mention the River</a></li><li><a href="https://pvdeye.org/author/liam-freaney/">The Providence Eye</a></li><li><a href="https://btown.buzzsprout.com/163601/episodes/20042720-who-bears-the-cost-brown-s-expansion-on-brook-street">Bartholomewtown podcast: Who Bears the Cost? Brown&#8217;s Expansion on Brook Street (October 30, 2026)</a></li><li><a href="https://quackerygazette.com/">The Quackery Gazette</a></li><li><a href="https://www.linkedin.com/in/lfreaney/">LinkedIn</a></li><li><a href="https://adplist.org/mentors/liam-freaney-mxnzocd9">ADPList: free mentoring sessions</a></li><li><a href="https://scholar.google.com/citations?user=b8I1lHUAAAAJ">Google Scholar</a></li><li><a href="https://www.researchgate.net/profile/Liam-Freaney">ResearchGate</a></li><li><a href="https://www.instagram.com/limapapafoxtrot/">Instagram</a></li></ul>',
      '<h2>Sections</h2><ul>',
      '<li><a href="../off-the-roll/">Off the Roll</a>: property that comes off the tax roll, and what its owners pay instead.</li>',
      '<li><a href="../housing/">Housing</a>: how many homes Providence permits and builds, by every count the government keeps.</li>',
      '<li><a href="../rent-stabilization/">Rent stabilization</a>: how many of Providence&#8217;s rental homes the vetoed ordinance would cover, counted parcel by parcel.</li>',
      '<li><a href="../rent-stabilization/rings/">Rent stabilization in rings</a>: three versions of the ordinance, none in force, who each leaves in the dark, what each costs to run, and a backtest of the cap.</li>',
      '<li><a href="../cliffs/">2028</a>: the dated events that change who pays for Providence, starting with 2028.</li>',
      '<li><a href="../el-nino/">El Niño</a>: El Niño 2026–27 and its effects in Rhode Island, for people and for plants, animals and marine life.</li>',
      '<li><a href="../sewer/">Who pays for the sewer</a>: the Narragansett Bay Commission bill, what it pays for, and who can&#8217;t pay it.</li>',
      '<li><a href="../311/">311</a>: what the City&#8217;s service-request system publishes, what its form asks, and who files.</li>',
      '<li><a href="../downtown-ledger/">Downtown Ledger</a>: what downtown Providence has, what it does not, and how long the missing take to arrive.</li>',
      '<li><a href="../inside-the-line/">Inside the Line</a>: the Fox Point Hurricane Barrier and what lies on either side of it.</li>',
      '<li><a href="../bike-crashes/">Bike crashes</a>: every crash involving a bicycle that police reported to the state since 2015, statewide, opening on Providence.</li>',
      '<li><a href="https://providenceontherecord.substack.com">Reporting</a>: the stories, on Substack.</li></ul>',
      '<h2>Method</h2><p>Every figure on this site comes from a public record, named where it is used. Where a number is a model rather than a record, it is labeled <span class="tag model">MODEL</span>. The data behind each section is published beside it.</p>',
      '<h2>Corrections</h2><p>Corrections go at the top of the page they correct, dated, saying what was wrong and what is right.</p>',
      '<p>Downtownledger.com and insidetheline.org now redirect here.</p></main>']
(SITE / "about").mkdir(exist_ok=True)
(SITE / "about/index.html").write_text(page("About Liam Freaney — Providence, on the record",
    "What Providence, on the record is, how it works, and how it corrects itself.", "../", "".join(ab), "about/"))
today = datetime.date.today().isoformat()
urls = sorted("https://providenceontherecord.org/" + str(f.parent.relative_to(SITE)).replace(".", "").strip("/") + ("/" if f.parent != SITE else "")
              for f in SITE.rglob("index.html"))
(SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
(SITE / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://providenceontherecord.org/sitemap.xml\n")
print("built", sum(1 for p in SITE.rglob("*") if p.is_file()), "files")


# ---------------------------------------------------------------- analytics
# Vercel Web Analytics on every page (cookieless). Daily visits by section are read from it.
INSIGHTS = '<script defer src="/_vercel/insights/script.js"></script>'
_k = 0
for _f in SITE.rglob("*.html"):
    _t = _f.read_text()
    if INSIGHTS not in _t and "</head>" in _t:
        _f.write_text(_t.replace("</head>", INSIGHTS + "</head>", 1)); _k += 1
print(f"analytics tag on {_k} pages")


# ---------------------------------------------------------------- dataset markup (Dec 14 2026)
# schema.org Dataset JSON-LD on the data sections, creator = the same Person as About's ProfilePage,
# so Google Dataset Search lists the datasets under his name. Runs after folding, so it reaches Inside the Line.
import json as _json
_PERSON = {"@type": "Person", "name": "Liam Freaney", "url": "https://liamfreaney.com/",
           "sameAs": ["https://orcid.org/0009-0006-9591-0446", "https://figshare.com/authors/Liam_Freaney/",
                      "https://www.kaggle.com/lfreaney", "https://huggingface.co/lfreaney",
                      "https://providenceontherecord.org/about/"]}
_LIC = "https://creativecommons.org/licenses/by/4.0/"
_PVD = {"@type": "Place", "name": "Providence, Rhode Island"}
DATASETS = {
    "inside-the-line/index.html": {
        "name": "Fox Point Hurricane Barrier operations log, Providence, Rhode Island, 2010-2025",
        "description": "Gate closures of the Fox Point Hurricane Barrier in Providence, Rhode Island, 2010-2025, transcribed from the operations log and checked against NOAA tide gauge 8454000. The data behind Inside the Line, which shows who the barrier protects.",
        "url": "https://providenceontherecord.org/inside-the-line/",
        "temporalCoverage": "2010-01-01/2025-12-31",
        "identifier": "https://doi.org/10.5281/zenodo.25019316",
        "sameAs": ["https://doi.org/10.5281/zenodo.25019316", "https://doi.org/10.17613/3b1wv-qpe08",
                   "https://huggingface.co/datasets/lfreaney/fox-point-hurricane-barrier-operations-2010-2025",
                   "https://pypi.org/project/fox-point-barrier/"],
        "keywords": ["Fox Point Hurricane Barrier", "storm surge", "flood control", "Providence", "Narragansett Bay"]},
    "off-the-roll/index.html": {
        "name": "Providence, Rhode Island: tax-exempt and tax-agreement property by owner, 2025",
        "description": "One row per organization on the City of Providence 2025 property tax roll that holds exempt property or property under a tax agreement (498 owners): exempt parcels and assessed value, tax stabilization agreement parcels, taxed parcels and tax billed, and fiscal 2025 payments in lieu of taxes where published. The data behind Off the Roll.",
        "url": "https://providenceontherecord.org/off-the-roll/",
        "temporalCoverage": "2025",
        "identifier": "https://doi.org/10.6084/m9.figshare.35270620",
        "sameAs": ["https://doi.org/10.6084/m9.figshare.35270620"],
        "keywords": ["property tax", "tax exemption", "PILOT", "tax stabilization agreements", "Providence"]},
    "311/vote/index.html": {
        "name": "Providence, Rhode Island: PVD311 service requests by type, ward and month, March 2025 to November 2026",
        "description": "Counts of the 32,559 resident-initiated cases opened on Providence's PVD311 system from March 10, 2025, to November 12, 2026, by case type, City Council ward and month, with what became of each. From the City's case export released under APRA request 26-2498.",
        "url": "https://providenceontherecord.org/311/vote/",
        "temporalCoverage": "2025-03-10/2026-11-12",
        "identifier": "https://doi.org/10.6084/m9.figshare.35319034",
        "sameAs": ["https://doi.org/10.6084/m9.figshare.35319034"],
        "keywords": ["311", "PVD311", "service requests", "Providence", "City Council wards"]},
}
DATASETS["311/index.html"] = DATASETS["311/vote/index.html"]
_n = 0
for _rel, _d in DATASETS.items():
    _f = SITE / _rel
    if not _f.exists():
        print(f"dataset markup: {_rel} missing"); continue
    _ld = {"@context": "https://schema.org", "@type": "Dataset", **_d, "creator": _PERSON,
           "license": _LIC, "isAccessibleForFree": True, "spatialCoverage": _PVD}
    _tag = '<script type="application/ld+json" data-ds="1">' + _json.dumps(_ld, ensure_ascii=False) + '</script>'
    _t = _f.read_text()
    if 'data-ds="1"' not in _t and "</head>" in _t:
        _f.write_text(_t.replace("</head>", _tag + "</head>", 1)); _n += 1
import photo_gps
names_out.check(SITE)
photo_gps.strip(SITE)      # Dec 22 2026: no GPS position in any published photo
fold_guard.warn_changed(HERE.resolve(), _watched)
print(f"dataset markup on {_n} pages")
