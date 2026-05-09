import json
from typing import Any, Type
from pydantic import BaseModel

from .base_concept_agent import BaseConceptAgent
from backend.core.models.agent_outputs import FormatLanguageScopeOutput

class FormatLanguageScopeAgent(BaseConceptAgent):
    
    @property
    def agent_name(self) -> str:
        return "FormatLanguageScopeAgent"
        
    @property
    def stage(self) -> str:
        return "format_language_scope"
        
    @property
    def output_model(self) -> Type[BaseModel]:
        return FormatLanguageScopeOutput
        
    def run(self, input_data: Any) -> FormatLanguageScopeOutput:
        try:
            # Mockolt JSON output
            mock_json_str = json.dumps({
                "master_format": "9:16",
                "aspect_ratio": "1080x1920",
                "safe_area_notes": "Center cut text safe",
                "language_profile": "Hungarian",
                "cultural_context": "Modern budapesti szleng",
                "scope_of_work": "1 fő videó, 2 mutáció",
                "deliverables": ["15s TikTok", "6s YouTube Bumper"],
                "technical_constraints": ["Max 50MB file size"]
            }, ensure_ascii=False)
            
            parsed_output = self.validate_output(mock_json_str)
            self.log_success(input_data, parsed_output)
            return parsed_output
            
        except Exception as e:
            self.log_error(input_data, str(e))
            raise e
