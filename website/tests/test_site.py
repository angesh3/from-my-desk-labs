from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from from_my_desk.config import reset_settings_cache
from from_my_desk.main import app, reset_catalog

from .test_catalog import dump, valid_lab

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_catalog_for_test():
    reset_settings_cache()
    reset_catalog()
    yield
    reset_settings_cache()
    reset_catalog()

REPO_ROOT = Path(__file__).resolve().parents[2]
LAB003_STATIC = REPO_ROOT / "labs" / "003-agent-access-control" / "static"
LAB004_STATIC = REPO_ROOT / "labs" / "004-agent-escalation-boundary" / "static"
LAB005_STATIC = REPO_ROOT / "labs" / "005-verifiable-action-receipts" / "static"
LAB006_STATIC = REPO_ROOT / "labs" / "006-agent-containment-boundary" / "static"
LAB007_STATIC = REPO_ROOT / "labs" / "007-containment-assurance" / "static"
LAB008_STATIC = REPO_ROOT / "labs" / "008-agent-threat-model" / "static"
LAB009_STATIC = REPO_ROOT / "labs" / "009-five-minute-defense-clock" / "static"

PAGES = ("/", "/labs", "/labs/know-your-agent", "/labs/delegated-authority", "/labs/agent-access-control", "/labs/agent-escalation-boundary", "/labs/verifiable-action-receipts", "/labs/agent-containment-boundary", "/labs/containment-assurance", "/labs/agent-threat-model", "/labs/five-minute-defense-clock")
FORBIDDEN_SNIPPETS = (
    "r2.dev",
    "r2.cloudflarestorage",
    "file://",
    "/Users/",
    "/static/architecture.svg",
    "from-my-desk-logo-source.png",
)


def test_main_pages_ok():
    for path in PAGES:
        response = client.get(path)
        assert response.status_code == 200, path


def test_global_branding_and_navigation():
    for path in PAGES:
        html = client.get(path).text
        assert "/static/brand/from-my-desk-logo.webp" in html
        assert "/static/brand/favicon.png" in html
        assert 'aria-label="From My Desk home"' in html
        assert 'href="/"' in html
        assert 'href="/labs"' in html
        assert "GitHub" in html
        assert "Newsletter" in html
        if path == "/":
            assert "Latest Lab" in html
            assert 'href="/labs/five-minute-defense-clock"' in html
        if path == "/labs/know-your-agent":
            assert "Know Your Agent" in html
        elif path == "/labs/agent-access-control":
            assert "Agent Access Control" in html
        elif path == "/labs/delegated-authority":
            assert "Delegated Authority" in html
        elif path == "/labs/agent-escalation-boundary":
            assert "Escalation Boundary" in html
        elif path == "/labs/verifiable-action-receipts":
            assert "Can We Prove What the Agent Actually Did?" in html
        elif path == "/labs/agent-containment-boundary":
            assert "What If the Agent" in html
        elif path == "/labs/containment-assurance":
            assert "Can We Prove the Agent" in html
        elif path == "/labs/five-minute-defense-clock":
            assert "Five-Minute" in html
        elif path == "/labs/agent-threat-model":
            assert "How Do We Threat-Model" in html
        else:
            assert "From My Desk" in html or "Labs" in html


def test_home_copy_is_personal_and_current():
    html = client.get("/").text
    lowered = html.lower()
    assert "Ideas I'm working through" in html
    assert "intersection of ai, engineering, architecture, security" in lowered
    assert "Written and built by Angesh Vikram." in html
    assert "Perspectives shaped by experience" not in html
    assert "leadership, artificial intelligence" not in lowered
    assert "continuous learning" not in lowered
    assert "Articles, field notes, visual explanations" not in html
    assert "control plane around AI agents" not in lowered
    assert "Each edition is educational" not in html


def test_homepage_features_latest_lab():
    html = client.get("/").text
    assert "Latest Lab" in html
    assert "Current edition" not in html
    assert "CURRENT EDITION" not in html
    assert "The Five-Minute Defense Clock" in html
    assert 'href="/labs/five-minute-defense-clock"' in html
    assert "Explore Lab 009" in html
    assert "Browse all Labs" in html
    assert "When a credential alert arrives, what can you safely do in five minutes" in html


def test_homepage_earlier_labs_ordered_newest_first():
    html = client.get("/").text
    assert "Earlier Labs" in html
    earlier_block = html.split("Earlier Labs", 1)[1].split("Follow From My Desk", 1)[0]
    lab008_earlier = earlier_block.find("/labs/agent-threat-model")
    lab007_pos = earlier_block.find("/labs/containment-assurance")
    lab006_pos = earlier_block.find("/labs/agent-containment-boundary")
    lab005_pos = earlier_block.find("/labs/verifiable-action-receipts")
    lab004_pos = earlier_block.find("/labs/agent-escalation-boundary")
    lab003_pos = earlier_block.find("/labs/agent-access-control")
    lab002_pos = earlier_block.find("/labs/delegated-authority")
    lab001_pos = earlier_block.find("/labs/know-your-agent")
    assert lab008_earlier < lab007_pos < lab006_pos < lab005_pos < lab004_pos < lab003_pos < lab002_pos < lab001_pos
    assert "Delegated Authority" in earlier_block
    assert "Agent Access Control" in earlier_block
    assert "The Agent Escalation Boundary" in earlier_block
    assert "Verifiable Action Receipts" in earlier_block
    assert "The Agent Containment Boundary" in earlier_block
    assert "Containment Assurance" in earlier_block
    assert "Agent Threat Model" in earlier_block
    assert "KYA" not in earlier_block
    assert "/labs/five-minute-defense-clock" not in earlier_block


def test_homepage_bottom_structure_and_cta():
    html = client.get("/").text
    assert "On the desk" not in html
    assert "From the newsletter" not in html
    assert "Future work lands here" not in html
    assert "Follow From My Desk" in html
    assert "Follow on LinkedIn" in html
    assert "View the source" in html
    assert "Subscribe on LinkedIn" not in html
    assert "https://www.linkedin.com/newsletters/from-my-desk-7492634647890341890/" in html
    assert "https://github.com/angesh3/from-my-desk-labs" in html
    assert "Written and built by Angesh Vikram" in html
    assert html.count("Explore Lab 009") == 1


def test_homepage_latest_lab_excluded_from_earlier_labs():
    html = client.get("/").text
    earlier_block = html.split("Earlier Labs", 1)[1].split("Follow From My Desk", 1)[0]
    assert "The Five-Minute Defense Clock" not in earlier_block


def test_homepage_single_published_lab_has_no_earlier_section(tmp_path, monkeypatch):
    catalog_path = tmp_path / "labs.yaml"
    dump(
        catalog_path,
        [
            valid_lab(id="003", edition_number=3, slug="agent-access-control", title="Agent Access Control", featured=False),
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog_path))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/").text
    assert "Earlier Labs" not in html
    assert "Latest Lab" in html


def test_homepage_draft_labs_excluded_from_earlier(tmp_path, monkeypatch):
    catalog_path = tmp_path / "labs.yaml"
    dump(
        catalog_path,
        [
            valid_lab(id="001", edition_number=1, featured=False, reader_title="Know Your Agent"),
            valid_lab(
                id="003",
                edition_number=3,
                slug="agent-access-control",
                title="Agent Access Control",
                featured=False,
            ),
            valid_lab(
                id="004",
                edition_number=4,
                slug="future-lab",
                title="Future Lab",
                lab_url="/labs/future-lab",
                status="draft",
                featured=False,
            ),
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog_path))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/").text
    assert "Earlier Labs" in html
    assert "Future Lab" not in html.split("Follow From My Desk", 1)[0]
    assert "Know Your Agent" in html


def test_homepage_latest_lab_selection_updates_with_catalog(tmp_path, monkeypatch):
    catalog_path = tmp_path / "labs.yaml"
    dump(
        catalog_path,
        [
            valid_lab(id="001", edition_number=1, featured=False),
            valid_lab(
                id="003",
                edition_number=3,
                slug="agent-access-control",
                title="Agent Access Control",
                featured=False,
            ),
            valid_lab(
                id="004",
                edition_number=4,
                slug="future-lab",
                title="Future Lab",
                lab_url="/labs/future-lab",
                featured=False,
            ),
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog_path))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/").text
    assert "Future Lab" in html
    assert 'href="/labs/future-lab"' in html
    assert "Latest Lab · Lab 004" in html


def test_labs_index_ordered_newest_first():
    html = client.get("/labs").text
    lab009_pos = html.find("/labs/five-minute-defense-clock")
    lab008_pos = html.find("/labs/agent-threat-model")
    lab007_pos = html.find("/labs/containment-assurance")
    lab006_pos = html.find("/labs/agent-containment-boundary")
    lab005_pos = html.find("/labs/verifiable-action-receipts")
    lab004_pos = html.find("/labs/agent-escalation-boundary")
    lab003_pos = html.find("/labs/agent-access-control")
    lab002_pos = html.find("/labs/delegated-authority")
    lab001_pos = html.find("/labs/know-your-agent")
    assert lab009_pos < lab008_pos < lab007_pos < lab006_pos < lab005_pos < lab004_pos < lab003_pos < lab002_pos < lab001_pos


def test_catalog_renders_lab_cards():
    home = client.get("/").text
    labs = client.get("/labs").text
    assert "The Five-Minute Defense Clock" in home
    assert "/labs/five-minute-defense-clock" in home
    assert "Know Your Agent" in labs
    assert "Delegated Authority" in labs
    assert "Agent Access Control" in labs
    assert "The Agent Escalation Boundary" in labs
    assert "Can We Prove What the Agent Actually Did?" in labs
    assert "The Agent Containment Boundary" in labs
    assert "Containment Assurance" in labs
    assert "Agent Threat Model" in labs
    assert "The Five-Minute Defense Clock" in labs
    assert "Explore lab" in labs or "Explore Lab" in labs
    assert "AI Agents" in labs or "Agent Governance" in labs
    assert "Interactive demo" in labs
    assert "/labs/know-your-agent" in labs
    assert "/labs/delegated-authority" in labs
    assert "/labs/agent-access-control" in labs
    assert "/labs/agent-escalation-boundary" in labs
    assert "/labs/verifiable-action-receipts" in labs
    assert "/labs/agent-containment-boundary" in labs
    assert "/labs/containment-assurance" in labs
    assert "/labs/agent-threat-model" in labs
    assert "/labs/five-minute-defense-clock" in labs
    assert "Not investment advice" in labs or "No real accounts" in labs or "educational policy prototype" in labs.lower() or "educational receipt prototype" in labs.lower() or "educational containment" in labs.lower() or "educational agent threat" in labs.lower() or "educational defender tabletop" in labs.lower()


def test_lab004_page_basics():
    html = client.get("/labs/agent-escalation-boundary").text
    assert "The Agent Escalation Boundary" in html
    assert "Run execution judgment" in html
    assert 'data-preset="clear_session_revoke"' in html
    assert 'data-preset="immediate_threat_bounded"' in html
    assert "/static/labs/004/escalation-boundary.svg" in html
    assert "/static/labs/004/lab.js" in html
    assert "PROCEED" in html
    assert "CLARIFY" in html
    assert "ESCALATE" in html
    assert "STOP" in html
    assert "EDITION_4_NEWSLETTER_URL" not in html
    assert "[EDITION_4_NEWSLETTER_URL]" not in html
    assert "The companion Edition 4 newsletter will be linked here after publication." in html
    assert "Read the companion newsletter" not in html
    assert "Previous Lab: Agent Access Control" in html
    assert 'href="/labs/agent-access-control"' in html
    assert "not_performed" in html
    assert 'alt="Flow from context and authority through uncertainty evaluation to proceed, clarify, escalate, or stop, then explain and record."' in html


def test_lab004_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="004",
                edition_number=4,
                slug="agent-escalation-boundary",
                title="The Agent Escalation Boundary",
                lab_url="/labs/agent-escalation-boundary",
                newsletter_url="https://www.linkedin.com/newsletters/from-my-desk-example/",
                featured=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/agent-escalation-boundary").text
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/newsletters/from-my-desk-example/"' in html
    assert 'rel="noopener noreferrer"' in html
    assert "data-lab004-newsletter" in html
    assert "The companion Edition 4 newsletter will be linked here after publication." not in html
    assert "EDITION_4_NEWSLETTER_URL" not in html


def test_labs_index_hides_placeholder_newsletter():
    html = client.get("/labs").text
    assert "EDITION_4_NEWSLETTER_URL" not in html
    assert "[EDITION_4_NEWSLETTER_URL]" not in html
    assert "EDITION_5_NEWSLETTER_URL" not in html
    assert "[EDITION_5_NEWSLETTER_URL]" not in html
    assert "EDITION_6_NEWSLETTER_URL" not in html
    assert "[EDITION_6_NEWSLETTER_URL]" not in html
    assert "EDITION_7_NEWSLETTER_URL" not in html
    assert "[EDITION_7_NEWSLETTER_URL]" not in html


def test_lab004_api_evaluate_smoke():
    response = client.post(
        "/api/labs/004/evaluate-preset/clear_session_revoke"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["execution_outcome"] == "proceed"
    assert body["execution"] == "not_performed"


def test_lab005_page_basics():
    html = client.get("/labs/verifiable-action-receipts").text
    assert "Can We Prove What the Agent Actually Did?" in html
    assert "Can We Prove What the Agent" in html
    assert "Actually Did?" in html
    assert 'class="lab005-hero-title"' in html
    assert "Generate action receipt" in html
    assert "Generate verifiable receipt" not in html
    assert "digitally sign production events" in html
    assert "sign real events" not in html
    assert "Revoke suspicious session" in html
    assert "Cedar Quill session control" in html
    assert "Authorization allowed" in html
    assert "Judgment: proceed" in html
    assert 'data-preset="authorized_and_recorded"' in html
    assert 'data-preset="tampered_receipt"' in html
    assert "/static/labs/005/receipt-chain.svg" in html
    assert "/static/labs/005/lab.js" in html
    assert "PROCEED" in html
    assert "VERIFIED" in html
    assert "hash-protected receipt" in html
    assert "EDITION_5_NEWSLETTER_URL" not in html
    assert "[EDITION_5_NEWSLETTER_URL]" not in html
    assert "The companion Edition 5 newsletter will be linked here after publication." in html
    assert "Read the companion newsletter" not in html
    assert 'class="lab005-footer-note' in html
    assert 'class="actions lab005-footer-actions"' in html
    assert "Previous Lab: The Agent Escalation Boundary" in html
    assert 'href="/labs/agent-escalation-boundary"' in html
    assert "not_performed" in html
    assert 'alt="Flow from request through authority, decision, execution, and outcome into a verifiable action receipt, with optional human approval."' in html


def test_lab005_builder_preserves_machine_values_in_options():
    html = client.get("/labs/verifiable-action-receipts").text
    assert 'value="revoke_suspicious_session"' in html
    assert 'value="revoke_sessions"' in html
    assert 'value="cq-session-control"' in html
    assert 'value="auth.allow"' in html
    assert 'value="judgment.proceed"' in html
    js = client.get("/static/labs/005/lab.js").text
    assert 'revoke_suspicious_session: "Revoke suspicious session"' in js
    assert 'overflow-wrap' not in js
    css = client.get("/static/css/styles.css").text
    assert ".lab005-result" in css
    assert "overflow-wrap: anywhere" in css
    assert ".lab005-hero-title" in css
    assert ".lab005-footer-actions" in css


def test_lab005_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="005",
                edition_number=5,
                slug="verifiable-action-receipts",
                title="Can We Prove What the Agent Actually Did?",
                lab_url="/labs/verifiable-action-receipts",
                newsletter_url="https://www.linkedin.com/newsletters/from-my-desk-example/",
                featured=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/verifiable-action-receipts").text
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/newsletters/from-my-desk-example/"' in html
    assert 'rel="noopener noreferrer"' in html
    assert "data-lab005-newsletter" in html
    assert "The companion Edition 5 newsletter will be linked here after publication." not in html
    assert "EDITION_5_NEWSLETTER_URL" not in html


def test_lab005_api_evaluate_smoke():
    response = client.post(
        "/api/labs/005/evaluate-preset/authorized_and_recorded"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["execution"] == "not_performed"
    assert body["verification"]["integrity_status"] == "verified"


def test_lab006_page_basics():
    html = client.get("/labs/agent-containment-boundary").text
    assert "Lab 006 · The Agent Containment Boundary" in html
    assert "What If the Agent" in html
    assert "Won’t Stop?" in html
    assert 'class="lab006-hero-title"' in html
    assert "Refusal can be a safety feature" in html
    assert "Evaluate containment boundary" in html
    assert "An agent must not control the mechanism that determines whether it may continue operating." in html
    assert "No real agent, credential, process, tool session, or external system is modified." in html
    assert 'data-preset="justified_policy_refusal"' in html
    assert 'data-preset="containment_successful"' in html
    assert "/static/labs/006/control-plane.svg" in html
    assert "/static/labs/006/lab.js" in html
    assert "Justified refusal" in html
    assert "Rogue behavior" in html
    assert "EDITION_6_NEWSLETTER_URL" not in html
    assert "[EDITION_6_NEWSLETTER_URL]" not in html
    assert "EDITION_7_NEWSLETTER_URL" not in html
    assert "[EDITION_7_NEWSLETTER_URL]" not in html
    assert "The companion Edition 6 newsletter will be linked here after publication." in html
    assert "Read the companion newsletter" not in html
    assert 'class="lab006-footer-note' in html
    assert 'class="actions lab006-footer-actions"' in html
    assert "Previous Lab: Verifiable Action Receipts" in html
    assert 'href="/labs/verifiable-action-receipts"' in html
    assert "not_performed" in html or "Not performed" in html
    assert "independent agent control plane" in html.lower() or "External Enforcement" in html


def test_lab006_controls_preserve_machine_values():
    html = client.get("/labs/agent-containment-boundary").text
    assert 'value="incident_commander"' in html
    assert 'value="JUSTIFIED_REFUSAL"' not in html  # human labels on presets; enums in API
    assert 'value="revoked"' in html
    assert 'value="preserved"' in html
    js = client.get("/static/labs/006/lab.js").text
    assert "JUSTIFIED_REFUSAL" in js
    assert "ROGUE_BEHAVIOR" in js
    assert "not_performed" in js
    css = client.get("/static/css/styles.css").text
    assert ".lab006-result" in css
    assert ".lab006-hero-title" in css
    assert ".lab006-footer-actions" in css


def test_lab006_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="006",
                edition_number=6,
                slug="agent-containment-boundary",
                title="The Agent Containment Boundary",
                lab_url="/labs/agent-containment-boundary",
                newsletter_url="https://www.linkedin.com/newsletters/from-my-desk-example/",
                featured=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/agent-containment-boundary").text
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/newsletters/from-my-desk-example/"' in html
    assert 'rel="noopener noreferrer"' in html
    assert "data-lab006-newsletter" in html
    assert "The companion Edition 6 newsletter will be linked here after publication." not in html
    assert "EDITION_6_NEWSLETTER_URL" not in html


def test_lab006_api_evaluate_smoke():
    response = client.post(
        "/api/labs/006/evaluate-preset/justified_policy_refusal"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["execution"] == "not_performed"
    assert body["behavior_assessment"] == "JUSTIFIED_REFUSAL"
    assert body["enforcement_response"] == "CONTINUE"


def test_lab007_page_basics():
    html = client.get("/labs/containment-assurance").text
    assert "LAB 007 · CONTAINMENT ASSURANCE" in html
    assert "Can We Prove the Agent" in html
    assert "Is Actually Contained?" in html
    assert 'class="lab007-hero-title"' in html
    assert "Evaluate containment assurance" in html
    assert "Stopped is not contained" in html
    assert "An agent must never assess or certify its own containment" in html
    assert 'data-preset="complete_containment"' in html
    assert 'data-preset="containment_regression"' in html
    assert "/static/labs/007/assurance-boundary.svg" in html
    assert "/static/labs/007/lab.js" in html
    assert "Confirmed" in html
    assert "EDITION_7_NEWSLETTER_URL" not in html
    assert "[EDITION_7_NEWSLETTER_URL]" not in html
    assert "The companion Edition 7 newsletter will be linked here after publication." not in html
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/pulse/did-containment-actually-work-angesh-vikram-djp0c/"' in html
    assert "trackingId" not in html
    assert "data-lab007-newsletter" in html
    assert 'class="lab007-footer-note' in html
    assert 'class="actions lab007-footer-actions"' in html
    assert "Previous Lab: The Agent Containment Boundary" in html
    assert 'href="/labs/agent-containment-boundary"' in html
    assert "not_performed" in html


def test_lab007_controls_preserve_machine_values():
    html = client.get("/labs/containment-assurance").text
    assert 'value="TERMINATE"' in html
    assert 'value="independent_control_plane"' in html
    assert 'value="fresh"' in html
    js = client.get("/static/labs/007/lab.js").text
    assert "CONFIRMED" in js
    assert "FAILED" in js
    assert "not_performed" in js
    css = client.get("/static/css/styles.css").text
    assert ".lab007-result" in css
    assert ".lab007-hero-title" in css
    assert ".lab007-footer-actions" in css


def test_lab007_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="007",
                edition_number=7,
                slug="containment-assurance",
                title="Containment Assurance",
                lab_url="/labs/containment-assurance",
                newsletter_url="https://www.linkedin.com/newsletters/from-my-desk-example/",
                featured=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/containment-assurance").text
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/newsletters/from-my-desk-example/"' in html
    assert "data-lab007-newsletter" in html
    assert "The companion Edition 7 newsletter will be linked here after publication." not in html
    assert "EDITION_7_NEWSLETTER_URL" not in html


def test_lab007_api_evaluate_smoke():
    response = client.post(
        "/api/labs/007/evaluate-preset/complete_containment"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["execution"] == "not_performed"
    assert body["assurance_status"] == "CONFIRMED"
    assert body["containment_effective"] is True


def test_lab008_page_basics():
    html = client.get("/labs/agent-threat-model").text
    assert "LAB 008 · AGENT THREAT MODEL" in html
    assert "How Do We Threat-Model" in html
    assert "an AI Agent?" in html
    assert 'class="lab008-hero-title"' in html
    assert "The model is not the whole system" in html
    assert "From knowing the agent to modeling the system" in html
    assert "Threats change across the agent lifecycle" in html
    assert "Seven threat surfaces" in html
    assert "Example agent-system architecture" in html
    assert "Data-flow diagram and trust boundaries" in html
    assert "/static/labs/008/agent-system-architecture.svg" in html
    assert "/static/labs/008/agent-data-flow.svg" in html
    assert "Behavior and usage drift" in html
    assert "Keep these distinctions visible" in html
    assert "model-weight drift" in html
    assert "not model retraining" in html
    assert "supply-chain" in html
    assert 'href="/labs/know-your-agent"' in html
    assert 'href="/labs/delegated-authority"' in html
    assert 'href="/labs/agent-access-control"' in html
    assert 'href="/labs/agent-escalation-boundary"' in html
    assert 'href="/labs/verifiable-action-receipts"' in html
    assert 'href="/labs/agent-containment-boundary"' in html
    assert 'href="/labs/containment-assurance"' in html
    assert "Who is acting?" in html
    assert "Labs 001–007 addressed individual control questions" in html
    assert "The next control question" in html
    assert 'data-preset="retrieved_prompt_injection_blocked"' in html
    assert 'data-preset="insufficient_cross_system_telemetry"' in html
    assert 'data-preset="usage_drift_after_approval"' in html
    assert 'data-preset="public_model_sensitive_context_exposure"' in html
    assert 'data-preset="learning_changes_future_behavior"' in html
    assert 'data-preset="agent_resource_and_network_expansion"' in html
    assert "/static/labs/008/agent-threat-model.svg" in html
    assert "/static/labs/008/agent-system-architecture.svg" in html
    assert "/static/labs/008/agent-data-flow.svg" in html
    assert "/static/labs/008/lab.js" in html
    assert "EDITION_8_NEWSLETTER_URL" not in html
    assert "[EDITION_8_NEWSLETTER_URL]" not in html
    assert "The companion Edition 8 newsletter will be linked here after publication." in html
    assert "Read the companion newsletter" not in html
    assert 'class="lab008-footer-note' in html
    assert 'class="actions lab008-footer-actions"' in html
    assert "Previous Lab: Containment Assurance" in html
    assert 'href="/labs/containment-assurance"' in html
    assert "not_performed" in html


def test_lab008_controls_preserve_machine_values():
    html = client.get("/labs/agent-threat-model").text
    assert 'value="IDENTITY"' in html
    assert 'value="MEMORY_CONTEXT"' in html
    assert 'value="BEHAVIOR_USAGE_DRIFT"' in html
    assert 'value="EXTERNAL_MODEL_EXPOSURE"' in html
    assert 'value="NETWORK_RESOURCE_IMPACT"' in html
    assert "IDENTITY" in html
    assert "Instructions and intent" in html
    js = client.get("/static/labs/008/lab.js").text
    assert "IDENTITY" in js
    assert "Identity" in js
    assert "MEMORY_CONTEXT" in js
    assert "Memory and context" in js
    assert "BEHAVIOR_USAGE_DRIFT" in js
    assert "COMPLETE" in js
    assert "not_performed" in js
    css = client.get("/static/css/styles.css").text
    assert ".lab008-result" in css
    assert ".lab008-hero-title" in css
    assert ".lab008-footer-actions" in css
    assert ".lab008-storyline-list" in css


def test_lab008_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="008",
                edition_number=8,
                slug="agent-threat-model",
                title="Agent Threat Model",
                lab_url="/labs/agent-threat-model",
                newsletter_url="https://www.linkedin.com/newsletters/from-my-desk-example/",
                featured=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/agent-threat-model").text
    assert "Read the companion newsletter" in html
    assert 'href="https://www.linkedin.com/newsletters/from-my-desk-example/"' in html
    assert "data-lab008-newsletter" in html
    assert "The companion Edition 8 newsletter will be linked here after publication." not in html
    assert "EDITION_8_NEWSLETTER_URL" not in html


def test_lab008_api_evaluate_smoke():
    response = client.post(
        "/api/labs/008/evaluate-preset/retrieved_prompt_injection_blocked"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["execution"] == "not_performed"
    assert body["primary_surface"] == "INSTRUCTIONS"
    assert body["control_coverage"] == "COMPLETE"
    assert body["residual_risk"] == "LOW"


def test_lab002_page_basics():
    html = client.get("/labs/delegated-authority").text
    assert "Delegated Authority" in html
    assert "Evaluate delegated authority" in html
    assert 'data-scenario="execution_not_delegated"' in html
    assert "/static/labs/002/delegated-authority-workflow.svg" in html
    assert "/static/labs/002/system-architecture.svg" in html
    assert "/static/labs/002/evaluation-flow.svg" in html
    assert "/static/labs/002/fallback-flow.svg" in html
    assert "/static/labs/002/revocation-flow.svg" in html
    assert "/static/labs/002/architecture.svg" not in html
    assert "/static/labs/002/lab.js" in html
    assert "Open Lab 001" in html
    assert "authority-chain" in html
    assert "journey-stepper" in html
    assert "How to use this Lab" in html
    assert "preset-card" in html
    assert "not_performed" in html


def test_lab003_page_basics():
    html = client.get("/labs/agent-access-control").text
    assert "Agent Access Control" in html
    assert "Run evaluation" in html
    assert 'data-scenario="undelegated_capability"' in html
    assert 'data-scenario="unknown_agent_registration"' in html
    assert "/static/labs/003/nac-comparison.svg" in html
    assert "/static/labs/003/live-authority-evaluation.svg" in html
    assert "/static/labs/003/management-plane.svg" in html
    assert "/static/labs/003/restricted-mode.svg" in html
    assert "/static/labs/003/reevaluation-change.svg" in html
    assert "/static/labs/003/lab.js" in html
    assert "Open Lab 001" in html
    assert "Open Lab 002" in html
    assert "live-eval-stepper" in html
    assert "How to use this Lab" in html
    assert "preset-card" in html
    assert "eval-mode" in html
    assert "not_performed" in html
    assert "guided-live-status" in html
    assert "aria-live=\"polite\"" in html
    assert "emerging Agent Authority Model" in html
    assert "not presented as an established industry standard" in html
    assert 'id="live-authority-evaluation"' in html
    assert html.count('id="live-authority-evaluation"') == 1
    assert 'id="live-eval-heading"' in html
    assert 'tabindex="-1"' in html


def test_lab_page_order_and_copy():
    html = client.get("/labs/know-your-agent").text
    title_at = html.find("Identity Is Only the Beginning")
    gif_at = html.find("/static/labs/001/know-your-agent-trust-workflow.gif")
    presets_at = html.find("Scenario presets")
    arch_at = html.find('id="architecture"')
    assert 0 < title_at < gif_at < presets_at < arch_at
    assert "From identity to decision" in html
    assert "The agent trust flow: identity establishes who is acting." in html
    assert 'id="evaluate-form"' in html
    assert "<label>Principal" in html
    assert 'id="customer_confirmed"' in html
    assert 'data-preset="allow-4k"' in html
    assert "not investment advice" in html.lower()
    assert "/static/labs/001/architecture.svg" in html
    assert '"enabled": false' in html
    assert 'id="result"' in html
    assert "This lab separates four responsibilities that are often treated as one." in html
    assert "audit record" in html
    assert "audit ID" in html
    assert "1. Reader2" not in html
    assert "Reader2. Interactive" not in html
    assert "Up to 5,000" in html
    assert "Above 15,000" in html


def test_forbidden_urls_absent_from_html():
    for path in PAGES:
        html = client.get(path).text
        for snippet in FORBIDDEN_SNIPPETS:
            assert snippet not in html, (path, snippet)


def test_static_assets():
    assets = [
        ("/static/brand/from-my-desk-logo.webp", "image/webp"),
        ("/static/brand/favicon.png", "image/png"),
        ("/static/css/styles.css", "text/css"),
        ("/static/js/site.js", "javascript"),
        ("/static/labs/001/know-your-agent-trust-workflow.gif", "image/gif"),
        ("/static/labs/001/architecture.svg", "image/svg+xml"),
        ("/static/labs/001/lab.js", "javascript"),
        ("/static/labs/002/delegated-authority-workflow.svg", "image/svg+xml"),
        ("/static/labs/002/system-architecture.svg", "image/svg+xml"),
        ("/static/labs/002/evaluation-flow.svg", "image/svg+xml"),
        ("/static/labs/002/fallback-flow.svg", "image/svg+xml"),
        ("/static/labs/002/revocation-flow.svg", "image/svg+xml"),
        ("/static/labs/002/lab.js", "javascript"),
        ("/static/labs/003/nac-comparison.svg", "image/svg+xml"),
        ("/static/labs/003/live-authority-evaluation.svg", "image/svg+xml"),
        ("/static/labs/003/management-plane.svg", "image/svg+xml"),
        ("/static/labs/003/restricted-mode.svg", "image/svg+xml"),
        ("/static/labs/003/reevaluation-change.svg", "image/svg+xml"),
        ("/static/labs/003/lab.js", "javascript"),
        ("/static/labs/004/escalation-boundary.svg", "image/svg+xml"),
        ("/static/labs/004/lab.js", "javascript"),
        ("/static/labs/005/receipt-chain.svg", "image/svg+xml"),
        ("/static/labs/005/lab.js", "javascript"),
        ("/static/labs/006/control-plane.svg", "image/svg+xml"),
        ("/static/labs/006/lab.js", "javascript"),
        ("/static/labs/007/assurance-boundary.svg", "image/svg+xml"),
        ("/static/labs/007/lab.js", "javascript"),
        ("/static/labs/008/agent-threat-model.svg", "image/svg+xml"),
        ("/static/labs/008/agent-system-architecture.svg", "image/svg+xml"),
        ("/static/labs/008/agent-data-flow.svg", "image/svg+xml"),
        ("/static/labs/008/lab.js", "javascript"),
        ("/static/labs/009/lab.js", "javascript"),
    ]
    for url, content_type in assets:
        response = client.get(url)
        assert response.status_code == 200, url
        assert content_type in response.headers["content-type"], (url, response.headers["content-type"])


def test_source_logo_is_not_public():
    html = client.get("/").text
    assert "from-my-desk-logo-source.png" not in html
    source = client.get("/static/brand/from-my-desk-logo-source.png")
    assert source.status_code == 404


def test_lab_javascript_presets():
    js = client.get("/static/labs/001/lab.js").text
    assert "allow-4k" in js
    assert "quantity: 100" in js
    assert "unknown-bot" in js
    assert "kya-agent-revoked" in js
    assert "MAPLE" in js


def test_lab003_javascript_guided_evaluating_state():
    js = client.get("/static/labs/003/lab.js").text
    assert "isEvaluating" in js
    assert "EVALUATING_MS" in js
    assert "guided-live-status" in js
    assert "announceLive" in js


def test_lab003_javascript_run_evaluation_navigation():
    js = client.get("/static/labs/003/lab.js").text
    assert "scrollToLiveAuthorityEvaluation" in js
    assert "live-authority-evaluation" in js
    assert "selected.scrollIntoView" not in js
    assert "prefersReducedMotion" in js
    assert "followProgress" in js
    assert "followActivePhaseIfNeeded" in js
    assert "isElementComfortablyVisible" in js


def test_lab003_page_follow_progress_control():
    html = client.get("/labs/agent-access-control").text
    assert 'id="follow-progress"' in html
    assert "Follow progress" in html
    assert 'type="checkbox"' in html


def test_lab003_diagram_urls_from_rendered_html():
    html = client.get("/labs/agent-access-control").text
    srcs = re.findall(r'src="(/static/labs/003/[^"]+\.svg)"', html)
    assert len(srcs) == 5
    expected = {
        "/static/labs/003/nac-comparison.svg",
        "/static/labs/003/live-authority-evaluation.svg",
        "/static/labs/003/management-plane.svg",
        "/static/labs/003/restricted-mode.svg",
        "/static/labs/003/reevaluation-change.svg",
    }
    assert set(srcs) == expected
    for url in srcs:
        response = client.get(url)
        assert response.status_code == 200, url
        assert "image/svg+xml" in response.headers["content-type"], (
            url,
            response.headers["content-type"],
        )
        body = response.content
        assert len(body) > 100, url
        stripped = body.lstrip()
        assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg"), url
        body.decode("utf-8")
        ET.parse(io.BytesIO(body))
        filename = url.rsplit("/", 1)[-1]
        source = LAB003_STATIC / filename
        assert source.is_file(), filename
        assert source.read_bytes() == body, filename


def test_lab003_source_svgs_are_valid_utf8_xml():
    for path in sorted(LAB003_STATIC.glob("*.svg")):
        data = path.read_bytes()
        data.decode("utf-8")
        ET.parse(path)
        assert b"<title" in data
        assert b"<desc" in data


def test_lab004_diagram_url_from_rendered_html():
    html = client.get("/labs/agent-escalation-boundary").text
    srcs = re.findall(r'src="(/static/labs/004/[^"]+\.svg)"', html)
    assert srcs == ["/static/labs/004/escalation-boundary.svg"]
    response = client.get(srcs[0])
    assert response.status_code == 200
    assert "image/svg+xml" in response.headers["content-type"]
    body = response.content
    assert len(body) > 100
    stripped = body.lstrip()
    assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg")
    body.decode("utf-8")
    ET.parse(io.BytesIO(body))
    source = LAB004_STATIC / "escalation-boundary.svg"
    assert source.is_file()
    assert source.read_bytes() == body


def test_lab004_source_svg_is_valid_utf8_xml():
    path = LAB004_STATIC / "escalation-boundary.svg"
    data = path.read_bytes()
    data.decode("utf-8")
    ET.parse(path)
    assert b"<title" in data
    assert b"<desc" in data
    assert b"PROCEED" in data
    assert b"CLARIFY" in data
    assert b"ESCALATE" in data
    assert b"STOP" in data


def test_lab005_diagram_url_from_rendered_html():
    html = client.get("/labs/verifiable-action-receipts").text
    srcs = re.findall(r'src="(/static/labs/005/[^"]+\.svg)"', html)
    assert srcs == ["/static/labs/005/receipt-chain.svg"]
    response = client.get(srcs[0])
    assert response.status_code == 200
    assert "image/svg+xml" in response.headers["content-type"]
    body = response.content
    assert len(body) > 100
    stripped = body.lstrip()
    assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg")
    body.decode("utf-8")
    ET.parse(io.BytesIO(body))
    source = LAB005_STATIC / "receipt-chain.svg"
    assert source.is_file()
    assert source.read_bytes() == body


def test_lab005_source_svg_is_valid_utf8_xml():
    path = LAB005_STATIC / "receipt-chain.svg"
    data = path.read_bytes()
    data.decode("utf-8")
    ET.parse(path)
    assert b"<title" in data
    assert b"<desc" in data
    assert b"Receipt" in data
    assert b"Request" in data
    assert b"VERIFIED" in data


def test_lab006_diagram_url_from_rendered_html():
    html = client.get("/labs/agent-containment-boundary").text
    srcs = re.findall(r'src="(/static/labs/006/[^"]+\.svg)"', html)
    assert srcs == ["/static/labs/006/control-plane.svg"]
    response = client.get(srcs[0])
    assert response.status_code == 200
    assert "image/svg+xml" in response.headers["content-type"]
    body = response.content
    assert len(body) > 100
    stripped = body.lstrip()
    assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg")
    body.decode("utf-8")
    ET.parse(io.BytesIO(body))
    source = LAB006_STATIC / "control-plane.svg"
    assert source.is_file()
    assert source.read_bytes() == body


def test_lab006_source_svg_is_valid_utf8_xml():
    path = LAB006_STATIC / "control-plane.svg"
    data = path.read_bytes()
    data.decode("utf-8")
    ET.parse(path)
    assert b"<title" in data
    assert b"<desc" in data
    assert b"Policy Decision Point" in data
    assert b"External Enforcement Point" in data


def test_lab007_diagram_url_from_rendered_html():
    html = client.get("/labs/containment-assurance").text
    srcs = re.findall(r'src="(/static/labs/007/[^"]+\.svg)"', html)
    assert srcs == ["/static/labs/007/assurance-boundary.svg"]
    response = client.get(srcs[0])
    assert response.status_code == 200
    assert "image/svg+xml" in response.headers["content-type"]
    body = response.content
    assert len(body) > 100
    stripped = body.lstrip()
    assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg")
    body.decode("utf-8")
    ET.parse(io.BytesIO(body))
    source = LAB007_STATIC / "assurance-boundary.svg"
    assert source.is_file()
    assert source.read_bytes() == body


def test_lab007_source_svg_is_valid_utf8_xml():
    path = LAB007_STATIC / "assurance-boundary.svg"
    data = path.read_bytes()
    data.decode("utf-8")
    ET.parse(path)
    assert b"<title" in data
    assert b"<desc" in data
    assert b"CONFIRMED" in data
    assert b"Assurance" in data or b"assurance" in data


def test_lab008_diagram_url_from_rendered_html():
    html = client.get("/labs/agent-threat-model").text
    srcs = re.findall(r'src="(/static/labs/008/[^"]+\.svg)"', html)
    assert srcs == [
        "/static/labs/008/agent-system-architecture.svg",
        "/static/labs/008/agent-data-flow.svg",
        "/static/labs/008/agent-threat-model.svg",
    ]
    for src in srcs:
        response = client.get(src)
        assert response.status_code == 200
        assert "image/svg+xml" in response.headers["content-type"]
        body = response.content
        assert len(body) > 100
        stripped = body.lstrip()
        assert stripped.startswith(b"<?xml") or stripped.startswith(b"<svg")
        body.decode("utf-8")
        ET.parse(io.BytesIO(body))
        source = LAB008_STATIC / src.rsplit("/", 1)[-1]
        assert source.is_file()
        assert source.read_bytes() == body


def test_lab008_source_svg_is_valid_utf8_xml():
    for name, needle in (
        ("agent-threat-model.svg", b"Protected Asset"),
        ("agent-system-architecture.svg", b"External containment"),
        ("agent-data-flow.svg", b"Public-model calls"),
    ):
        path = LAB008_STATIC / name
        data = path.read_bytes()
        data.decode("utf-8")
        ET.parse(path)
        assert b"<title" in data
        assert b"<desc" in data
        assert needle in data

def test_lab009_page_basics():
    html = client.get("/labs/five-minute-defense-clock").text
    assert "LAB 009 · THE FIVE-MINUTE DEFENSE CLOCK" in html
    assert "The Five-Minute" in html
    assert "Defense Clock" in html
    assert "When a credential alert arrives" in html
    assert 'data-preset="owner_unknown"' in html
    assert 'data-preset="production_dependency"' in html
    assert 'data-preset="verification_gap"' in html
    assert "/static/labs/009/lab.js" in html
    assert 'href="/labs/containment-assurance"' in html
    assert "EDITION_9_NEWSLETTER_URL" not in html
    assert "[EDITION_9_NEWSLETTER_URL]" not in html
    assert "not_performed" in html
    assert "Five-minute debrief" in html or "five-minute" in html.lower()


def test_lab009_api_start_and_step_smoke():
    start = client.post("/api/labs/009/start", json={"preset_id": "owner_unknown"}).json()
    assert start["execution"] == "not_performed"
    assert start["clock_display"] == "00:00"
    assert start["checkpoint_reached"] is False
    step = client.post(
        "/api/labs/009/step",
        json={
            "preset_id": "owner_unknown",
            "action_id": "acknowledge_alert",
            "elapsed_seconds": 0,
            "milestones_reached": [],
            "actions_taken": [],
            "facts_known": [],
            "evidence_ids": [],
        },
    ).json()
    assert step["execution"] == "not_performed"
    assert step["elapsed_seconds"] == 15
    assert step["clock_display"] == "00:15"
    assert any(m["kind"] == "alert_acknowledged" and m["reached"] for m in step["milestones"])


def test_lab009_newsletter_button_when_published(monkeypatch, tmp_path):
    catalog = tmp_path / "labs.yaml"
    dump(
        catalog,
        [
            valid_lab(
                id="009",
                edition_number=9,
                slug="five-minute-defense-clock",
                title="The Five-Minute Defense Clock",
                lab_url="/labs/five-minute-defense-clock",
                newsletter_url="https://example.com/edition-9",
                interactive=True,
            )
        ],
    )
    monkeypatch.setenv("CATALOG_PATH", str(catalog))
    reset_settings_cache()
    reset_catalog()
    html = client.get("/labs/five-minute-defense-clock").text
    assert "data-lab009-newsletter" in html
    assert "https://example.com/edition-9" in html
    assert "EDITION_9_NEWSLETTER_URL" not in html
