#!/usr/bin/env python3
"""Tests for quiet.py on made-up pages. No network. python3 test_quiet.py"""
import unittest
import quiet as q
N = '<p class="cite" style="x">Correction, Dec. {}, 2026: This page said {} &amp; <b>more</b>. It is 12.</p>'
HEAD = '<html><body><main><div class="dateline">D</div>{}<h1>T</h1><p class="byline">By me</p><h2>Count</h2><p>Twelve.</p>{}</main></body></html>'
FOOT = '<section class="corr" id="corrections"><h2>Corrections</h2><p>Every correction to this page, in full, newest first.</p>{}</section>'


class T(unittest.TestCase):
    def setUp(self): self.was = q.SHORT; q.SHORT = {"a/": ("Dec. 23, 2026", "This page said 10. The figure is 12.", q.BYLINE)}
    def tearDown(self): q.SHORT = self.was
    def test_moved_whole_and_newest_first(self):
        t = q.quiet("a/", HEAD.format(N.format(21, 9) + N.format(23, 10), ""))
        self.assertIn('<p class="byline">By me</p><p class="pointer"', t); self.assertIn("Read both corrections in full.", t)
        foot = t[t.index('id="corrections"'):]; self.assertIn(N.format(23, 10) + N.format(21, 9), foot); self.assertEqual(t.count("more</b>"), 2)
    def test_joins_a_foot_that_is_there(self):
        u = '<p class="cite" style="y">Update, <time datetime="2026-12-23">Dec. 23, 2026</time>: This page moved.</p>'
        t = q.quiet("a/", HEAD.format(u, FOOT.format(N.format(23, 10)))); self.assertIn("Read the update and the correction in full.", t); self.assertIn(u + N.format(23, 10) + "</section>", t)
    def test_a_figure_that_is_not_in_the_notices(self):
        with self.assertRaises(SystemExit): q.quiet("a/", HEAD.format(N.format(23, 11), ""))
    def test_a_day_with_no_notice(self):
        with self.assertRaises(SystemExit): q.quiet("a/", HEAD.format(N.format(22, 10) + "<!-- 23 -->", ""))
    def test_nothing_to_move(self):
        with self.assertRaises(SystemExit): q.quiet("a/", HEAD.format("", ""))
    def test_no_place_for_the_line(self):
        with self.assertRaises(SystemExit): q.quiet("a/", HEAD.format(N.format(23, 10), "").replace("byline", "x"))


if __name__ == "__main__": unittest.main()
