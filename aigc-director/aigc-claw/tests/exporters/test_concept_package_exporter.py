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

def test_concept_package_exporter(temp_result_dir):
    orch = ConceptOrchestrator(temp_result_dir)
    project_id = "test_export_001"
    
    # Futassuk végig a folyamatot
    orch.init_project(project_id, "Need a video")
    orch.run_next(project_id) # Brief, Rebrief
    orch.approve_gate(project_id, G1_BRIEF_SHEET_APPROVAL, "admin")
    orch.run_next(project_id) # FormatLanguageScope
    orch.approve_gate(project_id, G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, "admin", sub_approvals={"format_lock": True, "language_context": True, "scope_of_work": True})
    orch.run_next(project_id) # CreativeDirector
    
    # G5 elott blokkolva
    with pytest.raises(ValueError):
        orch.export_concept_package(project_id)
        
    # G3, G4 Approval
    orch.approve_gate(project_id, G3_CREATIVE_BRIEF_APPROVAL, "admin")
    orch.approve_gate(project_id, G4_SYNOPSIS_SELECTION, "admin")
    
    # G5 Approval
    orch.approve_gate(project_id, G5_CONCEPT_PACKAGE_APPROVAL, "admin")
    
    # Export engedelyezve
    export_path = orch.export_concept_package(project_id)
    assert os.path.exists(export_path)
    
    # Tartalom ellenorzese
    with open(export_path, "r", encoding="utf-8") as f:
        md_content = f.read()
        
    assert "## Project Summary & Brief" in md_content
    assert "## Format / Language / Scope" in md_content
    assert "## Creative Brief" in md_content
    assert "## Synopsis Options" in md_content
    assert "## Approval Summary" in md_content
    assert "**G5_CONCEPT_PACKAGE_APPROVAL:** approved" in md_content
