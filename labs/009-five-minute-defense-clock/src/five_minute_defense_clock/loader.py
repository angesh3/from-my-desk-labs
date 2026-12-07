"""Load Lab 009 presets and policy."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import yaml

from .models import (
    ActionOption,
    EvidenceIndependence,
    MilestoneKind,
    OutcomeKind,
    PresetDetail,
)


class Lab009ConfigError(ValueError):
    """Raised when Lab 009 configuration cannot be loaded."""


def _enum(cls, value):
    if isinstance(value, cls):
        return value
    return cls(str(value).strip())


def _action(raw: dict) -> ActionOption:
    milestones = [
        _enum(MilestoneKind, item) for item in (raw.get("sets_milestones") or [])
    ]
    independence = _enum(
        EvidenceIndependence, raw.get("evidence_independence") or "none"
    )
    return ActionOption(
        action_id=str(raw["action_id"]),
        label=str(raw["label"]),
        description=str(raw.get("description") or ""),
        advances_seconds=int(raw.get("advances_seconds") or 0),
        requires_facts=[str(x) for x in (raw.get("requires_facts") or [])],
        grants_facts=[str(x) for x in (raw.get("grants_facts") or [])],
        sets_milestones=milestones,
        evidence_id=(str(raw["evidence_id"]) if raw.get("evidence_id") else None),
        evidence_independence=independence,
        evidence_summary=str(raw.get("evidence_summary") or ""),
        availability_note=str(raw.get("availability_note") or ""),
        residual_exposure=str(raw.get("residual_exposure") or ""),
        teaching_note=str(raw.get("teaching_note") or ""),
        path_quality=str(raw.get("path_quality") or "sensible"),  # type: ignore[arg-type]
    )


def _preset(raw: dict) -> PresetDetail:
    actions = [_action(item) for item in (raw.get("actions") or [])]
    return PresetDetail(
        id=str(raw["id"]),
        title=str(raw["title"]),
        short_description=str(raw.get("short_description") or ""),
        category=str(raw.get("category") or "defense"),
        expected_outcome=_enum(OutcomeKind, raw.get("expected_outcome") or "incomplete"),
        opening_alert=str(raw.get("opening_alert") or ""),
        initial_facts=[str(x) for x in (raw.get("initial_facts") or [])],
        sensible_path=[str(x) for x in (raw.get("sensible_path") or [])],
        delay_or_risk_path=[str(x) for x in (raw.get("delay_or_risk_path") or [])],
        preparation_record=str(raw.get("preparation_record") or ""),
        actions=actions,
    )


class Lab009Bundle:
    def __init__(
        self,
        presets: Dict[str, PresetDetail],
        policy: dict,
        policy_version: str,
    ) -> None:
        self.presets = presets
        self.policy = policy
        self.policy_version = policy_version

    def list_preset_ids(self) -> List[str]:
        return list(self.presets.keys())


def load_bundle(data_dir: Path, policy_dir: Path) -> Lab009Bundle:
    presets_path = data_dir / "presets.yaml"
    policy_path = policy_dir / "defense-clock-policy.yaml"
    if not presets_path.is_file():
        raise Lab009ConfigError(f"Missing presets file: {presets_path}")
    if not policy_path.is_file():
        raise Lab009ConfigError(f"Missing policy file: {policy_path}")

    try:
        presets_raw = yaml.safe_load(presets_path.read_text(encoding="utf-8")) or {}
        policy_raw = yaml.safe_load(policy_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise Lab009ConfigError("Lab 009 YAML could not be parsed.") from exc

    items = presets_raw.get("presets") if isinstance(presets_raw, dict) else None
    if not isinstance(items, list) or not items:
        raise Lab009ConfigError("Lab 009 presets.yaml must define a non-empty presets list.")

    presets: Dict[str, PresetDetail] = {}
    for raw in items:
        if not isinstance(raw, dict):
            raise Lab009ConfigError("Each preset must be a mapping.")
        preset = _preset(raw)
        if preset.id in presets:
            raise Lab009ConfigError(f"Duplicate preset id: {preset.id}")
        presets[preset.id] = preset

    if len(presets) != 3:
        raise Lab009ConfigError("Lab 009 requires exactly three presets.")

    required = {"owner_unknown", "production_dependency", "verification_gap"}
    if set(presets) != required:
        raise Lab009ConfigError(
            f"Lab 009 presets must be exactly {sorted(required)}; got {sorted(presets)}."
        )

    policy_version = str(
        (policy_raw.get("policy_version") if isinstance(policy_raw, dict) else None)
        or "lab009-defense-clock-v1"
    )
    return Lab009Bundle(presets=presets, policy=policy_raw or {}, policy_version=policy_version)
