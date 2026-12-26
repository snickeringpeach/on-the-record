#!/usr/bin/env python3
"""Providence's 311 vote, counted: the page for /311/vote/ (Dec 7 2026, Claude for Liam, on "build the thesis").

What it is: the tally his ecoRI column of Dec 7 2026 asks the City to publish ("When Small Problems Are Fixed,
People Can Focus on the Bigger Issues"): what was asked, where, what was marked done and what was cancelled, from
the City's own export (APRA 26-2498). Aggregates only: no addresses, case ids or coordinates.

HELD. This lives in drafts/ (untracked; ./deploy ignores drafts/), so nothing here can ship by accident.
  python3 drafts/311-vote/vote311.py count     -> 311-vote.json (reads ../pvd311 and ../wards; run on the Mac)
  python3 drafts/311-vote/vote311.py preview   -> out/ (the page as the site would serve it) and
                                                  out/311-vote-preview.html (one self-contained file, for a phone)
Release, on Liam's yes only: drafts/311-vote/release.sh. Before that, NOTES.md lists what is Claude's on the page
(class="cmark" on the preview) for him to take, rewrite or cut.
"""
import csv, gzip, json, pathlib, sys, shutil, datetime
import year_turn
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
RELEASED = (HERE / "build.py").exists()                       # True once release.sh has moved this file to the repo root
ROOT = HERE if RELEASED else HERE.parent.parent               # the on-the-record repo
PVD = ROOT.parent / "pvd311"
COUNT = (HERE / "data" / "311-vote.json") if RELEASED else (HERE / "311-vote.json")
RELEASE = True                                                # release.sh sets this, on Liam's yes
CM = ("Cancelled", "Merged")
OUT = ["Resolved", "Cancelled", "Merged", "Open"]
NOTYPE = "(no case type on the record)"
AP = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
E2 = "https://ecori.org/most-people-think-a-311-is-a-number-where-you-complain/"
E3 = "https://ecori.org/a-solution-to-clogged-storm-drains-in-providence/"
E4 = "https://ecori.org/when-small-problems-are-fixed-people-can-focus-on-the-bigger-issues/"


def outcome(status):
    return status if status == "Resolved" or status in CM else "Open"


def eastern_day(stamp):
    """The day in Providence of a UTC stamp in the case file. Until Dec 23 2026 this page cut the UTC string itself, on a `modified`
    column that pvd_export.py had also moved 4 or 5 hours late: 833 for Feb 25 2026, not 1,013. The Eastern day is 1,013 on that file
    and on the corrected one: nothing in this group was changed close enough to midnight for the late clock to move its day."""
    from zoneinfo import ZoneInfo
    return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York")).date().isoformat() if stamp else ""


def latest(globpat):
    return sorted((PVD / "data").glob(globpat))[-1]


def count():
    rows = {r["case_id"]: r for r in csv.DictReader(gzip.open(PVD / "data/pvd/export-cases.csv.gz", "rt"))}
    loc = {r["case_id"]: r["place_status"] for r in csv.DictReader(gzip.open(PVD / "data/pvd/located-cases.csv.gz", "rt"))}
    assert len(rows) == 72952 and len(loc) == 32559, (len(rows), len(loc))
    S = []
    for cid, place in loc.items():
        r = rows[cid]
        w = r["ward"].strip()
        S.append(dict(m=r["opened"][:7], ward=w if (w and place != "city_hall_address") else "none", place=place,
                      type=r["category"].strip() or NOTYPE, out=outcome(r["status"]), status=r["status"],
                      ch=r["channel"].strip() or "(blank)", reason=bool(r["closure_reason"].strip()),
                      dated=bool(r["closed"].strip()), mod=eastern_day(r["modified"])))
    n = len(S)
    outc = Counter(x["out"] for x in S)

    def split(xs):
        k = Counter(x["out"] for x in xs)
        return {o: k.get(o, 0) for o in OUT}

    bytype = defaultdict(list)
    for x in S:
        bytype[x["type"]].append(x)
    types = sorted(({"type": t, "cases": len(xs), **split(xs)} for t, xs in bytype.items()), key=lambda d: (-d["cases"], d["type"]))

    pop = {r["ward"]: int(r["pop"]) for r in csv.DictReader(open(ROOT.parent / "wards/ward_pop.csv"))}
    assert sum(pop.values()) == 190934
    years = 612 / 365.25                                       # Mar 10 2025 to Nov 12 2026, as in pvd311/PVD.md
    wards = []
    for w in [str(i) for i in range(1, 16)] + ["none"]:
        xs = [x for x in S if x["ward"] == w]
        d = {"ward": w, "cases": len(xs), **split(xs)}
        if w != "none":
            d["pop"] = pop[w]
            d["per_1000_per_year"] = round(1000 * len(xs) / pop[w] / years, 1)
        wards.append(d)
    assert sum(d["cases"] for d in wards) == n, "a ward value outside 1-15"
    none = [x for x in S if x["ward"] == "none"]

    months = sorted({x["m"] for x in S})
    bymonth = []
    for m in months:
        xs = [x for x in S if x["m"] == m]
        bymonth.append({"month": m, "cases": len(xs), **split(xs),
                        "snow": sum(1 for x in xs if x["type"].startswith("Snow Plowing")),
                        "no_place_closed": sum(1 for x in xs if x["place"] != "placed" and x["out"] in CM)})

    cm = [x for x in S if x["out"] in CM]
    npc = [x for x in S if x["place"] != "placed" and x["out"] in CM]
    assert len(npc) == 3398 and sum(1 for x in npc if x["mod"] == "2026-02-25") == 1013
    res = [x for x in S if x["out"] == "Resolved"]

    def fifths(name, keep):
        return [{k: r[k] for k in keep} for r in csv.DictReader(open(PVD / "out/funnel" / name))
                if r["variant"] == "main" and r["fifth"] in "12345"]
    t1 = fifths("T1_by_income.csv", ["fifth", "range", "residents", "cases", "per_1000_per_year"])
    t3i = fifths("T3_channel_by_income.csv", ["fifth", "range", "cases", "Web_share", "Phone_share"])
    t3l = fifths("T3_channel_by_limited_english.csv", ["fifth", "range", "cases", "Web_share", "Phone_share"])
    assert len(t1) == 5 and len(t3i) == 5 and len(t3l) == 5
    t7 = next(csv.DictReader(open(PVD / "out/funnel/T7_repeat_share.csv")))
    assert t7["cut"] == "all keyed cases"

    snapf = latest("public/*.json"); snap = json.load(open(snapf))
    made = sorted(r["createdon"] for r in snap)
    anf = latest("analytics/*.json"); an = json.load(open(anf))
    ctf = latest("case-types-*.json"); ct = json.load(open(ctf))
    first = json.load(open(sorted((PVD / "data").glob("case-types-*.json"))[0]))
    offer_words = ("offer", "volunteer", "donat")
    offerlike = [t["name"] for t in ct if any(w in (t["name"] + " " + t["description"]).lower() for w in offer_words)]

    cube = Counter((x["m"], x["ward"], x["type"], x["out"]) for x in S)
    tnames = sorted(bytype)
    wnames = [str(i) for i in range(1, 16)] + ["none"]
    cells = sorted([months.index(m), wnames.index(w), tnames.index(t), OUT.index(o), k] for (m, w, t, o), k in cube.items())

    out = {
        "counted_on": datetime.date.today().isoformat(),
        "source": "PVD311 case export, City of Providence, APRA request 26-2498 (All Cases - APRA26-2498.xlsx), released Nov. 14, 2026",
        "window": ["2025-03-10", "2026-11-12"],
        "scope_note": "Cases opened on the City's current system, Mar. 10 2025 to Nov. 12 2026. Out: 25 drafts and 135 cases the export marks as not resident-initiated.",
        "export_cases_all_years": len(rows),
        "cases": n,
        "outcome": {o: outc.get(o, 0) for o in OUT},
        "status": dict(Counter(x["status"] for x in S).most_common()),
        "channel": dict(Counter(x["ch"] for x in S).most_common()),
        "place": dict(Counter(x["place"] for x in S).most_common()),
        "types": types,
        "wards": wards,
        "no_ward": {"cases": len(none), "at_city_hall_address": sum(1 for x in none if x["place"] == "city_hall_address"),
                    "web": sum(1 for x in none if x["ch"] == "Web")},
        "months": bymonth,
        "cancelled_or_merged": {"cases": len(cm), "no_reason": sum(1 for x in cm if not x["reason"])},
        "no_place_closed": {"cases": len(npc), "web": sum(1 for x in npc if x["ch"] == "Web"),
                            "no_reason": sum(1 for x in npc if not x["reason"]),
                            "no_point": sum(1 for x in npc if x["place"] == "no_point"),
                            "snow": sum(1 for x in npc if x["type"].startswith("Snow Plowing")),
                            "last_modified_2026_02_25": 1013},
        "resolved": {"cases": len(res), "with_resolution_date": sum(1 for x in res if x["dated"])},
        "repeats": {k: int(t7[k]) for k in ("cases", "firsts", "repeats", "same_day_duplicates")},
        "income_fifths": t1, "channel_by_income_fifth": t3i, "channel_by_limited_english_fifth": t3l,
        "public_list": {"read": snapf.stem, "cases": len(snap), "from": made[0][:10], "to": made[-1][:10],
                        "top_types": Counter((r["cop_casetype"] or "").strip() for r in snap).most_common(5)},
        "city_analytics": {"read": anf.stem, "case_types_ytd": an["case_types_ytd"], "origins_ytd": an["origins_ytd"]},
        "case_types": {"list_last_changed": ctf.stem.replace("case-types-", ""), "n": len(ct), "first": ct[0]["name"], "last": ct[-1]["name"],
                       "first_read": sorted((PVD / "data").glob("case-types-*.json"))[0].stem.replace("case-types-", ""), "n_first_read": len(first),
                       "added_since": sorted({t["name"] for t in ct} - {t["name"] for t in first}),
                       "dropped_since": sorted({t["name"] for t in first} - {t["name"] for t in ct}),
                       "offer_word_hits": offerlike},
        "explorer": {"months": months, "wards": wnames, "types": tnames, "outcomes": OUT, "cells": cells},
    }
    json.dump(out, open(COUNT, "w"), separators=(",", ":"))
    return out


STYLE = """<style>
.vf{display:flex;flex-wrap:wrap;gap:10px 16px;margin:0 0 12px}
.vf label{display:flex;flex-direction:column;gap:4px;font:500 13px/18px var(--sans);color:var(--muted)}
.vf select,.vf input{font:400 16px/22px var(--sans);padding:8px 10px;border:1px solid var(--rule);border-radius:2px;background:var(--raised);color:var(--ink);min-width:10.5rem;max-width:100%}
.vbtn{font:500 14px/20px var(--sans);padding:8px 12px;border:1px solid var(--rule);border-radius:2px;background:var(--raised);color:var(--harbor);cursor:pointer}
.vm{margin:0 0 8px}
.vr{display:grid;grid-template-columns:5.8rem 1fr 3.2rem;gap:8px;align-items:center;padding:3px 0;font:400 13px/18px var(--sans)}
.vb{display:flex;height:14px}.vb i{display:block;height:14px}
.vb .r,.vk .r{background:var(--ink)}.vb .c,.vk .c{background:var(--record)}.vb .o,.vk .o{background:#a9a59c}
.vn{text-align:right;font:400 12px/18px var(--mono)}
.vk{font:500 12px/18px var(--sans);color:var(--muted);margin:0 0 16px}
.vk i{display:inline-block;width:10px;height:10px;margin:0 5px 0 0;vertical-align:-1px}.vk span{margin-right:14px;white-space:nowrap}
.cmark{background:#fff1b8}
</style>"""

SCRIPT = """<script>
(function(){
 var D=null,S={w:"all",p:"all",q:"",all:false};
 var tb=document.getElementById("vt-body"),sm=document.getElementById("vt-sum"),more=document.getElementById("vt-more"),vf=document.getElementById("vf");
 var PL={all:"March 10, 2025, to Nov. 12, 2026","2025":"2025, from March 10","2026":"2026, to Nov. 12",last6:"June 1 to Nov. 12, 2026"};
 function f(n){return n.toLocaleString("en-US")}
 function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
 function pc(a,b){return b?Math.round(100*a/b)+"%":"0%"}
 function okM(i){if(S.p==="all")return true;if(S.p==="last6")return i>=D.months.length-6;return D.months[i].slice(0,4)===S.p}
 function draw(){
  var q=S.q.replace(/^\\s+|\\s+$/g,"").toLowerCase(),by={},T=[0,0,0,0],i,c,r,k,rows=[],h="";
  for(i=0;i<D.cells.length;i++){c=D.cells[i];
   if(S.w!=="all"&&D.wards[c[1]]!==S.w)continue;
   if(!okM(c[0]))continue;
   if(q&&D.types[c[2]].toLowerCase().indexOf(q)<0)continue;
   r=by[c[2]]||(by[c[2]]=[0,0,0,0]);r[c[3]]+=c[4];T[c[3]]+=c[4];}
  for(k in by){r=by[k];rows.push({t:D.types[k],r:r,n:r[0]+r[1]+r[2]+r[3]})}
  rows.sort(function(a,b){return b.n-a.n||(a.t<b.t?-1:1)});
  var tot=T[0]+T[1]+T[2]+T[3],lim=(S.all||q)?rows.length:Math.min(rows.length,25);
  for(i=0;i<lim;i++){r=rows[i];h+="<tr><td>"+esc(r.t)+'</td><td class="n">'+f(r.n)+'</td><td class="n">'+f(r.r[0])+'</td><td class="n">'+f(r.r[1]+r.r[2])+'</td><td class="n">'+f(r.r[3])+"</td></tr>"}
  if(!rows.length)h='<tr><td colspan="5">No case type has that word. This count is by the City\\u2019s categories; what residents wrote is not in the export.</td></tr>';
  else h+='<tr class="total"><td>'+(q?"Matching case types":"All case types")+" ("+rows.length+')</td><td class="n">'+f(tot)+'</td><td class="n">'+f(T[0])+'</td><td class="n">'+f(T[1]+T[2])+'</td><td class="n">'+f(T[3])+"</td></tr>";
  tb.innerHTML=h;
  more.style.display=(rows.length>25&&!q)?"":"none";
  more.textContent=S.all?"Show the top 25":"Show all "+rows.length+" case types";
  var wl=S.w==="all"?"All of Providence":(S.w==="none"?"No ward on the record":"Ward "+S.w);
  sm.textContent=wl+", "+PL[S.p]+(q?", case types with \\u201c"+S.q+"\\u201d":"")+": "+f(tot)+" reports. "+f(T[0])+" marked Resolved ("+pc(T[0],tot)+"), "+f(T[1]+T[2])+" cancelled or merged ("+pc(T[1]+T[2],tot)+"), "+f(T[3])+" not closed ("+pc(T[3],tot)+").";
 }
 function start(j){D=j;vf.style.display="";
  document.getElementById("vw").onchange=function(){S.w=this.value;draw()};
  document.getElementById("vp").onchange=function(){S.p=this.value;draw()};
  document.getElementById("vq").oninput=function(){S.q=this.value;draw()};
  more.onclick=function(){S.all=!S.all;draw()};
  draw()}
 if(window.VOTE_DATA)start(window.VOTE_DATA);
 else if(window.fetch)fetch("data/vote.json").then(function(x){return x.json()}).then(function(j){start(j.explorer)});
})();
</script>"""


def render(page, e, SITE, DATELINE, preview=False):
    if not (RELEASE or preview):
        raise SystemExit("vote311: HELD. RELEASE is False until Liam says ship it.")
    c = json.load(open(COUNT))
    N = lambda x: f"{x:,}"
    P = lambda a, b: f"{a / b:.0%}"
    C = (lambda s: f'<span class="cmark">{s}</span>') if preview else (lambda s: s)
    n = c["cases"]; o = c["outcome"]; cm = o["Cancelled"] + o["Merged"]
    ct = c["case_types"]; pl = c["public_list"]; cmr = c["cancelled_or_merged"]; npc = c["no_place_closed"]
    res = c["resolved"]; rp = c["repeats"]; nw = c["no_ward"]

    def day(iso):
        y, m, d = iso.split("-"); return f"{AP[int(m) - 1]} {int(d)}, {y}"

    FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

    def mon(ym, short=False):
        y, m = ym.split("-"); return f"{(AP if short else FULL)[int(m) - 1]} {y}"

    counted = day(c["counted_on"])
    b = [STYLE, f'<main><div class="dateline">PROVIDENCE · {year_turn.UPDATED}</div>',
         f'<h1>{C("Providence&#8217;s 311 Vote, Counted")}</h1>',
         f'<p class="deck">Residents filed {N(n)} reports with the City&#8217;s 311 desk in twenty months. This is the tally: what was asked, where, what the City marked done, and what it cancelled.</p><p class="cite">The count includes 3,398 records cancelled or merged with no usable location. The City says these are unfinished submissions, not completed requests.</p>',
         '<p class="byline">By Liam Freaney · from the City of Providence&#8217;s PVD311 case export (APRA request 26-2498), 311.providenceri.gov and the Census Bureau</p>',
         year_turn.NOTE % ('This page said the City had not answered why the records with no usable location begin in December 2025, or why they give no reason. It had, and the mistake was this site&#8217;s. '
             'Carl Grondin, press secretary to Mayor Brett Smiley, answered on Dec. 15 and Dec. 18. His answers are on the page now, under &#8220;Cancelled or merged.&#8221;') +
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">'
         + C('Correction, Dec. 23, 2026: This page said 833 of the records closed with no usable location were last changed on Feb. 25, 2026; the number is 1,013. '
             'The City&#8217;s file already gives that time in UTC, and I had converted it to UTC a second time, which pushed that afternoon&#8217;s changes into Feb. 26.') + '</p>'
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">'
         + C('Correction, Dec. 8, 2026: An earlier version of this page said I did not have the records I asked the City for on Oct. 1 about unfinished reports and dropped calls. '
             'The City released one of them, its 311 site&#8217;s web analytics, on Nov. 6 (APRA request 26-2576).') + '</p>',
         '<div class="big">'
         f'<div><b>{N(n)}</b><span>reports filed, March 10, 2025, to Nov. 12, 2026</span></div>'
         f'<div><b>{N(o["Resolved"])}</b><span>marked Resolved ({P(o["Resolved"], n)})</span></div>'
         f'<div><b>{N(cm)}</b><span>closed as Cancelled or Merged ({P(cm, n)})</span></div>'
         f'<div><b>{N(o["Open"])}</b><span>not closed as of Nov. 12 ({P(o["Open"], n)})</span></div></div>']

    b.append(f'<p>A photo of a pothole is a vote. A noise complaint is a vote. I made that argument in ecoRI News on <a href="{E4}">Dec. 7, 2026</a>, '
             f'following columns on <a href="{E2}">Oct. 12</a> and <a href="{E3}">Nov. 23</a>. Those columns are opinion, and are labeled that way where they ran. '
             + C('This page is the count.') + '</p>')
    b.append(f'<p>On its 311 site the City shows a rolling seven days of cases, and the year&#8217;s totals for its six most-requested case types and its six largest channels. '
             'The rest is here: every case type, by ward and by month, and what became of each report, from the case records the City released to me under the Access to Public Records Act.</p>')
    b.append(f'<p class="cite">Source: PVD311 &#8220;Public Requests&#8221; and &#8220;Top Service Requests&#8221; pages, read {day(c["city_analytics"]["read"])}.</p>')

    b.append(f'<h2>{C("Five asks, against the record")}</h2>')
    b.append('<p>The Dec. 7 column asks five things of the City&#8217;s desk. This is where the record stands on each.</p>')
    asks = [("Publish every case, not the last seven days of them.",
             f'The City&#8217;s site showed {N(pl["cases"])} cases on {day(pl["read"])}, opened in the seven days before. The export behind this page has {N(n)}, for twenty months.'),
            ("Count the reports that are started and never finished, and the calls that drop.",
             C('I asked for both on Oct. 1, 2026. For the web, the City released one file on Nov. 6 (APRA request 26-2576): page views and active users for each page of its 311 site, by month from April 2025. '
               'It has no count of reports started or sent. For the rest of the request, the City wrote that it') + ' &#8220;has no responsive records.&#8221; In December 2026 the City said the 3,398 records closed with no usable location are unfinished submissions. '
             + C('The call-center counts (26-2577) are not released: the City estimated a $30 fee on Oct. 16, and I asked it to waive the fee on Nov. 20 and again on Dec. 8.')),
            ("Record a reason whenever a request is cancelled.",
             f'{N(cmr["no_reason"])} of the {N(cmr["cases"])} cases closed as Cancelled or Merged carry no closure reason in the export. {N(npc["no_reason"])} of those are the records with no usable location, which the City calls unfinished submissions.'),
            ("Take a sentence and a photo in place of a category.",
             f'The form begins with a list of {ct["n"]} case types. The export the City released has no column for what residents wrote.'),
            ("Open the desk to offers as well as complaints.",
             f'None of the {ct["n"]} case types is a way to offer to do a job, and the export has no column for an offer.')]
    b.append('<div class="tablewrap"><table><tr><th>The ask</th><th>The record</th></tr>'
             + "".join(f'<tr><td>{a}</td><td>{r}</td></tr>' for a, r in asks) + '</table></div>')

    b.append('<h2 id="asked">What was asked</h2>')
    b.append('<p>Every case type residents used, ranked by the number of reports. Choose a ward or a period, or type a word.</p>')
    wopts = '<option value="all">All of Providence</option>' + "".join(f'<option value="{i}">Ward {i}</option>' for i in range(1, 16)) + '<option value="none">No ward on the record</option>'
    b.append('<div class="vf" id="vf" style="display:none"><label>Ward<select id="vw">' + wopts + '</select></label>'
             '<label>Opened<select id="vp"><option value="all">March 2025 to Nov. 12, 2026</option><option value="2025">2025 (from March 10)</option>'
             '<option value="2026">2026 (to Nov. 12)</option><option value="last6">June 1 to Nov. 12, 2026</option></select></label>'
             '<label>Case type has the word<input id="vq" type="search" placeholder="pothole, noise, tree" autocomplete="off"></label></div>')
    b.append('<div class="tablewrap"><table id="vt"><thead><tr><th>Case type</th><th class="n">Reports</th><th class="n">Marked Resolved</th>'
             '<th class="n">Cancelled or Merged</th><th class="n">Not closed</th></tr></thead><tbody id="vt-body">')
    for t in c["types"][:25]:
        b.append(f'<tr><td>{e(t["type"])}</td><td class="n">{N(t["cases"])}</td><td class="n">{N(t["Resolved"])}</td>'
                 f'<td class="n">{N(t["Cancelled"] + t["Merged"])}</td><td class="n">{N(t["Open"])}</td></tr>')
    b.append(f'<tr class="total"><td>All case types ({len(c["types"])})</td><td class="n">{N(n)}</td><td class="n">{N(o["Resolved"])}</td>'
             f'<td class="n">{N(cm)}</td><td class="n">{N(o["Open"])}</td></tr></tbody></table></div>')
    b.append('<p><button class="vbtn" id="vt-more" type="button" style="display:none"></button></p>')
    b.append(f'<p class="cite" id="vt-sum">All of Providence, March 10, 2025, to Nov. 12, 2026: {N(n)} reports. The 25 most-used case types are shown.</p>')
    b.append('<p class="cite">Source: PVD311 case export, APRA request 26-2498. &#8220;MCCS Intake&#8221; is a case type of the Mayor&#8217;s Center for City Services, the City office reached at 3-1-1. '
             '&#8220;Not closed&#8221; is every status other than Resolved, Cancelled or Merged, as of Nov. 12, 2026.</p>')

    b.append('<h2 id="where">Where</h2>')
    wr = [w for w in c["wards"] if w["ward"] != "none"]
    rk = sorted(wr, key=lambda w: -w["per_1000_per_year"])
    names = lambda ws: (lambda xs: ", ".join(xs[:-1]) + " and " + xs[-1])([w["ward"] for w in sorted(ws, key=lambda w: int(w["ward"]))])
    hi, lo = rk[:4], rk[-4:]
    b.append(f'<p>By the ward on each case record. Wards {names(hi)} filed between {min(w["per_1000_per_year"] for w in hi)} and {max(w["per_1000_per_year"] for w in hi)} reports '
             f'per 1,000 residents a year. Wards {names(lo)} filed between {min(w["per_1000_per_year"] for w in lo)} and {max(w["per_1000_per_year"] for w in lo)}. '
             'A count of reports per resident measures reporting, not need.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Ward</th><th class="n">Reports</th><th class="n">Per 1,000 residents a year</th><th class="n">Marked Resolved</th>'
             '<th class="n">Cancelled or Merged</th><th class="n">Not closed</th></tr>')
    for w in c["wards"]:
        lab = f'Ward {w["ward"]}' if w["ward"] != "none" else "No ward on the record"
        rate = f'{w["per_1000_per_year"]:.1f}' if w["ward"] != "none" else "&#8212;"
        b.append(f'<tr><td>{lab}</td><td class="n">{N(w["cases"])}</td><td class="n">{rate}</td><td class="n">{N(w["Resolved"])}</td>'
                 f'<td class="n">{N(w["Cancelled"] + w["Merged"])}</td><td class="n">{N(w["Open"])}</td></tr>')
    b.append(f'<tr class="total"><td>Providence</td><td class="n">{N(n)}</td><td class="n">{1000 * n / 190934 / (612 / 365.25):.1f}</td><td class="n">{N(o["Resolved"])}</td>'
             f'<td class="n">{N(cm)}</td><td class="n">{N(o["Open"])}</td></tr></table></div>')
    b.append(f'<p class="cite">Source: PVD311 case export; ward populations from the 2020 census, by block, in the ward lines drawn in 2022. Of the {N(nw["cases"])} reports with no ward, '
             f'{N(nw["at_city_hall_address"])} carry City Hall&#8217;s own address, 25 Dorrance St., and are counted here as having none; {N(nw["web"])} of the {N(nw["cases"])} came in through the website.</p>')

    b.append('<h2 id="when">When</h2>')
    ms = c["months"]; mx = max(m["cases"] for m in ms); top = max(ms, key=lambda m: m["cases"])
    b.append(f'<p>By the month each report was opened. {mon(top["month"])} had {N(top["cases"])}, the most of any month; {N(top["snow"])} of them asked for snow plowing, salting or sanding.</p>')
    b.append('<div class="vm">')
    for m in ms:
        star = "*" if m["month"] in (ms[0]["month"], ms[-1]["month"]) else ""
        seg = "".join(f'<i class="{k}" style="width:{100 * v / mx:.2f}%"></i>' for k, v in (("r", m["Resolved"]), ("c", m["Cancelled"] + m["Merged"]), ("o", m["Open"])))
        b.append(f'<div class="vr"><span>{mon(m["month"], True)}{star}</span><span class="vb">{seg}</span><span class="vn">{N(m["cases"])}</span></div>')
    b.append('</div><p class="vk"><span><i class="r"></i>Marked Resolved</span><span><i class="c"></i>Cancelled or Merged</span><span><i class="o"></i>Not closed</span></p>')
    b.append('<p class="cite">* Partial months: the export begins March 10, 2025, and ends Nov. 12, 2026. Source: PVD311 case export.</p>')
    tt = ", ".join(f'{e(t)} ({k})' for t, k in pl["top_types"][:3])
    b.append(f'<p>The export ends Nov. 12. Since then the public record is the City&#8217;s rolling list. On {day(pl["read"])}, it showed {N(pl["cases"])} cases opened from {day(pl["from"])[:-6]} to {day(pl["to"])[:-6]}, led by {tt}.</p>')
    b.append('<p class="cite">Source: PVD311 &#8220;Public Requests,&#8221; snapshotted daily. Counts only.</p>')

    b.append('<h2 id="how">How it came in</h2>')
    b.append('<div class="tablewrap"><table><tr><th>Channel, as the City logged it</th><th class="n">Reports</th><th class="n">Share</th></tr>')
    for k, v in c["channel"].items():
        b.append(f'<tr><td>{e(k if k != "(blank)" else "No channel on the record")}</td><td class="n">{N(v)}</td><td class="n">{P(v, n) if v / n >= 0.005 else "under 1%"}</td></tr>')
    b.append('</table></div><p class="cite">Source: PVD311 case export.</p>')
    f1, f5 = c["income_fifths"][0], c["income_fifths"][-1]
    i1, i5 = c["channel_by_income_fifth"][0], c["channel_by_income_fifth"][-1]
    l1, l5 = c["channel_by_limited_english_fifth"][0], c["channel_by_limited_english_fifth"][-1]
    rng = lambda r: (lambda a, z: f'${float(a) / 1000:.0f}K&#8211;${float(z) / 1000:.0f}K')(*r.split(" - "))
    lrng = lambda r: (lambda a, z: f'{float(a):.0%} to {float(z):.0%}')(*r.split(" - "))
    sh = lambda x: f'{float(x):.0%}'
    b.append(f'<p>Which door people use differs by neighborhood. In the fifth of census tracts with the lowest household incomes, residents filed {f1["per_1000_per_year"]} reports per 1,000 a year; in the highest fifth, {f5["per_1000_per_year"]}.</p>')
    b.append('<div class="tablewrap"><table><tr><th>Neighborhoods</th><th class="n">Reports</th><th class="n">By phone</th><th class="n">By website</th></tr>'
             f'<tr><td>Census tracts, lowest fifth by median household income ({rng(i1["range"])})</td><td class="n">{N(int(i1["cases"]))}</td><td class="n">{sh(i1["Phone_share"])}</td><td class="n">{sh(i1["Web_share"])}</td></tr>'
             f'<tr><td>Census tracts, highest fifth ({rng(i5["range"])})</td><td class="n">{N(int(i5["cases"]))}</td><td class="n">{sh(i5["Phone_share"])}</td><td class="n">{sh(i5["Web_share"])}</td></tr>'
             f'<tr><td>Block groups where {lrng(l5["range"])} of households are limited-English (highest fifth)</td><td class="n">{N(int(l5["cases"]))}</td><td class="n">{sh(l5["Phone_share"])}</td><td class="n">{sh(l5["Web_share"])}</td></tr>'
             f'<tr><td>Block groups with no limited-English households (lowest fifth)</td><td class="n">{N(int(l1["cases"]))}</td><td class="n">{sh(l1["Phone_share"])}</td><td class="n">{sh(l1["Web_share"])}</td></tr>'
             '</table></div>')
    b.append(f'<p class="cite">Source: PVD311 case export, the {N(c["place"]["placed"])} reports with a map point inside the city, placed in 2020 census tracts and block groups; '
             'American Community Survey 5-year estimates, 2020&#8211;2024 (tables B19013 and C16002). Rates count residents only, so tracts with many visitors and commuters run high.</p>')

    b.append('<h2 id="done">What the City marked done</h2>')
    b.append(f'<p>{N(res["cases"])} of the {N(n)} reports are marked Resolved. The export gives a resolution date for {N(res["with_resolution_date"])} of them. '
             + C('So this page reports what was marked done, not how long it took.') + '</p>')
    b.append('<div class="tablewrap"><table><tr><th>Status on Nov. 12, 2026</th><th class="n">Reports</th></tr>'
             + "".join(f'<tr><td>{e(k)}</td><td class="n">{N(v)}</td></tr>' for k, v in c["status"].items()) + '</table></div>')
    b.append('<p class="cite">Source: PVD311 case export. Statuses are the City&#8217;s.</p>')

    b.append('<h2 id="cancelled">Cancelled or merged</h2>')
    mm = {m["month"]: m["no_place_closed"] for m in ms}
    before = max(v for k, v in mm.items() if k < "2025-12")
    b.append(f'<p>The City closed {N(cm)} of the {N(n)} as Cancelled ({N(o["Cancelled"])}) or Merged ({N(o["Merged"])}). In the export, {N(cmr["no_reason"])} of those carry no closure reason.</p>')
    b.append(f'<p>Most are one kind of record: {N(npc["cases"])} with no usable location, {N(npc["no_point"])} of them with no map point at all, and {N(npc["web"])} opened through the website. '
             f'From March through November 2025 there were never more than {before} such records in a month. There were {mm["2025-12"]} in December 2025, {N(mm["2026-01"])} in January 2026, '
             f'{N(mm["2026-02"])} in February, {N(mm["2026-03"])} in March and {N(mm["2026-04"])} in April. {N(npc["snow"])} of the {N(npc["cases"])} asked for snow plowing, salting or sanding. '
             f'{N(npc["last_modified_2026_02_25"])} were last changed on one day, Feb. 25, 2026.</p>')
    b.append('<p>The City&#8217;s account: Carl Grondin, press secretary to Mayor Brett Smiley, said on Dec. 7, 2026, that the system creates a record as soon as someone begins a report online, '
             'whether or not the person finishes it, and that a request may be cancelled when there is not enough information to identify the location or the problem. Asked about Feb. 25, he said that '
             'given the volume of requests from the February blizzard, PVD311 used the system&#8217;s bulk function to close records, that requests for plowing were passed to the Department of Public Works, '
             'and that residents who had given an email address and opted in were notified by email. '
             'A cancelled or merged status, he said, &#8220;does not necessarily indicate that the underlying issue was not addressed.&#8221;</p>')
    b.append('<p>I asked why these records begin in December 2025, nine months after the system started. Grondin said on Dec. 15, 2026, that drafts were locked when the system launched, so users could not go back to an unfinished report and edit it. '
             'The City later corrected that, he said, and the change &#8220;accounts for the difference in how unfinished reports were captured and processed.&#8221; On Dec. 18 he said the correction went live on June 16, 2026.</p>')
    b.append('<p>I also asked why nearly all of them have no closure reason. He said they are &#8220;unfinished submissions rather than completed service requests,&#8221; and that cancelling them clears incomplete records and is not a decision about the problem reported. '
             'Of the 974 requests created on Feb. 25, he said, 354 were later cancelled because an address or other required information was missing. They are in the 974 because they were created in the system, and would not be in a report limited to active or resolved requests.</p>')
    assert mm["2025-12"] > before and mm["2026-05"] > mm["2026-06"] > mm["2026-07"]          # the next paragraph says so
    b.append(f'<p>June 16, 2026, is about six months after these records began to rise in the export, by the month each was opened: {mm["2025-12"]} in December 2025, then {N(mm["2026-01"])} in January 2026. '
             f'The count does not jump in June: {mm["2026-05"]} in May, {mm["2026-06"]} in June and {mm["2026-07"]} in July.</p>')
    b.append('<p class="cite">Sources: PVD311 case export; Carl Grondin, press secretary, Office of the Mayor, emails to the author, Dec. 7, 15 and 18, 2026, on the record.</p>')

    b.append('<h2 id="twice">Reported more than once</h2>')
    rr = rp["repeats"] + rp["same_day_duplicates"]
    b.append(f'<p>Of the {N(rp["cases"])} reports with a usable address, {N(rr)} ({P(rr, rp["cases"])}) are the same problem at the same address reported again within 90 days ({N(rp["repeats"])}) '
             f'or filed again within 24 hours ({N(rp["same_day_duplicates"])}). The record doesn&#8217;t say why.</p>')
    b.append('<p class="cite">Source: PVD311 case export; reports matched on case type and address.</p>')

    b.append('<h2 id="offered">What was offered</h2>')
    b.append(f'<p>The record can&#8217;t say. The form begins with a list of {ct["n"]} case types, from &#8220;{e(ct["first"])}&#8221; to &#8220;{e(ct["last"])}.&#8221; '
             'None is a way for a resident to offer to do a job. The export has no column for an offer, and no description text in which one could be read.</p>')
    b.append(f'<p class="cite">Source: the case-type list on the PVD311 guest form, last changed by {day(ct["list_last_changed"])}, and unchanged when read {day(pl["read"])}; the export&#8217;s columns.</p>')

    b.append(f'<h2 id="missing">{C("What this count doesn&#8217;t have")}</h2><ul class="open">'
             '<li>What residents wrote. The export has no description column, so the City&#8217;s categories are all there is to count.</li>'
             '<li>Which reports were started and never finished, and calls that never became a case.</li>'
             '<li>Problems nobody reported.</li>'
             '<li>When the work was done.</li>'
             f'<li>A ward for {N(nw["cases"])} of the reports.</li>'
             '<li>Anything after Nov. 12, 2026, beyond the City&#8217;s seven-day list.</li>'
             '<li>The City&#8217;s own objectives. The Dec. 7 column argues for setting a count like this beside them. This page has only the count.</li></ul>')

    b.append('<h2 id="method">Method</h2>')
    b.append(f'<p>The source is &#8220;All Cases - APRA26-2498.xlsx,&#8221; released to me by the City of Providence on Nov. 14, 2026: {N(c["export_cases_all_years"])} cases opened from Jan. 1, 2023, to Nov. 12, 2026. '
             f'This page counts the {N(n)} opened on the City&#8217;s current system, which begins in the export on March 10, 2025. It leaves out 25 drafts and 135 cases the export marks as not started by a resident. '
             'A ward is the ward on the case record. Dates are the export&#8217;s timestamps, which are in UTC. Counts only: no addresses, case numbers or map points are published here.</p>')
    b.append('<h2>Data</h2><p><a href="data/vote.json">vote.json</a>: every count on this page, and the counts by month, ward, case type and outcome behind the table.</p></main>')
    b.append("<!--VOTE_DATA-->" + SCRIPT)

    out = SITE / "311" / "vote"; (out / "data").mkdir(parents=True, exist_ok=True)
    json.dump({k: v for k, v in c.items()}, open(out / "data/vote.json", "w"), separators=(",", ":"))
    (out / "index.html").write_text(page("Providence’s 311 vote, counted — Providence, on the record",
        f"{N(n)} reports to Providence’s 311 desk, counted: what was asked, where, what the City marked done and what it cancelled.",
        "../../", "".join(b), "311/vote/"))
    return dict(cases=n, resolved=o["Resolved"], cancelled_or_merged=cm, open=o["Open"])


def preview():
    src = (ROOT / "build.py").read_text()
    head = src.split("# ---------------------------------------------------------------- data")[0]
    ns = {"__file__": str(ROOT / "build.py"), "__name__": "build_head"}
    exec(compile(head, "build.py", "exec"), ns)
    out = HERE / "out"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    (out / "style.css").write_text(ns["CSS"])
    z = render(ns["page"], ns["e"], out, ns["DATELINE"], preview=True)
    h = (out / "311/vote/index.html").read_text()
    link = '<link rel="stylesheet" href="../../style.css">'
    assert h.count(link) == 1 and h.count("<!--VOTE_DATA-->") == 1 and h.count("<body>") == 1
    c = json.load(open(COUNT))
    one = (h.replace(link, "<style>" + ns["CSS"] + "</style>")
            .replace("<!--VOTE_DATA-->", "<script>window.VOTE_DATA=" + json.dumps(c["explorer"], separators=(",", ":")) + ";</script>")
            .replace("<body>", '<body><div style="background:#b3261e;color:#fff;font:700 13px/18px system-ui,sans-serif;padding:8px 16px;text-align:center">'
                               'PREVIEW · not published · highlighted lines are Claude&#8217;s wording or framing</div>'))
    (out / "311-vote-preview.html").write_text(one)
    return z


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "count":
        o = count(); print("counted", o["cases"], o["outcome"], "->", COUNT)
    elif cmd == "preview":
        print("preview", preview(), "->", HERE / "out")
    else:
        print(__doc__)
