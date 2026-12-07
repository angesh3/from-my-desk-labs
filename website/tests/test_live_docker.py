"""Optional live checks against a running production container."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

import pytest

BASE = os.environ.get("FROM_MY_DESK_BASE_URL", "").rstrip("/")

pytestmark = pytest.mark.skipif(
    not BASE,
    reason="Set FROM_MY_DESK_BASE_URL to exercise a running Docker/production service.",
)


def _get(path: str):
    request = urllib.request.Request(BASE + path, method="GET")
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.getcode(), response.headers, response.read()


def _post_json(path: str, payload: dict):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        BASE + path,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.getcode(), json.loads(response.read().decode("utf-8"))


def _eval_payload(quantity: int, limit_price: str, confirmed: bool = False, mfa: bool = False):
    return {
        "principal_id": "principal-demo-001",
        "agent_id": "kya-agent-001",
        "action": "propose_paper_order",
        "order": {
            "ticker": "BRICK",
            "side": "buy",
            "quantity": quantity,
            "limit_price": limit_price,
            "account_id": "paper-desk-alpha",
        },
        "authorization_context": {
            "customer_confirmed": confirmed,
            "mfa_verified": mfa,
        },
    }


def test_live_pages_and_assets():
    for path, needle in (
        ("/", b"Ideas I'm working through"),
        ("/labs", b"Labs"),
        ("/labs/know-your-agent", b"Know Your Agent"),
        ("/labs/delegated-authority", b"Delegated Authority"),
        ("/labs/agent-access-control", b"Agent Access Control"),
        ("/labs/agent-escalation-boundary", b"Escalation Boundary"),
        ("/labs/verifiable-action-receipts", b"Can We Prove What the Agent Actually Did?"),
        ("/labs/agent-containment-boundary", b"What If the Agent"),
        ("/labs/containment-assurance", b"Can We Prove the Agent"),
        ("/labs/agent-threat-model", b"How Do We Threat-Model"),
        ("/labs/five-minute-defense-clock", b"The Five-Minute"),
    ):
        code, headers, body = _get(path)
        assert code == 200
        assert needle in body
        assert "text/html" in headers.get("Content-Type", "")
        if path == "/":
            assert b'"enabled": false' in body
            assert b"array.js" not in body
            assert "posthog.com" not in headers.get("Content-Security-Policy", "")

    code, headers, body = _get("/static/css/styles.css")
    assert code == 200
    assert "text/css" in headers.get("Content-Type", "")
    assert b"--navy:" in body

    code, headers, body = _get("/static/js/site.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, _ = _get("/static/brand/from-my-desk-logo.webp")
    assert code == 200
    assert "image/webp" in headers.get("Content-Type", "")

    code, headers, _ = _get("/static/brand/favicon.png")
    assert code == 200
    assert "image/png" in headers.get("Content-Type", "")

    code, headers, _ = _get("/static/labs/001/architecture.svg")
    assert code == 200
    assert "image/svg+xml" in headers.get("Content-Type", "")

    code, headers, _ = _get("/static/labs/001/know-your-agent-trust-workflow.gif")
    assert code == 200
    assert "image/gif" in headers.get("Content-Type", "")

    for name in (
        "delegated-authority-workflow.svg",
        "system-architecture.svg",
        "evaluation-flow.svg",
        "fallback-flow.svg",
        "revocation-flow.svg",
    ):
        code, headers, body = _get(f"/static/labs/002/{name}")
        assert code == 200, name
        assert "image/svg+xml" in headers.get("Content-Type", ""), name

    code, headers, body = _get("/static/labs/002/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    for name in (
        "nac-comparison.svg",
        "live-authority-evaluation.svg",
        "management-plane.svg",
        "restricted-mode.svg",
        "reevaluation-change.svg",
    ):
        code, headers, body = _get(f"/static/labs/003/{name}")
        assert code == 200, name
        assert "image/svg+xml" in headers.get("Content-Type", ""), name

    code, headers, body = _get("/static/labs/003/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, body = _get("/static/labs/004/escalation-boundary.svg")
    assert code == 200
    assert "image/svg+xml" in headers.get("Content-Type", "")
    body.decode("utf-8")
    assert b"<svg" in body
    assert b"PROCEED" in body

    code, headers, body = _get("/static/labs/004/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, body = _get("/static/labs/005/receipt-chain.svg")
    assert code == 200
    assert "image/svg+xml" in headers.get("Content-Type", "")
    body.decode("utf-8")
    assert b"<svg" in body
    assert b"Receipt" in body or (b"VERIFIED" in body and b"Request" in body)

    code, headers, body = _get("/static/labs/005/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, body = _get("/static/labs/006/control-plane.svg")
    assert code == 200
    assert "image/svg+xml" in headers.get("Content-Type", "")
    body.decode("utf-8")
    assert b"<svg" in body
    assert b"control plane" in body.lower() or b"External Enforcement" in body

    code, headers, body = _get("/static/labs/006/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, body = _get("/static/labs/007/assurance-boundary.svg")
    assert code == 200
    assert "image/svg+xml" in headers.get("Content-Type", "")
    body.decode("utf-8")
    assert b"<svg" in body
    assert b"Assurance" in body or b"CONFIRMED" in body

    code, headers, body = _get("/static/labs/007/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    for name, needle in (
        ("agent-threat-model.svg", b"Protected Asset"),
        ("agent-system-architecture.svg", b"External containment"),
        ("agent-data-flow.svg", b"Public-model calls"),
    ):
        code, headers, body = _get(f"/static/labs/008/{name}")
        assert code == 200, name
        assert "image/svg+xml" in headers.get("Content-Type", ""), name
        body.decode("utf-8")
        assert b"<svg" in body
        assert needle in body

    code, headers, body = _get("/static/labs/008/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")

    code, headers, body = _get("/static/labs/009/lab.js")
    assert code == 200
    assert "javascript" in headers.get("Content-Type", "")
    assert b"five-minute" in body.lower() or b"lab009" in body.lower() or b"/api/labs/009/" in body

    with pytest.raises(urllib.error.HTTPError) as exc:
        _get("/static/brand/from-my-desk-logo-source.png")
    assert exc.value.code == 404


def test_live_four_way_decisions_unchanged():
    cases = [
        (100, "40.00", False, False, "allow"),
        (200, "40.00", False, False, "confirm"),
        (300, "40.00", False, False, "step_up"),
        (450, "40.00", False, False, "deny"),
    ]
    for quantity, price, confirmed, mfa, expected in cases:
        code, body = _post_json(
            "/api/evaluate",
            _eval_payload(quantity, price, confirmed, mfa),
        )
        assert code == 200
        assert body["decision"] == expected
        assert body["execution"] == "not_performed"

    code, body = _post_json(
        "/api/evaluate",
        _eval_payload(200, "40.00", confirmed=True, mfa=False),
    )
    assert code == 200
    assert body["decision"] == "allow"
    assert body["execution"] == "not_performed"

    code, body = _post_json(
        "/api/evaluate",
        _eval_payload(300, "40.00", confirmed=True, mfa=True),
    )
    assert code == 200
    assert body["decision"] == "allow"
    assert body["execution"] == "not_performed"
