import json
from typing import Any, Type
from pydantic import BaseModel

from .base_concept_agent import BaseConceptAgent
from backend.core.models.agent_outputs import CreativeDirectorOutput

class CreativeDirectorAgent(BaseConceptAgent):
    
    @property
    def agent_name(self) -> str:
        return "CreativeDirectorAgent"
        
    @property
    def stage(self) -> str:
        return "creative_director"
        
    @property
    def output_model(self) -> Type[BaseModel]:
        return CreativeDirectorOutput
        
    def run(self, input_data: Any) -> CreativeDirectorOutput:
        try:
            # Mockolt JSON output
            # Szabály: Legalább 3 synopsis optiont ad
            # recommended_primary_synopsis_id létező synopsis id-ra mutat
            mock_json_str = json.dumps({
                "creative_brief": "Átfogó kreatív koncepció a modern városi fiatalok számára...",
                "creative_territories": ["Lendületes utcai", "Humoros mindennapi", "Inspiráló sportos"],
                "key_message": "Vedd észre a pillanatot!",
                "tone_of_voice": "Dinamikus, friss, közvetlen",
                "synopsis_options": [
                    {
                        "option_id": "opt_001",
                        "title": "A város ritmusa",
                        "logline": "Egy fiatal gördeszkás napja a városban, fókuszálva a márkára.",
                        "narrative_arc": "Bevezetés az unalmas utcán, probléma, gördeszkás trükk mint megoldás.",
                        "target_audience_fit": "Tökéletes a 18-25 éves városiaknak."
                    },
                    {
                        "option_id": "opt_002",
                        "title": "Baráti kihívás",
                        "logline": "Két barát versenyez, de a végén a termék győz.",
                        "narrative_arc": "Konfliktus, versengés, megnyugvás a termékkel.",
                        "target_audience_fit": "Humoros, jól illeszkedik a közösségi média trendekhez."
                    },
                    {
                        "option_id": "opt_003",
                        "title": "Az esti buli",
                        "logline": "Készülődés az estére, ahol a fókusz a megfelelő hangulaton van.",
                        "narrative_arc": "Várakozás, transzformáció, katarzis a buliban.",
                        "target_audience_fit": "Magas energia, ideális az esti idősávban hirdetve."
                    }
                ],
                "recommended_primary_synopsis_id": "opt_002",
                "director_treatment_stub": "Pörgős vágások, neon színek, kézi kamerás (shaky) hatás.",
                "risks": ["A neon színek nem biztos, hogy illenek a brandbook-hoz."]
            }, ensure_ascii=False)
            
            parsed_output = self.validate_output(mock_json_str)
            self.log_success(input_data, parsed_output)
            return parsed_output
            
        except Exception as e:
            self.log_error(input_data, str(e))
            raise e
