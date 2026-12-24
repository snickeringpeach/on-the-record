"""Long lists of correction notices, folded so a phone reader reaches the headline: the latest in a sentence or two, always in view,
and every notice in full, word for word and dated, one tap below it. Plain <details>, so no script is needed; it prints open.
The box is class corr, which check_live.py and old_values.py read as a corrections list. Used by Housing (Dec 23 2026).
foot() is the other form (Dec 24 2026): every notice stands open at the foot of the page, and quiet.py writes one dated line near the top that points to it. Used by Off the Roll, Housing and the rent pages; quiet.py gives the same foot to the others."""
import datetime, html, re

P = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">'
WORDS = "no one two three four five six seven eight nine ten".split()


def _date(t):
    m = re.match(r"Correction, ([A-Z][a-z]+)\.? (\d+), (\d{4}):", t)
    if not m: raise SystemExit(f"corrections_fold.py: a notice does not open with its date: {t[:80]}")
    return datetime.datetime.strptime(f"{m[1][:3]} {m[2]} {m[3]}", "%b %d %Y").date()


def fold(short, notices):
    """short: the latest correction in a sentence or two, without its date. notices: every correction in full, newest first."""
    plain = lambda n: html.unescape(re.sub(r"<[^>]+>", "", n))
    d = [_date(plain(n)) for n in notices]
    if d != sorted(d, reverse=True): raise SystemExit(f"corrections_fold.py: corrections are not newest first: {d}")
    say = lambda x: f"{x:%b}. {x.day}, {x.year}".replace("May.", "May")
    n = WORDS[len(d)] if len(d) < 11 else str(len(d))
    when = f"{say(d[-1])[:-6] if d[0].year == d[-1].year else say(d[-1])} to {say(d[0])}" if d[0] != d[-1] else say(d[0])
    return (P + f'Correction, {say(d[0])}: <span style="color:var(--ink)">{short}</span></p>'
            '<details class="corr" id="corrections" style="border-left:3px solid var(--record);padding-left:10px;margin-top:-16px">'
            '<style>@media print{#corrections::details-content{content-visibility:visible;height:auto}}</style>'
            f'<summary>Read all {n} corrections in full, {when}</summary>' + "".join(notices) + '</details>')


def _when(notices):
    plain = lambda n: html.unescape(re.sub(r"<[^>]+>", "", n))
    d = [_date(plain(n)) for n in notices]
    if d != sorted(d, reverse=True): raise SystemExit(f"corrections_fold.py: corrections are not newest first: {d}")
    say = lambda x: f"{x:%b}. {x.day}, {x.year}".replace("May.", "May")
    n = WORDS[len(d)] if len(d) < 11 else str(len(d))
    when = f"{say(d[-1])[:-6] if d[0].year == d[-1].year else say(d[-1])} to {say(d[0])}" if d[0] != d[-1] else say(d[0])
    return say(d[0]), n, when


def foot(notices):
    """Every notice in full, newest first, for the foot of the page (before </main>), as it was written: nothing folded, nothing shortened.
    The one line near the top that points here is written by quiet.py."""
    _when(notices)      # stops if they are not newest first
    return ('<section class="corr" id="corrections"><h2>Corrections</h2>'
            f'<p>Every correction to this page, in full, newest first.</p>' + "".join(notices) + '</section>')
