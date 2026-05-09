import pytest
import json
from pydantic import BaseModel, ValidationError

# Need to adjust import path for the test run, assuming it runs from the root or properly configured PYTHONPATH
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from backend.core.concept_validator import ConceptValidator
from backend.core.models.agent_outputs import BriefIntakeOutput
from backend.core.models.concept_schema import ConceptProject

def test_valid_json_parsing():
    valid_json = """
    {
        "structured_brief": "Valid brief here",
        "goals": "Increase brand awareness",
        "kpis": "1M views",
        "target_audience": "Young adults 18-25",
        "channels": ["TikTok"],
        "timing": "2026 Q3",
        "budget_range": "10-15M",
        "mandatory_elements": ["Logo"],
        "assumptions": ["Mobile viewing"],
        "missing_information": ["Budget constraints"]
    }
    """
    is_valid, parsed_model, error_msg = ConceptValidator.validate_llm_json(valid_json, BriefIntakeOutput)
    
    assert is_valid is True
    assert error_msg is None
    assert parsed_model is not None
    assert parsed_model.goals == "Increase brand awareness"
    assert parsed_model.target_audience == "Young adults 18-25"
    assert parsed_model.kpis == "1M views"
    assert parsed_model.missing_information == ["Budget constraints"]

def test_invalid_json_format():
    invalid_json = """
    {
        "structured_brief": "Valid brief here",
        "goals": "Increase brand awareness",
        "kpis": "1M views",
        "target_audience": "Young adults 18-25",
        "channels": ["TikTok"],
        "timing": "2026 Q3",
        "budget_range": "10-15M",
        "mandatory_elements": ["Logo"],
        "assumptions": ["Mobile viewing"],
        "missing_information": ["Budget constraints"
    """ # Missing closing brackets
    
    is_valid, parsed_model, error_msg = ConceptValidator.validate_llm_json(invalid_json, BriefIntakeOutput)
    
    assert is_valid is False
    assert parsed_model is None
    assert error_msg is not None
    assert "Invalid JSON format" in error_msg

def test_schema_validation_failure_missing_fields():
    # Missing required 'kpis' and 'budget_range' fields
    invalid_schema_json = """
    {
        "structured_brief": "Valid brief here",
        "goals": "Increase brand awareness",
        "target_audience": "Young adults 18-25",
        "channels": ["TikTok"],
        "timing": "2026 Q3",
        "mandatory_elements": ["Logo"],
        "assumptions": ["Mobile viewing"],
        "missing_information": ["Budget constraints"]
    }
    """
    
    is_valid, parsed_model, error_msg = ConceptValidator.validate_llm_json(invalid_schema_json, BriefIntakeOutput)
    
    assert is_valid is False
    assert parsed_model is None
    assert error_msg is not None
    assert "Schema validation failed" in error_msg
    assert "kpis" in error_msg
    assert "budget_range" in error_msg

def test_format_retry_prompt():
    original_prompt = "Generate a brief."
    error_message = "Field 'kpis' is missing."
    retry_prompt = ConceptValidator.format_retry_prompt(original_prompt, error_message)
    
    assert original_prompt in retry_prompt
    assert error_message in retry_prompt
    assert "ERROR IN PREVIOUS RESPONSE" in retry_prompt

def test_concept_project_instantiation():
    # Test that the complex root object can be instantiated with default factory values
    project = ConceptProject(project_id="test_001")
    assert project.project_id == "test_001"
    assert project.status == "in_progress"
    assert project.current_stage == "brief_intake"
    assert len(project.approvals) == 0
    assert project.artifacts.brief.raw_inputs == []
