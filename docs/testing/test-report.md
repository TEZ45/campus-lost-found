# Reviewer test report

Date: 2026-12-12

Base source revision: 11add130272ad72d1a1723c480a37a2cc2e25223

Local branch: testing/reviewer-acceptance-20261212

## Result

The existing suite completed with 940 passed and 9 skipped. After adding seven
reviewer cases, the full run completed with **947 passed, 9 skipped, 0 failures
and 0 errors**. Pytest's console summary reports 184.08 seconds. The JUnit suite
timer reports 182.401 seconds and the subprocess took 186.78 seconds.
These timers cover different execution boundaries and do not measure request latency.

The focused seven-case run passed. The reviewer's own PowerShell screenshot
independently shows 7 passed in 28.95 seconds. Django checks, migration checks
and Ruff also passed.

The manual register contains **nine PASS rows (M01-M09) and one PARTIAL row
(M10)**. Two history API pages pass the observed pagination checks. HTML history
pagination remains an open integration task. This report does not claim full
team, deployment or performance acceptance.

## Environment and reproducibility

Python 3.13.5, Django 6.1.3, Django REST Framework 3.18.3, pytest 9.2.0,
pytest-django 4.14.0, uv 0.13.9, Windows and SQLite. Development dependencies
were installed from the frozen uv.lock. Automated runs used APP_ENV=test and
LocMem request counters, with isolated test databases and temporary media.
Browser checks used the local development application and fictional demo records.
The tester field and exact browser product/version remain unrecorded.

| Evidence | Contents |
| --- | --- |
| [final.xml](evidence/final.xml), [final.txt](evidence/final.txt), [final-run.json](evidence/final-run.json) | Full execution after adding reviewer tests |
| [baseline.xml](evidence/baseline.xml), [baseline.txt](evidence/baseline.txt), [baseline-run.json](evidence/baseline-run.json) | Existing-suite baseline |
| [reviewer.xml](evidence/reviewer.xml), [reviewer.txt](evidence/reviewer.txt), [reviewer-run.json](evidence/reviewer-run.json) | Seven added checks |
| [checks-run.json](evidence/checks-run.json) and per-check text logs | Django, fresh migrations, drift/status and Ruff |
| [environment.json](evidence/environment.json) | Versions, revision, scope and reviewer-test SHA-256 |
| [manual-results.csv](manual-results.csv) | Actual manual observations and every screenshot/snapshot path |

## Acceptance mapping

| Check | Automated evidence | Manual evidence and scope |
| --- | --- | --- |
| A1: exclusive reservation | Concurrent approvals and dispute-held reservation checks passed. | M04 passed for the dispute self-loop and unavailable competing approval; simultaneous requests were tested by automation. |
| A2: evidence and access | Evidence transitions, HTML/API dispute resubmission and access checks passed. | M03-M05 passed; successful attachment downloads are user-reported, and the unrelated-user denial has a screenshot. |
| A3: competing actions | Concurrent start/withdrawal/closure and ongoing-handover guards passed. | M06 shows the synthetic handover flow; no manual concurrent-action or physical-custody rehearsal was performed. |
| A4: status recovery | Saved/not-saved HTTP response-loss fault models, safe interruption and duplicate checks passed. | M06-M07 show saved state and one completion record; real browser packet loss and safe physical interruption were not rehearsed. |
| A5: completion and notices | Completion survives failed delivery; event retry creates one notice. | M07-M08 passed for linked states, batch delivery, deduplication and navigation; the ten-second target was not measured. |
| A6: reports and search | Publication, filters, access and retained HTML input checks passed. | M01-M02 and M09 passed for visibility, combined search and invalid-image rejection with retained fields. |

## Added reviewer cases

| Executed case | Variants | Result |
| --- | --- | --- |
| test_a2_dispute_resubmission_keeps_state_and_exclusive_reservation | HTML and API | 2 passed |
| test_a6_invalid_report_retains_other_fields_in_html | Missing name, invalid date and invalid email | 3 passed |
| test_a4_query_after_discarded_http_response_does_not_repeat_handover | Saved and not-saved | 2 passed |

Exact parametrized node names are in reviewer.xml. A4 uses actual loopback HTTP,
session login and CSRF. The client discards an action response after the server
processes it. The not-saved branch also injects a pre-commit service error. A
subsequent GET checks the saved state and reservation; a confirmed retry in the
not-saved branch yields one completion. This fault model does not certify real
browser packet loss or physical transfer. A6 configures an active category and
checks both bound values and rendered retained input.

![Reviewer independently reproduced the seven cases](evidence/screenshots/reviewer-7-passed-user.png)

## Static and migration checks

All five checks passed: Django system check, no model migration drift, fresh
isolated SQLite migrations through 0009, no unapplied migration after migration,
and Ruff over the repository. The logs retain their commands and exit codes.

## Skipped service-dependent checks

Two PostgreSQL-only checks and seven real-Redis checks skipped because their
isolated services were not configured. JUnit records their exact names and skip
messages. PostgreSQL statement cancellation and lock timeout, real shared Redis
limits, expiry, unavailable-service behavior and fault recovery were not rerun.
No production database or live Redis resource was used for this review.

## Manual observations

The table below summarizes the recorded scope. manual-results.csv provides the
full actual results and evidence paths. User-reported actions, screenshots and
read-only database snapshots are identified separately.

| Case | Status | Observed result |
| --- | --- | --- |
| M01 | PASS | RPT-000001 submitted as Pending Review; anonymous search omitted it and direct access returned a 404 page. |
| M02 | PASS | Staff published the report. Combined Library filters returned it; changing only the location to Gym returned no match. |
| M03 | PASS | Staff requested evidence; the claimant resubmitted it. History shows awaiting_evidence to pending. |
| M04 | PASS | Dispute resubmission retained under_dispute. A competing claim stayed pending without an Approve control. |
| M05 | PASS | User reported staff/claimant attachment downloads; the unrelated user's screenshot displays 403 Access denied. |
| M06 | PASS | The synthetic workflow reached awaiting_handover, handover_in_progress and completed, with saved history. |
| M07 | PASS | The report closed, the competitor was invalidated, and a read-only snapshot found one completion event. |
| M08 | PASS | Worker batches delivered 8 then 0 notices; snapshots found no duplicate event IDs. Notice navigation and unread-count change were observed. |
| M09 | PASS | Invalid image content was rejected; visible input remained populated and no additional report was saved. |
| M10 | PARTIAL | First two API pages have consistent count, page links and distinct records. HTML history pagination remains unintegrated. |

### Publication and combined search

Fictional report RPT-000001 is DEMO1 Black umbrella, Found Item, Other, Library.
The pending record was hidden from anonymous users before staff approval.
After publication, keyword DEMO1, type Found Item, category Other and location
Library returned it. Keeping those filters and changing Library to Gym returned
no match. Screenshots M01_01-M02_04 record these states.

![Combined search returns the approved report](evidence/screenshots/M02_03_anonymous_combined_search_match.png)

### Evidence, reservation and access

CLM-000001 belongs to demo_owner. History records an evidence request at 14:40,
resubmission to pending at 14:43, approval at 14:45 and dispute entry at 14:47.
The 14:52 resubmission retains under_dispute and adds the synthetic attachment.
CLM-000002, submitted by demo_other, stays pending and its staff queue omits
Approve. No direct competing approval request was sent during this manual step;
server rejection and simultaneous approvals are covered by automation.

For the same attachment URL, /claim/attachment/1/, the user reported successful
downloads as demo_staff and demo_owner. The demo_other screenshot displays a
403 denial. It does not show the address bar or Network panel, and the successful
downloads have no transport-status screenshot. Automated access tests provide
separate request-level evidence. This manual check does not cover every API route.

![Dispute evidence keeps the same state](evidence/screenshots/M04_04_dispute_history_self_loop.png)

![Unrelated user denied attachment access](evidence/screenshots/M05_01_other_attachment_access_denied.png)

### Handover and linked completion

History shows dispute resolution at 15:08, handover start at 15:11 and completion
at 15:14. RPT-000001 becomes Closed / Resolved; CLM-000001 is Completed and
CLM-000002 is Invalidated with reason Found-item report completed. The read-only
[M07 snapshot](evidence/M07_state_snapshot.json) confirms these states and exactly
one handover_completed event. The number of browser refreshes was not observed.
This was a synthetic demonstration, not a verified physical transfer or a manual
concurrency/network-interruption test.

![Competing claim invalidated after completion](evidence/screenshots/M07_02_competing_claim_invalidated.png)

### Notification delivery

The user ran deliver_notifications --once twice. Outputs report delivered=8 then
delivered=0, with failed=0 and pending=0 both times. The read-only
[M08 snapshot](evidence/M08_worker_state_snapshot.json) confirms eight distinct
notices and no pending events or duplicate non-null event IDs. The owner sees
six workflow notices. Opening the completion notice reaches the Completed claim
and the owner's unread badge becomes 5. This passes batch delivery, deduplication
and navigation. Continuous-worker availability and the ten-second target were
not measured.

![Two batches do not deliver duplicate notices](evidence/screenshots/M08_01_worker_deliver_once_twice.png)

### Invalid image and retained fields

The first attempt used a valid synthetic PNG and created the expected pending
RPT-000002, DEMO2 Validation test. That was a fixture-selection error, not a
product defect. The corrected attempt used plain text with a .png extension.
The server returned 'Upload a complete, valid JPG or PNG image.' Visible type,
name, category, description, location, date, time, contact name and email remain
populated. The actual item name remains DEMO2. The read-only
[M09 snapshot](evidence/M09_state_snapshot.json) confirms the two known reports
remain, including exactly one earlier valid DEMO2 record; no extra report appears.

![Server rejects the invalid image and retains input](evidence/screenshots/M09_02_invalid_image_retained_fields.png)

### History API pagination and remaining HTML work

The first page for /api/v1/claims/1/history/?page_size=2 has count=9, two records
(IDs 13 and 11), previous=null and a page-2 next link. Page 2 has count=9,
IDs 10 and 8, a page-1 previous link and a page-3 next link. The four records are
distinct and timestamps descend across the two pages. Later pages were not
inspected, and neither screenshot shows the request status or logged-in identity.

The API passes these observed first/second-page checks. However,
templates/reports/claim_detail.html still loops over claim.history.all, without
pagination or history_url integration. docs/p2-runtime-review.md already lists
the remaining frontend/HTML work. M10 stays PARTIAL. A complete frontend result
requires page controls or history_url integration and a fresh browser check.

![History API first page](evidence/screenshots/M10_01_history_api_page_1.png)

![History API second page](evidence/screenshots/M10_02_history_api_page_2.png)

## Comparison with the earlier reviewer slides

- Replace the historical 104-test figure with this dated, revision-specific result.
- Dispute evidence now has passing HTML/API regressions.
- Status recovery has passing saved/not-saved HTTP fault-model checks.
- Completion now persists when notice delivery fails; the earlier rollback finding
  belongs to the old source version.
- Retained input has three automated HTML cases and the invalid-image observation.
- Keep API pagination, actual page integration, performance and deployment claims separate.

## Remote checks and remaining acceptance

GitHub main was checked against the base revision above. Unauthenticated API
access to Issue #4 and Actions was rate-limited, so their current status is not
verified. Check the actual submitted commit's Actions and retain its URL.
No separate team frontend was available in this repository review.

Before claiming broader acceptance, resolve HTML history pagination, record the
tester/browser details, run required service-dependent checks, and perform any
required network/physical-custody or performance rehearsal. Current evidence
does not turn those unperformed checks into passes. See [findings](findings.md).
