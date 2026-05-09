import pytest
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.agent_run_logger import AgentRunLogger
from backend.core.agents.concept.format_language_scope_agent import FormatLanguageScopeAgent
from backend.core.models.agent_outputs import FormatLanguageScopeOutput

@pytest.fixture
def temp_logger():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield AgentRunLogger(tmpdirname)

def test_format_language_scope_agent(temp_logger):
    agent = FormatLanguageScopeAgent("proj_format", temp_logger)
    
    # Run the mock agent
    output = agent.run({"some_data": "data"})
    
    # Verify Pydantic Output
    assert isinstance(output, FormatLanguageScopeOutput)
    assert output.master_format == "9:16"
    assert output.language_profile == "Hungarian"
    assert len(output.deliverables) > 0
    
    # Verify logging
    log_path = temp_logger._get_log_file_path("proj_format")
    assert os.path.exists(log_path)
