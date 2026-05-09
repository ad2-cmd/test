import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.concept_orchestrator import ConceptOrchestrator
from backend.core.approval_gate import (
    G1_BRIEF_SHEET_APPROVAL,
    G2_FORMAT_LANGUAGE_SCOPE_APPROVAL,
    G3_CREATIVE_BRIEF_APPROVAL,
    G4_SYNOPSIS_SELECTION,
    G5_CONCEPT_PACKAGE_APPROVAL
)

@pytest.fixture
def temp_result_dir():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield tmpdirname

def test_workflow_init_and_run(temp_result_dir):
    orch = ConceptOrchestrator(temp_result_dir)
    project_id = "test_orch_001"
    
    # 1. Init
    project = orch.init_project(project_id, "Need a video")
    assert project.current_stage == "brief_intake"
    
    # 2. Run Brief + ReBrief
    project = orch.run_next(project_id)
    assert project.current_stage == "g1_review"
    assert "goals" in project.artifacts.brief.structured_brief
    assert "missing_questions" in project.artifacts.brief.structured_brief["rebrief"]
    
    # 3. G1 előtt blokkolva van a következő lépés
    project.current_stage = "format_language_scope" # Erőltetett state
    orch.state_store.save_project(project)
    with pytest.raises(PermissionError):
        orch.run_next(project_id)
        
    # Reset state
    project.current_stage = "g1_review"
    orch.state_store.save_project(project)
    
    # 4. G1 Approval
    project = orch.approve_gate(project_id, G1_BRIEF_SHEET_APPROVAL, "admin")
    assert project.current_stage == "format_language_scope"
    
    # 5. Run Format Language Scope
    project = orch.run_next(project_id)
    assert project.current_stage == "g2_review"
    assert project.artifacts.format_scope.master_format == "9:16"
    
    # 6. G2 Partial Approval (Blokkolva marad)
    project = orch.approve_gate(
        project_id, 
        G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, 
        "admin",
        sub_approvals={"format_lock": True, "language_context": False, "scope_of_work": True}
    )
    assert project.current_stage == "g2_review"
    
    # 7. G2 Full Approval
    project = orch.approve_gate(
        project_id, 
        G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, 
        "admin",
        sub_approvals={"format_lock": True, "language_context": True, "scope_of_work": True}
    )
    assert project.current_stage == "creative_director"
    
    # 8. Run Creative Director
    project = orch.run_next(project_id)
    assert project.current_stage == "g3_g4_review"
    assert len(project.artifacts.creative.synopses) >= 3
    
    # 9. Edit Project (Snapshot test)
    orch.edit_project(project_id, ["artifacts.creative.creative_brief"], "User manually edited brief")
    project_dir = orch.state_store._get_project_dir(project_id)
    versions_dir = os.path.join(project_dir, "versions")
    assert len(os.listdir(versions_dir)) == 1

