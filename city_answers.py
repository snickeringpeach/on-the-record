"""What the City had answered and the pages did not say (branch city-answers, Dec 26 2026; plan/cold65/city-answers/README.md): the day these
corrections carry, the notices, and the City's words. plan/cold65/city-answers/publish.sh sets DAY to the day it goes out.
The answers are Carl Grondin's emails of Oct. 7 and Oct. 30, 2026, to questions put on the record, and the City's records-portal messages of
Dec. 14 and Dec. 15. A quotation here is exact: test_city_answers.py holds the same words."""
DAY = "Dec. 26, 2026"
UPDATED = "UPDATED " + DAY.upper()
NOTE = '<p class="cite" style="border-left:3px solid var(--record);padding-left:10px">Correction, ' + DAY + ": %s</p>"

ROLL = NOTE % ("This page said it had not been reported whether any of CharterCARE&#8217;s back taxes had been paid, and its Dec. 23 correction said no report found says any payment had been made. "
    "The City had already answered, and the mistake was this site&#8217;s. Carl Grondin, press secretary to Mayor Brett Smiley, said on Oct. 7 that the City received and processed the first payment, $218,937, on Oct. 1. "
    "The page also left out two more of his answers: on Oct. 7, that the City intends to make a payment agreement with the hospital&#8217;s new owner, and on Oct. 30, that the hospital would not be billed for the 2026 tax year. All three are on the page now.")
# Boston and Asked and paid carry the same notice: one row on /corrections/
NO_PAYMENT = NOTE % ("This page said no payment from Roger Williams Medical Center had been found. The City had reported one, and the mistake was this site&#8217;s: on Oct. 7 it said it had received the first $218,937 of the back taxes on Oct. 1. "
    "That is not a payment in lieu of taxes, which is what this page counts. None of those has been reported.")
FRONT = NOTE % ("Under &#8220;Records requested,&#8221; this page said I had asked the City to waive its fees on two requests, and did not say that it had answered. It had, and the mistake was this site&#8217;s. "
    "The City declined both, on Dec. 14 (26-2499) and Dec. 15 (26-2577). I have since narrowed both requests. Nothing has been released.")
FRONT_SHORT = "This page said I had asked the City to waive its fees on two records requests, and left out its answer. It declined both, on Dec. 14 and Dec. 15."
VOTE = NOTE % ("This page said I had asked the City to waive its fee for the call-center counts (26-2577), and did not say that it had answered. It had, and the mistake was this site&#8217;s. "
    "On Dec. 15 the City declined, and wrote that it does not keep one of the four things I asked for.")

EXEMPT = ("Carl Grondin, press secretary to Mayor Brett Smiley, said on Oct. 30, 2026, that 825 Chalkstone Ave., the lot that carried the bill, is exempt for the 2026 tax year and will not be billed, "
    "&#8220;despite the change in ownership occurring after December 31, 2025.&#8221; His answer gives no reason, and no City record found gives one or the date the exemption began. ")
REPORTS = ("Carl Grondin, press secretary to Mayor Brett Smiley, said on Oct. 7, 2026, that the City had taken no enforcement action against owners who had not filed annual reports. "
    "He said the City Council enforces the ordinance, and that some older agreements do not call for annual reports or give a basis for action. ")
def open_items(golocal): return (
    "<li>The terms of any payment in lieu of taxes from Roger Williams Medical Center&#8217;s new nonprofit owner, Centurion. Grondin said on Oct. 7, 2026, that the City had discussed negotiating one and "
    "&#8220;intends to enter into an agreement with them like they do with other major non-profit tax exempt institutions.&#8221; No signed agreement has been reported.</li>"
    "<li>Why the City lists the hospital as exempt, and from what date.</li>"
    f'<li>How much of the hospital&#8217;s back taxes has been paid since the first payment. <a href="{golocal}">A published account</a> says CharterCARE will make 17 payments of $218,937 over four years beginning Oct. 1, 2026, about '
    "$3.7 million of the $10.29 million owed for 2024 and 2025. Grondin said on Oct. 7 that the City received and processed the first on Oct. 1.</li>")

REQ_2499 = ("Not released. The City estimated a $30 fee on Oct. 22 and on Dec. 14 declined to waive it. The same day I narrowed the request to the signed contract for the PVD311 system and its amendments, as far as they can be produced without charge.")
_2577 = ("The City estimated a $30 fee on Oct. 16 and on Dec. 15 declined to waive it. It also wrote that one of the four things I asked for, any report or dashboard for City staff on call volume, wait times or abandoned calls, "
    "is &#8220;not information maintained by the City.&#8221; On Dec. 22 I narrowed the request to monthly counts of calls offered, answered and abandoned since Jan. 1, 2025")
REQ_2577 = "Not released. " + _2577 + ", and withdrew the rest."
VOTE_ROW = "The call-center counts (26-2577) are not released. " + _2577 + ". Whether the City counts the calls that drop is not known yet."
OLD_2499 = "Not released. The City estimated a $30 fee on Oct. 22; I asked it to waive the fee on Nov. 20 and again on Dec. 8."
OLD_2577 = "Not released. The City estimated a $30 fee on Oct. 16; I asked it to waive the fee on Nov. 20 and again on Dec. 8."

# Providence and Boston counted the same way: fiscal 2025 cash over exempt value on the roll, (exempt value, cash, how many). Every private college, hospital, health center,
# school and cultural institution over $15 million, paying or not. From the raw rolls and Boston's recap: plan/cold65/city-answers/recount_boston.py, which prints these.
ALIKE = {"pvd": {'all': (5034973200, 14163500, 12), 'less': (3163478400, 3063500, 11), 'hospitals': (1440974600, 1100000, 2), 'colleges': (1408402500, 1963500, 3)}, "bos": {'all': (30157507406, 35521742, 70), 'less': (26470281507, 28646737, 69), 'hospitals': (12772148578, 19804750, 16), 'colleges': (15032088530, 15310341, 20)}}
