from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class BriefIntakeOutput(BaseModel):
    structured_brief: str = Field(description="Strukturált összefoglaló a briefből")
    goals: str = Field(description="Célok rövid leírása")
    kpis: str = Field(description="Sikeresség mérőszámai")
    target_audience: str = Field(description="Célcsoport leírása")
    channels: List[str] = Field(default_factory=list, description="Kívánt platformok")
    timing: str = Field(description="Időzítés")
    budget_range: str = Field(description="Költségvetés")
    mandatory_elements: List[str] = Field(default_factory=list, description="Kötelező elemek")
    assumptions: List[str] = Field(default_factory=list, description="Feltételezések")
    missing_information: List[str] = Field(default_factory=list, description="Hiányzó adatok")

class ReBriefOutput(BaseModel):
    missing_questions: List[str] = Field(description="Általános hiányzó kérdések")
    critical_missing_fields: List[str] = Field(description="Kritikus hiányzó adatok")
    suggested_client_questions: List[str] = Field(description="Kérdések az ügyfél felé")
    assumptions_to_confirm: List[str] = Field(description="Megerősítendő feltételezések")
    can_continue_without_answers: bool = Field(description="Tovább lehet-e haladni válaszok nélkül")

class FormatLanguageScopeOutput(BaseModel):
    master_format: str = Field(description="Elsődleges formátum (pl. 9:16)")
    aspect_ratio: str = Field(description="Képarány paraméterei")
    safe_area_notes: str = Field(description="Safe area instrukciók")
    language_profile: str = Field(description="Nyelvi beállítások")
    cultural_context: str = Field(description="Kulturális sajátosságok")
    scope_of_work: str = Field(description="Scope of work összefoglaló")
    deliverables: List[str] = Field(description="Leszállítandó anyagok")
    technical_constraints: List[str] = Field(description="Technikai korlátok")

class SynopsisOption(BaseModel):
    option_id: str = Field(description="Egyedi azonosító a szinopszishoz, pl. opt_01")
    title: str = Field(description="A szinopszis címe")
    logline: str = Field(description="Egy mondatos összefoglaló")
    narrative_arc: str = Field(description="A történet íve és konfliktusa")
    target_audience_fit: str = Field(description="Hogyan illeszkedik a célcsoporthoz")

class CreativeDirectorOutput(BaseModel):
    creative_brief: str = Field(description="Átfogó kreatív brief szövege")
    creative_territories: List[str] = Field(description="Kreatív territóriumok")
    key_message: str = Field(description="Fő üzenet")
    tone_of_voice: str = Field(description="Hangvétel")
    synopsis_options: List[SynopsisOption] = Field(description="Kidolgozott szinopszis opciók")
    recommended_primary_synopsis_id: str = Field(description="A preferált szinopszis option_id-ja")
    director_treatment_stub: str = Field(description="Alapvető rendezői vizuális és tempó vízió")
    risks: List[str] = Field(description="Kreatív kockázatok")
