"""What a shared link shows, for the pages build.py folds in from sibling projects (Dec 23 2026).

tags(t, rel): a canonical address with og:url, an og:title from the page's own <title>, and the site's icon as og:image, each only
where the page has none. titled(t, rel): a <title> for the two section homes, whose own says nothing about the site or the place.
Nothing a reader sees on the page changes. Descriptions are not written here: they need a person's words."""
import re

SITE = "https://providenceontherecord.org/"
IMAGE = f'<meta property="og:image" content="{SITE}icon-512.png">'
TITLES = {"downtown-ledger/index.html": ("Ledger - Downtown Ledger", "Downtown Ledger: what downtown Providence has and lacks"),
          "inside-the-line/index.html": ("Inside the Line", "Inside the Line: what the Fox Point Hurricane Barrier protects")}


def address(rel):
    """the page's own address, from its path under site/"""
    return SITE + (rel[:-len("index.html")] if rel == "index.html" or rel.endswith("/index.html") else rel)


def tags(t, rel):
    head = t[:t.index("</head>")]
    has = lambda name: re.search(r'<meta[^>]*property=["\']?' + name + r'["\'\s>]', head)
    out = ""
    if not re.search(r'<link[^>]*rel=["\']?canonical\b', head):
        out += f'<link rel="canonical" href="{address(rel)}">'
        if not has("og:url"): out += f'<meta property="og:url" content="{address(rel)}">'
    title = re.search(r"<title>(.*?)</title>", head, re.S)
    if title and not has("og:title"): out += f'<meta property="og:title" content="{title[1].strip().replace(chr(34), "&quot;")}">'
    if not has("og:image"): out += IMAGE
    return out


def titled(t, rel):
    old, new = TITLES.get(rel, ("", ""))
    return t.replace(f"<title>{old}</title>", f"<title>{new}</title>", 1) if new else t
