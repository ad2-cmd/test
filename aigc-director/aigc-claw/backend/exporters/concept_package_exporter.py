import os
import json
from backend.core.models.concept_schema import ConceptProject
from backend.core.approval_gate import ApprovalGateManager, G5_CONCEPT_PACKAGE_APPROVAL

class ConceptPackageExporter:
    """
    Fejlős a ConceptProject Markdown exportálásáért a G5 Approval után.
    """
    def __init__(self, base_result_dir: str):
        self.base_result_dir = base_result_dir

    def export(self, project: ConceptProject, gate_manager: ApprovalGateManager) -> str:
        # Ellenőrzés: csak G5 után exportálható
        if gate_manager.get_status(G5_CONCEPT_PACKAGE_APPROVAL) != "approved":
            raise ValueError("A concept_package.md csak a G5 jóváhagyása után exportálható.")

        project_dir = os.path.join(self.base_result_dir, "concepts", project.project_id)
        artifacts_dir = os.path.join(project_dir, "artifacts")
        os.makedirs(artifacts_dir, exist_ok=True)
        
        export_path = os.path.join(artifacts_dir, "concept_package.md")

        md_content = []
        md_content.append(f"# Concept Package - {project.project_id}")
        md_content.append(f"**Schema Version:** {project.schema_version}\n")
        
        # Brief
        b_data = project.artifacts.brief.structured_brief
        md_content.append("## Project Summary & Brief")
        if isinstance(b_data, dict):
            md_content.append(f"**Goals:** {b_data.get('goals', '')}")
            md_content.append(f"**Target Audience:** {b_data.get('target_audience', '')}")
            md_content.append(f"**KPIs:** {b_data.get('kpis', '')}")
            md_content.append(f"**Budget:** {b_data.get('budget_range', '')}")
            md_content.append(f"**Timing:** {b_data.get('timing', '')}")
        
        # Format / Scope
        f_data = project.artifacts.format_scope
        md_content.append("\n## Format / Language / Scope")
        md_content.append(f"**Master Format:** {f_data.master_format}")
        md_content.append(f"**Language:** {f_data.primary_language}")
        
        # Creative
        c_data = project.artifacts.creative
        md_content.append("\n## Creative Brief")
        md_content.append(c_data.creative_brief or "")
        
        md_content.append("\n## Synopsis Options")
        for syn in c_data.synopses:
            if isinstance(syn, dict):
                md_content.append(f"### {syn.get('title', '')} ({syn.get('option_id', '')})")
                md_content.append(f"**Logline:** {syn.get('logline', '')}")
                md_content.append(f"**Arc:** {syn.get('narrative_arc', '')}")
        
        md_content.append(f"\n## Recommended Primary Synopsis\nID: {c_data.selected_synopsis}")
        
        md_content.append("\n## Director Treatment Stub")
        if getattr(project.artifacts.creative, "director_treatment_stub", None):
            md_content.append(project.artifacts.creative.director_treatment_stub)
        elif isinstance(c_data, dict) and "director_treatment_stub" in c_data:
             md_content.append(c_data["director_treatment_stub"])

        md_content.append("\n## Approval Summary")
        for app in project.approvals:
            md_content.append(f"- **{app.gate_id}:** {app.status} (by {app.decision_by or 'N/A'})")

        with open(export_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md_content))
            
        return export_path
