import pytest
import os
import sys
from pydantic import BaseModel
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from backend.core.agent_run_logger import AgentRunLogger
from backend.core.agents.concept.base_concept_agent import BaseConceptAgent

class DummyOutput(BaseModel):
    test_field: str

class DummyAgent(BaseConceptAgent):
    @property
    def agent_name(self) -> str: return "DummyAgent"
    
    @property
    def stage(self) -> str: return "dummy_stage"
    
    @property
    def output_model(self): return DummyOutput
    
    def run(self, input_data):
        parsed = self.validate_output('{"test_field": "ok"}')
        self.log_success(input_data, parsed)
        return parsed

@pytest.fixture
def temp_logger():
    with tempfile.TemporaryDirectory() as tmpdirname:
        yield AgentRunLogger(tmpdirname)

def test_base_concept_agent_instantiation(temp_logger):
    agent = DummyAgent("proj_001", temp_logger)
    assert agent.agent_name == "DummyAgent"
    assert agent.stage == "dummy_stage"

def test_base_concept_agent_valid_output(temp_logger):
    agent = DummyAgent("proj_001", temp_logger)
    output = agent.run({"some_input": "data"})
    
    assert isinstance(output, DummyOutput)
    assert output.test_field == "ok"
    
    # Check log
    log_path = temp_logger._get_log_file_path("proj_001")
    assert os.path.exists(log_path)
    
def test_base_concept_agent_invalid_output(temp_logger):
    class BadDummyAgent(DummyAgent):
        def run(self, input_data):
            try:
                # Érvénytelen JSON mező (hiányzik)
                self.validate_output('{}')
            except ValueError as e:
                self.log_error(input_data, str(e))
                raise e

    agent = BadDummyAgent("proj_001", temp_logger)
    with pytest.raises(ValueError):
        agent.run({"input": "bad"})
        
    log_path = temp_logger._get_log_file_path("proj_001")
    assert os.path.exists(log_path)
    with open(log_path, 'r') as f:
        log_content = f.read()
    assert '"status": "error"' in log_content
