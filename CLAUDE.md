# on-the-record

providenceontherecord.org. Static site; push = deploy (Vercel serves `site/` from snickeringpeach/on-the-record).
Read first: `SLATE.md` (what runs, what's coming, what each project is missing). Common rules: ~/Projects/START.md.

## Commands
- `./deploy "msg"`: the way to publish. Syncs with GitHub, builds, holds back unreleased downtown-ledger work, commits site/, pushes. From the Cowork shell (no GitHub credentials) it writes ../.deploy/on-the-record.bundle and exits 3; push that bundle from the cloud session. `DRY=1` stops before the push.
- `./deploy` stops if site/ has uncommitted edits (`DISCARD_SITE=1` if they are only an old build) or if commits are waiting unpublished (it lists them; `PUBLISH=<n>` after reading them). `./publish_rent` does the same. `./sync` is retired.
- `./deploy` stops at check_live.py if a page would change that is not named, or would lose a correction line or a not-a-warning box. Name pages: `PAGES="311/ inside-the-line/" ./deploy "msg"` (`downtown-ledger/*` for a section; `LOSE="page/"` where a loss is meant). If live is right, fix the source instead.
- This repository is public. Drafts and PDFs that are not for the public stay untracked (on Liam's Mac a pre-commit hook refuses new files under `drafts/` and `tableau/`; `DRAFTS_OK=1` lets one through).
- `python3 housing.py`, `python3 compare.py`: the Housing page and Off the Roll's Providence–Boston page.

## Rules
- Every number on the site traces to a public record named where it's used. Models are labeled MODEL.
- Off the Roll reads products from ../records; the build stops if ../untaxed disagrees.
- Corrections are dated and kept in full on the page they correct, with a dated line near the top. Off the Roll and the Replays index carry the full list at the foot (branch site-five); Housing folds it under the line.
- `/corrections/` lists every correction and update notice on the site. The build gathers it from the notices on the built pages (`corrections_page.py`; nothing is typed there) and stops if a page or data file carries a dated correction the list lacks. A notice with no year, or one that says who found the error in new words, stops the build until it is entered in `YEARS` or `FOUND` there. Branch corrections-page; `FOOT_APPROVED` in build.py is False until Liam has read the new footer.
- `data/coming-up.json` is refreshed every Monday (dates: C = a source states it, L = likely).
- Pieces for the Substack live in ../civic-writing, not here.
