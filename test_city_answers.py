#!/usr/bin/env python3
"""What the City had answered is on the pages, in its words (branch city-answers, Dec 26 2026). On the built site. No network. python3 test_city_answers.py"""
import html, json, pathlib, re, unittest
import city_answers as ca, front_door, quiet
S = pathlib.Path(__file__).resolve().parent / "site"
flat = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).replace(" ,", ",").strip()
raw = lambda p: (S / p / "index.html").read_text()
def body(p): return flat(re.sub(r'(?s)<section class="corr".*?</section>|<p class="pointer".*?</p>', " ", raw(p)))
# the City's words, copied from the messages of Oct. 7, Oct. 30 and Dec. 15, 2026
SAID = {"off-the-roll": ("intends to enter into an agreement with them like they do with other major non-profit tax exempt institutions.", "despite the change in ownership occurring after December 31, 2025."),
        "311": ("not information maintained by the City.",), "311/vote": ("not information maintained by the City.",)}


class T(unittest.TestCase):
    def test_the_citys_words(self):
        for p, qs in SAID.items():
            for q in qs: self.assertEqual(body(p).count("“" + q + "”"), 1, (p, q))

    def test_old_statements_gone(self):
        for p, old in (("off-the-roll", "Whether any has been paid has not been reported"), ("off-the-roll", "no payment found)"), ("off-the-roll/boston", "no payment from it has been found"), ("off-the-roll/terms", "no payment from it has been found"),
                       ("off-the-roll/boston", "The other five together come to"), ("311", "again on Dec. 8"), ("311/vote", "again on Dec. 8")): self.assertNotIn(old, body(p), p)
        self.assertNotIn("no payment found)", (S / "off-the-roll/data/roll-2026.json").read_text())

    def test_payment_and_what_is_not_known(self):
        t = body("off-the-roll")
        for x in ("received and processed the first on Oct. 1", "No signed agreement has been reported", "His answer gives no reason", "had taken no enforcement action", "$1,182,562 for fiscal 2026", "two payments: $500,000, and a second that was $682,562"): self.assertEqual(t.count(x), 1, x)

    def test_one_notice_each(self):
        for p, n in (("off-the-roll", ca.ROLL), ("off-the-roll/boston", ca.NO_PAYMENT), ("off-the-roll/terms", ca.NO_PAYMENT), ("311", ca.FRONT), ("311/vote", ca.VOTE)):
            self.assertEqual(raw(p).count(n), 1, p); self.assertIn(n, raw(p)[raw(p).index('id="corrections"'):], p); self.assertEqual(raw(p).count('class="pointer"'), 1, p)
            self.assertIn("the mistake was this site", n)

    def test_311_the_same_twice_as_once(self):
        t = raw("311"); self.assertEqual(quiet.quiet("311/", front_door.tidy(t)), t)

    def test_counted_alike(self):
        A = {c: {k: 1000 * m / v for k, (v, m, _) in d.items()} for c, d in ca.ALIKE.items()}
        t = body("off-the-roll/boston")
        self.assertIn(f"comes to ${A['pvd']['all']:.2f} per $1,000 and Boston to ${A['bos']['all']:.2f}. Brown pays {(ca.ALIKE['pvd']['all'][1] - ca.ALIKE['pvd']['less'][1]) / ca.ALIKE['pvd']['all'][1] * 100:.0f} percent of", t)
        self.assertIn(f"at ${A['pvd']['hospitals']:.2f} against ${A['bos']['hospitals']:.2f} in Boston", t); self.assertIn(f"${A['pvd']['colleges']:.2f} against ${A['bos']['colleges']:.2f}", t)
        self.assertIn(f"Massachusetts General Hospital, is ${A['bos']['less']:.2f}", t); self.assertIn("6 in Providence and 32 in Boston, for 12 and 70 in all", t)

    def test_no_address_and_no_officeholder_that_turns(self):
        for p in ("off-the-roll", "off-the-roll/boston", "off-the-roll/terms", "311", "311/vote"):
            self.assertNotIn("@providenceri", raw(p)); self.assertNotRegex(body(p), r"the mayor’s press secretary")


if __name__ == "__main__": unittest.main()
