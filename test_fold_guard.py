#!/usr/bin/env python3
"""Tests for fold_guard.py, on made-up projects in a temporary folder. Run: python3 test_fold_guard.py"""
import contextlib, io, os, pathlib, re, subprocess, tempfile, unittest
import fold_guard as fg

HERE = pathlib.Path(__file__).resolve().parent


def git(d, *a):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_CONFIG_GLOBAL": "/dev/null"}
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=d, check=True, capture_output=True, env=env)


def put(root, rel, text="x"):
    p = root / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text); return p


class Guard(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        root = pathlib.Path(t.name).resolve()
        self.here, self.sib = root / "umbrella", root / "alpha"
        for d in (self.here, self.sib): d.mkdir(); git(d, "init", "-q", "-b", "main")
        put(self.sib, "site/index.html"); put(self.sib, ".gitignore", "site/secret/\nsite/old.html\n.DS_Store\n")
        git(self.sib, "add", "."); git(self.sib, "commit", "-qm", "a")
        put(self.here, "site/alpha/index.html"); put(self.here, "site/alpha/old.html", "live")
        put(self.here, ".gitignore", ".DS_Store\n")
        self.release()

    def release(self):
        git(self.here, "add", "-A"); git(self.here, "commit", "-qm", "site"); git(self.here, "update-ref", "refs/remotes/origin/main", "HEAD")

    def run_guard(self, sources=None):
        return fg.check(self.here, sources or fg.sources(self.here, "alpha"))

    def stops(self, *names, **k):
        with self.assertRaises(SystemExit) as c: self.run_guard(**k)
        self.assertIsInstance(c.exception.code, str)      # a message, so exit status 1
        for n in names: self.assertIn(n, c.exception.code)
        return c.exception.code

    def test_all_committed_passes(self): self.assertEqual(self.run_guard(), set())

    def test_new_ignored_page_stops_and_is_named(self):
        put(self.sib, "site/secret/a.html", "PRIVATE WORDS"); put(self.sib, "site/secret/b.png")
        m = self.stops("site/alpha/secret/a.html", "site/alpha/secret/b.png")
        self.assertNotIn("PRIVATE WORDS", m); self.assertNotIn("index.html", m)

    def test_new_untracked_page_stops(self):
        put(self.sib, "site/draft.html"); self.stops("site/alpha/draft.html")

    def test_staged_but_not_committed_stops(self):
        put(self.sib, "site/draft.html"); git(self.sib, "add", "."); self.stops("site/alpha/draft.html")

    def test_committed_but_never_live_passes(self):
        put(self.sib, "site/new.html"); git(self.sib, "add", "."); git(self.sib, "commit", "-qm", "b")
        self.assertEqual(self.run_guard(), set())

    def test_uncommitted_edit_of_a_page_not_live_stops(self):
        put(self.sib, "site/new.html"); git(self.sib, "add", "."); git(self.sib, "commit", "-qm", "b")
        put(self.sib, "site/new.html", "edited"); self.stops("site/alpha/new.html")

    def test_live_ignored_page_passes_and_is_watched(self):
        put(self.sib, "site/old.html", "live"); self.assertEqual(self.run_guard(), {"site/alpha/old.html"})

    def test_uncommitted_edit_of_a_live_page_is_watched(self):
        put(self.sib, "site/index.html", "edited"); self.assertEqual(self.run_guard(), {"site/alpha/index.html"})

    def test_page_taken_down_stops_again(self):
        put(self.sib, "site/old.html"); (self.here / "site/alpha/old.html").unlink(); self.release()
        self.stops("site/alpha/old.html")

    def test_only_origin_main_counts_as_live(self):
        put(self.sib, "site/secret/a.html"); put(self.here, "site/alpha/secret/a.html")
        git(self.here, "add", "-A"); git(self.here, "commit", "-qm", "not pushed"); self.stops("site/alpha/secret/a.html")

    def test_allow_list_is_exact(self):
        put(self.sib, "site/secret/a.html"); put(self.sib, "site/secret/ab.html")
        put(self.here, fg.ALLOW, "# yes, Jan 1\nsite/alpha/secret/a.html\n"); self.release()
        m = self.stops("site/alpha/secret/ab.html"); self.assertNotIn("secret/a.html", m)

    def test_allow_list_folder_or_wildcard_lets_nothing_through(self):
        put(self.sib, "site/secret/a.html"); put(self.here, fg.ALLOW, "site/alpha/secret/\nsite/alpha/*\n"); self.release()
        self.stops("site/alpha/secret/a.html")

    def test_allow_list_must_be_committed(self):
        put(self.sib, "site/secret/a.html"); put(self.here, fg.ALLOW, "site/alpha/secret/a.html\n")
        self.stops("site/alpha/secret/a.html")

    def test_held_names_are_skipped_and_stay_held(self):
        for h in fg.HELD: put(self.sib, f"site/deep/{h}/x.html")
        self.assertEqual(self.run_guard(), set())
        self.assertEqual(fg.HELD, {"index-branch.html", "upper-bay-sensors"})
        self.assertEqual(fg.skip_held("", ["index.html", *fg.HELD]), sorted(fg.HELD))

    def test_file_this_repo_ignores_is_no_reason_to_stop(self):
        put(self.sib, "site/.DS_Store"); self.assertEqual(self.run_guard(), set())

    def test_link_into_an_uncommitted_folder_stops(self):
        put(self.sib, "work/a.html"); (self.sib / "site/link").symlink_to("../work"); (self.sib / "site/one.html").symlink_to("../work/a.html")
        git(self.sib, "add", "site"); git(self.sib, "commit", "-qm", "links")
        self.stops("site/alpha/link/a.html", "site/alpha/one.html")

    def test_name_with_spaces_and_accents(self):
        put(self.sib, "site/caf\u00e9 one.html"); git(self.sib, "add", "."); git(self.sib, "commit", "-qm", "c")
        self.assertEqual(self.run_guard(), set())
        put(self.sib, "site/d\u00e9j\u00e0 vu.html"); self.stops("vu.html")

    def test_photos_source_is_checked(self):
        put(self.sib, "data/photos/p.jpg"); self.stops("site/alpha/photos/p.jpg", sources=[(self.sib / "data/photos", "alpha/photos")])

    def test_photos_go_with_downtown_ledger_only(self):
        put(self.here.parent, "downtown-ledger/data/photos/p.jpg"); put(self.sib, "data/photos/p.jpg")
        self.assertEqual([d for _, d in fg.sources(self.here, "downtown-ledger")], ["downtown-ledger", "downtown-ledger/photos"])
        self.assertEqual([d for _, d in fg.sources(self.here, "alpha")], ["alpha"])

    def test_sibling_that_is_not_a_repo_stops(self):
        put(self.here.parent, "beta/site/index.html"); self.stops("beta", sources=fg.sources(self.here, "beta"))

    def test_no_origin_main_stops(self):
        git(self.here, "update-ref", "-d", "refs/remotes/origin/main"); self.stops("origin/main")

    def test_copy_without_git_is_not_guarded_but_says_so(self):
        (self.here / ".git").rename(self.here.parent / "moved"); put(self.sib, "site/secret/a.html"); err = io.StringIO()
        with contextlib.redirect_stderr(err): self.assertEqual(self.run_guard(), set())
        self.assertIn("not a git checkout", err.getvalue())

    def test_warning_only_when_the_live_file_changed(self):
        p = "site/alpha/old.html"; err = io.StringIO()
        with contextlib.redirect_stderr(err): self.assertEqual(fg.warn_changed(self.here, {p}), [])
        self.assertEqual(err.getvalue(), "")
        put(self.here, p, "new words")
        with contextlib.redirect_stderr(err): self.assertEqual(fg.warn_changed(self.here, {p}), [p])
        self.assertIn(p, err.getvalue()); self.assertNotIn("new words", err.getvalue())

    def test_build_checks_before_it_clears_site_and_folds_only_what_was_checked(self):
        b = (HERE / "build.py").read_text()
        self.assertLess(b.index("fold_guard.check("), b.index("shutil.rmtree(SITE)"))
        self.assertLess(b.index("shutil.rmtree(SITE)"), b.index("fold_guard.warn_changed("))
        self.assertIn("for _args in FOLDS: fold(*_args)", b); self.assertEqual(len(re.findall(r"(?<![\w.])fold\(", b)), 2)


if __name__ == "__main__": unittest.main()
