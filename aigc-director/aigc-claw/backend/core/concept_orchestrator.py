from typing import Dict, Any, Optional

from backend.core.models.concept_schema import ConceptProject
from backend.core.concept_state_store import ConceptStateStore
from backend.core.approval_gate import (
    ApprovalGateManager,
    G1_BRIEF_SHEET_APPROVAL,
    G2_FORMAT_LANGUAGE_SCOPE_APPROVAL,
    G3_CREATIVE_BRIEF_APPROVAL,
    G4_SYNOPSIS_SELECTION,
    G5_CONCEPT_PACKAGE_APPROVAL
)
from backend.core.agent_run_logger import AgentRunLogger

from backend.core.agents.concept.brief_intake_agent import BriefIntakeAgent
from backend.core.agents.concept.rebrief_agent import ReBriefAgent
from backend.core.agents.concept.format_language_scope_agent import FormatLanguageScopeAgent
from backend.core.agents.concept.creative_director_agent import CreativeDirectorAgent
from backend.exporters.concept_package_exporter import ConceptPackageExporter

class ConceptOrchestrator:
    """
    Az M1 AVA Concept Pipeline fő vezérlője. 
    Kezeli a state tranzíciókat, agent futtatásokat és az approval gate-eket.
    """
    def __init__(self, base_result_dir: str):
        self.state_store = ConceptStateStore(base_result_dir)
        self.logger = AgentRunLogger(base_result_dir)
        self.exporter = ConceptPackageExporter(base_result_dir)

    def init_project(self, project_id: str, raw_input: str) -> ConceptProject:
        project = self.state_store.load_project(project_id)
        if not project:
            project = ConceptProject(project_id=project_id, current_stage="brief_intake")
            project.artifacts.brief.raw_inputs.append(raw_input)
            
            # Init gates
            ApprovalGateManager(project)
            
            self.state_store.save_project(project)
        return project

    def get_project(self, project_id: str) -> Optional[ConceptProject]:
        return self.state_store.load_project(project_id)

    def run_next(self, project_id: str) -> ConceptProject:
        """
        Lefuttatja a soron következő agent(ek)et a current_stage alapján.
        """
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")

        gate_manager = ApprovalGateManager(project)

        if project.current_stage == "brief_intake":
            # 1. Brief Intake
            brief_agent = BriefIntakeAgent(project_id, self.logger)
            b_out = brief_agent.run({"raw_inputs": project.artifacts.brief.raw_inputs})
            project.artifacts.brief.structured_brief = b_out.model_dump()
            
            # 2. ReBrief
            rebrief_agent = ReBriefAgent(project_id, self.logger)
            rb_out = rebrief_agent.run({"brief": project.artifacts.brief.structured_brief})
            project.artifacts.brief.structured_brief["rebrief"] = rb_out.model_dump()
            
            project.current_stage = "g1_review"
            self.state_store.save_project(project)
            
        elif project.current_stage == "format_language_scope":
            if not gate_manager.can_proceed_to_stage("format_language_scope"):
                raise PermissionError("G1 Approval missing.")
                
            fls_agent = FormatLanguageScopeAgent(project_id, self.logger)
            fls_out = fls_agent.run({"brief": project.artifacts.brief.structured_brief})
            project.artifacts.format_scope.master_format = fls_out.master_format
            project.artifacts.format_scope.primary_language = fls_out.language_profile
            
            project.current_stage = "g2_review"
            self.state_store.save_project(project)

        elif project.current_stage == "creative_director":
            if not gate_manager.can_proceed_to_stage("creative_director"):
                raise PermissionError("G2 Approval missing.")
                
            cd_agent = CreativeDirectorAgent(project_id, self.logger)
            cd_out = cd_agent.run({"format": project.artifacts.format_scope.model_dump()})
            
            project.artifacts.creative.creative_brief = cd_out.creative_brief
            project.artifacts.creative.synopses = [s.model_dump() for s in cd_out.synopsis_options]
            project.artifacts.creative.selected_synopsis = cd_out.recommended_primary_synopsis_id
            
            # Mentjük a treatment stub-ot, ha kell a markdownba
            project.artifacts.creative.director_treatment_stub = cd_out.director_treatment_stub
            
            project.current_stage = "g3_g4_review"
            self.state_store.save_project(project)

        return project

    def approve_gate(
        self, 
        project_id: str, 
        gate_id: str, 
        decision_by: str, 
        sub_approvals: Optional[Dict[str, bool]] = None
    ) -> ConceptProject:
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")
        manager = ApprovalGateManager(project)
        
        is_approved = manager.approve(gate_id, decision_by=decision_by, sub_approvals=sub_approvals)
        
        # Állapotgépi tranzíciók, ha teljes approval történt
        if is_approved:
            if gate_id == G1_BRIEF_SHEET_APPROVAL and project.current_stage == "g1_review":
                project.current_stage = "format_language_scope"
            elif gate_id == G2_FORMAT_LANGUAGE_SCOPE_APPROVAL and project.current_stage == "g2_review":
                project.current_stage = "creative_director"
            elif gate_id == G4_SYNOPSIS_SELECTION and manager.get_status(G3_CREATIVE_BRIEF_APPROVAL) == "approved":
                project.current_stage = "g5_review"

        self.state_store.save_project(project)
        return project

    def reject_gate(self, project_id: str, gate_id: str, decision_by: str, notes: str) -> ConceptProject:
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")
        manager = ApprovalGateManager(project)
        manager.reject(gate_id, decision_by=decision_by, notes=notes)
        self.state_store.save_project(project)
        return project

    def edit_project(self, project_id: str, changed_fields: list, reason: str) -> ConceptProject:
        """Példa manuális beavatkozásra: Snapshot készítése"""
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")
        self.state_store.create_snapshot(project, reason=reason, stage=project.current_stage)
        # Ide jönne az adatok tényleges felülírása a patch paraméterből
        self.state_store.save_project(project)
        return project

    def export_concept_package(self, project_id: str) -> str:
        project = self.get_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found.")
        manager = ApprovalGateManager(project)
        return self.exporter.export(project, manager)
