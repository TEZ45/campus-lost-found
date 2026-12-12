# M10: claim history HTML pagination

Date: 2026-12-12

Base: 11add130272ad72d1a1723c480a37a2cc2e25223

Branch: fix/m10-html-history-pagination

## Problem and change

The history API was paginated, but the claim detail template still iterated over
claim.history.all. Long histories therefore loaded and rendered every event.
This is the HTML integration gap recorded as M10 PARTIAL in the earlier
[reviewer evidence PR #10](https://github.com/TEZ45/campus-lost-found/pull/10).

The Django claim detail now paginates its own history queryset before rendering.
It shows a record range and uses the existing Previous/Next navigation component.
The default is 20 records per page; page_size accepts positive integers up to
100. Invalid or nonpositive sizes fall back to 20. Navigation preserves the
effective page size. Nonnumeric page numbers show the first page; nonpositive
or out-of-range page numbers show the last page, matching the project's other
HTML lists. Empty history displays 'No history recorded.'

Ordering is newest first, with descending primary key as the tie-breaker for
identical timestamps. Authorization runs before any history count or row query.
The claimant and authorized service staff retain access; unrelated users and
administrators without service authorization cannot read the history.

This fixes the Django HTML page in this repository. It does not require the
server-rendered template to fetch its own JSON API. The existing API contract
is unchanged; any separately developed frontend still needs its own integration review.

## Regression checks

The new tests/test_claim_history_html.py contains 20 executed cases:

| Area | Cases | Checked behavior |
| --- | --- | --- |
| Navigation | 1 | Follow the rendered Next/Previous links; no missing/repeated entries; stable timestamp/ID ordering; exclude other claims and report-only events |
| Database bounds | 6 | Default/custom/capped/invalid sizes; one bounded row SELECT with LIMIT; rendered rows match the selected page |
| Invalid page numbers | 4 | Safe fallback using the existing HTML pagination convention |
| Empty history | 1 | Clear empty state without navigation links |
| Role authorization | 7 | Claimant and service staff allowed; anonymous users redirected; owner/other/admin denied before history reads |
| Missing claim | 1 | 404 without a history read |

The navigation regression failed against the old view because no page object
was supplied. After the change, all 20 cases passed. The related HTML/API,
access-control and security selection passed 134 cases. The full local run
passed **960 tests with 9 service-dependent skips and no failures**. The console
reports 207.69 seconds. These results use SQLite and LocMem, and are specific to
this independent fix branch. The seven extra reviewer cases in PR #10 are not
part of this branch's base or count.

Ruff, Django system checks and migration drift checks passed after sorting the
new test module's imports. There is no model migration in this change. Full
execution logs and JUnit are in evidence/m10/.

## Actual browser verification

Microsoft Edge 159.0.4402.55 ran in headless mode against the real Django WSGI
application. Verification used an isolated SQLite backup of the fictional local
demo. Existing claimant/staff/other-user sessions were supplied to separate
browser contexts; the sign-in form itself was not part of this check. No history
or business record was inserted into the original demo database.

CLM-000001 has nine history entries. With page_size=2, Edge followed the actual
Next links through all five HTML pages. All nine rows were distinct and the
action order matched the database. Previous returned from page 5 to page 4.
The staff's second-page request returned 200; the unrelated user's second-page
request returned 403 without private evidence. An anonymous request redirected
to sign-in with HTTP 302.

The screenshots below are actual browser captures. The JSON evidence includes
every rendered row and navigation result. The temporary server's port is an
execution detail; use the normal local server for your own reproduction.

![First history page](evidence/m10/browser/history-page-1.png)

![Second history page with Previous and Next](evidence/m10/browser/history-page-2.png)

![Last history page](evidence/m10/browser/history-page-last.png)

![Unrelated user denied access](evidence/m10/browser/history-other-denied.png)

## Result and reproduction

M10 is **PASS for the repaired Django HTML page** under the regression and
isolated-browser conditions above. The PARTIAL row in the earlier report
describes the older source; this follow-up supplies the missing page evidence.
Team review and merging remain separate steps. This result makes no new
deployment-load, physical-handover or unrelated-frontend acceptance claim.

From the repository root:

~~~powershell
$env:APP_ENV = 'test'
$env:DB_ENGINE = 'sqlite'
$env:TEST_REQUEST_LIMITS_BACKEND = 'locmem'
.\.venv\Scripts\python.exe -m pytest tests/test_claim_history_html.py -q --tb=short
~~~

For a visual check, start the normal local demo, sign in as demo_owner or
demo_staff, and open http://127.0.0.1:8000/claim/1/?page_size=2. Check all five
pages, the last-page controls and Previous navigation. Repeat the second-page
URL as demo_other to confirm the denial. Use actual claim IDs if the demo data
differs. Keep the demo database and account credentials out of the commit.
