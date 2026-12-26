#!/usr/bin/env python3
"""Write to Providence's 311 in a sentence: the page for /311/desk/ (Dec 8 2026, Claude for Liam, on "continue building 311").

The app on top of the count (/311/vote/), per his Dec 3 plan (snapshot first, app on top). A resident writes the problem
in a sentence; the page shows which of the City's case types it matches (a word match against the City's own names and
descriptions: matcher.js, tested in ../../../pvd311/desk/RESULTS.md), which department handled reports of that type and
what became of them (the City's export, APRA 26-2498), takes an optional offer, and writes the email to PVD311 for the
resident to send. Nothing typed leaves the page except in that email. Aggregates only.

HELD. Lives in drafts/ (untracked; ./deploy ignores it).
  python3 drafts/311-desk/desk311.py preview  -> out/ (as the site would serve it) and out/311-desk-preview.html (one file)
Refresh the data from ../../../pvd311/desk (count_desk.py, matcher.js) before a release. Release only on Liam's yes.
"""
import json, pathlib, shutil, sys, html

HERE = pathlib.Path(__file__).resolve().parent
RELEASED = (HERE / "build.py").exists()
ROOT = HERE if RELEASED else HERE.parent.parent
DATA = (HERE / "data" / "311-desk.json") if RELEASED else (HERE / "311-desk.json")
MATCHER = (HERE / "data" / "311-desk-matcher.js") if RELEASED else (HERE / "matcher.js")
# the emergency check, generated in pvd311 (build311/emergency_js.py): copy desk-emergency-patch/patched/emergency.js here before a build
EMERGENCY = (HERE / "data" / "311-desk-emergency.js") if RELEASED else (HERE / "emergency.js")
# the second reading (x-desk-emerg-live, Dec 25 2026): written by hand, wrapped round the first, only adds. Scored in plan/cold65/desk-emerg
SENSE = (HERE / "data" / "311-desk-sense.js") if RELEASED else (HERE / "sense.js")
DESK_DAY = "Dec. 25, 2026"      # the day desk.json stops giving the outage number for gas (publish.sh sets it)
RELEASE = True 
TO = "pvd311@providenceri.gov"
E2 = "https://ecori.org/most-people-think-a-311-is-a-number-where-you-complain/"
HOME = "https://www.providenceri.gov/"

STYLE = """<style>
.dk .dk-alt{font:400 15px/22px var(--sans);margin:12px 0 0}
.dk-emerg{font:600 14px/20px var(--sans);color:var(--record);margin:0 0 20px}
.dk-top{position:sticky;top:0;z-index:5;background:var(--raised);border:2px solid var(--record);padding:6px 10px;margin:0 0 10px;font:600 14px/18px var(--sans);color:var(--ink)}.dk-top p{display:flex;align-items:center;gap:10px;margin:0}.dk-top p+p{margin-top:4px;font-weight:400}.dk-top a{flex:none;display:flex;align-items:center;justify-content:center;box-sizing:border-box;min-width:44px;min-height:44px;color:var(--record);font-weight:600;white-space:nowrap}
.dk textarea,.dk input,.dk select,.dk button,.dk a,.dk label,.dk-urgent,.dk-card{scroll-margin-top:var(--dk-top,140px)}
.dk-urgent{border:2px solid var(--record);background:var(--raised);padding:12px 14px;margin:14px 0 4px}
.dk-urgent p{font:600 16px/23px var(--sans);color:var(--ink);margin:0 0 8px}
.dk-urgent.hot p:first-child{color:var(--record)}
.dk-urgent .dk-now{font:700 21px/26px var(--sans);margin:0 0 10px}.dk-now span,.dk-911 span,.dk-urgent .alt span{display:block;font-weight:400;font-size:16px;line-height:21px}
.dk-urgent .dk-911{display:block;width:100%;background:var(--record);border-color:var(--record);color:#fff;font:700 20px/25px var(--sans);padding:12px 14px;margin:0 0 10px;text-align:center;text-decoration:none}
.dk-urgent.hot{margin:0 0 14px}.dk-top.hot{background:var(--record);color:#fff}.dk-top.hot a{color:#fff}
.dk-urgent .hint{font:400 13px/19px var(--sans);color:var(--muted);margin:6px 0 8px}
.dk-urgent .dk-btns{margin:8px 0}
.dk-urgent .dk-btn{white-space:normal;max-width:100%;box-sizing:border-box}
.dk label.f{display:block;font:600 15px/22px var(--sans);margin:18px 0 6px}
.dk .hint{font:400 13px/19px var(--sans);color:var(--muted);margin:6px 0 0}
.dk textarea,.dk input[type=text],.dk input[type=tel],.dk select{width:100%;font:400 17px/25px var(--serif);padding:10px 12px;border:1px solid var(--rule);border-radius:2px;background:var(--raised);color:var(--ink)}
.dk textarea{min-height:110px;resize:vertical}
.dk .row{display:flex;gap:8px;align-items:stretch}.dk .row input{flex:1}
.dk-btn{font:600 15px/20px var(--sans);padding:10px 14px;border:1px solid var(--ink);border-radius:2px;background:var(--ink);color:var(--paper);cursor:pointer;white-space:nowrap}
.dk-btn.alt{background:var(--raised);color:var(--harbor);border-color:var(--rule)}
.dk-btns{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 8px}
.dk-cards{margin:8px 0 0}
.dk-card{display:block;border:1px solid var(--rule);background:var(--raised);padding:12px 14px;margin:0 0 10px;cursor:pointer}
.dk-card.on{border-color:var(--ink);box-shadow:inset 3px 0 0 var(--ink)}
.dk-card input{margin:0 8px 0 0;vertical-align:-1px}
.dk-card b{font:600 16px/22px var(--sans)}
.dk-card .who,.dk-card .what{font:400 13px/19px var(--sans);color:var(--ink);margin:6px 0 0}
.dk-card .city{font:400 13px/19px var(--serif);color:var(--muted);margin:6px 0 0}
.dk-bar{display:flex;height:8px;margin:6px 0 0;max-width:320px}.dk-bar i{display:block;height:8px}
.dk-bar .r{background:var(--ink)}.dk-bar .c{background:var(--record)}.dk-bar .o{background:#a9a59c}
.dk-mail{background:var(--raised);border:1px solid var(--rule);padding:12px 14px;font:400 14px/21px var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;margin:8px 0 0}
.dk-note{font:500 13px/19px var(--sans);color:var(--record);margin:8px 0 0}
.dk details summary{font:600 14px/20px var(--sans)}
.cmark{background:#fff1b8}
.dq{border:2px solid var(--record);background:var(--raised);padding:16px 16px 6px;margin:0 0 26px}
.dq span[lang=es]{display:block;font-weight:400}.dq li span[lang=es],.dq p span[lang=es]{display:inline}
.dq h2{font:600 26px/31px var(--serif);margin:0 0 14px;padding:0;border:0}.dq h2 span{font-size:19px;line-height:25px;margin-top:4px}.dq h2:focus,.dq h3:focus{outline:none}
.dq h3{font:700 21px/27px var(--sans);color:var(--record);margin:0 0 8px}.dq h3 span{font-size:16px;line-height:22px}
.dq button,.dq .call{display:block;width:100%;box-sizing:border-box;font:700 20px/25px var(--sans);padding:12px 14px;margin:0 0 10px;border:2px solid var(--ink);border-radius:2px;background:var(--raised);color:var(--ink);cursor:pointer;text-align:center;text-decoration:none}
.dq button span,.dq .call span{font-size:15px;line-height:20px}.dq .call,.dq #dq-yes{background:var(--record);border-color:var(--record);color:#fff}.dq .call.b{background:var(--raised);color:var(--record);font-size:17px;line-height:22px}
#dq-ask{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}#dq-yes{grid-column:1/-1}
.dq-top{position:sticky;bottom:0;z-index:4;display:flex;gap:10px;background:var(--raised);padding:0 0 10px}.dq-top a{flex:1 1 0;min-width:0;box-sizing:border-box;font:700 17px/21px var(--sans);padding:4px 6px;border:2px solid var(--record);border-radius:2px;color:var(--record);text-align:center;text-decoration:none}.dq-top a:hover{color:var(--ink)}.dq-top span{display:block;font-size:14px;line-height:18px;font-weight:400}.dk p a{overflow-wrap:anywhere}
@media (max-width:479px){.dq h2{font-size:22px;line-height:26px;margin-bottom:12px}.dq h2 span{font-size:18px;line-height:23px}}
@media (min-width:480px){#dq-ask{grid-template-columns:repeat(3,1fr)}#dq-yes{grid-column:auto}}
.dq button:focus-visible,.dq a:focus-visible{outline:3px solid var(--harbor);outline-offset:2px}
.dq .two{display:flex;gap:10px}.dq p,.dq ul{font:400 16px/23px var(--sans);margin:0 0 10px}.dq ul{padding-left:20px}.dq [hidden]{display:none!important}.dq .dk-emerg{font:600 15px/22px var(--sans);margin:0 0 10px}
</style>"""

# Before any box (Dec 23 2026): the same question for everyone, before a word is read. pvd311's build311/page/first.py has the same words and numbers. The word check stays as the second net.
# 911 and 988 stand right under the question, above the answers (x-pvd311-first-screen, Dec 23 2026): on a short, narrow or zoomed screen no number was in view until an answer was pressed. Sticky to the bottom, so with very big text, when the question alone fills the screen, they are still on it.
# Without script the question, 911, 988 and the gas and power lines are all still here, and only the three answers are not.
# x-otr-desk-danger-cold (Dec 23 2026): the 911 / 988 line also stays where the live page has it, right above the box; an answer scrolls the question's box to the top, so the call buttons are on a short screen; a reload or a return starts at the question, not at a restored scroll with the form hidden.
E = lambda en, es: f'{en}<span lang="es">{es}</span>'
ASK = ('<section class="dq" id="dq" aria-labelledby="dq-q">'
    f'<h2 id="dq-q" tabindex="-1">{E("Is anyone hurt or in danger right now?", "¿Hay alguien herido o en peligro ahora mismo?")}</h2>'
    f'<div class="dq-top" id="dq-top"><a href="tel:911">{E("Call 911", "Llamar al 911")}</a><a href="tel:988">Call 988<span>Crisis</span></a></div>'
    f'<div id="dq-ask" hidden><button type="button" id="dq-yes">{E("Yes", "Sí")}</button><button type="button" id="dq-no">{E("No", "No")}</button><button type="button" id="dq-unsure">{E("Not sure", "No sé")}</button></div>'
    f'<div id="dq-calls"><h3 id="dq-now" tabindex="-1">{E("If so, or if you are not sure, call 911 now", "Si es así, o si no está seguro, llame al 911 ahora")}</h3>'
    f'<div id="dq-like" hidden><h3 id="dq-like-h" tabindex="-1">{E("If it is like one of these, call 911", "Si es algo así, llame al 911")}</h3><ul>'
    + "".join(f'<li><b>{a}</b> <span lang="es">/ {b}</span></li>' for a, b in (("A smell of gas", "Olor a gas"), ("An alarm sounding", "Una alarma que suena"), ("A wire down", "Un cable caído"), ("Someone who may hurt themselves", "Alguien que puede hacerse daño"), ("A child alone", "Un niño solo")))
    + '</ul></div>'
    '<p><b>Tell 911, not us. Nobody here can send help.</b> <span lang="es">Dígaselo al 911, no a nosotros. Aquí nadie puede enviar ayuda.</span></p>'
    f'<a class="call" href="tel:911">{E("Call 911", "Llamar al 911")}</a><div class="two"><a class="call b" href="tel:988">{E("Call 988", "Llamar al 988")}</a><a class="call b" href="sms:988">{E("Text 988", "Texto al 988")}</a></div>'
    '<p>988 is for a crisis, any hour. <span lang="es">El 988 es para una crisis, a toda hora: oprima el 2, o envíe AYUDA por texto.</span></p>'
    '<p>After 911, Rhode Island Energy <span lang="es">/ Después del 911</span>: gas, <a href="tel:+18006401595">1-800-640-1595</a>; a wire down <span lang="es">/ un cable caído</span>, <a href="tel:+18557431101">1-855-743-1101</a>.</p>'
    f'<button type="button" id="dq-safe" hidden>{E("Everyone is safe now", "Todos están a salvo")}</button><button type="button" id="dq-none" hidden>{E("No, nothing like these", "No, nada de eso")}</button></div>'
    '<p class="dk-emerg">For an emergency, call <a href="tel:911">911</a>. In crisis? <a href="tel:988">Call</a> or <a href="sms:988">text 988</a>.</p></section>')
# Each "Call 911" in it is a link at least 44 by 44 px, one in each language (x-desk-emerg-words, Dec 26 2026).
# After a No, or a Not sure, the word check is alone, and it misses things: so this stays on screen over the whole form, whatever is typed (x-pvd311-safety-join, Dec 23 2026). The 988 line stays right above the box.
TOP = ('<div class="dk-top" id="dk-top911" role="note"><p><a href="tel:911">Call 911</a> <span>if anyone is hurt or in danger, or if a wire is down or there is smoke or gas.</span></p>'
       '<p lang="es"><a href="tel:911">Llame al 911</a> <span>si hay alguien herido o en peligro, un cable caído, humo u olor a gas.</span></p></div>'
       '<p class="dk-emerg">In crisis? <a href="tel:988">Call</a> or <a href="sms:988">text 988</a>.</p>')
ASK_SCRIPT = r"""<script>
(function(){
 "use strict";
 var $=function(id){return document.getElementById(id)}, shut=document.createElement("style");
 shut.textContent="#dk-gated{display:none}";
 // state: "ask", "yes", "unsure", or null once it is answered. Nothing is remembered: every load asks again. After a yes only "Everyone is safe now" goes on.
 function set(s,focus){
  $("dq-q").hidden=$("dq-top").hidden=$("dq-ask").hidden=s!=="ask";if(s==="yes"||s==="unsure")$("dq-q").hidden=false;
  $("dq-calls").hidden=s!=="yes"&&s!=="unsure";$("dq-now").hidden=$("dq-safe").hidden=s!=="yes";$("dq-like").hidden=$("dq-none").hidden=s!=="unsure";
  if(s==="yes")$("dq-now").firstChild.nodeValue="Call 911 now",$("dq-now").lastChild.textContent="Llame al 911 ahora";
  if(s){if(!shut.parentNode)document.head.appendChild(shut)}else if(shut.parentNode)shut.parentNode.removeChild(shut);
  if(focus){var g=$("dk-what"),t=s==="ask"?$("dq-q"):s==="yes"?$("dq-now"):s==="unsure"?$("dq-like-h"):g&&g.offsetParent?$("dk-top"):$("dk-noform");if(t){t.focus({preventScroll:true});(s?$("dq"):t).scrollIntoView({block:s?"start":"center"})}}
 }
 // the line over the form is as tall as its words make it (54 px on a desk, 126 at 320 px, more with big text): what the keyboard moves to stops below it, not under it
 function room(){var b=$("dk-top911");if(b&&b.offsetHeight)document.documentElement.style.setProperty("--dk-top",(b.offsetHeight+12)+"px")}
 addEventListener("resize",room);addEventListener("DOMContentLoaded",function(){room();if(window.ResizeObserver&&$("dk-top911"))new ResizeObserver(room).observe($("dk-top911"))});
 set("ask");if(!location.hash&&"scrollRestoration" in history)history.scrollRestoration="manual";
 [["yes","yes"],["no",null],["unsure","unsure"],["safe",null],["none",null]].forEach(function(x){$("dq-"+x[0]).addEventListener("click",function(){var c=$("dq-calls");c.style.pointerEvents="none";setTimeout(function(){c.style.pointerEvents=""},600);set(x[1],true)})});
 addEventListener("DOMContentLoaded",function(){if(!location.hash&&document.activeElement===document.body)$("dq-q").focus({preventScroll:true})});
 addEventListener("pageshow",function(e){if(e.persisted)set("ask",true)});
})();
</script>"""

SCRIPT = r"""<script>
(function(){
 "use strict";
 var TO="__TO__", D=null, IDX=null, chosen=null, lastTop=["\u0000"], picked=false;
 var EM={level:"none",categories:[],why:[]}, EMKEY="none:", cleared=null, LANG=null, BOX="", timer=null, since=0;
 var URGENT={"Report a Smell of Gas":1,"Downed Wire or Leaning Utility Pole":1};   // never chosen for the person; picking one is checked
 // The City's descriptions of these two give (401) 919-0262, which this page could not confirm; the City's Highway and Sewer page gives the two below (providenceri.gov/public-works/highway-and-sewer, read Dec 26 2026).
 var SEWER={"Report Sewage Backup":1,"Report Street Flooding":1};
 var $=function(id){return document.getElementById(id)};
 var txt=$("dk-what"), where=$("dk-where"), offer=$("dk-offer"), nm=$("dk-name"), ph=$("dk-phone");
 var cards=$("dk-cards"), all=$("dk-all"), mail=$("dk-mail"), note=$("dk-wherenote"), longnote=$("dk-long");
 function f(n){return Number(n).toLocaleString("en-US")}
 function pc(a,b){return b?Math.round(100*a/b)+"%":"0%"}
 function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
 function byName(n){for(var i=0;i<D.types.length;i++)if(D.types[i].name===n)return D.types[i];return null}
 function bar(t){var b=el("span","dk-bar"),n=t.cases||1;[["r",t.resolved],["c",t.cm],["o",t.open]].forEach(function(p){var i=el("i",p[0]);i.style.width=(100*p[1]/n)+"%";b.appendChild(i)});return b}
 function sewer(){
  var n=el("div","dk-note"),tel=function(s){var a=el("a",null,s);a.href="tel:+1"+s.replace(/-/g,"");a.style.whiteSpace="nowrap";n.appendChild(a)},say=function(s){n.appendChild(document.createTextNode(s))};
  say("The City\u2019s public works page gives other numbers for a sewer emergency: ");tel("401-680-7547");say(" weekdays, ");tel("401-272-3121");say(" nights and weekends. This page could not confirm 401-919-0262.");
  return n;
 }
 function card(t,label){
  var c=el("label","dk-card"+(chosen===t.name?" on":"")),r=el("input");r.type="radio";r.name="dk-type";r.value=t.name;r.checked=chosen===t.name;
  r.addEventListener("change",function(){chosen=t.name;picked=true;recheck();mark();mailbox()});
  c.appendChild(r);c.appendChild(el("b",null,label||t.name));
  if(t.cases){
   var who;
   if(!t.depts.length)who="No department on the record for these reports.";
   else if(t.depts[0][1]>=t.cases/2)who="Usually handled by "+t.depts[0][0]+" ("+f(t.depts[0][1])+" of "+f(t.cases)+" reports)"+(t.depts[1]?"; also "+t.depts[1][0]+" ("+f(t.depts[1][1])+")":"")+".";
   else who="Handled by "+t.depts.slice(0,2).map(function(d){return d[0]+" ("+f(d[1])+")"}).join(" and ")+(t.no_dept?"; no department on the record for "+f(t.no_dept)+" of the "+f(t.cases):"")+".";
   c.appendChild(el("div","who",who));
   c.appendChild(el("div","what","Since March 2025: "+f(t.cases)+" reports. "+pc(t.resolved,t.cases)+" marked Resolved, "+pc(t.cm,t.cases)+" cancelled or merged, "+pc(t.open,t.cases)+" not closed."));
   c.appendChild(bar(t));
  } else c.appendChild(el("div","what","No reports of this type in the City's record since March 2025."));
  if(t.name==="Report a Smell of Gas")c.appendChild(el("div","dk-note","Smell gas? Leave first. Then, from outside, call 911 or Rhode Island Energy’s gas emergency line, 1-800-640-1595."));
  if(SEWER[t.name])c.appendChild(sewer());
  if(t.description)c.appendChild(el("div","city","The City's description: “"+t.description+"”"));
  return c;
 }
 // The emergency check (emergency.js). It runs first, on every change. If it is missing or throws, the page is unsure and says 911.
 function emcheck(){
  try{LANG=DeskEmergency.language(txt.value)[0];return DeskEmergency.check([txt.value],picked&&chosen?chosen:null,null,LANG)}
  catch(e){LANG=null;return{level:"unsure",categories:[],why:["the check is not available"]}}
 }
 function emlines(){
  try{return DeskEmergency.lines(held()?EM:Object.assign({},EM,{denied:null}),LANG)}   // "you wrote that there is no fire ... press" goes once it is pressed
  catch(e){return["If this is an emergency (fire, a gas smell, a downed wire, someone hurt or in danger), call 911 first."]}
 }
 // Let go by the person: only for the dangers found then. A new one, or one said not to be so and then said to be so, is held afresh.
 function held(){
  if(EM.level!=="emergency")return false;
  return!(cleared&&cleared.denied===!!EM.denied&&EM.categories.concat(EM.why).every(function(x){return cleared.all.indexOf(x)>=0}));
 }
 function recheck(){
  var k,was=held();EM=emcheck();k=EM.level+":"+EM.categories.join("+")+(EM.denied?":denied":"");
  if(EM.level==="none")cleared=null;
  if(k!==EMKEY){EMKEY=k;lastTop=["\u0000"]}   // the match is drawn again
  urgent(held()&&!was);
 }
 function two(e,en,es){e.appendChild(document.createTextNode(en));var s=el("span",null,es);s.lang="es";e.appendChild(s);return e}
 function dial(cls,href,en,es){var a=two(el("a",cls),en,es);a.setAttribute("href",href);return a}
 // When it fires: 911 first, above the words, and the rest of the form put away. The box to type in stays, so what is being typed is never lost.
 function urgent(fresh){
  var u=$("dk-urgent"),hold=held(),has=function(k){return EM.categories.indexOf(k)>=0},hot=EM.level==="emergency",L=EM.level==="none"?[]:emlines(),now=JSON.stringify([EM.level,EM.categories,L,hold]);
  $("dk-rest").style.display=hold?"none":"";$("dk-top911").classList.toggle("hot",hold);
  if(now===BOX)return;   // nothing new: not drawn, or read out, again
  BOX=now;u.innerHTML="";
  if(EM.level==="none"){u.style.display="none";return}
  u.style.display="";u.className="dk-urgent"+(hot?" hot":"");
  var only988=hot&&EM.categories.join()==="distress";   // someone in crisis, and no other danger found: 988 first, 911 right under it
  if(only988)u.appendChild(two(el("p","dk-now"),"Call or text 988 now, any hour","Llame o escriba al 988 ahora, a toda hora"));
  else if(hot)u.appendChild(has("gas")||has("co")?two(el("p","dk-now"),"Get everyone out. Then call 911 from outside","Salgan todos. Luego llame al 911 desde afuera"):has("distress")?two(el("p","dk-now"),"Call 911 or 988 now","Llame al 911 o al 988 ahora"):two(el("p","dk-now"),"Call 911 now","Llame al 911 ahora"));
  if(only988){u.appendChild(dial("dk-btn dk-911","tel:988","Call 988","Llamar al 988: oprima el 2"));u.appendChild(dial("dk-btn dk-911","sms:988","Text 988","Texto al 988: AYUDA"))}
  u.appendChild(dial("dk-btn dk-911","tel:911",only988?"In danger now? Call 911":"Call 911",only988?"\u00bfEn peligro ahora? Llame al 911":"Llamar al 911"));
  var more=el("div","dk-btns");
  if(has("gas"))more.appendChild(dial("dk-btn alt","tel:+18006401595","Rhode Island Energy\u2019s gas emergency line, 1-800-640-1595","L\u00ednea de emergencias de gas"));
  if(has("wire"))more.appendChild(dial("dk-btn alt","tel:+18557431101","After 911: Rhode Island Energy, wires down, 1-855-743-1101","Despu\u00e9s del 911: cables ca\u00eddos"));
  if(has("distress")&&!only988){more.appendChild(dial("dk-btn alt","tel:988","Call 988","Llamar al 988"));more.appendChild(dial("dk-btn alt","sms:988","Text 988","Texto al 988"))}
  if(more.firstChild)u.appendChild(more);
  L.forEach(function(s){u.appendChild(el("p",null,s))});
  if(hot&&hold){
   u.appendChild(el("p","hint","The form is put away until you say so. What you wrote is still here, below."));
   var b=two(el("button","dk-btn alt"),"This is not an emergency","Esto no es una emergencia");b.type="button";b.id="dk-notem";
   b.addEventListener("click",function(){cleared={all:EM.categories.concat(EM.why),denied:!!EM.denied};draw();var h=$("dk-cleared");if(h)h.focus()});u.appendChild(b);
  } else if(hot){var h=el("p","hint","You said this is not an emergency."+(chosen?"":" No case type is chosen for you; pick one below."));h.id="dk-cleared";h.tabIndex=-1;u.appendChild(h)}
  if(fresh)u.scrollIntoView({block:"start"});
 }
 // Read a fifth of a second after the last key, and at least every 0.8 seconds of typing, so that typing never waits for it. Nothing is sent, copied or opened before the last words are read.
 function soon(){var n=Date.now();if(timer===null)since=n;clearTimeout(timer);timer=setTimeout(look,Math.max(0,Math.min(200,since+800-n)))}
 function look(){clearTimeout(timer);timer=null;draw()}
 function guard(e){if(timer!==null)look();if(held()){e.preventDefault();e.stopImmediatePropagation()}}
 // A broken sidewalk or curb is not a broken water pipe: "broken" is the one word they share. Of 698 sidewalk panel cases in the City's record since March 2025, DPW Highway has 591 and Providence Water 3.
 // The two lists are pvd311's (build311/reader.py, paving). Any word for water leaves the match alone.
 var PAVED=/\b(?:sid(?:e ?)?walks?|curb(?:s|ing|stone\w*)?|kerb|concrete|cement|pavement|pavers?|bricks?|walkway)\b/i;
 var WET=/\b(?:water|pipes?|leak\w*|hydrants?|mains?|gush\w*|spray\w*|spew\w*|flood\w*|flow\w*|geyser|sewer\w*|sewage|drains?|meter)\b/i;
 function paving(q,top){
  var s="Sidewalk Panel Request";
  if(!top.length||top[0].name!=="Broken Water Pipe or Water Leaks"||!PAVED.test(q)||WET.test(q)||!byName(s))return top;
  return[{name:s,score:top[0].score}].concat(top.filter(function(x){return x.name!==s})).slice(0,3);
 }
 function suggest(){
  var q=txt.value.trim(), top=[];
  if(q.split(/\s+/).length>=2){top=DeskMatcher.rank(IDX,q).filter(function(x){return x.score>0}).slice(0,3);top=paving(q,top)}
  var names=top.map(function(x){return x.name});
  if(names.join("|")!==lastTop.join("|")){
   lastTop=names;
   if(!picked||(names.indexOf(chosen)<0&&chosen!==D.catch_all.name&&!all.value)){picked=false;chosen=top.length&&top[0].score>=2?top[0].name:(q?D.catch_all.name:null)}
  }
  if(!picked&&(EM.level==="emergency"||(chosen&&URGENT[chosen])))chosen=null;
  cards.innerHTML="";
  if(!q&&!all.value){picked=false;chosen=null;lastTop=["\u0000"];cards.appendChild(el("p","hint","Write a sentence above and the City's closest case types appear here."));return}
  if(all.value&&names.indexOf(all.value)<0){var pt=byName(all.value);if(pt)cards.appendChild(card(pt))}
  top.forEach(function(x){var t=byName(x.name);if(t)cards.appendChild(card(t))});
  var ca=byName(D.catch_all.name)||{name:D.catch_all.name,description:"",cases:0,depts:[]};
  var cc=card(ca,"None of these: send it as “I do not know how to classify my issue”");
  var k=D.catch_all;
  cc.appendChild(el("div","what","Of the "+f(k.with_place.cases)+" reports of this kind with a place on the map, "+pc(k.with_place.resolved,k.with_place.cases)+" were marked Resolved; of the "+f(k.no_point.cases)+" without one, "+pc(k.no_point.cm,k.no_point.cases)+" were cancelled or merged."));
  cards.appendChild(cc);
 }
 function body(){
  var t=chosen||"", lines=[];
  lines.push(txt.value.trim()||"[what's wrong]");lines.push("");
  lines.push("Where: "+(where.value.trim()||"[address or nearest corner]"));
  if(t)lines.push("Case type: "+(t===D.catch_all.name?"I do not know how to classify my issue":t));
  if(offer.value.trim()){lines.push("");lines.push("I can fix this myself: "+offer.value.trim())}
  lines.push("");lines.push("Please reply with a case number.");
  if(nm.value.trim()||ph.value.trim()){lines.push("");if(nm.value.trim())lines.push(nm.value.trim());if(ph.value.trim())lines.push(ph.value.trim())}
  return lines.join("\r\n");
 }
 function subject(){
  var t=chosen&&chosen!==D.catch_all.name?chosen:"Report", w=where.value.trim();
  if(w.length>60)w=w.slice(0,57)+"...";
  return "311: "+t+(w?" — "+w:"");
 }
 function href(){return "mailto:"+TO+"?subject="+encodeURIComponent(subject())+"&body="+encodeURIComponent(body())}
 function mark(){Array.prototype.forEach.call(cards.querySelectorAll(".dk-card"),function(c){var r=c.querySelector("input");r.checked=(r.value===chosen);c.classList.toggle("on",r.checked)})}
 function draw(){recheck();suggest();mark();mailbox()}
 function mailbox(){
  var hold=held();
  if(hold){mail.textContent="";$("dk-send").removeAttribute("href");$("dk-formalt").style.display="none";note.style.display=(txt.value.trim()&&!where.value.trim())?"":"none";return}
  mail.textContent="To: "+TO+"\nSubject: "+subject()+"\n\n"+body().replace(/\r\n/g,"\n");
  $("dk-send").setAttribute("href",href());
  var ft=chosen?byName(chosen):null, fa=$("dk-formalt");
  if(ft&&ft.guid){fa.style.display="";$("dk-formtype").textContent="\u201c"+(ft.name===D.catch_all.name?"I do not know how to classify my issue":ft.name)+"\u201d";$("dk-formlink").setAttribute("href","https://311.providenceri.gov/guest-support/request/?case_typeid="+ft.guid+"&case_typename="+encodeURIComponent(ft.name))}
  else fa.style.display="none";
  note.style.display=(txt.value.trim()&&!where.value.trim())?"":"none";
  longnote.style.display=href().length>1900?"":"none";
 }
 function start(data){
  D=data;IDX=DeskMatcher.build(D.types.map(function(t){return{name:t.name,description:t.description,cases:t.cases}}));
  D.types.slice().sort(function(a,b){return a.name<b.name?-1:1}).forEach(function(t){var o=el("option",null,t.name);o.value=t.name;all.appendChild(o)});
  all.addEventListener("change",function(){if(all.value){chosen=all.value;picked=true}else{picked=false}lastTop=["\u0000"];draw()});
  txt.addEventListener("input",function(){mailbox();soon()});txt.addEventListener("blur",function(){if(timer!==null)look()});
  ["dk-send","dk-copy","dk-formlink"].forEach(function(i){["click","auxclick"].forEach(function(k){$(i).addEventListener(k,guard,true)})});
  [where,offer,nm,ph].forEach(function(x){x.addEventListener("input",mailbox)});
  $("dk-copy").addEventListener("click",function(){
   if(held())return;
   var s="To: "+TO+"\nSubject: "+subject()+"\n\n"+body().replace(/\r\n/g,"\n"), b=$("dk-copy");
   function ok(){b.textContent="Copied";setTimeout(function(){b.textContent="Copy the text"},1600)}
   if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(s).then(ok,function(){});
   else{var t=el("textarea");t.value=s;document.body.appendChild(t);t.select();try{document.execCommand("copy");ok()}catch(e){}document.body.removeChild(t)}
  });
  $("dk-loc").addEventListener("click",function(){
   var b=$("dk-loc");if(!navigator.geolocation){b.textContent="Not available";return}
   b.textContent="Finding you...";
   navigator.geolocation.getCurrentPosition(function(p){
    var la=p.coords.latitude.toFixed(5),lo=p.coords.longitude.toFixed(5);
    where.value="Near "+la+", "+lo+" (map: https://www.openstreetmap.org/?mlat="+la+"&mlon="+lo+"#map=19/"+la+"/"+lo+")";
    b.textContent="Use where I am";
    $("dk-out").style.display=(la<41.77||la>41.87||lo<-71.48||lo>-71.37)?"":"none";
    mailbox();
   },function(){b.textContent="Use where I am";$("dk-locfail").style.display=""},{enableHighAccuracy:true,timeout:15000});
  });
  $("dk-form").style.display="";$("dk-noform").style.display="none";draw();
 }
 if(window.DESK_DATA)start(window.DESK_DATA);
 else fetch("data/desk.json").then(function(r){return r.json()}).then(start);
})();
</script>"""


def render(page, e, SITE, DATELINE, preview=False):
    if not (RELEASE or preview):
        raise SystemExit("desk311: HELD. RELEASE is False until Liam says ship it.")
    d = json.load(open(DATA, encoding="utf-8"))
    N = lambda x: f"{x:,}"
    P = lambda a, b: f"{a / b:.0%}"
    C = (lambda s: f'<span class="cmark">{s}</span>') if preview else (lambda s: s)
    ch = d["channel"]; wp = d["web_place"]
    em, phn, web = ch["Email"], ch["Phone"], ch["Web"]
    b = [STYLE, '<main class="dk">', ASK, ASK_SCRIPT, '<div class="dateline">PROVIDENCE · DEC. 8, 2026</div>',
         f'<h1>{C("Write to Providence&#8217;s 311 in a Sentence")}</h1>',
         '<p class="deck">Say what&#8217;s wrong the way you&#8217;d tell a neighbor. This page shows which City team handles reports like yours and what became of them, '
         'lets you offer to fix it, and writes the email to PVD311 for you to send, or opens the City&#8217;s own form with the case type already chosen.</p>',
         '<p class="byline">By Liam Freaney · built on the City of Providence&#8217;s PVD311 case export (APRA request 26-2498) and the case types on its PVD311 form</p>',
         # Dec 21 2026: the City's description of "Report a Smell of Gas" gives (855) 743-1102; Rhode Island Energy lists that for outages and
         # 1-800-640-1595 or 911 for gas (rienergy.com/Contact-Us, riema.ri.gov/resources/power-outage-maps, read Dec 21 2026)
         '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, Dec. 21, 2026: For a smell of gas, this page repeated the phone number in the City&#8217;s description of that case type, '
         f'(855) 743-1102. Rhode Island Energy <a href="https://riema.ri.gov/resources/power-outage-maps">lists that number for power outages</a>. For gas, leave, then call 911 or 1-800-640-1595. The page&#8217;s data file, desk.json, still gave the old number until {DESK_DAY}.</p>',
         '<noscript><p>This page needs JavaScript. You can still write to PVD311 at '
         f'<a href="mailto:{TO}">{TO}</a> or call 3-1-1.</p></noscript>',
         '<div id="dk-gated">',
         TOP,
         f'<p id="dk-noform" tabindex="-1">The form is opening. If it doesn&#8217;t, write to PVD311 at <a href="mailto:{TO}">{TO}</a> or call 3-1-1.</p>',
         '<div id="dk-form" style="display:none"><h2 id="dk-top" tabindex="-1" style="outline:none">Write it here</h2>',
         '<div class="dk-urgent" id="dk-urgent" role="alert" aria-live="assertive" style="display:none"></div>',
         '<label class="f" for="dk-what">What&#8217;s wrong?</label>',
         '<textarea id="dk-what" maxlength="2000" placeholder="Example: a pole broke off and a piece of metal is sticking out of the road."></textarea>',
         '<p class="hint">The match to a City team works in English. The 911 check reads English and Spanish.</p>',
         '<div id="dk-rest"><label class="f" for="dk-where">Where?</label>',
         '<div class="row"><input type="text" id="dk-where" maxlength="300" placeholder="Street address or the nearest corner" autocomplete="street-address">'
         '<button type="button" class="dk-btn alt" id="dk-loc">Use where I am</button></div>',
         f'<p class="dk-note" id="dk-wherenote" style="display:none">Add a place. Of the {N(wp["no_point"]["cases"])} reports begun on the City&#8217;s website with no place on the map, '
         f'{P(wp["no_point"]["cm"], wp["no_point"]["cases"])} were cancelled or merged.</p>',
         '<p class="dk-note" id="dk-out" style="display:none">That location looks like it&#8217;s outside Providence.</p>',
         '<p class="dk-note" id="dk-locfail" style="display:none">Couldn&#8217;t get your location. Type the address or the nearest corner.</p>',
         '<p class="hint">Your location goes only into the email you send.</p>',
         '<h2>Which City team handles it</h2>',
         '<p>The closest of the City&#8217;s case types to what you wrote, with what the City&#8217;s own record shows about reports of each type. Pick one.</p>',
         '<div class="dk-cards" id="dk-cards" aria-live="polite"></div>',
         '<label class="f" for="dk-all">Or pick from all of the City&#8217;s case types</label>',
         '<select id="dk-all"><option value="">All case types, A to Z</option></select>',
         '<h2>Can you fix it yourself?</h2>',
         f'<p>Optional. Say what you&#8217;d do, and for how much, if anything. The City&#8217;s form has no place for an offer: none of its {len(d["types"])} case types takes one. It goes in your email.</p>',
         '<label class="f" for="dk-offer">Your offer</label>',
         '<textarea id="dk-offer" maxlength="600" placeholder="Example: I can clear the drain this weekend; no charge."></textarea>',
         '<h2>Send it</h2>',
         '<label class="f" for="dk-name">Your name (optional)</label><input type="text" id="dk-name" maxlength="80" autocomplete="name">',
         '<label class="f" for="dk-phone">Phone (optional)</label><input type="tel" id="dk-phone" maxlength="30" autocomplete="tel">',
         '<p class="hint">PVD311 reaches out for missing details when it has a way to reach you.</p>',
         '<div id="dk-sendbox"><p class="dk-emerg" style="margin:14px 0 10px">Is anyone hurt or in danger? Don&#8217;t send this. Call <a href="tel:911">911</a>.</p>'
         '<p class="dk-emerg" lang="es" style="margin:-6px 0 10px">¿Hay alguien herido o en peligro? No envíe esto. Llame al <a href="tel:911">911</a>.</p>',
         '<div class="dk-btns"><a class="dk-btn" id="dk-send" href="mailto:' + TO + '" rel="nofollow" style="text-decoration:none">Write the email</a>'
         '<button type="button" class="dk-btn alt" id="dk-copy">Copy the text</button></div>',
         '<p class="hint">Add your photo to the email before you send it.</p>',
         '<p class="dk-alt" id="dk-formalt" style="display:none">' + C('Or file it on the City&#8217;s own guest form, with <b id="dk-formtype"></b> already chosen:') + ' <a id="dk-formlink" href="https://311.providenceri.gov/guest-support/request/" rel="nofollow">open the City&#8217;s form</a>. '
         + C('No account needed. You give the place on its map or by address and type a code from an image. It takes no photo, and what you wrote here doesn&#8217;t carry over.') + '</p>',
         '<p class="dk-note" id="dk-long" style="display:none">This is long for an email opened from a page. If it comes out cut off, use Copy the text and paste it into an email.</p>',
         '<div class="dk-mail" id="dk-mail"></div></div>',
         '</div></div></div>']

    b.append('<h2>Why email</h2>')
    b.append(f'<p>The City lists <a href="mailto:{TO}">{TO}</a> on its <a href="{HOME}">homepage</a> for anyone having trouble with the PVD311 site. '
             f'Its own record shows {N(em["cases"])} reports logged as arriving by email since March 2025. {P(em["resolved"], em["cases"])} are marked Resolved, '
             f'about the same as reports made by phone ({P(phn["resolved"], phn["cases"])}), against {P(web["resolved"], web["cases"])} of reports made on the website.</p>')
    b.append(f'<p>On the website, most of the difference is reports with no place on the map. {P(wp["no_point"]["cm"], wp["no_point"]["cases"])} of those '
             f'({N(wp["no_point"]["cases"])}) were cancelled or merged, against {P(wp["with_place"]["cm"], wp["with_place"]["cases"])} of the website reports that had one. The City says its site makes a record as soon as someone begins a report, finished or not.</p>')
    b.append('<p class="cite">Source: PVD311 case export, APRA request 26-2498, cases opened March 10, 2025, to Nov. 12, 2026; the City of Providence homepage.</p>')

    b.append(f'<h2>{C("What happens after you send it")}</h2>')
    b.append('<p>' + C('The City&#8217;s PVD311 user guide, released to me under APRA request 26-2497, sets out the steps.') + ' ' + C('A report that arrives by email is entered as a case by PVD311 staff.') + ' '
             'Once they have checked it, the system emails the person who reported it, if there is an address to write to, and staff route the case to a department. '
             'When the department has finished, it marks the case &#8220;Department Responded,&#8221; and PVD311 closes it as Resolved. That is what &#8220;marked Resolved&#8221; means on this page.</p>')
    b.append('<p class="cite">Source: Providence 311 User Guide, version 2.2 (Oct. 5, 2026), &#8220;Case Processes and Workflow&#8221; and &#8220;Updates 2025-2026&#8221;; released by the City of Providence on Nov. 13, 2026.</p>')

    b.append(f'<h2>{C("What this page does and doesn&#8217;t do")}</h2><ul class="open">'
             '<li>It asks everyone the same question first, before it reads anything: is anyone hurt or in danger. Your answer isn&#8217;t kept or sent.</li>'
             '<li>Before the match, the page reads your words, in English and Spanish, for signs of an emergency (fire, gas, carbon monoxide, a downed wire, water near electricity, someone hurt). If it finds one it shows 911 first and puts the form away. It is a list of words and rules, with no AI model, and it misses things. If you think it is an emergency, call 911.</li>'
             '<li>It doesn&#8217;t file anything. You send the email, from your own account, or file on the City&#8217;s form yourself, and the City decides what to do with it.</li>'
             '<li>Nothing you type leaves this page except in that email; the link to the City&#8217;s form carries only the case type. The site counts visits to its pages; it doesn&#8217;t read or keep what you type here.</li>'
             f'<li>The match is a comparison of your words with the names and descriptions the City gives its {len(d["types"])} case types. No AI model is involved. '
             'Providence&#8217;s records don&#8217;t include what residents wrote, so it was tested on 588 reports residents wrote to New Haven&#8217;s 311 system, '
             'held back while it was tuned: the right type was among the three shown for 66%, and first for 45%. Residents there had picked a category before writing, '
             'so their words often leave out what it said; here your sentence is all there is.</li>'
             '<li>&#8220;What became of them&#8221; doesn&#8217;t include how long it took: the export gives a resolution date for 447 of the 25,520 reports marked Resolved.</li>'
             f'<li>The offer is from an argument I made in an <a href="{E2}">ecoRI News column</a> (opinion): that 311 should take offers as well as complaints.</li></ul>')

    b.append('<h2>Method</h2>')
    b.append(f'<p>The record is &#8220;All Cases - APRA26-2498.xlsx,&#8221; released to me by the City of Providence on Nov. 14, 2026. The counts cover the {N(d["cases"])} reports '
             'opened on the City&#8217;s current system from March 10, 2025, to Nov. 12, 2026, as on <a href="../vote/">Providence&#8217;s 311 vote, counted</a>. '
             'A type&#8217;s department is the department on its case records; some carry none. The case types and their descriptions are the City&#8217;s, from the PVD311 form. '
             'The link to the City&#8217;s guest form uses each case type&#8217;s id from the City&#8217;s list of active case types and the link format in its PVD311 user guide, '
             'both released to me under APRA request 26-2497 on Nov. 13, 2026. '
             'Counts only: no addresses, case numbers or map points are published here.</p>')
    b.append('<h2>Data</h2><p><a href="data/desk.json">desk.json</a>: every count on this page. <a href="matcher.js">matcher.js</a>: the match, in full. <a href="emergency.js">emergency.js</a> and <a href="sense.js">sense.js</a>: the emergency check, in full.</p></main>')
    b.append("<!--DESK_DATA-->" + SCRIPT.replace("__TO__", TO))

    out = SITE / "311" / "desk"; (out / "data").mkdir(parents=True, exist_ok=True)
    shutil.copy(DATA, out / "data" / "desk.json")
    shutil.copy(MATCHER, out / "matcher.js")
    shutil.copy(EMERGENCY, out / "emergency.js")
    shutil.copy(SENSE, out / "sense.js")
    head_extra = '<script src="matcher.js"></script><script src="emergency.js"></script><script src="sense.js"></script>'
    html_ = page("Write to Providence’s 311 in a sentence — Providence, on the record",
                 "Say what's wrong in a sentence: see which City team handles it and what became of reports like it, offer to fix it, and send it to PVD311.",
                 "../../", "".join(b), "311/desk/")
    assert html_.count("</head>") == 1
    html_ = html_.replace("</head>", head_extra + "</head>", 1)
    (out / "index.html").write_text(html_)
    return dict(types=len(d["types"]), cases=d["cases"])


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
    h = (out / "311/desk/index.html").read_text()
    link = '<link rel="stylesheet" href="../../style.css">'
    tag = '<script src="matcher.js"></script>'; tag2 = '<script src="emergency.js"></script>'; tag3 = '<script src="sense.js"></script>'
    assert h.count(link) == 1 and h.count(tag) == 1 and h.count("<!--DESK_DATA-->") == 1 and h.count("<body>") == 1
    one = (h.replace(link, "<style>" + ns["CSS"] + "</style>")
            .replace(tag, "<script>" + MATCHER.read_text() + "</script>")
            .replace(tag2, "<script>" + EMERGENCY.read_text() + "</script>")
            .replace(tag3, "<script>" + SENSE.read_text() + "</script>")
            .replace("<!--DESK_DATA-->", "<script>window.DESK_DATA=" + DATA.read_text() + ";</script>")
            .replace("<body>", '<body><div style="background:#b3261e;color:#fff;font:700 13px/18px system-ui,sans-serif;padding:8px 16px;text-align:center">'
                               'PREVIEW · not published · highlighted lines are Claude&#8217;s wording or framing</div>'))
    (out / "311-desk-preview.html").write_text(one)
    return z


if __name__ == "__main__":
    if (sys.argv[1:] or [""])[0] == "preview":
        print("preview", preview(), "->", HERE / "out")
    else:
        print(__doc__)
