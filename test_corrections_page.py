#!/usr/bin/env python3
"""Tests for corrections_page.py on made-up pages. No network. python3 test_corrections_page.py"""
import html, json, pathlib, tempfile, unittest
import corrections_page as cp

W = "<html><head><title>{t} — Providence, on the record</title></head><body><main>{b}</main></body></html>"
N1 = '<p class="cite">Correction, Dec. 23, 2026: This page said 10. It is 12.</p>'
N2 = '<p class="cite">Correction, Dec. 21, 2026, evening. This page said the bridge was open. It was shut.</p>'
page = lambda title, desc, root, body, path="": W.format(t=title.split(" — ")[0], b=body)


def site(pages, files=None):
    d = pathlib.Path(tempfile.mkdtemp())
    for rel, (t, b) in pages.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(W.format(t=t, b=b))
    for rel, x in (files or {}).items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(json.dumps(x))
    return d
def built(pages, files=None):
    d = site(pages, files); rows = cp.render(page, html.escape, d); return d, rows
def add(d, rel, t, b): (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(W.format(t=t, b=b))


class T(unittest.TestCase):
    def test_paragraphs_newest_first(self):
        d, rows = built({"a/index.html": ("A", N2 + N1)})
        self.assertEqual([r["date"].day for r in rows], [23, 21]); self.assertEqual(rows[1]["when"], "evening")
        self.assertEqual(rows[0]["paras"], ["This page said 10. It is 12."]); self.assertEqual(cp.problems(d), [])
    def test_same_words_on_two_pages_are_one_row(self):
        d, rows = built({"a/index.html": ("A", N1), "b/index.html": ("B", N1)})
        self.assertEqual(len(rows), 1); self.assertEqual(rows[0]["pages"], ["a/", "b/"]); self.assertEqual(cp.problems(d), [])
    def test_update_apart(self):
        d, rows = built({"a/index.html": ("A", N1 + '<p class="cite">Update, Dec. 23, 2026: This page moved to the 2026 roll.</p>')})
        self.assertEqual(sorted(r["kind"] for r in rows), ["correction", "update"])
        t = (d / "corrections/index.html").read_text(); self.assertIn('data-corrections="1" data-updates="1"', t); self.assertLess(t.index("It is 12"), t.index('id="updates"')); self.assertGreater(t.index("2026 roll"), t.index('id="updates"'))
    def test_items_under_a_dated_heading(self):
        b = '<section id=corrections><details><summary><b>Corrected December 23, 2026.</b> What this page said, and what it says now</summary><ul><li><b>Claims.</b> The page said 249. It is 226.</li><li><b>Hours.</b> Wrong.</li></ul></details></section>'
        d, rows = built({"a/index.html": ("A", '<p class=note>Corrected December 23, 2026. <a href="#corrections">What changed</a>.</p>' + b)})
        self.assertEqual([r["paras"][0] for r in rows], ["Claims. The page said 249. It is 226.", "Hours. Wrong."]); self.assertEqual(cp.problems(d), [])
    def test_first_said_list_and_second_paragraph(self):
        b = ('<div class=correction><p><b>Correction, Dec. 23, 2026.</b> One number was wrong.</p><p>The count also misread a list.</p></div>'
             '<div class=correction><p><b>Corrections, Dec. 8, 2026.</b> This page first said:</p><ul><li>about 26%. It is less.</li></ul></div>')
        d, rows = built({"a/index.html": ("A", b)})
        self.assertEqual(rows[0]["paras"], ["One number was wrong.", "The count also misread a list."]); self.assertEqual(rows[1]["paras"], ["This page first said: about 26%. It is less."])
        self.assertEqual(cp.problems(d), [])
    def test_summary_line_is_not_a_row_and_its_count_is_checked(self):
        full = '<details class="corr" id="corrections"><summary>Read all {} corrections in full, Dec. 21 to Dec. 23, 2026</summary>' + N1 + N2 + "</details>"
        d, rows = built({"a/index.html": ("A", '<p class="cite">Correction, Dec. 23, 2026: It said 10, not 12.</p>' + full.format("two"))})
        self.assertEqual(len(rows), 2); self.assertEqual(cp.problems(d), [])
        d, rows = built({"a/index.html": ("A", '<p class="cite">Correction, Dec. 23, 2026: It said 10, not 12.</p>' + full.format("three"))})
        self.assertTrue(any("says it has three" in x for x in cp.problems(d)))
    def test_mark_beside_a_line(self):
        mark = "<p>The share is 60%. Corrected Dec. 23, 2026: was 80%.</p>"
        d, rows = built({"a/index.html": ("A", N1 + mark)}); self.assertEqual(len(rows), 1)                  # the notice of that date is on the page
        d, rows = built({"a/index.html": ("A", N2 + mark)}); self.assertEqual(len(rows), 2); self.assertEqual(rows[0]["paras"], ["Corrected Dec. 23, 2026: was 80%."])
        self.assertEqual(cp.problems(d), [])
    def test_update_inside_a_row_without_its_source_labels(self):
        d, rows = built({"a/index.html": ("A", N1 + '<p>No date found. Update Dec 3 2026: NBC 10 reported a delay. <span class=src><a href="#">S12</a> <a href="#">R8</a></span></p>')})
        u = [r for r in rows if r["kind"] == "update"]; self.assertEqual(u[0]["paras"], ["Update Dec 3 2026: NBC 10 reported a delay."]); self.assertEqual(cp.problems(d), [])
    def test_notice_in_a_data_file(self):
        d, rows = built({"a/index.html": ("A", N1)}, {"a/data.json": {"note": "Rows as filed. Corrected Dec. 22, 2026: every payment had been a year early.", "same": "Correction, Dec. 23, 2026: This page said 10. It is 12."}})
        self.assertEqual(len(rows), 2); self.assertEqual(rows[1]["pages"], ["a/data.json"]); self.assertEqual(cp.problems(d), [])
    def test_no_year_is_not_guessed(self):
        with self.assertRaises(SystemExit): built({"a/index.html": ("A", "<p>Corrected Sept 3: both dates were wrong.</p>")})
    def test_stray_words_in_a_box(self):
        with self.assertRaises(SystemExit): built({"a/index.html": ("A", '<div class="corr"><p>We regret the error.</p></div>')})
    # the build must fail if a page carries a dated correction the list does not have
    def test_guard_a_notice_added_after_the_list(self):
        d, rows = built({"a/index.html": ("A", N1)}); add(d, "b/index.html", "B", N2)
        self.assertTrue(any("/b/ carries" in x for x in cp.problems(d)))
        with self.assertRaises(SystemExit): cp.guard(d)
    def test_guard_a_second_notice_of_the_same_day(self):
        d, rows = built({"a/index.html": ("A", N1)}); add(d, "a/index.html", "A", N1 + '<p class="cite">Correction, Dec. 23, 2026: It also said 7. It is 8.</p>')
        self.assertTrue(any("a notice the list does not have" in x for x in cp.problems(d)))
    def test_guard_a_form_the_reader_does_not_know(self):
        d, rows = built({"a/index.html": ("A", N1 + "<p>Erratum, Dec. 20, 2026: the map was upside down.</p>")})
        self.assertTrue(any("Erratum" in x for x in cp.problems(d)))
    def test_guard_a_mention_with_no_notice(self):
        d, rows = built({"a/index.html": ("A", N1 + "<p>The levels were corrected on Dec. 10, 2026.</p>")})
        self.assertTrue(any("mentions a correction" in x for x in cp.problems(d)))
    def test_guard_an_item_added_to_a_box(self):
        b = '<section id=corrections><details><summary><b>Corrected December 23, 2026.</b> What this page said, and what it says now</summary><ul><li>One.</li>{}</ul></details></section>'
        d, rows = built({"a/index.html": ("A", b.format(""))}); add(d, "a/index.html", "A", b.format("<li>Two.</li>"))
        self.assertTrue(any("Two." in x for x in cp.problems(d)))
    def test_guard_a_data_file(self):
        d, rows = built({"a/index.html": ("A", N1)}); (d / "a/x.json").write_text(json.dumps({"n": "Corrected Dec. 19, 2026. This file had two rows twice."}))
        self.assertTrue(any("/a/x.json keeps" in x for x in cp.problems(d)))
    def test_guard_the_count_in_the_opening(self):
        d, rows = built({"a/index.html": ("A", N1 + N2)}); f = d / "corrections/index.html"; f.write_text(f.read_text().replace('data-corrections="2"', 'data-corrections="3"'))
        self.assertTrue(any("says (3, 0)" in x for x in cp.problems(d)))
    def test_a_correction_told_in_brackets_inside_a_row(self):
        b = "<p>No effect on the clock (x-night; this row first said 'later', corrected Dec. 10, 2026). Stands.</p>"
        d, rows = built({"a/index.html": ("A", N1 + b)}); self.assertEqual(len(rows), 2); self.assertEqual(cp.problems(d), [])
        d, rows = built({"a/index.html": ("A", N1)}); add(d, "a/index.html", "A", N1 + b); self.assertTrue(any("inside a row" in x for x in cp.problems(d)))
    def test_a_dated_notice_with_a_full_stop(self):
        d, rows = built({"a/index.html": ("A", '<div class="corr"><p><b>Correction, Dec. 24, 2026.</b> The page said 71%. It is 44 to 59%.</p></div>')})
        self.assertEqual(rows[0]["paras"], ["The page said 71%. It is 44 to 59%."]); self.assertEqual(cp.problems(d), [])
    def test_the_link_goes_to_the_notice_not_to_the_line_above_it(self):
        top = '<p class="cite">Correction, Dec. 23, 2026: This page said 10, not 12.</p><p class="corr"><a href="#corrections">Read all two corrections in full, Dec. 21 to Dec. 23, 2026</a></p>'
        d, rows = built({"a/index.html": ("A", top + '<section class="corr" id="corrections"><h2>Corrections</h2>' + N1 + N2 + "</section>")})
        t = (d / "corrections/index.html").read_text()
        self.assertIn('href="../a/#corrections:~:text=Correction%2C%20Dec.%2023%2C%202026%3A%20This%20page%20said%2010."', t); self.assertEqual(cp.problems(d), [])
        add(d, "a/index.html", "A", t.replace("said 10.", "said 11.")); self.assertTrue(any("links to words" in x for x in cp.problems(d)))
    # quiet.py's short line near the top: a pointer to the foot, never a row
    TOP = '<p class="pointer">Correction, Dec. {}, 2026: This page said 10. The figure is 12. <a href="#corrections">Read {} in full.</a></p>'
    FOOT = '<section class="corr" id="corrections"><h2>Corrections</h2><p>Every correction to this page, in full, newest first.</p>{}</section>'
    def test_a_pointer_is_not_a_row(self):
        for n, words in ((N1, "the correction"), (N1 + N2, "both corrections"), (N1 + N2 + N2.replace("21", "20"), "all three corrections")):
            d, rows = built({"a/index.html": ("A", self.TOP.format(23, words) + self.FOOT.format(n))})
            self.assertEqual(len(rows), n.count("<p")); self.assertEqual(cp.problems(d), []); self.assertNotIn("The figure is 12", (d / "corrections/index.html").read_text())
    def test_a_pointer_with_an_update(self):
        d, rows = built({"a/index.html": ("A", self.TOP.format(23, "the update and the correction") + self.FOOT.format('<p class="cite">Update, Dec. 23, 2026: This page moved to the 2026 roll.</p>' + N1))})
        self.assertEqual(sorted(r["kind"] for r in rows), ["correction", "update"]); self.assertEqual(cp.problems(d), [])
    def test_guard_a_pointer_with_the_wrong_count_day_or_link(self):
        for top, foot, says in ((self.TOP.format(23, "both corrections"), self.FOOT, "points to both corrections"), (self.TOP.format(22, "the correction"), self.FOOT, "of a day with no correction"),
                                (self.TOP.format(23, "the correction"), "{}", "leads nowhere"), (self.TOP.format(23, "the correction") * 2, self.FOOT, "2 short lines")):
            d, rows = built({"a/index.html": ("A", top + foot.format(N1))}); self.assertEqual(len(rows), 1)
            self.assertTrue(any(says in x for x in cp.problems(d)), says)
            with self.assertRaises(SystemExit): cp.guard(d)
    def test_guard_a_pointer_listed_as_a_correction(self):
        top = self.TOP.format(23, "the correction"); d, rows = built({"a/index.html": ("A", top + self.FOOT.format(N1))}); f = d / "corrections/index.html"
        t = f.read_text(); f.write_text(t.replace("This page said 10. It is 12.</p>", "This page said 10. It is 12.</p><p class=\"cxt\">This page said 10. The figure is 12. Read the correction in full.</p>"))
        self.assertTrue(any("listed as a correction" in x for x in cp.problems(d))); self.assertTrue(any("lists a short line" in x for x in cp.problems(d)))


if __name__ == "__main__": unittest.main()
