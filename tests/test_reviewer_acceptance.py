"""Reviewer regressions for the A2, A4 and A6 presentation follow-up."""
import json
from http.cookiejar import CookieJar
from unittest.mock import patch
from urllib.request import BaseHandler, HTTPCookieProcessor, ProxyHandler, Request, build_opener

import pytest
from django.urls import reverse
from django.utils.html import escape
from rest_framework.test import APIClient

from apps.reports import services
from apps.reports.models import ActionHistory, Category, Claim, Report
from tests.test_api import report_data
from tests.test_workflow import CONFIRMATIONS, make_claim, make_report

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.mark.parametrize("boundary", ["html", "api"])
def test_a2_dispute_resubmission_keeps_state_and_exclusive_reservation(client, users, boundary):
    report = make_report(users["owner"])
    claim = make_claim(report, users["claimant"])
    competing = make_claim(report, users["other"])
    claim.approve(users["service"], confirmations=CONFIRMATIONS["approve"])
    claim.start_dispute(
        users["service"], "Ownership needs further review",
        confirmations=CONFIRMATIONS["start_dispute"],
    )
    evidence = "New private serial details from the original claimant"
    if boundary == "html":
        client.force_login(users["claimant"])
        page = client.get(reverse("claim_detail", args=[claim.pk]))
        assert b"Submit additional evidence" in page.content
        response = client.post(reverse("claim_resubmit", args=[claim.pk]), {"evidence": evidence})
        assert response.status_code == 302
    else:
        api = APIClient()
        api.force_login(users["claimant"])
        response = api.post(
            reverse("reports_api:resubmit", args=[claim.pk]), {"evidence": evidence}, format="json",
        )
        assert response.status_code == 200
        assert response.json()["status"] == "under_dispute"
    claim.refresh_from_db()
    assert claim.evidence == evidence
    assert claim.status == "under_dispute"
    assert claim.holds_reservation
    event = claim.history.get(action="evidence_resubmitted")
    assert (event.previous_state, event.new_state) == ("under_dispute", "under_dispute")
    with pytest.raises(ValueError, match="reservation"):
        competing.approve(users["service"], confirmations=CONFIRMATIONS["approve"])
    competing.refresh_from_db()
    assert competing.status == "pending"
    assert report.claims.filter(status__in=Claim.RESERVED_STATES).count() == 1


@pytest.mark.parametrize("field,bad_value", [
    ("item_name", ""), ("event_date", "invalid-date"), ("contact_email", "invalid-email"),
])
def test_a6_invalid_report_retains_other_fields_in_html(client, users, field, bad_value):
    client.force_login(users["owner"])
    Category.objects.get_or_create(name="Accessories", defaults={"is_active": True})
    data = report_data(description="Description with <brackets> & retained text")
    data[field] = bad_value
    response = client.post(reverse("report_create"), data)
    assert response.status_code == 200
    assert field in response.context["form"].errors
    assert not Report.objects.exists()
    assert not ActionHistory.objects.exists()
    for name, value in data.items():
        assert response.context["form"][name].value() == value
        if name != field:
            assert escape(value) in response.content.decode()


class DiscardActionResponse(BaseHandler):
    """Discard one actual HTTP response after the server has handled the action."""
    handler_order = 400

    def __init__(self, action_path):
        self.action_path = action_path
        self.discard_next = False

    def http_response(self, request, response):
        if self.discard_next and request.selector == self.action_path:
            self.discard_next = False
            response.close()
            raise ConnectionResetError("Injected loss of the action response")
        return response


@pytest.mark.parametrize("commit_completion", [True, False], ids=["saved", "not-saved"])
def test_a4_query_after_discarded_http_response_does_not_repeat_handover(
    live_server, users, commit_completion,
):
    staff = users["service"]
    staff.set_password("Synthetic-review-password-2026")
    staff.save()
    report = make_report(users["owner"])
    claim = make_claim(report, users["claimant"])
    claim.approve(staff, confirmations=CONFIRMATIONS["approve"])
    claim.start_handover(staff, confirmations=CONFIRMATIONS["start_handover"])
    path = reverse("reports_api:claim-action", args=[claim.pk])
    loss = DiscardActionResponse(path)
    browser = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()), loss)

    def request(endpoint, data=None, csrf=None):
        headers = {"Content-Type": "application/json"}
        if csrf:
            headers["X-CSRFToken"] = csrf
        body = json.dumps(data).encode() if data is not None else None
        with browser.open(Request(
            live_server.url + endpoint, data=body, headers=headers,
        ), timeout=10) as response:
            return response.status, json.load(response)

    _, token = request("/api/v1/auth/csrf/")
    _, session = request("/api/v1/auth/login/", {
        "username": staff.username, "password": "Synthetic-review-password-2026",
    }, token["csrf_token"])
    csrf = session["csrf_token"]
    complete = {"action": "complete_handover", "confirmations": CONFIRMATIONS["complete_handover"]}
    loss.discard_next = True
    if commit_completion:
        with pytest.raises(ConnectionResetError):
            request(path, complete, csrf)
    else:
        with (
            patch.object(
                services, "act_on_claim", side_effect=ValueError("Injected pre-commit failure"),
            ),
            pytest.raises(ConnectionResetError),
        ):
            request(path, complete, csrf)

    expected = "completed" if commit_completion else "handover_in_progress"
    _, current = request(reverse("reports_api:claim", args=[claim.pk]))
    assert current["status"] == expected
    claim.refresh_from_db()
    report.refresh_from_db()
    assert claim.status == expected
    assert report.status == ("closed" if commit_completion else "approved")
    assert claim.holds_reservation is not commit_completion
    assert claim.history.filter(action="handover_completed").count() == int(commit_completion)

    # A confirmed physical outcome permits a retry only in the not-saved case.
    if not commit_completion:
        assert request(path, complete, csrf)[1]["status"] == "completed"
    before = claim.history.count()
    _, current = request(reverse("reports_api:claim", args=[claim.pk]))
    assert current["status"] == "completed"
    assert claim.history.filter(action="handover_completed").count() == 1
    assert claim.history.count() == before
