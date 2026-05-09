import pytest
import os
import json
import tempfile
import sys

# Ensure import path is correct
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from backend.core.agent_run_logger import AgentRunLogger

@pytest.fixture
def temp_result_dir():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield tmpdirname

def test_log_run_success(temp_result_dir):
    logger = AgentRunLogger(temp_result_dir)
    project_id = "test_log_001"
    
    logger.log_run(
        project_id=project_id,
        agent_name="BriefIntakeAgent",
        status="success",
        input_data={"raw_text": "Sample input"},
        output_data={"goals": "Test goal"}
    )
    
    log_file = logger._get_log_file_path(project_id)
    assert os.path.exists(log_file)
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    assert len(lines) == 1
    log_entry = json.loads(lines[0])
    
    assert log_entry["agent"] == "BriefIntakeAgent"
    assert log_entry["status"] == "success"
    assert log_entry["input"]["raw_text"] == "Sample input"
    assert log_entry["output"]["goals"] == "Test goal"
    assert log_entry["error"] is None
    assert "timestamp" in log_entry

def test_log_run_error(temp_result_dir):
    logger = AgentRunLogger(temp_result_dir)
    project_id = "test_log_error"
    
    logger.log_run(
        project_id=project_id,
        agent_name="CreativeDirectorAgent",
        status="error",
        input_data={"brief": "Some brief"},
        error_message="Validation Failed"
    )
    
    log_file = logger._get_log_file_path(project_id)
    assert os.path.exists(log_file)
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    assert len(lines) == 1
    log_entry = json.loads(lines[0])
    
    assert log_entry["agent"] == "CreativeDirectorAgent"
    assert log_entry["status"] == "error"
    assert log_entry["error"] == "Validation Failed"
    assert log_entry["output"] is None
