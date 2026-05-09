from abc import ABC, abstractmethod
from typing import Any, Type, Optional
from pydantic import BaseModel

from backend.core.concept_validator import ConceptValidator
from backend.core.agent_run_logger import AgentRunLogger

class BaseConceptAgent(ABC):
    """
    Az összes Concept P0 ágens alaposztálya.
    Gondoskodik a strukturált kimenet validációjáról és a logolásról.
    """
    
    def __init__(self, project_id: str, logger: AgentRunLogger):
        self.project_id = project_id
        self.logger = logger
        
    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Az agent neve (pl. 'BriefIntakeAgent')"""
        pass
        
    @property
    @abstractmethod
    def stage(self) -> str:
        """A fázis amiben az agent fut (pl. 'brief_intake')"""
        pass
        
    @property
    @abstractmethod
    def output_model(self) -> Type[BaseModel]:
        """A Pydantic séma, aminek a validálásakor meg kell felelni."""
        pass
        
    @abstractmethod
    def run(self, input_data: Any) -> BaseModel:
        """
        Az agent fő futtatási logikája. Ezt kell felülírni a leszármazottakban.
        Sikeres lefutás esetén visszaad egy valid Pydantic modellt.
        Hiba esetén Exception-t dob, ami logolásra kerül.
        """
        pass

    def validate_output(self, raw_output_json: str) -> BaseModel:
        """
        Validálja a nyers JSON-t a megadott Pydantic séma ellenében.
        Hibát dob, ha érvénytelen.
        """
        is_valid, parsed_model, error_msg = ConceptValidator.validate_llm_json(
            raw_output_json, self.output_model
        )
        if not is_valid:
            # Error logolása majd továbbdobása a hívónak
            raise ValueError(f"Agent validation failed: {error_msg}")
        return parsed_model
        
    def log_success(self, input_data: Any, output_data: BaseModel) -> None:
        """Naplózza a sikeres futást."""
        self.logger.log_run(
            project_id=self.project_id,
            agent_name=self.agent_name,
            status="success",
            input_data=input_data,
            output_data=output_data.model_dump()
        )
        
    def log_error(self, input_data: Any, error_message: str) -> None:
        """Naplózza a sikertelen futást."""
        self.logger.log_run(
            project_id=self.project_id,
            agent_name=self.agent_name,
            status="error",
            input_data=input_data,
            error_message=error_message
        )
