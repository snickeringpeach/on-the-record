"""Address lookup for the rent stabilization page (B16, Oct 13 2026, Claude for Liam).
Writes site/rent-stabilization/lookup/index.html + lookup.json from ../rent-coverage
(whole_count.csv, the 2025 roll). No owner names.
Called from rent.render(). Not published until Liam says deploy.
"""
import csv, json, pathlib

RC = pathlib.Path(__file__).parent.parent / "rent-coverage"

CODES = {  # whole_count.csv CLASS -> short code shown by the page
    "covered": "C",
    "owner may live there": "OL",          # not taxed as owner-occupied, but the owner's bill comes to the building
    "exempt 13-78(n) owner-occupied 1-4": "OO",
    "owner's own home": "OO",
    "exempt 13-78(n) second property": "SP",
    "exempt 13-78(m) built 2022+": "NC",
    "exempt 13-78(j) HUD project-based": "HUD",
    "unknown 13-78(j) owner on HUD's list": "HU",
    "exempt 13-78(j) public housing": "PH",
    "exempt 13-78(i) 8 Law": "8L",
    "exempt 13-78(a) assisted living": "AL",
    "not settled": "UN",
    "homes on a parcel taxed as vacant land": "UN",
    "not a home": "X",
    "not counted": "X",
}

# What the page prints for each code; lookup.json carries the same words, so a copied or downloaded answer says it too (Dec 23 2026).
IFLAW = "Would be exempt, under the vetoed text: "
MAYBE = "May be exempt, under the vetoed text: "          # the record is a matched name, or the assessor's year
NONE = " That text is not in force."
PROG = " That text is not in force. A housing program may still limit the rent here."
ANSWERS = {
    "C": ["Would be covered, under the vetoed text", "If that text became law, its rent limits would apply to the rented units in this building. It is not in force, and no citywide limit applies today."],
    "CN": ["Would probably be covered, under the vetoed text", "The Assessor’s date for this building is too early for the new-construction exemption, but close. The exemption runs from the certificate of occupancy, which can come later than the Assessor’s date. If it did here, the building could be exempt (13-78(m)); if not, that text’s rent limits would apply to its rented units." + NONE],
    "BH": ["Unknown: this may be subsidized housing", "This count treats the building as covered, because it is on neither the State’s nor HUD’s list of subsidized housing. A nonprofit runs it, and some of its homes may be under a program that limits the rent; the vetoed text would exempt those." + PROG + " To find out, ask the manager, and check whether your lease names a housing program."],
    "OL": ["May be exempt: exempt under the vetoed text if the owner lives there", "13-78(n), 1 to 4 units. The City does not tax this address as owner-occupied, but it mails the owner’s tax bill here. If the owner lives here at least 185 days a year, that text would exempt it; if not, it would be covered." + NONE],
    "OO": [IFLAW + "owner lives here, 1 to 4 units", "13-78(n). The City codes this parcel owner-occupied." + NONE],
    "SP": [MAYBE + "small landlord’s second building", "13-78(n). Owner holds no more than two parcels and lives in one (matched by name)." + NONE],
    "NC": [MAYBE + "new construction", "13-78(m). The Assessor dates the building 2022 or later. New buildings in a student overlay district would not be exempt; this page does not check for that." + NONE],
    "HUD": [IFLAW + "federally assisted housing", "13-78(j). HUD’s list has this building, or its owner’s property with the same number of homes." + PROG],
    "HU": ["Unknown: this may be federally assisted housing", "Its owner is on HUD’s list of assisted housing, at a different address, and the records do not settle whether this building is part of it. If it is, the vetoed text would exempt it; if not, it would be covered." + PROG + " To find out, ask the owner or manager whether this building has a HUD contract, and check whether your lease names a housing program."],
    "8L": [IFLAW + "deed-restricted affordable (8 Law)", "13-78(i). Taxed under the state’s affordable-housing rule." + PROG],
    "PH": [IFLAW + "public housing", "13-78(j). The Providence Housing Authority owns it." + PROG],
    "AL": [MAYBE + "assisted living", "13-78(a) exempts homes in care institutions, and this count reads assisted living as one." + NONE],
    "UN": ["Unknown: the records do not settle it", "The City does not tax this parcel as residential, and its records do not say enough about the homes here to apply the vetoed text." + NONE],
    "Z": ["Not screened", "The Assessor’s record shows no homes on this parcel, so this count has nothing here to apply the vetoed text to. If an apartment here is rented, that text would cover it unless one of its exemptions applies." + NONE],
    "X": ["Not counted here", "The City taxes this parcel as commercial, exempt or vacant, and its records show no rental homes here that this count could sort. If an apartment here is rented, that text would cover it unless one of its exemptions applies." + NONE],
}


def build(src_roll):
    cov = {r["TAX_MAP"]: r for r in csv.DictReader(open(RC / "whole_count.csv", newline=""))}
    rows, seen = [], set()
    for r in csv.DictReader(open(src_roll, newline="", encoding="utf-8-sig", errors="replace")):
        a = (r.get("FORMATED_ADDRESS") or "").strip()
        tm, levy = r["TAX_MAP"], r.get("LEVY_CODE_1", "")
        if not a or (a, tm) in seen: continue
        seen.add((a, tm)); c = cov[tm]; k = c["CLASS"]
        res = (levy[:2] in ("OO", "NO", "C6") or levy == "C11") and c["SHORT_DESC"] != "Residential Vacant Land"
        code = ("8L" if levy == "8LAW" else "Z" if res else "X") if k == "no homes on record" else CODES[k]          # a class this page does not know stops the build
        if code == "C" and c["YearBuilt"] in ("2019", "2020", "2021"): code = "CN"          # 13-78(m) runs from the certificate of occupancy
        if tm == "024-0607-0000": code = "BH"          # 1 Chestnut St.
        show = code not in ("X", "8L", "Z")
        rows.append([a, tm, code, c["HOMES"] if show else "", c["YearBuilt"] if show else "", levy, c["SHORT_DESC"] if show or res else ""])
    rows.sort()
    return rows


BODY = """<main>{notice}<div class="dateline">{dateline}</div>
<h1>Would My Building Be Covered?</h1>
<p class="deck">Type a Providence street address. The answer applies the text the mayor vetoed to the City&#8217;s own records for that parcel. It is the same count behind the finding that the ordinance would cover about half of the city&#8217;s rental homes. Where the records cannot say whether the owner lives in the building, neither does the answer.</p>
{correction}
<form class="lk" onsubmit="return false"><input id="q" type="search" autocomplete="off" placeholder="e.g. 120 Broad St" aria-label="Street address"></form>
<div id="out" aria-live="polite"><p class="cite">Loading the City&#8217;s records&#8230;</p></div>
<h2>What the answer rests on</h2>
<ul>
<li>The 2025 property tax roll (City open data, dataset 6ub4-iebe) for the address and the City&#8217;s owner-occupancy code; the Assessor&#8217;s parcel database for unit count and year built; HUD&#8217;s Multifamily database for federally assisted housing.</li>
<li>Buildings with federal or state rent subsidies are only partly identified here. If your rent is set by a housing program, treat this answer as unknown.</li>
<li>A building of 1 to 4 units would be exempt when the owner lives there (13-78(n)). The City&#8217;s records show which tax rate it bills and where it mails the bill, not who lives there. Taxed as owner-occupied, the answer is would be exempt. Not taxed that way, but with the owner&#8217;s bill mailed to the building, it is may be exempt.</li>
<li>Also exempt would be a small landlord&#8217;s second building of 1 to 4 units, matched on owner name, so that test is approximate.</li>
<li>These answers use the City&#8217;s 2025 tax roll. Owners and occupancy change: on the 2026 roll about 1,900 of these parcels switched between owner-occupied and not.</li>
<li>New construction: buildings the Assessor dates 2022 or later may be exempt (13-78(m)), assuming a 2027 effective date. Year built is the database&#8217;s weakest field.</li>
<li>Apartments in commercial and mixed-use buildings are sorted from thinner records: buildings of five or more homes one by one, smaller ones by the Assessor&#8217;s unit count and building type.</li>
<li>Not screened: state-subsidized buildings other than 8 Law, and parcels with no homes on the Assessor&#8217;s record. Some addresses hold more than one parcel, each with its own answer.</li>
</ul>
<p class="cite">This is an estimate for a first look, not a legal determination; the ordinance&#8217;s text and the City decide. <a href="../">The full count</a> &#183; <a href="lookup.json">the data behind this page (JSON)</a>.</p>
{foot}</main>
<style>
.lk input{{width:100%;font:inherit;font-size:1.1rem;padding:.6rem .7rem;border:1px solid currentColor;border-radius:4px;background:transparent;color:inherit;box-sizing:border-box}}
.hit{{border-top:1px solid rgba(127,127,127,.35);padding:.7rem 0}}
.hit b.v{{display:inline-block;margin:.15rem 0 .25rem;font-size:1.05rem}}
.hit .why{{font-size:.92rem;opacity:.85}}
</style>
<script>
(function(){{
var V={{}};
function norm(a){{a=(a||"").toUpperCase().replace(/[^0-9A-Z ]/g," ");
 a=a.replace(/\\bSTREET\\b/g,"ST").replace(/\\bAVENUE\\b/g,"AVE").replace(/\\bROAD\\b/g,"RD").replace(/\\bPLACE\\b/g,"PL").replace(/\\bBOULEVARD\\b/g,"BLVD").replace(/\\bDRIVE\\b/g,"DR").replace(/\\bCOURT\\b/g,"CT").replace(/\\bLANE\\b/g,"LN").replace(/\\bTERRACE\\b/g,"TER").replace(/\\bSQUARE\\b/g,"SQ").replace(/\\bPARKWAY\\b/g,"PKWY");
 return a.replace(/\\s+/g," ").trim();}}
var D=null,N=null,q=document.getElementById("q"),out=document.getElementById("out");
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]}})}}
function show(){{
 if(!D)return; var n=norm(q.value);
 if(n.length<3){{out.innerHTML='<p class="cite">Start with the house number.</p>';return;}}
 // the roll leaves the street type off some addresses ("100 Glasgow"): typed with one, they still match
 var s=n.replace(/ (ST|AVE|RD|PL|BLVD|DR|CT|LN|TER|SQ|PKWY|WAY|CIR)$/,"");
 var h=[];for(var i=0;i<D.length&&h.length<12;i++)if(N[i].indexOf(n)===0||(s!==n&&(N[i]===s||N[i].indexOf(s+" UNIT ")===0)))h.push(D[i]);
 if(!h.length){{out.innerHTML='<p>No match on the 2025 roll. Try the house number and street only, without the unit or apartment number.</p>';return;}}
 out.innerHTML=h.map(function(r){{var v=V[r[2]]||V.X;var f=[];
  if(r[6])f.push(esc(r[6]));if(r[3])f.push(esc(r[3])+" unit"+(r[3]=="1"?"":"s")+" on the Assessor&#8217;s record");
  if(r[4]&&r[4]!="0")f.push("built "+esc(r[4]));if(r[5])f.push("levy code "+esc(r[5]));
  return '<div class="hit"><div>'+esc(r[0])+' <span class="cite">plat-lot '+esc(r[1])+'</span></div><b class="v">'+esc(v[0])+'</b><div class="why">'+esc(v[1])+(f.length?' '+f.join(" &#183; ")+'.':'')+'</div></div>';}}).join("")+(h.length==12?'<p class="cite">More matches; add the house number.</p>':'');
}}
fetch("lookup.json").then(function(r){{return r.json()}}).then(function(j){{V=j.answers;var d=j.rows;D=d;N=d.map(function(r){{return norm(r[0])}});
 out.innerHTML='<p class="cite">'+d.length.toLocaleString()+' Providence addresses loaded.</p>';q.focus({{preventScroll:true}});if(q.value)show();}})
 .catch(function(){{out.innerHTML='<p>The records didn&#8217;t load. Reload the page.</p>'}});
q.addEventListener("input",show);
}})();
</script>"""


NOTICES = [
    "This page did not answer for apartments in buildings the City taxes as commercial property or under tax agreements, or for about 1,100 condominiums whose unit number has a letter in it, and the mistake was this site’s. It now does, wherever the records allow. "
    "It also said the ordinance would reach 46 to 65 percent of the city’s rental homes, most likely 50 to 60. The corrected figure is about half: 44 to 59 percent.",
    'This page answered would be covered for 5,033 small buildings where it could not know, and the mistake was this site’s. The vetoed text exempts a building of one to four homes when the owner lives there. The City does not tax these as owner-occupied, but it mails the owner’s bill to the building. They now answer may be exempt. This page also did not say that the ordinance was vetoed on April 17, 2026, and is not in force. It now does, in every answer. It also called five federally assisted buildings covered: 100 Glasgow St., 10 Vicksburg St., 20 Bissell St., 24 Tecumseh St. and 36 Parkis Ave. The vetoed text would exempt them. It called 245 Washington Ave. exempt; that text would cover it. And it called 827 and 885 Admiral St., 8 Evans St. and 63 Burnett St. covered, where the records do not settle it; those now say unknown, as does 99 Stewart St. Where the only record is a matched owner name or the Assessor’s construction year, the answer now says may be exempt, not exempt.']


def render(page, SITE, DATELINE, src_roll):
    import corrections_fold, rent
    line, foot = corrections_fold.foot(NOTICES[0], [rent.CORR % NOTICES[0], rent.CORR.replace('Dec. 24', 'Dec. 23') % NOTICES[1]])
    rows = build(src_roll); n = len({r[1] for r in rows if r[2] == "OL"}); assert n == 5388, n          # whole_count.json
    out = SITE / "rent-stabilization" / "lookup"
    out.mkdir(parents=True, exist_ok=True)
    (out / "lookup.json").write_text(json.dumps({"notice": "The ordinance is not in force: passed in April 2026, vetoed April 17, override failed May 15. Every answer is what the vetoed text would do.",
        "columns": ["address", "plat-lot", "answer code", "units", "year built", "levy code", "building type"], "answers": ANSWERS, "rows": rows}, separators=(",", ":"), ensure_ascii=False))
    (out / "index.html").write_text(page("Would my building be covered? Rent stabilization lookup — Providence, on the record",
        "Type a Providence address: would the vetoed rent stabilization ordinance have reached it? It is not in force. From the City's own records.",
        "../../", BODY.format(dateline=DATELINE, notice=rent.NOTICE, correction=line.replace("all two corrections", "both corrections"), foot=foot), "rent-stabilization/lookup/"))
    return len(rows)
