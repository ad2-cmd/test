from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

class SubApprovals(BaseModel):
    format_lock: bool = False
    language_context: bool = False
    scope_of_work: bool = False

class ApprovalGate(BaseModel):
    gate_id: str
    status: str = "pending"
    sub_approvals: Optional[SubApprovals] = None
    decision: Optional[str] = None
    decision_by: Optional[str] = None
    decision_at: Optional[datetime] = None
    notes: str = ""
    changed_fields: List[str] = []
    manual_override: bool = False

class VersionSnapshot(BaseModel):
    version_id: str
    created_at: str
    reason: str
    stage: str
    snapshot_path: str

class SourceReference(BaseModel):
    source_id: str
    type: str
    label: str
    location: str
    summary: str
    confidence: float

class BriefArtifact(BaseModel):
    raw_inputs: List[str] = []
    structured_brief: Dict[str, Any] = {}

class FormatScopeArtifact(BaseModel):
    master_format: Optional[str] = None
    primary_language: Optional[str] = None

class CreativeArtifact(BaseModel):
    creative_brief: Optional[str] = None
    synopses: List[Any] = []
    selected_synopsis: Optional[str] = None
    director_treatment_stub: Optional[str] = None
    risks: List[str] = []

class Artifacts(BaseModel):
    brief: BriefArtifact = Field(default_factory=BriefArtifact)
    format_scope: FormatScopeArtifact = Field(default_factory=FormatScopeArtifact)
    creative: CreativeArtifact = Field(default_factory=CreativeArtifact)

class ConceptProject(BaseModel):
    project_id: str
    schema_version: str = "1.2"
    status: str = "in_progress"
    current_stage: str = "brief_intake"
    approvals: List[ApprovalGate] = []
    versions: List[VersionSnapshot] = []
    artifacts: Artifacts = Field(default_factory=Artifacts)
    assumptions: List[str] = []
    risks: List[str] = []
    source_references: List[SourceReference] = []
    human_overrides: Dict[str, Any] = {}
