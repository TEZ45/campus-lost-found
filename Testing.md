# Test plan and acceptance checks

URS section 6.6 defines A1-A6. See the [acceptance plan](docs/testing/acceptance-plan.md),
[test report](docs/testing/test-report.md) and [manual register](docs/testing/manual-results.csv).

## Latest local execution

Date: 2026-12-12. Base revision: 11add130272ad72d1a1723c480a37a2cc2e25223.
Full SQLite/LocMem run: **947 passed, 9 skipped, 0 failures, 0 errors**.
The seven added reviewer cases passed, and the reviewer independently reproduced them.
Django checks, migration drift, fresh migrations, migration status and Ruff passed.
Raw execution evidence is in [docs/testing/evidence](docs/testing/evidence).

Manual checks: **M01-M09 PASS; M10 PARTIAL**. The first two history API pages
pass the observed pagination checks. The HTML claim detail still renders all
history and needs pagination integration. This is not full project acceptance.

## A1-A6 coverage

| Check | Automated evidence | Manual evidence and scope |
| --- | --- | --- |
| A1: exclusive reservation | Concurrent approvals and dispute-held reservation checks passed. | M04 passed for the dispute self-loop and unavailable competing approval; simultaneous requests were tested by automation. |
| A2: evidence and access | Evidence transitions, HTML/API dispute resubmission and access checks passed. | M03-M05 passed; successful attachment downloads are user-reported, and the unrelated-user denial has a screenshot. |
| A3: competing actions | Concurrent start/withdrawal/closure and ongoing-handover guards passed. | M06 shows the synthetic handover flow; no manual concurrent-action or physical-custody rehearsal was performed. |
| A4: status recovery | Saved/not-saved HTTP response-loss fault models, safe interruption and duplicate checks passed. | M06-M07 show saved state and one completion record; real browser packet loss and safe physical interruption were not rehearsed. |
| A5: completion and notices | Completion survives failed delivery; event retry creates one notice. | M07-M08 passed for linked states, batch delivery, deduplication and navigation; the ten-second target was not measured. |
| A6: reports and search | Publication, filters, access and retained HTML input checks passed. | M01-M02 and M09 passed for visibility, combined search and invalid-image rejection with retained fields. |

## Remaining work

- Integrate history pagination into the HTML claim detail and repeat M10 there.
- Run the two PostgreSQL and seven real-Redis checks on isolated services or
  verify CI on the submitted revision. These nine skips are not passes.
- Record the tester and browser version. The supplied screenshots establish
  the observed local pages; no separate team frontend was available for review.
- Rehearse browser network loss and physical interruption separately if required.
- Measure performance, continuous notification delivery and deployment acceptance
  under their specified conditions. They were not remeasured in this review.

Earlier measurements in docs/p2-runtime-review.md and docs/redis-validation.md
retain their original dates and conditions. Pytest duration is not request latency.
See [findings](docs/testing/findings.md) for the remaining scope.

## Rerun

Install the frozen development dependencies as described in README.md, then run:

~~~powershell
$env:APP_ENV = "test"
$env:DB_ENGINE = "sqlite"
$env:TEST_REQUEST_LIMITS_BACKEND = "locmem"
.\.venv\Scripts\python.exe -m pytest tests/test_reviewer_acceptance.py -v --tb=short
.\.venv\Scripts\python.exe -m pytest -q --tb=short --strict-markers
~~~
