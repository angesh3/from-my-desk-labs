"""Service helpers for Lab 009."""

from __future__ import annotations

from typing import List

from .clock import apply_step, initial_state
from .loader import Lab009Bundle
from .models import PresetDetail, PresetMeta, StepRequest, StepResponse


def list_presets(bundle: Lab009Bundle) -> List[PresetMeta]:
    rows: List[PresetMeta] = []
    for preset in bundle.presets.values():
        rows.append(
            PresetMeta(
                id=preset.id,
                title=preset.title,
                short_description=preset.short_description,
                category=preset.category,
                expected_outcome=preset.expected_outcome,
                opening_alert=preset.opening_alert,
            )
        )
    return rows


def get_preset(bundle: Lab009Bundle, preset_id: str) -> PresetDetail:
    return bundle.presets[preset_id]


def start_run(bundle: Lab009Bundle, preset_id: str) -> StepResponse:
    return initial_state(bundle, preset_id)


def step(bundle: Lab009Bundle, request: StepRequest) -> StepResponse:
    return apply_step(bundle, request)
