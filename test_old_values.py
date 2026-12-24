#!/usr/bin/env python3
"""Tests for old_values.py on made-up pages. No network. python3 test_old_values.py"""
import unittest
from old_values import check

W = '<html><head><title>T</title><meta name="description" content="{m}">{h}</head><body><main><p>{b}</p>{c}</main></body></html>'
def hits(f, b="", m="", h="", c="", **k): return [x[3] for x in check({f: W.format(b=b, m=m, h=h, c=c).encode()}, **k)]


class T(unittest.TestCase):
    def test_text(self): self.assertEqual(hits("rent-stabilization/index.html", "It covers 26,165 homes."), ["26,165"])
    def test_meta(self): self.assertTrue(hits("index.html", m="reaches 60 to 65 percent of homes"))
    def test_jsonld(self): self.assertTrue(hits("off-the-roll/index.html", h='<script type="application/ld+json">{"d":"$7.18 billion private"}</script>'))
    def test_comment(self): self.assertTrue(hits("compared/index.html", c="<!-- about $22,400 -->"))
    def test_entities(self): self.assertTrue(hits("rent-stabilization/index.html", "60&#8211;65&nbsp;percent"))
    def test_split_tags(self): self.assertTrue(hits("cliffs/index.html", "The mall pays <b>$500,000</b> a year in City property tax."))
    def test_mall_right(self): self.assertFalse(hits("cliffs/index.html", "The mall pays about $1.2 million a year: $500,000, and a second payment."))
    def test_correction_may_name_it(self): self.assertFalse(hits("rent-stabilization/index.html", c='<p class="cite">Correction, Dec. 23, 2026: This page said 26,165.</p>'))
    def test_range(self): self.assertFalse(hits("rent-stabilization/index.html", "between 20,860 and 30,796 homes")); self.assertTrue(hits("rent-stabilization/index.html", "between 17,659 and 26,030 homes"))
    def test_other_number(self): self.assertFalse(hits("housing/index.html", "parcel 126,165 and 26,1650"))
    def test_csv(self):
        row = "2020,2020,8,FC,2020-11-16,07:39,10:36,2.95,3,1,,{},,,ran 1 pump,"; f = "inside-the-line/data/x.csv"
        self.assertTrue(check({f: row.format("6.7,").encode()})); self.assertFalse(check({f: row.format("7.0,6.7").encode()}))
    def test_year(self): self.assertFalse(hits("index.html", "80 owners")); self.assertTrue(hits("index.html", "80 owners", year=True))
    def test_json_correction(self): self.assertFalse(check({"downtown-ledger/data.json": b'{"note": "Correction, Dec. 23, 2026: the bill was $26.8 million."}'})); self.assertTrue(check({"downtown-ledger/data.json": b'{"note": "the bill is $26.8 million."}'}))


if __name__ == "__main__": unittest.main()
