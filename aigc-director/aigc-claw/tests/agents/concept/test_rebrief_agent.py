import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.agent_run_logger import AgentRunLogger
from backend.core.agents.concept.rebrief_agent import ReBriefAgent
from backend.core.models.agent_outputs import ReBriefOutput

@pytest.fixture
def temp_logger():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield AgentRunLogger(tmpdirname)

def test_rebrief_agent(temp_logger):
    agent = ReBriefAgent("proj_rebrief", temp_logger)
    
    # Run the mock agent
    output = agent.run({"some_data": "data"})
    
    # Verify Pydantic Output
    assert isinstance(output, ReBriefOutput)
    assert output.can_continue_without_answers is True
    assert len(output.missing_questions) > 0
    assert len(output.critical_missing_fields) > 0
    
    # Verify logging
    log_path = temp_logger._get_log_file_path("proj_rebrief")
    assert os.path.exists(log_path)
