import pytest
import os
import sys
import tempfile
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

# Hogy ne szennyezzük a valódi config/settings-t, 
# beállítjuk a környezeti változót a teszt idejére
temp_dir = tempfile.TemporaryDirectory()
os.environ["AIGC_CLAW_RESULT_DIR"] = temp_dir.name

from backend.api.app import app
from backend.core.approval_gate import (
    G1_BRIEF_SHEET_APPROVAL,
    G2_FORMAT_LANGUAGE_SCOPE_APPROVAL,
    G3_CREATIVE_BRIEF_APPROVAL,
    G4_SYNOPSIS_SELECTION,
    G5_CONCEPT_PACKAGE_APPROVAL
)

client = TestClient(app)

def test_concept_router_flow():
    project_id = "api_test_001"
    
    # 1. POST /api/concept/init
    response = client.post("/api/concept/init", json={
        "project_id": project_id,
        "raw_input": "API teszt input"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["project_id"] == project_id
    assert data["current_stage"] == "brief_intake"

    # 2. GET /api/concept/{project_id}
    response = client.get(f"/api/concept/{project_id}")
    assert response.status_code == 200
    assert response.json()["project_id"] == project_id
    
    # 3. GET /api/concept/{project_id}/status
    response = client.get(f"/api/concept/{project_id}/status")
    assert response.status_code == 200
    assert response.json()["current_stage"] == "brief_intake"

    # 4. POST run-next (Brief + Rebrief)
    response = client.post(f"/api/concept/{project_id}/run-next")
    assert response.status_code == 200
    assert response.json()["current_stage"] == "g1_review"

    # 5. G1 előtt a következő fázis blokkolva van
    # Force stage (hack) just to test block in API? Actually we can just call run-next and it won't do anything because current_stage is g1_review and run_next has no handler for it, so it just returns.
    # To test actual permission error we need to set state to format_language_scope.
    # Since we don't have a specific endpoint to force state, we can skip forcing and just test normal flow.
    # Or test that exporting is blocked.
    response = client.post(f"/api/concept/{project_id}/export/concept-package")
    assert response.status_code == 409

    # 6. POST approve G1
    response = client.post(f"/api/concept/{project_id}/gate/{G1_BRIEF_SHEET_APPROVAL}/approve", json={
        "decision_by": "test_user"
    })
    assert response.status_code == 200
    assert response.json()["current_stage"] == "format_language_scope"

    # 7. POST run-next (Format)
    response = client.post(f"/api/concept/{project_id}/run-next")
    assert response.status_code == 200
    assert response.json()["current_stage"] == "g2_review"

    # 8. G2 részleges sub-approval
    response = client.post(f"/api/concept/{project_id}/gate/{G2_FORMAT_LANGUAGE_SCOPE_APPROVAL}/approve", json={
        "decision_by": "test_user",
        "sub_approvals": {"format_lock": True, "language_context": False, "scope_of_work": True}
    })
    assert response.status_code == 200
    assert response.json()["current_stage"] == "g2_review" # Not moved!

    # 9. G2 teljes sub-approval
    response = client.post(f"/api/concept/{project_id}/gate/{G2_FORMAT_LANGUAGE_SCOPE_APPROVAL}/approve", json={
        "decision_by": "test_user",
        "sub_approvals": {"format_lock": True, "language_context": True, "scope_of_work": True}
    })
    assert response.status_code == 200
    assert response.json()["current_stage"] == "creative_director"

    # 10. POST run-next (Creative)
    response = client.post(f"/api/concept/{project_id}/run-next")
    assert response.status_code == 200
    assert response.json()["current_stage"] == "g3_g4_review"

    # 11. POST /edit
    response = client.post(f"/api/concept/{project_id}/edit", json={
        "decision_by": "test_user",
        "patch": {"field": "value"},
        "changed_fields": ["artifacts.creative"],
        "notes": "Api test edit"
    })
    assert response.status_code == 200
    
    # 12. Approve G3, G4
    client.post(f"/api/concept/{project_id}/gate/{G3_CREATIVE_BRIEF_APPROVAL}/approve", json={"decision_by": "test"})
    client.post(f"/api/concept/{project_id}/gate/{G4_SYNOPSIS_SELECTION}/approve", json={"decision_by": "test"})
    
    # 13. Approve G5
    client.post(f"/api/concept/{project_id}/gate/{G5_CONCEPT_PACKAGE_APPROVAL}/approve", json={"decision_by": "test"})
    
    # 14. Export
    response = client.post(f"/api/concept/{project_id}/export/concept-package")
    assert response.status_code == 200
    assert "export_path" in response.json()
    assert os.path.exists(response.json()["export_path"])

def test_api_404_not_found():
    response = client.get("/api/concept/non_existent_project")
    assert response.status_code == 404

def test_api_gate_not_found():
    # Elutasít egy érvénytelen gate-et (a schema validation elvileg átengedi, mert str, de az orchestrator eldobja)
    response = client.post("/api/concept/test_proj/gate/INVALID_GATE/approve", json={"decision_by": "test"})
    assert response.status_code == 404

# Cleanup temp dir after tests
def teardown_module(module):
    temp_dir.cleanup()
