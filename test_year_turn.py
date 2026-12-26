#!/usr/bin/env python3
"""The turn-of-the-year update (Dec 26 2026): no page goes stale by itself on Jan. 1 or Jan. 4, 2027, and the ward crash counts are the corrected ones.
On the built site. No network. python3 test_year_turn.py"""
import html, json, pathlib, re, unittest
import front_door, hold_live, year_turn
S = pathlib.Path(__file__).resolve().parent / "site"
def text(p): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<section class=\"corr\".*?</section>", " ", (S / p / "index.html").read_text()))))
PAGES = ["", "about", "cliffs", "wards", "housing", "shutoffs", "buses", "coming-up", "rent-stabilization", "rent-stabilization/rings", "311", "311/vote", "311/boston", "off-the-roll/boston"]
STALE = re.compile(r"\bthis year\b(?! of)|calendar year,|so far\b(?=: \+38|\. The CPI)|mayor-elect|the mayor’s press secretary|The mayor has vetoed|elected mayor in November|January passage|January vote|\$16 now|over the next five years|bus today", re.I)


class T(unittest.TestCase):
    def test_nothing_that_turns(self):
        for p in PAGES:
            t = text(p); self.assertEqual([t[max(0, m.start() - 60):m.end() + 40] for m in STALE.finditer(t)], [], p)

    def test_311_dated_the_same_twice_as_once(self):
        t = (S / "311/index.html").read_text(); self.assertEqual(front_door.tidy(t), t); d, y = front_door.counted(t); self.assertIn(f"cases in {y}, through {d}, in the City", t)
        self.assertIn(f"in {y}, through {d}", text(""))

    def test_state_note(self):
        t = (S / "inside-the-line/state/index.html").read_text()
        for a, b in hold_live.STATE: self.assertEqual((t.count(a), t.count(b)), (0, 1))

    def test_wards(self):
        D = json.load(open(S / "wards/data/wards.json")); t = text("wards"); n = html.unescape(re.sub("<[^>]+>", "", __import__("wards_page").CRASHES)); C = {o["ward"]: o for o in D}
        self.assertEqual(sum(o["crashes"] for o in D), 45870)
        for w in (14, 5, 6, 4): self.assertRegex(n, rf"Ward {w} was given [\d,]+(?: crashes)? and has {C[w]['crashes']:,}")
        for o in D: self.assertIn(f"Police reported {o['crashes']:,} crashes off the highways from 2019 through 2025: {o['ksi']} killed or seriously hurt someone, {o['ped']} involved a pedestrian, {o['bike']} a bicycle.", t)
        self.assertIn(f"from 25 to {C[14]['ped']}", n)

    def test_one_day(self):
        for p in ("wards", "cliffs", "311/vote"): self.assertIn(f"Correction, {year_turn.DAY}: ", (S / p / "index.html").read_text())

    def test_the_citys_answers(self):
        t = text("311/vote"); m = {x["month"]: x["no_place_closed"] for x in json.load(open(S / "311/vote/data/vote.json"))["months"]}
        self.assertNotIn("Not answered", t); self.assertIn("emails to the author, Dec. 7, 15 and 18, 2026", t)
        self.assertIn(f"{m['2025-12']} in December 2025, then {m['2026-01']} in January 2026. The count does not jump in June: {m['2026-05']} in May, {m['2026-06']} in June and {m['2026-07']} in July.", t)


if __name__ == "__main__": unittest.main()
