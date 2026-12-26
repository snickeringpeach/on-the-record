"""Stops build.py before it publishes a sibling project's page that nobody released.

fold() copies a sibling's site/ folder whole, so a git-ignored or uncommitted page there would go out with the next build
(three did on Dec 14 2026). check() runs before site/ is touched. A file that is not in its own project's last commit may be
copied only if it is already in origin/main's site/, or is named in data/fold-allow.txt. Anything else stops the build, by name.
A file already live whose built copy changed is a warning (warn_changed), not a stop. Tests: test_fold_guard.py, made-up folders.
Not covered: files the other modules copy by name (rings.py, housing.py and so on); those names are in this repository's code.
"""
import hashlib, os, pathlib, subprocess, sys, unicodedata

# Names that must not go out, wherever they turn up. Take one off only on Liam's yes to publish it.
HELD = {"index-branch.html", "upper-bay-sensors"}
# Taken down, and not to come back out of an old sibling folder: (section, folder in its site/), why. A build that finds one stops.
DOWN = {("downtown-ledger", "streets"): "the street pages were taken down on Dec 26 2026, on Liam's word: they printed business listings nobody had checked"}
ALLOW = "data/fold-allow.txt"      # exact paths, one a line, read from the last commit


def sources(here, slug, src_dir=None):
    """the folders fold() copies for a section, and where each lands under site/"""
    home = here.parent / (src_dir or slug)
    out = [(home / "site", slug)]
    if slug == "downtown-ledger" and (home / "data/photos").exists(): out.append((home / "data/photos", slug + "/photos"))
    return out


def skip_held(d, names):
    """for shutil.copytree(ignore=...)"""
    return sorted(n for n in names if n in HELD)


def _git(d, *a, stdin=None, ok=(0,)):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(["git", "--no-optional-locks", "-C", str(d), *a], input=stdin, capture_output=True, env=env)
    if r.returncode not in ok:
        sys.exit(f"build stopped: git could not read {a[-1] if 'origin/main' in a else pathlib.Path(d).parent.name + '/' + pathlib.Path(d).name}"
                 f" ({' '.join(a[:1])}), so there is no telling what is released. site/ was not touched.\n{r.stderr.decode(errors='replace').strip()}")
    return [x.decode("utf-8", "surrogateescape") for x in r.stdout.split(b"\0") if x]


_nfc = lambda s: unicodedata.normalize("NFC", s)       # macOS can hand back an accented name in another form than git holds


def _tree(d, *a):
    """path -> (mode, blob id)"""
    out = {}
    for row in _git(d, "ls-tree", "-r", "-z", *a):
        meta, p = row.split("\t", 1); mode, _, sha = meta.split(); out[_nfc(p)] = (mode, sha)
    return out


def _live(here): return _tree(here, "origin/main", "site")


def check(here, sources):
    """Stop, naming the files, if a copy would publish something unreleased. Returns the site/ paths to watch: already live
    or allowed, but not as their own project last committed them."""
    for src, dst in sources:
        for (slug, name), why in DOWN.items():
            if dst == slug and (src / name).exists(): sys.exit(f"build stopped: {src / name} is there, and {why}. site/ was not touched. Build ../{slug} again from its newest commit.")
    if not (here / ".git").exists():
        print("fold guard: not a git checkout, so nothing can be pushed from here; not checked", file=sys.stderr); return set()
    live, loose = _live(here), {}
    for src, dst in sources:
        done = {p for p, (mode, _) in _tree(src, "HEAD").items() if mode != "120000"}      # a link's target is not in the commit
        done -= {_nfc(p) for p in _git(src, "diff", "--name-only", "--relative", "-z", "HEAD", "--", ".")}
        for d, dirs, files in os.walk(src, followlinks=True):                               # copytree follows links too
            dirs[:] = [x for x in dirs if x not in HELD]
            for f in files:
                rel = _nfc((pathlib.Path(d) / f).relative_to(src).as_posix())
                if f not in HELD and rel not in done: loose[f"site/{dst}/{rel}"] = True
    if loose:       # what this repository ignores (.DS_Store) cannot be committed here
        for p in _git(here, "check-ignore", "-z", "--stdin", stdin="\0".join(loose).encode("utf-8", "surrogateescape"), ok=(0, 1)): loose.pop(p, None)
    allowed = set()
    if _git(here, "ls-tree", "-z", "HEAD", ALLOW):
        text = "".join(_git(here, "show", "HEAD:" + ALLOW))
        allowed = {_nfc(x.strip()) for x in text.splitlines() if x.strip() and not x.startswith("#")}
    bad = sorted(p for p in loose if p not in live and p not in allowed)
    if bad:
        sys.exit(f"build stopped: {len(bad)} file(s) would be published that their own project ignores or has not committed, and that are not on the site now:\n"
                 + "".join(f"  {p}\n" for p in bad)
                 + f"site/ was not touched. To publish one, on Liam's yes: commit it in its own project, or add its line above to {ALLOW} and commit that. "
                   "Otherwise move it out of that project's site/ folder.")
    return set(loose)


def warn_changed(here, watched):
    """After the build: name the watched files whose built copy differs from the live one. To stderr; the scripts keep only stdout's last line."""
    live = _live(here) if watched else {}
    out = []
    for p in sorted(watched):
        f = here / p
        if not f.is_file(): continue
        b = f.read_bytes()
        if hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() != live.get(p, ("", ""))[1]: out.append(p)
    if out:
        print(f"fold guard, warning: {len(out)} file(s) their own project ignores or has not committed differ from the live copy:", file=sys.stderr)
        for p in out: print("  " + p, file=sys.stderr)
    return out
