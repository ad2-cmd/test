import pytest
import os
import json
import tempfile
import sys

# Ensure import path is correct
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from backend.core.concept_state_store import ConceptStateStore
from backend.core.models.concept_schema import ConceptProject

@pytest.fixture
def temp_result_dir():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield tmpdirname

def test_ensure_directories(temp_result_dir):
    store = ConceptStateStore(temp_result_dir)
    project_id = "test_dir_001"
    
    project_dir = store._ensure_directories(project_id)
    
    assert os.path.exists(project_dir)
    assert os.path.exists(os.path.join(project_dir, "versions"))
    assert os.path.exists(os.path.join(project_dir, "logs"))
    assert os.path.exists(os.path.join(project_dir, "artifacts"))

def test_save_and_load_project(temp_result_dir):
    store = ConceptStateStore(temp_result_dir)
    project_id = "test_save_load"
    project = ConceptProject(project_id=project_id, current_stage="rebrief")
    
    # Save the project
    store.save_project(project)
    
    # Load the project
    loaded_project = store.load_project(project_id)
    
    assert loaded_project is not None
    assert loaded_project.project_id == project_id
    assert loaded_project.current_stage == "rebrief"

def test_save_creates_backup(temp_result_dir):
    store = ConceptStateStore(temp_result_dir)
    project_id = "test_backup"
    
    # First save
    project_v1 = ConceptProject(project_id=project_id, current_stage="brief_intake")
    store.save_project(project_v1)
    
    # Modify and second save
    project_v2 = ConceptProject(project_id=project_id, current_stage="creative_brief")
    store.save_project(project_v2)
    
    session_file = store.get_session_file_path(project_id)
    backup_file = session_file + ".bak"
    
    assert os.path.exists(session_file)
    assert os.path.exists(backup_file)
    
    # Verify backup contains v1 data
    with open(backup_file, "r", encoding="utf-8") as f:
        backup_data = json.load(f)
    assert backup_data["current_stage"] == "brief_intake"

def test_load_nonexistent_project(temp_result_dir):
    store = ConceptStateStore(temp_result_dir)
    loaded_project = store.load_project("non_existent_id")
    assert loaded_project is None

def test_create_snapshot(temp_result_dir):
    store = ConceptStateStore(temp_result_dir)
    project_id = "test_snapshot"
    project = ConceptProject(project_id=project_id, current_stage="synopsis")
    
    snapshot_filename = store.create_snapshot(project, reason="human_edit", stage="synopsis")
    
    project_dir = store._get_project_dir(project_id)
    snapshot_path = os.path.join(project_dir, "versions", snapshot_filename)
    
    assert os.path.exists(snapshot_path)
    
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snapshot_data = json.load(f)
    assert snapshot_data["current_stage"] == "synopsis"
