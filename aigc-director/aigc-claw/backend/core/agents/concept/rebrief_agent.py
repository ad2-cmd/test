import json
from typing import Any, Type
from pydantic import BaseModel

from .base_concept_agent import BaseConceptAgent
from backend.core.models.agent_outputs import ReBriefOutput

class ReBriefAgent(BaseConceptAgent):
    
    @property
    def agent_name(self) -> str:
        return "ReBriefAgent"
        
    @property
    def stage(self) -> str:
        return "rebrief"
        
    @property
    def output_model(self) -> Type[BaseModel]:
        return ReBriefOutput
        
    def run(self, input_data: Any) -> ReBriefOutput:
        try:
            # Mockolt JSON output
            mock_json_str = json.dumps({
                "missing_questions": ["Milyen színkódokat használjunk?"],
                "critical_missing_fields": ["Pontos kampány indulási dátum"],
                "suggested_client_questions": ["Kérem pontosítsák az indulás dátumát."],
                "assumptions_to_confirm": ["A videó álló formátumú lesz, igaz?"],
                "can_continue_without_answers": True
            }, ensure_ascii=False)
            
            parsed_output = self.validate_output(mock_json_str)
            self.log_success(input_data, parsed_output)
            return parsed_output
            
        except Exception as e:
            self.log_error(input_data, str(e))
            raise e
