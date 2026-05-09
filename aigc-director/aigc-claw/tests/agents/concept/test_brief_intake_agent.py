import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.agent_run_logger import AgentRunLogger
from backend.core.agents.concept.brief_intake_agent import BriefIntakeAgent
from backend.core.models.agent_outputs import BriefIntakeOutput

@pytest.fixture
def temp_logger():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield AgentRunLogger(tmpdirname)

def test_brief_intake_agent(temp_logger):
    agent = BriefIntakeAgent("proj_brief", temp_logger)
    
    # Run the mock agent
    output = agent.run({"raw_text": "Need a video for TikTok"})
    
    # Verify Pydantic Output
    assert isinstance(output, BriefIntakeOutput)
    assert output.goals == "Márkaismertség növelése"
    assert "TikTok" in output.channels
    
    # Verify logging
    log_path = temp_logger._get_log_file_path("proj_brief")
    assert os.path.exists(log_path)
