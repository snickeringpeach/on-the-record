"""Pages this Mac's folders would take back (branch site-one, Dec 24 2026). HOLD_LIVE=1 python3 build.py keeps, from origin/main as fetched:
  inside-the-line/   every file, byte for byte. ~/Projects/inside-the-line/site is older than the live flood pages.
  311/               the front page and its three data files, with the live day's counts; only the footer's sentence is brought up to date.
The home page's 311 figures are then read from the held files, so the two pages agree. Without HOLD_LIVE nothing here runs."""
import json, os, pathlib, subprocess
ON = bool(os.environ.get("HOLD_LIVE"))
HERE = pathlib.Path(__file__).resolve().parent
OLD = "Corrections go at the top of the page they correct, dated."
NEW = "Every correction is dated and kept in full on the page it corrects, with a dated line near the top."


def _git(*a): return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, check=True).stdout


def _put(site, folder, only=None):
    rows = [r.split("\t", 1)[1] for r in _git("ls-tree", "-r", "-z", "origin/main", folder).decode().split("\0") if r]
    if not rows: raise SystemExit(f"build stopped (hold_live.py): origin/main has no {folder}")
    for p in rows:
        if only and p not in only: continue
        f = site / p[len("site/"):]; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(_git("cat-file", "blob", "origin/main:" + p))
    return {p[len("site/"):] for p in rows}


def flood(site):
    if not ON: return
    keep = _put(site, "site/inside-the-line")
    for f in [f for f in (site / "inside-the-line").rglob("*") if f.is_file()]:
        if f.relative_to(site).as_posix() not in keep and f.name != ".DS_Store": f.unlink()


def front311(site, fz):
    """returns the numbers the home page uses"""
    if not ON: return fz
    _put(site, "site/311", {"site/311/index.html", "site/311/data/case-types.json", "site/311/data/origins-ytd.json", "site/311/data/boston-tracts.json"})
    f = site / "311/index.html"; t = f.read_text()
    if t.count(OLD) + t.count(NEW) != 1: raise SystemExit("build stopped (hold_live.py): the live 311 page's footer is not as expected")
    f.write_text(t.replace(OLD, NEW))
    c = {o["label"] or "(blank)": o["count"] for o in json.load(open(site / "311/data/origins-ytd.json"))["origins_ytd"]}
    return dict(total=sum(c.values()), web=c.get("Web", 0), guest=c.get("Guest Support", 0), types=len(json.load(open(site / "311/data/case-types.json"))))
