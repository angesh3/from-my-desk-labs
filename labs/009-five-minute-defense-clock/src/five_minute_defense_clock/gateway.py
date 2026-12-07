"""Lab 009 five-minute defense clock API."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .loader import Lab009Bundle, Lab009ConfigError, load_bundle
from .models import MAX_ID, PresetDetail, PresetMeta, StepRequest, StepResponse
from .service import get_preset, list_presets, start_run, step

router = APIRouter()
_bundle: Optional[Lab009Bundle] = None


def data_dir() -> Path:
    override = os.environ.get("LAB009_DATA_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / "examples"


def policy_dir() -> Path:
    override = os.environ.get("LAB009_POLICY_DIR")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2] / "policies"


def get_lab009_bundle() -> Lab009Bundle:
    global _bundle
    if _bundle is None:
        _bundle = load_bundle(data_dir(), policy_dir())
    return _bundle


def reset_lab009_bundle() -> None:
    global _bundle
    _bundle = None


class StartRequest(BaseModel):
    preset_id: str = Field(min_length=1, max_length=MAX_ID)


def _not_performed_detail(reason_code: str, reason: str, status: int = 400) -> HTTPException:
    return HTTPException(
        status_code=status,
        detail={
            "reason_code": reason_code,
            "reason": reason,
            "execution": "not_performed",
        },
    )


@router.get("/api/labs/009/presets", response_model=List[PresetMeta])
def presets() -> List[PresetMeta]:
    try:
        return list_presets(get_lab009_bundle())
    except Lab009ConfigError as exc:
        raise HTTPException(
            status_code=500, detail="Lab 009 configuration unavailable."
        ) from exc


@router.get("/api/labs/009/presets/{preset_id}", response_model=PresetDetail)
def preset_detail(preset_id: str) -> PresetDetail:
    bundle = get_lab009_bundle()
    if preset_id not in bundle.presets:
        raise _not_performed_detail("invalid_request", "Unknown preset.", status=404)
    return get_preset(bundle, preset_id)


@router.post("/api/labs/009/start", response_model=StepResponse)
def start(payload: StartRequest) -> StepResponse:
    bundle = get_lab009_bundle()
    if payload.preset_id not in bundle.presets:
        raise _not_performed_detail("invalid_request", "Unknown preset.", status=404)
    try:
        return start_run(bundle, payload.preset_id)
    except Lab009ConfigError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "reason_code": "policy_unavailable",
                "reason": "Lab 009 policy data is unavailable.",
                "execution": "not_performed",
            },
        ) from exc


@router.post("/api/labs/009/step", response_model=StepResponse)
def take_step(payload: StepRequest) -> StepResponse:
    bundle = get_lab009_bundle()
    if payload.preset_id not in bundle.presets:
        raise _not_performed_detail("invalid_request", "Unknown preset.", status=404)
    try:
        return step(bundle, payload)
    except ValueError as exc:
        code = str(exc)
        reasons = {
            "unknown_action": "Unknown action for this preset.",
            "action_already_taken": "That action was already taken in this run.",
            "action_requirements_unmet": "Required facts are not yet known for that action.",
        }
        raise _not_performed_detail("invalid_request", reasons.get(code, "Invalid step.")) from exc
    except Lab009ConfigError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "reason_code": "policy_unavailable",
                "reason": "Lab 009 policy data is unavailable.",
                "execution": "not_performed",
            },
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "reason_code": "invalid_request",
                "reason": "The service could not complete this evaluation.",
                "execution": "not_performed",
            },
        ) from exc
