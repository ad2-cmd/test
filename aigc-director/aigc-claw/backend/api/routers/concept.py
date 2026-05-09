import os
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field

from backend.core.concept_orchestrator import ConceptOrchestrator
from backend.core.models.concept_schema import ConceptProject
from backend.core.approval_gate import ApprovalGateManager

router = APIRouter(prefix="/api/concept", tags=["concept"])

# Globális orchestrator példány a config/settings alapján, 
# itt egyszerűsítve a RESULT_DIR beégetésével a temp vagy app könyvtárba,
# de a valós appban dependency injection is lehetne.
RESULT_DIR = os.getenv("AIGC_CLAW_RESULT_DIR", "results")
orchestrator = ConceptOrchestrator(RESULT_DIR)

class InitConceptRequest(BaseModel):
    project_id: str
    raw_input: str

class InitConceptResponse(BaseModel):
    project_id: str
    current_stage: str
    status: str
    next_required_action: Optional[str] = None

class GateApproveRequest(BaseModel):
    decision_by: str
    notes: str = ""
    changed_fields: List[str] = []
    manual_override: bool = False
    sub_approvals: Optional[Dict[str, bool]] = None

class GateRejectRequest(BaseModel):
    decision_by: str
    reason: str
    notes: str = ""

class EditProjectRequest(BaseModel):
    decision_by: str
    patch: Dict[str, Any]
    changed_fields: List[str]
    notes: str = ""

class ConceptStatusResponse(BaseModel):
    project_id: str
    current_stage: str
    status: str
    gate_statuses: Dict[str, str]
    blocked_reason: Optional[str] = None
    next_required_action: Optional[str] = None

def _get_project_status(project: ConceptProject) -> ConceptStatusResponse:
    manager = ApprovalGateManager(project)
    gate_statuses = {g.gate_id: g.status for g in project.approvals}
    next_gate = manager.get_next_gate()
    
    return ConceptStatusResponse(
        project_id=project.project_id,
        current_stage=project.current_stage,
        status=project.status,
        gate_statuses=gate_statuses,
        next_required_action=next_gate,
        blocked_reason="Waiting for approval" if next_gate else None
    )

@router.post("/init", response_model=InitConceptResponse)
async def init_concept(req: InitConceptRequest):
    project = orchestrator.init_project(req.project_id, req.raw_input)
    manager = ApprovalGateManager(project)
    return InitConceptResponse(
        project_id=project.project_id,
        current_stage=project.current_stage,
        status=project.status,
        next_required_action=manager.get_next_gate()
    )

@router.get("/{project_id}", response_model=ConceptProject)
async def get_concept_project(project_id: str):
    project = orchestrator.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.get("/{project_id}/status", response_model=ConceptStatusResponse)
async def get_concept_status(project_id: str):
    project = orchestrator.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return _get_project_status(project)

@router.post("/{project_id}/run-next", response_model=ConceptProject)
async def run_next_stage(project_id: str):
    try:
        project = orchestrator.run_next(project_id)
        return project
    except PermissionError as e:
        raise HTTPException(status_code=409, detail=f"Blocked by gate: {str(e)}")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{project_id}/gate/{gate_id}/approve", response_model=ConceptProject)
async def approve_gate(project_id: str, gate_id: str, req: GateApproveRequest):
    try:
        project = orchestrator.approve_gate(
            project_id=project_id,
            gate_id=gate_id,
            decision_by=req.decision_by,
            sub_approvals=req.sub_approvals
        )
        return project
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{project_id}/gate/{gate_id}/reject", response_model=ConceptProject)
async def reject_gate(project_id: str, gate_id: str, req: GateRejectRequest):
    try:
        project = orchestrator.reject_gate(
            project_id=project_id,
            gate_id=gate_id,
            decision_by=req.decision_by,
            notes=f"{req.reason}: {req.notes}"
        )
        return project
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{project_id}/edit", response_model=ConceptProject)
async def edit_project(project_id: str, req: EditProjectRequest):
    try:
        project = orchestrator.edit_project(
            project_id=project_id,
            changed_fields=req.changed_fields,
            reason=req.notes or "Manual override"
        )
        return project
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{project_id}/export/concept-package")
async def export_concept_package(project_id: str):
    try:
        export_path = orchestrator.export_concept_package(project_id)
        return {"status": "success", "export_path": export_path}
    except ValueError as e:
        # Pld. ha G5 nincs jóváhagyva
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
