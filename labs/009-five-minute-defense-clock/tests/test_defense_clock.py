"""Unit tests for Lab 009 five-minute defense clock."""

from __future__ import annotations

from pathlib import Path

import pytest

from five_minute_defense_clock.clock import apply_step, initial_state
from five_minute_defense_clock.loader import Lab009ConfigError, load_bundle
from five_minute_defense_clock.models import (
    CHECKPOINT_SECONDS,
    MilestoneKind,
    OutcomeKind,
    StepRequest,
    format_clock,
)
from five_minute_defense_clock.service import list_presets, start_run, step

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples"
POLICY = ROOT / "policies"


@pytest.fixture(scope="module")
def bundle():
    return load_bundle(DATA, POLICY)


def _run_path(bundle, preset_id: str, action_ids):
    state = start_run(bundle, preset_id)
    assert state.execution == "not_performed"
    assert state.elapsed_seconds == 0
    assert state.clock_display == "00:00"
    for action_id in action_ids:
        req = StepRequest(
            preset_id=preset_id,
            action_id=action_id,
            elapsed_seconds=state.elapsed_seconds,
            milestones_reached=[
                m.kind for m in state.milestones if m.reached
            ],
            milestone_at_seconds={
                m.kind.value: m.at_seconds
                for m in state.milestones
                if m.reached and m.at_seconds is not None
            },
            actions_taken=[row.action_id for row in state.actions_taken],
            facts_known=state.facts_known,
            evidence_ids=[item.evidence_id for item in state.evidence_log],
        )
        state = step(bundle, req)
        assert state.execution == "not_performed"
    return state


def test_loads_exactly_three_presets(bundle):
    presets = list_presets(bundle)
    assert len(presets) == 3
    assert {p.id for p in presets} == {
        "owner_unknown",
        "production_dependency",
        "verification_gap",
    }


def test_format_clock_and_checkpoint_constant():
    assert format_clock(0) == "00:00"
    assert format_clock(65) == "01:05"
    assert format_clock(300) == "05:00"
    assert CHECKPOINT_SECONDS == 300


def test_owner_unknown_sensible_path_reaches_verified(bundle):
    state = _run_path(
        bundle,
        "owner_unknown",
        [
            "acknowledge_alert",
            "search_owner_directory",
            "check_dependency_map",
            "apply_temporary_restriction",
            "inspect_independent_evidence",
        ],
    )
    assert state.checkpoint_reached is True
    assert state.elapsed_seconds == CHECKPOINT_SECONDS
    assert state.clock_display == "05:00"
    verified = next(m for m in state.milestones if m.kind == MilestoneKind.containment_verified)
    assert verified.reached is True
    assert verified.at_seconds == 300
    assert verified.at_clock == "05:00"
    reached = {m.kind for m in state.milestones if m.reached}
    assert MilestoneKind.alert_acknowledged in reached
    assert MilestoneKind.containment_applied in reached
    assert MilestoneKind.containment_verified in reached
    assert state.debrief is not None
    assert state.debrief.outcome == OutcomeKind.applied_and_verified
    assert "containment-assurance" in state.debrief.lab007_bridge


def test_owner_unknown_delay_path_leaves_uncertainty(bundle):
    state = _run_path(
        bundle,
        "owner_unknown",
        ["acknowledge_alert", "broadcast_slack_hunt", "escalate_without_owner"],
    )
    # May or may not hit checkpoint depending on sum; force another delay if needed.
    while not state.checkpoint_reached and state.available_actions:
        action = state.available_actions[0]
        state = step(
            bundle,
            StepRequest(
                preset_id="owner_unknown",
                action_id=action.action_id,
                elapsed_seconds=state.elapsed_seconds,
                milestones_reached=[m.kind for m in state.milestones if m.reached],
                actions_taken=[row.action_id for row in state.actions_taken],
                facts_known=state.facts_known,
                evidence_ids=[item.evidence_id for item in state.evidence_log],
            ),
        )
    assert state.execution == "not_performed"
    reached = {m.kind for m in state.milestones if m.reached}
    assert MilestoneKind.containment_verified not in reached


def test_production_dependency_sensible_and_disruption(bundle):
    good = _run_path(
        bundle,
        "production_dependency",
        [
            "acknowledge_alert",
            "assess_preapproved_restriction",
            "apply_preapproved_restriction",
            "verify_restriction_evidence",
        ],
    )
    assert good.checkpoint_reached is True
    assert good.debrief.outcome == OutcomeKind.applied_and_verified
    assert "availability" in good.debrief.availability_tradeoff.lower() or good.availability_note

    bad = _run_path(
        bundle,
        "production_dependency",
        ["acknowledge_alert", "full_revoke_now", "wait_for_emergency_approval"],
    )
    assert bad.checkpoint_reached is True
    reached = {m.kind for m in bad.milestones if m.reached}
    assert MilestoneKind.containment_applied in reached
    assert MilestoneKind.containment_verified not in reached
    assert bad.debrief.outcome == OutcomeKind.disruption_risk
    assert "disruption" in bad.debrief.outcome_label.lower()
    assert "safe" not in bad.debrief.outcome_label.lower()
    assert any(
        "not independent" in item.lower() or "self-report" in item.lower()
        for item in bad.debrief.still_unknown
    )


def test_verification_gap_rejects_self_report_verification(bundle):
    state = start_run(bundle, "verification_gap")
    state = step(
        bundle,
        StepRequest(
            preset_id="verification_gap",
            action_id="acknowledge_alert",
            elapsed_seconds=0,
            milestones_reached=[],
            actions_taken=[],
            facts_known=state.facts_known,
            evidence_ids=[],
        ),
    )
    state = step(
        bundle,
        StepRequest(
            preset_id="verification_gap",
            action_id="mark_verified_without_evidence",
            elapsed_seconds=state.elapsed_seconds,
            milestones_reached=[m.kind for m in state.milestones if m.reached],
            actions_taken=[row.action_id for row in state.actions_taken],
            facts_known=state.facts_known,
            evidence_ids=[item.evidence_id for item in state.evidence_log],
        ),
    )
    reached = {m.kind for m in state.milestones if m.reached}
    assert MilestoneKind.containment_verified not in reached
    assert "verification.rejected_non_independent" in state.reason_codes


def test_verification_gap_sensible_path_applied_not_verified(bundle):
    state = _run_path(
        bundle,
        "verification_gap",
        [
            "acknowledge_alert",
            "confirm_applied_in_control_plane",
            "request_independent_telemetry",
            "accept_incomplete_evidence",
        ],
    )
    assert state.checkpoint_reached is True
    reached = {m.kind for m in state.milestones if m.reached}
    assert MilestoneKind.containment_applied in reached
    assert MilestoneKind.containment_verified not in reached
    assert state.debrief.outcome == OutcomeKind.applied_not_verified
    assert any("independently verified" in x.lower() or "not been independently" in x.lower() for x in state.debrief.still_unknown)


def test_reset_equivalent_to_fresh_start(bundle):
    mid = _run_path(bundle, "owner_unknown", ["acknowledge_alert", "search_owner_directory"])
    assert mid.elapsed_seconds > 0
    fresh = initial_state(bundle, "owner_unknown")
    assert fresh.elapsed_seconds == 0
    assert fresh.actions_taken == []
    assert all(not m.reached for m in fresh.milestones)


def test_switching_preset_is_fresh_run(bundle):
    a = _run_path(bundle, "owner_unknown", ["acknowledge_alert"])
    b = start_run(bundle, "production_dependency")
    assert a.preset_id != b.preset_id
    assert b.elapsed_seconds == 0
    assert b.actions_taken == []


def test_unknown_action_rejected(bundle):
    with pytest.raises(ValueError, match="unknown_action"):
        apply_step(
            bundle,
            StepRequest(
                preset_id="owner_unknown",
                action_id="not_a_real_action",
                elapsed_seconds=0,
            ),
        )


def test_loader_requires_three_named_presets(tmp_path):
    data = tmp_path / "examples"
    policy = tmp_path / "policies"
    data.mkdir()
    policy.mkdir()
    (data / "presets.yaml").write_text("presets: []\n", encoding="utf-8")
    (policy / "defense-clock-policy.yaml").write_text(
        "policy_version: x\n", encoding="utf-8"
    )
    with pytest.raises(Lab009ConfigError):
        load_bundle(data, policy)


def test_verification_at_or_before_checkpoint_counts(bundle):
    # Completion at exactly 05:00 counts.
    at_checkpoint = apply_step(
        bundle,
        StepRequest(
            preset_id="owner_unknown",
            action_id="inspect_independent_evidence",
            elapsed_seconds=195,
            milestones_reached=[
                MilestoneKind.alert_acknowledged,
                MilestoneKind.containment_applied,
            ],
            actions_taken=[
                "acknowledge_alert",
                "search_owner_directory",
                "check_dependency_map",
                "apply_temporary_restriction",
            ],
            facts_known=["owner_known", "dependencies_known"],
            evidence_ids=["evid-owner-unknown-restrict-cmd"],
        ),
    )
    assert at_checkpoint.elapsed_seconds == 300
    assert at_checkpoint.checkpoint_reached is True
    assert any(
        m.kind == MilestoneKind.containment_verified and m.reached and m.at_seconds == 300
        for m in at_checkpoint.milestones
    )
    assert at_checkpoint.debrief.outcome == OutcomeKind.applied_and_verified

    # Completion one second before 05:00 also counts (synthetic 104s advance).
    before = apply_step(
        bundle,
        StepRequest(
            preset_id="owner_unknown",
            action_id="inspect_independent_evidence",
            elapsed_seconds=194,
            milestones_reached=[
                MilestoneKind.alert_acknowledged,
                MilestoneKind.containment_applied,
            ],
            actions_taken=[
                "acknowledge_alert",
                "search_owner_directory",
                "check_dependency_map",
                "apply_temporary_restriction",
            ],
            facts_known=["owner_known", "dependencies_known"],
            evidence_ids=["evid-owner-unknown-restrict-cmd"],
        ),
    )
    assert before.elapsed_seconds == 299
    assert before.checkpoint_reached is False
    assert any(
        m.kind == MilestoneKind.containment_verified and m.reached and m.at_seconds == 299
        for m in before.milestones
    )


def test_verification_after_checkpoint_not_credited(bundle):
    # Action spans past 05:00: completion time 05:01 is not credited.
    late = apply_step(
        bundle,
        StepRequest(
            preset_id="owner_unknown",
            action_id="inspect_independent_evidence",
            elapsed_seconds=196,
            milestones_reached=[
                MilestoneKind.alert_acknowledged,
                MilestoneKind.containment_applied,
            ],
            actions_taken=[
                "acknowledge_alert",
                "search_owner_directory",
                "check_dependency_map",
                "apply_temporary_restriction",
            ],
            facts_known=["owner_known", "dependencies_known"],
            evidence_ids=["evid-owner-unknown-restrict-cmd"],
        ),
    )
    assert late.elapsed_seconds == 301
    assert late.clock_display == "05:01"
    assert late.checkpoint_reached is True
    assert "result.after_checkpoint" in late.reason_codes
    assert "verification.after_checkpoint" in late.reason_codes
    assert not any(
        m.kind == MilestoneKind.containment_verified and m.reached
        for m in late.milestones
    )
    assert late.debrief is not None
    assert late.debrief.outcome == OutcomeKind.applied_not_verified

    # Further steps after the checkpoint cannot change the frozen result.
    frozen = apply_step(
        bundle,
        StepRequest(
            preset_id="owner_unknown",
            action_id="inspect_independent_evidence",
            elapsed_seconds=late.elapsed_seconds,
            milestones_reached=[
                m.kind for m in late.milestones if m.reached
            ],
            actions_taken=[row.action_id for row in late.actions_taken],
            facts_known=late.facts_known,
            evidence_ids=[item.evidence_id for item in late.evidence_log],
        ),
    )
    assert frozen.checkpoint_reached is True
    assert "checkpoint.already_reached" in frozen.reason_codes
    assert not any(
        m.kind == MilestoneKind.containment_verified and m.reached
        for m in frozen.milestones
    )


def test_ticket_and_self_report_never_verify(bundle):
    ticket = _run_path(
        bundle,
        "verification_gap",
        ["acknowledge_alert", "accept_ticket_as_proof"],
    )
    assert not any(
        m.kind == MilestoneKind.containment_verified and m.reached
        for m in ticket.milestones
    )
    assert all(
        item.independence.value != "independent" or "Partial" in item.summary
        for item in ticket.evidence_log
    ) or ticket.evidence_log[0].independence.value == "self_report"

    self_report = _run_path(
        bundle,
        "verification_gap",
        ["acknowledge_alert", "mark_verified_without_evidence"],
    )
    assert not any(
        m.kind == MilestoneKind.containment_verified and m.reached
        for m in self_report.milestones
    )
    assert "verification.rejected_non_independent" in self_report.reason_codes
