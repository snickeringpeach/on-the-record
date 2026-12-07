"""Replays: public records played forward on a map. Published Dec 7 2026 on Liam's word ("publish replays to on the record").

The four pages are static bundles in static/replays/<slug>/, copied into site/ by build.py with the rest of static/. Each is the
version that was published as a private artifact on Nov 17-18 2026, taken from its repo at that commit:
  polar-bear   ../bear-atlas @ 620d1eb        out/index.html, data.json, ice/*.png
  manatees     ../manatee-atlas @ 4dfd6a0     out/index.html
  rices-whale  ../whale-mesh @ 478fb07        atlas/rice/out/index.html
  wildfire     ../wildfire-atlas @ 9a88240    out/index.html, data.json, img/*.png
Changed for the public copy: "not for circulation" and "private" taken off the draft labels (polar-bear, wildfire); a dated
correction at the top of rices-whale (the page says no public density surface exists; SEFSC's GoMMAPPS model v2.2 is one);
author and canonical tags in each head. Nothing else.
NOT here: the right whale replay. Its acoustic layer is NOAA PACM, not cleared for redistribution (../whale-mesh/atlas/v1/TERMS.md).
This module writes the index at /replays/."""
PAGES = [
    ("polar-bear", "Polar bear replay, 1979\u20132026",
     "Daily satellite sea ice over the 20 polar bear subpopulations, played forward from 1979."),
    ("manatees", "Florida manatees: every death on record, 1974\u20132023",
     "Each dot is a manatee carcass the state recovered, placed where it was found and coloured by what the necropsy found."),
    ("rices-whale", "Rice\u2019s whale: ships over the habitat, 2023",
     "Where ships ran through the whales\u2019 100\u2013400 m depth band in 2023, weighted by how likely a strike would be to kill at each ship\u2019s speed and size, with every public sighting on top."),
    ("wildfire", "Wildfire map test",
     "California: the federal burn-probability map, what has burned since it was made, and what the high-rated land holds."),
]


def render(page, e, SITE, DATELINE):
    b = ['<main><div class="dateline">PROVIDENCE \u00b7 DEC. 7, 2026</div>', '<h1>Replays</h1>',
         '<p class="deck">Four public records played forward on a map. Each page names its sources. All four are drafts, built from public data in November 2026.</p>',
         '<p class="byline">By <a href="https://liamfreaney.com/" rel="author">Liam Freaney</a></p>', '<ul>']
    for slug, title, line in PAGES:
        assert (SITE / "replays" / slug / "index.html").exists(), f"replays: static/replays/{slug}/index.html is missing"
        b.append(f'<li style="margin-bottom:14px"><a href="{slug}/"><b>{e(title)}</b></a><br>{e(line)}</li>')
    b.append('</ul></main>')
    out = SITE / "replays"; out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("Replays \u2014 Providence, on the record",
        "Public records played forward on a map: polar bear sea ice, Florida manatee deaths, ships over the Rice\u2019s whale habitat, California wildfire.",
        "../", "".join(b), "replays/"))
    return {"n": len(PAGES)}
