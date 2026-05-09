import json
from typing import Any, Type
from pydantic import BaseModel

from .base_concept_agent import BaseConceptAgent
from backend.core.models.agent_outputs import BriefIntakeOutput

class BriefIntakeAgent(BaseConceptAgent):
    
    @property
    def agent_name(self) -> str:
        return "BriefIntakeAgent"
        
    @property
    def stage(self) -> str:
        return "brief_intake"
        
    @property
    def output_model(self) -> Type[BaseModel]:
        return BriefIntakeOutput
        
    def run(self, input_data: Any) -> BriefIntakeOutput:
        try:
            # ITT lenne az LLM hívás a valóságban.
            # Most statikus mockolt JSON-t adunk vissza a teszteléshez.
            mock_json_str = json.dumps({
                "structured_brief": "Ez egy automatikusan strukturált brief...",
                "goals": "Márkaismertség növelése",
                "kpis": "1 millió megtekintés",
                "target_audience": "18-25 éves fiatalok",
                "channels": ["TikTok", "Instagram"],
                "timing": "2026 Q3",
                "budget_range": "10-15M HUF",
                "mandatory_elements": ["Logó a végén"],
                "assumptions": ["Okostelefonon nézik"],
                "missing_information": ["Pontos kampány indulási dátum"]
            }, ensure_ascii=False)
            
            # Validáció Pydantic sémára a ConceptValidator segítségével
            parsed_output = self.validate_output(mock_json_str)
            
            # Logolás
            self.log_success(input_data, parsed_output)
            
            return parsed_output
            
        except Exception as e:
            self.log_error(input_data, str(e))
            raise e
