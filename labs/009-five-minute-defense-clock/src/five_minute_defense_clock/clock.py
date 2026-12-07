"""Deterministic defense-clock step engine."""

from __future__ import annotations

import uuid
from typing import Dict, List, Optional, Set

from .loader import Lab009Bundle
from .models import (
    CHECKPOINT_SECONDS,
    ActionOption,
    ActionTaken,
    Debrief,
    EvidenceIndependence,
    EvidenceItem,
    MilestoneKind,
    MilestoneRecord,
    OutcomeKind,
    PresetDetail,
    RunStatus,
    StepRequest,
    StepResponse,
    format_clock,
)

MILESTONE_LABELS = {
    MilestoneKind.alert_acknowledged: "Alert acknowledged",
    MilestoneKind.containment_applied: "Containment applied",
    MilestoneKind.containment_verified: "Containment verified",
}


def _milestone_records(
    reached: Set[MilestoneKind],
    at_map: Dict[MilestoneKind, int],
    notes: Dict[MilestoneKind, str],
) -> List[MilestoneRecord]:
    records: List[MilestoneRecord] = []
    for kind in MilestoneKind:
        at = at_map.get(kind)
        records.append(
            MilestoneRecord(
                kind=kind,
                label=MILESTONE_LABELS[kind],
                reached=kind in reached,
                at_seconds=at,
                at_clock=format_clock(at) if at is not None else None,
                note=notes.get(kind, ""),
            )
        )
    return records


def _available_actions(
    preset: PresetDetail,
    taken: Set[str],
    facts: Set[str],
    checkpoint_reached: bool,
) -> List[ActionOption]:
    if checkpoint_reached:
        return []
    available: List[ActionOption] = []
    for action in preset.actions:
        if action.action_id in taken:
            continue
        if any(req not in facts for req in action.requires_facts):
            continue
        available.append(action)
    return available


def _build_debrief(
    preset: PresetDetail,
    elapsed: int,
    reached: Set[MilestoneKind],
    at_map: Dict[MilestoneKind, int],
    taken_rows: List[ActionTaken],
    evidence: List[EvidenceItem],
    availability_note: str,
    residual_exposure: str,
) -> Debrief:
    what_changed: List[str] = []
    for kind in MilestoneKind:
        if kind in reached and kind in at_map:
            what_changed.append(
                f"{MILESTONE_LABELS[kind]} at {format_clock(at_map[kind])}."
            )
    for row in taken_rows:
        what_changed.append(
            f"Action “{row.label}” at {row.at_clock} (+{row.advances_seconds}s)."
        )

    independently_verified: List[str] = []
    still_unknown: List[str] = []
    for item in evidence:
        if item.independence == EvidenceIndependence.independent:
            independently_verified.append(f"{item.summary} ({item.at_clock})")
        elif item.independence == EvidenceIndependence.self_report:
            still_unknown.append(
                f"Self-report or ticket note is not independent proof: {item.summary}"
            )

    if MilestoneKind.containment_applied not in reached:
        still_unknown.append("No containment action has been recorded as applied.")
    if MilestoneKind.containment_verified not in reached:
        still_unknown.append(
            "Containment has not been independently verified."
        )
    if not independently_verified and MilestoneKind.containment_verified not in reached:
        still_unknown.append(
            "Missing independent control-plane evidence cannot produce a verified result."
        )

    applied = MilestoneKind.containment_applied in reached
    verified = MilestoneKind.containment_verified in reached
    delayed = any(row.path_quality in {"delay", "uncertain"} for row in taken_rows)
    disruption = any(row.path_quality == "disruption" for row in taken_rows)

    # Disruption takes priority over “applied”: applying a blunt revoke is not “safe.”
    if disruption:
        outcome = OutcomeKind.disruption_risk
        outcome_label = "Containment choice risks service disruption"
    elif applied and verified:
        outcome = OutcomeKind.applied_and_verified
        outcome_label = "Applied and independently verified"
    elif applied and not verified:
        outcome = OutcomeKind.applied_not_verified
        outcome_label = "Applied, but not independently verified"
    elif delayed or not applied:
        outcome = OutcomeKind.delayed_or_uncertain
        outcome_label = "Delayed, incomplete, or still uncertain"
    else:
        outcome = OutcomeKind.incomplete
        outcome_label = "Incomplete at the five-minute checkpoint"

    return Debrief(
        elapsed_seconds=elapsed,
        what_changed=what_changed,
        independently_verified=independently_verified,
        still_unknown=still_unknown,
        availability_tradeoff=availability_note
        or "No availability tradeoff was recorded for the chosen path.",
        residual_exposure=residual_exposure
        or "Residual exposure remains unknown without independent evidence.",
        preparation_record=preset.preparation_record,
        outcome=outcome,
        outcome_label=outcome_label,
    )


def initial_state(bundle: Lab009Bundle, preset_id: str) -> StepResponse:
    if preset_id not in bundle.presets:
        raise KeyError(preset_id)
    preset = bundle.presets[preset_id]
    facts = set(preset.initial_facts)
    milestones = _milestone_records(set(), {}, {})
    available = _available_actions(preset, set(), facts, False)
    return StepResponse(
        evaluation_id=str(uuid.uuid4()),
        preset_id=preset.id,
        title=preset.title,
        status=RunStatus.ready,
        elapsed_seconds=0,
        clock_display="00:00",
        checkpoint_reached=False,
        milestones=milestones,
        available_actions=available,
        actions_taken=[],
        facts_known=sorted(facts),
        evidence_log=[],
        summary=preset.opening_alert,
        policy_version=bundle.policy_version,
    )


def apply_step(bundle: Lab009Bundle, request: StepRequest) -> StepResponse:
    if request.preset_id not in bundle.presets:
        raise KeyError(request.preset_id)
    preset = bundle.presets[request.preset_id]

    if request.elapsed_seconds >= CHECKPOINT_SECONDS:
        # Checkpoint already reached: return frozen debrief state without advancing.
        reached = set(request.milestones_reached)
        at_map = {kind: min(request.elapsed_seconds, CHECKPOINT_SECONDS) for kind in reached}
        taken_rows: List[ActionTaken] = []
        evidence: List[EvidenceItem] = []
        debrief = _build_debrief(
            preset,
            request.elapsed_seconds,
            reached,
            at_map,
            taken_rows,
            evidence,
            "",
            "",
        )
        return StepResponse(
            evaluation_id=str(uuid.uuid4()),
            preset_id=preset.id,
            title=preset.title,
            status=RunStatus.checkpoint,
            elapsed_seconds=request.elapsed_seconds,
            clock_display=format_clock(request.elapsed_seconds),
            checkpoint_reached=True,
            milestones=_milestone_records(reached, at_map, {}),
            available_actions=[],
            actions_taken=[],
            facts_known=list(request.facts_known),
            evidence_log=[],
            debrief=debrief,
            reason_codes=["checkpoint.already_reached"],
            summary="The five-minute checkpoint has already been reached for this run.",
            policy_version=bundle.policy_version,
        )

    action_map = {action.action_id: action for action in preset.actions}
    if request.action_id not in action_map:
        raise ValueError("unknown_action")
    action = action_map[request.action_id]

    taken_ids = set(request.actions_taken)
    if action.action_id in taken_ids:
        raise ValueError("action_already_taken")

    facts = set(request.facts_known) | set(preset.initial_facts)
    if any(req not in facts for req in action.requires_facts):
        raise ValueError("action_requirements_unmet")

    elapsed_before = int(request.elapsed_seconds)
    # Completion time decides whether this action's results count at the checkpoint.
    completion = elapsed_before + int(action.advances_seconds)
    counts_for_checkpoint = completion <= CHECKPOINT_SECONDS
    checkpoint_reached = completion >= CHECKPOINT_SECONDS

    reached = set(request.milestones_reached)
    at_map: Dict[MilestoneKind, int] = {}
    notes: Dict[MilestoneKind, str] = {}
    # Preserve prior milestone completion times when the client supplies them.
    for kind in reached:
        prior_at = request.milestone_at_seconds.get(kind.value)
        if prior_at is None:
            prior_at = request.milestone_at_seconds.get(kind.name)
        if prior_at is not None:
            at_map[kind] = int(prior_at)
        else:
            at_map[kind] = elapsed_before
        notes[kind] = "Previously reached in this run."

    reason_codes = [f"action.{action.action_id}"]

    if counts_for_checkpoint:
        # Apply non-verification milestones first so same-action apply+verify can succeed.
        for kind in action.sets_milestones:
            if kind == MilestoneKind.containment_verified:
                continue
            if kind not in reached:
                reached.add(kind)
                at_map[kind] = completion
                notes[kind] = action.teaching_note or action.label

        if MilestoneKind.containment_verified in action.sets_milestones:
            if action.evidence_independence != EvidenceIndependence.independent:
                notes[MilestoneKind.containment_verified] = (
                    "Not marked verified: acknowledgement, ticket notes, or self-report "
                    "are not independent proof."
                )
            elif MilestoneKind.containment_applied not in reached:
                notes[MilestoneKind.containment_verified] = (
                    "Not marked verified: containment must be applied before it can be verified."
                )
            elif MilestoneKind.containment_verified not in reached:
                reached.add(MilestoneKind.containment_verified)
                at_map[MilestoneKind.containment_verified] = completion
                notes[MilestoneKind.containment_verified] = (
                    action.teaching_note or "Independent evidence confirmed containment."
                )

        facts.update(action.grants_facts)
    else:
        reason_codes.append("result.after_checkpoint")
        notes[MilestoneKind.containment_verified] = (
            notes.get(MilestoneKind.containment_verified)
            or "Result completed after 05:00 and was not credited to the checkpoint."
        )

    taken_ids.add(action.action_id)

    taken_row = ActionTaken(
        action_id=action.action_id,
        label=action.label,
        advances_seconds=action.advances_seconds,
        at_seconds=completion,
        at_clock=format_clock(completion),
        path_quality=action.path_quality,
        teaching_note=(
            action.teaching_note
            if counts_for_checkpoint
            else (
                (action.teaching_note + " " if action.teaching_note else "")
                + "Completed after 05:00; not credited to the five-minute checkpoint."
            ).strip()
        ),
    )

    # Reconstruct prior taken rows as lightweight history from ids (labels from preset).
    prior_rows: List[ActionTaken] = []
    for action_id in request.actions_taken:
        prior = action_map.get(action_id)
        if not prior:
            continue
        prior_rows.append(
            ActionTaken(
                action_id=prior.action_id,
                label=prior.label,
                advances_seconds=prior.advances_seconds,
                at_seconds=min(elapsed_before, CHECKPOINT_SECONDS),
                at_clock=format_clock(min(elapsed_before, CHECKPOINT_SECONDS)),
                path_quality=prior.path_quality,
                teaching_note=prior.teaching_note,
            )
        )
    all_rows = prior_rows + [taken_row]

    # Evidence credited only for actions whose completion is at or before 05:00.
    full_evidence: List[EvidenceItem] = []
    cursor = 0
    credited_action_ids = list(request.actions_taken)
    if counts_for_checkpoint:
        credited_action_ids = credited_action_ids + [action.action_id]
    for action_id in credited_action_ids:
        prior = action_map.get(action_id)
        if not prior or not prior.evidence_id or not prior.evidence_summary:
            continue
        cursor = cursor + prior.advances_seconds
        at = completion if action_id == action.action_id else min(cursor, CHECKPOINT_SECONDS)
        if at > CHECKPOINT_SECONDS and action_id != action.action_id:
            continue
        if action_id == action.action_id and not counts_for_checkpoint:
            continue
        full_evidence.append(
            EvidenceItem(
                evidence_id=prior.evidence_id,
                summary=prior.evidence_summary,
                independence=prior.evidence_independence,
                at_seconds=at,
                at_clock=format_clock(at),
            )
        )

    availability_note = action.availability_note if counts_for_checkpoint else ""
    residual_exposure = action.residual_exposure if counts_for_checkpoint else ""
    # Prefer the latest credited residual/availability notes from history when late.
    if not counts_for_checkpoint:
        for action_id in reversed(request.actions_taken):
            prior = action_map.get(action_id)
            if not prior:
                continue
            if not residual_exposure and prior.residual_exposure:
                residual_exposure = prior.residual_exposure
            if not availability_note and prior.availability_note:
                availability_note = prior.availability_note
            if residual_exposure and availability_note:
                break

    debrief: Optional[Debrief] = None
    status = RunStatus.checkpoint if checkpoint_reached else RunStatus.in_progress
    if checkpoint_reached:
        debrief = _build_debrief(
            preset,
            completion,
            reached,
            at_map,
            [row for row in all_rows if row.at_seconds <= CHECKPOINT_SECONDS],
            full_evidence,
            availability_note,
            residual_exposure,
        )

    available = _available_actions(preset, taken_ids, facts, checkpoint_reached)

    if checkpoint_reached:
        reason_codes.append("checkpoint.reached")
    if (
        MilestoneKind.containment_verified in action.sets_milestones
        and MilestoneKind.containment_verified not in reached
    ):
        reason_codes.append("verification.rejected_non_independent")
    if not counts_for_checkpoint and MilestoneKind.containment_verified in action.sets_milestones:
        reason_codes.append("verification.after_checkpoint")

    if not checkpoint_reached:
        summary = f"Clock {format_clock(completion)}. {action.label}."
    elif counts_for_checkpoint:
        summary = f"Five-minute checkpoint reached at {format_clock(completion)}."
    else:
        summary = (
            f"Five-minute checkpoint closed at 05:00. "
            f"Action completed at {format_clock(completion)} and was not credited."
        )

    return StepResponse(
        evaluation_id=str(uuid.uuid4()),
        preset_id=preset.id,
        title=preset.title,
        status=status,
        elapsed_seconds=completion,
        clock_display=format_clock(completion),
        checkpoint_reached=checkpoint_reached,
        milestones=_milestone_records(reached, at_map, notes),
        available_actions=available,
        actions_taken=all_rows,
        facts_known=sorted(facts),
        evidence_log=full_evidence,
        last_action_note=(
            action.teaching_note or action.description
            if counts_for_checkpoint
            else "Completed after 05:00; result not credited to the checkpoint."
        ),
        availability_note=availability_note,
        residual_exposure=residual_exposure,
        debrief=debrief,
        reason_codes=reason_codes,
        summary=summary,
        policy_version=bundle.policy_version,
    )
