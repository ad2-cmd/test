import os
import json
from datetime import datetime
from typing import Dict, Any, Optional

class AgentRunLogger:
    """
    Strukturált JSONL naplózást biztosít az Agent futásokhoz.
    """
    
    def __init__(self, base_result_dir: str):
        self.base_result_dir = base_result_dir

    def _get_log_file_path(self, project_id: str) -> str:
        log_dir = os.path.join(self.base_result_dir, "concepts", project_id, "logs")
        os.makedirs(log_dir, exist_ok=True)
        return os.path.join(log_dir, "agent_runs.jsonl")

    def log_run(
        self, 
        project_id: str, 
        agent_name: str, 
        status: str, 
        input_data: Any, 
        output_data: Optional[Any] = None,
        error_message: Optional[str] = None
    ) -> None:
        """
        Naplózza egy agent futását.
        A status tipikusan 'success' vagy 'error'.
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "agent": agent_name,
            "status": status,
            "input": input_data,
            "output": output_data,
            "error": error_message
        }
        
        log_file = self._get_log_file_path(project_id)
        
        try:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        except Exception as e:
            # Végső esetben, ha nem tud írni, standard hiba (vagy elnyeljük, hogy ne állítsa meg a futást)
            print(f"AgentRunLogger error writing to {log_file}: {str(e)}")
