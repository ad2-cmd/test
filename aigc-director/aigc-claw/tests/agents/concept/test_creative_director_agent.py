import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.agent_run_logger import AgentRunLogger
from backend.core.agents.concept.creative_director_agent import CreativeDirectorAgent
from backend.core.models.agent_outputs import CreativeDirectorOutput

@pytest.fixture
def temp_logger():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield AgentRunLogger(tmpdirname)

def test_creative_director_agent(temp_logger):
    agent = CreativeDirectorAgent("proj_creative", temp_logger)
    
    # Run the mock agent
    output = agent.run({"some_data": "data"})
    
    # Verify Pydantic Output
    assert isinstance(output, CreativeDirectorOutput)
    
    # CreativeDirectorAgent legalább 3 synopsis optiont ad
    assert len(output.synopsis_options) >= 3
    
    # recommended_primary_synopsis_id létező synopsis id-ra mutat
    valid_ids = [opt.option_id for opt in output.synopsis_options]
    assert output.recommended_primary_synopsis_id in valid_ids
    
    # Verify logging
    log_path = temp_logger._get_log_file_path("proj_creative")
    assert os.path.exists(log_path)
