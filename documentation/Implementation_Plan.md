# AVA Concept Master Agent MVP - Implementációs Terv (1. Fázis: Koncepcionálás)

A cél egy szűk, stabil, implementálható AVA Concept Master Agent MVP (M1) létrehozása az AIGC-Claw architekturális alapjain. Az MVP fókuszált célja kizárólag az alábbi pipeline megvalósítása: **Brief Intake → Re-Brief → Format / Language / Scope → Creative Brief → Synopsis Options → Approval Packet**.

## 1. Új backend modulok

A meglévő AIGC-Claw architektúra mellé/fölé a következő új, koncept-specifikus alapmodulok bevezetése szükséges:
- **`core/concept_orchestrator.py`**: A szűkített Koncepcionálás alfázisait irányító állapotgép.
- **`core/concept_state_store.py`**: A JSON-alapú session állapot biztonságos, tranzakcionális mentéséért és betöltéséért (Atomic Save) felelős modul. Emellett minden "human override" (manuális szerkesztés) hatására köteles verziózott snapshotot (version snapshot) készíteni az aktuális állapotról.
- **`core/approval_gate.py`**: A fázisok közötti emberi jóváhagyási pontokat kezelő és validáló központi logika.
- **`core/concept_validator.py`**: A bemeneti adatok és a generált JSON struktúrák séma-szintű validálását (Pydantic modellek alapján) végző modul.
- **`core/agent_logger.py`**: Az összes ágens futásának (bemenet, llm_output, hibák) strukturált naplózására szolgáló dedikált komponens.
- **`exporters/concept_package_exporter.py`**: A G5 jóváhagyást követően a koncepció (Approval Packet) kiexportálása Markdown dokumentumként a további fázisok számára.

*(Megjegyzés: A `ResearchEngine`, `PersonaSimulator` és egyéb kiegészítő modulok a P2 fázisba kerültek.)*

## 2. Új agentek (Pydantic kimenettel)

Minden Agent outputját szigorúan Pydantic sémához kell kötni.

**P0 Agentek (MVP Fókusz):**
- **`BriefIntakeAgent`**: Értelmezi az ügyféltől kapott nyers anyagokat, strukturált Brief Sheet-et készít.
- **`ReBriefAgent`**: Hiányosságok esetén célzott kérdéseket generál és re-brief javaslatot ad az ügyfél felé.
- **`FormatLanguageScopeAgent`**: Meghatározza a mester formátumot, a kulturális/nyelvi beállításokat és a production scope-ot.
- **`CreativeDirectorAgent`**: A véglegesített brief alapján kreatív briefet ír, valamint kidolgoz több szinopszis opciót és egy alap rendezői treatment-et. 
  *Kimeneti struktúra (Pydantic):*
  - `creative_brief`: Szöveges brief összefoglaló
  - `synopsis_options`: Szótár vagy lista a szinopszis verziókról
  - `recommended_primary_synopsis_id`: Az ágens által legjobbnak ítélt verzió azonosítója
  - `director_treatment_stub`: Alapvető rendezői vízió

*(Fontos: A `CreativeDirectorAgent` a P1/P2 backlogban szét lesz bontva **CreativeBriefAgent**, **SynopsisAgent** és **TreatmentAgent** modulokra a jobb specializáció érdekében.)*

## 3. JSON schema a concept projecthez

A projekt állapotát a sessionben egy kiterjesztett JSON struktúrában tároljuk:

```json
{
  "project_id": "ava-concept-12345",
  "schema_version": "1.2",
  "status": "in_progress",
  "current_stage": "brief_intake",
  "approvals": [
    {
      "gate_id": "g2_format_scope",
      "status": "pending",
      "sub_approvals": {
        "format_lock": false,
        "language_context": false,
        "scope_of_work": false
      },
      "decision": null,
      "approved_at": null,
      "approved_by": null,
      "notes": ""
    }
  ],
  "versions": [
    {
      "version_id": "v0002",
      "created_at": "2026-05-09T14:00:00Z",
      "reason": "human_edit",
      "stage": "synopsis",
      "snapshot_path": "versions/session_v0002.json"
    }
  ],
  "artifacts": {
    "brief": { ... },
    "format_scope": { ... },
    "creative": { ... }
  },
  "assumptions": [],
  "risks": [],
  "source_references": [
    {
      "source_id": "src_001",
      "type": "pdf",
      "label": "Brand book",
      "location": "page 3",
      "summary": "Színkódok",
      "confidence": 0.82
    }
  ],
  "human_overrides": {}
}
```

## 4. API endpointok

A P0-ás folyamat menedzseléséhez:
- **`POST /api/concept/init`**: Új koncepcionálási projekt létrehozása.
- **`GET /api/concept/{project_id}`**: A teljes projekt objektum lekérdezése.
- **`GET /api/concept/{project_id}/status`**: Projekt szűkített metaadat/státusz lekérdezés.
- **`POST /api/concept/{project_id}/brief/process`**: Nyers brief feltöltése és folyamat indítása.
- **`POST /api/concept/{project_id}/run-next`**: A következő automatizált (Agent) fázis elindítása.
- **`POST /api/concept/{project_id}/gate/{gate_id}/approve`**: Approval Gate jóváhagyása (G2 esetén mind a 3 sub-approval ellenőrzése).
- **`POST /api/concept/{project_id}/gate/{gate_id}/reject`**: Elutasítás "notes" kíséretében.
- **`POST /api/concept/{project_id}/gate/{gate_id}/edit`**: Manuális JSON felülírás beküldése (Snapshot készül).
- **`POST /api/concept/{project_id}/export`**: A `concept_package.md` kiexportálása (KIZÁRÓLAG sikeres G5 jóváhagyás után).

## 5. Explicit Approval Gate Lista (G1-G5)

1. **G1 Brief Sheet Approval**: Az értelmezett ügyfél brief és az esetleges Re-Brief kérdések jóváhagyása.
2. **G2 Format / Language / Scope Approval**: A képarány (`format_lock`), a nyelvi beállítások (`language_context`) és a gyártási scope (`scope_of_work`) véglegesítése (három kötelező sub-approval flag).
3. **G3 Creative Brief Approval**: Az ügynökségi kreatív brief elfogadása.
4. **G4 Synopsis Selection**: A generált szinopszis opciók közül a nyertes irány kiválasztása.
5. **G5 Concept Package Approval**: A végleges Koncepció Csomag jóváhagyása az exportálást megelőzően.

## 6. Fájlszintű Coding Task Terv (Kódolási Sorrend)

Az implementáció az alábbi sorrendben történik (mindegyik fájlhoz tartozik Pytest fájl a `tests/` mappában):

### Step 1: Alap Pydantic modellek és Validáció (Data Layer)
- **Cél**: A JSON struktúra és az Agent outputok típusbiztos definíciója.
- **Fájlok**: 
  - `backend/core/models/concept_schema.py` (A teljes projekt JSON struktúrája, Pydantic modellekkel: approvals, versions, artifacts).
  - `backend/core/models/agent_outputs.py` (Az agentek specifikus kimeneti sémái: CreativeDirectorAgent output stb.).
  - `backend/core/concept_validator.py` (Validációs és retry fallback logika).
- **Tesztek**: `tests/core/test_concept_validator.py` (Sikeres és hibás JSON-ok tesztelése, fallback ellenőrzés).

### Step 2: Storage és Naplózás (Persistence Layer)
- **Cél**: Atomic mentések, snapshotok, és futás naplózás.
- **Fájlok**:
  - `backend/core/concept_state_store.py` (Atomic Save, session load, `versions/` snapshot mappa kezelése human edit esetén).
  - `backend/core/agent_logger.py` (Agent futások logolása külön `.log` vagy `.jsonl` fájlba).
- **Tesztek**: `tests/core/test_state_store.py` (Atomic írás tesztelése temp fájlokkal, snapshot generálás tesztje).

### Step 3: Approval Gates (Logic Layer)
- **Cél**: A G1-G5 kapuk logikájának megvalósítása, G2 sub-approval ellenőrzéssel.
- **Fájlok**:
  - `backend/core/approval_gate.py` (Állapotátmenetek, edit, reject logika, G2 sub_approval validáció).
- **Tesztek**: `tests/core/test_approval_gate.py` (G2 részleges jóváhagyás elutasítása, sikeres G5 validáció).

### Step 4: Agents (Execution Layer)
- **Cél**: Az LLM hívások és prompt contractok.
- **Fájlok**:
  - `backend/core/agents/brief_intake_agent.py`
  - `backend/core/agents/rebrief_agent.py`
  - `backend/core/agents/format_language_scope_agent.py`
  - `backend/core/agents/creative_director_agent.py` (Strukturált output: brief, synopsis_options, rec_id, treatment_stub).
- **Tesztek**: `tests/agents/test_concept_agents.py` (Mock LLM klienssel az outputok Pydantic parse-olásának tesztelése).

### Step 5: Orchestrator és Export (Workflow Layer)
- **Cél**: A folyamat irányítása és a Markdown export.
- **Fájlok**:
  - `backend/core/concept_orchestrator.py` (`run-next` hívásra a pipeline léptetése).
  - `backend/exporters/concept_package_exporter.py` (Kizárólag G5 után hívható Markdown generátor).
- **Tesztek**: `tests/core/test_orchestrator.py` (Teljes pipeline átmenetek szimulációja).

### Step 6: API Routers (Interface Layer)
- **Cél**: A REST endpointok implementálása.
- **Fájlok**:
  - `backend/api/routers/concept.py` (FastAPI routerek az orchestratorhoz, store-hoz és exporterhez kötve).
- **Tesztek**: `tests/api/test_concept_router.py` (FastAPI TestClient-tel endpointok hívása).

## 7. M1 Definition of Done

Az M1 MVP mérföldkő akkor tekintendő befejezettnek, ha teljesülnek a következők:
1. **Folyamat futása**: A backend önállóan, hiba nélkül le tud futtatni egy **Brief Intake → Re-Brief → Format / Language / Scope → Creative Brief → Synopsis Options → Approval Packet** folyamatot.
2. **Approval Gates**: G1-G5 stabil. A G2 "format_lock", "language_context", "scope_of_work" sub-approvaljai megkövetelve.
3. **Atomic State & Snapshots**: Minden "human override" (edit) esetén az állapot elmentődik a verziólistába és fizikai snapshot fájl készül róla.
4. **Validáció & Fallback**: Minden Agent outputja (`CreativeDirectorAgent` 4 részes kimenete is) Pydantic sémára van kötve. Hiba esetén a rendszer fallback/retry logikát alkalmaz.
5. **Agent Naplózás (Logging)**: Minden Agent futása (prompt, válasz, időbélyeg) dedikáltan naplózva van.
6. **Concept Package Export**: A Markdown `concept_package.md` export sikeresen lefut, de *kizárólag* egy G5 engedélyezett projekt esetén.
7. **Tesztek**: Az összes definiált Pytest (Unit, Agent mock, End-to-End) 100%-os sikerrel lefut.
