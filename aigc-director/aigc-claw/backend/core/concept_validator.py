import json
from typing import Type, Tuple, Optional, Any
from pydantic import BaseModel, ValidationError

class ConceptValidator:
    """
    A modul felelős a bejövő LLM válaszok validálásáért Pydantic sémák alapján.
    """
    
    @staticmethod
    def validate_llm_json(json_str: str, model_class: Type[BaseModel]) -> Tuple[bool, Optional[BaseModel], Optional[str]]:
        """
        Validates a JSON string against a given Pydantic model class.
        
        Args:
            json_str: The raw JSON string returned by the LLM.
            model_class: The Pydantic model to validate against.
            
        Returns:
            Tuple of (is_valid, parsed_model_instance, error_message).
            If valid, parsed_model_instance is populated and error_message is None.
            If invalid, parsed_model_instance is None and error_message contains details.
        """
        try:
            # First, attempt to parse the string as JSON
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            return False, None, f"Invalid JSON format: {str(e)}"
            
        try:
            # Second, validate against the Pydantic schema
            validated_model = model_class.model_validate(data)
            return True, validated_model, None
        except ValidationError as e:
            # Format the validation error for potential retry context
            error_msg = f"Schema validation failed:\n{e.json()}"
            return False, None, error_msg

    @staticmethod
    def format_retry_prompt(original_prompt: str, error_message: str) -> str:
        """
        Formats a fallback/retry prompt to be sent back to the LLM when validation fails.
        """
        retry_prompt = (
            f"{original_prompt}\n\n"
            f"--- ERROR IN PREVIOUS RESPONSE ---\n"
            f"Your previous response failed validation with the following error:\n{error_message}\n"
            f"Please correct the JSON structure to strictly match the requested format. "
            f"Return ONLY valid JSON."
        )
        return retry_prompt
