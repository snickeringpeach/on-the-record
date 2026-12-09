#!/usr/bin/env python3
"""The generalized 311: the page for /311/general/ (Dec 9 2026, Claude for Liam, on his Dec 9 definition: "you add general
form info which is interpreted at levels from explicit to abstract and matched to municipal teams and raising question of
whether there are issues unattended").

A resident in Providence or Boston writes what's wrong. The page reads it at four levels (what they asked for, the city's
request type, the service area, the underlying public problem), names the team that owns each level and whether it is
routed, owned in pieces, named but not routed, or owned by nobody, says when the words read as a different problem than
the type, and opens the city's own form with the type chosen. It submits nothing. Below, the 'unattended' panel.

Built in ../../../pvd311/general (interpret.js, build_data.py, unattended.py, eval_holdout.mjs; RESULT.md). Every number on
the page is read from 311-general.json, which build_data.py writes. Aggregates only; no resident's text is published.

HELD. Lives in drafts/. Release only on Liam's yes.
  python3 drafts/311-general/general311.py preview  -> out/ and out/311-general-preview.html (one file, for a phone)
"""
import json, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = HERE / "311-general.json"
MATCHER = HERE / "matcher.js"
INTERP = HERE / "interpret.js"
RELEASE = False

STYLE = """<style>
.g3 fieldset{border:0;padding:0;margin:18px 0 0}
.g3 legend,.g3 label.f{display:block;font:600 15px/22px var(--sans);margin:0 0 6px;padding:0}
.g3 .opt{display:inline-flex;align-items:center;gap:8px;font:400 16px/24px var(--sans);margin:0 18px 6px 0;min-height:44px}
.g3 .opt input{width:20px;height:20px;margin:0}
.g3 .hint{font:400 13px/19px var(--sans);color:var(--muted);margin:6px 0 0}
.g3 textarea,.g3 input[type=text],.g3 select{width:100%;font:400 17px/25px var(--serif);padding:10px 12px;border:1px solid var(--ink);border-radius:2px;background:var(--raised);color:var(--ink)}
.g3 textarea{min-height:110px;resize:vertical}
.g3 .row{display:flex;gap:8px;align-items:stretch;flex-wrap:wrap}.g3 .row input{flex:1 1 220px}
.g3-btn{font:600 16px/22px var(--sans);padding:11px 16px;min-height:44px;border:1px solid var(--ink);border-radius:2px;background:var(--ink);color:var(--paper);cursor:pointer;text-decoration:none;display:inline-block}
.g3-btn.alt{background:var(--raised);color:var(--ink)}
.g3 :focus-visible{outline:3px solid var(--record);outline-offset:2px}
.g3-btns{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 8px}
.g3-levels{list-style:none;padding:0;margin:12px 0 0;counter-reset:lv}
.g3-levels>li{border:1px solid var(--rule);background:var(--raised);padding:12px 14px;margin:0 0 10px}
.g3-levels h3{font:600 13px/18px var(--sans);text-transform:uppercase;letter-spacing:.04em;margin:0 0 4px;color:var(--muted)}
.g3-levels .what{font:600 17px/24px var(--serif);margin:0}
.g3-levels .who{font:400 15px/22px var(--sans);margin:6px 0 0}
.g3-levels .basis{font:400 13px/19px var(--sans);color:var(--muted);margin:6px 0 0}
.g3-st{display:inline-block;font:700 12px/16px var(--sans);text-transform:uppercase;letter-spacing:.04em;padding:2px 6px;border:1.5px solid currentColor;border-radius:2px;margin-right:6px}
.g3-st.routed,.g3-st.outside{color:var(--ink)}.g3-st.pieces,.g3-st.named,.g3-st.nobody{color:var(--record)}
.g3-flag{border-left:4px solid var(--record);padding:8px 12px;margin:12px 0;font:400 15px/22px var(--sans);background:var(--raised)}
.g3-flag b{font-weight:700}
.g3-cands{margin:8px 0 0}.g3-cands .opt{display:flex;margin:0 0 4px}
.g3-un{padding-left:20px}.g3-un li{margin:0 0 12px}
.cmark{background:#fff1b8}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (max-width:420px){.g3-btn{width:100%;text-align:center}}
</style>"""

SCRIPT = r"""<script>
(function(){
 "use strict";
 var D=null,G=null,city="providence",chosen=null,lastText="";
 var $=function(id){return document.getElementById(id)};
 var ST={routed:"Routed",pieces:"Owned in pieces",named:"Named, not routed",nobody:"Nobody",outside:"Routed outside City government"};
 var CITY={providence:"Providence",boston:"Boston"};
 function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
 function pc(x){return Math.round(100*x)+"%"}
 function badge(s){var b=el("span","g3-st "+s,ST[s]||s);return b}
 function persistAns(){var r=document.querySelector('input[name="g3-persist"]:checked');return r?r.value:""}
 function level(h,what,status,who,basis){
  var li=el("li");li.appendChild(el("h3",null,h));li.appendChild(el("p","what",what));
  var p=el("p","who");if(status){p.appendChild(badge(status));p.appendChild(el("span","sr",". "))}p.appendChild(document.createTextNode(who));li.appendChild(p);
  if(basis)li.appendChild(el("p","basis","Basis: "+basis));return li}
 function teamLine(owner,share,status,kind){
  if(status==="nobody")return "Most of these reports carry no department"+(share?" ("+pc(share)+")":"")+".";
  if(!owner)return "No reports of this type in the twelve months counted.";
  return owner+" ("+pc(share)+" of these reports"+(kind?", "+kind:"")+")."}
 function render(){
  var text=$("g3-what").value.trim(),out=$("g3-out"),C=D.cities[city];
  out.innerHTML="";
  if(text.split(/\s+/).length<2){out.appendChild(el("p","hint","Write a sentence above and press Read it."));$("g3-status").textContent="";return null}
  if(text!==lastText){chosen=null;lastText=text}
  var x=General311.interpret(G,city,text,{type:chosen,persistAnswer:persistAns()==="yes"});
  chosen=x.type.name;
  out.appendChild(el("h2",null,"How 311 would read it")).id="g3-read";$("g3-read").tabIndex=-1;
  var ol=el("ol","g3-levels");
  ol.appendChild(level("1 · What you asked for","“"+x.explicit.said+"”",x.explicit.status,
    "Taken by: "+teamLine(x.explicit.owner,x.explicit.share,x.explicit.status,city==="boston"?"its largest work queue":"its department"),null));
  ol.appendChild(level("2 · "+CITY[city]+"’s request type",x.category.name,x.category.status,
    "Main team: "+teamLine(x.category.owner,x.category.share,x.category.status),null));
  ol.appendChild(level("3 · Service area",x.domain.name.charAt(0).toUpperCase()+x.domain.name.slice(1),x.domain.status,
    "Main team: "+teamLine(x.domain.owner,x.domain.share,x.domain.status),null));
  var o=x.abstract.owner;
  ol.appendChild(level("4 · The underlying public problem",x.abstract.name,o.status,"Owner of the whole problem: "+o.team+".",o.basis));
  out.appendChild(ol);
  if(x.differs){
   var f=el("div","g3-flag");f.setAttribute("role","note");
   f.appendChild(el("b",null,"Your words read as a different problem than the type. "));
   f.appendChild(document.createTextNode("The type files it under “"+x.typeAbstract.name+"”; what you describe ("+x.reading.why+") is “"+x.abstract.name+".” "+
     "Filed this way, it goes to "+(x.category.owner||"no department")+", not to the owner of the problem underneath ("+o.team+", "+(ST[o.status]||o.status).toLowerCase()+")."));
   out.insertBefore(f,ol.nextSibling);
  }
  var pa=persistAns();
  if(pa==="yes"||x.persist.inText){
   var u=D.unattended.bos_text,p=el("div","g3-flag");p.setAttribute("role","note");
   p.appendChild(el("b",null,pa==="yes"?"You said it has lasted or was reported before. ":"Your words say this has lasted or was reported before. "));
   p.appendChild(document.createTextNode("Neither city’s 311 records keep track of that: no field holds it. Of "+u.texts.toLocaleString("en-US")+" Boston reports read for this page, "+u.persist.toLocaleString("en-US")+" ("+pc(u.persist_share)+") say the same. Say it in what you file."));
   out.appendChild(p);
  }
  // other close types
  if(x.candidates.length>1){
   var fs=el("fieldset","g3-cands");fs.appendChild(el("legend",null,"Not the right type? The closest of "+CITY[city]+"’s types:"));
   x.candidates.forEach(function(t){var l=el("label","opt"),r=el("input");r.type="radio";r.name="g3-type";r.value=t.name;r.checked=(t.name===x.type.name);
    r.addEventListener("change",function(){chosen=t.name;render()});l.appendChild(r);l.appendChild(document.createTextNode(t.name));fs.appendChild(l)});
   out.appendChild(fs);
  }
  // hand-off
  out.appendChild(el("h2",null,"File it with the City"));
  var t=x.type,a=el("a","g3-btn"),pf=el("p");
  if(t.form){a.href=C.form_url.replace("{id}",t.form).replace("{name}",encodeURIComponent(t.name));a.textContent="Open "+CITY[city]+"’s form with “"+t.name+"” chosen"}
  else{a.href=city==="boston"?C.form_home:C.form_url.split("?")[0];a.textContent="Open "+CITY[city]+"’s 311 form";pf.textContent="Pick “"+t.name+"” there, or the closest type it lists."}
  a.rel="nofollow";var bx=el("div","g3-btns");bx.appendChild(a);
  var cp=el("button","g3-btn alt","Copy what you wrote");cp.type="button";
  cp.addEventListener("click",function(){var s=text+(($("g3-where").value.trim())?"\n\nWhere: "+$("g3-where").value.trim():"")+(pa==="yes"?"\n\nThis has lasted more than a week or was reported before.":"");
   function ok(){cp.textContent="Copied";$("g3-status").textContent="Copied.";setTimeout(function(){cp.textContent="Copy what you wrote"},1600)}
   if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(s).then(ok,function(){});});
  bx.appendChild(cp);out.appendChild(bx);if(pf.textContent)out.appendChild(pf);
  out.appendChild(el("p","hint","The City’s form opens in its own site. What you wrote here doesn’t carry over: copy it, then paste it into the form. This page sends nothing anywhere."));
  $("g3-status").textContent="Read. Underlying problem: "+x.abstract.name+". Owner: "+(ST[o.status]||o.status)+"."+(x.differs?" Your words read as a different problem than the type.":"");
  return x;
 }
 function setCity(c){city=c;chosen=null;lastText="";var r=document.querySelector('input[name="g3-city"][value="'+c+'"]');if(r)r.checked=true}
 function start(data){
  D=data;G=General311.build(D);
  Array.prototype.forEach.call(document.querySelectorAll('input[name="g3-city"]'),function(r){r.addEventListener("change",function(){setCity(r.value);if($("g3-what").value.trim())render()})});
  Array.prototype.forEach.call(document.querySelectorAll('input[name="g3-persist"]'),function(r){r.addEventListener("change",function(){if($("g3-what").value.trim())render()})});
  $("g3-go").addEventListener("click",function(){if(render()){var h=$("g3-read");if(h)h.focus()}});
  $("g3-loc").addEventListener("click",function(){
   var b=$("g3-loc");if(!navigator.geolocation){b.textContent="Not available";return}
   b.textContent="Finding you...";
   navigator.geolocation.getCurrentPosition(function(p){
    var la=p.coords.latitude,lo=p.coords.longitude,s=la.toFixed(5)+", "+lo.toFixed(5);
    $("g3-where").value="Near "+s+" (map: https://www.openstreetmap.org/?mlat="+la.toFixed(5)+"&mlon="+lo.toFixed(5)+"#map=19/"+la.toFixed(5)+"/"+lo.toFixed(5)+")";
    b.textContent="Use where I am";
    if(la>41.77&&la<41.87&&lo>-71.48&&lo<-71.37){setCity("providence");$("g3-locnote").textContent="That’s in Providence."}
    else if(la>42.22&&la<42.40&&lo>-71.20&&lo<-70.98){setCity("boston");$("g3-locnote").textContent="That’s in Boston."}
    else $("g3-locnote").textContent="That location looks like it’s outside Providence and Boston. This page covers those two cities.";
   },function(){b.textContent="Use where I am";$("g3-locnote").textContent="Couldn’t get your location. Type the address or the nearest corner."},{enableHighAccuracy:true,timeout:15000});
  });
  $("g3-form").hidden=false;
 }
 if(window.G311_DATA)start(window.G311_DATA);
 else fetch("data/311-general.json").then(function(r){return r.json()}).then(start);
})();
</script>"""


def render(page, e, SITE, DATELINE, preview=False):
    if not (RELEASE or preview):
        raise SystemExit("general311: HELD. RELEASE is False until Liam says ship it.")
    d = json.load(open(DATA, encoding="utf-8"))
    U, T, A, V1 = d["unattended"], d["eval"]["test"], d["eval"]["all"], d["eval"].get("v1_test")
    N = lambda x: f"{x:,}"
    C = (lambda s: f'<span class="cmark">{s}</span>') if preview else (lambda s: s)
    ps, pa, ph, bs, bq, bt = U["pvd_sidewalks"], U["pvd_accessibility"], U["pvd_public_health"], U["bos_sidewalks"], U["bos_noise"], U["bos_text"]
    b = [STYLE, '<main class="g3"><div class="dateline">PROVIDENCE · DEC. 9, 2026</div>',
         f'<h1>{C("Tell 311 What&#8217;s Wrong, and See Who Owns It")}</h1>',
         '<p class="deck">' + C('Write what&#8217;s wrong in your own words. This page reads it four ways, from what you asked for to the public problem underneath, '
         'names the City team that owns each, and says when no team owns the whole thing. Then it opens the City&#8217;s own form for you to file.') + '</p>',
         '<p class="byline">By Liam Freaney · built on Providence&#8217;s PVD311 case export (APRA 26-2498) and form, and Boston&#8217;s 311 open data and Open311 feed</p>',
         '<p class="g3-emerg"><strong>For an emergency, call 911.</strong></p>',
         '<noscript><p>This page needs JavaScript. You can still file with <a href="https://311.providenceri.gov/guest-support/request/">Providence&#8217;s 311</a> '
         'or <a href="https://311.boston.gov/">Boston&#8217;s 311</a>, or call 3-1-1.</p></noscript>',
         '<form id="g3-form" hidden onsubmit="return false">',
         '<fieldset><legend>Which city?</legend>'
         '<label class="opt"><input type="radio" name="g3-city" value="providence" checked> Providence</label>'
         '<label class="opt"><input type="radio" name="g3-city" value="boston"> Boston</label></fieldset>',
         '<label class="f" for="g3-what">What&#8217;s wrong?</label>',
         '<textarea id="g3-what" maxlength="2000" aria-describedby="g3-what-hint" placeholder="Example: cars park in the bike lane on Broad Street every morning and we have to ride into traffic."></textarea>',
         '<p class="hint" id="g3-what-hint">The reading works in English. Nothing you type leaves this page.</p>',
         '<label class="f" for="g3-where">Where?</label>',
         '<div class="row"><input type="text" id="g3-where" maxlength="300" placeholder="Street address or the nearest corner" autocomplete="street-address">'
         '<button type="button" class="g3-btn alt" id="g3-loc">Use where I am</button></div>',
         '<p class="hint" id="g3-locnote" aria-live="polite"></p>',
         '<fieldset><legend>Have you reported this before, or has it lasted more than a week? <span class="hint">(optional)</span></legend>'
         '<label class="opt"><input type="radio" name="g3-persist" value="yes"> Yes</label>'
         '<label class="opt"><input type="radio" name="g3-persist" value="no"> No</label></fieldset>',
         '<div class="g3-btns"><button type="button" class="g3-btn" id="g3-go">Read it</button></div>',
         '<p class="hint" id="g3-status" role="status" aria-live="polite"></p>',
         '</form>',
         '<section id="g3-out" aria-label="How 311 would read it"></section>']

    b.append(f'<h2 id="unattended">{C("What no one is assigned to")}</h2>')
    b.append('<p>' + C('From both cities&#8217; 311 records, Nov. 2025 to Oct. 2026. Most problems have an owner. These don&#8217;t, or 311 never sends them to the one they have.') + '</p><ul class="g3-un">')
    b.append(f'<li><b>Sidewalks in Providence: owned in pieces, nobody owns the whole.</b> {N(ps["reports"])} reports ({ps["share_of_all"]:.1%} of all {N(ps["all_reports"])}) '
             f'in {ps["types"]} request types went to {ps["teams"]} different teams; {N(ps["no_department"])} carry no department. '
             'Shoveling goes to DPW Environmental, broken panels to DPW Highway, panels lifted by trees to Forestry. No City unit is charged with the sidewalk as a whole.</li>')
    b.append(f'<li><b>Accessibility in Providence: routed to nobody.</b> {N(pa["reports"])} reports came in under the City&#8217;s own accessibility types; '
             f'{N(pa["no_department"])} of them ({pa["no_department_share"]:.0%}) were routed to no department. The City&#8217;s ADA coordinator sits in the Solicitor&#8217;s Office and handles grievances, not sidewalks.</li>')
    b.append(f'<li><b>Sidewalks in Boston: named, not routed.</b> Boston has an Office of Accessibility Compliance charged with the sidewalk, curb ramps and signals as a whole. '
             f'311 sent none of the {N(bs["reports"])} sidewalk reports to it ({bs["share_of_all"]:.1%} of all {N(bs["all_reports"])}); '
             f'{N(bs["top_team"][1])} ({bs["top_team_share"]:.0%}) went to Public Works crews. The office appears on no case in the record.</li>')
    b.append(f'<li><b>Public health in Providence: named, not routed.</b> The City funds a Healthy Communities Office. 311 routes nothing to it; '
             f'{N(ph["no_department"])} of {N(ph["reports"])} public-health reports went to no department.</li>')
    b.append(f'<li><b>Noise in Boston: no owner in 311.</b> {N(bq["reports"])} reports came in under noise types, {N(bq["teams"][0][1])} of them left at the 311 desk. '
             f'Of the {N(bt["texts"])} Boston reports read for this page, {bt["noise_texts"]} described noise; {bt["noise_not_noise_type"]} of them were filed under a type that isn&#8217;t about noise, {bt["noise_as_other"]} as &#8220;Other.&#8221;</li>')
    b.append(f'<li><b>What residents say that no record keeps.</b> Of the {N(bt["texts"])} Boston reports read, {N(bt["differs"])} ({bt["differs_share"]:.1%}) describe a different public problem '
             f'than the type they were filed under. {bt["bike_lane_as_parking"]} of {bt["bike_lane"]} reports about a blocked bike lane were filed as Illegal Parking. '
             f'{N(bt["persist"])} ({bt["persist_share"]:.1%}) say the problem has lasted weeks or was reported before; neither city&#8217;s records have a field for that.</li></ul>')
    b.append('<p class="cite">Sources: Providence&#8217;s PVD311 case export (APRA 26-2498), its FY2026 budget ordinance and providenceri.gov; Boston&#8217;s 311 case records (open data portal), '
             'its Open311 feed and boston.gov/departments/accessibility-compliance (read Dec. 9, 2026). The Healthy Communities Office&#8217;s department is not yet confirmed.</p>')

    b.append(f'<h2>{C("How well the reading works")}</h2>')
    b.append(f'<p>Tested on {N(T["n"])} reports residents wrote to Boston&#8217;s 311, held back while the reading was tuned. '
             f'The page put the type the resident filed under first for {T["filed_type_first"][1]:.0f}%, and among its three closest for {T["filed_type_in_three"][1]:.0f}%. '
             f'It read the underlying problem the same way a reader did for {T["abstract"][1]:.0f}%. '
             f'For comparison, the type the resident chose points to the same problem as the reader {T["abstract_of_filed_type"][1]:.0f}% of the time; this page doesn&#8217;t know that type. '
             f'When the page says your words read as a different problem than the type, the reader agreed {T["page_flag"]["right"]} times in {T["page_flag"]["shown"]}.</p>')
    b.append('<p>' + C('Residents there had picked a type before writing, so their words often leave out what the type already said; here your sentence is all there is. '
             'The reader is one person, not a panel. Providence publishes no resident&#8217;s words, so the reading has not been tested on Providence reports.') + '</p>')

    b.append(f'<h2>{C("What this page does and doesn&#8217;t do")}</h2><ul class="open">'
             '<li>It doesn&#8217;t file anything. The button opens the City&#8217;s own form; the link carries only the request type.</li>'
             '<li>Nothing you type leaves this page. The site counts visits to its pages; it doesn&#8217;t read or keep what you type.</li>'
             '<li>No AI model is involved. The reading compares your words with the cities&#8217; own names and descriptions of their request types, '
             'then checks them against a short list of problems the type often hides (a blocked bike lane filed as parking, rats at a business filed as a home infestation, noise filed as &#8220;Other&#8221;).</li>'
             f'<li>Boston&#8217;s form opens with the type chosen for {sum(1 for t in d["cities"]["boston"]["types"] if t["form"])} of its {len(d["cities"]["boston"]["types"])} types, '
             'the ones whose link was checked on Dec. 9, 2026. For the rest the page opens Boston&#8217;s form and tells you which type to pick.</li></ul>')
    b.append('<h2>Method</h2><p>' + C('Each request type sits on a ladder of four levels. The team at the first three levels is the department or work queue that took most of '
             'that type&#8217;s reports from Nov. 1, 2025, to Oct. 31, 2026. At the fourth, the owner is a unit whose name in the city&#8217;s own routing or budget names the problem; '
             '&#8220;owned in pieces&#8221; means each piece goes to a crew but no unit holds the whole; &#8220;named, not routed&#8221; means such a unit exists and 311 sends it nothing.') +
             ' Providence&#8217;s request types and descriptions are the City&#8217;s, from its PVD311 form. Boston&#8217;s are the names on its Open311 feed. Counts only: no addresses, case numbers or resident text are published here.</p>')
    b.append('<h2>Data</h2><p><a href="data/311-general.json">311-general.json</a>: every count on this page. '
             '<a href="interpret.js">interpret.js</a> and <a href="matcher.js">matcher.js</a>: the reading, in full.</p></main>')
    b.append("<!--G311_DATA-->" + SCRIPT)

    out = SITE / "311" / "general"; (out / "data").mkdir(parents=True, exist_ok=True)
    shutil.copy(DATA, out / "data" / "311-general.json")
    shutil.copy(MATCHER, out / "matcher.js"); shutil.copy(INTERP, out / "interpret.js")
    head_extra = '<script src="matcher.js"></script><script src="interpret.js"></script>'
    html_ = page("Tell 311 what’s wrong, and see who owns it — Providence, on the record",
                 "Write what's wrong in Providence or Boston: see it read from your ask to the public problem underneath, which team owns each level, and what no one owns.",
                 "../../", "".join(b), "311/general/")
    assert html_.count("</head>") == 1
    html_ = html_.replace("</head>", head_extra + "</head>", 1)
    (out / "index.html").write_text(html_)
    return dict(providence_types=len(d["cities"]["providence"]["types"]), boston_types=len(d["cities"]["boston"]["types"]))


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
    h = (out / "311/general/index.html").read_text()
    link = '<link rel="stylesheet" href="../../style.css">'
    tags = '<script src="matcher.js"></script><script src="interpret.js"></script>'
    assert h.count(link) == 1 and h.count(tags) == 1 and h.count("<!--G311_DATA-->") == 1 and h.count("<body>") == 1
    one = (h.replace(link, "<style>" + ns["CSS"] + "</style>")
            .replace(tags, "<script>" + MATCHER.read_text() + "</script><script>" + INTERP.read_text() + "</script>")
            .replace("<!--G311_DATA-->", "<script>window.G311_DATA=" + DATA.read_text() + ";</script>")
            .replace("<body>", '<body><div style="background:#b3261e;color:#fff;font:700 13px/18px system-ui,sans-serif;padding:8px 16px;text-align:center">'
                               'PREVIEW · not published · highlighted lines are Claude&#8217;s wording or framing</div>'))
    (out / "311-general-preview.html").write_text(one)
    return z


if __name__ == "__main__":
    if (sys.argv[1:] or [""])[0] == "preview":
        print("preview", preview(), "->", HERE / "out")
    else:
        print(__doc__)
