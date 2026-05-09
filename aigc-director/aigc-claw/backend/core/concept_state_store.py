import os
import json
import shutil
from datetime import datetime
from typing import Optional

from backend.core.models.concept_schema import ConceptProject

class ConceptStateStore:
    """
    Kezeli a ConceptProject JSON állapotának atomi mentését, betöltését,
    valamint a verziózott snapshot-ok készítését.
    """
    
    def __init__(self, base_result_dir: str):
        self.base_result_dir = base_result_dir

    def _get_project_dir(self, project_id: str) -> str:
        return os.path.join(self.base_result_dir, "concepts", project_id)

    def _ensure_directories(self, project_id: str) -> str:
        """Biztosítja a szükséges mappák létezését és visszaadja a gyökérmappát."""
        project_dir = self._get_project_dir(project_id)
        os.makedirs(project_dir, exist_ok=True)
        os.makedirs(os.path.join(project_dir, "versions"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "logs"), exist_ok=True)
        os.makedirs(os.path.join(project_dir, "artifacts"), exist_ok=True)
        return project_dir

    def get_session_file_path(self, project_id: str) -> str:
        project_dir = self._ensure_directories(project_id)
        return os.path.join(project_dir, "session.json")

    def load_project(self, project_id: str) -> Optional[ConceptProject]:
        """Betölti a projektet a session.json fájlból, ha létezik."""
        session_file = self.get_session_file_path(project_id)
        if not os.path.exists(session_file):
            return None
            
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ConceptProject.model_validate(data)
        except Exception as e:
            # Hiba esetén érdemes lehet naplózni, de itt most visszaadjuk a hibát
            raise RuntimeError(f"Failed to load project {project_id}: {str(e)}")

    def save_project(self, project: ConceptProject) -> None:
        """
        Atomi módon lementi a projekt állapotát.
        Ha már van session.json, előtte backup-ot készít róla.
        """
        project_id = project.project_id
        session_file = self.get_session_file_path(project_id)
        
        # 1. Backup készítése ha már létezik
        if os.path.exists(session_file):
            backup_file = session_file + ".bak"
            shutil.copy2(session_file, backup_file)
            
        # 2. Atomi mentés: temp fájlba írás
        temp_file = session_file + ".tmp"
        
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json_data = project.model_dump_json(indent=2)
                f.write(json_data)
                
            # 3. Fájl csere (atomi művelet legtöbb fájlrendszeren)
            os.replace(temp_file, session_file)
        except Exception as e:
            if os.path.exists(temp_file):
                os.remove(temp_file)
            raise RuntimeError(f"Failed to save project {project_id}: {str(e)}")

    def create_snapshot(self, project: ConceptProject, reason: str, stage: str) -> str:
        """
        Készít egy snapshotot a jelenlegi állapotról a versions mappába,
        például egy human override alkalmával.
        Visszaadja a snapshot fájl nevét/elérhetőségét.
        """
        project_dir = self._ensure_directories(project.project_id)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        version_id = f"v_{timestamp}"
        snapshot_filename = f"session_{version_id}.json"
        snapshot_path = os.path.join(project_dir, "versions", snapshot_filename)
        
        try:
            with open(snapshot_path, "w", encoding="utf-8") as f:
                json_data = project.model_dump_json(indent=2)
                f.write(json_data)
        except Exception as e:
            raise RuntimeError(f"Failed to create snapshot for project {project.project_id}: {str(e)}")
            
        return snapshot_filename
