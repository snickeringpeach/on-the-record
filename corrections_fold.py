"""Long lists of correction notices, folded so a phone reader reaches the headline: the latest in a sentence or two, always in view,
and every notice in full, word for word and dated, one tap below it. Plain <details>, so no script is needed; it prints open.
The box is class corr, which check_live.py and old_values.py read as a corrections list. Used by Housing (Dec 23 2026).
foot() is the other form (branch site-five, Dec 24 2026, from the design audit): the headline comes first, one dated line under the byline
states the latest correction, and every notice stands open at the foot of the page. Used by Off the Roll, Housing and the rent pages."""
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


def foot(short, notices):
    """The same two arguments as fold(). Returns (line, foot): the line goes under the byline, the foot before </main>.
    The line and the link keep the words fold() gave them, so check_live.py sees no correction line lost when a page moves from one form to the other.
    Every notice is in the foot as it was written: nothing is folded and nothing is shortened."""
    first, n, when = _when(notices)
    line = (P + f'Correction, {first}: <span style="color:var(--ink)">{short}</span></p>'
            '<p class="cite corr" style="border-left:3px solid var(--record);padding-left:10px;margin-top:-16px">'
            f'<a href="#corrections">Read all {n} corrections in full, {when}</a></p>')
    end = ('<section class="corr" id="corrections"><h2>Corrections</h2>'
           f'<p>Every correction to this page, in full, newest first.</p>' + "".join(notices) + '</section>')
    return line, end
