"""Typed models for Lab 009 five-minute defense clock."""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


CHECKPOINT_SECONDS = 300  # 05:00 simulated minutes
MAX_ID = 120
MAX_TEXT = 800
MAX_LIST = 40


class MilestoneKind(str, Enum):
    alert_acknowledged = "alert_acknowledged"
    containment_applied = "containment_applied"
    containment_verified = "containment_verified"


class RunStatus(str, Enum):
    ready = "ready"
    in_progress = "in_progress"
    checkpoint = "checkpoint"


class EvidenceIndependence(str, Enum):
    independent = "independent"
    self_report = "self_report"
    none = "none"


class OutcomeKind(str, Enum):
    applied_and_verified = "applied_and_verified"
    applied_not_verified = "applied_not_verified"
    delayed_or_uncertain = "delayed_or_uncertain"
    disruption_risk = "disruption_risk"
    incomplete = "incomplete"


def format_clock(seconds: int) -> str:
    seconds = max(0, int(seconds))
    minutes, secs = divmod(seconds, 60)
    return f"{minutes:02d}:{secs:02d}"


class MilestoneRecord(BaseModel):
    kind: MilestoneKind
    label: str
    reached: bool = False
    at_seconds: Optional[int] = None
    at_clock: Optional[str] = None
    note: str = ""


class ActionOption(BaseModel):
    action_id: str = Field(min_length=1, max_length=MAX_ID)
    label: str = Field(min_length=1, max_length=MAX_TEXT)
    description: str = Field(default="", max_length=MAX_TEXT)
    advances_seconds: int = Field(ge=0, le=CHECKPOINT_SECONDS)
    requires_facts: List[str] = Field(default_factory=list, max_length=MAX_LIST)
    grants_facts: List[str] = Field(default_factory=list, max_length=MAX_LIST)
    sets_milestones: List[MilestoneKind] = Field(default_factory=list, max_length=3)
    evidence_id: Optional[str] = Field(default=None, max_length=MAX_ID)
    evidence_independence: EvidenceIndependence = EvidenceIndependence.none
    evidence_summary: str = Field(default="", max_length=MAX_TEXT)
    availability_note: str = Field(default="", max_length=MAX_TEXT)
    residual_exposure: str = Field(default="", max_length=MAX_TEXT)
    teaching_note: str = Field(default="", max_length=MAX_TEXT)
    path_quality: Literal["sensible", "delay", "uncertain", "disruption"] = "sensible"


class EvidenceItem(BaseModel):
    evidence_id: str
    summary: str
    independence: EvidenceIndependence
    at_seconds: int
    at_clock: str


class ActionTaken(BaseModel):
    action_id: str
    label: str
    advances_seconds: int
    at_seconds: int
    at_clock: str
    path_quality: str
    teaching_note: str = ""


class Debrief(BaseModel):
    checkpoint_clock: str = "05:00"
    elapsed_seconds: int
    what_changed: List[str] = Field(default_factory=list)
    independently_verified: List[str] = Field(default_factory=list)
    still_unknown: List[str] = Field(default_factory=list)
    availability_tradeoff: str = ""
    residual_exposure: str = ""
    preparation_record: str = ""
    outcome: OutcomeKind
    outcome_label: str
    lab007_bridge: str = (
        "Independent verification is the same lesson as Lab 007 Containment Assurance: "
        "a command, ticket, or self-report is not proof. "
        "See /labs/containment-assurance."
    )
    five_minutes_note: str = (
        "Five minutes is an exercise constraint for this tabletop, not a universal SLA."
    )


class StepRequest(BaseModel):
    preset_id: str = Field(min_length=1, max_length=MAX_ID)
    action_id: str = Field(min_length=1, max_length=MAX_ID)
    elapsed_seconds: int = Field(default=0, ge=0, le=10_000)
    milestones_reached: List[MilestoneKind] = Field(default_factory=list, max_length=3)
    milestone_at_seconds: Dict[str, int] = Field(default_factory=dict, max_length=3)
    actions_taken: List[str] = Field(default_factory=list, max_length=MAX_LIST)
    facts_known: List[str] = Field(default_factory=list, max_length=MAX_LIST)
    evidence_ids: List[str] = Field(default_factory=list, max_length=MAX_LIST)

    @field_validator("actions_taken", "facts_known", "evidence_ids")
    @classmethod
    def _trim_ids(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        for item in values:
            text = str(item).strip()[:MAX_ID]
            if text and text not in cleaned:
                cleaned.append(text)
            if len(cleaned) >= MAX_LIST:
                break
        return cleaned

    @field_validator("milestones_reached")
    @classmethod
    def _normalize_milestones(cls, values: List) -> List[MilestoneKind]:
        cleaned: List[MilestoneKind] = []
        for item in values:
            kind = item if isinstance(item, MilestoneKind) else MilestoneKind(str(item))
            if kind not in cleaned:
                cleaned.append(kind)
        return cleaned


class StepResponse(BaseModel):
    evaluation_id: str
    preset_id: str
    title: str
    status: RunStatus
    elapsed_seconds: int
    clock_display: str
    checkpoint_seconds: int = CHECKPOINT_SECONDS
    checkpoint_clock: str = "05:00"
    checkpoint_reached: bool
    milestones: List[MilestoneRecord]
    available_actions: List[ActionOption]
    actions_taken: List[ActionTaken]
    facts_known: List[str]
    evidence_log: List[EvidenceItem]
    last_action_note: str = ""
    availability_note: str = ""
    residual_exposure: str = ""
    debrief: Optional[Debrief] = None
    reason_codes: List[str] = Field(default_factory=list)
    summary: str = ""
    execution: Literal["not_performed"] = "not_performed"
    policy_version: str = "lab009-defense-clock-v1"


class PresetMeta(BaseModel):
    id: str
    title: str
    short_description: str
    category: str
    expected_outcome: OutcomeKind
    opening_alert: str


class PresetDetail(PresetMeta):
    initial_facts: List[str] = Field(default_factory=list)
    sensible_path: List[str] = Field(default_factory=list)
    delay_or_risk_path: List[str] = Field(default_factory=list)
    preparation_record: str = ""
    actions: List[ActionOption] = Field(default_factory=list)
