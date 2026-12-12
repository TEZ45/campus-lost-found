# Findings and remaining acceptance work

## Changes since the earlier presentation

The earlier 104-test review described notice creation rolling back completion.
Current source persists NotificationEvent records and delivers notices separately.
Current execution determines today's result. Label the earlier failure as historical.

Current source also supports dispute evidence resubmission. This review checks
the HTML/API entry points as well as stored state and exclusive reservation.

## Remaining checks

| Item | Current treatment | Evidence needed |
| --- | --- | --- |
| Cross-role local pages | M01-M09 PASS; M10 PARTIAL | Screenshots recorded; tester/browser version still unrecorded |
| HTML history and any separate frontend | API first/second pages passed; HTML integration open | Add history pagination and repeat the actual page check; review any separate frontend if supplied |
| PostgreSQL and real Redis | Skipped without services | Isolated-service run or verified CI on submission revision |
| Physical interruption and browser network loss | Fault model only | Operator rehearsal and state/history records |
| Performance and capacity | No new tier measurement | Load JSON, run conditions, p95, data size and error counts |
| Production and backup/restore acceptance | Not rerun | Deployment evidence and custody reconciliation |

Historical measurements in docs/p2-runtime-review.md and docs/redis-validation.md
have their own dates, databases and revisions. Attribute them to their original runs.

## Document review

- Testing.md had empty actual-result fields. The submission adds executed
  automation evidence, nine passing manual rows and the partial pagination result.
- Update the old testing slides' 104-test count and previous A5 failure statement.
- Some supplied slides use 90/365/730-day retention. Current runtime review records
  the approved 15/30/45-day policy. Confirm the presentation with the team.
- scripts/pm/check_missing_tests.py checks app-local tests only. It misses this
  repository's root tests/ directory, so its warning alone cannot establish missing coverage.

## Test development record

The first added A6 fixture had no configured category option. Its rendered-option
assertion failed. It now creates an active category before testing invalid name,
date or email. First-run diagnostics remain local. This fixture correction is
not recorded as an application defect.

## Open follow-up: HTML claim history pagination

The current templates/reports/claim_detail.html renders claim.history.all
without a history paginator. The history JSON API exposes paginated results,
but this legacy HTML view does not consume history_url. The repository's
docs/p2-runtime-review.md already records that integration/pagination work
remains. This is a source-reviewed UI integration gap, not a newly measured
latency failure. M10 must distinguish API pagination results from actual
frontend pagination and must not report complete integration from API output.

The new M10 screenshots show count=9 and two results on each of the first two
API pages: IDs 13/11 followed by 10/8, with consistent next/previous links.
This passes the observed API page checks. It does not close the HTML integration
gap. Reproduce that gap by opening a claim with history and inspecting its HTML
detail: the template renders the full history without next/previous controls.
The condition for closing this follow-up is a working page integration with
browser evidence of navigation and correct visible records.
