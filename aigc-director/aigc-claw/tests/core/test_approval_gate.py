import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from backend.core.models.concept_schema import ConceptProject
from backend.core.approval_gate import (
    ApprovalGateManager,
    G1_BRIEF_SHEET_APPROVAL,
    G2_FORMAT_LANGUAGE_SCOPE_APPROVAL,
    G3_CREATIVE_BRIEF_APPROVAL,
    G4_SYNOPSIS_SELECTION,
    G5_CONCEPT_PACKAGE_APPROVAL
)

@pytest.fixture
def project():
    return ConceptProject(project_id="test_proj_001")

@pytest.fixture
def manager(project):
    return ApprovalGateManager(project)

def test_initialization(manager):
    # Minden gate inicializálódik pending állapotban
    assert manager.get_status(G1_BRIEF_SHEET_APPROVAL) == "pending"
    assert manager.get_status(G2_FORMAT_LANGUAGE_SCOPE_APPROVAL) == "pending"
    assert manager.get_status(G5_CONCEPT_PACKAGE_APPROVAL) == "pending"

def test_g1_approve_can_proceed(manager):
    # G1 approve után tovább lehet lépni G2-re
    assert not manager.can_proceed_to_stage("format_language_scope")
    manager.approve(G1_BRIEF_SHEET_APPROVAL)
    assert manager.get_status(G1_BRIEF_SHEET_APPROVAL) == "approved"
    assert manager.can_proceed_to_stage("format_language_scope") == True

def test_g2_sub_approvals(manager):
    # G2 csak akkor approved, ha mindhárom sub-approval approved
    manager.approve(G1_BRIEF_SHEET_APPROVAL)
    
    # Részleges approval esetén még blocked (pending marad)
    is_approved = manager.approve(
        G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, 
        sub_approvals={"format_lock": True, "language_context": True, "scope_of_work": False}
    )
    assert is_approved is False
    assert manager.get_status(G2_FORMAT_LANGUAGE_SCOPE_APPROVAL) == "pending"
    assert manager.can_proceed_to_stage("creative_brief") is False
    
    # Teljes approval
    is_approved = manager.approve(
        G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, 
        sub_approvals={"format_lock": True, "language_context": True, "scope_of_work": True}
    )
    assert is_approved is True
    assert manager.get_status(G2_FORMAT_LANGUAGE_SCOPE_APPROVAL) == "approved"
    assert manager.can_proceed_to_stage("creative_brief") is True

def test_reject_blocks_progress(manager):
    # reject esetén a következő fázis nem indulhat
    manager.reject(G1_BRIEF_SHEET_APPROVAL, notes="Hiányos információk")
    assert manager.get_status(G1_BRIEF_SHEET_APPROVAL) == "rejected"
    assert manager.can_proceed_to_stage("format_language_scope") is False

def test_needs_revision(manager):
    # needs_revision esetén a gate újrafuttatást igényel
    manager.needs_revision(G3_CREATIVE_BRIEF_APPROVAL, notes="Újra kell írni")
    assert manager.get_status(G3_CREATIVE_BRIEF_APPROVAL) == "needs_revision"
    
def test_manual_override_metadata(manager):
    # manual override metaadatok mentődnek
    changed_fields = ["artifacts.brief.goals"]
    manager.approve(
        G1_BRIEF_SHEET_APPROVAL, 
        decision_by="admin_user", 
        notes="Manuális javítás", 
        changed_fields=changed_fields
    )
    
    gate = manager.get_gate(G1_BRIEF_SHEET_APPROVAL)
    assert gate.decision_by == "admin_user"
    assert gate.notes == "Manuális javítás"
    assert gate.changed_fields == changed_fields
    assert gate.manual_override is True
    assert gate.decision_at is not None

def test_g5_export_blocking(manager):
    # G5 előtt export tiltott
    manager.approve(G1_BRIEF_SHEET_APPROVAL)
    manager.approve(G2_FORMAT_LANGUAGE_SCOPE_APPROVAL, sub_approvals={"format_lock": True, "language_context": True, "scope_of_work": True})
    manager.approve(G3_CREATIVE_BRIEF_APPROVAL)
    manager.approve(G4_SYNOPSIS_SELECTION)
    
    assert manager.get_status(G5_CONCEPT_PACKAGE_APPROVAL) == "pending"
    assert manager.can_proceed_to_stage("export") is False
    
    # G5 után export engedélyezett
    manager.approve(G5_CONCEPT_PACKAGE_APPROVAL)
    assert manager.get_status(G5_CONCEPT_PACKAGE_APPROVAL) == "approved"
    assert manager.can_proceed_to_stage("export") is True

def test_get_next_gate(manager):
    assert manager.get_next_gate() == G1_BRIEF_SHEET_APPROVAL
    manager.approve(G1_BRIEF_SHEET_APPROVAL)
    assert manager.get_next_gate() == G2_FORMAT_LANGUAGE_SCOPE_APPROVAL
