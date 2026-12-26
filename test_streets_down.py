#!/usr/bin/env python3
"""The Downtown Ledger's street pages stay down (Dec 26 2026): none in site/, nothing points at one, the old addresses go to the ledger, and a
build stops if an old folder still holds them. Run: python3 test_streets_down.py, after a build."""
import html, json, pathlib, re, tempfile, unittest
import fold_guard as fg

HERE = pathlib.Path(__file__).resolve().parent; SITE = HERE / "site"; LEDGER = SITE / "downtown-ledger"


class Down(unittest.TestCase):
    def test_no_page(self): self.assertFalse((LEDGER / "streets").exists())

    def test_nothing_points_there(self):
        bad = []
        for f in SITE.rglob("*"):
            if f.suffix not in {".html", ".xml", ".json", ".js", ".css", ".txt"} or "vendor" in f.parts: continue
            t = html.unescape(f.read_text("utf-8", "replace"))
            if "downtown-ledger/streets" in t or (LEDGER in f.parents and re.search(r"""["'(`/]streets/""", t)): bad.append(f.relative_to(SITE).as_posix())
        self.assertEqual(bad, [])

    def test_public_file(self):
        d = json.loads((LEDGER / "data.json").read_text())
        self.assertNotIn("place_checks", d)
        self.assertEqual({k for w in d["block_walks"] for k in w}, {"block", "date", "photos", "open", "dark"})

    def test_walked_blocks_are_on_the_walk(self):
        d = json.loads((LEDGER / "data.json").read_text())["block_walks"]; o, k = (sum(w[x] for w in d) for x in ("open", "dark"))
        t = re.sub(r"<[^>]+>", "", (LEDGER / "walks/aloft-dorrance-to-city-hall-dorrance/index.html").read_text())
        self.assertIn(f"{o + k} street-level storefronts, {o} open and {k} dark, {k / (o + k):.0%} dark", t)

    def test_redirect(self):
        rs = [r for r in json.loads((HERE / "vercel.json").read_text())["redirects"]]
        def to(a): return next((r["destination"] for r in rs if re.fullmatch(r["source"], a)), None)
        for a in ("/downtown-ledger/streets", "/downtown-ledger/streets/", "/downtown-ledger/streets/dorrance-street", "/downtown-ledger/streets/dorrance-street/"): self.assertEqual(to(a), "/downtown-ledger/", a)
        for a in ("/downtown-ledger/", "/downtown-ledger/walks/", "/downtown-ledger/ledger/arena/", "/"): self.assertIsNone(to(a), a)

    def test_an_old_folder_stops_the_build(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t); (root / "on-the-record/.git").mkdir(parents=True); (root / "downtown-ledger/site/streets").mkdir(parents=True)
            with self.assertRaises(SystemExit) as c: fg.check(root / "on-the-record", fg.sources(root / "on-the-record", "downtown-ledger"))
            self.assertIn("taken down", str(c.exception.code))


if __name__ == "__main__": unittest.main()
