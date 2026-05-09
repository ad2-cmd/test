from datetime import datetime
from typing import List, Optional, Dict
from backend.core.models.concept_schema import ConceptProject, ApprovalGate, SubApprovals

G1_BRIEF_SHEET_APPROVAL = "G1_BRIEF_SHEET_APPROVAL"
G2_FORMAT_LANGUAGE_SCOPE_APPROVAL = "G2_FORMAT_LANGUAGE_SCOPE_APPROVAL"
G3_CREATIVE_BRIEF_APPROVAL = "G3_CREATIVE_BRIEF_APPROVAL"
G4_SYNOPSIS_SELECTION = "G4_SYNOPSIS_SELECTION"
G5_CONCEPT_PACKAGE_APPROVAL = "G5_CONCEPT_PACKAGE_APPROVAL"

ALL_GATES = [
    G1_BRIEF_SHEET_APPROVAL,
    G2_FORMAT_LANGUAGE_SCOPE_APPROVAL,
    G3_CREATIVE_BRIEF_APPROVAL,
    G4_SYNOPSIS_SELECTION,
    G5_CONCEPT_PACKAGE_APPROVAL
]

class ApprovalGateManager:
    """
    Kezeli az 5 alapvető jóváhagyási kaput (Approval Gate) és a projekt szintű validációkat.
    """
    
    def __init__(self, project: ConceptProject):
        self.project = project
        self._initialize_gates()

    def _initialize_gates(self):
        """Inicializálja a még hiányzó gate-eket pending állapotban."""
        existing_gates = {g.gate_id for g in self.project.approvals}
        
        for gate_id in ALL_GATES:
            if gate_id not in existing_gates:
                new_gate = ApprovalGate(gate_id=gate_id, status="pending")
                if gate_id == G2_FORMAT_LANGUAGE_SCOPE_APPROVAL:
                    new_gate.sub_approvals = SubApprovals()
                self.project.approvals.append(new_gate)

    def get_gate(self, gate_id: str) -> ApprovalGate:
        for g in self.project.approvals:
            if g.gate_id == gate_id:
                return g
        raise ValueError(f"Gate {gate_id} nem található.")

    def get_status(self, gate_id: str) -> str:
        return self.get_gate(gate_id).status

    def _update_gate(
        self, 
        gate_id: str, 
        status: str, 
        decision: str, 
        decision_by: Optional[str] = None, 
        notes: str = "", 
        changed_fields: List[str] = None
    ) -> None:
        gate = self.get_gate(gate_id)
        gate.status = status
        gate.decision = decision
        gate.decision_by = decision_by or "system"
        gate.decision_at = datetime.utcnow()
        gate.notes = notes
        
        if changed_fields is not None:
            gate.changed_fields = changed_fields
            gate.manual_override = len(changed_fields) > 0

    def approve(
        self, 
        gate_id: str, 
        decision_by: Optional[str] = None, 
        notes: str = "", 
        changed_fields: List[str] = None,
        sub_approvals: Optional[Dict[str, bool]] = None
    ) -> bool:
        """
        Approve metódus. G2 esetén csak akkor lesz 'approved', ha minden sub-approval is True.
        """
        gate = self.get_gate(gate_id)
        
        # G2 sub-approvals frissítése és ellenőrzése
        if gate_id == G2_FORMAT_LANGUAGE_SCOPE_APPROVAL:
            if sub_approvals:
                if "format_lock" in sub_approvals:
                    gate.sub_approvals.format_lock = sub_approvals["format_lock"]
                if "language_context" in sub_approvals:
                    gate.sub_approvals.language_context = sub_approvals["language_context"]
                if "scope_of_work" in sub_approvals:
                    gate.sub_approvals.scope_of_work = sub_approvals["scope_of_work"]
            
            # Ha bármelyik False, akkor részleges approval, státusz továbbra is pending/blocked
            if not (gate.sub_approvals.format_lock and 
                    gate.sub_approvals.language_context and 
                    gate.sub_approvals.scope_of_work):
                self._update_gate(gate_id, "pending", "partial_approve", decision_by, notes, changed_fields)
                return False

        self._update_gate(gate_id, "approved", "approve", decision_by, notes, changed_fields)
        return True

    def reject(
        self, 
        gate_id: str, 
        decision_by: Optional[str] = None, 
        notes: str = "", 
        changed_fields: List[str] = None
    ) -> None:
        """Reject metódus: megállítja a folyamatot."""
        self._update_gate(gate_id, "rejected", "reject", decision_by, notes, changed_fields)

    def needs_revision(
        self, 
        gate_id: str, 
        decision_by: Optional[str] = None, 
        notes: str = "", 
        changed_fields: List[str] = None
    ) -> None:
        """Needs revision: a gate újrafuttatást / módosítást igényel."""
        self._update_gate(gate_id, "needs_revision", "needs_revision", decision_by, notes, changed_fields)

    def can_proceed_to_stage(self, target_stage: str) -> bool:
        """
        Blokkolási szabályok alapján ellenőrzi, hogy tovább lehet-e lépni.
        """
        # G1 approval nélkül nem indulhat G2 utáni fázis (Re-Brief / Format)
        if target_stage in ["format_language_scope", "creative_brief", "synopsis_options", "concept_package"]:
            if self.get_status(G1_BRIEF_SHEET_APPROVAL) != "approved":
                return False
                
        # G2 approval nélkül nem indulhat Creative Brief
        if target_stage in ["creative_brief", "synopsis_options", "concept_package"]:
            if self.get_status(G2_FORMAT_LANGUAGE_SCOPE_APPROVAL) != "approved":
                return False
                
        # G3 approval nélkül nem indulhat Synopsis Options
        if target_stage in ["synopsis_options", "concept_package"]:
            if self.get_status(G3_CREATIVE_BRIEF_APPROVAL) != "approved":
                return False
                
        # G4 approval nélkül nem készülhet final Approval Packet (concept package)
        if target_stage == "concept_package":
            if self.get_status(G4_SYNOPSIS_SELECTION) != "approved":
                return False
                
        # G5 approval nélkül nem exportálható concept_package.md
        if target_stage == "export":
            if self.get_status(G5_CONCEPT_PACKAGE_APPROVAL) != "approved":
                return False
                
        return True

    def get_next_gate(self) -> Optional[str]:
        """Visszaadja a soron következő, még nem approved gate ID-ját."""
        for gate_id in ALL_GATES:
            if self.get_status(gate_id) != "approved":
                return gate_id
        return None
