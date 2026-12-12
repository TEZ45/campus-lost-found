import re
from datetime import timedelta
from html import unescape
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.reports.models import ActionHistory

from .test_workflow import make_claim, make_report

pytestmark = pytest.mark.django_db


@pytest.fixture
def claim(users):
    return make_claim(make_report(users["owner"]), users["claimant"])


def add_history(claim, count, when=None):
    with patch("django.utils.timezone.now", return_value=when or timezone.now()):
        return ActionHistory.objects.bulk_create([
            ActionHistory(
                claim=claim, report=claim.report, actor=claim.claimant,
                action="evidence_resubmitted", reason=f"Private revision {index:04d}",
                previous_state="under_dispute", new_state="under_dispute",
            )
            for index in range(count)
        ])


def history_selects(queries):
    table = connection.ops.quote_name(ActionHistory._meta.db_table)
    return [query["sql"] for query in queries
            if query["sql"].lstrip().upper().startswith("SELECT") and table in query["sql"]]


def page_link(response, label):
    match = re.search(r'href="([^"]+)">\s*' + label + r'\s*</a>', response.content.decode())
    return unescape(match[1]) if match else None


def test_history_navigation_renders_every_entry_once(client, users, claim):
    now = timezone.now()
    newest = add_history(claim, 7, now)
    oldest = add_history(claim, 1, now - timedelta(days=1))
    other_claim = make_claim(claim.report, users["other"])
    ActionHistory.objects.create(claim=other_claim, report=claim.report,
                                 action="other_claim_marker", reason="Other claimant's private event")
    ActionHistory.objects.create(report=claim.report, action="report_only_marker")
    expected = [entry.pk for entry in reversed(newest)] + [oldest[0].pk]
    before = ActionHistory.objects.count()
    client.force_login(users["claimant"])
    path = reverse("claim_detail", args=[claim.pk])
    response = client.get(path, {"page_size": 2})
    seen = []
    page_number = 1
    while True:
        assert response.status_code == 200
        page = response.context["page_obj"]
        entries = list(response.context["history"])
        assert page.number == page_number
        assert page.paginator.count == 8
        assert len(entries) == 2
        seen.extend(entry.pk for entry in entries)
        html = response.content.decode()
        assert f"Page {page_number} of 4" in html
        assert "Other claimant's private event" not in html
        assert "other_claim_marker" not in html
        assert "report_only_marker" not in html
        for entry in entries:
            assert entry.reason in html
        previous = page_link(response, "Previous")
        assert bool(previous) == (page_number > 1)
        if previous:
            earlier = client.get(path + previous)
            assert earlier.context["page_obj"].number == page_number - 1
        following = page_link(response, "Next")
        if not following:
            break
        assert parse_qs(urlparse(following).query)["page_size"] == ["2"]
        response = client.get(path + following)
        page_number += 1
    assert seen == expected
    assert len(set(seen)) == 8
    assert ActionHistory.objects.count() == before


@pytest.mark.parametrize("size,expected", [
    (None, 20), ("2", 2), ("10000", 100), ("0", 20), ("-2", 20), ("invalid", 20),
])
def test_history_reads_are_bounded_in_the_database(client, users, claim, size, expected):
    add_history(claim, 105)
    client.force_login(users["claimant"])
    query = {} if size is None else {"page_size": size}
    with CaptureQueriesContext(connection) as queries:
        response = client.get(reverse("claim_detail", args=[claim.pk]), query)
    assert response.status_code == 200
    assert len(response.context["history"]) == expected
    assert response.context["page_obj"].paginator.count == 105
    row_reads = [sql for sql in history_selects(queries) if "COUNT(" not in sql]
    assert len(row_reads) == 1
    assert f"LIMIT {expected}" in row_reads[0]
    assert "OFFSET" not in row_reads[0]
    assert len(re.findall(r"Private revision \d{4}", response.content.decode())) == expected


@pytest.mark.parametrize("page,expected", [("invalid", 1), ("0", 3), ("-1", 3), ("9999", 3)])
def test_invalid_page_uses_the_existing_html_pagination_fallback(client, users, claim, page, expected):
    add_history(claim, 5)
    client.force_login(users["claimant"])
    response = client.get(reverse("claim_detail", args=[claim.pk]), {"page_size": 2, "page": page})
    assert response.status_code == 200
    assert response.context["page_obj"].number == expected
    assert response.context["page_obj"].paginator.count == 5
    assert len(response.context["history"]) <= 2


def test_empty_history_has_no_navigation(client, users, claim):
    client.force_login(users["claimant"])
    response = client.get(reverse("claim_detail", args=[claim.pk]), {"page": 9999})
    assert response.status_code == 200
    assert response.context["page_obj"].paginator.count == 0
    assert not response.context["history"]
    assert b"No history recorded." in response.content
    assert page_link(response, "Next") is None
    assert page_link(response, "Previous") is None


@pytest.mark.parametrize("role,expected", [
    (None, 302), ("owner", 403), ("other", 403), ("admin", 403),
    ("claimant", 200), ("service", 200), ("service_admin", 200),
])
def test_every_history_page_authorizes_before_reading_events(client, users, claim, role, expected):
    add_history(claim, 3)
    if role:
        client.force_login(users[role])
    with CaptureQueriesContext(connection) as queries:
        response = client.get(reverse("claim_detail", args=[claim.pk]), {"page_size": 2, "page": 2})
    assert response.status_code == expected
    if expected != 200:
        assert not history_selects(queries)
        assert b"Private revision" not in response.content
    else:
        assert response.context["page_obj"].number == 2
        assert len(response.context["history"]) == 1


def test_missing_claim_has_no_history_reads(client, users, claim):
    client.force_login(users["claimant"])
    with CaptureQueriesContext(connection) as queries:
        response = client.get(reverse("claim_detail", args=[claim.pk + 1]), {"page_size": 2})
    assert response.status_code == 404
    assert not history_selects(queries)
