# Reviewer acceptance plan

Date: 2026-12-12
Base revision: 11add130272ad72d1a1723c480a37a2cc2e25223
Reference: URS section 6.6, Testing.md, and the reviewer's earlier test slides.

## Scope and environment

Run the locked Python environment with APP_ENV=test, SQLite and process-local
request counters. Pytest creates an isolated test database and temporary media.
The reviewer adds tests/test_reviewer_acceptance.py to cover the remaining
HTML/API and response-recovery checks from the earlier presentation.

A case passes when its assertions and stored state agree with the expected result.
Record failures, skipped infrastructure checks and pending browser checks separately.
The exit gate for the team demo includes a cross-role rehearsal on the actual pages.

## Acceptance cases

| Case | Setup and action | Expected result | Automated evidence |
| --- | --- | --- | --- |
| A1-01 | Two staff approvals start together for two claims on one report | At most one reserved claim; loser unchanged | test_concurrency.py::test_concurrent_approvals_reserve_one_claim |
| A1-02 | Approved claim enters a dispute; approve its competitor | Original reservation retained; second approval denied | test_workflow.py::test_a1_dispute_blocks_second_approval |
| A2-01 | Staff requests evidence; claimant resubmits | Awaiting Evidence returns to Pending Review | test_workflow.py::test_a2_evidence_resubmission_returns_to_pending |
| A2-02 | Resubmit during dispute through HTML and JSON | Dispute and reservation retained; competitor blocked | test_reviewer_acceptance.py::test_a2_dispute_resubmission_keeps_state_and_exclusive_reservation |
| A2-03 | Claimant, staff, unrelated user and admin request evidence | Only claimant and authorised service staff read evidence | test_workflow.py, test_security.py, test_api.py::test_claim_and_attachment_api_are_private |
| A2-04 | Access current and legacy attachment URLs | No unauthorised disclosure; authorised bytes readable | test_security.py::test_evidence_download_permissions |
| A3-01 | Race handover start against withdrawal | Exactly one compatible action wins | test_concurrency.py::test_concurrent_handover_and_withdrawal_have_one_winner |
| A3-02 | Race handover start against report closure | Consistent state and reservation | test_concurrency.py::test_concurrent_handover_and_report_close_are_consistent |
| A3-03 | Withdraw or cancel during ongoing handover | Both denied with handover unchanged | test_workflow.py::test_a3_handover_blocks_withdrawal_and_cancellation |
| A4-01 | Save completion, then discard actual HTTP response | Query returns Completed, report closed, one completion history | test_reviewer_acceptance.py saved response-loss case |
| A4-02 | Inject pre-commit failure and discard its response | Query returns Handover in Progress and reservation retained | test_reviewer_acceptance.py not-saved response-loss case |
| A4-03 | Repeat completion and query status | No duplicate completion or state reversal | test_confirmations.py::test_repeated_completion_and_status_gets_do_not_repeat_effects |
| A4-04 | Verify safe interruption as not transferred or recovered | Awaiting Handover with reservation retained | test_confirmations.py::test_interruption_preserves_reservation_for_each_safe_outcome |
| A5-01 | Complete one claim with competing before/final outcomes | Close same report; invalidate applicable before-handover claims | test_workflow.py::test_a5_completion_closes_report_and_invalidates_before_handover |
| A5-02 | Notice storage fails during delivery | Saved completion, closure and invalidation survive | test_notifications.py::test_workflow_commits_when_notice_delivery_fails, test_p0_http.py |
| A5-03 | Retry failed notice delivery | Durable event delivers once without duplicate notice | test_notifications.py::test_failed_event_is_durable_and_retry_delivers_once |
| A6-01 | Submit, moderate, search with combined filters | Publication follows review; supplied filters combine | test_access.py, test_http_smoke.py |
| A6-02 | Submit missing name, invalid date or invalid email | Error, other text retained, no report/history saved | test_reviewer_acceptance.py::test_a6_invalid_report_retains_other_fields_in_html |
| A6-03 | Modify another user's report; request private report | Edit denied; private records hidden | test_access.py::test_owner_edit_returns_public_report_to_pending, test_api.py |
| A6-04 | Edit public report fields | Changed content returns to moderation | test_p1_workflow.py::test_approved_report_only_rechecks_changed_public_content |

Test paths are relative to tests/. JUnit records list exact parametrized node names.
These cases cover the stated scenarios; the manual and deployment gates remain separate.

## Seven added checks

Two HTML/API dispute-resubmission checks, three invalid-report checks (name, date,
email), and two real-loopback HTTP checks for state recovery after an unread response.

The response-loss checks close a response on the client side after the HTTP server
handles the action. The not-saved branch additionally injects a pre-commit service
error. This is a saved-state fault model. Packet loss, browser retries and physical
custody require a separate rehearsal.

## Run

From the repository root in PowerShell:

~~~powershell
$env:APP_ENV = "test"
$env:DB_ENGINE = "sqlite"
$env:TEST_REQUEST_LIMITS_BACKEND = "locmem"
.\.venv\Scripts\python.exe -m pytest tests/test_reviewer_acceptance.py -v --tb=short
.\.venv\Scripts\python.exe -m pytest -q --tb=short --strict-markers
~~~

Use a clean terminal without production overrides. Supply isolated PostgreSQL
and Redis test endpoints before executing their integration cases.

## Browser evidence

Complete manual-results.csv with the tester, browser version, actual result and
screenshot filename. Capture actual application results, relevant request status
and related history/state. Use fictional data. Code images and pytest results
cannot fill a browser-result row.

## Manual register interpretation

M01-M09 record the observed local workflow, attachment access, linked states,
batch notices and invalid-image handling. M10 covers actual history pagination
integration as well as its API. API page output alone cannot satisfy M10:
verify page controls or history_url consumption on the actual page, then check
next/previous navigation, record count, ordering and distinct entries.
Record partial evidence as PARTIAL. The current result is nine PASS rows and
one PARTIAL row, with the HTML integration gap listed in findings.md.
