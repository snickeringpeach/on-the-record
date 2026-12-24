#!/usr/bin/env python3
"""Providence, on the record — the umbrella site for Liam Freaney's public-record
projects. Static build: site/index.html (home) and site/off-the-roll/ (Off the Roll),
rendered from ../untaxed/data. Design: the approved paper-and-ink system
(Source Serif 4 / Public Sans / Roboto Mono; record red only where it means something).
"""
import json, csv, html, shutil, pathlib, datetime, re, os
import offroll   # Off the Roll and Coming up: the Dec 23 2026 corrections and the checks that keep them
import moa   # Brown's own agreement; moa.load() stops the build if ../untaxed/data/college-schedule.json disagrees with it
HERE = pathlib.Path(__file__).parent
SITE = HERE / "site"
U = HERE.parent / "untaxed" / "data"
DATELINE = "PROVIDENCE · UPDATED OCT. 1, 2026"
# branch site-five (Dec 24 2026). One variable sets the page colour everywhere, the folded sections included: the cream of the approved
# paper-and-ink look, or white ("#ffffff"). PAPER=#ffffff python3 build.py for a look; change the default here to keep it.
PAPER = os.environ.get("PAPER", "#f7f5f0")
# SITE_FIVE_PREVIEW=1 python3 build.py: a look at home with Claude's wording marked in yellow, and with the [LIAM: ...] blanks still open
# (SITE_FIVE_PREVIEW=plain: the same without the yellow, to see the page as it would go up). Without it the
# build stops while a blank is open, so ./deploy cannot publish one.
PREVIEW5 = bool(os.environ.get("SITE_FIVE_PREVIEW"))
# The "How this is made" passage on About, and the line on the home page that leads to it. False leaves both off.
HOW_MADE = True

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
sup{line-height:0}sup+sup::before{content:","}
@media (max-width:560px){/* phones: 40px targets, nothing under 12px */
nav.sections a{padding:10px 0}header.mast .tag a{padding:8px 0}
.cu .cite a,.byline a{padding:10px 0}th>a:only-child{display:inline-block;padding:11px 0}
sup{font-size:12px}sup a{padding:12px 2px}
.tag,.tag.model,.kick,td small,label small{font-size:12px}}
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
<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;700&family=Roboto+Mono&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<link rel="stylesheet" href="{root}style.css"></head><body>
<div class="wrap"><header class="mast"><a class="name" href="{root}">Providence, on the record</a>
<div class="tag"><a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · reporting built on the public record</div>
<nav class="sections"><a href="{root}off-the-roll/">Off the Roll</a><a href="{root}housing/">Housing</a><a href="{root}311/">311</a><a href="{root}downtown-ledger/">Downtown Ledger</a>
<a href="{root}inside-the-line/">Inside the Line</a><a href="{root}replays/">Replays</a><a href="{root}coming-up/">Coming up</a><a href="https://providenceontherecord.substack.com">Reporting</a><a href="{root}about/">About</a></nav></header>
"""
# branch corrections-page (Dec 24 2026). The footer used to say "Every figure on this site comes from a public record" and "Nothing here is opinion".
# Neither holds: some sources are OpenStreetMap, Wikipedia or a newspaper, some pages propose or argue, and Home and About link to commentary.
# FOOT_WORDS is Claude's wording. FOOT_APPROVED stays False until Liam has read it (change the words freely); the build stops without it,
# so ./deploy cannot publish it unread. SITE_FIVE_PREVIEW=1 for a look (FOOT_LOOK=1: publish.sh's dry run, no marks). The same switch covers the opening of /corrections/ (corrections_page.py).
FOOT_APPROVED = False
FOOT_WORDS = ('Built from public records and other sources named on the pages. <span class="tag model">MODEL</span> marks a number from a model. '
              'Every correction is dated and kept on the page it corrects; <a href="{root}corrections/">read them all</a>.')
_CF = (lambda s: f'<span class="cmark" title="Claude&#8217;s wording, not yet Liam&#8217;s">{s}</span>') if PREVIEW5 else (lambda s: s)
FOOT = "<footer>" + _CF(FOOT_WORDS) + """</footer></div>
<script>function sw(){for(const t of document.querySelectorAll(".tablewrap"))t.classList.toggle("scrolls",t.scrollWidth>t.clientWidth+1)}sw();addEventListener("resize",sw)</script></body></html>"""

assert CSS.count("--paper:#f7f5f0") == 1; CSS = CSS.replace("--paper:#f7f5f0", "--paper:" + PAPER)
def page(title, desc, root, body, path=""):
    return HEAD.format(title=e(title), desc=e(desc), root=root, path=path) + body + FOOT.replace("{root}", root)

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
S = offroll.load26()      # the 2026 roll, with 2025 beside it (Dec 23 2026)
T26, R26, R25 = S["totals"]["2026"], S["regimes"]["2026"], S["regimes"]["2025"]

# Institutions now come from the records platform (../records/products), built from core by the same code
# that builds Boston. ../untaxed stays as a cross-check: the build stops if the two disagree.
REC = HERE.parent / "records" / "products" / "off-the-roll"
PV = sorted((REC / "pvd").glob("v*"), key=lambda p: [int(x) for x in p.name[1:].split(".")])[-1]
offroll.check(roll, tsa, inst, inc); offroll.check26(S, roll)
prod = {r["owner_uid"]: r for r in offroll.inst_rows(next(PV.glob("institutions_pvd_*.csv")))}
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
b.append(f'<main><div class="dateline">{offroll.DATELINE}</div>')
OCT1 = ('<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Oct. 1, 2026: An earlier version of this page got six institutions&#8217; payments wrong. It gave Brown&#8217;s fiscal 2025 payment as $7 million, the first-year figure reported in 2023; Brown reports paying $11.1 million. It listed RISD and Johnson &amp; Wales at $625,000 and Providence College at $725,000; the 2023 agreement&#8217;s schedule for fiscal 2025 sets them at $612,000, $612,000 and $739,500. It said no payment from Care New England had been found; Care New England paid $350,000 in 2024. And it gave Providence Place&#8217;s payment as about $500,000 a year; it is about $1 million. (The mall&#8217;s figure is replaced by the note of Dec. 23, 2026.)</p>')
import corrections_fold
# branch site-five (Dec 24 2026): the headline first; the update and one dated correction line under the byline; every notice open at the foot
CORR_LINE, CORR_FOOT = corrections_fold.foot(offroll.latest(S, groups), [offroll.correction_sort(S, groups), offroll.CORRECTION, OCT1])
TS, TS25 = S["agreements"]["2026"], S["agreements"]["2025"]
bn = lambda x: f"${x/1e9:.2f}B"
arrow = lambda a, c: f"{a:,} &#8594; {c:,}"
b.append(f'<h1>${T26["exempt"]/1e9:.1f} Billion of Providence&#8217;s ${T26["assessed"]/1e9:.0f} Billion in Property Is Exempt From Full Taxation</h1>')
b.append(f'<p class="deck">Colleges, hospitals, government, churches, a shopping mall and {TS["owners"]} owners under tax agreements pay the City less than the full rate. The City billed {money(T26["taxes"],1)} in all on the 2026 roll, against {money(T["taxes"],1)} on the 2025 roll.</p>')
b.append(offroll.YEAR)
b.append('<p class="byline">By <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a> · Off the Roll · from the City&#8217;s 2026 and 2025 tax rolls</p>')
b.append(offroll.update())
b.append(CORR_LINE)
b.append('<div class="big">'
         f'<div><b>{T26["exempt"]/T26["assessed"]:.0%}</b><span>of assessed value exempt, the same as on the 2025 roll</span></div>'
         f'<div><b>{money(R26["fully exempt"]["exempt"],1)}</b><span>fully exempt, {R26["fully exempt"]["parcels"]:,} parcels; {money(R["fully exempt"]["exempt"],1)} on the 2025 roll</span></div>'
         f'<div><b>{money(TS["difference"],1)}</b><span>less than the full commercial rate under tax stabilization agreements, one year; {money(TS25["difference"],1)} on the 2025 roll</span></div>'
         f'<div><b>{money(T26["taxes"],1)}</b><span>billed on the whole roll; {money(T["taxes"],1)} on the 2025 roll</span></div></div>')
assert f'{T26["exempt"]/T26["assessed"]:.0%}' == f'{T["exempt"]/T["assessed"]:.0%}'

b.append('<h2>Four ways property comes off the roll</h2>')
b.append('<p>The City&#8217;s roll lists every parcel with its assessed value, the part exempt from tax and the tax billed. Nearly every reduced parcel falls under one of four regimes.</p>')
OOH = "owner-occupied homes"
rows = [("Fully exempt: schools, hospitals, government, churches, charities", "fully exempt"),
        ("Tax stabilization agreements (RIGL 44-3-9)", "tax stabilization agreement"),
        ("8% affordable-housing law (RIGL 44-5-13.11)", "8% affordable-housing law"),
        (f'Owner-occupied homes, taxed at a lower rate; {R26[OOH]["with_exempt_value"]:,} also have an exemption ({R25[OOH]["with_exempt_value"]:,} on the 2025 roll)', OOH)]
b.append('<div class="tablewrap"><table><tr><th>Regime</th><th class="n">Parcels, 2025 roll &#8594; 2026 roll</th><th class="n">Exempt value, 2025 roll</th><th class="n">2026 roll</th><th class="n">Tax billed, 2025 roll</th><th class="n">2026 roll</th></tr>')
for name, k in rows:
    x, y = R25[k], R26[k]
    b.append(f'<tr><td>{e(name)}</td><td class="n">{arrow(x["parcels"], y["parcels"])}</td><td class="n">{money(x["exempt"])}</td><td class="n">{money(y["exempt"])}</td><td class="n">{money(x["taxes"])}</td><td class="n">{money(y["taxes"])}</td></tr>')
b.append(f'<tr class="total"><td>Whole city</td><td class="n">{arrow(T["parcels"], T26["parcels"])}</td><td class="n">{money(T["exempt"])}</td><td class="n">{money(T26["exempt"])}</td><td class="n">{money(T["taxes"])}</td><td class="n">{money(T26["taxes"])}</td></tr></table></div>')
out26, out25 = S["outside_the_four"]["2026"], S["outside_the_four"]["2025"]
b.append(f'<p class="cite">City of Providence 2026 and 2025 Property Tax Rolls (data.providenceri.gov). Full rates, the same on both: commercial ${S["rate_per_1000"]["C01"]:.2f}, residential ${S["rate_per_1000"]["NO01"]:.2f} per $1,000. Exempt values here are the rolls&#8217; own and include value a roll lists twice: 350 Eddy St. and 225 Weybosset St. in 2025, 225 Weybosset St. in 2026. The 2026 roll also lists {money(S["eddy_350"]["exempt_over_assessed_2026"])} more exempt value at 350 Eddy St. than the building is assessed for. Another {out26["parcels"]} parcels, with {money(out26["exempt"])} exempt, fall outside the four ({out25["parcels"]} and {money(out25["exempt"])} on the 2025 roll). The $12.5 billion is the roll&#8217;s exempt column. It leaves out the lower rate on 20,337 owner-occupied homes, $8.40 or $7.55 per $1,000 against $14.60 or $14.00 for other homes, which takes about $68.6 million a year off their bills.</p>')

CC, EL, MV = S["chartercare"], S["eight_law"], {m["what"]: m for m in S["agreements"]["moved_by"]}
ENDED, REV, NEWAG = MV["eleven other agreements came off the roll"], MV["one agreement revoked by the Council"], MV["four new agreements"]
D0 = lambda v: f"${v:,.0f}"
b.append('<h2>What changed from the 2025 roll</h2>')
b.append(f'<p><b>Roger Williams Medical Center is now fully exempt.</b> It is the largest change in any one bill on the roll. Its {CC["parcels"]} parcels, assessed at {money(CC["exempt_2026"])}, were under a tax agreement whose last tax year was 2025. '
         f'The 2025 roll billed them {money(CC["billed_2025"], 2)}. The 2026 roll lists them as fully exempt and bills nothing. The hospital was sold to the nonprofit Centurion Foundation on March 6, 2026. The roll&#8217;s values are as of Dec. 31, 2025, before the sale; the file, last updated by the City on Dec. 16, 2026, carries a new owner name, CharterCARE Roger Williams Medical Center. No City record found gives the reason for the exemption or the date it began. '
         f'The value was already counted as exempt under the agreement, so the city&#8217;s exempt total did not rise because of it. One more building in the agreement, at 50 Convent St. under another owner, is now taxed in full: {D0(S["agreements"]["billed_2026_after_leaving"]["chartercare"])}.</p>')
b.append(f'<p><b>Agreements ended.</b> Eleven others came off the roll. By their ordinances eight had run out; the other three could not be dated. Those properties were billed {D0(ENDED["billed_2025"])} on the 2025 roll and {D0(S["agreements"]["billed_2026_after_leaving"]["ended"])} on the 2026 roll, now at full rates. Most of the rise is one hotel, 11 Dorrance St., from $124,506 to $819,384. '
         f'The Council revoked one agreement, on four Hartford Avenue lots; their bills went from {D0(REV["billed_2025"])} to {D0(S["agreements"]["billed_2026_after_leaving"]["revoked"])}. Four agreements are new and are billed {D0(NEWAG["billed_2026"])}, the full rate, in their first year.</p>')
b.append(f'<p><b>Affordable housing is billed more.</b> The {EL["on_both"]} parcels taxed under the 8% law on both rolls were billed {money(EL["billed_2025"])} and then {money(EL["billed_2026"])}. The rate did not change, and {EL["same_assessment"]} of the {EL["on_both"]} assessments did not either. '
         f'<a href="{offroll.LAW8}">The law</a> sets each bill at 8 percent of the property&#8217;s scheduled rents for the year before, or a lower percentage if the City chooses one. The roll does not print the rents. Bills rose on {EL["bills_rose"]} parcels and fell on {EL["bills_fell"]}. '
         f'Eight parcels are new to the law. They are billed {D0(EL["new_billed_2026"])}, down from {D0(EL["new_billed_2025"])}; nearly all of both is 99 Stewart St., which had been taxed in full. '
         f'<b>More homes have an exemption:</b> {R26[OOH]["with_exempt_value"] - R25[OOH]["with_exempt_value"]} more, which is nearly all of the {money(R26[OOH]["exempt"] - R25[OOH]["exempt"])} rise in that line. The roll does not say what kind.</p>')
b.append('<p><b>Changes in the file, not in the city.</b> The 2025 roll counted $39.2 million at 350 Eddy St. twice; the 2026 roll does not. That building has no bill on the 2026 roll. The 2025 roll billed it $434,064, and the ordinance sets $434,064 for 2026. Brown University bought its part of the building, floors three to six, in December 2023 and said it would take over the agreement for that part. '
         f'The roll lists both lots under the seller&#8217;s name. It does not say why there is no bill. With that bill, the {money(TS["difference"])} above would be {money(TS["difference"] - S["eddy_350"]["ordinance_payment"])}. '
         'At 150 Richmond St., one lot became two: a taxed one still under its agreement, and an exempt one owned by the State, assessed at $27.2 million.</p>')
b.append('<p class="cite">Parcels matched between the rolls by the City&#8217;s property number. Agreement years: City Council ordinances and signed agreements. 350 Eddy St.: ordinance of June 19, 2014, Section 10 and Exhibit A; <a href="https://www.brown.edu/news/2023-12-13/ssl">Brown University, Dec. 13, 2023</a>. Hospital sale: Providence Business News and Ocean State Media, March 2026.</p>')

SD, TY = S["fully_exempt"]["sides"], S["fully_exempt"]["types"]
COMR = S["rate_per_1000"]["C01"] / 1000
b.append('<h2>Who holds the fully exempt property</h2>')
b.append(f'<p>Of the {money(R26["fully exempt"]["exempt"])} that is fully exempt, {money(SD["public"]["exempt_2026"])} is held by public bodies and {money(SD["private"]["exempt_2026"])} by private owners. Another {money(SD["neither"]["exempt_2026"])} is on neither side, because the roll does not settle whose it is: railroad land, the port operator and two housing and building corporations. '
         f'At the full commercial rate the private part would owe {money(SD["private"]["exempt_2026"] * COMR)} a year. That is a yardstick, not money the City lost: the Council sets the total it raises, so taxing these properties would mostly lower other bills.</p>')
LABEL = {"government": "Public bodies", "other": "Other, some of them companies", "railroad names": "Railroad names (neither side)", "held by a body not placed": "Port operator and two corporations (neither side)"}
b.append('<div class="tablewrap"><table><tr><th>Holder</th><th class="n">Parcels, 2025 roll &#8594; 2026 roll</th><th class="n">Exempt value, 2025 roll</th><th class="n">2026 roll</th><th class="n">At full rate, 2026 roll</th></tr>')
for k, g in TY.items():
    b.append(f'<tr><td>{e(LABEL.get(k, k[0].upper()+k[1:]))}</td><td class="n">{arrow(g["parcels_2025"], g["parcels_2026"])}</td><td class="n">{money(g["exempt_2025"])}</td><td class="n">{money(g["exempt_2026"])}</td><td class="n">{money(g["exempt_2026"] * COMR)}</td></tr>')
b.append('</table></div>')
b.append(f'<p class="cite">Owners are sorted by one hand-checked list on both rolls, and a parcel exempt on both keeps its 2026 type in both years. This page used to sort the 2025 roll by words in the owner&#8217;s name, and gave {money(groups["government"])} to government, the port operator and railroads and {money(groups["private"])} to private owners; sorted as here, the 2025 roll has {money(SD["public"]["exempt_2025"])} public, {money(SD["private"]["exempt_2025"])} private and {money(SD["neither"]["exempt_2025"])} neither. '
         'Hospitals rose because of Roger Williams, and &#8220;Other&#8221; because of a new value on Meeting Street&#8217;s school at 1000 Eddy St. Twelve lots in the names of the City and Children&#8217;s Friend together, $164.4 million, are counted as public. Neither side: Amtrak, Penn Central, ProvPort Inc, the Rhode Island Health and Educational Building Corporation and the Rhode Island Housing Development Corp.</p>')

b.append('<h2>The institutions: full rate against what they pay</h2>')
b.append('<p>The largest private holders make voluntary payments to the City under negotiated agreements, called payments in lieu of taxes. Here is each one&#8217;s exempt property at the full rate, set against its payment for the same fiscal year. Fiscal 2026 payments go with the 2025 roll, which bills fiscal 2026. The 2026 roll bills fiscal 2027, which is not over, so beside it is what the agreements schedule for that year.</p>')
b.append('<div class="tablewrap"><table><tr><th>Institution</th><th class="n">At full rate, fiscal 2026 (2025 roll)</th><th class="n">Paid or scheduled, fiscal 2026</th><th class="n">Share</th><th class="n">Fiscal 2025 payment</th><th class="n">Exempt value, 2025 roll</th><th class="n">2026 roll</th><th class="n">Scheduled, fiscal 2027</th></tr>')
SC = S["scheduled_fiscal_2027"]
paid = lambda x, who: money(x, 1 if who == "Brown University" else 2)      # Brown gives its payments to a tenth of a million, and no closer
for m, r, q in zip(S["inst"]["matched"], S["inst"]["2026"], S["inst"]["2025"]):
    assert r["institution"] == q["institution"] == m["institution"]
    old = " (2024)" if m["paid_year"] == "2024" else ""; n27 = r["institution"]
    late = money(SC[n27], 2) if n27 in SC else {"Brown University Health": "none", "Care New England": "none found", "Providence Place": "&#8212;"}[n27]
    b.append(f'<tr><td>{e(r["institution"])}</td><td class="n">{money(m["full_rate_tax"])}</td><td class="n">{paid(m["paid"], n27)}{old}</td><td class="n">{float(m["share_paid"]):.1%}</td><td class="n">{paid(q["paid"], n27)}{old}</td><td class="n">{money(q["exempt_value"])}</td><td class="n">{money(r["exempt_value"])}</td><td class="n">{late}</td></tr>')
b.append('</table></div>')
BM, B26, B25 = (S["inst"][k][0] for k in ("matched", "2026", "2025")); assert BM["institution"] == "Brown University"
b.append(f'<p class="cite">The years: set against the 2026 roll instead, Brown&#8217;s fiscal 2026 payment is {float(B26["share_paid"]):.1%} of its tax at the full rate. This page used to set fiscal 2025 payments against the 2025 roll, and Brown&#8217;s share was {float(B25["share_paid"]):.1%}. '
         'Brown&#8217;s fiscal 2027 figure is before any credits it earns. Brown University Health&#8217;s agreement schedules nothing after fiscal 2026, no schedule was found for Care New England, and the mall&#8217;s payment turns on an inflation adjustment not worked out here.</p>')
b.append(f'<p class="cite">Payments: Brown, $11.1 million in direct voluntary payments in fiscal 2025, from Brown&#8217;s Community Contributions to the City of Providence report (Brown Daily Herald, Dec. 2025), and <a href="https://www.brown.edu/news/2026-12-01/community-contributions-providence-fiscal-year-2026">$11.2 million in fiscal 2026</a>. Its two agreements&#8217; schedules add to slightly more, {offroll.brown_scheduled()}; the table uses what Brown reports. RISD, Providence College and Johnson &amp; Wales, payments as scheduled in Exhibit A of the 2023 agreement. Brown University Health, agreement signed Nov. 15, 2024: $750,000 in fiscal 2025 and in fiscal 2026, with no payment scheduled after that, City of Providence and Boston Globe, Oct. 1, 2024. Care New England, $350,000 in 2024 under an agreement with one year left, Boston Globe, Oct. 1, 2024; no later payment has been found. {offroll.MALL_CITE}. Most of RISD&#8217;s exempt parcels carry no owner name on the 2025 roll and are matched by RISD&#8217;s mailing address, 2 College St.; the 2026 roll names all 44. Johnson &amp; Wales holds two fewer lots than in 2025. Organizations with exempt property or an agreement on the 2026 roll: <a href="data/owners-2026.csv">owners-2026.csv</a>.</p>')
b.append('<p>Brown pays under two agreements. The first, a 20-year agreement signed in 2023 with RISD, Providence College and Johnson &amp; Wales, sets each college&#8217;s payment for every year through fiscal 2043. It rises 2 percent a year in years two through five, 2.5 percent in years six through ten, 2.75 percent in years eleven through fifteen and 3 percent in the last five. The second, Brown&#8217;s alone, runs 10 years: $6 million in each of the first two years, $5 million in each of the next two and $4 million in each of the last six. Brown can earn credits against it for development that adds to the tax rolls or for property returned to them.</p>')
cs = moa.load()
D = lambda v: f"${v:,}"
trs = "".join(f'<tr><td>{r["fy"]}</td><td class="n">{D(r["brown"])}</td><td class="n">{D(r["brown_moa"]) if r["brown_moa"] else "–"}</td><td class="n">{D(r["risd"])}</td><td class="n">{D(r["pc"])}</td><td class="n">{D(r["jwu"])}</td></tr>' for r in cs["rows"])
CT = cs["totals"]
b.append('<details><summary>Every year, fiscal 2024 to 2043</summary><div class="tablewrap"><table><tr><th>Fiscal year</th><th class="n">Brown, joint</th><th class="n">Brown, own</th><th class="n">RISD</th><th class="n">PC</th><th class="n">J&amp;W</th></tr>'
         + trs + f'<tr class="total"><td>Total</td><td class="n">{D(CT["brown"])}</td><td class="n">{D(CT["brown_moa"])}</td><td class="n">{D(CT["risd"])}</td><td class="n">{D(CT["pc"])}</td><td class="n">{D(CT["jwu"])}</td></tr></table></div>'
         '<p class="cite">2023 Memorandum of Understanding, Exhibit A, and Brown&#8217;s 2023 Memorandum of Agreement, both as posted by Brown University. Exhibit A prints Brown&#8217;s total as $128,667,789, a dollar less than its yearly payments add to. Full schedule: <a href="data/college-schedule.json">college-schedule.json</a>.</p></details>')
b.append('<p>Providence Place was sold out of receivership on Aug. 20, 2026, to Pyramid Management Group and Paolino Properties for $133 million, less than a fifth of its $730.8 million assessment, the same on the 2025 and 2026 rolls. Its agreement with the City expires in 2028. At the full commercial rate on that assessment its bill would be $21.3 million a year; it pays the City ' + offroll.MALL_TEXT + '.</p>')
b.append('<p class="cite">Brown University, Sept. 5 and Oct. 5, 2023; Boston Globe, Apr. 30 and Aug. 20, 2026.</p>')
b.append(f'<p>The State also pays Providence part of the tax that college and hospital property would owe if it were taxed. The law sets the reimbursement at up to 27 percent of the tax the property would have paid. Providence reported {money(sp["reported_base"])} in such tax. The State paid the City {money(sp["fy2025_payment"])} in fiscal 2025, and the enacted budget gives {money(sp["fy2026_enacted"])} for fiscal 2026 and {money(sp["fy2027_enacted"])} for fiscal 2027. This is State aid to the City. It is not money from the institutions, and it does not change what they pay.</p>')
b.append('<p class="cite">House Fiscal Advisory Staff, Local Aid, 2025 edition, Appendix VII; FY 2026 Budget as Enacted: State Aid to Local Governments; Senate Fiscal Office, <a href="https://rilegislature.gov/sfiscal/Budget%20Analyses/FY2027%20Enacted%20Ed%20and%20Muni%20Aid%20Report.pdf">FY2027 Enacted Education and Municipal Aid</a>. RIGL 45-13-5.1. Full figures: <a href="data/state-pilot.json">state-pilot.json</a>.</p>')

b.append('<h2>Tax stabilization agreements</h2>')
b.append(f'<p>A tax stabilization agreement fixes a developer&#8217;s tax bill below the full rate for a set term, in exchange for building. The 2026 roll carries {TS["parcels"]} parcels under these agreements, held by {TS["owners"]} owners; the 2025 roll had {TS25["parcels"]} and {TS25["owners"]}. They were billed {money(TS["billed"])}; at the full commercial rate they would be billed {money(TS["full_rate"])}. '
         f'The difference is {money(TS["difference"])} in one year, against {money(TS25["difference"])} on the 2025 roll. Apartment buildings have a lower full rate, so for those it is overstated. A minus below means billed above the full commercial rate.</p>')
b.append('<div class="tablewrap"><table><tr><th>Why the difference fell</th><th class="n">Parcels</th><th class="n">2025 roll</th><th class="n">2026 roll</th></tr>')
WHY = {"CharterCARE's agreement ended": "CharterCARE&#8217;s agreement ended", "one agreement revoked by the Council": "One agreement revoked by the Council", "350 Eddy St, no bill on the 2026 roll": "350 Eddy St., with no bill on the 2026 roll",
       "eleven other agreements came off the roll": "Eleven other agreements came off the roll", "other parcels on both rolls": "Agreements on both rolls: bills rose, and some values fell", "two parcels renumbered": "Two parcels renumbered", "four new agreements": "Four new agreements"}
dol = lambda v: ("&#8722;" if v < 0 else "") + money(abs(v), 2)
for m in S["agreements"]["moved_by"]:
    b.append(f'<tr><td>{WHY[m["what"]]}</td><td class="n">{m["parcels"]}</td><td class="n">{dol(m["difference_2025"])}</td><td class="n">{dol(m["difference_2026"])}</td></tr>')
b.append(f'<tr class="total"><td>All agreements</td><td class="n">{arrow(TS25["parcels"], TS["parcels"])}</td><td class="n">{dol(TS25["difference"])}</td><td class="n">{dol(TS["difference"])}</td></tr></table></div>')
a, a26 = tsa["city_audit_fy2025"], tsa["city_audit_fy2026"]
b.append(f'<p>The City&#8217;s Internal Auditor counts it the same way. Its fiscal 2026 report, for the same tax year as the 2025 roll, puts its agreements ({a26["agreements"]} by its summary table, whose rows add to 65) at {money(a26["billed"])} billed against {money(a26["full_rate"])} at full rate: {money(a26["abated"])} abated. The $32.7M appears to be about $0.7M too high: it matches the report&#8217;s figures only if CharterCARE is taxed at the previous year&#8217;s $35.10 per $1,000 instead of $29.20, which would make it $32.0M at full rate and $17.5M abated. I asked the Internal Auditor about this on Dec. 23, 2026, and will add the answer here. Its fiscal 2025 report has {a["agreements"]} agreements billed {money(a["billed"])} against {money(a["full_rate"])}: {money(a["abated"])} abated, at the rates before the 2025 revaluation. Neither covers the 2026 roll.</p>')
b.append('<div class="tablewrap"><table><tr><th>Agreement</th><th>Holder of the billed lot</th><th class="n">Billed</th><th class="n">At full rate</th><th class="n">Difference</th><th class="n">On the 2025 roll</th><th>Last tax year</th></tr>')
KEEP |= {"BAC", "SSL", "L&G", "L.P.", "N", "MT", "GMC"}
for d in S["agr"][:20]:
    b.append(f'<tr><td>{e(d["agreement"])}</td><td>{e(tc(d["holder_of_the_billed_lot"]))}</td><td class="n">{money(d["billed"])}</td><td class="n">{money(d["full_rate"])}</td><td class="n">{money(d["difference"])}</td><td class="n">{money(d["difference_2025"])}</td><td>{e(d["last_tax_year_by_ordinance"])}</td></tr>')
b.append('</table></div><p class="cite">The 20 agreements with the largest difference on the 2026 roll, all lots of an agreement added together. The last tax year is the last one the agreement covers, by its ordinance or by the agreement signed under it; full tax starts the next year. ' + offroll.full_last(S["agr"][:20]) + ' &#8220;Worked out&#8221; means the ordinance sets a length but prints no years. ' + offroll.worked_out(S["agr"][:20]) + ' The Internal Auditor&#8217;s tables often stop at other years and are not used for this. '
         'Agreements are named as on <a href="../cliffs/">the 2028 page</a>; on the roll, 11 Point Street is 1 Point St. and 745 Branch Avenue is 765 Branch Ave. 350 Eddy St. leads because the roll shows no bill for it (see above). Every agreement: <a href="data/agreements-2026.csv">agreements-2026.csv</a>. By owner on the 2025 roll: <a href="data/tsa-ledger.json">tsa-ledger.json</a>.</p>')
import terms_kept   # the auditor's fiscal 2026 answers beside fiscal 2025 (x-tsa-2026-terms, Dec 23 2026)
sav = [r["savings_to_date"] for r in rep if r.get("savings_to_date")]
b.append(terms_kept.render(saved=money(sum(sav)), saved_n=len(sav)))
b.append(offroll.ZERO)

# B1556: new housing in the regimes - HELD (new_housing_row.RELEASE False); NEWHOUSING_PREVIEW=1 for a local look
import os, new_housing_row
NEWHOUSING_ON = new_housing_row.RELEASE or bool(os.environ.get("NEWHOUSING_PREVIEW"))
if NEWHOUSING_ON:
    b.append(new_housing_row.render())
b.append('<h2>Who carries it</h2>')
M26, M25 = S["model"]["2026"], S["model"]["2025"]
b.append(f'<p><span class="tag model">MODEL</span> The City sets its budget first and its tax rates second, so revenue not collected from one parcel is collected from the others. Holding the {money(M26["levy"])} billed on the 2026 roll fixed, this is what each regime means for the median owner-occupied single-family home or condo, billed ${M26["median_homestead_bill"]:,.0f} (${M25["median_homestead_bill"]:,.0f} on the 2025 roll), and the median two-to-five-family building a landlord rents out, billed ${M26["median_2to5_rental_bill"]:,.0f} (${M25["median_2to5_rental_bill"]:,.0f}). The 2025 result is beside it.</p>')
b.append('<div class="tablewrap"><table><tr><th>If this were collected</th><th class="n">Share of levy, 2025 roll &#8594; 2026 roll</th><th class="n">Homeowner, 2025 roll</th><th class="n">2026 roll</th><th class="n">2–5 family rental, 2025 roll</th><th class="n">2026 roll</th></tr>')
P25 = {r["regime"]: r for r in M25["regimes"]}
for r in M26["regimes"]:
    q = P25.get(r["regime"])
    sh = (f'{q["share_of_levy"]:.1%} &#8594; ' if q else "") + f'{r["share_of_levy"]:.1%}'
    h0, r0 = (f'−${q["homestead_saves"]:,}', f'−${q["rental2_5_saves"]:,}') if q else ("&#8212;", "&#8212;")
    b.append(f'<tr><td>{e(r["regime"])}</td><td class="n">{sh}</td><td class="n">{h0}</td><td class="n">−${r["homestead_saves"]:,}</td><td class="n">{r0}</td><td class="n">−${r["rental2_5_saves"]:,}</td></tr>')
PUB, CM = S["model"]["2025_as_published"]["regimes"][3], S["model"]["colleges_matched_years"]
b.append(f'</table></div><p class="cite">Each row is computed on its own; the rows do not add. The model assumes the levy would not rise to absorb the money, that the property would be taxed at the full commercial rate on its present assessment, and that every bill would fall by the same share. The Roger Williams row takes off nothing for State aid, as the colleges and hospitals row does. Here the 2025 roll is set against fiscal 2025 payments and the 2026 roll against fiscal 2026&#8217;s. Matched to the year each roll bills, with only scheduled payments for fiscal 2027, the first row would be −${CM["2025"]["homestead_saves"]:,} and −${CM["2026"]["homestead_saves"]:,} for the homeowner, and −${CM["2025"]["rental2_5_saves"]:,} and −${CM["2026"]["rental2_5_saves"]:,} for the rental. On the 2025 roll, Roger Williams was in the agreements row. The churches row was −${PUB["homestead_saves"]} and −${PUB["rental2_5_saves"]} here for the 2025 roll before owners were sorted as they are above; the other 2025 figures are as first printed.</p>')

b.append('<h2>Next to Boston</h2><p>Boston publishes what each of its colleges and hospitals is asked to pay and what it pays. '
         '<a href="boston/">Providence and Boston, side by side</a>: cash paid per $1,000 of exempt property, from both cities&#8217; tax rolls. '
         '<a href="terms/">Asked and paid</a>: Providence&#8217;s agreements on Boston&#8217;s terms, institution by institution, and the City&#8217;s 66 tax stabilization agreements.</p>')
b.append('<h2>Not yet on the record</h2><ul class="open">'
         '<li>Whether Care New England&#8217;s agreement was renewed after 2025, and for how much.</li>'
         '<li>What Brown University Health pays after fiscal 2026, when its agreement schedules nothing.</li>'
         '<li>What Providence Place&#8217;s new owners will pay after the agreement expires in 2028, and the mall&#8217;s next assessment.</li>'
         + offroll.OPEN_CHARTERCARE + '</ul>')
b.append('<h2>Data</h2><p>The 2026 roll, with 2025 beside it: '
         '<a href="data/roll-2026.json">roll-2026.json</a> · <a href="data/institutions-2026.csv">institutions-2026.csv</a> · <a href="data/agreements-2026.csv">agreements-2026.csv</a> · '
         '<a href="data/owners-2026.csv">owners-2026.csv</a> · <a href="data/no-agreement-2026.json">no-agreement-2026.json</a>. The owner file names organizations only; owners who may be private people are counted on its last line. '
         'The 2025 roll, as first published: '
         '<a href="data/roll-summary.json">roll-summary.json</a> · <a href="data/exempt-groups.json">exempt-groups.json</a> · '
         '<a href="data/institutions.csv">institutions.csv</a> · <a href="data/tsa-ledger.json">tsa-ledger.json</a> · '
         '<a href="data/incidence.json">incidence.json</a> · <a href="data/state-pilot.json">state-pilot.json</a> · '
         '<a href="data/tsa-report-fy2025.json">tsa-report-fy2025.json</a> · <a href="data/college-schedule.json">college-schedule.json</a>. '
         'In exempt-groups.json and the churches row of incidence.json, owners are sorted the first way, by words in their names. A note in each gives the corrected figures. '
         f'Every organization on the 2025 roll, with its exempt, agreement and taxed property and what it pays: <a href="data/institutions_pvd_2025.csv">institutions_pvd_2025.csv</a> ({e(PV.name)}), '
         '<a href="data/dictionary.json">dictionary.json</a>. Free to use with credit to Providence, on the record (CC BY 4.0). The 2025 files are archived with a DOI: <a href="https://doi.org/10.6084/m9.figshare.35270620">doi:10.6084/m9.figshare.35270620</a>.</p>' + CORR_FOOT + '</main>')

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
    "What Providence doesn't tax: exempt property, payments in lieu of taxes and tax stabilization agreements, from the City's 2026 tax roll, with 2025 beside it.",
    "../", "".join(b), "off-the-roll/"))
terms_kept.copy_data(SITE / "off-the-roll/data")
for f in ["roll-summary.json", "exempt-groups.json", "institutions.csv", "tsa-ledger.json", "incidence.json", "pilots.json", "state-pilot.json", "tsa-report-fy2025.json", "college-schedule.json"]:
    shutil.copy(U / f, SITE / "off-the-roll/data" / f)
for f, d in offroll.noted(S, groups, inc).items(): (SITE / "off-the-roll/data" / f).write_text(json.dumps(d, indent=2))
offroll.write_inst(next(PV.glob("institutions_pvd_*.csv")), SITE / "off-the-roll/data/institutions_pvd_2025.csv")
shutil.copy(PV / "dictionary.json", SITE / "off-the-roll/data/dictionary.json")
for f in offroll.FILES26: shutil.copy(offroll.U26 / f, SITE / "off-the-roll/data" / f)
if NEWHOUSING_ON:
    shutil.copy(U / "new-housing.csv", SITE / "off-the-roll/data/new-housing.csv")

# ---------------------------------------------------------------- housing
import housing
HZ = housing.render(page, e, SITE, DATELINE)

# ---------------------------------------------------------------- Providence and Boston
import compare
CZ = compare.render(page, e, SITE, offroll.DATELINE)
import terms
terms.render(page, e, SITE, offroll.DATELINE)
import front_door
FZ = front_door.render(page, e, SITE, DATELINE)
import hold_live; hold_live.FOOT = '<footer>' + _CF(FOOT_WORDS).replace('{root}', '../') + '</footer>'
FZ = hold_live.front311(SITE, FZ)      # does nothing without HOLD_LIVE=1
# The 311 vote, counted (Dec 7 2026): /311/vote/, from data/311-vote.json. python3 vote311.py count refreshes it.
import vote311
VZ = vote311.render(page, e, SITE, DATELINE)
# Write to 311 in a sentence (Dec 2026): /311/desk/, from data/311-desk.json and data/311-desk-matcher.js (tested in ../pvd311/desk).
import desk311
DZ = desk311.render(page, e, SITE, DATELINE)
# Who answers 311, and what the City budgets for them (Dec 2026): /311/teams/, from data/311-teams.json (python3 teams311.py count).
import teams311
TZ = teams311.render(page, e, SITE, DATELINE)
# Where Boston files 311 (Dec 23 2026): /311/boston/, from data/311-boston.json (python3 boston311.py count).
import boston311
boston311.render(page, e, SITE, DATELINE)
import rent
RZ = rent.render(page, e, SITE, DATELINE)
import buses
buses.render(page, SITE)      # RIPTA's Sept 2025 cuts (Dec 23 2026)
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
# branch site-five (Dec 24 2026): the page itself is written by home.py, further down, once every page it points to is built. This list still
# holds every headline and deck; home.py's LEADS says which of them lead.
items = [("off-the-roll/", "OFF THE ROLL", f'${T26["exempt"]/1e9:.1f} billion of Providence&#8217;s ${T26["assessed"]/1e9:.0f} billion in property is exempt from full taxation',
          f"Colleges, hospitals, government, a mall and {TS['owners']} owners under tax agreements, set against what they pay the City."),
         ("housing/", "HOUSING · NEW", 'Providence is ahead of the State&#8217;s housing goal by the City&#8217;s own list, and behind by the federal count',
          f'The State wants {HZ["goal"]:,} over five years. Its count of permits and the Census Bureau&#8217;s disagree by more than two to one.'),
         ("buses/", "BUSES · NEW", "RIPTA&#8217;s 2025 cuts took a weekend bus from about 26,800 Rhode Island homes, and nearly all still lack a day they had",
          "Saturday, Sunday or both, counted from RIPTA&#8217;s own timetables before and after Sept. 27, 2025. About 19,000 homes were left with no weekend bus at all."),
         ("rent-stabilization/rings/", "RENT STABILIZATION · NEW", "Three versions of a rent cap for Providence, none of them in force, and who each one leaves in the dark",
          "A full rent registry, a list of units, or the vetoed ordinance as written: who would be covered, what each would cost to run, who would pay, and a backtest of the flat 4 percent since 2015."),
         ("rent-stabilization/", "RENT STABILIZATION", "The vetoed rent ordinance would cover about half of Providence&#8217;s rental homes",
          "Between 44 and 59 percent, depending on how many small landlords live in their own buildings. Counted parcel by parcel from the City&#8217;s tax records, with the State&#8217;s count of subsidized homes. The ordinance is not in force."),
         ("cliffs/", "2028 · NEW", "In 2028 the mall&#8217;s tax agreement ends, every assessment resets, and two institutional payments change",
          "The events that change who pays for Providence, by stage and date, each with its record."),
         ("el-nino/", "EL NIÑO · NEW", "El Niño 2026–27 and Rhode Island",
          "Providence winters, river peaks, winter flounder in the bay and heating oil, from the public record. A series to come."),
         ("sewer/", "WHO PAYS · NEW", "Providence houses of up to six units pay the Bay Commission $309.87 a year per apartment before using any water",
          "Principal and interest take 41 percent of what the Commission raises. The last phase of its sewer-overflow program, which includes a 2.2-mile tunnel, is now put at $1.4 billion. There is no discount for households that can&#8217;t pay."),
         ("wards/", "BY WARD · NEW", f'The vetoed rent ordinance would reach {WZ["hi"]} percent of the rental homes in Ward {WZ["hi_ward"]} and {WZ["lo"]} percent in Ward {WZ["lo_ward"]}, leaving out subsidized homes',
          "Rent coverage, crashes, untaxed property and the tax-sale list, for each of the 15 City Council wards."),
         ("compared/", "COMPARED", "Three bills Providence pays, set against other places",
          "The sewer-overflow tunnels, the dams upstream, and the line against the sea."),
         ("311/", "311 · NEW", f'Providence&#8217;s 311 logged {FZ["web"]:,} of the {FZ["total"]:,} cases in its six largest channels this year as &#8220;Web.&#8221; Its New Request button leads to a sign-in screen',
          f'{FZ["guest"]:,} came through the guest form. What PVD311 publishes, what its menu of {FZ["types"]} case types asks, and who files.'),
         ("downtown-ledger/", "DOWNTOWN LEDGER", "What downtown has, what it lacks, and how long the missing takes to arrive",
          "Workers, storefronts, transit and the walk between them, measured."),
         ("inside-the-line/", "INSIDE THE LINE", "Who the hurricane barrier protects",
          "Elevation, parcels, people and jobs behind the Fox Point barrier, and the water on the other side."),
         ("bike-crashes/", "BIKE CRASHES · NEW", f'Police reported {BZ["n"]:,} crashes involving a bicycle in Rhode Island from {BZ["y0"]} to {BZ["last"]}; {BZ["pvd"]:,} were in Providence',
          f"Every one RIDOT produced in records request 26-373, counted, and all but {_bk['meta']['no_coordinate']} mapped, with where they cluster and what the file leaves out."),
         ("coming-up/", "COMING UP", "What is scheduled, with a source for every date", "Hearings, deadlines, elections and agreements that run out, in Providence and at the State House."),
         ("replays/", "REPLAYS", "Replays: wildfires and threatened animals, replayed from public records", ""),
         ("https://providenceontherecord.substack.com", "REPORTING", "Stories built on the documents, on Substack", "Reporting built on the documents, on Substack.")]
import home
(SITE / "style.css").write_text(CSS + home.CSS + (".cmark{background:#fff1b8}" if PREVIEW5 and os.environ["SITE_FIVE_PREVIEW"] != "plain" else ""))
_fc = (HERE / "fold.css").read_text(); assert _fc.count("--potr-paper:#f7f5f0") == 1
(SITE / "fold.css").write_text(_fc.replace("--potr-paper:#f7f5f0", "--potr-paper:" + PAPER))

# ---------------------------------------------------------------- folded sections
# Downtown Ledger and Inside the Line are built in their own folders (../downtown-ledger,
# ../inside-the-line; run their ./build first). Their built site/ is copied here under a
# path prefix, root-absolute links are re-pointed, and a one-line strip links back home.
NEW = "https://providenceontherecord.org"
ROOTS = r"(?:about|data|fonts|ledger|photos|places|streets|walks|style|og)"
LINK = re.compile(r'(["\'(`])/(?=' + ROOTS + r'\b|#|["\'])')
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;700&family=Roboto+Mono&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet" media=print onload="this.media=\'all\'">'      # late: the text shows before Google Fonts answers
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
            t = t.replace('alt="walk photo">', 'alt="walk photo" loading="lazy" style="min-height:200px">')      # one walk page has 48 MB of photos: each loads as a reader reaches it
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
CONF = {"C": "Confirmed", "L": "Likely", "E": "Estimate"}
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
     offroll.CORRECTION_COMING,
     '<h1>Coming up</h1><p class="deck">What is scheduled in Providence and at the State House through March, and further out, with the source for each date.</p>',
     '<p class="cite">Confirmed: a source states the date. Likely: a statute, a past pattern or an agency&#8217;s own expectation sets it. Estimate: this site&#8217;s own. Dates move; each links to where it comes from.</p>']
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
     "Its agreement pays $750,000 in fiscal 2025 and in fiscal 2026 and schedules nothing after that. The hospital group agreed to negotiate a new one to start by 2028.", "C",
     "https://www.bostonglobe.com/2024/10/01/metro/providence-lifespan-pilot-voluntary-tax-payments/"),
    ("2028-06-30", "2028", "Providence Place's tax agreement expires",
     f"The mall pays the City {offroll.MALL_TEXT} under it. It sold in August for $133 million against a $730.8 million assessment.", "C",
     "https://www.bostonglobe.com/2026/08/20/metro/providence-place-mall-paolino-properties-pyramid-owners/"),
]
try:
    dl = json.load(open(HERE.parent / "downtown-ledger" / "data" / "downtown.json"))
    for it in dl["items"]:
        if it.get("kind") == "project" and it.get("years_out") is not None and it.get("sources") and it["id"] != "mall-tax-cliff":
            if it["id"] in offroll.FAR:      # this site's own estimates, worded by hand
                if offroll.FAR[it["id"]]: far.append(offroll.FAR[it["id"]])
                continue
            y = datetime.date.today().year + it["years_out"]
            basis = (it.get("years_out_basis") or "").lower()
            est = "estimate" in basis
            unver = "not a verified" in basis
            src = dl["sources"].get(it["sources"][0], {}).get("url")
            if src:
                far.append((f"{y}-12-31", str(y), it["name"],
                            "This site's estimate; no agency has stated a date. Details on the Downtown Ledger." if est
                            else ("The year the agency has stated; not yet confirmed." if unver else "The year the agency has stated."),
                            "E" if est else "L" if unver else "C", src))
except FileNotFoundError:
    pass
c.append('<h2>Further out</h2>')
for d0, when, title, why, conf, src in sorted(far):
    c.append(cu_item(when, title, why, conf, src))
c.append('</main>')
(SITE / "coming-up").mkdir(exist_ok=True)
(SITE / "coming-up/index.html").write_text(page("Coming up — Providence, on the record",
    "What is scheduled in Providence and at the State House, with the source for each date.", "../", "".join(c), "coming-up/"))
offroll.check_site(SITE)

# ---------------------------------------------------------------- about, sitemap, robots
# How this is made (branch site-five, Dec 24 2026, from the design audit). Only what the pages and this repository show. The [LIAM: ...] blanks are
# his to fill or cut: what he checks, what he does by hand, who outside has read the work, where to write. Sentences in his voice were drafted by
# Claude and are marked on a preview build.
_rw = (HERE / "static/replays/right-whale/index.html").read_text(); _mb = (HERE / "replays_pages/method.body.html").read_text()
assert "Claude wrote most of the code and we split the mathematics" in _rw and "the tests were registered and run by Claude sessions" in _mb
_C = (lambda s: f'<span class="cmark" title="Claude&#8217;s wording, not yet Liam&#8217;s">{s}</span>') if PREVIEW5 else (lambda s: s)
HOW = ('<h2 id="how">How this is made</h2>'
       '<p>' + _C('I build this site with Claude, an AI system made by Anthropic.') + ' ' + _C('Most of it comes down to one question: who bears the cost? Some of the topics are ones I brought, and some are ones Claude suggested and I chose.') + '</p>'
       '<p>' + _C('What the pages and their code show:') + '</p><ul>'
       '<li>' + _C('Programs build the pages from the records.') + '</li>'
       '<li>' + _C('A records request is named by its number on the page that uses it.') + '</li>'
       '<li>' + _C('Checks in the programs stop a page from being built when a figure disagrees with its source file, and stop it from going up if it would lose a correction.') + '</li>'
       '<li>' + _C('On <a href="../replays/">Replays</a>, Claude sessions registered and ran the tests. On the <a href="../replays/right-whale/">right whale page</a>, Claude wrote most of the code, and Claude and I split the mathematics.') + '</li>'
       '<li>' + _C('A number that comes from a model, not from a record, is labeled <span class="tag model">MODEL</span>.') + '</li></ul>'
       '<p>' + _C('Nothing goes up until I say yes to it. Programs check the figures, and separate Claude sessions work them out again from the records. Mistakes still get through, and each <a href="../corrections/">correction</a> says what was wrong.') + '</p>'
       '<p>' + _C('The calls and the meetings are mine, and so is the decision to publish.') + '</p>'
       '<p>' + _C('No one outside has checked the whole site. City Council staff were sent earlier versions of the rent count.') + '</p>'
       '<p>' + _C('If something here is wrong, write to') + ' <a href="mailto:lfreaney@gmail.com">lfreaney@gmail.com</a>.</p>') if HOW_MADE else ''
ab = ['<main><div class="dateline">ABOUT</div><h1>About this site</h1>',
      '<p class="deck">Providence, on the record publishes reporting and public records on the City of Providence, by <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a>.</p>',
      '<p><img src="../liam-freaney.jpg" width="160" height="160" alt="Liam Freaney, Providence" style="border-radius:50%"></p>',
      '<script type="application/ld+json">{"@context":"https://schema.org","@type":"ProfilePage","url":"https://providenceontherecord.org/about/","dateModified":"2026-12-22","mainEntity":{"@type":"Person","name":"Liam Freaney","alternateName":"Liam Patrick Freaney","url":"https://liamfreaney.com/","image":"https://providenceontherecord.org/liam-freaney.jpg","sameAs":["https://liamfreaney.com/","https://www.youtube.com/@liamfreaney","https://www.linkedin.com/in/lfreaney/","https://pvdeye.org/author/liam-freaney/","https://liamfreaney.substack.com/","https://quackerygazette.com/","https://bsky.app/profile/liamfreaney.com","https://adplist.org/mentors/liam-freaney-mxnzocd9","https://scholar.google.com/citations?user=b8I1lHUAAAAJ","https://www.researchgate.net/profile/Liam-Freaney","https://www.instagram.com/limapapafoxtrot/"]}}</script>',
      HOW,
      '<h2>Liam Freaney elsewhere</h2><ul><li><a href="https://liamfreaney.com/">liamfreaney.com</a></li><li><a href="https://www.youtube.com/@liamfreaney">Walkthroughs of these sections, on YouTube</a></li><li><a href="https://www.bostonglobe.com/2026/04/27/metro/superman-building-proposed-plan-providence-ri-commentary/">Boston Globe commentary: the Superman Building plan (April 27, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/05/13/metro/commentary-ri-providence-rent-stabilization-fight/">Boston Globe commentary: the rent stabilization fight (May 13, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/06/12/metro/commentary-ri-housing-rent-stabilization/">Boston Globe commentary: housing and rent stabilization (June 15, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/07/17/metro/commentary-ri-providence-housing-bond/">Boston Globe commentary: the housing bond (July 17, 2026)</a></li><li><a href="https://www.bostonglobe.com/2026/08/20/metro/commentary-providence-ri-rent-control-primary/">Boston Globe commentary: rent control and the primary (August 20, 2026)</a></li><li><a href="https://ecori.org/when-small-problems-are-fixed-people-can-focus-on-the-bigger-issues/">ecoRI News: When Small Problems Are Fixed, People Can Focus on the Bigger Issues</a></li><li><a href="https://ecori.org/most-people-think-a-311-is-a-number-where-you-complain/">ecoRI News: Most People Think a 311 Is a Number Where You Complain</a></li><li><a href="https://ecori.org/the-fox-point-hurricane-barrier-wont-last-forever/">ecoRI News: The Fox Point Hurricane Barrier Won&#8217;t Last Forever</a></li><li><a href="https://ecori.org/waterfires-published-environmental-statement-doesnt-mention-the-river/">ecoRI News: WaterFire&#8217;s Published Environmental Statement Doesn&#8217;t Mention the River</a></li><li><a href="https://pvdeye.org/author/liam-freaney/">The Providence Eye</a></li><li><a href="https://btown.buzzsprout.com/163601/episodes/20042720-who-bears-the-cost-brown-s-expansion-on-brook-street">Bartholomewtown podcast: Who Bears the Cost? Brown&#8217;s Expansion on Brook Street (October 30, 2026)</a></li><li><a href="https://quackerygazette.com/">The Quackery Gazette</a></li><li><a href="https://www.linkedin.com/in/lfreaney/">LinkedIn</a></li><li><a href="https://adplist.org/mentors/liam-freaney-mxnzocd9">ADPList: free mentoring sessions</a></li><li><a href="https://scholar.google.com/citations?user=b8I1lHUAAAAJ">Google Scholar</a></li><li><a href="https://www.researchgate.net/profile/Liam-Freaney">ResearchGate</a></li><li><a href="https://www.instagram.com/limapapafoxtrot/">Instagram</a></li></ul>',
      '<h2>Sections</h2><ul>',
      '<li><a href="../off-the-roll/">Off the Roll</a>: property that comes off the tax roll, and what its owners pay instead.</li>',
      '<li><a href="../housing/">Housing</a>: how many homes Providence permits and builds, by every count the government keeps.</li>',
      '<li><a href="../rent-stabilization/">Rent stabilization</a>: how many of Providence&#8217;s rental homes the vetoed ordinance would cover, counted parcel by parcel.</li>',
      '<li><a href="../rent-stabilization/rings/">Rent stabilization in rings</a>: three versions of the ordinance, none in force, who each leaves in the dark, what each costs to run, and a backtest of the cap.</li>',
      '<li><a href="../cliffs/">2028</a>: the dated events that change who pays for Providence, starting with 2028.</li>',
      '<li><a href="../el-nino/">El Niño</a>: El Niño 2026–27 and its effects in Rhode Island, for people and for plants, animals and marine life.</li>',
      '<li><a href="../buses/">The weekend bus that didn&#8217;t come back</a>: RIPTA&#8217;s September 2025 cuts, from its own timetables.</li>'
      '<li><a href="../sewer/">Who pays for the sewer</a>: the Narragansett Bay Commission bill, what it pays for, and who can&#8217;t pay it.</li>',
      '<li><a href="../311/">311</a>: what the City&#8217;s service-request system publishes, what its form asks, and who files.</li>',
      '<li><a href="../downtown-ledger/">Downtown Ledger</a>: what downtown Providence has, what it does not, and how long the missing take to arrive.</li>',
      '<li><a href="../inside-the-line/">Inside the Line</a>: the Fox Point Hurricane Barrier and what lies on either side of it.</li>',
      '<li><a href="../bike-crashes/">Bike crashes</a>: every crash involving a bicycle that police reported to the state since 2015, statewide, opening on Providence.</li>',
      '<li><a href="../wards/">By ward</a>: rent coverage, crashes, untaxed property and the tax-sale list, for each of the 15 wards.</li>',
      '<li><a href="../compared/">Compared</a>: Providence&#8217;s sewer bill, Rhode Island&#8217;s dams and the Fox Point barrier, set against other places.</li>',
      '<li><a href="../replays/">Replays</a>: wildfires and threatened animals, replayed from public records.</li>',
      '<li><a href="../coming-up/">Coming up</a>: what is scheduled, with a source for every date.</li>',
      '<li><a href="https://providenceontherecord.substack.com">Reporting</a>: the stories, on Substack.</li></ul>',
      '<h2>Method</h2><p>Every figure on this site comes from a public record, named where it is used. Where a number is a model rather than a record, it is labeled <span class="tag model">MODEL</span>. Most sections publish their data beside them; the others name their sources.</p>',
      '<h2>Corrections</h2><p>Every correction is dated and kept in full on the page it corrects, saying what was wrong and what is right. A dated line near the top of the page says what was corrected.</p>',
      '<p>Downtownledger.com and insidetheline.org now lead here.</p></main>']
(SITE / "about").mkdir(exist_ok=True)
(SITE / "about/index.html").write_text(page("About Liam Freaney — Providence, on the record",
    "What Providence, on the record is, how it works, and how it corrects itself.", "../", "".join(ab), "about/"))
# ---------------------------------------------------------------- home (home.py; after every page it points to)
hold_live.flood(SITE)
_home = home.render(items, SITE, {"HZ": HZ, "RZ": RZ, "FZ": FZ, "VZ": VZ}, preview=PREVIEW5)
if not HOW_MADE: _home = re.sub(r' Built with Claude, an AI system made by Anthropic\. <a href="about/#how">How this is made</a>\.', '', _home)
(SITE / "index.html").write_text(page("Providence, on the record — Liam Freaney",
    "Reporting and public records on the City of Providence, by Liam Freaney.", "", _home))
# ---------------------------------------------------------------- /corrections/ (corrections_page.py; after every page it reads)
import corrections_page      # gathered from the notices on the built pages; nothing on the list is typed here
corrections_page.render(page, e, SITE, _CF)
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
photo_gps.strip(SITE)      # Dec 22 2026: no GPS position in any published photo
hold_live.front311(SITE, FZ); hold_live.flood(SITE)      # again, after the steps that touch every page
fold_guard.warn_changed(HERE.resolve(), _watched)
print(f"dataset markup on {_n} pages")
corrections_page.guard(SITE)      # stops the build if a page carries a dated correction /corrections/ does not have
if not FOOT_APPROVED:
    print("the footer and the opening of /corrections/ are Claude's wording and wait for Liam (FOOT_WORDS in build.py; render() in corrections_page.py)")
    if not PREVIEW5 and not os.environ.get("FOOT_LOOK"): raise SystemExit("build stopped: read the new footer (FOOT_WORDS in build.py) and the opening of /corrections/, change or keep them, then set FOOT_APPROVED = True. SITE_FIVE_PREVIEW=1 for a look.")
# branch site-five: a blank left for Liam must not go out. ./deploy builds without SITE_FIVE_PREVIEW, so it stops here while one is open.
_blank = sorted(str(f.relative_to(SITE)) for f in SITE.rglob("*.html") if "[LIAM" in f.read_text(errors="replace"))
if _blank:
    print(f"blanks for Liam still open on {len(_blank)} page(s): " + ", ".join(_blank))
    if not PREVIEW5: raise SystemExit("build stopped: fill or cut each [LIAM: ...] first (About: HOW in build.py; Replays: replays_pages/build_frags.py, then copy out/pub/method.body.html over replays_pages/method.body.html). SITE_FIVE_PREVIEW=1 for a look.")
