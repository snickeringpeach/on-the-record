"""Replays: public records played forward on a map. Published Dec 7 2026 on Liam's word ("publish replays to on the record").

The four pages are static bundles in static/replays/<slug>/, copied into site/ by build.py with the rest of static/. Each is the
version that was published as a private artifact on Nov 17-18 2026, taken from its repo at that commit:
  polar-bear   ../bear-atlas @ 6dab615        out/index.html, data.json, layers.json, v2.json, ice/*.png
  manatees     ../manatee-atlas @ 83f847f     out/public.html
  rices-whale  ../whale-mesh @ 478fb07        atlas/rice/out/index.html
  wildfire     ../wildfire-atlas @ 9a88240    out/index.html, data.json, img/*.png
Changed for the public copy: "not for circulation" and "private" taken off the draft labels (polar-bear, wildfire); a dated
correction at the top of rices-whale (the page says no public density surface exists; SEFSC's GoMMAPPS model v2.2 is one);
author and canonical tags in each head. Nothing else.
Added later the same day, on his word ("v1 without table", then "yes" to the notes):
  right-whale  ../whale-mesh atlas/v1/frozen (tag atlas-v1, frozen Nov 22 2026; the PACM acoustic layer is off in v1, per v1/TERMS.md)
               data.json, cf.json, field.png are byte copies; viewer.html is served as viewer/index.html with its two fetch paths pointed up a level (the site serves viewer.html at viewer/, which broke them). index.html is ../whale-mesh/atlas/v1/public-2026-12-07/index.html
               (the eleven holders' rows and one sentence naming a holder cut from the terms table; author and canonical tags) with the
               seven Tier A lines of v1/CHANGES-PROPOSED-2026-11-22.md in the strip under the title. The Nov 18 build with PACM is not here.
Wildfire, Dec 10 2026, on his word ("phd readers need to be able to see"): rebuilt from ../wildfire-atlas @ e4cf33e (wildfire-maptest a64374c) - the December
spread tests as a section of the Findings sheet, a dated note on the Camp replay, and the page updates of Nov 18-26 that had been built and not
published (the chain on Camp, Tubbs and Marshall; the corrected fire origins). Same head tags; one build now serves the private and the public copy.
Right whale, Dec 21 2026 (prepared on branch replay-corrections-2026-12-21): the public copy no longer matches whale-mesh's v1 - do NOT re-copy
atlas/v1/public-2026-12-07/index.html or atlas/v1/frozen/data.json over it until v1 is rebuilt on the corrected strike list. Changed here: a dated
correction under the title; the fair test 7 of 8 -> 4 of 5 (the headline card, c13, c14, L06, L08 and the row in "The same test on other systems");
178 -> 168 injury-report rows in data.json (ten humpback deaths out of the harm list; nothing else in the bundle differs) with the page's counts.
replays_pages/build_frags.py reads the corrected figures from this page and stops if they move.
Right whale and Rice's whale, Dec 22 2026 (branch whale-public): each ship at one length in every year; the fair test on every day of January-April 2023
with two strikes at NOAA's own coordinates, 4 of 5 -> 3 of 5. Changed here: right-whale/index.html, viewer/index.html, cf.json, data.json (its lethal and
midgap parts), field.png; rices-whale/index.html. The Dec. 21 notes keep the figures they were published with; the guard below now holds both corrections.
Wildfire, Dec 23 2026 (branch wf-audit, after an audit of the live pages): rebuilt from ../wildfire-atlas branch wf-audit (WF_AT=5ec23b7, wildfire-maptest's
commit) with a dated correction; the forecast page and this index corrected with it. replays_pages/build_frags.py holds the wording.
Way back, Dec 23 2026: polar-bear, manatees and wildfire open with <nav id="back">, and wildfire has a fuller <title>. They are in the copies here, not in
the atlas repos: put them back after re-copying one.
Polar bear and manatees, Dec 23 2026 (branch bears-fix, after an audit of the live pages): both rebuilt from branch bears-fix of ../bear-atlas and
../manatee-atlas with a dated correction each, and this index corrected with them. The manatee copy is now manatee-atlas's out/public.html.
Wildfire, Dec 23 2026, second time (branch wf-doubles, on wf-audit): fires counted twice taken out of the counts on all three pages, one dated notice each. The
map page from ../wildfire-atlas branch wf-doubles; the counts from ../plan/cold65/doubles-page/COUNT.json. The frozen test files are as they were.
Dec 24 2026 (branch phone-fix): polar-bear and right-whale have one phone line at the end of their <style> (12px text, 40px buttons), here and not in the
atlas repos: put it back after re-copying one. Share tags are written on the copies in site/ by share(), below.
Right whale viewer, Dec 24 2026 (branch terms-fix): its Sources name Canada's fishery notices by title with their address, here and not in whale-mesh.
Wildfire, Dec 24 2026 (branch wf-map-scars): the map rebuilt from ../wildfire-atlas branch wf-map-scars with the California wildfires its burned-land files
lacked, from MTBS; new data.json, ca_data.png and ca_scars.png, one dated correction. index.html: a mark at the end of the opening sheet, where quiet.py
puts the corrections, and the script lists them under "latest" only if they are not there. The count of past burns (x-spread-count) on this index, the forecast
page and the map: run again with the fires of 2020-2024 its western file lacked; replays_pages/build_frags.py reads ../wildfire-atlas data/count/ (WFA=<folder> for another checkout).
This module writes the index at /replays/."""
PAGES = [
    ("right-whale", "Right whale replay, 2010\u20132026",
     "A replay of the public record along the right whale\u2019s route, 2010 to 2026, and a map made from it: where modelled whales meet ships and rope."),
    ("polar-bear", "Polar bear replay, 1979\u20132026",
     "Daily satellite sea ice over the 20 polar bear subpopulations, played forward from 1979."),
    ("manatees", "Florida manatees: every carcass on record, 1974\u20132023",
     "Each dot is a manatee carcass the state recorded, placed where it was found and coloured by the state\u2019s cause of death. Many were never fully necropsied: 58% in 2021."),
    ("rices-whale", "Rice\u2019s whale: ships over the habitat, 2023",
     "Where ships ran through the whales\u2019 100\u2013400 m depth band in 2023, weighted by how likely a strike would be to kill at each ship\u2019s speed and size, with every public sighting on top."),
    ("wildfire", "Wildfire map test",
     "California: the federal burn-probability map, what has burned since it was made, and what the high-rated land holds. With tests of how fires spread from one satellite look to the next, on 782 fires in the lower 48, 140 in Alaska and 1,415 in Canada, and the day's weather; the lower-48 levels were corrected on Dec. 10, 2026, and the page again on Dec. 23, 2026."),
]


# the index on a phone (Dec 24 2026): the status table keeps readable columns and scrolls sideways, as it already says
PHONE = "@media (max-width:560px){.st{font-size:12px}.tablewrap.scrolls td:nth-child(n+2){min-width:210px}}"


def share(out):
    """Dec 24 2026: what a shared link to a replay shows - the page's own title, this index's sentence about it, the site's icon. Written on
    the copies in site/, only where a page has none. Wildfire is left to its own source."""
    import html
    for slug, _, text in PAGES:
        if slug == "wildfire": continue
        for f in (out / slug / "index.html", out / slug / "viewer" / "index.html"):
            if not f.exists(): continue
            t = f.read_text(); e = lambda s: html.escape(html.unescape(s), quote=True)
            if "og:title" in t: continue
            title = t.split("<title>", 1)[1].split("</title>", 1)[0]; url = f"https://providenceontherecord.org/replays/{f.parent.relative_to(out).as_posix()}/"
            tags = (f'<meta name="description" content="{e(text)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(text)}">'
                    f'<meta property="og:url" content="{url}"><meta property="og:image" content="https://providenceontherecord.org/icon-512.png"><meta name="twitter:card" content="summary">')
            assert t.count("</title>") >= 1; f.write_text(t.replace("</title>", "</title>" + tags, 1))


def right_whale_guard(root):
    """Dec 21 2026: the right whale page and the Replays page were corrected (three of the eight strikes in the fair test, and ten deaths in the
    injury-report list, were humpback whales). Dec 22 2026: corrected again (one length per ship, every day, NOAA's coordinates for two strikes: 4 of 5 ->
    3 of 5). The guard stops on the figures of either older page, and if the Dec. 21 note has lost the figures it was published with. Older copies still exist outside this repo, and some scripts can bring them back. This runs when the
    module is imported, so any build or publish step that uses replays.py stops here if either page is the old one."""
    import datetime, json, re
    day = r"Dec\. (?:2[1-9]|3[01]), 2026"    # the days a right whale correction can carry
    def note(t, d):    # the text of the dated notes that begin with that day
        return " ".join(re.findall(r'<div class="(?:limit|draft)"><b>Correction, ' + d + r'\.</b>.*?</div>', t, re.S))
    def bare(t):    # the text without the places that say what the page used to say
        t = re.sub(r'<div class="(?:limit|draft)"><b>Correction, ' + day + r'\.</b>.*?</div>', " ", t, flags=re.S)
        t = re.sub(r"the (?:7 of 8|28) was cold", " ", re.sub(r"[Cc]orrected " + day + r"[:,][^<]*", " ", t))
        return re.sub(r"\s+", " ", re.sub(r"</?(?:b|i|small|span)\b[^>]*>", " ", t))
    d = root / "static/replays/right-whale"; page = (d / "index.html").read_text(); body = (root / "replays_pages/method.body.html").read_text()
    harm = json.loads((d / "data.json").read_text())["harm"]; bad = []
    for rx in (r"\b[67] of 8\b", r"\b88%", r"\b28 fresh\b", r"\b178 (?:records|injury|events|rows)\b", r"\b31,368\b",
               r"\b80% \(4 of 5", r"\b4 of 5; chance 5%", r"\bp 0\.17\b", r"top 5%: 80%"):    # the last four: the page as it was on Dec. 21
        m = re.search(rx, bare(page))
        if m: bad.append(f"right-whale/index.html says '{m.group(0)}' outside a dated correction")
    bad += [f"right-whale/index.html has lost '{s}'" for s in ("Correction, Dec. 21, 2026.", "3 of 5; chance 5%", "of the 21 fresh", "168 injury events") if s not in page]
    n21, b21 = note(page, r"Dec\. 21, 2026"), note(body, r"Dec\. 21, 2026")
    if "it is 4 of 5 (80%; chance 5%)" not in n21 or "it is 4 of 5 (80%)" not in b21 or "(p 0.17)" not in b21: bad.append("a Dec. 21, 2026 correction note no longer gives the figures it was published with")
    ok = {"2016-04": 0, "2016-06": 0, "2016-09": 1, "2016-10": 0, "2016-12": 0, "2017-02": 0}    # right whale deaths in the six months that had humpbacks
    mon = [(datetime.date(2010, 1, 1) + datetime.timedelta(days=int(r[0]))).strftime("%Y-%m") for r in harm if r[3] == 1]
    extra = sum(max(0, mon.count(k) - n) for k, n in ok.items())
    if extra or len(harm) == 178: bad.append(f"right-whale/data.json has {len(harm)} injury-report rows, {extra} of them humpback deaths")
    if re.search(r"\b88% of strike carcasses|\b7 of 8 strike carcasses", bare(body)): bad.append("the Replays page (method.body.html) says 88% of right whale strike carcasses, n 8")
    if "4 of 5 strike carcasses" in bare(body): bad.append("the Replays page (method.body.html) says 4 of 5 strike carcasses, as it did on Dec. 21")
    if "3 of 5 strike carcasses" not in body: bad.append("the Replays page (method.body.html) has lost '3 of 5 strike carcasses'")
    if bad: raise SystemExit("replays: a page from before the Dec. 21 or Dec. 22, 2026 right whale correction - stopped, do not deploy.\n  - " + "\n  - ".join(bad))


right_whale_guard(__import__("pathlib").Path(__file__).resolve().parent)


def render(page, e, SITE, DATELINE):
    """Dec 11 2026: /replays/ is the method page (the five rungs, where each system stands, the replays, how the numbers are made)
    and /replays/wildfire/forecast/ the wildfire ladder with three figures and the test list. Both bodies are generated on the
    Mac by replays_pages/build_frags.py from wildfire-maptest's committed READINGs and the right-whale page; read here as is."""
    here = __import__("pathlib").Path(__file__).parent / "replays_pages"
    for slug, title, line in PAGES:
        assert (SITE / "replays" / slug / "index.html").exists(), f"replays: static/replays/{slug}/index.html is missing"
    out = SITE / "replays"; out.mkdir(parents=True, exist_ok=True)
    index = page("Replays \u2014 Providence, on the record",
        "A replay is the first rung: public records played forward on a map, then a fair test, a forecast with a score, the holes in hours, and sensor experiments run on the replay.",
        "../", (here / "method.body.html").read_text().replace("</style>", PHONE + "</style>", 1), "replays/")
    late = index.replace('rel="stylesheet" media="print" onload=', 'rel="stylesheet" media=print onload=', 1)      # build.py's HEAD is late already; same bytes as served
    assert late.count("media=print") == 1, "replays: the font line is not as expected"      # Dec 23 2026: the text shows before Google Fonts answers
    (out / "index.html").write_text(late)
    share(out)
    f = out / "wildfire" / "forecast"; f.mkdir(parents=True, exist_ok=True)
    (f / "index.html").write_text(page("Wildfire: from replay to forecast \u2014 Providence, on the record",
        "A fair test of the federal wildfire map, a forecast of the next few hours with its score, and the hours a fire goes unseen.",
        "../../../", (here / "forecast.body.html").read_text(), "replays/wildfire/forecast/"))
    return {"n": len(PAGES)}
