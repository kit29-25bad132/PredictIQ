"""Backward-compatible advisory MEYPPORUL endpoints; no database mutation."""
from typing import Any, Dict
from fastapi import APIRouter, Depends
from backend.app.core.tenant import OrganizationContext, require_org_member
from backend.app.services.meypporul import assess, research_infer, research_scenario, submit_verification, persist_investigation
from fastapi import HTTPException

router = APIRouter(prefix="/meypporul", tags=["MEYPPORUL Research Advisory"])

@router.get("/status")
def status(_: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return {"mode": "live_rule_based_advisory", "synthetic_research_model": "external_trusted_artifact_required",
            "limitations": ["Live physical-unit telemetry is not accepted by the normalized synthetic research model."]}

@router.post("/assess")
def diagnostic_assessment(payload: Dict[str, Any], _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return assess(payload)

@router.post("/research-infer")
def research_inference(payload: Dict[str, Any], _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    try:
        return research_infer(payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.get("/research-scenarios/{case}")
def get_research_scenario(case: int, _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    try: return research_scenario(case)
    except ValueError as exc: raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/verification")
def verify_assessment(payload: Dict[str, Any], _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    try: return submit_verification(payload.get("assessment", {}), payload.get("verification", {}))
    except ValueError as exc: raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post("/investigations", status_code=201)
def create_investigation(payload: Dict[str, Any], _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    try: return persist_investigation(payload)
    except ValueError as exc: raise HTTPException(status_code=503, detail=str(exc)) from exc
