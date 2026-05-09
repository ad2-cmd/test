from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class BriefIntakeOutput(BaseModel):
    goals: str = Field(description="Célok rövid leírása")
    target_audience: str = Field(description="Célcsoport leírása")
    kpi: str = Field(description="Sikeresség mérőszámai")
    missing_critical_info: List[str] = Field(default_factory=list, description="Hiányzó kritikus adatok listája")

class ReBriefOutput(BaseModel):
    questions: List[str] = Field(description="Kérdések az ügyfél felé a hiányzó adatok pótlására")
    recommendations: List[str] = Field(description="Proaktív javaslatok az ügynökségtől")

class FormatLanguageScopeOutput(BaseModel):
    master_format: str = Field(description="Elsődleges képarány, pl. 9:16 vagy 16:9")
    primary_language: str = Field(description="Projekt nyelve és kulturális környezete")
    scope_details: Dict[str, Any] = Field(default_factory=dict, description="Gyártási keretek, deliverable elemek")

class SynopsisOption(BaseModel):
    option_id: str = Field(description="Egyedi azonosító a szinopszishoz, pl. opt_01")
    title: str = Field(description="A szinopszis címe")
    logline: str = Field(description="Egy mondatos összefoglaló")
    narrative_arc: str = Field(description="A történet íve és konfliktusa")
    target_audience_fit: str = Field(description="Hogyan illeszkedik a célcsoporthoz")

class CreativeDirectorOutput(BaseModel):
    creative_brief: str = Field(description="Átfogó kreatív brief szövege")
    synopsis_options: List[SynopsisOption] = Field(description="Kidolgozott szinopszis opciók")
    recommended_primary_synopsis_id: str = Field(description="A preferált szinopszis option_id-ja")
    director_treatment_stub: str = Field(description="Alapvető rendezői vizuális és tempó vízió")
