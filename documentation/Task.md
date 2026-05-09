# AVA Concept Master Agent MVP - Tasks (M1)

## Step 1: Alap Pydantic modellek és Validáció (Data Layer)
- `[x]` `backend/core/models/concept_schema.py` létrehozása.
- `[x]` `backend/core/models/agent_outputs.py` létrehozása.
- `[x]` `backend/core/concept_validator.py` implementálása.
- `[x]` `tests/core/test_concept_validator.py` megírása.

## Step 2: Storage és Naplózás (Persistence Layer)
- `[x]` `backend/core/concept_state_store.py` (Atomic Save, snapshots).
- `[x]` `backend/core/agent_run_logger.py` implementálása.
- `[x]` `tests/core/test_concept_state_store.py` megírása.
- `[x]` `tests/core/test_agent_run_logger.py` megírása.

## Step 3: Approval Gates (Logic Layer)
- `[x]` `backend/core/approval_gate.py` (G1-G5 logikák, G2 sub-approvals).
- `[x]` `tests/core/test_approval_gate.py` megírása.

## Step 4: Agents (Execution Layer)
- `[x]` `backend/core/agents/concept/brief_intake_agent.py`
- `[x]` `backend/core/agents/concept/rebrief_agent.py`
- `[x]` `backend/core/agents/concept/format_language_scope_agent.py`
- `[x]` `backend/core/agents/concept/creative_director_agent.py`
- `[x]` `tests/agents/concept/test_base_concept_agent.py` megírása.
- `[x]` `tests/agents/concept/test_brief_intake_agent.py` megírása.
- `[x]` `tests/agents/concept/test_rebrief_agent.py` megírása.
- `[x]` `tests/agents/concept/test_format_language_scope_agent.py` megírása.
- `[x]` `tests/agents/concept/test_creative_director_agent.py` megírása.

## Step 5: Orchestrator és Export (Workflow Layer)
- `[x]` `backend/core/concept_orchestrator.py` implementálása.
- `[x]` `backend/exporters/concept_package_exporter.py` (Csak G5 után fut).
- `[x]` `tests/core/test_concept_orchestrator.py` megírása.
- `[x]` `tests/exporters/test_concept_package_exporter.py` megírása.

## Step 6: API Routers (Interface Layer)
- `[x]` `backend/api/routers/concept.py` (FastAPI routerek).
- `[x]` `backend/api/routers/__init__.py` (concept_router export hozzáadva).
- `[x]` `backend/api/app.py` (concept_router regisztrálva).
- `[x]` `tests/api/test_concept_router.py` megírása.

## M1 Definition of Done — TELJESÍTVE ✅
- `[x]` Teljes pipeline fut (Brief → Format → Creative → Approval Packet)
- `[x]` G1-G5 approval gate-ek stabilak, G2 sub-approval kényszerített
- `[x]` Atomic save + human edit version snapshot
- `[x]` Pydantic-kötött agent outputok, ConceptValidator retry-fallback előkészítve
- `[x]` Agent futás JSONL naplózás
- `[x]` concept_package.md export kizárólag G5 után
- `[x]` Összes Pytest teszt (10) 100%-os sikerrel lefut
