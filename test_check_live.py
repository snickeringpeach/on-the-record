#!/usr/bin/env python3
"""Tests for check_live.py on made-up pages. No network, no git. python3 test_check_live.py"""
import unittest
from check_live import compare, COUNTER

BOX = '<p class=storm><b>A model, not a warning or a forecast.</b> In an emergency, call 911.</p>'
P = ('<html><head><style>.storm{border:2px solid #B3362C;padding:8px}</style></head><body><main><h1>A flood page</h1>' + BOX +
     '<p class="cite" style="border-left:3px solid red">Correction, Dec. 23, 2026: This page said 5; it is 6.</p><p>Six feet.</p>'
     '<details class=corr id=corrections><summary><b>Corrected December 23, 2026.</b> What changed</summary><ul><li>One dam was drawn as clear.<li>Route 3 was left out.</ul></details>'
     '</main><footer>Corrections go at the top of the page they correct, dated.</footer></body></html>')
MAP = '<urlset><url><loc>https://providenceontherecord.org/flood/</loc><lastmod>{}</lastmod></url></urlset>'
LIVE = {"index.html": b"<main>home</main>", "flood/index.html": P.encode(), "flood/data.json": b"{}", "sitemap.xml": MAP.format("2026-12-23").encode()}


def run(change=None, names=(), lose=(), **files):
    new = dict(LIVE)
    if change: new["flood/index.html"] = P.replace(*change).encode(); assert new["flood/index.html"] != LIVE["flood/index.html"], "the made-up change changed nothing"
    return compare(new, LIVE, names, lose)


class T(unittest.TestCase):
    def ok(self, r): self.assertEqual(r[0], [])
    def no(self, r, *words):
        for w in words: self.assertTrue(any(w in x for x in r[0]), (w, r[0]))
    def test_same(self): self.ok(run())
    def test_unnamed_change(self): self.no(run(("Six feet", "Five feet")), "not named")
    def test_named_change(self): self.ok(run(("Six feet", "Five feet"), ["flood/"]))
    def test_star(self): self.ok(run(("Six feet", "Five feet"), ["flo*"]))
    def test_other_page_named(self): self.no(run(("Six feet", "Five feet"), ["", "flood/replay/"]), "not named")
    def test_top_correction_lost(self): self.no(run(("Correction, Dec. 23, 2026: This page said 5; it is 6.", ""), ["flood/"]), "loses a correction")
    def test_one_line_of_the_list_lost(self): self.no(run(("<li>Route 3 was left out.", ""), ["flood/"]), "loses a correction: Route 3")
    def test_correction_reworded(self): self.no(run(("it is 6.", "it is 7."), ["flood/"]), "loses a correction")
    def test_red_box_lost(self): self.no(run((BOX, ""), ["flood/"]), "loses a warning: ")
    def test_red_box_border_lost(self): self.no(run(("border:2px solid #B3362C;", ""), ["flood/"]), "loses a warning box style")
    def test_red_box_class_lost(self): self.no(run(("<p class=storm>", "<p>"), ["flood/"]), "loses a warning box style")
    def test_loss_that_is_meant(self): self.ok(run(("<li>Route 3 was left out.", ""), ["flood/"], ["flood/"]))
    def test_correction_added(self): self.ok(run(("<ul>", "<ul><li>A third thing."), ["flood/"]))
    def test_counter(self): self.ok(run(("</head>", COUNTER + "</head>")))
    def test_data_file(self):
        new = {**LIVE, "flood/data.json": b"[]"}
        self.no(compare(new, LIVE), "/flood/  not named"); self.ok(compare(new, LIVE, ["flood/"]))
    def test_page_gone(self):
        new = {k: v for k, v in LIVE.items() if k != "flood/index.html"}
        self.no(compare(new, LIVE, ["flood/"]), "loses a correction", "loses a warning"); self.no(compare(new, LIVE), "gone")
    def test_new_page(self):
        new = {**LIVE, "a/index.html": b"x", "sitemap.xml": MAP.format("2026-12-24").replace("</urlset>", "<url><loc>https://providenceontherecord.org/a/</loc></url></urlset>").encode()}
        self.no(compare(new, LIVE), "/a/  not named"); self.ok(compare(new, LIVE, ["a/"]))
    def test_sitemap(self):
        self.ok(compare({**LIVE, "sitemap.xml": MAP.format("2027-01-01").encode()}, LIVE))
        self.no(compare({**LIVE, "sitemap.xml": b"<urlset></urlset>"}, LIVE), "sitemap.xml changed")
    def test_no_answer(self): self.no(compare(LIVE, {**LIVE, "flood/index.html": OSError("timed out")}, ["flood/"]), "could not be fetched")


if __name__ == "__main__": unittest.main()
