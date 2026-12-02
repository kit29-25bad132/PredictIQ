"""Authenticated advisory research endpoints; no production data mutations."""
from typing import Any, Dict
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response
from backend.app.core.tenant import OrganizationContext, require_org_member
from backend.app.schemas.meypporul import ResearchInput, VerificationRequest, InvestigationRequest
from backend.app.services.meypporul import ResearchUnavailable, _approved_bundle, assess, research_infer, research_scenario, submit_verification
from backend.app.services.meypporul_store import StoreUnavailable, InvestigationConflict, store_path, persist_investigation, get_investigation


def no_cache(response: Response):
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(prefix="/meypporul", tags=["MEYPPORUL Research Advisory"], dependencies=[Depends(no_cache)])


def call_service(function, *args):
    try:
        return function(*args)
    except (ResearchUnavailable, StoreUnavailable) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except InvestigationConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Investigation not found or access denied.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.get("/status")
def status(_: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    result = {"model_available": False, "model_message": "", "persistence_enabled": False, "persistence_message": ""}
    try:
        _approved_bundle()
        result.update(model_available=True, model_message="Approved December 1 synthetic research model ready.")
    except ResearchUnavailable as exc:
        result["model_message"] = str(exc)
    try:
        store_path()
        result.update(persistence_enabled=True, persistence_message="Local JSONL configured; a successful save confirms persistence.")
    except StoreUnavailable as exc:
        result["persistence_message"] = str(exc)
    return result

@router.post("/assess")
def diagnostic_assessment(payload: Dict[str, Any], _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(assess, payload)

@router.post("/research-infer")
def research_inference(payload: ResearchInput, _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(research_infer, payload.model_dump())

@router.get("/research-scenarios/{case}")
def get_research_scenario(case: int, _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(research_scenario, case)

@router.post("/verification")
def verify_assessment(payload: VerificationRequest, _: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(submit_verification, payload.scenario_id, payload.verification.model_dump())

@router.post("/investigations", status_code=201)
def create_investigation(payload: InvestigationRequest, ctx: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(persist_investigation, payload.model_dump(mode="json"), ctx.organization_id, ctx.user_id)


@router.get("/investigations/{investigation_id}")
def read_investigation(investigation_id: UUID, ctx: OrganizationContext = Depends(require_org_member)) -> Dict[str, Any]:
    return call_service(get_investigation, investigation_id, ctx.organization_id, ctx.user_id)
