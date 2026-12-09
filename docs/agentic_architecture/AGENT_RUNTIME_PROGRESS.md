# Agent Runtime Progress — Execution OS

**Purpose:** долговечная инженерная память агентной программы. Не история чата.

Checkpoints **append-only**. Не переписывать предыдущие записи.

**Program:** Monthly Planning Agentic Orchestration<br>
**Stack law:** Python + LangGraph + Supabase shared state + EOS-SEC + replaceable LLM adapter + Streamlit Control Room<br>
**Decomposition law:** one major professional role = one specialized agent. Shared capabilities are not agents.

## Current snapshot (not a checkpoint)

- **Program:** Monthly Planning Agentic Orchestration
- **Current agent:** MONTHLY_PLAN_CONSTRUCTOR
- **Progress:** **10 / 10** technical base + **professional Human Review/Confirm runtime** + **full professional live proof** + **row-level decisions** + **Human Surface V0.4–V0.6E**
- **DONE:** Increments 1–10 / 11A–11D as before · **RUNTIME-A** Human Review Gate in Constructor runtime · **RUNTIME-B** Human Confirm Gate + professional completion · **FULL PROFESSIONAL LIVE PROOF** (`run-119f4976-8d57-464d-b4d1-629a4128302d`) · **ROW DECISIONS** (`4e80b33551856439129d45a110e0c9272c8499c2`) · **HUMAN SURFACE V0.4–V0.6E** (`e71b3405144df927788ba142af3d5babe2207c23`)
- **NEXT:** investigate only `REALITY_LOADED` → `PACKAGE_BUILT` on the stalled September Human Surface run. Do not redesign Human Surface. After that fix, create one new October mission. Do not reuse `run-830bc0c5-5a10-4ab6-9a19-da822662e041`. Constructor is **NOT COMPLETE** and **NOT FROZEN**. **No second professional agent before Constructor freeze.**
- **RUNTIME-A commit:** `6fadb815d7970111e033386cb188a6e9393e148d`
- **RUNTIME-B commit:** `51062f4b7f889800e7207da995635767904b940f`
- **ROW DECISION commit:** `4e80b33551856439129d45a110e0c9272c8499c2` (`4e80b33`)
- **HUMAN SURFACE commit:** `e71b3405144df927788ba142af3d5babe2207c23` (`e71b340`)
- **HEAD:** `e71b3405144df927788ba142af3d5babe2207c23` (`wip/increment-11c-persistent-shadow-stores`) — code only; this documentation checkpoint is not yet committed
- **Professional contracts:** **COMPLETE**
- **Professional runtime:** **COMPLETE THROUGH HUMAN CONFIRM**
- **Human Review runtime:** **DONE**
- **Human Confirm runtime:** **DONE**
- **Full professional path:** **LIVE PROVEN**
- **Human Review process restart:** **LIVE PROVEN**
- **Human Confirm process restart:** **LIVE PROVEN**
- **Durable checkpoint recovery:** **LIVE PROVEN**
- **Unclean crash recovery:** **NOT TESTED**
- **Same-wait Confirm idempotency:** **TEST-PROVEN**, not separately live-proven
- **Post-completion stale confirm replay:** **LIVE PROVEN SAFE STALE REJECTION**
- **Professional observability detail:** **GAP**
- **Control Room professional visualization:** **HUMAN SURFACE V0.4–V0.6E ACCEPTED IN CODE**. Live browser visual review: **NOT PROVEN**
- **Constructor V0.1 backend / runtime live proof:** **COMPLETE** for the earlier narrow run only
- **Constructor overall:** **NOT COMPLETE**
- **Constructor V0.1:** **NOT FROZEN**
- **Open runtime defect:** `REALITY_LOADED` → `PACKAGE_BUILT` on `run-830bc0c5-5a10-4ab6-9a19-da822662e041` (сентябрь-2026, 530 reality rows, package absent, row decisions 0)
- **ARCHITECTURAL REUSE PROOF #1:** **PASS**
- **ARCHITECTURAL REUSE PROOF #2:** **PASS**
- **Increment 10 status:** 10.0 DONE · 10.A0 DONE · 10.A1 DONE · 10.1–10.9B DONE · **10.10 DONE** · **10.10A DONE** · Increment 10 overall **FUNCTIONALLY COMPLETE**
- **Shadow composition:** **11A DONE** · **11B DONE** · **11C DONE** · **11C.1–11C.5 DONE** · **11D DONE**
- **Professional Passport:** **DONE**
- **Real September Shadow run:** **NOT STARTED** (superseded sequencing: live professional proof first)
- **Admission Agent:** **NOT STARTED**
Historical checkpoints below are append-only and are **not** rewritten.

---

============================================================
CHECKPOINT — 2026-08-24 — CONSTRUCTOR AGENT — INCREMENT 2
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[2] Candidate Package Artifact

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Runtime specification committed: `docs/agentic_architecture/AGENT_RUNTIME_V0_1_CONSTRUCTOR_MISSION.md` (`d8eeff3`). Design law only; does not install LangGraph.
- Increment 1 committed: `ConstructorMissionScope` + deterministic `bind_scope_to_mission` + post-bind assertion + 447-row MPCA-003 regression (`775993f`).
- Increment 2 committed: immutable `CandidatePackage` / `CandidateRecord` + `build_candidate_package` (`862279b`).
- Package is a structured Python artifact: UUID `package_id`, `schema_version=1.0`, provenance, summary counts, labor-norm status. Not a DataFrame, not a Streamlit table, not a plan write.
- Out-of-scope candidates fail closed. Physical qty ≠ feasible qty ≠ commitment qty. Missing price / `UNRESOLVED` labor does not drop a candidate.
- Increments 1–2 are isolated modules. They are **not** wired to Page10B, `runtime.py`, read services, or LangGraph.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Цифровой сотрудник Constructor теперь имеет две доказанные способности ядра:

1. Он знает **где** имеет право работать (mission scope: project + month + optional facility/discipline/system/IWP/queue; scope never expands).
2. Он умеет оформить **формальный бизнес-артефакт** своей работы (Candidate Package) для будущего handoff в Admission — а не таблицу на экране и не текст модели.

Это ещё не автономный runtime. Это доказанный contract core.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**
[2] Candidate Package Artifact — **DONE** (this checkpoint)
[3] Secure Read Tool Adapters — **NEXT**
[4] Labor Norm Resolver integration — **NOT STARTED**
[5] Exception Engine — **NOT STARTED**
[6] Pure Python Lifecycle — **NOT STARTED**
[7] LangGraph Runtime — **NOT STARTED**
[8] Durable HITL / Resume — **NOT STARTED**
[9] Structured Handoff — **NOT STARTED**
[10] Agent Control Room Integration — **NOT STARTED**

Progress: **2 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–2 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

Существующий `monthly_planning_orchestrator_service.py` / Page51 — MPO feasibility cockpit продукта, **не** Constructor Runtime.

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

Разделение статуса:

| Capability | Status |
|------------|--------|
| Architecture baseline docs | DESIGNED + COMMITTED + PUSHED (`0e16e5f`) |
| Constructor Runtime v0.1 spec | DESIGNED + COMMITTED + PUSHED (`d8eeff3`). Not an implementation grant. |
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| MPCA-001 predecessor: `runtime.py` / `domain.py` / `skills.py` / `tools.py` / validators | EXISTS (committed earlier `4d7d21b`). Synchronous READ/CLASSIFY/PROPOSE. Not the increment graph. Not wired to Increments 1–2. |
| EOS-SEC issuer + trusted read executor + `MPCA_ALLOWED_TOOLS` | EXISTS (MPCA-001). New runtime does not call them yet. |
| MPCA-002 write stack / MPCA-003 Page10B workbench | DIRTY worktree experiment. **Not** accepted Constructor Runtime. Live write not approved. |

**MISSION CONTRACTS (implemented):** `ConstructorMissionScope`, `build_constructor_mission_scope`

**BUSINESS ARTIFACTS (implemented):** `CandidatePackage`, `CandidateRecord`, `CandidatePackageReference` (`as_reference()`)

**VALIDATORS (implemented):** post-bind assertion; package fail-closed if any candidate outside mission; `candidate_count == len(candidates)`

**SKILLS / NODES / LANGGRAPH:** not in Increments 1–2

**TESTS (this program slice):**<br>
`tests/test_monthly_plan_constructor_mission_scope.py` — 20 PASS<br>
`tests/test_monthly_plan_constructor_candidate_package.py` — 20 PASS

**SPECS:** `docs/agentic_architecture/*` including `AGENT_RUNTIME_V0_1_CONSTRUCTOR_MISSION.md`

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Read-time trusted scope adapter (Increment 3)
- LaborNormResolver as registered capability; economics tool still not on `MPCA_ALLOWED_TOOLS`
- Exception engine (BLOCKING / NON_BLOCKING / WARNING)
- Pure Python lifecycle (`WAITING_FOR_HUMAN`, `REFRESH_REALITY`, `FRESHNESS_GATE`)
- LangGraph not installed / not implemented
- Durable checkpoint / persistent interrupt / resume
- `ConstructorHandoff` persistence
- Agent Control Room as runtime surface
- Admission / Constraint / Resource / Economic / Management Decision agents
- Production writes to `monthly_plan_lines_v2`
- Integration of Increments 1–2 into `runtime.py` or Page10B

Constructor is **not** yet an autonomous digital worker runtime.

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != DASHBOARD: **PASS** (Increments 1–2 are Streamlit-free)<br>
STRUCTURED BUSINESS ARTIFACT: **PASS** (`CandidatePackage`)<br>
STATEFUL DESIGN: **FUTURE** (immutable package exists; run lifecycle not implemented)<br>
STRUCTURED HANDOFF: **FUTURE** (package is the intended payload; `ConstructorHandoff` not built)<br>
DURABLE HITL: **FUTURE** (law in spec; `HITL COMPLETE` remains NO)<br>
DETERMINISTIC FIRST: **PASS**<br>
REPLACEABLE LLM: **PASS** (no LLM in Increments 1–2; spec keeps adapter replaceable)<br>
EOS-SEC: **PASS** for this slice (no model-as-boundary; no service bypass in new modules). Tool-adapter wiring = Increment 3.<br>
NO AGENT ZOO: **PASS** (LaborNormResolver remains a shared capability in spec; not an agent)<br>
NO HIDDEN AGENT CHAT: **PASS**<br>
FRESH REALITY LAW: **FUTURE** (specified; no lifecycle node yet)<br>
OBSERVABILITY READY: **FUTURE**

ARCHITECTURE DRIFT: **NO**

Residual (not counted as drift of this increment): MPCA-003 dirty Page10B table experiment remains in the worktree and is **not** the target UX. It was not modified, staged, or promoted.

------------------------------------------------------------
FILES
------------------------------------------------------------

CREATED (Increment 2, this checkpoint commit):

- `agents/monthly_plan_constructor/candidate_package.py`
- `tests/test_monthly_plan_constructor_candidate_package.py`

MODIFIED:
- none for Increment 2

Already on `main` from earlier steps of the same program (not rewritten here):

- `docs/agentic_architecture/AGENT_RUNTIME_V0_1_CONSTRUCTOR_MISSION.md`
- `agents/monthly_plan_constructor/mission_scope.py`
- `tests/test_monthly_plan_constructor_mission_scope.py`

------------------------------------------------------------
TESTS
------------------------------------------------------------

NEW TESTS (Increment 2): 20 passed / 0 failed<br>
INCREMENT 1 REGRESSION: 20 passed / 0 failed

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

COMMIT: `862279b07234d3172d39b270ed49eca7535095ab`

MESSAGE: `feat(agents): add constructor candidate package artifact`

PUSH: YES

LOCAL HEAD: `862279b07234d3172d39b270ed49eca7535095ab`

REMOTE HEAD: `862279b07234d3172d39b270ed49eca7535095ab`

LOCAL == REMOTE: YES

Recovery point for this stage: **`862279b`**.<br>
Architecture parent: `0e16e5f`. Runtime spec: `d8eeff3`. Increment 1: `775993f`.

Worktree remains dirty with preserved MPCA-002/003 files (not part of this checkpoint).

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе мы дали агенту формальный бизнес-артефакт его работы — Candidate Package — внутри уже доказанного mission scope.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 3 — Secure Read Tool Adapters.

Должен дать агенту право читать операционную реальность **только** через trusted executor + tool allowlist + mission scope (no service bypass), ещё без LangGraph, SQL schema и production writes.

---

============================================================
CHECKPOINT — 2026-08-24 — CONSTRUCTOR AGENT — INCREMENT 3
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[3] Secure Read Tool Adapters

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Isolated `read_constructor_reality` adapter (`af2e9af`).
- `AgentExecutionContext` participates in authorization; expired / missing context fail closed.
- Mission project must equal authorized project (`SECURITY_DENIED` otherwise).
- Read-time mission scope is passed into the trusted-read port (LAYER 1).
- Post-read assertion reuses Increment 1 (LAYER 2). Extra-scope rows fail closed.
- Double scope defence: no silent widen to whole project.
- Only allowlisted tool `load_constructor_scope` via `validate_context_for_tool`.
- No service bypass: adapter does not import dirty `read_service` / `tools.py` / economics.
- Bounded `ConstructorRealityRead` with provenance (`read_id`, `read_at`, tool, authorization).
- Zero-row result is valid. Public contract is not a DataFrame. Read result ≠ CandidatePackage.
- Regression: scoped mission FACILITY_TARGET + Вентиляция → 17 rows, not 447.
- 22 new tests PASS; Increment 1 (20) and Increment 2 (20) regressions PASS.
- Query-side SQL filter in dirty `monthly_plan_constructor_read_service.py` was **not** added. `queue_scope` without capability fail closed.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Теперь Constructor Agent получил **безопасные глаза**: он может получать необходимую операционную реальность через разрешённый trusted read boundary и **только** в пределах своей Mission Scope. Он не ходит в базу напрямую и не вызывает существующие services в обход allowlist.

Это ещё не полный runtime. Это доказанный secure-read contract.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**
[2] Candidate Package Artifact — **DONE**
[3] Secure Read Tool Adapters — **DONE** (this checkpoint)
[4] Labor Norm Resolver integration — **NEXT**
[5] Exception Engine — **NOT STARTED**
[6] Pure Python Lifecycle — **NOT STARTED**
[7] LangGraph Runtime — **NOT STARTED**
[8] Durable HITL / Resume — **NOT STARTED**
[9] Structured Handoff — **NOT STARTED**
[10] Agent Control Room Integration — **NOT STARTED**

Progress: **3 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–3 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

| Capability | Status |
|------------|--------|
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| Secure read adapter | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`af2e9af`) |
| EOS-SEC issuer + trusted read executor | EXISTS (MPCA-001). Increment 3 calls `validate_context_for_tool` / optional executor wrapper. |
| LaborNormResolver | NEXT (Increment 4). Economics tool not on `MPCA_ALLOWED_TOOLS`. |
| Exception / lifecycle / LangGraph / HITL / handoff / Control Room | NOT IMPLEMENTED |
| MPCA-001 predecessor runtime | EXISTS, not wired to Increments 1–3 |
| MPCA-002/003 dirty worktree | PRESERVED experiment, not this runtime |

**TOOLS (implemented increment):** `read_constructor_reality` → allowlisted `load_constructor_scope`

**READ ARTIFACT:** `ConstructorRealityRead` / `ConstructorRealityRow` / `ConstructorReadProvenance`

**TESTS:**<br>
`tests/test_monthly_plan_constructor_secure_read_tools.py` — 22 PASS<br>
Increment 1 — 20 PASS<br>
Increment 2 — 20 PASS

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- LaborNormResolver as registered capability (Increment 4)
- Exception engine
- Pure Python lifecycle / freshness gate
- LangGraph
- Durable checkpoint / HITL
- Structured ConstructorHandoff
- Agent Control Room
- Admission and later professional agents
- Query-side SQL filters in the existing (dirty) read service
- Integration of Increments 1–3 into `runtime.py` or Page10B
- Production writes

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != DASHBOARD: **PASS**<br>
STRUCTURED BUSINESS ARTIFACT: **PASS** (package still Increment 2; read result is a separate artifact)<br>
STATEFUL DESIGN: **FUTURE**<br>
STRUCTURED HANDOFF: **FUTURE**<br>
DURABLE HITL: **FUTURE**<br>
DETERMINISTIC FIRST: **PASS**<br>
REPLACEABLE LLM: **PASS**<br>
EOS-SEC: **PASS** (context, allowlist, no service bypass, fail closed)<br>
NO AGENT ZOO: **PASS**<br>
NO HIDDEN AGENT CHAT: **PASS**<br>
FRESH REALITY LAW: **FUTURE**<br>
OBSERVABILITY READY: **FUTURE**

ARCHITECTURE DRIFT: **NO**

------------------------------------------------------------
FILES
------------------------------------------------------------

CREATED:

- `agents/monthly_plan_constructor/secure_read_tools.py`
- `tests/test_monthly_plan_constructor_secure_read_tools.py`

MODIFIED:
- none for Increment 3 product/docs in that commit

------------------------------------------------------------
TESTS
------------------------------------------------------------

NEW TESTS (Increment 3): 22 passed / 0 failed<br>
INCREMENT 1 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 2 REGRESSION: 20 passed / 0 failed

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

COMMIT: `af2e9afc169093fa2cead1953e8396d011b5417c`

MESSAGE: `feat(agents): add constructor secure read adapters`

PUSH: YES

LOCAL HEAD: `af2e9afc169093fa2cead1953e8396d011b5417c`

REMOTE HEAD: `af2e9afc169093fa2cead1953e8396d011b5417c`

LOCAL == REMOTE: YES

Recovery point for this stage: **`af2e9af`**.

Worktree remains dirty with preserved MPCA-002/003 files (not part of this checkpoint).

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе мы дали агенту безопасные глаза: trusted read только внутри Mission Scope, без обхода allowlist.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 4 — Labor Norm Resolver integration.

Должен дать Constructor возможность прикреплять labor-norm **metadata** (VALIDATED / PROVISIONAL / UNRESOLVED) без выдуманных норм, без блокировки physical candidate отсутствием P50, и без вызова незарегистрированного economics tool.

---

============================================================
CHECKPOINT — 2026-08-24 — CONSTRUCTOR AGENT — INCREMENT 4 — LABOR NORM RESOLVER
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[4] Labor Norm Resolver integration

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Isolated capability `resolve_labor_norms` (`f0062e7`).
- Typed evidence contract `LaborNormEvidence` (not a DataFrame, not a free-form dict as public API).
- Structured artifact `LaborNormResolution` / `LaborNormResolutionSet` linked to `package_id` and `candidate_id`.
- Immutable enrichment of `CandidateRecord` via `dataclasses.replace`. Original `CandidatePackage` unchanged. Schema of Increment 2 **not** modified.
- One resolution per input candidate. Count invariant: input candidates = output resolutions.
- Status model: `VALIDATED` / `PROVISIONAL` / `UNRESOLVED`.
- Deterministic source hierarchy from `LABOR_NORM_RESOLUTION.md`: PROJECT_HISTORY → COMPANY_HISTORY → OFFICIAL_NORMATIVE → TECHNOLOGICAL_STANDARD/VENDOR → INDUSTRY_BENCHMARK → EXPERT_APPROVED → UNRESOLVED.
- Invalid higher-priority evidence falls through. Conflicting same-rank evidence fails closed (`AMBIGUOUS_LABOR_NORM_EVIDENCE`). Identical duplicates are deterministically deduplicated.
- Numeric fail-closed: None / NaN / inf / 0 / negative rejected. Canonical unit: labor hours per physical unit.
- Unit mismatch rejected. No implicit engineering conversion.
- Provenance/source reference mandatory for resolved evidence.
- Historical quality: paid/nonproductive hours and history without validated executed quantity are inadmissible.
- Official normative remains `NORMATIVE_BENCHMARK`; not relabeled as observed crew productivity.
- No LLM. No SQL. No Supabase write. No Streamlit. No economics-tool call.
- Lessons_2 methodology gate: **PASS** (`2c4445840cf68ff64cffecbe5a9a9dd21808be04`).

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Constructor Agent получил детерминированную способность разрешать трудовую норму для каждого физического кандидата: понимать источник нормы, её статус доверия, единицу измерения, provenance и причину выбора.

Если безопасно определить норму нельзя, кандидат не исчезает: он остаётся физическим кандидатом со статусом `UNRESOLVED`.

`LaborNormResolver` — **CAPABILITY / SERVICE** внутри Constructor Agent, **не** отдельный агент.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver integration — **DONE** (this checkpoint)<br>
[5] Exception Engine — **NEXT**<br>
[6] Pure Python Lifecycle — **NOT STARTED**<br>
[7] LangGraph Runtime — **NOT STARTED**<br>
[8] Durable HITL / Resume — **NOT STARTED**<br>
[9] Structured Handoff — **NOT STARTED**<br>
[10] Agent Control Room Integration — **NOT STARTED**

Progress: **4 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–4 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

| Capability | Status |
|------------|--------|
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| Secure read adapter | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`af2e9af`) |
| LaborNormResolver | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`f0062e7`) |
| Exception / lifecycle / LangGraph / HITL / handoff / Control Room | NOT IMPLEMENTED |
| MPCA-001 predecessor runtime | EXISTS, not wired to Increments 1–4 |
| MPCA-002/003 dirty worktree | PRESERVED experiment, not this runtime |

**CAPABILITY (this increment):** `resolve_labor_norms` — shared service, not an agent.

**RESOLUTION ARTIFACT:** `LaborNormResolution` / `LaborNormResolutionSet`

**TESTS:**<br>
`tests/test_monthly_plan_constructor_labor_norm_resolver.py` — 26 PASS<br>
Increment 1 — 20 PASS<br>
Increment 2 — 20 PASS<br>
Increment 3 — 22 PASS<br>
py_compile — PASS

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Exception engine (Increment 5)
- Pure Python lifecycle / freshness gate
- LangGraph
- Durable checkpoint / HITL
- Structured ConstructorHandoff
- Agent Control Room
- Admission and later professional agents
- GESN/FSNB live connectors and P50/P80 analytics engine
- Integration of Increments 1–4 into `runtime.py` or Page10B
- Production writes

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != CHATBOT: **PASS**<br>
AGENT != DATAFRAME: **PASS**<br>
ONE PROFESSIONAL ROLE = ONE AGENT: **PASS**<br>
LaborNormResolver = capability, not agent: **PASS**<br>
DETERMINISTIC-FIRST: **PASS**<br>
LLM NOT REQUIRED: **PASS**<br>
STRUCTURED OUTPUT: **PASS**<br>
PROVENANCE: **PASS**<br>
FAIL-CLOSED AMBIGUITY: **PASS**<br>
CANDIDATE PRESERVATION: **PASS** (physical candidate ≠ labor norm availability)<br>
EOS-SEC: **PASS** (tier 0 deterministic/read-only domain; no writes, no secrets, MODEL IS NOT A SECURITY BOUNDARY)<br>
CANDIDATE_PACKAGE SCHEMA CHANGED: **NO**<br>
NO AGENT ZOO: **PASS**

ARCHITECTURE DRIFT: **NO**

Verified business laws: missing norm does not delete physical work; VALIDATED outranks PROVISIONAL at the same source rank; unit mismatch rejected; no implicit unit conversion; official normative is not observed productivity; historical source keeps historical semantics; paid/nonproductive hours are not productive norm data; history without validated executed quantity is inadmissible; price absence does not affect physical candidacy.

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

SECURITY TIER: 0 — deterministic/read-only domain capability.

No writes. No SQL. No Supabase mutation. No arbitrary HTTP. No shell tool. No model-generated authoritative norm. No secret handling.

------------------------------------------------------------
FILES
------------------------------------------------------------

CREATED:

- `agents/monthly_plan_constructor/labor_norm_resolver.py`
- `tests/test_monthly_plan_constructor_labor_norm_resolver.py`

MODIFIED:
- none for Increment 4 product/docs in that commit

------------------------------------------------------------
TESTS
------------------------------------------------------------

NEW TESTS (Increment 4): 26 passed / 0 failed<br>
INCREMENT 1 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 2 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 3 REGRESSION: 22 passed / 0 failed<br>
PY_COMPILE: PASS

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

COMMIT: `f0062e7d38cdae40342d04e2453069aec931489c`

MESSAGE: `feat(agents): add constructor labor norm resolver`

PUSH: YES

LOCAL HEAD: `f0062e7d38cdae40342d04e2453069aec931489c`

REMOTE HEAD: `f0062e7d38cdae40342d04e2453069aec931489c`

LOCAL == REMOTE: YES

Recovery point for this stage: **`f0062e7`**.

LESSONS_2 GATE: PASS<br>
LESSONS_2 HEAD: `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

Worktree remains dirty with preserved MPCA-002/003 files (not part of this checkpoint).

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor получил детерминированный LaborNormResolver: норма с provenance и статусом доверия, без удаления физического кандидата при UNRESOLVED.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 5 — Exception Engine.

Превратит unresolved/ambiguous условия в формальные machine-readable exceptions и решит, какие случаи могут продолжаться автоматически, а какие требуют human/professional attention. Increment 5 **не** реализован.

---

============================================================
CHECKPOINT — 2026-08-25 — CONSTRUCTOR AGENT — INCREMENT 5 — EXCEPTION ENGINE
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[5] Exception Engine

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Isolated capability `Exception Engine` (`38cd42f`).
- Public immutable artifacts: `ConstructorException`, `ConstructorExceptionSet`.
- Deterministic hard-failure mapper: `exception_from_failure` (machine-readable failure codes only; does not execute Increment 1–4 capabilities).
- Labor adapter: `exceptions_from_labor_resolutions` (consumes `LaborNormResolutionSet`; does not recompute norms).
- Set builder with semantic dedup + `PackageExceptionSummary` reuse (schema of Increment 2 **not** mutated).
- Declarative helpers for future lifecycle: `codes()`, `blocking()`, `handoff_allowed()`.
- Exception Engine is a **CAPABILITY / SERVICE** inside Constructor Agent. It is **not** a separate agent, not LLM, not LangGraph, not a workflow/retry engine, not a generic logging framework, not a Python traceback wrapper, not Streamlit UI.
- Increments 1–4 product files unchanged. Engine may import their public types/constants only.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

До Increment 5 разные способности Constructor сталкивались с проблемами в разных формах: hard fail-closed codes, Secure Read failures, soft `UNRESOLVED` labor outcomes.

После Increment 5 у Constructor Agent есть **единый structured machine-readable professional language** исключений:

- что произошло (`exception_code`);
- что затронуто (`package_id` / `candidate_id` / `resolution_id` + bounded details);
- блокируется ли нормальный путь (`severity`);
- разрешено ли автоматическое продолжение (`route` / derived continuation flags);
- какой future resolution route применяется (`FAIL_RUN` / `WAIT_HUMAN` / `CONTINUE`).

Это **вход для решений Increment 6 lifecycle**. Exception Engine **не** выполняет lifecycle transitions сам.

------------------------------------------------------------
ACTIVE TAXONOMY (v0.1)
------------------------------------------------------------

Canonical active codes only:

| Code | Severity | Route |
|------|----------|-------|
| `DATA_CONTRACT_BLOCKER` | BLOCKING | FAIL_RUN |
| `AMBIGUOUS_SCOPE` | BLOCKING | WAIT_HUMAN |
| `SECURITY_DENIED` | BLOCKING | FAIL_RUN |
| `READ_FAILED` | BLOCKING | FAIL_RUN |
| `LABOR_NORM_UNRESOLVED` | NON_BLOCKING | CONTINUE |

Security aliases normalize to `SECURITY_DENIED` with original lower-level code preserved in structured details:

- `TOOL_NOT_ALLOWED`
- `CONTEXT_EXPIRED`
- `CONTEXT_MISSING`

Speculative lifecycle codes (`STALE_REALITY`, `HANDOFF_NOT_READY`, …) are **not** active taxonomy in Increment 5.

`EXCEPTION_ENGINE_CONTRACT_BLOCKER` is an **engine programming/contract** fail-closed error — not a professional Constructor taxonomy item.

------------------------------------------------------------
CRITICAL BUSINESS LAW
------------------------------------------------------------

**PHYSICAL CANDIDATE ≠ LABOR NORM AVAILABILITY**

Therefore `LABOR_NORM_UNRESOLVED` does **not**:

- delete the physical candidate;
- zero physical quantity;
- manufacture a labor norm;
- block candidate/package merely because labor is unresolved.

Physical candidate survives. Labor-only NON_BLOCKING exceptions do **not** make `handoff_allowed()` false.

------------------------------------------------------------
SECURITY LAW
------------------------------------------------------------

Security failures cannot downgrade.

Security denial always means: **BLOCKING + FAIL_RUN**.

No:

- WARNING downgrade;
- NON_BLOCKING downgrade;
- CONTINUE;
- human override inside Exception Engine.

Unknown / unapproved failure codes fail closed via Exception Engine contract protection.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE** (this checkpoint)<br>
[6] Pure Python Lifecycle — **NEXT**<br>
[7] LangGraph Runtime — **NOT STARTED**<br>
[8] Durable HITL / Resume — **NOT STARTED**<br>
[9] Structured Handoff — **NOT STARTED**<br>
[10] Agent Control Room Integration — **NOT STARTED**

Progress: **5 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–5 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

| Capability | Status |
|------------|--------|
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| Secure read adapter | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`af2e9af`) |
| LaborNormResolver | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`f0062e7`) |
| Exception Engine | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`38cd42f`) |
| Lifecycle / LangGraph / HITL / handoff / Control Room | NOT IMPLEMENTED |
| MPCA-001 predecessor runtime | EXISTS, not wired to Increments 1–5 |
| MPCA-002/003 | NOT REQUIRED on this computer; not part of Constructor Runtime |

**CAPABILITY (this increment):** Exception Engine — shared service, not an agent.

**EXCEPTION ARTIFACTS:** `ConstructorException` / `ConstructorExceptionSet`

**PUBLIC MAPPERS:** `exception_from_failure`, `exceptions_from_labor_resolutions`, `build_exception_set`

------------------------------------------------------------
INCREMENT BOUNDARY
------------------------------------------------------------

Increment 5 does **NOT**:

- catch existing Increment 1–4 capability failures automatically;
- run lifecycle / state transitions;
- pause / resume;
- perform HITL;
- retry reads;
- persist exceptions to Supabase;
- execute handoff;
- implement freshness detection;
- start LangGraph.

Existing Increment 1–4 fail-closed behavior remains intact.

`AMBIGUOUS_SCOPE → WAIT_HUMAN` is **future resolution semantics** only; it does not weaken Mission Scope / Secure Read fail-closed throws.

Secure Read economics/tool string warnings are **not** converted into `LABOR_NORM_UNRESOLVED`.

Future Increment 6 will consume Exception Engine outputs and decide deterministic lifecycle transitions.

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != CHATBOT: **PASS**<br>
AGENT != DATAFRAME: **PASS**<br>
ONE PROFESSIONAL ROLE = ONE AGENT: **PASS**<br>
Exception Engine = capability, not agent: **PASS**<br>
DETERMINISTIC-FIRST: **PASS**<br>
LLM NOT REQUIRED: **PASS**<br>
LANGGRAPH NOT USED: **PASS**<br>
STREAMLIT NOT USED: **PASS**<br>
SUPABASE WRITES: **NO**<br>
NO DATAFRAME PUBLIC CONTRACT: **PASS**<br>
NO MPCA-001/002/003 DEPENDENCY: **PASS**<br>
INCREMENT 1–4 FILES UNCHANGED: **YES**<br>
CANDIDATE_PACKAGE SCHEMA CHANGED: **NO**<br>
PackageExceptionSummary reused without schema mutation: **YES**<br>
PHYSICAL CANDIDATE PRESERVATION: **PASS**<br>
SECURITY NON-DOWNGRADE: **PASS**<br>
UNKNOWN CODE FAIL-CLOSED: **PASS**<br>
INCREMENT 6 BOUNDARY PRESERVED: **PASS**<br>
EOS-SEC: **PASS**<br>
SEMANTIC ARCHITECTURE REVIEW: **PASS**<br>
CODE QUALITY REVIEW: **PASS**<br>
NO AGENT ZOO: **PASS**

ARCHITECTURE DRIFT: **NO**

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

MODEL IS NOT A SECURITY BOUNDARY.<br>
DATA != INSTRUCTION.<br>
Fail closed. Mandatory machine-readable provenance.<br>
Security cannot downgrade to WARNING / NON_BLOCKING / CONTINUE / WAIT_HUMAN.<br>
No arbitrary SQL. No shell/exec. No Supabase writes. No secrets in exception reason/details by design of callers.

------------------------------------------------------------
FILES
------------------------------------------------------------

CREATED:

- `agents/monthly_plan_constructor/exception_engine.py`
- `tests/test_monthly_plan_constructor_exception_engine.py`

MODIFIED (product Increment 5 commit):
- none — exactly those two files

------------------------------------------------------------
TESTS
------------------------------------------------------------

NEW TESTS (Increment 5): 31 passed / 0 failed<br>
INCREMENT 1 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 2 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 3 REGRESSION: 22 passed / 0 failed<br>
INCREMENT 4 REGRESSION: 26 passed / 0 failed<br>
PY_COMPILE: PASS<br>
GIT DIFF CHECK: PASS<br>
SEMANTIC ARCHITECTURE: PASS<br>
CODE QUALITY: PASS<br>
EOS-SEC: PASS

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

PRODUCT COMMIT: `38cd42ff7fa256500a602614bf22e854ab763eff`

MESSAGE: `feat(agents): add constructor exception engine`

PUSH: YES

LOCAL HEAD: `38cd42ff7fa256500a602614bf22e854ab763eff`

REMOTE HEAD: `38cd42ff7fa256500a602614bf22e854ab763eff`

LOCAL == REMOTE: YES

FILE COUNT IN PRODUCT COMMIT: 2

Files:

- `agents/monthly_plan_constructor/exception_engine.py`
- `tests/test_monthly_plan_constructor_exception_engine.py`

Recovery point for this stage: **`38cd42f`**.

LESSONS_2 GATE: PASS (READ-ONLY; unchanged)<br>
LESSONS_2 PATH: `C:\Users\Андрей\lesson_2`<br>
LESSONS_2 HEAD: `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

Worktree after product push: CLEAN.

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Pure Python Lifecycle (Increment 6) — **NEXT / NOT YET BUILT**
- LangGraph Runtime (Increment 7)
- Durable HITL / Resume (Increment 8)
- Structured Handoff (Increment 9)
- Agent Control Room Integration (Increment 10)
- Wiring Increments 1–5 into `runtime.py` / Page10B
- Admission and later professional agents
- Production writes

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor получил детерминированный Exception Engine: единый machine-readable язык исключений (severity + route + refs), без lifecycle и без удаления физического кандидата при UNRESOLVED labor.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 6 — Pure Python Lifecycle.

Свяжет уже построенные способности Constructor в детерминированный профессиональный lifecycle и по structured outputs / Exception Engine semantics решит: продолжать нормально, fail closed, ждать human resolution, позже требовать refreshed reality, или стать eligible for handoff.

Increment 6 **не** реализован в этом checkpoint.

---

============================================================
CHECKPOINT — 2026-08-26 — CONSTRUCTOR AGENT — INCREMENT 6 — PURE PYTHON LIFECYCLE
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[6] Pure Python Lifecycle

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Isolated Pure Python Lifecycle (`c35957f`).
- Public immutable artifacts: `ConstructorLifecycleState`, `LifecycleTransition`.
- Public entry point: `run_constructor_lifecycle(...)` — one Constructor mission run to a terminal status.
- Progressive optional artifacts: CREATED may have `scope=None`; later statuses enforce required artifacts via invariants.
- Deterministic transition law + append-only transition trace (not an observability platform).
- Injected `CandidateAssembler` / `CandidateAssemblyResult` port — lifecycle does **not** invent physical remainder / classification.
- Reuses Increments 1–5 public capabilities; does not duplicate their professional logic.
- Increments 1–5 product files unchanged.

Before Increment 6 Constructor was a set of separate capabilities. Increment 6 connects them into one controlled mission runtime:

MISSION
→ TRUSTED REALITY
→ CANDIDATE ASSEMBLY PORT
→ CANDIDATE PACKAGE
→ LABOR RESOLUTION
→ EXCEPTION EVALUATION
→ READY / WAIT / FAIL

------------------------------------------------------------
WHAT THIS GIVES THE DIGITAL EMPLOYEE
------------------------------------------------------------

Constructor Agent больше не только набор отдельных модулей.

Он умеет исполнить одну профессиональную mission как controlled lifecycle:

- где сейчас находится run;
- какие бизнес-артефакты уже созданы;
- какая capability идёт дальше;
- когда нормальная обработка может продолжаться;
- когда execution must fail closed;
- когда требуется human resolution (логически);
- когда текущая работа Constructor завершена и run eligible for future handoff.

Это **первый реальный runtime** цифрового сотрудника Constructor.

Важно: Increment 6 — still an **in-memory deterministic Python** runtime. Это ещё не final production orchestration infrastructure (LangGraph / durable HITL / handoff persistence).

------------------------------------------------------------
LIFECYCLE GRAIN
------------------------------------------------------------

One lifecycle execution = **one Constructor mission run**.

Runtime identity: `run_id`<br>
Professional boundary: `ConstructorMissionScope` (project + month + optional dimensions)

Not: BOQ row · individual candidate · Streamlit session · whole project without mission scope.

------------------------------------------------------------
ACTIVE LIFECYCLE STATES
------------------------------------------------------------

Active statuses:

`CREATED` → `MISSION_BOUND` → `REALITY_LOADED` → `PACKAGE_BUILT` → `LABOR_RESOLVED`

Terminal:

`READY_FOR_HANDOFF` · `WAITING_FOR_HUMAN` · `FAILED`

Normal path:

CREATED
→ MISSION_BOUND
→ REALITY_LOADED
→ PACKAGE_BUILT
→ LABOR_RESOLVED
→ READY_FOR_HANDOFF

------------------------------------------------------------
READY_FOR_HANDOFF LAW
------------------------------------------------------------

In Increment 6, `READY_FOR_HANDOFF` means:

Constructor completed its deterministic professional work for this run and is **eligible for future structured handoff**.

It does **NOT** mean:

- handoff artifact already exists;
- Admission Agent called;
- Supabase write performed;
- freshness gate executed;
- the whole Monthly Planning process is complete.

Structured Handoff = Increment 9.

Predicate is fact-based (`is_ready_for_handoff`), not status-string alone: scope + reality + package + labor resolutions + exceptions; resolution cardinality matches candidates; no BLOCKING; `handoff_allowed()`.

------------------------------------------------------------
WAITING_FOR_HUMAN LAW
------------------------------------------------------------

`AMBIGUOUS_SCOPE` → BLOCKING + WAIT_HUMAN → lifecycle `WAITING_FOR_HUMAN`.

Increment 6 implements the **logical** terminal only.

It does **NOT** yet implement: durable pause · persisted checkpoint · human decision contract · resume · fresh reality reload · stale-decision prevention.

Those belong primarily to Increment 8.

------------------------------------------------------------
FAIL-CLOSED LAW
------------------------------------------------------------

Known professional failures map deterministically to terminal behavior:

| Code | Terminal |
|------|----------|
| `DATA_CONTRACT_BLOCKER` | FAILED |
| `SECURITY_DENIED` (+ aliases) | FAILED |
| `READ_FAILED` | FAILED |
| `AMBIGUOUS_SCOPE` | WAITING_FOR_HUMAN |

Security cannot downgrade into CONTINUE / WARNING / WAIT_HUMAN override / READY_FOR_HANDOFF.

Typed catches only (`MissionScopeError`, `CandidatePackageError`, `SecureReadError`, `LaborNormResolverError`, `ExceptionEngineError`). Broad `except Exception` is **not** used as lifecycle business control flow.

`ExceptionEngineError` → FAILED safely; no recursive remapping; no fabricated successful ExceptionSet.

Partial valid artifacts are preserved on late failures.

------------------------------------------------------------
PHYSICAL CANDIDATE / LABOR LAW
------------------------------------------------------------

**PHYSICAL CANDIDATE ≠ LABOR NORM AVAILABILITY**

`LABOR_NORM_UNRESOLVED` remains NON_BLOCKING + CONTINUE and does **not** by itself prevent `READY_FOR_HANDOFF`.

Even an all-UNRESOLVED package may finish the Constructor lifecycle if no other blocking exception exists.

------------------------------------------------------------
ZERO-CANDIDATE LAW
------------------------------------------------------------

Successful trusted read + valid empty candidate assembly is a valid professional result.

Zero candidates does **not** automatically mean FAILED or WAITING_FOR_HUMAN.

An empty valid package may reach `READY_FOR_HANDOFF` when contracts are satisfied and there are no blocking exceptions.

------------------------------------------------------------
CANDIDATE ASSEMBLY BOUNDARY
------------------------------------------------------------

Increment 6 does **NOT** implement physical remainder / candidate classification business logic.

Lifecycle uses injected `CandidateAssembler` → `CandidateAssemblyResult`.

This prevents lifecycle from absorbing BOQ remainder math, classification, feasible/commitment quantities, or old MPCA-001 workbench/domain logic.

Lifecycle coordinates capabilities. It does not become a second business-domain engine.

------------------------------------------------------------
STATE / TRACE
------------------------------------------------------------

`ConstructorLifecycleState` — immutable/frozen; professional artifacts appear progressively; CREATED does not fabricate scope/package/labor.

`LifecycleTransition` — minimal append-only deterministic stage trace.

Not yet: observability platform · audit database · LangGraph checkpoint system.

Authorization safety: stores `authorization_id` only from `AgentExecutionContext`; never full context/secrets. Secure Read remains the authorization authority for tools.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE** (this checkpoint)<br>
[7] LangGraph Runtime — **NEXT**<br>
[8] Durable HITL / Resume — **NOT STARTED**<br>
[9] Structured Handoff — **NOT STARTED**<br>
[10] Agent Control Room Integration — **NOT STARTED**

Progress: **6 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–6 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

| Capability | Status |
|------------|--------|
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| Secure read adapter | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`af2e9af`) |
| LaborNormResolver | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`f0062e7`) |
| Exception Engine | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`38cd42f`) |
| Pure Python Lifecycle | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`c35957f`) |
| LangGraph / durable HITL / handoff / Control Room | NOT IMPLEMENTED |
| MPCA-001 predecessor runtime | EXISTS, not wired as Increment runtime |
| MPCA-002/003 | NOT REQUIRED on this computer; not Constructor Runtime |

**CAPABILITY (this increment):** Pure Python Lifecycle — internal coordination, not an agent.

**STATE ARTIFACTS:** `ConstructorLifecycleState` / `LifecycleTransition`

**PUBLIC ENTRY:** `run_constructor_lifecycle`

------------------------------------------------------------
INCREMENT BOUNDARY
------------------------------------------------------------

Increment 6 does **NOT** yet provide:

- LangGraph Runtime;
- durable checkpoint persistence;
- durable HITL / resume;
- fresh-reality loop;
- structured Constructor → Admission handoff;
- Supabase lifecycle persistence;
- Agent Control Room.

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != CHATBOT: **PASS**<br>
ONE PROFESSIONAL ROLE = ONE AGENT: **PASS**<br>
Lifecycle = capability coordination, not Lifecycle Agent: **PASS**<br>
DETERMINISTIC-FIRST: **PASS**<br>
LLM NOT REQUIRED: **PASS**<br>
LANGGRAPH NOT USED: **PASS**<br>
STREAMLIT NOT USED: **PASS**<br>
SUPABASE WRITES: **NO**<br>
NO MPCA-001/002/003 DEPENDENCY: **PASS**<br>
NO BROAD `except Exception` BUSINESS ROUTING: **PASS**<br>
INCREMENT 1–5 FILES UNCHANGED: **YES**<br>
CAPABILITY REUSE (no duplicated professional calc): **PASS**<br>
CANDIDATE ASSEMBLY BOUNDARY: **PASS**<br>
PHYSICAL CANDIDATE PRESERVATION: **PASS**<br>
ZERO-CANDIDATE VALID: **PASS**<br>
SECURITY NON-DOWNGRADE: **PASS**<br>
PARTIAL ARTIFACT PRESERVATION: **PASS**<br>
INCREMENT 8 HITL BOUNDARY PRESERVED: **YES**<br>
INCREMENT 9 HANDOFF BOUNDARY PRESERVED: **YES**<br>
READY FOR LANGGRAPH WRAPPING LATER: **YES**<br>
EOS-SEC: **PASS**<br>
SEMANTIC ARCHITECTURE REVIEW: **PASS**<br>
CODE QUALITY REVIEW: **PASS**

ARCHITECTURE DRIFT: **NO**

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

MODEL IS NOT A SECURITY BOUNDARY.<br>
DATA != INSTRUCTION.<br>
Fail closed. Security denial → FAILED only.<br>
No arbitrary SQL / shell / Supabase writes / LLM lifecycle decisions.<br>
Tool allowlist + context remain enforced by Secure Read.

------------------------------------------------------------
FILES
------------------------------------------------------------

CREATED:

- `agents/monthly_plan_constructor/lifecycle.py`
- `tests/test_monthly_plan_constructor_lifecycle.py`

MODIFIED (product Increment 6 commit):
- none — exactly those two files

------------------------------------------------------------
TESTS
------------------------------------------------------------

NEW TESTS (Increment 6): 34 passed / 0 failed<br>
INCREMENT 1 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 2 REGRESSION: 20 passed / 0 failed<br>
INCREMENT 3 REGRESSION: 22 passed / 0 failed<br>
INCREMENT 4 REGRESSION: 26 passed / 0 failed<br>
INCREMENT 5 REGRESSION: 31 passed / 0 failed<br>
PY_COMPILE: PASS<br>
GIT DIFF CHECK: PASS<br>
SEMANTIC ARCHITECTURE: PASS<br>
CODE QUALITY: PASS<br>
EOS-SEC: PASS

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

PRODUCT COMMIT: `c35957fd3caeeb4c5c82909a35972248dc8707ea`

MESSAGE: `feat(agents): add constructor pure python lifecycle`

PUSH: YES

LOCAL HEAD: `c35957fd3caeeb4c5c82909a35972248dc8707ea`

REMOTE HEAD: `c35957fd3caeeb4c5c82909a35972248dc8707ea`

LOCAL == REMOTE: YES

FILE COUNT IN PRODUCT COMMIT: 2

Files:

- `agents/monthly_plan_constructor/lifecycle.py`
- `tests/test_monthly_plan_constructor_lifecycle.py`

Recovery point for this stage: **`c35957f`**.

LESSONS_2 GATE: PASS (READ-ONLY; unchanged)<br>
LESSONS_2 PATH: `C:\Users\Андрей\lesson_2`<br>
LESSONS_2 HEAD: `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

Worktree after product push: CLEAN.

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- LangGraph Runtime (Increment 7) — **NEXT / NOT YET BUILT**
- Durable HITL / Resume (Increment 8)
- Structured Handoff (Increment 9)
- Agent Control Room Integration (Increment 10)
- Production candidate classification capability (outside injected assembly port)
- Wiring into Page10B / production writes
- Admission and later professional agents

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor получил первый complete deterministic Pure Python Lifecycle: одна mission run с controlled stages READY / WAIT / FAIL, без LangGraph и без поглощения remainder/classification logic.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 7 — LangGraph Runtime.

Обернёт уже доказанный Pure Python Lifecycle LangGraph-инфраструктурой (graph execution / routing).

Критические business rules, exception policies и readiness laws остаются owned by Pure Python lifecycle и существующими capabilities.

LangGraph **не** должен стать заменой профессиональной логики Constructor.

Increment 7 **не** реализован в этом checkpoint.

============================================================
CHECKPOINT — 2026-08-26 — CONSTRUCTOR AGENT — INCREMENT 7
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[7] LangGraph Runtime

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Dependency gate closed first: `langgraph==1.2.11` declared in `requirements.txt` (`f4ae6fa`). No runtime files in that commit.
- Architecture gate selected **OPTION C**: deterministic one-step lifecycle advancer + thin named LangGraph nodes.
- Pure Python Lifecycle gained public `advance_constructor_lifecycle(...)`: advances authoritative `ConstructorLifecycleState` by **exactly one** professional stage per call.
- `run_constructor_lifecycle(...)` remains backward-compatible and now loops the same stepper until a terminal status.
- New module `langgraph_runtime.py`: thin Constructor LangGraph orchestration over the same stepper.
- Graph business state is a thin envelope only: `ConstructorGraphState = { lifecycle: ConstructorLifecycleState }`.
- No parallel LangGraph business truth. Authoritative state remains `ConstructorLifecycleState`.

------------------------------------------------------------
GRAPH TOPOLOGY
------------------------------------------------------------

```text
START
  ↓
bind_mission
  ↓
load_reality
  ↓
build_package
  ↓
resolve_labor
  ↓
evaluate_exceptions
  ↓
READY_FOR_HANDOFF / WAITING_FOR_HUMAN / FAILED
  ↓
END
```

Each named node calls `advance_constructor_lifecycle(...)` **exactly once**.

Routing reads `lifecycle.status` only.

LangGraph does **not** independently inspect exception codes, package contents, candidate counts, labor values, or readiness predicates to make professional decisions.

Business rules convert reality into lifecycle status; the graph only routes on that status.

Wrong-node / unexpected status → fail closed (`LifecycleError`). No skip / repair / rewind.

------------------------------------------------------------
ARCHITECTURE BOUNDARIES
------------------------------------------------------------

| Layer | Ownership |
|-------|-----------|
| Deterministic Python (Inc 1–6 + advancer) | professional/business rules + deterministic capabilities |
| LangGraph (Inc 7) | runtime / lifecycle orchestration only |
| Supabase | shared operational/business state (unchanged; no Inc 7 writes) |
| Streamlit | Agent Control Room / Human Decision Surface — **not** the agent runtime |

Constructor Agent remains **ONE** professional digital employee.

Mission binding, secure read, candidate assembly, labor norm resolution, and exception evaluation remain internal capabilities/stages/nodes — **not** microagents.

`CandidateAssembler` remains an injected capability boundary.

Preserved quantity law:

```text
Candidate Physical Quantity
!=
Feasible Quantity
!=
Approved Commitment Quantity
```

No remainder / classification math inside `lifecycle.py` or `langgraph_runtime.py`.

Public LangGraph API (Constructor-only; not a generic framework):

- `build_constructor_langgraph(...)`
- `run_constructor_langgraph(...)` → returns `ConstructorLifecycleState`

Dependencies (context, assembler, scope_reader, evidence) are closed over at build/invoke time — **not** stored in graph business state.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Constructor is no longer only a deterministic Python function chain.

It now has an explicit graph-based runtime with named professional lifecycle stages and status-driven routing, while retaining **one** deterministic business truth (`ConstructorLifecycleState`).

This prepares persistent interruption, human decision gates, resume, traceability, and Control Room visualization **without** transferring ownership of construction business logic to LangGraph.

`READY_FOR_HANDOFF` remains eligibility only — not handoff execution.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE**<br>
[7] LangGraph Runtime — **DONE** (this checkpoint)<br>
[8] Durable HITL / Resume — **NEXT**<br>
[9] Structured Handoff — **NOT STARTED**<br>
[10] Agent Control Room Integration — **NOT STARTED**

Progress after this documentation checkpoint is committed and pushed: **7 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–7 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
CURRENT AGENT CAPABILITIES
------------------------------------------------------------

| Capability | Status |
|------------|--------|
| Mission scope contract + binder | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`775993f`) |
| Candidate Package artifact | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`862279b`) |
| Secure read adapter | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`af2e9af`) |
| LaborNormResolver | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`f0062e7`) |
| Exception Engine | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`38cd42f`) |
| Pure Python Lifecycle + one-step advancer | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`14945a1`) |
| LangGraph Runtime (thin wrap) | IMPLEMENTED + TESTED + COMMITTED + PUSHED (`14945a1`) |
| Durable HITL / checkpointer / resume | NOT IMPLEMENTED |
| Structured handoff | NOT IMPLEMENTED |
| Agent Control Room | NOT IMPLEMENTED |
| MPCA-001 predecessor runtime | EXISTS, not wired as Increment runtime |
| MPCA-002/003 | NOT REQUIRED on this computer; not Constructor Runtime |

**STATE ARTIFACTS:** `ConstructorLifecycleState` / `LifecycleTransition` / `ConstructorGraphState` (envelope only)

**PUBLIC ENTRIES:** `run_constructor_lifecycle` · `advance_constructor_lifecycle` · `run_constructor_langgraph` · `build_constructor_langgraph`

------------------------------------------------------------
INCREMENT BOUNDARY — WHAT INCREMENT 7 DELIBERATELY DOES NOT DO
------------------------------------------------------------

Increment 7 does **NOT** implement durable HITL.

Absent by design:

- checkpointer / MemorySaver / durable pause;
- `interrupt` / resume;
- restart recovery;
- fresh-reality validation after resume;
- `thread_id` durable runtime requirement.

`WAITING_FOR_HUMAN` remains a **logical terminal** result in Increment 7 (routes to END). Durable pause/resume belongs to:

**Increment 8 — Durable HITL / Resume**

Also deferred:

- structured agent-to-agent handoff / Admission invocation → **Increment 9 — Structured Handoff**
- Streamlit Agent Control Room integration → **Increment 10 — Agent Control Room Integration**

------------------------------------------------------------
ARCHITECTURE QUALITY CHECK
------------------------------------------------------------

AGENT != CHATBOT: **PASS**<br>
ONE PROFESSIONAL ROLE = ONE AGENT: **PASS**<br>
LANGGRAPH != BUSINESS LOGIC: **PASS**<br>
ONE AUTHORITATIVE BUSINESS STATE (`ConstructorLifecycleState`): **PASS**<br>
NO PARALLEL GRAPH BUSINESS TRUTH: **PASS**<br>
ADVANCE EXACTLY ONE STAGE PER CALL: **PASS**<br>
EACH GRAPH NODE CALLS ADVANCE ONCE: **PASS**<br>
ROUTING BY `lifecycle.status` ONLY: **PASS**<br>
DETERMINISTIC-FIRST: **PASS**<br>
LLM NOT REQUIRED / NOT USED: **PASS**<br>
STREAMLIT NOT USED: **PASS**<br>
SUPABASE WRITES: **NO**<br>
NO HANDOFF EXECUTION: **PASS**<br>
NO CHECKPOINTER: **PASS**<br>
CANDIDATE ASSEMBLY BOUNDARY PRESERVED: **PASS**<br>
NO NEW EXCEPTION TAXONOMY: **PASS**<br>
INCREMENT 8 / 9 / 10 SCOPE NOT LEAKED: **YES**<br>
EOS-SEC: **PASS**<br>
IMPLEMENTATION REVIEW GATE: **PASS**<br>
LESSONS_2 ALIGNMENT: **PASS**

ARCHITECTURE DRIFT: **NO**

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

EOS-SEC: **PASS**

MODEL IS NOT A SECURITY BOUNDARY.<br>
LangGraph is **NOT** a security boundary.

Increment 7 does **not** introduce: LLM decision authority · Supabase writes · arbitrary SQL · shell/exec · service-role / secrets in graph state · automatic critical writes · hidden agent-to-agent chat · handoff execution · authorization bypass.

Existing Mission Scope + `AgentExecutionContext` + Secure Read + fail-closed mapping remain authoritative.

------------------------------------------------------------
FILES
------------------------------------------------------------

DEPENDENCY (separate prior commit):

- `requirements.txt` → `langgraph==1.2.11`
- commit: `f4ae6fa114ec859c2be3fb6de0297c1d1a6c7c89`
- message: `build(agents): add langgraph runtime dependency`

PRODUCT (Increment 7 code commit):

MODIFIED:

- `agents/monthly_plan_constructor/lifecycle.py`
- `tests/test_monthly_plan_constructor_lifecycle.py`

NEW:

- `agents/monthly_plan_constructor/langgraph_runtime.py`
- `tests/test_monthly_plan_constructor_langgraph_runtime.py`

FILE COUNT IN PRODUCT COMMIT: 4

------------------------------------------------------------
TESTS
------------------------------------------------------------

Increment 1: 20 PASS<br>
Increment 2: 20 PASS<br>
Increment 3: 22 PASS<br>
Increment 4: 26 PASS<br>
Increment 5: 31 PASS<br>
Increment 6: 49 PASS<br>
Increment 7: 26 PASS<br>
TOTAL: **194 PASS**

PARITY TESTS: **PASS**<br>
Law: for equivalent deterministic inputs, Pure Python lifecycle business result == LangGraph runtime business result (semantic outcomes; not incidental UUID/timestamp identity).

PY_COMPILE: PASS<br>
IMPLEMENTATION REVIEW GATE: PASS<br>
EOS-SEC REVIEW: PASS<br>
LESSONS_2 ALIGNMENT: PASS

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

DEPENDENCY COMMIT: `f4ae6fa114ec859c2be3fb6de0297c1d1a6c7c89`<br>
MESSAGE: `build(agents): add langgraph runtime dependency`

PRODUCT COMMIT: `14945a14e14a700f9bd2080bada2168e4d55f3c3`<br>
MESSAGE: `feat(agents): add constructor langgraph runtime`

PUSH (product): YES / SUCCESS

LOCAL HEAD: `14945a14e14a700f9bd2080bada2168e4d55f3c3`

REMOTE HEAD: `14945a14e14a700f9bd2080bada2168e4d55f3c3`

LOCAL == REMOTE: YES

Recovery point for product code: **`14945a1`**.

LESSONS_2 GATE: PASS (READ-ONLY; unchanged)<br>
LESSONS_2 PATH: `C:\Users\Андрей\lesson_2`

Worktree after product push: CLEAN (before this documentation edit).

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Durable HITL / Resume (Increment 8) — **NEXT / NOT YET BUILT**
- Structured Handoff (Increment 9)
- Agent Control Room Integration (Increment 10)
- Production candidate classification capability (outside injected assembly port)
- Wiring into Page10B / production writes
- Admission and later professional agents

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor получил thin LangGraph runtime поверх доказанного Pure Python Lifecycle: named nodes + status routing, один authoritative business state, без checkpointer/HITL/handoff и без передачи профессиональной логики в граф.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 8 — Durable HITL / Resume.

Добавит durable pause/resume вокруг уже существующих named nodes и `WAITING_FOR_HUMAN`, без переписывания business laws Increments 1–7.

Increment 8 **не** реализован в этом checkpoint.

============================================================
CHECKPOINT — 2026-08-30 — CONSTRUCTOR AGENT — INCREMENT 8
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[8] Durable HITL / Resume

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- Durable Human-in-the-Loop / Resume for Constructor Agent.
- LangGraph `PostgresSaver` is the runtime checkpoint plane (not InMemorySaver as the durability proof).
- Law: `thread_id == run_id`.
- Mandatory `expected_checkpoint_id` gate at the durable resume boundary.
- Missing or stale `expected_checkpoint_id` → fail closed.
- Live `AgentExecutionContext` is required on resume; expired context → fail closed.
- Stale `reality_read` / package / labor are invalidated on clarify resume.
- After resume, Constructor performs a **fresh** secure reality read. Checkpoint is not treated as current project reality.
- Process A / Process B restart-survival is proven with a real PostgreSQL subprocess boundary.
- Human answer is recorded only after the durable security gate.
- Duplicate resume / OPEN request / answer idempotency verified.
- Re-WAIT receives a new deterministic EOS interrupt identity.
- Serializer: `pickle_fallback=False`.
- Checkpoint payload does not contain secrets, `AgentExecutionContext`, DB clients, callables, or DataFrame.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Constructor Agent can now safely stop at `WAITING_FOR_HUMAN`, survive termination of the Python process, and continue in a new process from a durable PostgreSQL checkpoint — without trusting stale pre-WAIT project reality.

Authorization is reconstructed with a fresh trusted `AgentExecutionContext`. Resume may clarify or narrow authorized scope; it must not expand it.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE**<br>
[7] LangGraph Runtime — **DONE**<br>
[8] Durable HITL / Resume — **DONE** (this checkpoint)<br>
[9] Structured Handoff — **NEXT**<br>
[10] Agent Control Room / Observability — **NOT STARTED**

Progress after this documentation checkpoint is committed: **8 / 10**

------------------------------------------------------------
WHERE WE ARE IN THE MONTHLY PLANNING PROGRAM
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–8 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
TEST EVIDENCE
------------------------------------------------------------

FULL CONSTRUCTOR SUITE: **287 PASS**<br>
FAILED: 0<br>
ERRORS: 0<br>
SKIPPED: 0

Durable restart (genuine subprocess + PostgreSQL): **14 PASS**

PY_COMPILE: PASS<br>
PIP CHECK: PASS<br>
SUPABASE USED: NO<br>
PRODUCT DATA CHANGED: NO<br>
REAL SECRETS READ: NO

------------------------------------------------------------
TEST INFRASTRUCTURE
------------------------------------------------------------

A disposable local PostgreSQL Docker container (`execution-os-hitl-test-pg`, localhost bind, tmpfs, synthetic `eos_test` credentials) was used only for the durability gate and was removed after tests.

No production database. No project `.env`. No Supabase.

------------------------------------------------------------
RELEASE
------------------------------------------------------------

CODE COMMIT: `78ff86d546e53c12a60c8f5955fb5291c964aa27`<br>
MESSAGE: `feat(agents): complete constructor durable hitl resume`

origin/main: `78ff86d546e53c12a60c8f5955fb5291c964aa27`

------------------------------------------------------------
FILES (CODE RELEASE — already on origin/main)
------------------------------------------------------------

MODIFIED:

- `agents/monthly_plan_constructor/durable_checkpoint.py`
- `agents/monthly_plan_constructor/langgraph_runtime.py`
- `tests/test_monthly_plan_constructor_langgraph_runtime.py`

NEW:

- `tests/test_monthly_plan_constructor_durable_checkpoint.py`
- `tests/test_monthly_plan_constructor_durable_restart.py`

FILE COUNT IN PRODUCT COMMIT: 5

This documentation file is **not** part of `78ff86d`.

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Structured Handoff (Increment 9) — **NEXT / NOT YET BUILT**
- Agent Control Room / Observability (Increment 10)
- Production HITL/audit tables / RLS / product Postgres migrations
- Wiring into Page10B / production writes
- Admission and later professional agents

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor получил durable HITL/resume: WAIT переживает гибель Python-процесса, checkpoint живёт в PostgreSQL, resume требует живой authorization и свежей reality, а не восстановленной памяти процесса.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 9 — Structured Handoff.

Increment 9 **не** реализован в этом checkpoint.

============================================================
CHECKPOINT — 2026-08-31 — CONSTRUCTOR AGENT — INCREMENT 9
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR<br>
Агент формирования кандидатного состава месячного плана

CURRENT INCREMENT:
[9] Structured Handoff

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

Increment 9.1 — Structured Handoff Contract<br>
Commit: `4007fee6730cd07c2c1fc80b2965dff84e96636d`

- frozen `ConstructorHandoff`
- deterministic `handoff_id` (`sha256` of schema|type|run|package_id|snapshot_id; `created_at` is not in the id)
- explicit source/target role (`MONTHLY_PLAN_CONSTRUCTOR` → `MONTHLY_PLAN_ADMISSION_AGENT`)
- `CandidatePackageReference`
- `snapshot_id`
- bounded `candidate_ids` (`MAX_CANDIDATE_IDS=1024`, `MAX_CANDIDATE_ID_LENGTH=128`, fail closed, no truncate)
- exceptions / labor summaries
- provenance (`agent_version`, `security_policy_version`)
- fail-closed consistency gates (READY status, package/reality/scope equality, blocking forbid)

Increment 9.2 — Store Protocol + Idempotency<br>
Commit: `91fe1bdc9200bce5ccdeabdf0ae4c93bf57f23cd`

- `ConstructorHandoffStore`
- `get` + atomic `put_if_absent`
- `CREATED`
- `IDEMPOTENT_REPLAY`
- immutable payload
- same id + different payload → `HANDOFF_IMMUTABILITY_CONFLICT`
- deterministic SHA-256 payload digest (canonical JSON; not Python `hash()`, not pickle)

Increment 9.3 — LangGraph Integration<br>
Commit: `b86254d3452d16cdc9ae58ae4893d991c48bd636`

- `READY_FOR_HANDOFF` → `persist_handoff` → `END`
- persistence only after professional READY (no new lifecycle status)
- graph state remains `{lifecycle}` only
- store / context / policy dependencies closed over at build time
- backward compatible when `handoff_store=None` (READY → END)
- no Admission execution
- no hidden agent-to-agent chat

Increment 9.4 — Durable PostgreSQL Proof<br>
Commit: `2cfde3a0c4bc8afdf3e0781833e8f5e254a07448`

- test-only PostgreSQL adapter (`PostgresConstructorHandoffStore` inside the proof test)
- real disposable PostgreSQL 16 (`execution-os-handoff-test-pg`, localhost `127.0.0.1:55432`, tmpfs, synthetic `eos_test`)
- Process A → persist → exit
- Process B fresh interpreter → read / replay
- persistence survives Python process death
- atomic `INSERT … ON CONFLICT DO NOTHING`
- immutability conflict proof
- malformed payload / digest / id fail closed
- two-connection idempotency proof
- production PostgreSQL handoff adapter **NOT** created

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Constructor Agent теперь не просто достигает `READY_FOR_HANDOFF`, а формирует и сохраняет структурированный, детерминированный, идемпотентный и неизменяемый handoff-артефакт для следующей профессиональной роли.

Передача между агентами происходит **не** через скрытый prompt/chat, а через formal artifact + identifiers/references.

Admission Agent в Increment 9 **не** реализован и **не** вызывается. Следующий агент должен читать свежую операционную реальность самостоятельно.

`READY_FOR_HANDOFF` остаётся профессиональной готовностью Constructor.<br>
`HANDOFF_READY` — статус отдельного handoff artifact, не новый lifecycle status.

------------------------------------------------------------
ARCHITECTURE LAWS CONFIRMED
------------------------------------------------------------

AGENT ≠ CHATBOT: **PASS**<br>
LLM ≠ AGENT: **PASS**<br>
ONE MAJOR PROFESSIONAL ROLE = ONE SPECIALIZED AGENT: **PASS**<br>
NO HIDDEN AGENT-TO-AGENT CHAT: **PASS**<br>
STRUCTURED HANDOFF: **PASS**<br>
MISSION SCOPE FAIL CLOSED: **PASS**<br>
FRESH REALITY AFTER HITL: **PASS**<br>
BOUNDED PAYLOAD: **PASS**<br>
IDEMPOTENCY: **PASS**<br>
IMMUTABILITY: **PASS**<br>
LEAST PRIVILEGE: **PASS**<br>
MODEL IS NOT SECURITY BOUNDARY: **PASS**<br>
DATA ≠ INSTRUCTION: **PASS**<br>
NO PRODUCT DB WRITE: **PASS**<br>
NO ARBITRARY SQL/SHELL: **PASS**<br>
NO ADMISSION EXECUTION: **PASS**

------------------------------------------------------------
RELEASE TESTS
------------------------------------------------------------

GATE A:<br>
36 Python files `py_compile` **PASS** (19 product + 17 tests)

GATE B:<br>
15 non-PostgreSQL modules<br>
**329 passed / 0 failed / 0 errors / 0 skipped**

GATE D:<br>
27 PostgreSQL durability tests<br>
**27 passed / 0 failed / 0 errors**

GATE E:<br>
FULL Constructor regression<br>
**356 passed / 0 failed / 0 errors / 0 skipped**

GATE F:<br>
`pip check` **PASS**<br>
No broken requirements found

GATE G:<br>
`tests/test_agent_security_governance.py`<br>
**19 passed / 0 failed / 0 errors / 0 skipped**<br>
EOS-SEC Gate **PASS**

GATE H:<br>
disposable PostgreSQL removed<br>
cleanup **PASS**

------------------------------------------------------------
LESSONS_2 GATE
------------------------------------------------------------

LESSON_2 local: `2c4445840cf68ff64cffecbe5a9a9dd21808be04`<br>
remote: `2c4445840cf68ff64cffecbe5a9a9dd21808be04`<br>
local == remote: **YES**<br>
Methodology gate: **PASS**

------------------------------------------------------------
FILES
------------------------------------------------------------

Increment 9 product:

- `agents/monthly_plan_constructor/handoff_contracts.py`
- `agents/monthly_plan_constructor/handoff_store.py`
- `agents/monthly_plan_constructor/langgraph_runtime.py`

Increment 9 test files:

- `tests/test_monthly_plan_constructor_handoff_contracts.py`
- `tests/test_monthly_plan_constructor_handoff_store.py`
- `tests/test_monthly_plan_constructor_langgraph_handoff.py`
- `tests/test_monthly_plan_constructor_handoff_postgres.py`

Production PostgreSQL handoff adapter: **NOT BUILT**

Product Supabase `agent_handoffs` DDL/RLS: **NOT BUILT** / separate future persistence security gate

This documentation file is **not** part of `2cfde3a`.

------------------------------------------------------------
WHAT IS CONSCIOUSLY NOT DONE
------------------------------------------------------------

- Admission Agent
- product Supabase handoff persistence
- production `agent_handoffs` DDL/RLS
- Agent Control Room / Observability (Increment 10)
- visual tracing UI
- system-wide E2E across multiple agents

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE**<br>
[7] LangGraph Runtime — **DONE**<br>
[8] Durable HITL / Resume — **DONE**<br>
[9] Structured Handoff — **DONE** (this checkpoint)<br>
[10] Agent Control Room / Observability — **NEXT**

Progress after this documentation checkpoint is committed: **9 / 10**

------------------------------------------------------------
CONTOUR (unchanged)
------------------------------------------------------------

MONTHLY PLAN ORCHESTRATOR<br>
→ **1. CONSTRUCTOR AGENT — CURRENT (increments 1–9 of 10)**<br>
→ 2. ADMISSION AGENT — not started<br>
→ 3. CONSTRAINT AGENT — not started<br>
→ 4. RESOURCE CAPACITY AGENT — not started<br>
→ 5. ECONOMIC EVALUATION AGENT — not started<br>
→ 6. MANAGEMENT DECISION AGENT — not started<br>
→ HUMAN DECISION GATE<br>
→ ПАСПОРТ МЕСЯЧНОГО ПРОИЗВОДСТВЕННОГО ОБЯЗАТЕЛЬСТВА

------------------------------------------------------------
GIT CHECKPOINT
------------------------------------------------------------

CODE RECOVERY HEAD: `2cfde3a0c4bc8afdf3e0781833e8f5e254a07448`<br>
BRANCH AT CODE RELEASE: `wip/increment-9-structured-handoff`

DOCS COMMIT: **PENDING** — будет заполнен после отдельного commit.

------------------------------------------------------------
WHAT IS NOT BUILT YET
------------------------------------------------------------

- Agent Control Room / Observability (Increment 10) — **NEXT / NOT YET BUILT**
- Production HITL/audit tables / RLS / product Postgres migrations
- Product `agent_handoffs` persistence / Supabase DDL
- Wiring into Page10B / production writes
- Admission and later professional agents

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Constructor формирует structured handoff: формальный неизменяемый артефакт с identifiers/references, идемпотентным persist и fail-closed immutability — без скрытого agent chat и без вызова Admission.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10 — Agent Control Room / Observability.

После Increment 10: System Test & Hardening Week.

============================================================
CHECKPOINT — 2026-09-01 — INCREMENT 10.1 — AGENT-NEUTRAL OBSERVABILITY FOUNDATION
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR (first tenant of shared observability foundation)

CURRENT INCREMENT:
[10.1] Agent-Neutral Observability Foundation

STATUS:
DONE / ACCEPTED / RELEASE-GATE PASS

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

10.1A — Core Contracts (`15b0480`):

- `RunRequest`
- `AgentRun`
- `ObservabilityEvent`
- `StageDefinition`
- closed enums / event taxonomy
- Constructor stage catalog as first tenant
- deterministic `RunRequest` idempotency digest
- bounded JSON payload validation
- canonical UTC
- nested copy-safe immutable payloads
- safe serialization
- EOS-SEC secret-safety integration

10.1B — Observability Recorder (`ffacba7`):

- `ObservabilityRecorder` Protocol
- `RecordOutcome`
- `RecordResult`
- `InMemoryObservabilityRecorder`
- `event_id` idempotency:
  - `CREATED`
  - `IDEMPOTENT_REPLAY`
  - conflict fail-closed
- canonical event fingerprint
- append-only semantics
- `RLock` same-process race protection
- test-only snapshot inspection

Architecture specification (10.A1): `bbfa2c6` — `docs/agentic_architecture/AGENT_RUN_CONTROL_AND_OBSERVABILITY_V0_1.md`

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Execution OS now has the first shared agent-neutral operational observability foundation.

Future agents can use the same:

- `RunRequest`
- `AgentRun`
- `ObservabilityEvent`
- `StageDefinition`
- `ObservabilityRecorder`

without cloning Constructor-specific control-plane code.

This foundation is required before Run Control, runtime instrumentation, durable store, Query Port, and Agent Control Room.

------------------------------------------------------------
ARCHITECTURE LAWS PRESERVED
------------------------------------------------------------

- `RunRequest` != Authorization
- `AgentRun` != professional lifecycle
- `ObservabilityRecorder` != `ObservabilityStore`
- `InMemoryObservabilityRecorder` != durable truth
- Recorder does not create events
- Recorder does not authorize execution
- Recorder does not update `AgentRun`
- Agent does not start agent
- Control Room != runtime
- Streamlit != source of truth

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

10.1 contract tests: **53 / 53 PASS**<br>
10.1 recorder tests: **32 / 32 PASS**<br>
Combined observability: **85 / 85 PASS**<br>
Constructor pure/local regression: **329 / 329 PASS**<br>
EOS-SEC: **19 / 19 PASS**<br>
py_compile: **PASS**<br>
pip check: **PASS**

Lessons_2: local == remote == `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

------------------------------------------------------------
COMMITS
------------------------------------------------------------

Architecture specification:

- `bbfa2c61cf80440428bd1b470eddbf378a61e102`
- message: `docs(agents): define run control observability architecture`

10.1A:

- `15b048055a80e40abebd65e07820ae75a718cb81`
- message: `feat(agents): add observability core contracts`

10.1B:

- `ffacba71ee47032a8f285e3cd01243a3bd665754`
- message: `feat(agents): add observability recorder protocol`

BRANCH: `wip/increment-10-agent-control-room`

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/observability/__init__.py`
- `agents/observability/contracts.py`
- `agents/observability/recorder.py`

Tests:

- `tests/test_agent_observability_contracts.py`
- `tests/test_agent_observability_recorder.py`

Architecture (10.A1, prior commit):

- `docs/agentic_architecture/AGENT_RUN_CONTROL_AND_OBSERVABILITY_V0_1.md`

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO Run Control yet
- NO runtime instrumentation yet
- NO durable `ObservabilityStore` yet
- NO `AgentRun` durable projection yet
- NO Query Port yet
- NO Agent Control Room yet
- NO production Supabase DDL/RLS
- NO Admission Agent implementation
- Increment 10 overall is **NOT COMPLETE**

No separate product-code 10.1C is required — 10.1A + 10.1B fully satisfy accepted Increment 10.1 scope.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE**<br>
[7] LangGraph Runtime — **DONE**<br>
[8] Durable HITL / Resume — **DONE**<br>
[9] Structured Handoff — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE** (this checkpoint)
- 10.2 — Run Control — **NEXT / NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS получил первый shared agent-neutral observability foundation: contracts + recorder protocol, без Run Control, без durable store и без Control Room.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.2 — Run Control.

Expected scope:

- `RunRequest` → idempotent run creation
- `run_id` / `request_id` ownership
- authorization boundary
- mission binding
- `AgentRun` operational envelope
- Class A observability events through injected `ObservabilityRecorder`
- managed runtime start boundary

Durable store remains later Increment 10.4.

Increment 10.2 **не** реализован в этом checkpoint.

============================================================
CHECKPOINT — 2026-09-01 — INCREMENT 10.2 — RUN CONTROL
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR (first consumer of shared Run Control; Run Control itself is agent-neutral)

CURRENT INCREMENT:
[10.2] Run Control

STATUS:
DONE / ACCEPTED / COMMITTED / PUSHED / RELEASE-GATE PASS

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

- agent-neutral `ManagedRunStartInput`
- `RunControlService`
- `RunControlRegistry` Protocol
- `InMemoryRunControlRegistry`
- Run Control-owned `request_id`
- Run Control-owned `run_id`
- `thread_id == run_id`
- requested `mission_id` binding (never minted by Run Control)
- existing EOS-SEC authorization reuse through `issue_read_only_agent_context`
- `ManagedRuntimeLauncher` Protocol (interface boundary only)
- Class A observability events through injected `ObservabilityRecorder`
- idempotency handling via frozen 10.1 `compute_run_request_digest`
- concurrent duplicate-start protection (same key + same digest)
- explicit process-local reservation state:
  - `IN_PROGRESS`
  - `RESULT_AVAILABLE`
  - `TERMINAL_FAILURE`
- terminal control-plane failure semantics (`CONTROL_PLANE_FAILURE`)
- launch ambiguity semantics (`LAUNCH_OUTCOME_UNKNOWN`)
- generic `SYSTEM_EVENT` direct-start rejection (all agents)
- transient `AgentExecutionContext` (launcher receives context on first authorized start only)
- no cached authorization authority (`authorization_id` safe evidence only)

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

Run Control now establishes a controlled managed-start boundary.

A start request can no longer directly imply execution.

The system separates:

TRIGGER<br>
→ RUN REQUEST<br>
→ IDEMPOTENCY<br>
→ AUTHORIZATION<br>
→ MISSION BINDING<br>
→ CONTROL-PLANE EVENTS<br>
→ MANAGED RUNTIME LAUNCH BOUNDARY

It prevents accidental duplicate starts inside the same process and prevents idempotent replay from becoming hidden retry.

`RunRequest` != Authorization.<br>
Trigger != Authorization != Execution.<br>
`AgentRun` operational status != Constructor professional lifecycle state.<br>
Run Control != Orchestrator.<br>
Run Control != agent business logic.<br>
`SYSTEM_EVENT` = orchestration ingress, not direct specialized-agent execution.

------------------------------------------------------------
PLACE IN OVERALL ARCHITECTURE
------------------------------------------------------------

Increment 10.2 sits between:

- **10.1** Agent-Neutral Observability Foundation
- **10.3** Runtime Instrumentation

It prepares the generic managed control plane but does **NOT** yet execute Constructor LangGraph directly.

`ManagedRuntimeLauncher` in 10.2 is an interface boundary only. Real Constructor runtime integration belongs to **10.3**.

------------------------------------------------------------
ARCHITECTURE LAWS CONFIRMED
------------------------------------------------------------

- MODEL IS NOT SECURITY BOUNDARY
- DATA != INSTRUCTION
- no second authorization system
- authorization before launcher
- `SYSTEM_EVENT` cannot directly invoke managed agent
- `AgentExecutionContext` is transient
- replay cannot reauthorize
- replay cannot relaunch
- launch ambiguity becomes `LAUNCH_OUTCOME_UNKNOWN`
- control-plane evidence failure stops managed start
- no secrets / SQL / shell / Streamlit authority in Run Control

Authorized Class A event order:

`RUN_REQUESTED` → `RUN_AUTHORIZATION_STARTED` → `RUN_AUTHORIZED` → `MISSION_BOUND` → `RUN_STARTED`

Denied path:

`RUN_REQUESTED` → `RUN_AUTHORIZATION_STARTED` → `RUN_DENIED`

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Focused Run Control: **51 / 51 PASS**<br>
Observability contracts: **53 / 53 PASS**<br>
Observability recorder: **32 / 32 PASS**<br>
Constructor pure/local regression: **329 / 329 PASS**<br>
EOS-SEC: **36 / 36 PASS**<br>
py_compile: **PASS**<br>
pip check: **PASS**

Release gates: Git/Scope · Lessons_2 · Functional · Observability · Constructor · EOS-SEC architecture — **ALL PASS**

Lessons_2: local == remote == `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE COMMIT:

- `300696bebc3604d3da189b5aef9af9cb1af1710b`
- message: `feat(agents): add managed run control`

BRANCH: `wip/increment-10-agent-control-room`

LOCAL WIP HEAD: `300696bebc3604d3da189b5aef9af9cb1af1710b`<br>
REMOTE WIP HEAD: `300696bebc3604d3da189b5aef9af9cb1af1710b`<br>
LOCAL == REMOTE: **YES**

origin/main unchanged: `c24708b3a40eb930f7879d3fd764784be057cc1e`

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/run_control/__init__.py`
- `agents/run_control/contracts.py`
- `agents/run_control/registry.py`
- `agents/run_control/service.py`

Tests:

- `tests/test_run_control_contracts.py`
- `tests/test_run_control_registry.py`
- `tests/test_run_control_service.py`
- `tests/test_run_control_failure_state.py`

FILE COUNT IN CODE COMMIT: 8

NEW DEPENDENCIES: **NONE**

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO durable Run Control store (Increment 10.4)
- NO distributed idempotency
- NO exactly-once across processes
- NO Supabase observability persistence
- NO real Constructor launcher adapter
- NO LangGraph runtime instrumentation
- NO HITL visual control
- NO Query Port
- NO Control Room UI
- NO Orchestrator runtime
- NO Admission Agent
- Increment 10 overall is **NOT COMPLETE**

NON-DURABLE · PROCESS-LOCAL: restart loses idempotency registry state and process-local cached result/failure state. Durable truth remains Increment 10.4.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1 (одна роль, десять инкрементов — не десять агентов):

[1] Mission Scope Contract — **DONE**<br>
[2] Candidate Package Artifact — **DONE**<br>
[3] Secure Read Tool Adapters — **DONE**<br>
[4] Labor Norm Resolver — **DONE**<br>
[5] Exception Engine — **DONE**<br>
[6] Pure Python Lifecycle — **DONE**<br>
[7] LangGraph Runtime — **DONE**<br>
[8] Durable HITL / Resume — **DONE**<br>
[9] Structured Handoff — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE**
- 10.2 — Run Control — **DONE** (this checkpoint)
- 10.3 — Runtime Instrumentation — **NEXT / NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS получил agent-neutral Run Control: managed start с idempotency, EOS-SEC authorization, mission binding, Class A events и launcher boundary — без durable store и без прямого запуска Constructor LangGraph.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.3 — Runtime Instrumentation.

Expected scope:

- real `ManagedRuntimeLauncher` adapter for Constructor LangGraph
- runtime node instrumentation
- synchronization between control-plane events and Constructor professional runtime

Increment 10.3 **не** реализован в этом checkpoint.

============================================================
CHECKPOINT — 2026-09-01 — INCREMENT 10.3A — RUNTIME INSTRUMENTATION FOUNDATION
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR (first consumer of Constructor runtime instrumentation helpers)

CURRENT INCREMENT:
[10.3A] Runtime Instrumentation Foundation

STATUS:
DONE / ACCEPTED / COMMITTED / PUSHED / RELEASE-GATED

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

Product:

- `agents/monthly_plan_constructor/runtime_instrumentation.py`

Tests:

- `tests/test_constructor_runtime_instrumentation.py`

Main contracts:

- `ConstructorRuntimeEventKey`
- `compute_constructor_runtime_event_id(...)`
- `ConstructorRuntimeInstrumentation`
- `validate_constructor_stage_id(...)`
- `is_constructor_stage_id(...)`

Core architecture:

- deterministic event identity for Constructor runtime facts
- namespace `constructor_runtime_event.v0.1`
- canonical JSON + SHA-256 → `crt-evt-{digest}`
- no timestamp / uuid / randomness in event identity
- existing frozen `CONSTRUCTOR_STAGE_CATALOG` reused (no second catalog)
- existing `build_observability_event(...)` reused (no second event model)
- injected `ObservabilityRecorder` write Protocol only
- `RecordResult` preserved (`CREATED` / `IDEMPOTENT_REPLAY`)
- no Recorder read dependency (`snapshot_events`, fingerprint maps, internal dicts forbidden in production path)
- no `InMemoryObservabilityRecorder` production dependency
- no second state machine (no stage store, span store, dedup cache, runtime status registry)

------------------------------------------------------------
EVENT OWNERSHIP
------------------------------------------------------------

Constructor runtime instrumentation **MUST NOT** emit Run Control-owned events:

- `RUN_REQUESTED`
- `RUN_AUTHORIZATION_STARTED`
- `RUN_AUTHORIZED`
- `RUN_DENIED`
- `MISSION_BOUND`
- `RUN_STARTED`

Blocked fail-closed in `ConstructorRuntimeEventKey`.

The runtime helper only validates, builds, and emits **caller-specified** runtime-owned facts.

`RUNTIME_OWNED_EVENT_TYPES` is documentary only — not a second authority system.

**Advisory (non-blocker):** `RETRY_REQUESTED` / `RETRY_STARTED` ownership must be resolved before or during **10.3B** runtime wiring. Not resolved in 10.3A. No `EventType` enum changes.

------------------------------------------------------------
REPLAY / IDEMPOTENCY SEMANTICS
------------------------------------------------------------

- same deterministic `event_id` + identical payload → `IDEMPOTENT_REPLAY`
- same `event_id` + changed payload or `occurred_at` → recorder conflict, fail closed
- no automatic `REPLAY_DETECTED` (recorder replay ≠ LangGraph semantic replay)
- replay detection requires actual runtime knowledge in later slices
- `semantic_occurrence_key` + `resume_n` + `attempt_n` support multiple stage occurrences within one run

Caller owns `occurred_at` semantics.

------------------------------------------------------------
SECURITY
------------------------------------------------------------

- no `AgentExecutionContext` stored or accepted in payloads
- no authority cache
- no SQL / shell / Supabase / Streamlit
- no LangGraph dependency inside 10.3A helper module
- no secrets / raw rows / DataFrames / documents in events
- observability payload bounds from Increment 10.1 reused (not Handoff contract limits)
- instrumentation cannot authorize, change mission, expand scope, or start agents

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

10.3A defines **HOW** Constructor runtime operational facts are represented and safely recorded.

It does **NOT** yet define **WHERE** LangGraph nodes emit them.

Conceptual chain:

Run Control<br>
→ authorized runtime start boundary<br>
→ **Runtime Instrumentation Foundation (10.3A)**<br>
→ real LangGraph stage wiring (**10.3B**)

Observability RECORDS execution truth. It does NOT become execution truth.

------------------------------------------------------------
PLACE IN OVERALL ARCHITECTURE
------------------------------------------------------------

Increment 10.3A sits between:

- **10.2** Run Control
- **10.3B** Core LangGraph Stage Wiring

10.3A is foundation only. No actual node instrumentation yet.

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO actual LangGraph node instrumentation
- NO `ConstructorManagedRuntimeLauncher`
- NO stage wiring
- NO HITL wiring
- NO handoff / completion wiring
- NO durable observability store (Increment 10.4)
- NO Query Port
- NO Control Room UI
- NO Supabase observability persistence
- Increment 10.3 overall is **NOT COMPLETE**
- Increment 10 overall is **NOT COMPLETE**

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

10.3A focused: **37 / 37 PASS**<br>
Observability contracts: **53 / 53 PASS**<br>
Observability recorder: **32 / 32 PASS**<br>
Run Control: **51 / 51 PASS**<br>
Constructor standard gate: **329 / 329 PASS**<br>
EOS-SEC: **36 / 36 PASS**<br>
py_compile: **PASS**<br>
pip check: **PASS**

**FULL POSTGRES INTEGRATION SUITE:** **ENVIRONMENT_BLOCKED**<br>
Reason: disposable PostgreSQL unavailable at `127.0.0.1:55432`<br>
This is **NOT** classified as code regression. Do **not** claim full `unittest discover` PASS.

Release gates: Git/Scope · Lessons_2 · Environment · Functional · Observability · Constructor standard · EOS-SEC architecture — **ALL PASS**

Lessons_2: local == remote == `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

------------------------------------------------------------
ENVIRONMENT RULE
------------------------------------------------------------

All Execution OS release tests on this computer use:

`C:\csv_fix\.venv\Scripts\python.exe`

Do **not** use system Python for release gates.

LangGraph installed in project venv: **1.2.11**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE COMMIT:

- `c4baaecf4ad17af7c31c0533da76056e8a26e74a`
- message: `feat(agents): add constructor runtime instrumentation foundation`

BRANCH: `wip/increment-10-agent-control-room`

LOCAL WIP HEAD: `c4baaecf4ad17af7c31c0533da76056e8a26e74a`<br>
REMOTE WIP HEAD: `c4baaecf4ad17af7c31c0533da76056e8a26e74a`<br>
LOCAL == REMOTE: **YES**

origin/main unchanged: `c24708b3a40eb930f7879d3fd764784be057cc1e`

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/monthly_plan_constructor/runtime_instrumentation.py`

Tests:

- `tests/test_constructor_runtime_instrumentation.py`

FILE COUNT IN CODE COMMIT: 2

NEW DEPENDENCIES: **NONE**

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1:

[1]–[9] — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE**
- 10.2 — Run Control — **DONE**
- 10.3A — Runtime Instrumentation Foundation — **DONE** (this checkpoint)
- 10.3B — Core LangGraph Stage Wiring — **NEXT / NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS получил Constructor runtime instrumentation foundation: deterministic event identity, stage validation, safe Recorder emission и Run Control event ownership — без LangGraph wiring, без launcher и без durable store.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.3B — Core LangGraph Stage Wiring.

Expected scope:

- inject `ObservabilityRecorder` into Constructor LangGraph runtime
- thin stage/node event wiring around existing lifecycle advance
- preserve professional lifecycle vs operational event separation

Increment 10.3B **не** реализован в этом checkpoint.

---

============================================================
CHECKPOINT — 2026-09-02 — CONSTRUCTOR AGENT — INCREMENT 10.3B
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR

CURRENT INCREMENT:
[10.3B] Core LangGraph Stage Wiring

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

Increment 10.3B wired the existing observability runtime foundation (10.3A) into the **real** Constructor LangGraph professional execution path.

Four core LangGraph nodes now emit structured runtime stage events through optional `ObservabilityRecorder` injection:

| LangGraph node | Professional stage | Events |
|----------------|-------------------|--------|
| `load_reality` | `REALITY_READ` | `STAGE_STARTED` → `STAGE_COMPLETED` or `STAGE_FAILED` |
| `build_package` | `CANDIDATE_ASSEMBLY` | `STAGE_STARTED` → `STAGE_COMPLETED` or `STAGE_FAILED` |
| `resolve_labor` | `LABOR_NORM_RESOLUTION` | `STAGE_STARTED` → `STAGE_COMPLETED` or `STAGE_FAILED` |
| `evaluate_exceptions` | `EXCEPTION_ANALYSIS` | `STAGE_STARTED` → `STAGE_COMPLETED` or `STAGE_FAILED` |

Terminal event type follows **actual professional lifecycle outcome** — not merely function return.

**Not instrumented in 10.3B** (deferred to later 10.3 slices):

- `bind_mission` (AUTHORIZATION / MISSION_BINDING)
- `human_wait` (HITL — 10.3D)
- `revalidate_reality` (REALITY_REVALIDATION — 10.3D)
- `persist_handoff` (HANDOFF — 10.3E)

Injection seam (backward-compatible):

- `build_constructor_langgraph(..., recorder: ObservabilityRecorder | None = None)`
- `run_constructor_langgraph(..., recorder: ObservabilityRecorder | None = None)`
- `recorder=None` preserves Increment 7–9 runtime behavior unchanged

------------------------------------------------------------
IMPORTANT SEMANTICS
------------------------------------------------------------

**WAITING_FOR_HUMAN is NOT STAGE_FAILED.**

It means the professional stage **completed** with a human-routed result. HITL wait events belong to 10.3D, not 10.3B.

| Professional outcome | Stage event |
|---------------------|-------------|
| Expected success progression | `STAGE_COMPLETED` |
| `WAITING_FOR_HUMAN` | `STAGE_COMPLETED` (not failure) |
| `FAILED` | `STAGE_FAILED` |

**Recorder failure policy:** propagate fail-closed. Do **not** mutate professional lifecycle to encode recorder outage. Do **not** invent `RUN_FAILED` in 10.3B.

**Architecture boundaries preserved:**

- recorder optional; `recorder=None` → no instrumentation overhead path
- recorder is **NOT** stored in graph state
- recorder is **NOT** stored in lifecycle state
- no global / singleton recorder
- no Streamlit dependency
- no Supabase dependency
- no Postgres dependency for 10.3B
- no Run Control event duplication (`RUN_REQUESTED`, `RUN_AUTHORIZED`, `MISSION_BOUND`, etc.)

**Lifecycle error law:** if `LifecycleError` / orchestration contract error raises before professional result, propagate exception. Do **not** invent false `STAGE_COMPLETED` / `STAGE_FAILED`.

------------------------------------------------------------
REPLAY / IDEMPOTENCY
------------------------------------------------------------

LangGraph checkpoint replay may re-execute node code before interrupt/resume.

10.3B uses deterministic semantic occurrence identity from **existing lifecycle artifacts** (no invented counters, timestamps, UUIDs, or globals):

| Stage | `semantic_occurrence_key` | `resume_n` |
|-------|---------------------------|------------|
| `REALITY_READ` | `"initial"` | `0` |
| `CANDIDATE_ASSEMBLY` | `snapshot-{read_id}` | derived from REALITY_LOADED transition count |
| `LABOR_NORM_RESOLUTION` | `package-{package_id}` | derived from REALITY_LOADED transition count |
| `EXCEPTION_ANALYSIS` | `package-{package_id}` | derived from REALITY_LOADED transition count |

Same semantic coordinates → same deterministic `event_id` → recorder returns **`IDEMPOTENT_REPLAY`**.

Do **not** claim exactly-once delivery. Do **not** emit `REPLAY_DETECTED` without explicit runtime proof (not in 10.3B).

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

До 10.3B observability-инфраструктура уже существовала, но теперь сам живой LangGraph Constructor Agent во время реальной профессиональной работы оставляет структурированный цифровой след по своим основным стадиям.

Это означает, что будущий Agent Control Room сможет показывать не придуманный UI-статус, а фактические runtime-события цифрового сотрудника.

Conceptual chain now:

Run Control<br>
→ authorized runtime start boundary<br>
→ Runtime Instrumentation Foundation (10.3A)<br>
→ **Core LangGraph Stage Wiring (10.3B)** ← this checkpoint<br>
→ Tool / Artifact instrumentation (10.3C)

Observability RECORDS execution truth. It does NOT become execution truth.

------------------------------------------------------------
PLACE IN OVERALL ARCHITECTURE
------------------------------------------------------------

Increment 10.3B sits between:

- **10.3A** Runtime Instrumentation Foundation (HOW events are built)
- **10.3C** Tool / Artifact Runtime Instrumentation (WHERE tool calls and artifacts emit)

10.3B is thin runtime-boundary wiring only. No changes to `lifecycle.py`, domain modules, or Run Control.

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO `TOOL_CALL_*` / `ARTIFACT_CREATED` events (10.3C)
- NO `HUMAN_WAIT_STARTED` / `HUMAN_DECISION_RECEIVED` / `RUN_RESUMED` / `REALITY_REFRESH_*` (10.3D)
- NO `HANDOFF_CREATED` / `HANDOFF_PERSISTED` / `RUN_COMPLETED` terminal wiring (10.3E)
- NO `ConstructorManagedRuntimeLauncher`
- NO durable observability store (Increment 10.4)
- NO Query Port
- NO Control Room UI
- NO Supabase observability persistence
- Increment 10.3 overall is **NOT COMPLETE**
- Increment 10 overall is **NOT COMPLETE**

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

10.3B focused: **16 / 16 PASS**<br>
LangGraph runtime + handoff + 10.3A combined: **98 / 98 PASS**<br>
Observability contracts + recorder: **85 / 85 PASS** (within combined gate)<br>
Run Control: **51 / 51 PASS** (within combined gate)<br>
Constructor standard gate: **382 / 382 PASS**<br>
Observability + Run Control + EOS-SEC combined: **155 / 155 PASS**<br>
EOS-SEC: **36 / 36 PASS** (within combined gate)<br>
py_compile: **PASS**<br>
pip check: **PASS**

**FULL POSTGRES DURABLE RESTART SUITE:** **ENVIRONMENT_BLOCKED**<br>
Reason: disposable PostgreSQL unavailable at `127.0.0.1:55432`<br>
This is **NOT** classified as a 10.3B regression. Do **not** claim full postgres integration PASS.

Release gates: Git/Scope · Lessons_2 · Environment · Functional · Observability · Constructor standard · EOS-SEC architecture — **ALL PASS**

Lessons_2: local == remote == `2c4445840cf68ff64cffecbe5a9a9dd21808be04`

Project test Python: `C:\csv_fix\.venv\Scripts\python.exe`<br>
LangGraph in project venv: **1.2.11**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE COMMIT:

- `08a061a216f2ccc5d8daf7906e0b155882f40b9d`
- message: `feat(agents): wire constructor core stage observability`

BRANCH: `wip/increment-10-agent-control-room`

LOCAL WIP HEAD: `08a061a216f2ccc5d8daf7906e0b155882f40b9d`<br>
REMOTE WIP HEAD: `08a061a216f2ccc5d8daf7906e0b155882f40b9d`<br>
LOCAL == REMOTE: **YES**

origin/main unchanged: `c24708b3a40eb930f7879d3fd764784be057cc1e`

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/monthly_plan_constructor/langgraph_runtime.py`

Tests:

- `tests/test_constructor_langgraph_stage_instrumentation.py`

FILE COUNT IN CODE COMMIT: 2

NON-10.3B FILES IN COMMIT: **NO**

NEW DEPENDENCIES: **NONE**

**Not modified:** `runtime_instrumentation.py`, `lifecycle.py`, Run Control, observability contracts, domain modules.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1:

[1]–[9] — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE**
- 10.2 — Run Control — **DONE**
- 10.3A — Runtime Instrumentation Foundation — **DONE**
- 10.3B — Core LangGraph Stage Wiring — **DONE** (this checkpoint)
- 10.3C — Tool / Artifact Runtime Instrumentation — **NEXT / NOT STARTED**
- 10.3D — HITL / Revalidation Runtime Instrumentation — **NOT STARTED**
- 10.3E — Handoff / Completion Runtime Instrumentation — **NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS подключил observability runtime к четырём core LangGraph стадиям Constructor Agent: REALITY_READ, CANDIDATE_ASSEMBLY, LABOR_NORM_RESOLUTION и EXCEPTION_ANALYSIS теперь оставляют детерминированный STAGE_STARTED / STAGE_COMPLETED / STAGE_FAILED след во время реальной профессиональной работы.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.3C — Tool / Artifact Runtime Instrumentation.

Expected scope:

- structured observability around actual secure-read / domain tool usage
- `TOOL_CALL_STARTED` / `TOOL_CALL_COMPLETED` / `TOOL_CALL_DENIED`
- `ARTIFACT_CREATED` for business artifacts (reality read, package, etc.)
- still no Control Room UI, no durable store, no Supabase observability persistence

Increment 10.3C **не** реализован в этом checkpoint.

---

============================================================
CHECKPOINT — 2026-09-02 — CONSTRUCTOR AGENT — INCREMENT 10.3C
TOOL / ARTIFACT RUNTIME INSTRUMENTATION
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR

CURRENT INCREMENT:
[10.3C] Tool / Artifact Runtime Instrumentation

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

Increment 10.3C extended the live Constructor runtime observability hierarchy from:

```
RUN
→ STAGE
```

to:

```
RUN
→ STAGE
    → TOOL
    → ARTIFACT
```

Architecture law preserved: **Python function call ≠ tool call** · **Skill ≠ tool**.

Not every Python function in the Constructor graph is classified as a tool. Only the current core professional EOS-SEC tool seam is instrumented in 10.3C.

**REALITY_READ chronology (10.3C):**

```
STAGE_STARTED
→ TOOL_CALL_STARTED
→ professional secure read (single-source lifecycle step)
→ TOOL_CALL_COMPLETED or TOOL_CALL_DENIED
→ ARTIFACT_CREATED (if new ConstructorRealityRead)
→ STAGE_COMPLETED or STAGE_FAILED   (10.3B ownership unchanged)
```

**CANDIDATE_ASSEMBLY chronology (10.3C addition):**

```
STAGE_STARTED
→ professional advance (10.3B unchanged)
→ ARTIFACT_CREATED (if new CandidatePackage)
→ STAGE_COMPLETED or STAGE_FAILED
```

------------------------------------------------------------
TOOL OBSERVABILITY
------------------------------------------------------------

Current 10.3C tool scope is intentionally narrow.

The only core professional EOS-SEC tool instrumented in 10.3C:

| Constant | Tool name | Node | Stage |
|----------|-----------|------|-------|
| `TOOL_LOAD_SCOPE` | `load_constructor_scope` | `load_reality` | `REALITY_READ` |

Structured events:

- `TOOL_CALL_STARTED`
- `TOOL_CALL_COMPLETED`
- `TOOL_CALL_DENIED`

Existing contract does **NOT** use `TOOL_CALL_FAILED`.

Failure distinction within `TOOL_CALL_DENIED`:

| Failure class | Event | EventStatus |
|---------------|-------|-------------|
| Security denial | `TOOL_CALL_DENIED` | `DENIED` |
| Controlled read / contract / tool failure | `TOOL_CALL_DENIED` | `FAILED` |

No observability contract changes were required (`agents/observability/contracts.py` untouched).

**Not classified as tools in 10.3C:** `assemble_candidates`, `build_candidate_package`, `resolve_labor_norms`, `exceptions_from_labor_resolutions`, scope reader internal port, checkpointer, HITL store, handoff persistence.

------------------------------------------------------------
BUSINESS ARTIFACT OBSERVABILITY
------------------------------------------------------------

Exactly two accepted artifact types in 10.3C:

| Artifact | `artifact_id` | Event |
|----------|---------------|-------|
| `ConstructorRealityRead` | `read_id` | `ARTIFACT_CREATED` |
| `CandidatePackage` | `package_id` | `ARTIFACT_CREATED` |

Observability stores only safe metadata and correlation references.

Safe metadata (examples): `row_count`, `schema_version`, `tool_name`, `candidate_count`, `snapshot_id` reference.

Observability does **NOT** store:

- raw rows
- DataFrames
- candidate arrays
- raw evidence
- `AgentExecutionContext`
- credentials
- tokens
- full business payloads

**CandidatePackage detection:** post-hoc before/after lifecycle comparison. Emit only when `before.package` absent/different and `after.package` represents a newly created package. No artifact event on replay of existing package identity.

------------------------------------------------------------
IMPORTANT ARTIFACT BOUNDARY
------------------------------------------------------------

10.3C did **NOT** instrument:

- `LaborNormResolutionSet`
- `ConstructorExceptionSet`

Reason: they currently do not have accepted independent stable business artifact identity. No synthetic artifact IDs were invented (e.g. no `{package_id}-exceptions`).

Architecture law:

**OBSERVABILITY MUST NOT INVENT BUSINESS ENTITIES OR BUSINESS IDENTITY FOR UI CONVENIENCE.**

`ConstructorHandoff` also remains out of scope and belongs to **10.3E**.

------------------------------------------------------------
SINGLE-SOURCE REALITY READ
------------------------------------------------------------

Lifecycle refactor (mechanical extraction only):

- `advance_constructor_reality_read_step(...)` extracted from `lifecycle.py`
- Purpose: allow LangGraph runtime instrumentation to wrap the real professional reality-read step without duplicating business transition logic

Architecture law:

**ONE PROFESSIONAL LOGIC = ONE SOURCE OF TRUTH**

- `advance_constructor_lifecycle()` delegates the `MISSION_BOUND` reality-read branch to the extracted function
- LangGraph `_instrumented_reality_read_advance()` calls the same function

Verified:

- no lifecycle semantic change
- no new status
- no new state field
- no routing change
- no failure mapping change
- transition history preserved

------------------------------------------------------------
TEST COMPATIBILITY FIX (10.3B REGRESSION)
------------------------------------------------------------

`tests/test_constructor_langgraph_stage_instrumentation.py` received a justified compatibility correction.

Reason: before 10.3C only `STAGE_*` events carried the relevant core `stage_id` in those tests. After nested TOOL / ARTIFACT observability, tool/artifact events legitimately share `stage_id`.

The `_stage_events()` helper now filters actual stage event types:

- `STAGE_STARTED`
- `STAGE_COMPLETED`
- `STAGE_FAILED`

This does **NOT** weaken 10.3B regression protection:

| Check | Result |
|-------|--------|
| Assertions removed | **NO** |
| Tests disabled | **NO** |
| Expected stage semantics weakened | **NO** |

------------------------------------------------------------
REPLAY / IDEMPOTENCY
------------------------------------------------------------

Deterministic semantic occurrence identity continues to use existing runtime coordinates.

Examples:

| Kind | `semantic_occurrence_key` concept |
|------|-----------------------------------|
| Tool | `{stage_key}/tool-{TOOL_LOAD_SCOPE}` |
| Reality artifact | `{stage_key}/artifact-snapshot-{read_id}` |
| Package artifact | `{stage_key}/artifact-package-{package_id}` |

No random observability UUID/counters were introduced.

Same semantic replay → **`IDEMPOTENT_REPLAY`**.

Do **not** claim exactly-once delivery. Do **not** emit `REPLAY_DETECTED` without explicit runtime proof.

Post-HITL fresh reality instrumentation belongs to **10.3D** — not solved in 10.3C.

------------------------------------------------------------
DATA MINIMIZATION / EOS-SEC
------------------------------------------------------------

Observability is **NOT** a second business database.

Events contain safe references and metadata only.

**Recorder failure policy (unchanged from 10.3B):** fail-closed propagation:

- propagates
- does not silently disappear
- does not rewrite professional lifecycle to `FAILED`
- does not invent `RUN_FAILED`
- does not remove already-created business artifacts

If `TOOL_CALL_STARTED` emission fails → tool is not executed. If `ARTIFACT_CREATED` emission fails after professional artifact creation → business artifact is not rewritten/removed.

------------------------------------------------------------
OUT-OF-SCOPE PRESERVED
------------------------------------------------------------

10.3C did **NOT** implement:

- `HUMAN_WAIT_STARTED`
- `HUMAN_DECISION_RECEIVED`
- `RUN_RESUMED`
- `REALITY_REFRESH_*`

→ belong to **10.3D**

10.3C did **NOT** implement:

- `HANDOFF_CREATED`
- `HANDOFF_PERSISTED`
- `HANDOFF_PERSIST_FAILED`
- `RUN_COMPLETED`

→ belong to **10.3E**

Also preserved: no Run Control duplication · no duplicate `STAGE_*` events beyond 10.3B ownership · no `revalidate_reality` instrumentation.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

После 10.3C цифровой сотрудник оставляет структурированный след уже не только о том, какую профессиональную стадию он выполнял, но и каким разрешённым инструментом пользовался и какой структурированный бизнес-артефакт создал.

Control Room в будущем сможет показывать фактическую цепочку:

```
работа агента → стадия → инструмент → результат
```

…а не декоративные UI-статусы.

Conceptual chain now:

Run Control<br>
→ authorized runtime start boundary<br>
→ Runtime Instrumentation Foundation (10.3A)<br>
→ Core LangGraph Stage Wiring (10.3B)<br>
→ **Tool / Artifact Runtime Instrumentation (10.3C)** ← this checkpoint<br>
→ HITL / Resume / Reality Refresh instrumentation (10.3D)

Observability RECORDS execution truth. It does NOT become execution truth.

------------------------------------------------------------
PLACE IN OVERALL ARCHITECTURE
------------------------------------------------------------

Increment 10.3C sits between:

- **10.3B** Core LangGraph Stage Wiring (STAGE events)
- **10.3D** HITL / Resume / Reality Refresh Runtime Instrumentation

10.3C is thin runtime-boundary instrumentation only. Minimal mechanical lifecycle extraction for single-source reality read. No observability contract changes. No domain module changes.

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO `HUMAN_WAIT_STARTED` / `HUMAN_DECISION_RECEIVED` / `RUN_RESUMED` / `REALITY_REFRESH_*` (10.3D)
- NO `HANDOFF_CREATED` / `HANDOFF_PERSISTED` / `RUN_COMPLETED` terminal wiring (10.3E)
- NO labor/exception/handoff artifact observability
- NO `ConstructorManagedRuntimeLauncher`
- NO durable observability store (Increment 10.4)
- NO Query Port
- NO Control Room UI
- NO Supabase observability persistence
- Increment 10.3 overall is **NOT COMPLETE**
- Increment 10 overall is **NOT COMPLETE**

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.3C: **15 / 15 PASS**<br>
10.3B regression: **16 PASS**<br>
10.3A regression: **37 PASS**<br>
LangGraph runtime + handoff: **45 PASS**<br>
Lifecycle regression: **52 PASS**<br>
Constructor standard gate: **397 / 397 PASS**<br>
Observability + Run Control + EOS-SEC combined: **155 / 155 PASS**

**FULL POSTGRES DURABLE RESTART SUITE:** **ENVIRONMENT_BLOCKED**<br>
This is **NOT** classified as a 10.3C regression. Do **not** claim full postgres integration PASS.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE COMMIT:

- `719178c63434a8a822ecd65dd16e7f4824058be4`
- message: `feat(agents): instrument constructor tool and artifact runtime`

BRANCH: `wip/increment-10-agent-control-room`

PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**<br>
WORKTREE: **CLEAN**

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/monthly_plan_constructor/lifecycle.py`
- `agents/monthly_plan_constructor/langgraph_runtime.py`

Tests:

- `tests/test_constructor_langgraph_stage_instrumentation.py` (compatibility fix)
- `tests/test_constructor_langgraph_tool_artifact_instrumentation.py`

FILE COUNT IN CODE COMMIT: **4**

NON-10.3C FILES IN COMMIT: **NO**

NEW DEPENDENCIES: **NONE**

**Not modified:** `runtime_instrumentation.py`, observability contracts/recorder, Run Control, domain modules, HITL/handoff modules.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1:

[1]–[9] — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE**
- 10.2 — Run Control — **DONE**
- 10.3A — Runtime Instrumentation Foundation — **DONE**
- 10.3B — Core LangGraph Stage Wiring — **DONE**
- 10.3C — Tool / Artifact Runtime Instrumentation — **DONE** (this checkpoint)
- 10.3D — HITL / Resume / Reality Refresh Runtime Instrumentation — **NEXT / NOT STARTED**
- 10.3E — Handoff / Completion Runtime Instrumentation — **NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS добавил к Constructor LangGraph runtime структурированную observability вокруг одного профессионального EOS-SEC инструмента (`load_constructor_scope`) и двух бизнес-артефактов (`ConstructorRealityRead`, `CandidatePackage`) — с single-source reality-read lifecycle extraction и без изобретения синтетических artifact identity.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.3D — HITL / Resume / Reality Refresh Runtime Instrumentation.

Expected scope (brief only — not designed here):

10.3D will instrument the runtime lifecycle around:

```
agent waits for human
→ human decision arrives
→ runtime resumes
→ current reality is refreshed/revalidated
→ professional work continues
```

Expected events (deferred): `HUMAN_WAIT_STARTED`, `HUMAN_DECISION_RECEIVED`, `RUN_RESUMED`, `REALITY_REFRESH_*`.

Increment 10.3D **не** реализован в этом checkpoint.

---

============================================================
CHECKPOINT — 2026-09-02 — CONSTRUCTOR AGENT — INCREMENT 10.3D
HITL / RESUME / REALITY REFRESH RUNTIME INSTRUMENTATION
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

CURRENT AGENT:
MONTHLY_PLAN_CONSTRUCTOR

CURRENT INCREMENT:
[10.3D] HITL / Resume / Reality Refresh Runtime Instrumentation

STATUS:
DONE

------------------------------------------------------------
WHAT WE BUILT
------------------------------------------------------------

Increment 10.3D made the existing durable HITL lifecycle observable without redesigning professional HITL logic.

Architecture law preserved: **Python function call ≠ tool call** · **Skill ≠ tool** · **Observability RECORDS execution truth; it does NOT become execution truth.**

**Observed lifecycle chain (10.3D):**

```
professional stage
→ WAITING_FOR_HUMAN
→ HUMAN_WAIT_STARTED
→ interrupt
→ HUMAN_DECISION_RECEIVED
→ apply human decision
→ RUN_RESUMED
→ REVALIDATING_REALITY
→ REALITY_REFRESH_STARTED
→ secure fresh read
→ REALITY_REFRESH_COMPLETED
→ fresh snapshot artifact
→ professional execution continues
```

10.3D did **NOT** change `hitl_resume.py`, `hitl_contracts.py`, `lifecycle.py`, observability contracts, or Run Control. Instrumentation lives in `langgraph_runtime.py` at the HITL boundary only.

When `recorder=None`, original professional paths are preserved unchanged.

------------------------------------------------------------
HUMAN WAIT
------------------------------------------------------------

**`WAITING_FOR_HUMAN` is NOT failure.**

The professional stage still completes correctly and routes to a human decision gate.

**`HUMAN_WAIT_STARTED` means:** the digital employee reached a real Human Decision Gate and intentionally paused execution.

Цифровой сотрудник достиг реальной точки решения человека и намеренно приостановил исполнение.

If `HUMAN_WAIT_STARTED` emission fails → `interrupt()` is not called (fail-closed).

------------------------------------------------------------
HUMAN DECISION VS RESUME
------------------------------------------------------------

**`HUMAN_DECISION_RECEIVED` ≠ `RUN_RESUMED`**

| Event | Meaning |
|-------|---------|
| `HUMAN_DECISION_RECEIVED` | A valid human resume/decision command was actually received and passed required validation |
| `RUN_RESUMED` | The decision was successfully applied and professional execution actually resumed |

For **ABORT_RUN:**

| Event | Emitted |
|-------|---------|
| `HUMAN_DECISION_RECEIVED` | **YES** |
| `RUN_RESUMED` | **NO** |
| `REALITY_REFRESH_*` | **NO** |

Professional `FAILED` remains authoritative. Observability does not rewrite lifecycle outcome.

If `HUMAN_DECISION_RECEIVED` emission fails → resume command is not applied (fail-closed).

------------------------------------------------------------
FRESH REALITY LAW
------------------------------------------------------------

**Runtime law:** After human resume, the digital employee must **NOT** continue from stale reality.

После решения человека цифровой сотрудник **НЕ** должен продолжать работу на устаревшей реальности.

Required chain:

```
resume
→ REVALIDATING_REALITY
→ fresh secure read
→ new reality snapshot
→ continued professional execution
```

This is a core distinction between a **durable digital employee** and a simple **automation script**.

`RUN_RESUMED` is emitted only when the applied decision yields `REVALIDATING_REALITY`.

------------------------------------------------------------
POST-HITL TOOL OBSERVABILITY
------------------------------------------------------------

10.3D owns post-HITL secure-read tool observability under **`REALITY_REVALIDATION`**.

Same professional EOS-SEC tool as initial read:

| Constant | Tool name | Node | Stage |
|----------|-----------|------|-------|
| `TOOL_LOAD_SCOPE` | `load_constructor_scope` | `revalidate_reality` | `REALITY_REVALIDATION` |

Events:

- `TOOL_CALL_STARTED`
- `TOOL_CALL_COMPLETED`
- `TOOL_CALL_DENIED`

Failure distinction within `TOOL_CALL_DENIED`:

| Failure class | Event | EventStatus |
|---------------|-------|-------------|
| Security denial | `TOOL_CALL_DENIED` | `DENIED` |
| Controlled read / tool failure | `TOOL_CALL_DENIED` | `FAILED` |

This is **distinct** from initial `REALITY_READ` in 10.3C.

If `REALITY_REFRESH_STARTED` or `TOOL_CALL_STARTED` emission fails → fresh read is not executed (fail-closed).

------------------------------------------------------------
REFRESH SNAPSHOT ARTIFACT
------------------------------------------------------------

A successful fresh reality read creates a new `ConstructorRealityRead`.

- `ARTIFACT_CREATED` is emitted only for a genuinely new stable `read_id`
- No synthetic artifact IDs
- Safe metadata only
- No raw rows · No DataFrames · No full business payload · No secrets

If `ARTIFACT_CREATED` emission fails after professional artifact creation → business artifact is not rewritten/removed (unchanged 10.3B/10.3C policy).

------------------------------------------------------------
MULTI-WAIT IDENTITY
------------------------------------------------------------

**Same-wait replay:**

| Property | Value |
|----------|-------|
| Semantic key | `wait-1` |
| Replay behavior | **IDEMPOTENT_REPLAY** |

**Multiple real waits in one run:**

| Wait episode | `wait_ordinal` | Semantic key |
|--------------|----------------|--------------|
| First real wait | 1 | `wait-1` |
| Second real wait | 2 | `wait-2` |

Distinct across episodes: `interrupt_id`, `event_id`, `resume_n`.

This proves checkpoint replay of the same wait is **NOT** confused with a genuinely new Human Gate episode.

**Proof tests:**

- `test_wait_replay_is_idempotent`
- `test_multiple_real_waits_get_distinct_wait_identity` — proved two real waits inside the same run

Production code change required for multi-wait proof: **NO**<br>
Runtime bug found: **NO**

------------------------------------------------------------
10.3B TEST COMPATIBILITY FIX
------------------------------------------------------------

`tests/test_constructor_langgraph_stage_instrumentation.py` received a justified compatibility correction.

Pre-resume assertion now filters `event.stage_id in CORE_STAGES`.

Reason: HITL uses `HUMAN_GATE`, which is not in core stages. HITL wait events belong to 10.3D, not 10.3B.

| Check | Result |
|-------|--------|
| Assertions removed | **NO** |
| Tests disabled | **NO** |
| Expected stage semantics weakened | **NO** |

------------------------------------------------------------
RECORDER FAILURE POLICY
------------------------------------------------------------

Existing fail-closed policy (unchanged from 10.3B/10.3C):

- Recorder failure **propagates**
- Does **NOT** silently swallow
- Does **NOT** rewrite professional lifecycle to `FAILED`
- Does **NOT** invent `RUN_FAILED`
- Does **NOT** remove already-created business artifacts

Specific 10.3D gates:

| Failure point | Consequence |
|---------------|-------------|
| `HUMAN_WAIT_STARTED` emission fails | `interrupt()` not called |
| `HUMAN_DECISION_RECEIVED` emission fails | Resume command not applied |
| `REALITY_REFRESH_STARTED` / `TOOL_CALL_STARTED` emission fails | Fresh read not executed |

------------------------------------------------------------
DATA MINIMIZATION
------------------------------------------------------------

Human decisions are sensitive. Allowed safe metadata includes:

- `decision_id`
- `decision_type`
- `actor_type`
- `actor_id`
- `interrupt_id`
- `checkpoint_id`
- `reason_code`
- `wait_ordinal`
- `route`
- `severity`
- `status` / error codes

Do **NOT** log:

- human free-text comment
- parameters mapping
- scope body
- full interrupt payload
- raw reality rows
- evidence bodies
- credentials
- tokens
- `AgentExecutionContext`

No secret leakage / Никаких утечек секретов.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM
------------------------------------------------------------

После 10.3D цифровой сотрудник стал наблюдаемым не только во время обычного исполнения, но и в критическом цикле взаимодействия с человеком.

Теперь можно доказуемо увидеть:

```
агент столкнулся с исключением
→ остановился
→ запросил решение человека
→ получил решение
→ действительно возобновил работу
→ перечитал актуальную реальность
→ продолжил профессиональное исполнение
```

Это отличает **durable digital employee** / **долговечного цифрового сотрудника** от **one-time automation script** / **скрипта автоматизации**.

Conceptual chain now:

Run Control<br>
→ authorized runtime start boundary<br>
→ Runtime Instrumentation Foundation (10.3A)<br>
→ Core LangGraph Stage Wiring (10.3B)<br>
→ Tool / Artifact Runtime Instrumentation (10.3C)<br>
→ **HITL / Resume / Reality Refresh Runtime Instrumentation (10.3D)** ← this checkpoint<br>
→ Handoff / Completion Runtime Instrumentation (10.3E)

------------------------------------------------------------
PLACE IN OVERALL ARCHITECTURE
------------------------------------------------------------

Increment 10.3D sits between:

- **10.3C** Tool / Artifact Runtime Instrumentation (initial `REALITY_READ`, `CANDIDATE_ASSEMBLY`)
- **10.3E** Handoff / Completion Runtime Instrumentation

10.3D is thin runtime-boundary instrumentation only. No observability contract changes. No HITL professional logic changes.

------------------------------------------------------------
WHAT IS NOT DONE
------------------------------------------------------------

- NO `HANDOFF_CREATED` / `HANDOFF_PERSISTED` / `HANDOFF_PERSIST_FAILED` / `RUN_COMPLETED` (10.3E)
- NO labor/exception/handoff artifact observability
- NO `ConstructorManagedRuntimeLauncher`
- NO durable observability store (Increment 10.4)
- NO Query Port
- NO Control Room UI
- NO Supabase observability persistence
- Increment 10.3 overall is **NOT COMPLETE**
- Increment 10 overall is **NOT COMPLETE**

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.3D: **16 / 16 PASS**<br>
10.3B stage regression: **16 / 16 PASS**<br>
Constructor standard gate: **412 / 412 PASS**<br>
Observability + Run Control + EOS-SEC combined: **155 / 155 PASS**

**FULL POSTGRES DURABLE RESTART SUITE:** **ENVIRONMENT_BLOCKED**<br>
This is **NOT** classified as a 10.3D regression. Do **not** claim full postgres integration PASS.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE COMMIT:

- `0060e6509a036c77c8ff03d569a1727f82e4ded6`
- message: `feat(agents): instrument constructor hitl resume observability`

BRANCH: `wip/increment-10-agent-control-room`

PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**<br>
WORKTREE: **CLEAN**

------------------------------------------------------------
FILES
------------------------------------------------------------

Product:

- `agents/monthly_plan_constructor/langgraph_runtime.py`

Tests:

- `tests/test_constructor_langgraph_hitl_observability.py` (new)
- `tests/test_constructor_langgraph_stage_instrumentation.py` (compatibility fix)

FILE COUNT IN CODE COMMIT: **3**

NON-10.3D FILES IN COMMIT: **NO**

NEW DEPENDENCIES: **NONE**

**Not modified:** `hitl_resume.py`, `hitl_contracts.py`, `lifecycle.py`, observability contracts/recorder, Run Control, domain modules, handoff modules.

------------------------------------------------------------
WHERE WE ARE IN THE AGENT ROADMAP
------------------------------------------------------------

Constructor Agent Runtime v0.1:

[1]–[9] — **DONE**<br>
[10] Agent Control Room / Observability — **IN PROGRESS**

Increment 10 decomposition:

- 10.0 — Architecture Discovery — **DONE**
- 10.A0 — WIP branch prep — **DONE**
- 10.A1 — Formal Architecture Spec — **DONE**
- 10.1 — Agent-Neutral Observability Foundation — **DONE**
- 10.2 — Run Control — **DONE**
- 10.3A — Runtime Instrumentation Foundation — **DONE**
- 10.3B — Core LangGraph Stage Wiring — **DONE**
- 10.3C — Tool / Artifact Runtime Instrumentation — **DONE**
- 10.3D — HITL / Resume / Reality Refresh Runtime Instrumentation — **DONE** (this checkpoint)
- 10.3E — Handoff / Completion Runtime Instrumentation — **NEXT / NOT STARTED**
- 10.4 — Durable Observability Store — **NOT STARTED**

Progress: **9 / 10** (Increment 10 overall not complete; do not claim 10 / 10)

------------------------------------------------------------
ONE-LINE SUMMARY
------------------------------------------------------------

На этом этапе Execution OS добавил к Constructor LangGraph runtime структурированную observability вокруг durable HITL lifecycle — human wait, human decision, run resume, post-HITL reality refresh и fresh snapshot artifact — с доказанной multi-wait identity и без изменения профессиональной HITL-логики.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Increment 10.3E — Handoff / Completion Runtime Instrumentation.

Expected scope (brief only — not designed here):

10.3E will instrument:

```
handoff artifact creation
→ handoff persistence
→ persistence failure if any
→ successful completion of Constructor run
```

Expected events (deferred): `HANDOFF_CREATED`, `HANDOFF_PERSISTED`, `HANDOFF_PERSIST_FAILED`, `RUN_COMPLETED`.

Increment 10.3E **не** реализован в этом checkpoint.

---

============================================================
CHECKPOINT — 2026-09-02 — CONSTRUCTOR AGENT — INCREMENT 10.3E
HANDOFF / COMPLETION RUNTIME INSTRUMENTATION
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

Increment 10.3E completed the Constructor managed completion observability chain. **10.3A–E Runtime Instrumentation is DONE.** Increment 10 overall is **NOT COMPLETE**. Constructor progress remains **9 / 10** — do **not** claim 10 / 10.

------------------------------------------------------------
MANAGED COMPLETION CHAIN
------------------------------------------------------------

```
READY_FOR_HANDOFF
→ HANDOFF_CREATED
→ HANDOFF_PERSISTED
→ RUN_COMPLETED
```

**Law:** `READY_FOR_HANDOFF` ≠ `RUN_COMPLETED`.

| Status / Event | Meaning |
|----------------|---------|
| `READY_FOR_HANDOFF` | Professional result is ready for transfer — eligibility only |
| `HANDOFF_CREATED` | Valid `ConstructorHandoff` built with deterministic `handoff_id` — **not** persistence success |
| `HANDOFF_PERSISTED` | Persistence boundary accepted handoff as `CREATED` or `IDEMPOTENT_REPLAY` |
| `HANDOFF_PERSIST_FAILED` | Actual persistence/store operation failed |
| `RUN_COMPLETED` | Managed completion — only after `HANDOFF_PERSISTED` successfully recorded |

Legacy path (`handoff_store=None`): ends at `READY_FOR_HANDOFF` — **no** `RUN_COMPLETED`.

------------------------------------------------------------
HANDOFF RECIPIENT (unchanged contract)
------------------------------------------------------------

| Field | Value |
|-------|-------|
| `handoff_type` | `CONSTRUCTOR_TO_ADMISSION` |
| `source_agent` | `MONTHLY_PLAN_CONSTRUCTOR` |
| `target_role` | `MONTHLY_PLAN_ADMISSION_AGENT` |

Constructor transfers a structured professional result to the next digital role — not a local finish. Admission Agent consumption is **not** implemented yet.

------------------------------------------------------------
ARTIFACT OWNERSHIP
------------------------------------------------------------

**`ConstructorHandoff` does NOT emit `ARTIFACT_CREATED`.** Dedicated ownership: `HANDOFF_*` events only. Reason: avoid duplicate semantic representation of the same `handoff_id`.

------------------------------------------------------------
IDENTITY & REPLAY
------------------------------------------------------------

`handoff_id` is deterministic from `source_run_id` + `package_id` + `snapshot_id` + accepted contract coordinates. No synthetic observability UUID. Same semantic handoff replay → same `handoff_id` → **`IDEMPOTENT_REPLAY`**. Different package/snapshot → different handoff identity.

------------------------------------------------------------
BUSINESS TRUTH FIRST
------------------------------------------------------------

**Business truth > Telemetry.**

If persistence fails and recorder also fails while recording `HANDOFF_PERSIST_FAILED`: the **original persistence/store exception** remains the primary business failure; recorder failure stays chained/contextual. Business truth must **not** be erased by telemetry failure.

If persistence **already succeeded** but recorder fails on `HANDOFF_PERSISTED`: handoff remains persisted — do **not** rollback; do **not** emit `HANDOFF_PERSIST_FAILED`; do **not** emit `RUN_COMPLETED`; recorder failure propagates.

Recorder failure must **never** masquerade as persistence failure.

------------------------------------------------------------
FAILURE SEMANTICS (summary)
------------------------------------------------------------

| Case | Events |
|------|--------|
| Handoff build failure | No handoff events · no `RUN_COMPLETED` |
| Persistence failure | `HANDOFF_CREATED` · `HANDOFF_PERSIST_FAILED` · no `RUN_COMPLETED` |
| Recorder failure | Never `HANDOFF_PERSIST_FAILED` |
| ABORT / WAIT / FAILED | No `RUN_COMPLETED` |
| `handoff_store=None` | No `RUN_COMPLETED` |

------------------------------------------------------------
DATA MINIMIZATION
------------------------------------------------------------

Safe metadata only: `handoff_id`, `package_id`, `snapshot_id`, `schema_version`, `source_agent`, `target_role`, `persistence_status`, `payload_digest`, bounded summaries. No full handoff body · no candidate arrays · no scope body · no credentials · no tokens · no `AgentExecutionContext`. No secret leakage.

------------------------------------------------------------
FULL 10.3A–E RUNTIME TRACE
------------------------------------------------------------

Constructor now has an almost end-to-end observable runtime trace:

```
RUN → STAGE → TOOL → ARTIFACT
→ HUMAN WAIT → HUMAN DECISION → RUN RESUME → REALITY REFRESH
→ HANDOFF CREATED → HANDOFF PERSISTED → RUN COMPLETED
```

После завершения 10.3A–E цифровой сотрудник оставляет структурированный след практически по всему своему runtime-жизненному циклу: что делал, каким инструментом пользовался, какой результат создавал, когда остановился для решения человека, как возобновился, как перечитал актуальную реальность, как сформировал передачу следующей роли и когда действительно завершил свою ответственность.

Observability **RECORDS** execution truth. It does **NOT** become execution truth.

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.3E: **18 / 18 PASS** · 10.3A–D + handoff regression: **99 / 99 PASS** · Broader accepted gate: **566 PASS** · Failure-chain: **PASS** · Original persistence failure preserved: **YES** · Recorder failure chained: **YES**

Postgres durable restart: **ENVIRONMENT_BLOCKED** — not a 10.3E regression.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `1b7003ee067c94bbb6b75f9aa4fa16740d6f2f7f` · message: `feat(agents): instrument constructor handoff completion observability` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

FILES (2): `langgraph_runtime.py` · `test_constructor_langgraph_handoff_observability.py` · NON-10.3E FILES: **NO**

**Not modified:** handoff contracts/store, lifecycle, observability contracts, Run Control, HITL modules.

------------------------------------------------------------
REMAINING INCREMENT 10 SCOPE
------------------------------------------------------------

| Item | Status |
|------|--------|
| 10.4 Durable Observability Store | **NOT STARTED** |
| Query Port | **NOT STARTED** |
| Control Room UI | **NOT STARTED** |
| `ConstructorManagedRuntimeLauncher` | **NOT STARTED** |
| Supabase observability persistence | **NOT STARTED** |
| Labor / exception artifact observability | Not yet formally completed — separate decision required |

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Architecture sequencing review** for remaining Increment 10 scope. Do **not** automatically set NEXT = Control Room UI. Decide correct dependency order between Durable Observability Store · Query Port · Managed Runtime Launcher · Supabase persistence · Control Room UI **before** implementation. Do **not** start 10.4 in this checkpoint.

------------------------------------------------------------
PROFESSIONAL PASSPORT REMINDER
------------------------------------------------------------

After Constructor reaches full completion, create **Constructor Professional Passport v1.0** / **Профессиональный паспорт Constructor v1.0**. **Not** part of this checkpoint. Do **not** create the passport now.

---

============================================================
CHECKPOINT — 2026-09-02
OPERATIONAL TRUTH FIX
/ ЗАКРЫТИЕ МОДЕЛИ ОПЕРАЦИОННОЙ ИСТИНЫ
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE** (documentation + code)

**Purpose:** close AgentRun operational status truth gaps that blocked Increment 10.4 Durable Observability Store. **10.4 is NOT implemented in this checkpoint.**

------------------------------------------------------------
WHY THIS FIX WAS REQUIRED
------------------------------------------------------------

Before this fix, `AgentRun` operational truth was **not fully reconstructable** from immutable events:

- Run Control silently set `RUNNING` in memory after `launcher.launch()`
- no authoritative event represented `STARTING → RUNNING`
- `WAITING_FOR_HUMAN → RUNNING` had no explicit projection law
- terminal FAILED paths did not consistently emit `RUN_FAILED`
- human `ABORT_RUN` did not emit `RUN_ABORTED`

Therefore Durable Observability Store 10.4 was correctly **BLOCKED**.

------------------------------------------------------------
CORE ARCHITECTURE LAW
------------------------------------------------------------

**Projection must NEVER invent operational truth.**

- **Event log** = authoritative operational history
- **Projection** = materialized read/control state derived from accepted events
- No hidden process-local status may be treated as durable truth

------------------------------------------------------------
THREE PLANES / ТРИ ПЛОСКОСТИ
------------------------------------------------------------

| Plane | Scope |
|-------|-------|
| **Control plane** | request · authorization · mission binding · launch acceptance |
| **Runtime plane** | actual advancing · waiting · resume · runtime failure · abort · completion |
| **Professional plane** | Constructor lifecycle · candidate package · exceptions · labor norms · handoff readiness · professional failure/status |

These planes interact but must **not** be collapsed into one state model.

------------------------------------------------------------
RUNNING TRUTH LAW
------------------------------------------------------------

| Event / action | Operational meaning |
|----------------|---------------------|
| `RUN_STARTED` | Run Control initiating runtime handoff; `operational_status` remains **STARTING** |
| `launcher.launch()` success | accept/schedule only — **NOT RUNNING** |
| Run Control post-launch result | **STARTING** |
| `RUN_ADVANCING` | actual **RUNNING** — runtime-owned only |

------------------------------------------------------------
RUN_ADVANCING
------------------------------------------------------------

| Field | Value |
|-------|-------|
| **EventType** | `RUN_ADVANCING` (new) |
| **Owner** | Runtime / runtime instrumentation |
| **Meaning** | The authorized professional runtime has actually begun execution / Авторизованный профессиональный runtime фактически начал исполнение |
| **Emission seam** | actual entry into `bind_mission` graph node, **before** existing professional `_advance` logic |
| **NOT** | before `app.invoke` · launcher return · `STAGE_STARTED` inference |
| **Projection** | `RUN_ADVANCING → RUNNING` · `started_at` set on initial advancing event |
| **Identity** | `semantic_occurrence_key="start"`, `attempt_n=1`, `resume_n=0` · one per managed run · no second on HITL resume |

------------------------------------------------------------
LAUNCHER SEMANTICS
------------------------------------------------------------

`ManagedRuntimeLauncher.launch(...)` = accept/schedule authorized runtime execution in a decoupled execution context.

**NOT:** whole graph execution · proof of RUNNING · proof of completion.

`ConstructorManagedRuntimeLauncher` itself: **NOT IMPLEMENTED**.

------------------------------------------------------------
WAITING / RESUME TRUTH
------------------------------------------------------------

| Event | Projection |
|-------|------------|
| `HUMAN_WAIT_STARTED` | `WAITING_FOR_HUMAN` |
| `RUN_RESUMED` | `RUNNING` |

`RUN_RESUMED` is authoritative only after: human decision validated · resume command applied · `ABORT_RUN` excluded · runtime continues into reality revalidation.

No second `RUN_ADVANCING` on resume. `started_at` unchanged.

------------------------------------------------------------
ABORT TRUTH
------------------------------------------------------------

Human `ABORT_RUN`: `HUMAN_DECISION_RECEIVED` → abort validated/applied → `RUN_ABORTED`.

| Projection | |
|------------|--|
| `RUN_ABORTED` | `ABORTED` · `completed_at` set |

**Does NOT emit:** `RUN_RESUMED` · `RUN_FAILED`.

Professional lifecycle may still use `STATUS_FAILED` + `CODE_RUN_ABORTED_BY_HUMAN`. Operational **ABORTED** ≠ professional generic **FAILED**.

------------------------------------------------------------
FAILED TRUTH
------------------------------------------------------------

`RUN_FAILED` = Constructor professional/runtime responsibility ended in a **known terminal failure** that is **not** controlled human abort.

**Wired terminal paths:** (A) stage terminal lifecycle failure · (B) `bind_mission` terminal failure · (C) revalidation terminal failure · (D) handoff persistence terminal failure.

**Do NOT emit for:** observability failure · launcher outcome unknown · control-plane failure · `WAITING_FOR_HUMAN` · `ABORT_RUN` · generic `app.invoke` exception with unknown outcome.

**Plane separation:** `STAGE_FAILED` = stage fact · `RUN_FAILED` = terminal run fact. For terminal stage failure: `STAGE_FAILED → RUN_FAILED`. For non-terminal WAIT/recoverable route: `RUN_FAILED` only if lifecycle truly terminates `FAILED`.

------------------------------------------------------------
HANDOFF FAILURE CHAIN
------------------------------------------------------------

```
HANDOFF_CREATED → persistence attempt → HANDOFF_PERSIST_FAILED → RUN_FAILED → no RUN_COMPLETED → original persistence exception re-raised
```

**Business truth first / Бизнес-истина первична.** If recorder fails while recording `RUN_FAILED`: original persistence/store exception remains primary; recorder failure stays chained. Telemetry must not erase business failure.

------------------------------------------------------------
GENERIC EXCEPTION LAW
------------------------------------------------------------

Generic `app.invoke` exception does **NOT** automatically emit `RUN_FAILED`. Exception may represent observability failure · contract bug · infrastructure issue · unknown professional outcome.

------------------------------------------------------------
RETRYING · NON-PROJECTED OUTCOMES
------------------------------------------------------------

| Item | Status |
|------|--------|
| `OperationalStatus.RETRYING` | **DEFERRED** — executable retry path not wired; not blocking 10.4 |
| `LAUNCH_OUTCOME_UNKNOWN` · `CONTROL_PLANE_FAILURE` · `OBSERVABILITY_UNAVAILABLE` | **NOT** `AgentRun` operational statuses — control-plane/local failure outcomes; must **not** project to `FAILED` |

------------------------------------------------------------
FINAL OPERATIONAL TRUTH TABLE
------------------------------------------------------------

| Event | Operational status |
|-------|-------------------|
| `RUN_REQUESTED` | `REQUESTED` |
| `RUN_AUTHORIZATION_STARTED` / `RUN_AUTHORIZED` | `AUTHORIZING` |
| `RUN_DENIED` | `AUTHORIZATION_DENIED` |
| `MISSION_BOUND` / `RUN_STARTED` | `STARTING` |
| `RUN_ADVANCING` | `RUNNING` |
| `HUMAN_WAIT_STARTED` | `WAITING_FOR_HUMAN` |
| `RUN_RESUMED` | `RUNNING` |
| `RUN_FAILED` | `FAILED` |
| `RUN_ABORTED` | `ABORTED` |
| `RUN_COMPLETED` | `COMPLETED` |
| `RETRYING` | **DEFERRED** |

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted operational truth: **19 / 19 PASS** · Constructor standard: **116 / 116 PASS** · Observability + Run Control + EOS-SEC: **315 / 315 PASS** · Architecture drift: **NO**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `edab8d9d80531b1ab58d13864042fe1506538163` · message: `fix(agents): close constructor operational status truth gaps` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES** · WORKTREE: **CLEAN**

FILES (10): `agents/observability/contracts.py` · `agents/run_control/contracts.py` · `agents/run_control/service.py` · `agents/monthly_plan_constructor/runtime_instrumentation.py` · `agents/monthly_plan_constructor/langgraph_runtime.py` · `tests/test_run_control_service.py` · `tests/test_agent_observability_contracts.py` · `tests/test_constructor_langgraph_hitl_observability.py` · `tests/test_constructor_langgraph_handoff_observability.py` · `tests/test_constructor_langgraph_operational_truth.py`

------------------------------------------------------------
10.4 STATUS
------------------------------------------------------------

| Item | Status |
|------|--------|
| Increment 10.4 Durable Observability Store | **NOT IMPLEMENTED** |
| Architecture blocker | **RESOLVED** |

10.4 is architecturally **UNBLOCKED** because: `RUNNING` has authoritative runtime-owned event · WAITING exit has `RUN_RESUMED` mapping · terminal FAILED paths emit `RUN_FAILED` · human abort emits `RUN_ABORTED` · Run Control no longer silently creates `RUNNING` · projection engine no longer needs state inference.

------------------------------------------------------------
NEXT
------------------------------------------------------------

Return to **Increment 10.4 Durable Observability Store**. Before implementation: revalidate 10.4 preflight assumptions against this Operational Truth Fix. Update 10.4 design only where event/projection assumptions changed. Do **not** repeat the entire historical investigation.

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.4
DURABLE OBSERVABILITY STORE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** agent-neutral durable observability infrastructure behind the accepted `ObservabilityRecorder` interface. **10.5 is NOT implemented in this checkpoint.**

------------------------------------------------------------
DELIVERABLES
------------------------------------------------------------

Agent-neutral infrastructure (reusable by future digital employees):

| Component | Role |
|-----------|------|
| `ObservabilityStore` | Agent-neutral durable port |
| `InMemoryObservabilityStore` | Contract test double with full store semantics |
| `SqliteObservabilityStore` | File-backed SQLite durable backend |
| `StoreObservabilityRecorder` | Durable adapter implementing existing `ObservabilityRecorder` |
| `AgentRunProjectionChange` | Constrained typed projection delta |
| `project_agent_run_event(...)` | Pure EventType-driven projection engine |

No Constructor-specific store.

------------------------------------------------------------
ATOMICITY LAW
------------------------------------------------------------

```
EVENT_ACCEPTED  ⇔  AGENT_RUN_PROJECTION_UPDATED_TO_MATCH
```

For **NEW** events: event append + projection update + `projection_version` increment = **one atomic durable operation**. Any failure: **neither** event nor projection commits. No standalone authoritative event append without matching projection update for projected Class A truth.

------------------------------------------------------------
REPLAY-BEFORE-CAS LAW
------------------------------------------------------------

Frozen durable ordering inside store transaction:

1. Validate event · 2. Compute fingerprint · 3. Look up `event_id` **first**

| Case | Result |
|------|--------|
| Same `event_id` + same fingerprint | `IDEMPOTENT_REPLAY` — no CAS · no projection mutation · no version increment (even if later events advanced version) |
| Same `event_id` + different fingerprint | Fail-closed conflict |
| **New** `event_id` only | CAS on `expected_projection_version` · append · project · `projection_version += 1` |

------------------------------------------------------------
PROJECTION VERSION LAW
------------------------------------------------------------

| Case | `projection_version` |
|------|---------------------|
| `create_run` | Initial accepted value (normally `0`) |
| NEW accepted event | `+1` exactly once |
| `IDEMPOTENT_REPLAY` | Unchanged |
| Fingerprint conflict | Unchanged |
| CAS conflict | No write |

No last-write-wins.

------------------------------------------------------------
OPERATIONAL TRUTH (IMPLEMENTED PROJECTION)
------------------------------------------------------------

| Event | `operational_status` | Notes |
|-------|---------------------|-------|
| `RUN_REQUESTED` | `REQUESTED` | |
| `RUN_AUTHORIZATION_STARTED` / `RUN_AUTHORIZED` | `AUTHORIZING` | Structured auth refs only |
| `RUN_DENIED` | `AUTHORIZATION_DENIED` | `completed_at` |
| `MISSION_BOUND` / `RUN_STARTED` | `STARTING` | Launcher return ≠ RUNNING |
| `RUN_ADVANCING` | `RUNNING` | Runtime-owned; sets `started_at` if unset |
| `HUMAN_WAIT_STARTED` | `WAITING_FOR_HUMAN` | |
| `RUN_RESUMED` | `RUNNING` | `started_at` preserved; no second `RUN_ADVANCING` |
| `RUN_FAILED` | `FAILED` | `completed_at`; no free-form `detail.error_code` promotion |
| `RUN_ABORTED` | `ABORTED` | `completed_at`; ≠ `RUN_FAILED` |
| `RUN_COMPLETED` | `COMPLETED` | `completed_at` |

Conservative: no inference from `STAGE_*`, `TOOL_*`, `ARTIFACT_*`, `HANDOFF_*`, `REALITY_REFRESH_*`, titles, node names, or free-form detail.

------------------------------------------------------------
UNKNOWN RUN · CREATE_RUN · ORDERING · READS · SECURITY
------------------------------------------------------------

- **Unknown run:** `StoreObservabilityRecorder` fail-closed for unknown `run_id` — no auto-create; bootstrap belongs to Run Control
- **create_run:** Immutable identity comparison only; same identity = idempotent ack; different identity = fail-closed
- **Ordering:** Internal `append_sequence` (not `occurred_at` alone); replay creates no new sequence
- **Bounded reads:** `list_events` / `list_runs` are storage-oriented bounded reads — **not** Control Room read models (10.6 Query Port)
- **EOS-SEC:** Typed contracts only; pre-write serialization + bounds + secret scan; no arbitrary SQL API
- **Business truth first:** Store failure does not create `RUN_FAILED`; store must not emit events about its own failure

------------------------------------------------------------
SQLITE DURABILITY SCOPE
------------------------------------------------------------

**Proved:** object-reopen durability (store A writes → closes → store B opens same file → identical projection + events/order).

**NOT proved:** separate-process durability — that is **Increment 10.5**.

Product Supabase: **NOT** part of 10.4. Future Supabase must be an adapter behind the same `ObservabilityStore` port.

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.4: **31 / 31 PASS** (+ 22 store subtests memory/sqlite) · Combined gate: **298 / 298 PASS** (+ 46 subtests) · Observability + Run Control + Operational Truth + 10.3A–E: **PASS** · Architecture drift: **NO**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `163d7bc9096dd9fe47d7275064ff60d4721b57ca` · message: `feat(agents): add durable observability store` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

FILES (6): `store.py` · `projection.py` · `sqlite_store.py` · `durable_recorder.py` · `__init__.py` · `test_observability_durable_store.py`

Frozen unchanged: `recorder.py` · `contracts.py` · `run_control/**` · `monthly_plan_constructor/**`

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 10.5** — separate-process / restart durability proof. Do **not** start during this checkpoint.

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.5
SEPARATE-PROCESS DURABILITY PROOF
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** prove process-independent operational memory — durable `AgentRun` projection and immutable observability history survive Python process termination and are recoverable by another independent process. **ConstructorManagedRuntimeLauncher is NOT implemented in this checkpoint.**

------------------------------------------------------------
10.4 vs 10.5
------------------------------------------------------------

| Increment | Property proved |
|-----------|-----------------|
| **10.4** | SQLite **object-reopen** durability within one Python process |
| **10.5** | **Process-independent** operational memory — Process A may exit; Process B reconstructs identical durable truth |

------------------------------------------------------------
PROCESS A → PROCESS B PROOF
------------------------------------------------------------

**Process A** (independent OS-level Python subprocess · `sys.executable` · `shell=False`):

- Opens `SqliteObservabilityStore` on temp SQLite file
- Creates `AgentRun` · records 7 authoritative events · reaches `COMPLETED` · `projection_version = 7`
- Closes store · exits 0 · objects destroyed

**Process B** (NEW independent Python subprocess · **different PID**):

- Opens **same** SQLite file
- **Does NOT** call `create_run`
- Reconstructs existing `AgentRun` + immutable ordered event log · exits 0

Parent pytest orchestrates subprocesses only; no shared Python memory between A and B.

------------------------------------------------------------
DURABLE STATE PROVEN
------------------------------------------------------------

| Field | Value |
|-------|-------|
| `run_id` | `run-10-5-dur` |
| `operational_status` | `COMPLETED` |
| `projection_version` | **7** |
| `started_at` | `2026-09-02T14:00:03+00:00` |
| `completed_at` | `2026-09-02T14:00:06+00:00` |
| Event count | **7** |
| Event IDs | Same across processes |
| Event fingerprints | Same across processes (public `compute_observability_event_fingerprint`) |
| Event order | Same across processes (`list_events` public API) |

------------------------------------------------------------
REPLAY-AFTER-RESTART LAW
------------------------------------------------------------

Process B replays old `RUN_REQUESTED` written by Process A:

| Result | Value |
|--------|-------|
| Outcome | `IDEMPOTENT_REPLAY` |
| `projection_version` after replay | **7** (unchanged) |
| Event count after replay | **7** (unchanged) |

Replay-before-CAS law survives **full Python-process restart**, not only object reopen.

------------------------------------------------------------
PROCESS INDEPENDENCE LAW
------------------------------------------------------------

No Python object/state transferred between Process A and Process B. No shared: `AgentRun` object · `ObservabilityEvent` object · store instance · sqlite connection · in-memory cache.

Only durable filesystem artifacts: SQLite file (+ bounded verification JSON for comparison only — **not** used for `AgentRun` reconstruction).

------------------------------------------------------------
PARENT REOPEN
------------------------------------------------------------

After Process A and Process B both exited, parent pytest reopened same SQLite file. `AgentRun` and events remained readable and correct — final integrity confirmation.

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

No product credentials · no network · no Supabase · no `shell=True` · no business datasets · no prompt history · no `AgentExecutionContext` · no secret-bearing state. Synthetic bounded test metadata only.

------------------------------------------------------------
PRODUCTION SCOPE
------------------------------------------------------------

10.5 required **NO** production code changes.

| Item | Status |
|------|--------|
| File created | `tests/test_observability_process_durability.py` |
| SQLite schema | UNCHANGED |
| `ObservabilityStore` | UNCHANGED |
| Runtime | UNCHANGED |
| Run Control | UNCHANGED |

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.5: **1 / 1 PASS** · Combined observability gate: **203 / 203 PASS** (+ 43 subtests) · Operational Truth: **19 / 19 PASS** · 10.4 regression: **PASS** · Observability regression: **PASS** · Run Control regression: **PASS** · 10.3A–E regression: **PASS** · Architecture drift: **NO**

------------------------------------------------------------
PROGRAM MEANING
------------------------------------------------------------

**10.4** created durable operational memory. **10.5** proved this memory is independent of Python runtime process lifetime. Required before building a managed decoupled agent runtime.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `041cea0da21cc066ec42b0a6eea8fa4285f9bf00` · message: `test(agents): prove observability durability across processes` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
NEXT
------------------------------------------------------------

**ConstructorManagedRuntimeLauncher** — connect Run Control to real decoupled Constructor runtime execution. Contract: `launch(...)` = accept/schedule authorized runtime execution; **not** proof of `RUNNING`; **not** wait for whole graph completion. Actual `RUNNING` remains runtime-owned via `RUN_ADVANCING`.

Remaining accepted sequence: ConstructorManagedRuntimeLauncher → 10.6 AgentControlRoomQueryPort → 10.7 Control Room core → 10.8 HITL visualization → 10.9 Handoff/completion visualization → 10.10 full live-run proof

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
CONSTRUCTOR MANAGED RUNTIME LAUNCHER
LOCAL MANAGED RUNTIME BACKEND v0.1
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** first real execution-orchestration bridge — Run Control → authorized launch acceptance → decoupled Constructor runtime → LangGraph → runtime-owned `RUN_ADVANCING` → durable operational projection. **10.6 is NOT implemented in this checkpoint.**

------------------------------------------------------------
BRIDGE CREATED
------------------------------------------------------------

```
Run Control
  → authorized launch acceptance
  → ConstructorManagedRuntimeLauncher (thread backend v0.1)
  → run_constructor_langgraph(...)
  → bind_mission → RUN_ADVANCING
  → durable projection RUNNING
```

Execution orchestration — **not** UI behavior.

------------------------------------------------------------
EXECUTION MODEL LAW
------------------------------------------------------------

| Item | Value |
|------|-------|
| **Model** | **THREAD** — Local Managed Runtime Backend v0.1 |
| **Worker thread** | Non-daemon background thread |
| **Replaceable by** | subprocess worker · external worker · queue-backed worker · container worker · on-prem worker |
| **Without changing** | Run Control semantics · Constructor professional lifecycle · Observability contracts · future Control Room contracts |

------------------------------------------------------------
IMPORTANT LIMITATION — MEMORY vs EXECUTION
------------------------------------------------------------

| Concept | Status |
|---------|--------|
| **Process-independent MEMORY** | **PROVEN** (Increment 10.5) |
| **Process-independent EXECUTION** | **NOT YET PROVEN** |

Worker thread lives inside the host Python process. If the host process dies: worker execution dies. Durable operational memory survives; runtime execution itself does not. **Do not blur these two concepts.**

------------------------------------------------------------
RUN CONTROL DURABLE BOOTSTRAP
------------------------------------------------------------

Run Control now optionally receives `durable_store: ObservabilityStore | None`.

When configured:

```
build AgentRun → create_run(agent_run) → first Class A event (RUN_REQUESTED …)
```

`StoreObservabilityRecorder` still does **not** auto-create runs. Bootstrap failure: fail-closed via existing control-plane failure semantics. Legacy in-memory recorder path: **UNCHANGED**.

------------------------------------------------------------
LAUNCH ACCEPTANCE · RUNNING TRUTH · AUTHORIZATION
------------------------------------------------------------

| Law | Detail |
|-----|--------|
| **Protocol** | `ManagedRuntimeLauncher.launch(...) -> None` — **UNCHANGED** |
| **Meaning** | Accepted/scheduled for decoupled execution — **not** RUNNING · **not** COMPLETED · **not** graph finished |
| **Run Control result** | `STARTING` after successful launcher acceptance |
| **Launcher** | Does **not** emit `RUN_ADVANCING`; does **not** mutate `AgentRun` to RUNNING |
| **Runtime owner** | `bind_mission` entry → `RUN_ADVANCING` → durable projection `RUNNING` |
| **Authorization** | Same Run-Control-issued `AgentExecutionContext` in worker thread — **no re-issue**; `authorization_id` **preserved** |

------------------------------------------------------------
WORKER OBSERVABILITY · STREAMLIT · FAILURE
------------------------------------------------------------

- Worker opens **own** `SqliteObservabilityStore` on **same** SQLite file; builds local `StoreObservabilityRecorder`; **no** shared live connection/store object; `close()` in `finally`
- **Streamlit independence:** no `streamlit` · no `pages/**` · no `st.session_state` · headless execution **PASS**
- **Scheduling failure:** propagates → `LAUNCH_OUTCOME_UNKNOWN` / control-plane semantics
- **Unknown worker exception after acceptance:** does **not** fabricate `RUN_FAILED`; last durable truth remains authoritative
- **Known terminal paths:** runtime instrumentation emits `RUN_FAILED` / `RUN_ABORTED` / `RUN_COMPLETED`
- **No kill/stop API** — professional human abort remains separate HITL `RUN_ABORTED` semantics

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted launcher: **7 / 7 PASS** · Run Control: **30 / 30 PASS** · 10.4: **PASS** · 10.5: **PASS** · Operational Truth: **PASS** · 10.3A–E: **PASS** · Architecture drift: **NO** · Final runtime test state: **COMPLETED**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `4d3d683957c1d77cbdc27fab81904b83a98a360b` · message: `feat(agents): add constructor managed runtime launcher` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

FILES (4): `managed_launcher.py` · `run_control/service.py` · `test_constructor_managed_launcher.py` · `test_run_control_service.py`

Frozen unchanged: Constructor lifecycle/professional logic · ObservabilityStore contracts · LangGraph nodes

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 10.6** AgentControlRoomQueryPort — do **not** start during this checkpoint.

Remaining: 10.6 Query Port → 10.7 Control Room core → 10.8 HITL visualization → 10.9 Handoff/completion visualization → 10.10 full live-run proof

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.6
AGENT CONTROL ROOM QUERY PORT
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** safe read-model boundary — Durable Observability → `AgentControlRoomQueryPort` → future Control Room. **Not UI. Not persistence.** Converts durable operational truth into bounded safe immutable operator-facing DTOs. **10.7 is NOT implemented in this checkpoint.**

------------------------------------------------------------
CORE ARCHITECTURE LAW
------------------------------------------------------------

```
Control Room → AgentControlRoomQueryPort → ObservabilityStore
```

**Forbidden:** Control Room → raw SQLite · raw Supabase · raw `ObservabilityEvent.detail`. Future UI **must not** bypass Query Port.

------------------------------------------------------------
QUERY PORT SCOPE · PUBLIC API · STORE DEPENDENCY
------------------------------------------------------------

| Item | Law |
|------|-----|
| **Scope** | **AGENT-NEUTRAL** — no Constructor lifecycle · CandidatePackage · LaborNormResolver · Exception Engine · LangGraph · Streamlit · LLM |
| **Stage IDs** | Opaque strings — future agents (Admission · Constraint · Resource Capacity · Economic Evaluation · Management Decision) reuse same port |
| **Public API** | `list_runs(...)` · `get_run(run_id)` · `get_run_snapshot(run_id, ...)` — **read-only** |
| **No writes** | No start · resume · approve · abort · kill · append_event · update_run |
| **Dependency** | `ObservabilityStore` only — InMemory · SQLite · future Supabase adapter without UI contract change |

------------------------------------------------------------
IMMUTABLE DTO · BOUNDED READ HONESTY
------------------------------------------------------------

Returns **frozen/immutable DTOs** — never raw `AgentRun` · `ObservabilityEvent` · `ObservabilityStore` · SQLite connection · DB rows · SQL.

| Flag / field | Meaning |
|--------------|---------|
| `AgentRunListView.runs_complete` | Store `list_runs` is bounded **oldest-first** window — do **not** claim global newest runs when `False` |
| `AgentRunSnapshot.events_complete` | Store `list_events` is bounded **oldest-first** window — do **not** claim global recent events when `False` |
| **Timeline field** | `timeline_events` — **NOT** `recent_events` |

------------------------------------------------------------
DIRECT TRUTH vs DERIVED VIEW · RAW DETAIL LAW
------------------------------------------------------------

**Direct truth:** `AgentRun` + structured top-level event fields.

**Derived (deterministic, read-only, no LLM, no free-form inference):** stage view · HITL view · handoff view · timeline composition · completeness flags · derivation state.

**`ObservabilityEvent.detail`:** **NOT EXPOSED · NOT AUTHORITATIVE · NOT USED FOR OPERATOR TRUTH.** No derivation of status · stage state · handoff target/source · decision meaning · error meaning from free-form detail. **EOS-SEC law.**

------------------------------------------------------------
STAGE · HITL · HANDOFF DERIVATION LAWS
------------------------------------------------------------

**Stage correlation key:** `(stage_id, node_name, attempt_n, resume_n, artifact_id or "")` · processing: durable append order · contradiction: `INCONSISTENT` · truncation: `INCOMPLETE` · `current_stage` asserted only when event history sufficiently complete (`events_complete=True`). **`AgentRun.current_stage_id` / `current_node` not authoritative** — projection does not maintain them.

**HITL:** headline `waiting_for_human` from `AgentRun.operational_status == WAITING_FOR_HUMAN` · supporting correlation from structured events only (`HUMAN_WAIT_STARTED` · `HUMAN_DECISION_RECEIVED` · `RUN_RESUMED` · `RUN_ABORTED`) · no raw decision payload · no detail interpretation.

**Handoff:** structured `handoff_id` + `HANDOFF_CREATED` / `HANDOFF_PERSISTED` / `HANDOFF_PERSIST_FAILED` only · **no** `source_agent` / `target_role` / `candidate_count` from detail · no handoff artifact body.

------------------------------------------------------------
SECURITY · AUTH · EVENTUAL CONSISTENCY
------------------------------------------------------------

**EOS-SEC allowlist — not exposed:** `AgentExecutionContext` · authorization secrets · tokens · credentials · DSN · service_role · scope blobs · checkpoint/snapshot/package contents · CandidatePackage · raw handoff artifact · event fingerprints · append_sequence · SQL internals · prompt/model data · chain-of-thought.

**Allowed:** `AgentRun.safe_summary` · `AgentRun.safe_counts` · bounded secret-scanned event `title`.

**Auth/RBAC:** **DEFERRED** — 10.6 does not invent fake authorization; product user auth remains future control above/around port.

**Eventual consistency:** atomic multi-read snapshot **NOT REQUIRED** in 10.6 — `get_run()` + `list_events()` may observe slightly different live moments; bounded eventually-consistent polling; expose `projection_version` · `read_at` · `events_complete`; no streaming/websocket.

------------------------------------------------------------
TECHNICAL CHAIN · TEST / RELEASE GATES
------------------------------------------------------------

```
Run Control → ConstructorManagedRuntimeLauncher → Constructor LangGraph Runtime
  → Durable Observability → AgentControlRoomQueryPort → future Control Room UI
```

10.6 closes the **read-model boundary** — does **not** create operator UI.

Targeted 10.6: **21 / 21 PASS** · 10.4: **PASS** · 10.5: **PASS** · Operational Truth: **PASS** · Run Control: **PASS** · ConstructorManagedRuntimeLauncher: **PASS** · 10.3A–E: **PASS** · py_compile: **PASS** · InMemory: **PASS** · SQLite: **PASS** · EOS-SEC: **PASS** · Architecture drift: **NO**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `3542f9dfaa03abcd21f3818977b415659f635614` · message: `feat(agents): add control room query port` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

FILES (6): `control_room/__init__.py` · `dtos.py` · `errors.py` · `derivations.py` · `query_port.py` · `test_agent_control_room_query_port.py`

Existing production files modified: **NONE**

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 10.7** Control Room Core preflight — do **not** start during this checkpoint.

Remaining: 10.7 Control Room Core → 10.8 HITL visualization → 10.9 Handoff / Completion / Digital Organization visualization → 10.10 full live-run proof + regression + EOS-SEC

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.7
CONTROL ROOM CORE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** first real operator-facing surface for the digital workforce — observation only, not execution engine, not control plane. **10.8 is NOT implemented in this checkpoint.**

------------------------------------------------------------
CORE ARCHITECTURE LAW
------------------------------------------------------------

```
Operator → Streamlit Control Room → AgentControlRoomQueryPort → ObservabilityStore
```

**Observe-only:** no start · resume · approve · reject · abort · kill · restart · delete · handoff control · database write · Run Control actions · HITL decision controls.

**Query Port law:** Control Room reads operational truth **ONLY** through `AgentControlRoomQueryPort` (`list_runs(...)` · `get_run_snapshot(...)`).

**Forbidden bypass:** Control Room → `SqliteObservabilityStore` directly · `sqlite3` · Supabase observability tables directly · raw `ObservabilityEvent`. Query Port bypass: **FORBIDDEN**.

------------------------------------------------------------
CORE PRODUCT MEANING
------------------------------------------------------------

For the first time an operator can observe:

- managed agent runs · operational status · project · month · mission · timestamps · projection version
- current stage when deterministically known · stage history · available event timeline
- completeness warnings · derivation warnings

**Without accessing:** runtime internals · raw SQLite · raw `ObservabilityEvent.detail` · Constructor professional logic.

------------------------------------------------------------
CONTROL ROOM FACTORY · OBSERVABILITY PATH LAW
------------------------------------------------------------

`agents/control_room/factory.py` — headless composition root.

| Does | Does NOT |
|------|----------|
| resolve observability configuration | import Streamlit |
| construct `SqliteObservabilityStore` | write runs / append events |
| construct `AgentControlRoomQueryPort` | start agents |
| return Query Port | know Constructor professional logic |
| | expose path to page |

**Production requires:** `AGENT_OBSERVABILITY_DB_PATH` · missing config: **FAIL CLOSED** · nonexistent configured file: **FAIL CLOSED** · ghost database auto-creation: **FORBIDDEN**.

**No false reality:** Control Room must never silently create an empty observability database and present it as operational reality. If durable truth is unavailable → UI reports observability unavailable/not configured. No synthetic empty truth.

**10.7 distinction:** establishes `AGENT_OBSERVABILITY_DB_PATH` as Control Room configuration convention. Does **NOT** yet prove Run Control + Launcher + Control Room all use the same production observability path — that full same-file end-to-end proof belongs to **10.10**.

------------------------------------------------------------
STREAMLIT RESOURCE LAW · PAGE SCOPE
------------------------------------------------------------

`st.cache_resource` — page-side composition wrapper only; caches Query Port/store resource for Streamlit process lifetime. Query data: **NOT cached** — every rerun reads current bounded durable truth through Query Port.

**Page:** `pages/53_AI_Центр_управления_агентами.py` · user-facing language: **Russian** · navigation: `▌ Контур агентной оркестрации` → **Центр управления агентами** · layout: wide · two-pane · operator-oriented.

**Core UX sections:** filters · available run list · selected run · operational status · project/month/mission · timestamps · current stage · stage history · available event window · completeness warnings · derivation warnings. No raw technical dump.

**Filters:** Агент · Проект · Месяц · Статус — values from bounded Query Port data and stable operational status codes only. No SQL-like filter · no raw DB lookup.

------------------------------------------------------------
BOUNDED-READ HONESTY · STAGE TRUTH
------------------------------------------------------------

| Flag | UI law |
|------|--------|
| `runs_complete=False` | explicit warning — only bounded sample visible; do **not** claim all agents / all runs / all active workers / complete fleet |
| `events_complete=False` | explicit warning — only part of event history visible; do **not** claim latest events globally |

**Timeline title:** **Доступное окно событий** — **NOT** «Последние события».

**Stage truth:** UI does **NOT** derive current stage — consumes `snapshot.stage` from Query Port. `INCOMPLETE` → warning only · `INCONSISTENT` → warning only · UI never guesses current stage · no reconstruction from timeline.

------------------------------------------------------------
HITL / HANDOFF BOUNDARIES
------------------------------------------------------------

**10.7 HITL:** when `operational_status == WAITING_FOR_HUMAN` — headline only: **Ожидает решения человека**. Does **NOT** display: decision form · approval/rejection · interrupt drilldown · resume action · decision payload. Dedicated HITL visualization: **10.8**.

**10.7 Handoff:** does **NOT** include handoff organization graph · recipient visualization · artifact drilldown · digital organization graph. Rich handoff/completion visualization: **10.9**.

------------------------------------------------------------
PRESENTATION MODULE · SAFE SUMMARY / COUNTS
------------------------------------------------------------

`agents/control_room/presentation.py` — presentation semantics only: Russian operational status mapping · stage state mapping · event labels · visual category · Moscow timestamp formatting · short run identifier formatting · safe fallback for unknown codes.

**No:** Streamlit · database · Query Port reads · Constructor logic · business truth mutation.

**NOT DISPLAYED in 10.7:** `AgentRun.safe_summary` · `AgentRun.safe_counts` — keep Control Room Core minimal; avoid turning generic dictionaries into uncontrolled presentation contract. DTO capability remains for future explicit design.

------------------------------------------------------------
TIME / IDENTIFIERS · ERROR HANDLING
------------------------------------------------------------

**Timestamps:** source UTC-aware · operator display Europe/Moscow · `DD.MM.YYYY HH:MM` · suffix **МСК**.

**Run identity:** full `run_id` = internal selection identity · list = short display form · full `run_id` in technical identifier area only. No authorization/security ids shown.

**Safe UI errors:** missing/unavailable observability · run not found · query blocker · unexpected error — all operator-safe. **No:** traceback · SQLite path · raw exception text · environment dump.

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

Control Room does **NOT** render: raw `event.detail` · `AgentExecutionContext` · `authorization_id` · tokens · credentials · DSN · service_role · scope blobs · CandidatePackage · package/snapshot blobs · handoff artifact · event fingerprints · append_sequence · raw DB rows · prompt/model content · chain-of-thought. No unrestricted DTO dump · no unsafe operational HTML.

------------------------------------------------------------
TECHNICAL CHAIN · PROCESS-INDEPENDENCE
------------------------------------------------------------

```
Run Control → ConstructorManagedRuntimeLauncher → Constructor LangGraph Runtime
  → Durable Observability → AgentControlRoomQueryPort → Control Room Core
```

First complete path from managed digital employee execution to safe operator visibility.

**Process-independent memory:** **PROVEN** · **Process-independent execution:** **NOT PROVEN** — Control Room does not change this. Current Constructor worker: **THREAD** inside host Python process.

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

Targeted 10.7: **26 / 26 PASS** · 10.6 regression: **21 / 21 PASS** · Launcher: **PASS** · Run Control: **PASS** · 10.4: **PASS** · 10.5: **PASS** · Operational Truth: **PASS** · 10.3A–E: **PASS** · EOS-SEC: **PASS** · Architecture drift: **NO** · Factory SQLite smoke: **PASS**

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `9a7eeed931a40dc6dd8fa615979c40675a057b6c` · message: `feat(agents): add control room core` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

FILES (7): `app.py` · `pages/53_AI_Центр_управления_агентами.py` · `agents/control_room/factory.py` · `agents/control_room/presentation.py` · `tests/test_control_room_presentation.py` · `tests/test_control_room_factory.py` · `tests/test_control_room_page_guards.py`

Query Port / Observability / Run Control / Launcher / Constructor runtime: **unchanged in this commit**

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 10.8** State-of-the-Art HITL Architecture Gate — do **not** start before this checkpoint is committed.

10.8 gate must compare current leading agent/multi-agent HITL architecture patterns and define Execution OS Human Decision Surface:

```
Human Wait → wait identity → required professional decision → evidence/context
  → required authority → human decision → decision provenance
  → controlled resume → reality refresh → post-decision consequence
```

Remaining: 10.8 HITL Architecture Gate + HITL visualization → 10.9 Handoff / Completion / Digital Organization visualization → 10.10 full live-run proof + regression + EOS-SEC + final documentation

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.8A
STRUCTURED HITL READ CONTRACT
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** agent-neutral structured observability contract for Human Decision semantics — read/observability increment only. **10.8B is NOT implemented in this checkpoint.**

------------------------------------------------------------
BEFORE / AFTER
------------------------------------------------------------

**Before 10.8A:** Control Room could prove a Human Wait existed · wait identity · decision identity · resume/abort chronology — but professional decision semantics lived inside `ConstructorHumanDecisionRequest` · `ConstructorResumeCommand` · `event.detail` and were **not** safely available through Query Port.

**After 10.8A:** professional Human Decision truth is available as typed structured observability through durable event subcontracts and Query Port read models.

**Product meaning (RU):** Before — «Цифровой сотрудник ожидает решения человека.» After — architecture can safely support: why autonomy stopped · what decision codes are allowed · which evidence references exist · what decision was made · who submitted it · which wait it belonged to · what happened after the decision — **without** reading raw `event.detail`. Foundation for **Professional Human Decision Surface**.

------------------------------------------------------------
ARCHITECTURE CHAIN
------------------------------------------------------------

```
ConstructorHumanDecisionRequest
  → runtime instrumentation mapping
  → HumanDecisionRequestObservabilityContext
  → Durable Observability
  → AgentControlRoomQueryPort
  → HumanDecisionRequestView
```

```
ConstructorResumeCommand
  → runtime instrumentation mapping
  → HumanDecisionRecordObservabilityContext
  → Durable Observability
  → AgentControlRoomQueryPort
  → HumanDecisionRecordView
```

```
request + decision + consequence
  → AgentHumanDecisionSurfaceView
  (via AgentRunSnapshot.human_decision_surface)
```

------------------------------------------------------------
CORE ARCHITECTURE LAW
------------------------------------------------------------

Human Decision semantics are now:

| Property | Status |
|----------|--------|
| STRUCTURED | **YES** |
| TYPED | **YES** |
| AGENT-NEUTRAL | **YES** |
| DURABLE | **YES** |
| OBSERVABLE | **YES** |

They are **NOT:** free-form detail · LLM interpretation · UI inference · Constructor-specific Query Port logic.

------------------------------------------------------------
TYPED HITL SUBCONTRACT LAW
------------------------------------------------------------

**Schema approach:** `TYPED_HITL_SUBCONTRACT`

`ObservabilityEvent` keeps root correlation fields: `run_id` · `agent_code` · `interrupt_id` · `decision_id` · `resume_n` · `stage_id` · `mission_id`

Professional semantics grouped into:

- `HumanDecisionRequestObservabilityContext`
- `HumanDecisionRecordObservabilityContext`

Avoids root event field explosion.

------------------------------------------------------------
HUMAN DECISION REQUEST CONTRACT
------------------------------------------------------------

**Schema version:** `human_decision_request.v0.1`

| Field | Rule |
|-------|------|
| `reason_code` | opaque professional code |
| `human_readable_reason` | bounded safe plain text |
| `allowed_decisions` | bounded generic decision codes |
| `evidence_refs` | stable references only |

**Forbidden in contract:** artifact bodies · raw scope · arbitrary dict · Constructor enums · `required_decision_type` · route · severity · authority · scope body.

------------------------------------------------------------
HUMAN DECISION RECORD CONTRACT
------------------------------------------------------------

**Schema version:** `human_decision_record.v0.1`

| Field | Rule |
|-------|------|
| `decision_code` | opaque generic code |
| `actor_id` | bounded identifier |
| `actor_type` | bounded category |

**Law:** actor observed **≠** actor authorized. System records who submitted a decision; 10.8A does **NOT** prove authority.

------------------------------------------------------------
REQUIRED AUTHORITY LAW
------------------------------------------------------------

| Topic | Status |
|-------|--------|
| Required Authority | **NOT MODELED** |
| Authority enforcement | **NOT IMPLEMENTED** |

10.8A does **NOT** add: `required_role` · `required_authority` · `authorized=True` · permission claims. Future UI must remain honest (`authority_modeled=False`).

------------------------------------------------------------
REQUIRED DECISION TYPE · ROUTE · SEVERITY LAW
------------------------------------------------------------

**`required_decision_type`:** **NOT** promoted into generic contract. First allowed decision is **not** semantically equivalent to «the required decision». Generic professional surface uses `reason_code` + `allowed_decisions` as authoritative truth.

**`route` · `severity`:** remain Constructor Exception Engine concepts. **NOT** promoted into generic Human Decision observability.

------------------------------------------------------------
DETAIL BAN · LEGACY COMPATIBILITY
------------------------------------------------------------

**Strong law:** `ObservabilityEvent.detail` remains **NON-AUTHORITATIVE**.

Query Port must **NEVER** derive from detail: `reason_code` · `decision_code` · `allowed_decisions` · `evidence_refs` · actor identity · professional HITL meaning.

Legacy events missing typed subcontracts → **`INCOMPLETE`** — never reconstructed from detail.

**`allow_legacy_missing_hitl_subcontracts`:** **NARROW** compatibility mechanism.

| Usage | Rule |
|-------|------|
| Production | trusted persistence deserialization only (`_observability_event_from_dict`) |
| New runtime events | **FAIL CLOSED** |
| Runtime bypass | **FORBIDDEN** |
| Query Port invention | **FORBIDDEN** |

------------------------------------------------------------
EVENT OWNERSHIP · FINGERPRINT LAW
------------------------------------------------------------

| EventType | HITL subcontract |
|-----------|------------------|
| `HUMAN_WAIT_STARTED` | structured **request** context required (new events) |
| `HUMAN_DECISION_RECEIVED` | structured **decision record** required |
| `RUN_ABORTED` (HITL decision abort) | structured **decision record** when `decision_id` present |
| `RUN_RESUMED` | correlation only — no duplicate record |
| `REALITY_REFRESH_*` | consequence chronology only |

New HITL structured semantics participate in full event fingerprint:

- same `event_id` + identical structured semantics → **IDEMPOTENT_REPLAY**
- same `event_id` + changed reason/options/evidence/decision/actor → **EVENT CONFLICT**

No event identity redesign.

------------------------------------------------------------
QUERY PORT HUMAN DECISION SURFACE
------------------------------------------------------------

Added agent-neutral views:

- `HumanDecisionRequestView`
- `HumanDecisionRecordView`
- `HumanDecisionConsequenceView`
- `AgentHumanDecisionSurfaceView`

`AgentRunSnapshot` exposes: `human_decision_surface`

**No** raw subcontract objects returned · **no** Constructor types · **no** write API.

Public Query Port methods **unchanged:** `list_runs` · `get_run` · `get_run_snapshot`

------------------------------------------------------------
CONSEQUENCE · MULTI-WAIT · EVIDENCE LAW
------------------------------------------------------------

**Consequence:** composed only from structured correlation — run identity · interrupt identity · decision identity · `resume_n` · durable event order. **No** timestamp-proximity causality · **no** free-form interpretation.

May prove when structurally supported: Human Wait → Human Decision → Resume/Abort → Reality Refresh → downstream stages/completion.

**Multi-wait:** WAIT-1 and WAIT-2 remain distinct via `interrupt_id` · `resume_n` · `decision_id` · event correlation. No cross-association. Same-wait replay: idempotent.

**Evidence:** `evidence_refs` = references/IDs only. 10.8A does **NOT** dereference evidence · load artifact bodies · load business rows · load checkpoint content · expose CandidatePackage. Future UI may show reference existence/count without exposing underlying bodies.

------------------------------------------------------------
RUNTIME INSTRUMENTATION · WRITE PATH FREEZE
------------------------------------------------------------

Runtime instrumentation reads already-typed professional contracts at emission time:

| Emit site | Source |
|-----------|--------|
| `HUMAN_WAIT_STARTED` | `ConstructorHumanDecisionRequest` → typed request context |
| `HUMAN_DECISION_RECEIVED` / HITL abort | `ConstructorResumeCommand` → typed decision record |

**No** post-fact parsing · **no** detail parsing.

**10.8A did NOT change:** `ConstructorResumeCommand` · decision validation · stale-wait protection · `expected_checkpoint_id` · run/mission/interrupt validation · `apply_constructor_resume_command` · LangGraph `Command(resume=...)` · HITL store semantics · reality refresh semantics.

**Reality refresh (unchanged):** Human Decision → `RUN_RESUMED` → `REALITY_REFRESH_STARTED` → fresh secure read → `REALITY_REFRESH_COMPLETED` → professional execution continues.

------------------------------------------------------------
SQL / DURABILITY · SECURITY / EOS-SEC
------------------------------------------------------------

**SQL migration:** **NO** — observability events persist as JSON `event_payload`. Old payloads without typed HITL subcontracts remain readable. SQLite durability contract unchanged.

**Structured fields limited to:** professional codes · bounded plain-text reason · decision codes · evidence IDs · actor identity/type.

**Still forbidden:** raw detail · checkpoint body · `AgentExecutionContext` · authorization secrets · tokens · credentials · tool args · scope body · CandidatePackage · business data rows · prompt · model output · chain-of-thought. **No LLM** in decision truth path.

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

| Gate | Result |
|------|--------|
| Targeted 10.8A (initial) | **23 / 23 PASS** |
| Targeted 10.8A (final recheck) | **76 / 76 PASS** + 17 subtests |
| Observability | **PASS** |
| Query Port | **PASS** |
| HITL observability | **PASS** |
| HITL resume | **PASS** |
| 10.4 | **PASS** |
| 10.5 | **PASS** |
| 10.7 | **PASS** |
| EOS-SEC | **PASS** |
| Architecture drift | **NO** |

**DURABLE_RESTART_REGRESSION:** **ENVIRONMENT_BLOCKED_NOT_REGRESSION**

| Factor | Detail |
|--------|--------|
| Docker CLI | unavailable on current machine |
| Disposable PostgreSQL | expected at `127.0.0.1:55432` — unavailable |
| Repository | metadata for disposable test environment exists; **no** authoritative executable start command |
| psycopg | declared in `requirements.txt` · already installed in project `.venv` |
| Code failure observed | **NO** |

**Do NOT interpret as PASS or FAIL** — exact accepted status: **ENVIRONMENT_BLOCKED_NOT_REGRESSION**.

------------------------------------------------------------
DIGITAL WORKFORCE OBSERVABILITY
------------------------------------------------------------

10.8A is a foundational part of **Digital Workforce Execution Observability**. Enables future operator UI to represent Human Decision inside the actual execution trajectory of a digital employee. **Not** merely an approval-widget contract.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `8d1e8d5f13a95e31be2ca84aa2c0de90c98d077b` · message: `feat(agents): add structured hitl read contract` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES** · worktree after code commit: **CLEAN**

FILES (14): `agents/observability/contracts.py` · `agents/observability/store.py` · `agents/monthly_plan_constructor/runtime_instrumentation.py` · `agents/monthly_plan_constructor/langgraph_runtime.py` · `agents/control_room/dtos.py` · `agents/control_room/derivations.py` · `agents/control_room/query_port.py` · `tests/test_human_decision_observability_read_contract.py` · `tests/test_agent_observability_contracts.py` · `tests/test_agent_control_room_query_port.py` · `tests/test_constructor_langgraph_hitl_observability.py` · `tests/test_control_room_page_guards.py` · `tests/test_observability_durable_store.py` · `tests/test_observability_process_durability.py`

UI / Run Control / HITL write path / `hitl_contracts` / `hitl_resume` / projection / sqlite DDL: **unchanged**

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 10.8B** Professional HITL / Live Agent Execution Visualization preflight — do **not** start before this checkpoint is committed.

10.8B must **NOT** be reduced to one «Approval» card. Target visualization must integrate: agent run header · professional execution stages · stage status · stage duration · what agent did · tools used · outputs/artifacts · Human Decision within execution path · decision consequence · reality refresh · downstream continuation · forensic timeline.

World-class agent observability patterns = minimum design baseline. Execution OS adds: professional digital work · physical execution semantics · Human Decision Surface · evidence · reality refresh · post-decision consequence · handoff · governance.

Remaining: **10.8B** Professional HITL / Live Agent Execution Visualization → **10.9** Handoff / Completion / Digital Organization Visualization → **10.10** full live-run proof + regressions + EOS-SEC + final docs

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.8B
PROFESSIONAL HITL /
LIVE AGENT EXECUTION VISUALIZATION
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** first operator-facing **Professional Execution Path** — observe-only digital workforce execution visualization. Control Room now represents the observable **professional work** of a digital employee, not merely runtime status and raw events.

------------------------------------------------------------
BEFORE / AFTER — PRODUCT MILESTONE
------------------------------------------------------------

**Before 10.8B** operator mainly saw:

- run status
- current stage
- stage history table
- bounded event timeline
- HITL headline only

**After 10.8B** operator can follow:

Mission → Professional Execution Step → Tool usage → Artifact creation → Human Decision → Resume / Abort → Reality Refresh → Downstream continuation → Audit trace

**Product meaning:** 10.8B changes the Control Room from a runtime monitoring page toward an **operational digital workforce console**. Operator can observe: what professional stage was executed · which safe tool was used · which safe artifact appeared · where autonomy stopped · what human decision occurred · whether reality was refreshed · where execution continued — **without** reading raw events or developer internals.

This is a key milestone toward **DIGITAL WORKFORCE EXECUTION OBSERVABILITY**.

**Definition (observable digital labor must answer):** WHAT mission was received · WHAT professional work was performed · WHAT safe tools were used · WHAT business artifact/result was produced · WHERE autonomy stopped · WHAT human decision occurred · WHAT happened after the decision · WHERE work moved next — while preserving deterministic truth · security · auditability · human responsibility.

------------------------------------------------------------
ARCHITECTURE CHAIN
------------------------------------------------------------

```
Durable structured events
  → AgentControlRoomQueryPort.get_run_snapshot()
  → AgentProfessionalExecutionPathView
  → ProfessionalExecutionStepView
  → Streamlit Control Room (pages/53)
```

```
AgentHumanDecisionSurfaceView
  → embedded into professional execution path at HUMAN_GATE
  (not detached headline only)
```

**No** direct persistence/UI bypass · **no** SqliteObservabilityStore / Supabase / checkpoint / HITL store from page · **no** Constructor imports in `agents/control_room/**`.

Public Query Port methods **unchanged:** `list_runs` · `get_run` · `get_run_snapshot`

------------------------------------------------------------
PROFESSIONAL EXECUTION PATH LAW
------------------------------------------------------------

Professional Execution Path is derived from **ACTUAL DURABLE EVENT ORDER**.

It is **NOT** generated from:

- catalog sequence alone
- hardcoded Constructor flow
- `event.detail`
- free-form narrative
- LLM interpretation

Catalog may supply labels; **observed event order** supplies execution truth.

The path is **not** equivalent to raw LangGraph nodes.

------------------------------------------------------------
AGENT-NEUTRAL READ MODEL
------------------------------------------------------------

New agent-neutral read concepts (frozen DTOs in `agents/control_room/dtos.py`):

| DTO | Role |
|-----|------|
| `ProfessionalExecutionStepView` | one step in professional execution path |
| `StageToolExecutionView` | safe tool identity + status + correlation |
| `StageArtifactView` | safe artifact type/id + correlation |
| `AgentProfessionalExecutionPathView` | full path on `AgentRunSnapshot.professional_execution_path` |

**No** Constructor-specific types/enums/imports inside `agents/control_room`.

Supported professional step kinds:

| Kind | Source |
|------|--------|
| `STAGE` | `STAGE_STARTED` / `STAGE_COMPLETED` / `STAGE_FAILED` |
| `HUMAN_DECISION` | structured HITL (`HUMAN_WAIT_STARTED` + 10.8A surface) |
| `REALITY_REFRESH` | `REALITY_REFRESH_STARTED` / `REALITY_REFRESH_COMPLETED` |
| `HANDOFF_MARKER` | `HANDOFF_CREATED` / persist events where structurally available |

------------------------------------------------------------
PROFESSIONAL STAGE VISIBILITY
------------------------------------------------------------

Stage presentation exposes when structurally proven:

- stage identity (`stage_id`)
- professional Russian label (deterministic mapping)
- status (`COMPLETED` · `RUNNING` · `WAITING_FOR_HUMAN` · `FAILED` · `INCOMPLETE` · `INCONSISTENT`)
- start time · completion time · derived duration
- attempt · resume episode where useful

**No** fake duration for incomplete/inconsistent occurrences.

**Run status vs stage status remain separate truths.** Example: `RUNNING` + `REALITY_REVALIDATION` or `WAITING_FOR_HUMAN` + `HUMAN_GATE`. No conflation.

------------------------------------------------------------
TOOL VISIBILITY
------------------------------------------------------------

Tools correlated to professional steps using structured observability fields (`stage_id` · `attempt_n` · `resume_n` · `tool_name` · event order).

Control Room may show: tool identity/name (presentation RU mapping optional).

**Must NOT expose:** tool arguments · tool raw output · tool credentials · `AgentExecutionContext` · arbitrary tool payload.

Tools = **safe references only**.

------------------------------------------------------------
ARTIFACT VISIBILITY
------------------------------------------------------------

Artifacts correlated using structured: `artifact_type` · `artifact_id` · `stage_id` · `resume_n` · event order.

UI may show artifact identity/type. **Artifact body forbidden.**

**No:** CandidatePackage body · snapshot body · business data rows · checkpoint payload.

Output may be shown when artifact correlation proves it. **Explicit typed Stage Input / Output Contract: DEFERRED** — 10.8B does **NOT** infer professional input from architecture knowledge.

------------------------------------------------------------
TYPED STAGE METRICS — DEFERRED
------------------------------------------------------------

**Typed Stage Metrics: DEFERRED.**

10.8B does **NOT** claim metrics such as: `candidate_count` · `validated_count` · `unresolved_count` etc. when they only exist in `event.detail`.

Visualization must **never fabricate** professional metrics from non-authoritative payload.

Future **Professional Observability v0.2** may introduce typed stage metrics.

------------------------------------------------------------
HUMAN DECISION EMBEDDED
------------------------------------------------------------

Human Decision is now **embedded inside** the professional execution path at `HUMAN_GATE` — no longer merely a detached status headline.

Where structured 10.8A data exists, operator may see:

- wait ordinal
- `reason_code` / `human_readable_reason`
- `allowed_decisions`
- evidence reference count / IDs (expander)
- `decision_code`
- `actor_id` · `actor_type`
- decision time
- post-decision consequence

**No** write controls · **no** approve/reject/resume/abort buttons.

Legacy events without structured request context → safe message: professional wait context unavailable — **never** reconstructed from detail.

------------------------------------------------------------
AUTHORITY HONESTY
------------------------------------------------------------

| Topic | Status |
|-------|--------|
| Authority modeled | **NO** (`authority_modeled=False`) |

Control Room may say: «Решение отправил …»

Control Room may **NOT** claim: «Уполномоченное лицо» · «Решение авторизовано» · «Полномочия подтверждены»

**Law:** actor observed **≠** actor authorized.

------------------------------------------------------------
MULTI-WAIT LAW
------------------------------------------------------------

Multiple real Human Wait episodes displayed **separately**.

Example chain:

WAIT-1 → decision → resume → reality refresh → execution → WAIT-2

**No** cross-association. Correlation remains structural: `interrupt_id` · `decision_id` · `resume_n` · durable event order.

------------------------------------------------------------
REALITY REFRESH VISIBILITY
------------------------------------------------------------

Reality Refresh is now a **first-class visible execution concept**.

When structured events prove it, operator sees:

decision received → execution resumed → production reality refresh started → production reality refresh completed → execution continued

**Do NOT** claim what business data changed unless typed truth exists.

This is a key Execution OS differentiator.

------------------------------------------------------------
POST-DECISION CONSEQUENCE
------------------------------------------------------------

Post-decision consequence visible using **structured correlation only** — **no** timestamp-proximity causality.

Possible observed chain when proven:

Human Decision → `RUN_RESUMED` / `RUN_ABORTED` → `REALITY_REFRESH` → downstream stage → completion/handoff

Only structurally proven links may be presented.

------------------------------------------------------------
RUSSIAN PROFESSIONAL PRESENTATION
------------------------------------------------------------

Deterministic Russian mappings in `agents/control_room/presentation.py` — **no** LLM-generated labels.

| `stage_id` | RU label |
|------------|----------|
| `AUTHORIZATION` | Проверка допуска |
| `MISSION_BINDING` | Привязка миссии |
| `REALITY_READ` | Чтение производственной реальности |
| `CANDIDATE_ASSEMBLY` | Формирование пакета кандидатов |
| `LABOR_NORM_RESOLUTION` | Проверка норм труда |
| `EXCEPTION_ANALYSIS` | Анализ исключений |
| `HUMAN_GATE` | Требуется решение человека |
| `REALITY_REVALIDATION` | Повторная проверка производственной реальности |
| `HANDOFF_PREPARATION` | Подготовка передачи |
| `HANDOFF_PERSISTENCE` | Сохранение передачи |
| `RUN_COMPLETION` | Завершение выполнения |

Decision codes: `CLARIFY_SCOPE` · `ABORT_RUN` mapped deterministically. Unknown codes → safe code fallback.

------------------------------------------------------------
CONTROL ROOM LAYERS
------------------------------------------------------------

| Level | Scope | Status |
|-------|-------|--------|
| 1 Digital Organization | multi-agent topology | mostly **10.9** |
| 2 Agent Execution | professional path | **10.8B DONE** |
| 3 Professional Stage Detail | safe stage/tool/artifact | **10.8B DONE** (within current safe data) |
| 4 Human Decision | embedded observe-only | **10.8B DONE** |
| 5 Audit Trace | secondary forensic layer | existing |

------------------------------------------------------------
PAGE LAYOUT · VERTICAL EXECUTION PATH
------------------------------------------------------------

**Two-pane layout retained.**

| LEFT | RIGHT |
|------|-------|
| filters · run list · manual «Обновить» | Run Header 2.0 · integrity warnings · professional vertical execution path · embedded Human Decision · reality refresh / consequence · stage details · secondary audit timeline |

Single-agent execution uses **vertical professional stepper/timeline** — operational clarity · chronology · no unnecessary graph complexity.

**Multi-agent topology graph: DEFERRED to 10.9.**

**No** complex graph in 10.8B · **no** auto polling · **no** Streamlit background worker · **no** UI/runtime coupling.

------------------------------------------------------------
FORENSIC TIMELINE · INCOMPLETE · INCONSISTENT LAW
------------------------------------------------------------

**«Доступное окно событий»** remains a **SECONDARY** technical/audit layer. Primary operator surface = Professional Execution Path.

**Never** call bounded event window «Полная история».

| Condition | UI behavior |
|-----------|-------------|
| `events_complete=False` | warn: «Показана доступная часть истории выполнения.» |
| Unobserved prefix | **NOT** rendered as `NOT_REACHED` |
| `INCONSISTENT` derivation | warning has priority; **no** guessed transition/stage/causality |

------------------------------------------------------------
PERFORMANCE LAW
------------------------------------------------------------

One selected run → **one** `get_run_snapshot()`.

Professional path composed from the **same bounded event window**. **No** N+1 stage/artifact/tool reads.

Performance risk accepted: **LOW–MEDIUM**.

------------------------------------------------------------
EOS-SEC
------------------------------------------------------------

10.8B still does **NOT** expose:

`event.detail` · raw DTO dump · checkpoint state · `AgentExecutionContext` · `authorization_id` · tokens · credentials · tool arguments · tool raw outputs · artifact bodies · CandidatePackage body · scope body · prompt/model content · chain-of-thought

**No** write controls · **no** LLM.

------------------------------------------------------------
WORLD-CLASS BASELINE
------------------------------------------------------------

10.8B follows professional direction of leading agent/multi-agent systems: workflow/execution tracing · stage visibility · tool visibility · HITL · durability · decision/resume observability · multi-agent readiness · structured telemetry.

Execution OS adds: professional digital work · physical execution semantics · Human Decision Surface · reality refresh · post-decision consequence · business artifacts · future governance/handoff.

World-class practice = **minimum baseline**, not maximum target.

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

| Gate | Result |
|------|--------|
| Targeted 10.8B | **20 / 20 PASS** |
| Query Port + guards + 10.8A | **74 / 74 PASS** |
| Other regressions (durable/runtime combined) | **191 / 191 PASS** |
| 10.8A | **PASS** |
| 10.7 | **PASS** |
| Stage | **PASS** |
| Tool/artifact | **PASS** |
| HITL | **PASS** |
| Handoff | **PASS** |
| 10.4 | **PASS** |
| 10.5 | **PASS** |
| Run Control | **PASS** |
| Launcher | **PASS** |
| EOS-SEC | **PASS** |
| py_compile | **PASS** |
| Architecture drift | **NO** |

**DURABLE_RESTART:** **ENVIRONMENT_BLOCKED_NOT_REGRESSION** — do **NOT** write PASS.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `c975419f502e52cd2ef477b1d7b4821db0c0ad0b` · message: `feat(agents): add live agent execution view` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES** · worktree after code commit: **CLEAN**

FILES (8): `agents/control_room/dtos.py` · `agents/control_room/derivations.py` · `agents/control_room/query_port.py` · `agents/control_room/presentation.py` · `pages/53_AI_Центр_управления_агентами.py` · `tests/test_agent_control_room_query_port.py` · `tests/test_control_room_page_guards.py` · `tests/test_control_room_execution_visualization.py`

Observability / Constructor runtime / Run Control / HITL write path: **unchanged**

------------------------------------------------------------
NEXT — INCREMENT 10.9
------------------------------------------------------------

**Increment 10.9** Handoff / Completion / Digital Organization Visualization preflight — do **not** start before this checkpoint is committed.

10.9 must lift the Control Room from **one digital employee** to the structure of a **DIGITAL ORGANIZATION**.

Target chain: Constructor → business handoff/artifact → Admission Agent → future downstream digital employees.

Operator must eventually understand: WHO produced the result · WHAT was transferred · TO WHOM · WHEN · WITH WHAT STATUS · WHETHER handoff persisted · WHETHER receiving role/agent is known · HOW the run completed · how this fits into the multi-agent production chain.

**10.9 boundary (focus):** handoff identity · handoff state · source role/agent · target role/agent · business artifact identity/type · completion relationship · digital organization topology · cross-agent work transfer visualization.

**Without:** artifact bodies · arbitrary payload · LLM inference · superuser orchestrator semantics · write actions.

Remaining: **10.9** Handoff / Completion / Digital Organization Visualization → **10.10** full live-run proof + regression + EOS-SEC + final documentation

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-02
INCREMENT 10.9A
HANDOFF OBSERVABILITY CONTRACT
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** promote minimum professional handoff semantics from Constructor-specific business truth into agent-neutral structured observability — read/observability increment only. **10.9B is NOT implemented in this checkpoint.**

------------------------------------------------------------
PROGRAM SNAPSHOT
------------------------------------------------------------

| Item | Status |
|------|--------|
| 10.7 | **DONE** |
| 10.8 | **DONE** |
| 10.8A | **DONE** |
| 10.8B | **DONE** |
| 10.9 Architecture Preflight | **DONE** |
| 10.9A Handoff Observability Contract | **DONE** |
| Constructor | **9 / 10** |
| Increment 10 | **NOT COMPLETE** |
| Recovery HEAD | `22b7de5f6be39707a4e9d3c7d579648be1edec6f` |
| NEXT | **10.9B** Digital Organization Visualization |

------------------------------------------------------------
BEFORE / AFTER
------------------------------------------------------------

**Before 10.9A:** Control Room could prove `handoff_id` · CREATED / PERSISTED / PERSIST_FAILED · timestamps · source run completion · artifact refs on events — but could **NOT** safely prove through Query Port: `handoff_type` · intended target professional role. Those semantics lived in `ConstructorHandoff` and `event.detail`.

**After 10.9A:** professional handoff semantics are available through typed structured observability.

**Product meaning:** 10.9A creates the first safe professional digital-work transfer contract for Control Room. The system can now safely prove: WHO the source digital employee is · WHAT type of professional handoff was created · WHAT business artifact identity is transferred · TO WHICH intended professional role · WHETHER handoff was created · WHETHER handoff was durably persisted · WHETHER persistence failed — **without** reading `detail` · reading `ConstructorHandoffStore` · inventing receiver state · inventing ownership transfer.

------------------------------------------------------------
ARCHITECTURE CHAIN
------------------------------------------------------------

```
ConstructorHandoff
  → runtime typed mapping
  → HandoffObservabilityContext
  → ObservabilityEvent
  → Durable ObservabilityStore
  → AgentControlRoomQueryPort
  → enriched AgentHandoffView
```

No Control Room access to `ConstructorHandoffStore`. No detail parsing.

------------------------------------------------------------
TYPED HANDOFF SUBCONTRACT
------------------------------------------------------------

**Schema approach:** `TYPED_HANDOFF_SUBCONTRACT`

**Schema version:** `handoff_observability.v0.1`

**Type:** `HandoffObservabilityContext`

| Field | Rule |
|-------|------|
| `schema_version` | frozen contract version |
| `handoff_type` | opaque professional handoff code |
| `target_role_code` | intended professional recipient role |

**No other professional fields.**

**Forbidden in contract:** source agent · source run · artifact type/id · orchestration id · mission · project/month · candidate counts · scope · summaries · artifact body · handoff body · receiver state · authority.

------------------------------------------------------------
HANDOFF TYPE LAW
------------------------------------------------------------

`handoff_type` is an opaque professional handoff code.

Example: `CONSTRUCTOR_TO_ADMISSION`

It is **not** interpreted inside Query Port. Presentation may map it later to Russian operator wording.

------------------------------------------------------------
TARGET ROLE LAW
------------------------------------------------------------

`target_role_code` means: **INTENDED PROFESSIONAL RECIPIENT ROLE.**

It does **NOT** prove:

- target agent exists
- target agent is running
- target run exists
- receiver accepted
- receiver owns work
- receiver is authorized

This law is foundational for **10.9B**.

------------------------------------------------------------
NO DUPLICATION LAW
------------------------------------------------------------

10.9A intentionally does **NOT** duplicate:

| Truth | Authoritative source |
|-------|---------------------|
| source agent | `ObservabilityEvent.agent_code` |
| `artifact_type` / `artifact_id` | root event fields |
| `orchestration_run_id` | root/run correlation |
| `source_run_id` · `mission_id` · project/month | existing run/event truth |

------------------------------------------------------------
EVENT OWNERSHIP LAW
------------------------------------------------------------

| Event | Handoff subcontract |
|-------|---------------------|
| `HANDOFF_CREATED` | **REQUIRED** for new runtime events |
| `HANDOFF_PERSISTED` | **ABSENT** |
| `HANDOFF_PERSIST_FAILED` | **ABSENT** |
| `RUN_COMPLETED` | **ABSENT** |

Professional transfer intent is declared **once** at `HANDOFF_CREATED`. Lifecycle events correlate by `handoff_id`.

------------------------------------------------------------
FAIL-CLOSED LAW
------------------------------------------------------------

New `HANDOFF_CREATED` events without typed handoff context **fail closed**. Runtime cannot bypass typed handoff contract. This preserves machine-readable professional handoff truth.

------------------------------------------------------------
LEGACY COMPATIBILITY
------------------------------------------------------------

`allow_legacy_missing_handoff_subcontract` is **narrow compatibility only.**

| Path | Allowed |
|------|---------|
| Trusted persistence deserialization | **YES** |
| New runtime event creation | **NO** |
| Query Port bypass | **NO** |

Legacy event without subcontract: handoff lifecycle may remain readable · professional semantics become **INCOMPLETE**.

------------------------------------------------------------
DETAIL BAN
------------------------------------------------------------

`event.detail` remains **NON-AUTHORITATIVE.**

Query Port **never** derives `handoff_type` · `target_role_code` · source identity · professional recipient meaning from `detail`. Fake detail values do **not** override typed structured truth.

------------------------------------------------------------
FINGERPRINT LAW
------------------------------------------------------------

Typed handoff semantics participate in `ObservabilityEvent` fingerprint.

| Condition | Outcome |
|-----------|---------|
| same `event_id` + same handoff semantics | **IDEMPOTENT_REPLAY** |
| same `event_id` + changed `handoff_type` | **EVENT CONFLICT** |
| same `event_id` + changed `target_role_code` | **EVENT CONFLICT** |

This protects professional transfer intent from silent mutation.

------------------------------------------------------------
WRITE PATH FREEZE
------------------------------------------------------------

10.9A did **NOT** change:

- `ConstructorHandoff` schema semantics
- `handoff_id` computation
- handoff store `put_if_absent`
- payload immutability
- persistence ordering
- `HANDOFF_PERSIST_FAILED` behavior
- `RUN_FAILED` behavior
- `RUN_COMPLETED` gate
- `READY_FOR_HANDOFF` lifecycle semantics

10.9A only **EXPORTS** existing typed truth.

------------------------------------------------------------
HANDOFF COMPLETION LAW
------------------------------------------------------------

**`HANDOFF_PERSISTED`** means only: durable handoff persistence succeeded.

It does **NOT** mean: receiver received · receiver accepted · receiver started · ownership transferred.

**`RUN_COMPLETED`** means: source Constructor agent completed its own professional run after successful durable handoff persistence.

It does **NOT** mean: Admission accepted · orchestration completed · business plan approved · monthly plan completed.

------------------------------------------------------------
ENRICHED AGENT HANDOFF VIEW
------------------------------------------------------------

`AgentHandoffView` now safely exposes:

`handoff_id` · `status` · `created_at` · `persisted_at` · `failed_at` · `handoff_type` · `target_role_code` · `artifact_type` · `artifact_id` · `derivation_state`

Public Query Port method set **unchanged:**

- `list_runs`
- `get_run`
- `get_run_snapshot`

------------------------------------------------------------
ARTIFACT-CENTRIC HANDOFF
------------------------------------------------------------

10.9A reuses existing root artifact refs: `artifact_type` · `artifact_id`.

**No** artifact body · **no** CandidatePackage body · **no** business row payload.

Handoff transfers formal business artifact identity, not chat context.

------------------------------------------------------------
RECEIVER HONESTY
------------------------------------------------------------

Absence of receiver evidence in selected source-run snapshot does **NOT** mean receiver does not exist.

10.9A does **NOT** create:

- `receiver_observed=False`
- `receiver_started=False`
- `receiver_ack=False`
- `target_run_id=None` as business truth

Correct semantic status: **UNKNOWN / NOT CONFIRMED IN CURRENT OBSERVED CONTEXT.**

10.9B presentation must preserve this wording.

------------------------------------------------------------
DELIVERY STATES
------------------------------------------------------------

Currently supported handoff lifecycle:

```
NOT_STARTED → CREATED → PERSISTED
NOT_STARTED → CREATED → PERSIST_FAILED
```

Plus `DerivationState`: `OK` · `INCOMPLETE` · `INCONSISTENT`

**Forbidden** until receiver evidence exists: `DELIVERED` · `RECEIVED` · `ACCEPTED` · `CONSUMED` · `STARTED_BY_TARGET`

------------------------------------------------------------
AUTHORITY
------------------------------------------------------------

| Property | Status |
|----------|--------|
| HANDOFF AUTHORITY | **NOT MODELED** |
| HANDOFF AUTHORITY ENFORCEMENT | **NOT IMPLEMENTED** |

Observed creator **≠** authorized creator. No authorization claims in 10.9A.

------------------------------------------------------------
MULTI-AGENT GENERALITY
------------------------------------------------------------

Contract remains agent-neutral and supports future professional transfers such as:

- Constructor → Admission
- Admission → Constraint
- Constraint → Resource Capacity

**without** Constructor-specific fields.

**MULTI_AGENT_GENERALITY:** **PASS**

------------------------------------------------------------
PHYSICAL AI GENERALITY
------------------------------------------------------------

Conceptual compatibility with:

- Inspection Agent → Robot Execution Agent
- Drone Reality Capture → Validation Agent

through same generic `handoff_type` · `target_role_code` · artifact refs.

**PHYSICAL_AI_GENERALITY:** **PASS** — no Physical AI execution implemented here.

------------------------------------------------------------
SQL / PROJECTION
------------------------------------------------------------

| Item | Status |
|------|--------|
| SQL migration | **NO** — `ObservabilityEvent` persisted as JSON payload |
| AgentRun projection change | **NO** — existing `handoff_id`/status projection remains sufficient |

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

| Gate | Result |
|------|--------|
| Targeted 10.9A | **21 / 21 PASS** |
| Query Port regression | **PASS** (269 incl. subtests) |
| 10.8B | **PASS** |
| 10.8A | **PASS** |
| Handoff / Completion | **PASS** |
| 10.4 | **PASS** |
| 10.5 | **PASS** |
| Run Control | **PASS** |
| Launcher | **PASS** |
| EOS-SEC | **PASS** |
| py_compile | **PASS** |
| Architecture drift | **NO** |

**DURABLE_RESTART:** **ENVIRONMENT_BLOCKED_NOT_REGRESSION** — do **NOT** write PASS.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `22b7de5f6be39707a4e9d3c7d579648be1edec6f` · message: `feat(agents): add handoff observability contract` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES** · worktree after code commit: **CLEAN**

FILES (12): `agents/observability/contracts.py` · `agents/observability/store.py` · `agents/monthly_plan_constructor/runtime_instrumentation.py` · `agents/monthly_plan_constructor/langgraph_runtime.py` · `agents/control_room/dtos.py` · `agents/control_room/derivations.py` · `tests/test_handoff_observability_read_contract.py` · `tests/test_agent_control_room_query_port.py` · `tests/test_agent_observability_contracts.py` · `tests/test_constructor_langgraph_handoff_observability.py` · `tests/test_control_room_page_guards.py` · `tests/test_control_room_execution_visualization.py`

Handoff write path / ConstructorHandoffStore / UI / presentation: **unchanged**

------------------------------------------------------------
DIGITAL ORGANIZATION FOUNDATION
------------------------------------------------------------

10.9A is the contract foundation for **DIGITAL ORGANIZATION OBSERVABILITY.**

Digital Organization is **not** a static diagram of agent names. It is: observable movement of professional work between digital employees and roles through durable business artifacts and structured handoff state.

------------------------------------------------------------
NEXT — INCREMENT 10.9B
------------------------------------------------------------

**10.9B** Digital Organization Visualization — do **not** start before this checkpoint is committed.

Target first source-side organization view:

```
Constructor → Business Artifact → Handoff → Intended Target Professional Role
```

With explicit honesty:

| Fact | Status |
|------|--------|
| Source agent | **COMPLETED** |
| Handoff | **PERSISTED / FAILED** |
| Target professional role | **KNOWN** if typed |
| Receiver run | **NOT CONFIRMED IN CURRENT OBSERVED CONTEXT** |
| Ownership transfer | **NOT PROVEN** |
| Receiver acceptance | **NOT PROVEN** |

**10.9B visualization law:** SOURCE COMPLETED **≠** HANDOFF PERSISTED **≠** RECEIVER ACCEPTED **≠** TARGET RUN STARTED **≠** ORCHESTRATION COMPLETED. These must be visually separated.

**10.9B scope:** selected source run only. Expected operator flow: source digital employee → transferred artifact → handoff state → intended target role → receiver evidence status. **No** fleet-wide graph yet · **no** cross-run Query Port expansion yet · **no** active orchestrator node unless observed · **no** receiver ACK simulation.

**Future cross-run law:** full multi-agent chain later requires structural correlation such as `handoff_id` · `orchestration_run_id` · future `target_run` link · future receiver-side evidence. Do **NOT** infer target run from timestamps or agent names.

Remaining: **10.9B** Digital Organization Visualization → **10.10** full live-run proof + regressions + EOS-SEC + final documentation

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

---

============================================================
CHECKPOINT — 2026-09-03
INCREMENT 10.9B
DIGITAL ORGANIZATION VISUALIZATION
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** make Control Room LEVEL 1 — Digital Organization — real as an honest operator visualization of professional work transfer between digital employees / professional roles. Observe-only. **10.10 is NOT implemented in this checkpoint.**

------------------------------------------------------------
PROGRAM SNAPSHOT
------------------------------------------------------------

| Item | Status |
|------|--------|
| 10.7 | **DONE** |
| 10.8 | **DONE** |
| 10.8A | **DONE** |
| 10.8B | **DONE** |
| 10.9 Architecture Preflight | **DONE** |
| 10.9A Handoff Observability Contract | **DONE** |
| 10.9B Digital Organization Visualization | **DONE** |
| Constructor | **9 / 10** |
| Increment 10 | **NOT COMPLETE** |
| Recovery HEAD | `c9b4483f23710c01f1cbb257796d8d1476a38441` |
| NEXT | **10.10** Full live-run proof + regression + EOS-SEC |

------------------------------------------------------------
PRODUCT MILESTONE
------------------------------------------------------------

10.9B makes **LEVEL 1** of the Control Room real: **DIGITAL ORGANIZATION.**

The operator can now observe professional work transfer **above** the level of one digital employee.

| Increment | Question answered |
|-----------|-------------------|
| **10.8B** | What did one digital employee do? |
| **10.9B** | Where did its professional result move next? |

------------------------------------------------------------
OBSERVABLE DIGITAL ORGANIZATION
------------------------------------------------------------

Accepted **source-side** chain:

```
SOURCE DIGITAL EMPLOYEE
  → BUSINESS ARTIFACT
  → HANDOFF
  → INTENDED TARGET PROFESSIONAL ROLE
```

Current Constructor case:

```
Конструктор месячного плана
  → Пакет кандидатов
  → Передача
  → Агент допуска
```

This is **observed professional transfer**, not a static architecture diagram.

------------------------------------------------------------
FIVE-LEVEL CONTROL ROOM MODEL
------------------------------------------------------------

| Level | Scope | Status |
|-------|-------|--------|
| 1 Digital Organization | source-side professional transfer | **10.9B DONE** |
| 2 Agent Execution | professional path | **10.8B DONE** |
| 3 Professional Stage Detail | safe stage/tool/artifact | **DONE** within current safe structured truth |
| 4 Human Decision | observe-only | **DONE** |
| 5 Audit Trace | secondary forensic layer | **DONE** |

------------------------------------------------------------
DIGITAL ORGANIZATION TRUTH LAW
------------------------------------------------------------

**Strong law preserved by 10.9B:**

```
SOURCE COMPLETED
  ≠ HANDOFF PERSISTED
  ≠ RECEIVER ACCEPTED
  ≠ TARGET RUN STARTED
  ≠ OWNERSHIP TRANSFERRED
  ≠ ORCHESTRATION COMPLETED
```

These remain **separate** truths. Never collapsed.

------------------------------------------------------------
SOURCE COMPLETION LAW
------------------------------------------------------------

Source **COMPLETED** means only: the selected source digital employee completed its own professional run.

For Constructor: «Конструктор завершил свою профессиональную работу.»

It does **NOT** mean: Admission accepted · monthly plan approved · whole orchestration complete.

------------------------------------------------------------
BUSINESS ARTIFACT LAW
------------------------------------------------------------

Digital Organization visualizes **formal business artifact identity**.

| Field | Example |
|-------|---------|
| `artifact_type` | `package` |
| professional presentation | Пакет кандидатов |

Only safe `artifact_type` · `artifact_id` are exposed.

**No** artifact body · **no** CandidatePackage body · **no** candidate rows/counts.

------------------------------------------------------------
HANDOFF LAW
------------------------------------------------------------

Supported lifecycle states: `NOT_STARTED` · `CREATED` · `PERSISTED` · `PERSIST_FAILED`

Plus derivation: `OK` · `INCOMPLETE` · `INCONSISTENT`

**No** receiver-side delivery states exist yet (`DELIVERED` · `RECEIVED` · `ACCEPTED` · `CONSUMED` · `STARTED_BY_TARGET` forbidden).

------------------------------------------------------------
HANDOFF PERSISTED LAW
------------------------------------------------------------

`HANDOFF PERSISTED` proves: durable persistence succeeded.

It does **NOT** prove: receiver received · receiver accepted · receiver started · responsibility transferred.

------------------------------------------------------------
TARGET ROLE LAW
------------------------------------------------------------

Target shown by 10.9B is: **INTENDED PROFESSIONAL ROLE.**

Current example: `MONTHLY_PLAN_ADMISSION_AGENT` → Агент допуска

It is **NOT**: observed running agent · target run · accepted owner.

------------------------------------------------------------
RECEIVER UNKNOWN LAW
------------------------------------------------------------

Absence of receiver evidence is **NOT** proof of receiver absence.

10.9B therefore does **NOT** say: «Получатель не запущен.» · «Получателя нет.»

Instead:

- «Запуск получателя в текущем наблюдаемом контуре не подтверждён.»
- «Принятие результата получателем не подтверждено.»

**UNKNOWN ≠ FALSE.**

------------------------------------------------------------
OWNERSHIP LAW
------------------------------------------------------------

Ownership transfer: **NOT PROVEN.**

10.9B does **NOT** display: «Ответственность передана.» · «Задача перешла во владение.» · «Следующий агент отвечает за результат.»

Future receiver-side evidence must prove actual responsibility transition.

------------------------------------------------------------
AUTHORITY LAW
------------------------------------------------------------

| Property | Status |
|----------|--------|
| Handoff authority | **NOT MODELED** |
| Handoff authority enforcement | **NOT IMPLEMENTED** |

No authorization claims are displayed.

------------------------------------------------------------
QUERY PORT LAW
------------------------------------------------------------

10.9B remains Query Port only.

Public methods **unchanged:** `list_runs` · `get_run` · `get_run_snapshot`

**No** cross-run query · receiver lookup · target-run lookup · orchestration graph query.

------------------------------------------------------------
SOURCE-SIDE SCOPE
------------------------------------------------------------

10.9B is intentionally **SOURCE-SIDE DIGITAL ORGANIZATION LEVEL 1.**

It shows: selected source run · business artifact · handoff · intended target role.

It does **NOT** yet show a full observed multi-agent chain.

------------------------------------------------------------
NO CROSS-RUN CLAIM
------------------------------------------------------------

No target run correlation exists today. No source→target run correlation is fabricated.

Full multi-agent execution history requires future structural correlation (`handoff_id` · `orchestration_run_id` · future `target_run` link · receiver-side evidence).

------------------------------------------------------------
ORGANIZATION TOPOLOGY LAW
------------------------------------------------------------

10.9B does **NOT** hardcode the entire designed chain:

```
Constructor → Admission → Constraint → Resource → Economic → Management
```

as execution truth.

Only **observed transfer** for the selected source run is shown.

Static professional architecture **≠** observed execution topology.

------------------------------------------------------------
DIGITAL ORGANIZATION READ MODEL
------------------------------------------------------------

New agent-neutral: `DigitalOrganizationExecutionView`

Composed from:

```
run truth
  + AgentHandoffView
  + bounded completeness / derivation state
```

Attached to `AgentRunSnapshot.digital_organization` inside `get_run_snapshot()`.

**No** Constructor-specific DTOs.

------------------------------------------------------------
HANDOFF OBSERVABILITY FOUNDATION
------------------------------------------------------------

Depends on **10.9A** typed authoritative semantics:

- `handoff_type`
- `target_role_code`

10.9B does **NOT** parse `event.detail` · handoff_type naming · documentation · known architecture to infer target role.

------------------------------------------------------------
FAILURE / CREATED / LEGACY / INCONSISTENT / INCOMPLETE
------------------------------------------------------------

| Condition | Operator truth |
|-----------|----------------|
| `HANDOFF_PERSIST_FAILED` | Prominent failure. No successful transfer state after failed persistence. Target role may remain identifiable if typed. |
| `HANDOFF_CREATED` only | «Передача сформирована.» Persistence unconfirmed. No automatic FAILED or PERSISTED inference. |
| Legacy without typed context | Lifecycle may remain visible; professional target semantics → **INCOMPLETE**. No detail reconstruction. |
| `INCONSISTENT` | Warning before visualization. No guessed transition/recipient. |
| `events_complete=False` | «Показана доступная часть истории выполнения.» Must not imply full orchestration history. |

------------------------------------------------------------
PAGE HIERARCHY
------------------------------------------------------------

Control Room right-pane hierarchy:

1. Run Header
2. Integrity warnings
3. Professional Execution Path **[10.8B]**
4. Digital Organization **[10.9B]**
5. Forensic event window **[secondary]**

Preserves single-agent professional work and adds organizational transfer above it.

------------------------------------------------------------
RUSSIAN PROFESSIONAL PRESENTATION
------------------------------------------------------------

Deterministic mappings (no LLM):

| Code | RU label |
|------|----------|
| `MONTHLY_PLAN_CONSTRUCTOR` | Конструктор месячного плана |
| `MONTHLY_PLAN_ADMISSION_AGENT` | Агент допуска |
| `package` | Пакет кандидатов |
| `CONSTRUCTOR_TO_ADMISSION` | professional RU handoff label |

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

10.9B does **NOT** expose:

`event.detail` · handoff artifact body · CandidatePackage body · artifact body · candidate IDs · candidate counts · scope body · checkpoint state · authorization context · tool arguments/results · prompts · model output · chain-of-thought

**No** write controls · **no** LLM.

------------------------------------------------------------
PERFORMANCE LAW
------------------------------------------------------------

One selected run → **one** `get_run_snapshot()`.

Digital Organization is composed from already-loaded selected-run truth.

**No** N+1 · target lookup · cross-run query · orchestration-wide fetch.

------------------------------------------------------------
WORLD-CLASS + EXECUTION OS
------------------------------------------------------------

Leading systems provide: multi-agent topology · handoff tracing · workflow execution · durability · observability.

Execution OS adds stricter professional business semantics:

- source professional responsibility
- formal business artifact
- intended professional recipient
- durable handoff state
- epistemic distinction between **proven / unknown / absent**
- future ownership/governance

------------------------------------------------------------
TEST / RELEASE GATES
------------------------------------------------------------

| Gate | Result |
|------|--------|
| Targeted 10.9B | **19 PASS** (13 visualization + 6 Query Port) |
| Query Port regression | **PASS** |
| 10.9A | **PASS** |
| 10.8B | **PASS** |
| 10.8A | **PASS** |
| Handoff / Completion | **PASS** |
| 10.4 | **PASS** |
| 10.5 | **PASS** |
| Run Control | **PASS** |
| Launcher | **PASS** |
| EOS-SEC | **PASS** |
| py_compile | **PASS** |
| Architecture drift | **NO** |

**DURABLE_RESTART:** **ENVIRONMENT_BLOCKED_NOT_REGRESSION** — do **NOT** write PASS.

------------------------------------------------------------
COMMITS
------------------------------------------------------------

CODE: `c9b4483f23710c01f1cbb257796d8d1476a38441` · message: `feat(agents): add digital organization view` · BRANCH: `wip/increment-10-agent-control-room` · PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES** · worktree after code commit: **CLEAN**

FILES (9): `agents/control_room/dtos.py` · `agents/control_room/derivations.py` · `agents/control_room/query_port.py` · `agents/control_room/presentation.py` · `pages/53_AI_Центр_управления_агентами.py` · `tests/test_control_room_digital_organization_visualization.py` · `tests/test_agent_control_room_query_port.py` · `tests/test_control_room_page_guards.py` · `tests/test_control_room_execution_visualization.py`

Observability / Constructor runtime / Run Control / handoff write path: **unchanged**

------------------------------------------------------------
PRODUCT MEANING
------------------------------------------------------------

Control Room now answers three different management questions:

| Level | Question |
|-------|----------|
| **LEVEL 1** | Where does professional work move between digital roles? |
| **LEVEL 2** | What is this digital employee doing? |
| **LEVEL 3+** | What happened inside the work, where did Human Decision occur, and what evidence exists? |

This moves Execution OS from agent monitoring toward an **observable digital organization**.

------------------------------------------------------------
NEXT — INCREMENT 10.10
------------------------------------------------------------

**10.10** Full live-run proof + regression + EOS-SEC — do **not** start before this checkpoint is committed.

10.10 is **NOT** primarily a feature-development increment. It is an **end-to-end proof** increment.

**Target proof chain:**

```
Managed Run Start
  → mission binding
  → professional stages
  → secure tool execution
  → artifact creation
  → Human Wait
  → Human Decision
  → controlled Resume
  → Reality Refresh
  → professional continuation
  → Handoff Created
  → Handoff Persisted
  → Source Run Completed
  → Professional Execution Path
  → Digital Organization View
  → durable observability truth
  → restart/recovery proof where environment permits
```

**10.10 must validate:** runtime truth · Run Control truth · Professional Execution Path truth · Human Decision truth · Reality Refresh truth · Handoff truth · Completion truth · Digital Organization truth · durability/replay · EOS-SEC · no detail dependency · no hidden writes · no fabricated receiver/ownership.

**DURABLE_RESTART open item:** currently `ENVIRONMENT_BLOCKED_NOT_REGRESSION` because disposable PostgreSQL/Docker remains unavailable. 10.10 must **re-evaluate** whether this gate can be executed. Do **not** silently waive it.

**Constructor completion law:** Constructor remains **9 / 10** until 10.10 proof and final Increment 10 acceptance. Do **NOT** mark 10 / 10 yet.

Remaining: **10.10** Full live-run proof + regression + EOS-SEC + final documentation

Increment 10: **NOT COMPLETE** · Constructor: **9 / 10**

============================================================
CHECKPOINT — 2026-09-03
INCREMENT 10.10
FULL MANAGED LIVE-RUN PROOF
+ CLOCK / REPLAY RELEASE GUARD
CONSTRUCTOR TECHNICAL COMPLETION:
10 / 10
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **TECHNICAL COMPLETION 10 / 10**

**Purpose:** final technical progress checkpoint for Constructor Agent v0.1 after Increment 10.10 full managed live-run proof and 10.10A clock/replay release guard. Documentation only. **Professional Passport is NOT created here. Admission Agent is NOT started here.**

------------------------------------------------------------
FINAL STATUS
------------------------------------------------------------

| Item | Status |
|------|--------|
| MONTHLY_PLAN_CONSTRUCTOR | **TECHNICAL COMPLETION 10 / 10** |
| Increment 10 | **FUNCTIONALLY COMPLETE** |
| 10.10 Full managed live-run proof | **DONE** |
| 10.10A Clock / Replay Audit | **DONE** |
| Clock / Replay Release Guard | **DONE** |
| Professional Passport | **PENDING** |
| Admission Agent | **NOT STARTED** |
| Recovery / proof HEAD | `194bcfd27717f38b120a6651cf6794ce88a1d33a` |

------------------------------------------------------------
WHAT 10 / 10 MEANS
------------------------------------------------------------

**10 / 10 does NOT mean:** perfect autonomous AI · full monthly-planning orchestration · Admission Agent complete · all agents implemented · production-scale distributed worker backend · fully autonomous business approval · physical execution complete.

**10 / 10 means:** the professional role **MONTHLY_PLAN_CONSTRUCTOR** has a complete and proven technical digital-employee runtime within its approved **v0.1** scope.

------------------------------------------------------------
CANONICAL MANAGED EXECUTION PROOF
------------------------------------------------------------

Proved end-to-end chain:

```
RunControlService.start
  → ConstructorManagedRuntimeLauncher
  → managed runtime execution
  → professional lifecycle
  → secure business read
  → professional stages
  → business artifact creation
  → real Human Wait
  → typed Human Decision
  → CLARIFY_SCOPE
  → controlled resume
  → Reality Refresh
  → fresh secure read
  → professional continuation
  → ConstructorHandoff creation
  → HANDOFF_CREATED
  → HANDOFF_PERSISTED
  → source RUN_COMPLETED
  → durable SQLite observability
  → independent Control Room factory reopen
  → Query Port reconstruction
  → Professional Execution Path
  → Human Decision history
  → Reality Refresh history
  → Digital Organization
```

------------------------------------------------------------
AUTHORITATIVE ENTRY POINT LAW
------------------------------------------------------------

**Authoritative managed start:** `RunControlService.start` + `ConstructorManagedRuntimeLauncher`.

Direct LangGraph invocation is **not** the final managed start proof boundary.

Streamlit is **not** runtime ownership.

------------------------------------------------------------
RUN CONTROL LAW
------------------------------------------------------------

Proven separation:

| Owner | Owns |
|-------|------|
| **Run Control** | request · authorization · launch governance · `STARTING` |
| **Runtime** | `RUN_ADVANCING` / `RUNNING` · professional lifecycle · Human Wait · resume consequence · completion |

No hidden status mutation.

------------------------------------------------------------
MANAGED LAUNCHER LAW
------------------------------------------------------------

`ConstructorManagedRuntimeLauncher` is the current **local managed backend v0.1**.

Current execution backend: background **THREAD**.

Successful launch means: **execution scheduled**.

It does **NOT** mean: agent already `RUNNING` · professional work completed.

Process-independent worker execution remains a **future backend evolution**.

------------------------------------------------------------
PROFESSIONAL RUNTIME PROOF
------------------------------------------------------------

Constructor performs real structured professional stages — **not** a chatbot response.

Professional execution is represented through: lifecycle state · stages · tools · artifacts · exceptions · Human Gate · revalidation · handoff.

------------------------------------------------------------
SECURE TOOL PROOF
------------------------------------------------------------

Real secure read execution was exercised in the canonical run.

Tool observability was correlated with professional execution.

**No** raw tool arguments/results were exposed to Control Room.

------------------------------------------------------------
BUSINESS ARTIFACT PROOF
------------------------------------------------------------

Constructor creates formal business artifacts.

Candidate Package remains a structured professional artifact.

Observability / Control Room expose **safe artifact identity only**.

Artifact body is **not** observability truth.

------------------------------------------------------------
HUMAN WAIT PROOF
------------------------------------------------------------

The canonical live run produced a **REAL** Human Wait.

It was **not** manually inserted into observability.

The wait contained structured: interrupt identity · reason · allowed decisions · evidence references — and changed operational truth to `WAITING_FOR_HUMAN`.

------------------------------------------------------------
HUMAN DECISION PROOF
------------------------------------------------------------

Canonical decision: **CLARIFY_SCOPE**.

A real controlled resume was executed against the active wait/checkpoint.

Decision identity and provenance remained structurally correlated.

------------------------------------------------------------
REALITY REFRESH PROOF
------------------------------------------------------------

Proven chain:

```
Human Decision
  → RUN_RESUMED
  → REALITY_REFRESH_STARTED
  → fresh secure read
  → REALITY_REFRESH_COMPLETED
  → professional continuation
```

Fresh read was actually proven by the deterministic business test double.

------------------------------------------------------------
HUMAN-IN-THE-LOOP LAW
------------------------------------------------------------

Human Decision is **not** a decorative approval button.

It is a formal runtime boundary:

```
agent autonomy stops
  → structured management decision requested
  → decision correlated
  → controlled resume
  → reality reread
  → professional consequence
```

------------------------------------------------------------
HANDOFF PROOF
------------------------------------------------------------

Constructor created a real `ConstructorHandoff` and produced typed observability:

`HANDOFF_CREATED` → `HANDOFF_PERSISTED`.

Handoff identity remained deterministic.

------------------------------------------------------------
COMPLETION LAW
------------------------------------------------------------

Causal law:

```
HANDOFF_CREATED
  < HANDOFF_PERSISTED
  < RUN_COMPLETED
```

Source `RUN_COMPLETED` means: Constructor completed its **own** professional responsibility.

It does **NOT** mean: Admission accepted · target run started · ownership transferred · monthly orchestration completed · monthly commitment approved.

------------------------------------------------------------
DIGITAL ORGANIZATION PROOF
------------------------------------------------------------

Independent Query Port reconstruction showed the observed professional transfer:

```
Constructor
  → Candidate Package
  → persisted handoff
  → intended Admission professional role
```

Receiver remained epistemically **NOT CONFIRMED / UNKNOWN**.

**No** receiver state was fabricated.

------------------------------------------------------------
CONTROL ROOM PROOF
------------------------------------------------------------

Control Room read-side was reopened independently after execution.

It reconstructed durable truth through the application factory / Query Port.

Control Room remains **observe-only**. It is **not** the agent runtime.

------------------------------------------------------------
FIVE-LEVEL OBSERVABILITY MODEL
------------------------------------------------------------

| Level | Scope | Status |
|-------|-------|--------|
| **1** | Digital Organization | **PROVED** |
| **2** | Professional Agent Execution | **PROVED** |
| **3** | Professional Stage Detail | **PROVED** |
| **4** | Human Decision | **PROVED** |
| **5** | Forensic Audit Trace | **PROVED** |

Constructor now has evidence across the full current Control Room stack.

------------------------------------------------------------
DURABLE OBSERVABILITY PROOF
------------------------------------------------------------

| Proof | Result |
|-------|--------|
| SQLite durable observability | **PASS** |
| Object reopen | **PASS** |
| Independent Query Port reconstruction | **PASS** |
| Process-independent observability (10.5) | **PASS** |

Do **not** confuse this with LangGraph durable checkpoint backend.

------------------------------------------------------------
DURABLE RESTART EXCEPTION
------------------------------------------------------------

**DURABLE_RESTART:** **ACCEPTABLE_ENVIRONMENT_EXCEPTION**

**NOT:** PASS · **NOT:** FAIL · **NOT:** REGRESSION.

**Reason:**

- Docker unavailable
- disposable PostgreSQL environment unavailable
- authoritative local start procedure unavailable
- previous Increment 8 evidence proved PostgreSQL HITL durable restart when environment was available
- current inability to rerun is infrastructure/environmental, **not** a detected code regression

------------------------------------------------------------
CLOCK / REPLAY AUDIT (10.10A)
------------------------------------------------------------

**Classification:** `CLOCK_PATCH_HARMLESS`.

Production-default resume was tested **without** fixed clock and **without** explicit `now=`.

`HUMAN_WAIT_STARTED` replay:

- same `event_id`
- same `occurred_at`
- same fingerprint
- → `IDEMPOTENT_REPLAY`
- → controlled resume succeeded

------------------------------------------------------------
CLOCK OWNERSHIP LAW
------------------------------------------------------------

**CLOCK_OWNER:** `FIRST_OCCURRENCE`

For replay of the same immutable Human Wait fact, `occurred_at` belongs to the **original occurrence**, not to replay execution time.

------------------------------------------------------------
REPLAY SEMANTICS LAW
------------------------------------------------------------

**REPLAY_SEMANTICS:** `SAME_IMMUTABLE_FACT`

The same wait ordinal / same semantic occurrence must replay as the same immutable event fact.

The recorder remains fail-closed:

```
same event_id + different fingerprint → OBSERVABILITY_EVENT_CONFLICT
```

**No** weakening was introduced. Occurred_at was **not** removed from fingerprint. Event identity was **not** changed. Arbitrary new `now=` on resume rebuild was **not** normalized into success.

------------------------------------------------------------
RELEASE GUARD
------------------------------------------------------------

Permanent regression guard:

`test_production_default_real_clock_resume_replays_wait_idempotently`

in:

`tests/test_constructor_full_managed_live_run.py`

Protects the production-default clock/replay invariant.

------------------------------------------------------------
CANONICAL PROOF TEST
------------------------------------------------------------

`tests/test_constructor_full_managed_live_run.py` contains:

1. canonical managed end-to-end Constructor proof
2. production-default clock/replay regression guard

**Proof commit:** `194bcfd27717f38b120a6651cf6794ce88a1d33a`

**Message:** `test(agents): prove constructor full managed live run`

**BRANCH:** `wip/increment-10-agent-control-room` · **PUSH:** SUCCESS · **LOCAL == UPSTREAM:** YES · worktree after proof commit: **CLEAN**
Production code in 10.10: **unchanged** (`ARCHITECTURE_DRIFT: NO`).

------------------------------------------------------------
FULL REGRESSION EVIDENCE
------------------------------------------------------------

| Gate | Result |
|------|--------|
| Canonical managed live-run proof | **PASS** (2 / 2 including release guard) |
| 10.9B | **PASS** |
| 10.9A | **PASS** |
| 10.8B | **PASS** |
| 10.8A | **PASS** |
| Query Port | **PASS** |
| Page Guards | **PASS** |
| Handoff / Completion | **PASS** |
| Run Control | **PASS** |
| Managed Launcher | **PASS** |
| Observability 10.4 | **PASS** |
| Process durability 10.5 | **PASS** |
| HITL / LangGraph | **PASS** except environment-dependent durable restart rerun |
| Constructor standard | **PASS** |
| EOS-SEC | **PASS** |
| py_compile | **PASS** |

Release-guard neighbor regression: **105 passed** + **24 subtests**.

------------------------------------------------------------
EOS-SEC FINAL GATE
------------------------------------------------------------

**EOS-SEC:** **PASS**

No regression in: least privilege · read/write separation · DATA ≠ INSTRUCTION · MODEL ≠ SECURITY BOUNDARY · no arbitrary SQL · no arbitrary shell · no arbitrary HTTP · no raw LLM → write · no raw LLM → physical actuation · no checkpoint leakage · no artifact body leakage · no secrets in observability · Query Port read-only · Control Room observe-only.

------------------------------------------------------------
LLM BOUNDARY
------------------------------------------------------------

**LLM_USED_IN_CANONICAL_PROOF:** **NO**

Intentional and acceptable. Constructor's core professional behavior is deterministic. LLM is **not** required to qualify the role as a digital employee.

------------------------------------------------------------
PRODUCT DATA LAW
------------------------------------------------------------

**PRODUCT_DATA_TOUCHED:** **NO**

Canonical proof uses isolated deterministic test dependencies. **No** product Supabase writes.

------------------------------------------------------------
ARCHITECTURE DRIFT
------------------------------------------------------------

**ARCHITECTURE_DRIFT:** **NO**

10.10 required **no** production-code change. The proof validated the architecture already implemented.

------------------------------------------------------------
FINAL CONSTRUCTOR CAPABILITY STACK
------------------------------------------------------------

| # | Capability | Status |
|---|------------|--------|
| [1] | Mission Scope Contract | **DONE** |
| [2] | Candidate Package Artifact | **DONE** |
| [3] | Secure Read Tool Adapters | **DONE** |
| [4] | Labor Norm Resolver | **DONE** |
| [5] | Exception Engine | **DONE** |
| [6] | Pure Python Lifecycle | **DONE** |
| [7] | LangGraph Runtime | **DONE** |
| [8] | Durable HITL / Resume | **DONE** |
| [9] | Structured Handoff | **DONE** |
| [10] | Managed Runtime + Observability + Control Room + Human Decision + Digital Organization + Full Live Proof | **DONE** |

**Result:** **10 / 10**.

------------------------------------------------------------
WHAT IS NOT PART OF 10 / 10
------------------------------------------------------------

Explicit future items that do **NOT** invalidate Constructor completion:

- production Supabase observability adapter
- distributed / external worker backend
- full cross-run multi-agent graph
- receiver ACK
- target run correlation
- ownership transfer
- handoff authority / RBAC
- Admission Agent runtime
- full orchestration completion
- Physical AI actuation

These belong to later architecture stages.

------------------------------------------------------------
CONSTRUCTOR FREEZE LAW
------------------------------------------------------------

Constructor Agent **v0.1** is **TECHNICALLY COMPLETE**.

No new Constructor features should be added opportunistically.

Future Constructor changes require: explicit defect · new approved capability · cross-agent integration requirement · or versioned evolution.

------------------------------------------------------------
NEXT DOCUMENTATION LAYER
------------------------------------------------------------

Technical progress journal is no longer sufficient as the primary explanation of Constructor.

**Next:** Constructor Professional Passport **v1.0**.

Its purpose is to describe: who this digital employee is · what professional job it performs · what business problem it solves · what it sees · what it decides · what it cannot decide · skills · tools · permissions · Human Gates · business artifacts · handoff · security · observability · economic value · KPIs · professional boundaries.

------------------------------------------------------------
REUSABLE PASSPORT TEMPLATE
------------------------------------------------------------

After Constructor Passport v1.0, a reusable **Professional Passport Template** must be extracted for future agents.

**Do not** create it in this checkpoint.

------------------------------------------------------------
NEXT DIGITAL EMPLOYEE
------------------------------------------------------------

Expected next specialized role:

**MONTHLY_PLAN_ADMISSION_AGENT** / Агент допуска месячного плана

**Do NOT** start architecture or implementation yet.

Order:

```
Constructor Professional Passport v1.0
  → reusable Professional Passport Template
  → Constructor freeze checkpoint
  → Admission architecture gate
```

------------------------------------------------------------
FINAL PROGRAM STATUS
------------------------------------------------------------

| Item | Status |
|------|--------|
| MONTHLY_PLAN_CONSTRUCTOR | **10 / 10** |
| INCREMENT 10 | **COMPLETE** |
| Constructor technical runtime | **COMPLETE** |
| Professional Passport | **PENDING** |
| Admission Agent | **NOT STARTED** |

Increment 10: **COMPLETE** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-04
INCREMENT 11A
REAL-DATA CANDIDATE ASSEMBLER
/ QUANTITY PRESERVATION
STATUS:
DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the external real-data Shadow adapter that preserves physical quantity without changing Constructor v0.1 profession or core contracts. Documentation only. **11B is NOT implemented here.**

CODE COMMIT: `2abc2f006d808c75681605dc38468b3cdcb21044`<br>
CODE MESSAGE: `feat(agents): add constructor real-data shadow assembler`<br>
BRANCH: `wip/increment-11a-real-data-assembler`

------------------------------------------------------------
WHAT WAS DONE
------------------------------------------------------------

- External real-data Shadow adapter created: `RealDataShadowAdapter`.
- One adapter instance = one run/composition. No global mutable cache. No cross-run snapshot sharing.
- Quantity-bearing scope is captured through trusted executor boundaries (`execute_constructor_scope_read` + `execute_constructor_adjustments_read`).
- Quantity is preserved outside identity-only `ConstructorRealityRow`.
- Existing `build_constructor_proposal` remains the deterministic remainder source of truth. No new quantity formula.
- The existing `CandidateAssembler` port now receives real physical quantity via this adapter.
- Constructor core was not modified.

------------------------------------------------------------
QUANTITY LAW
------------------------------------------------------------

**Candidate Available Physical Quantity** = `available_to_add_qty`.

`available_to_add_qty` ≠ resource-feasible quantity ≠ approved commitment quantity.

Blind Shadow Phase A: `already_planned_qty = 0` because September human monthly-plan lines are **benchmark data** and must not contaminate the independent Constructor run.

This is **experiment isolation**, not normal production planning semantics.

------------------------------------------------------------
SECURITY / EOS-SEC
------------------------------------------------------------

- Reads only through trusted executor boundaries.
- `AgentExecutionContext` and tool allowlists preserved.
- No direct Supabase client in the adapter.
- No product writes. No human benchmark read. No LLM.
- Fail closed: missing snapshot · snapshot/reality mismatch.
- Failed refresh does not become authoritative truth.
- `monthly_scope_manual_adjustments` still uses existing **TRANSITIONAL_PRIVILEGED_READ** through the existing trusted path until RLS/security release. **11A did not broaden that privilege.**

------------------------------------------------------------
REALITY REFRESH
------------------------------------------------------------

A successful new secure read may replace the run-scoped snapshot.

A failed refresh does **not** replace the prior valid snapshot.

Assembly must match the current `ConstructorRealityRead` identity, or fail closed.

------------------------------------------------------------
TEST EVIDENCE
------------------------------------------------------------

TARGETED + NEIGHBOR: **111 / 111 PASS**<br>
py_compile: **PASS**

Coverage: real quantity preservation · `available_to_add_qty` · `not_required` applied once · human month plan not read · `already_planned_qty = 0` · unresolved labor preserves candidate · snapshot matching guard · no snapshot → fail closed · run isolation · reality refresh · failed refresh safety · no product write path.

------------------------------------------------------------
ARCHITECTURE BOUNDARY
------------------------------------------------------------

| Item | Status |
|------|--------|
| MONTHLY_PLAN_CONSTRUCTOR | **10 / 10** |
| Constructor profession changed | **NO** |
| Constructor core changed | **NO** |
| Mission Scope changed | **NO** |
| CandidatePackage schema changed | **NO** |
| Lifecycle changed | **NO** |
| LangGraph changed | **NO** |
| Managed Launcher changed | **NO** |
| Supabase schema changed | **NO** |
| Product data changed | **NO** |

11A belongs to the **REAL-DATA SHADOW COMPOSITION LAYER**, not Constructor professional logic.

------------------------------------------------------------
NOT DONE YET
------------------------------------------------------------

- no Shadow Runtime Composition Root
- no managed real-data September run
- no persistent Shadow observability store
- no persistent Shadow checkpoint store
- no production HITL operator path
- no human-vs-agent comparison
- no real September Candidate Package proof

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11B — Shadow Runtime Composition Root**

Wire: `RunControlService` → `ConstructorManagedRuntimeLauncher` → `RealDataShadowAdapter` → existing Constructor runtime → isolated Shadow runtime stores.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11B in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-04
INCREMENT 11B
SHADOW RUNTIME COMPOSITION ROOT
STATUS:
DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the external Shadow Runtime Composition Root that wires existing managed start + real-data adapter + Constructor runtime without changing Constructor v0.1 profession or core contracts. Documentation only. **11C is NOT implemented here.**

CODE COMMIT: `f63b9791d8e018f48726e807091c52c9c4f27f2e`<br>
CODE MESSAGE: `feat(agents): add constructor shadow runtime composition`<br>
BRANCH: `wip/increment-11b-shadow-composition`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11B** — Shadow Runtime Composition Root

------------------------------------------------------------
WHAT WAS DONE / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `agents/monthly_plan_constructor/shadow_composition.py`
- `tests/test_monthly_plan_constructor_shadow_composition.py`

Created an external composition root connecting:

`RunControlService` → `ConstructorManagedRuntimeLauncher` → `RealDataShadowAdapter` → existing Constructor runtime

Public surface: frozen `ConstructorShadowComposition` + `build_constructor_shadow_composition(...)`.

No Constructor professional logic changed. Existing production files were **not** modified.

------------------------------------------------------------
WHAT THIS GIVES THE SYSTEM / ЧТО ЭТО ДАЁТ СИСТЕМЕ
------------------------------------------------------------

Execution OS now has an explicit composition root for assembling a real-data Constructor Shadow runtime.

The completed Constructor can now be wired to:

- real authoritative scope data
- managed runtime
- Run Control
- observability
- HITL / checkpointer factories
- handoff store factory

without contaminating the Constructor core.

Constructing the composition does **not** start a Shadow run. `start()` is optional, one-shot, and delegates only to `RunControlService.start`.

------------------------------------------------------------
CORE ARCHITECTURE LAWS / АРХИТЕКТУРНЫЕ ЗАКОНЫ
------------------------------------------------------------

- **ONE COMPOSITION = ONE SHADOW RUN.**
- One `RealDataShadowAdapter` per composition.
- The **same** adapter instance is used as `scope_reader` and `CandidateAssembler`.
- `RunControlService` remains owner of run reservation, `AgentExecutionContext` issuance, and the read-only authorization boundary.
- Composition does **not** mint `AgentExecutionContext`.
- No product writers.
- No benchmark / manual September plan reads.
- No direct Supabase client in composition.
- No LLM.
- No Streamlit.
- No Constructor business-logic duplication.
- No quantity-arithmetic duplication.
- No LangGraph professional-logic duplication.

------------------------------------------------------------
SHADOW ISOLATION LAW
------------------------------------------------------------

Human September plan remains **OUTSIDE** the Constructor Shadow execution path.

Human plan is benchmark only **after** the Constructor candidate package is frozen.

11B composition does **not** read:

- `monthly_plan_lines_v2`
- `execute_constructor_plan_lines_read`
- `load_constructor_month_plan_lines`

This preserves **blind Shadow Mode**.

------------------------------------------------------------
STORE / PERSISTENCE BOUNDARY
------------------------------------------------------------

11B does **not** define the canonical persistent Shadow store policy.

It accepts explicit dependencies:

- `observability_db_path`
- `checkpointer_factory`
- `hitl_store_factory`
- `handoff_store_factory`

**11C owns:**

- canonical Shadow runtime root
- persistent store locations
- persistent checkpointer
- persistent HITL store
- persistent handoff store
- Control Room observability path policy
- restart-safe local Shadow infrastructure

Those are **not** implemented in 11B.

------------------------------------------------------------
OBSERVABILITY CONSISTENCY
------------------------------------------------------------

The same explicit `observability_db_path` is used by Run Control durable observability and `ConstructorManagedRuntimeLauncher`.

Control Plane and Runtime Plane therefore target the same observability database path.

This is **wiring consistency**, not yet canonical production persistence policy.

------------------------------------------------------------
STORE FACTORY TIMING
------------------------------------------------------------

`checkpointer_factory`, `hitl_store_factory`, and `handoff_store_factory` are stored during composition creation.

They are invoked by the existing managed launcher inside runtime worker execution.

11B does **not** eagerly create these runtime state objects.

------------------------------------------------------------
ACCEPTED MINOR FINDINGS
------------------------------------------------------------

Final review: **READY_TO_COMMIT_11B** · Critical **0** · Major **0** · Minor **3 accepted**.

**MINOR 1 — Observability SQLite open at composition build**

Factory constructs `SqliteObservabilityStore` using the explicit caller-supplied path. This may create/open the SQLite file and bootstrap the empty observability schema during composition construction.

This is **not** a Constructor run, a Shadow execution, a product write, a Supabase write, or a canonical persistence policy. Canonical path/store policy remains 11C.

**MINOR 2 — One-shot consumption semantics**

`ConstructorShadowComposition` is one-shot. The one-shot flag is consumed **before** `RunControlService.start` returns.

If first start fails, the same composition is not reused. Retry requires a **new** composition.

Accepted as fail-closed one-composition-one-run isolation. Concurrent double-start guard: **PASS**.

**MINOR 3 — Registry validation**

`registry=None` uses existing `InMemoryRunControlRegistry`. Injected registry is passed through to existing Run Control semantics. 11B does not invent a new registry validation layer.

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED Shadow Composition: **11 / 11 PASS**<br>
Final combined gate: **74 PASS**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
Existing production files modified: **NONE**<br>
Product data: **UNCHANGED**<br>
Supabase: **UNCHANGED**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Human benchmark comparison | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
NOT DONE YET
------------------------------------------------------------

- no persistent Shadow runtime-store policy
- no canonical Shadow runtime root
- no managed real-data September run
- no production HITL operator path
- no human-vs-agent comparison
- no real September Candidate Package proof

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11C — Persistent Shadow Runtime Stores**

Purpose: prepare a durable, explicit, safe runtime location for the first real Shadow pilot:

observability · checkpointing · HITL state · handoff state · Control Room read path

**NO PRODUCT BUSINESS WRITES.** Do **not** mix manual benchmark data into Constructor execution. Do **not** implement 11C in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-04
INCREMENT 11C.1
SHADOW RUNTIME ROOT + SQLITE DEPENDENCY GATE
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the Shadow runtime path contract, Git exclusion policy, and SQLite LangGraph checkpoint dependency gate. Documentation only. **11C.2 is NOT implemented here.**

CODE COMMIT: `5aa54a1daf06091af2c6c264b58ed2ad88aaeea1`<br>
CODE MESSAGE: `feat(agents): add constructor shadow runtime path contract`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11C.1** — Shadow Runtime Root + SQLite Dependency Gate

11C overall: **IN PROGRESS** · 11C.1: **DONE** · 11C.2: **NOT STARTED**

------------------------------------------------------------
WHAT WAS DONE / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `agents/monthly_plan_constructor/shadow_runtime_stores.py`
- `tests/test_monthly_plan_constructor_shadow_runtime_stores.py`

Modified:

- `.gitignore`
- `requirements.txt`

Added dependency:

- `langgraph-checkpoint-sqlite==3.1.1`

Canonical runtime path contract:

`<repository_root>/.runtime/shadow/constructor/`

Planned files (not created in 11C.1):

- `observability.sqlite`
- `checkpoints.sqlite`
- `hitl.sqlite`
- `handoff.sqlite`

------------------------------------------------------------
ARCHITECTURE PURPOSE
------------------------------------------------------------

11C.1 establishes only:

- deterministic Shadow runtime location
- Git exclusion policy
- SQLite LangGraph checkpoint dependency
- typed runtime path contract

11C.1 does **not** yet implement:

- durable checkpoint persistence
- persistent HITL store
- persistent handoff store
- runtime bootstrap
- resume operator
- real Shadow run

------------------------------------------------------------
MEMORY SEPARATION LAW
------------------------------------------------------------

**ORGANIZATIONAL / BUSINESS MEMORY** ≠ **AGENT RUNTIME MEMORY** ≠ **OBSERVABILITY / AUDIT MEMORY** ≠ **EXECUTION OWNERSHIP**

11C.1 concerns **AGENT RUNTIME INFRASTRUCTURE** only.

Supabase/PostgreSQL remains the authoritative business / organizational state layer.

Local SQLite for the first Shadow pilot is isolated agent runtime infrastructure.

SQLite does **not** replace Supabase.

------------------------------------------------------------
PATH CONTRACT LAW
------------------------------------------------------------

`repository_root` is explicit.

No:

- cwd fallback
- environment fallback
- home fallback
- temp fallback

Resolution is:

- absolute
- deterministic
- pure

Path resolution creates:

- 0 directories
- 0 files
- 0 SQLite connections
- 0 schemas

Real `C:\csv_fix\.runtime` was **NOT** created during 11C.1.

------------------------------------------------------------
GIT SAFETY LAW
------------------------------------------------------------

`.gitignore` now excludes `.runtime/` only.

Only the canonical runtime root is excluded.

No broad `*.db` or `*.sqlite` patterns were introduced.

Runtime state must never be committed to Git.

------------------------------------------------------------
SQLITE DEPENDENCY GATE
------------------------------------------------------------

`langgraph-checkpoint-sqlite`: **3.1.1**

Existing versions remained:

- langgraph: **1.2.11**
- langgraph-checkpoint-postgres: **3.1.2**
- langgraph-checkpoint: **4.2.0**

Dependency conflict: **NO**

Local venv transitive installs (not top-level requirements):

- `aiosqlite==0.22.1`
- `sqlite-vec==0.1.9`

These were **NOT** added as top-level requirements.

------------------------------------------------------------
11C.2 SAFETY REQUIREMENT
------------------------------------------------------------

Key API finding: `SqliteSaver` supports `SqliteSaver(conn, *, serde=None)`.

11C.2 must construct the saver with `build_constructor_jsonplus_serializer()` and preserve:

- `pickle_fallback=False`
- explicit Constructor msgpack allowlist
- `AgentExecutionContext` **NOT** persisted

Do **not** use a factory path that silently loses the Constructor serializer.

`SqliteSaver` setup / schema initialization belongs to **explicit runtime bootstrap**, not Constructor professional graph execution.

------------------------------------------------------------
PRODUCT DATABASE ISOLATION
------------------------------------------------------------

11C.1 used **NO** product database.

- NO Supabase writes
- NO product migration
- NO product schema change
- NO human September benchmark read

For the first Shadow pilot:

- business truth remains in Supabase
- runtime state will live in isolated local SQLite files

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

Targeted + neighbor tests: **38 / 38 PASS**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
Real runtime root created: **NO**<br>
Real SQLite files created: **NO**<br>
Constructor core modified: **NO**<br>
Run Control modified: **NO**<br>
Observability modified: **NO**<br>
Control Room modified: **NO**<br>
Security modified: **NO**<br>
Product data changed: **NO**<br>
Supabase changed: **NO**

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `5aa54a1daf06091af2c6c264b58ed2ad88aaeea1`<br>
MESSAGE: `feat(agents): add constructor shadow runtime path contract`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **IN PROGRESS** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **NOT STARTED** |
| 11C.3 Persistent HITL Store | **NOT STARTED** |
| 11C.4 Persistent Handoff Store | **NOT STARTED** |
| 11C.5 Integrated Reopen / Restart Proof | **NOT STARTED** |
| 11D Resume / Operator Path | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11C.2 — Durable SQLite Checkpointer**

Purpose: make Constructor LangGraph execution state survive object/process reopening using SQLite, while preserving the existing safe Constructor serializer.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11C.2 in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-04
INCREMENT 11C.2
DURABLE SQLITE CHECKPOINTER
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the durable SQLite LangGraph checkpointer for Constructor Shadow runtime memory. Documentation only. **11C.3 is NOT implemented here.**

CODE COMMIT: `43b29bcf51738fe54225412daae09979b6a9dcbe`<br>
CODE MESSAGE: `feat(agents): add durable shadow sqlite checkpointer`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11C.2** — Durable SQLite Checkpointer

11C overall: **IN PROGRESS** · 11C.1: **DONE** · 11C.2: **DONE** · 11C.3: **NOT STARTED**

------------------------------------------------------------
WHAT WAS IMPLEMENTED / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `agents/monthly_plan_constructor/shadow_checkpoint_store.py`
- `tests/test_monthly_plan_constructor_shadow_checkpoint_store.py`

Implementation provides:

- explicit Shadow SQLite checkpoint bootstrap
- explicit connection ownership
- durable `checkpoints.sqlite`
- safe Constructor serializer injection
- explicit `SqliteSaver.setup()`
- deterministic close semantics
- independent connection/saver reopen

------------------------------------------------------------
ARCHITECTURE MEANING
------------------------------------------------------------

11C.2 proves:

Constructor LangGraph checkpoint state survives closing one SQLite connection/checkpointer object and reopening a **NEW** connection/checkpointer against the same `checkpoints.sqlite`.

This is **AGENT RUNTIME MEMORY**.

It is **NOT**:

- BUSINESS / ORGANIZATIONAL MEMORY
- OBSERVABILITY / AUDIT MEMORY
- EXECUTION OWNERSHIP

Persistent checkpoint state does **NOT** mean a persistent worker exists.

------------------------------------------------------------
BUSINESS MEMORY LAW
------------------------------------------------------------

Supabase/PostgreSQL remains the authoritative business / organizational state layer.

SQLite checkpoints do **NOT** replace Supabase.

No product data was migrated into runtime SQLite.

------------------------------------------------------------
SAFE SERIALIZER LAW
------------------------------------------------------------

`SqliteSaver` is constructed with `build_constructor_jsonplus_serializer()`.

- `pickle_fallback`: **FALSE**
- `CONSTRUCTOR_MSGPACK_ALLOWLIST`: **UNCHANGED**
- `AgentExecutionContext`: **NOT** checkpoint-persisted

No:

- arbitrary pickle restoration
- secret persistence
- DB connection persistence
- tool-client persistence
- live runtime-object persistence

`SqliteSaver.from_conn_string(...)` is **NOT** used for the Constructor production path because it does not inject the required Constructor serializer.

------------------------------------------------------------
BOOTSTRAP LAW
------------------------------------------------------------

Bootstrap owns:

- runtime directory creation
- `checkpoints.sqlite` creation/open
- `sqlite3.Connection`
- Constructor serializer
- `SqliteSaver` construction
- explicit `saver.setup()`
- connection close

Constructor professional graph execution does **NOT** own filesystem/schema initialization.

Path resolution remains pure.

------------------------------------------------------------
CONNECTION OWNERSHIP
------------------------------------------------------------

`ConstructorShadowCheckpointStore` owns:

- `db_path`
- `sqlite3.Connection`
- `SqliteSaver` / checkpointer

`close()`: deterministic and idempotent.

Access after close: fail closed.

Important final review fix: if `SqliteSaver` construction or `setup()` fails after `sqlite3.connect()` succeeds, the connection is closed and the original exception is re-raised.

Regression test added.

------------------------------------------------------------
FILE CREATION BOUNDARY
------------------------------------------------------------

11C.2 explicit bootstrap may create:

`<repository_root>/.runtime/shadow/constructor/`

and `checkpoints.sqlite` **ONLY**.

11C.2 does **NOT** create:

- `hitl.sqlite`
- `handoff.sqlite`
- `observability.sqlite`

Real repository runtime root `C:\csv_fix\.runtime` was **NOT** created during tests.

Tests use `tmp_path`.

------------------------------------------------------------
REOPEN PROOF
------------------------------------------------------------

Independent reopen: **PASS**

Phase A:

- temp repository root
- `checkpoints.sqlite`
- real LangGraph checkpoint persistence
- `thread_id == run_id`
- close first store/connection

Phase B:

- NEW `sqlite3.Connection`
- NEW `SqliteSaver`
- same Constructor serializer
- same `checkpoints.sqlite`
- same `thread_id` / `run_id`
- prior checkpoint recovered

Wrong `thread_id` does not retrieve another run's state.

Repeated bootstrap preserves prior checkpoint state.

------------------------------------------------------------
IDENTITY LAW
------------------------------------------------------------

`run_id` == LangGraph `thread_id`

Checkpoint identity remains LangGraph-owned.

Do **NOT** conflate:

- `run_id`
- `thread_id`
- `checkpoint_id`
- `interrupt_id`
- `handoff_id`

------------------------------------------------------------
BOUNDARIES
------------------------------------------------------------

11C.2 does **NOT** implement:

- Persistent HITL Store
- Persistent Handoff Store
- Observability persistence changes
- Control Room changes
- Resume / operator authority
- Persistent worker
- Execution ownership
- Real Shadow run

11C.3 remains **NOT STARTED**.

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED: **13 / 13 PASS**<br>
NEIGHBOR: **51 / 51 PASS**<br>
DURABLE_SERIALIZER: **16 / 16 PASS**<br>
POSTGRES_RESTART: **ENVIRONMENT_BLOCKED_NOT_REGRESSION**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
BOOTSTRAP_FAILURE_CLEANUP: **PASS**<br>
REOPEN_NEW_CONNECTION: **PASS**<br>
REPEATED_BOOTSTRAP_PRESERVES_STATE: **PASS**<br>
PICKLE_FALLBACK: **FALSE**<br>
ALLOWLIST_CHANGED: **NO**<br>
REAL_RUNTIME_ROOT_CREATED: **NO**<br>
PRODUCT_DATA_CHANGED: **NO**<br>
SUPABASE_CHANGED: **NO**<br>
REAL_SHADOW_RUN: **NOT STARTED**

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `43b29bcf51738fe54225412daae09979b6a9dcbe`<br>
MESSAGE: `feat(agents): add durable shadow sqlite checkpointer`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **IN PROGRESS** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **DONE** |
| 11C.3 Persistent HITL Store | **NOT STARTED** |
| 11C.4 Persistent Handoff Store | **NOT STARTED** |
| 11C.5 Integrated Reopen / Restart Proof | **NOT STARTED** |
| 11D Resume / Operator Path | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11C.3 — Persistent HITL Store**

Purpose: persist Execution OS Human Wait / Human Decision state independently from process memory, without confusing LangGraph checkpoint state with the authoritative HITL business/audit contract.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11C.3 in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **DONE** · Increment 11C.3: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-07
INCREMENT 11C.3
PERSISTENT HITL STORE
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the persistent SQLite HITL store for Constructor Shadow Human Wait / Human Decision state. Documentation only. **11C.4 is NOT implemented here.**

CODE COMMIT: `4de43331ce52cfe140d8be3cc3842c5ee0832615`<br>
CODE MESSAGE: `feat(agents): add persistent shadow hitl store`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11C.3** — Persistent HITL Store

11C overall: **IN PROGRESS** · 11C.1: **DONE** · 11C.2: **DONE** · 11C.3: **DONE** · 11C.4: **NOT STARTED**

------------------------------------------------------------
WHAT WAS IMPLEMENTED / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `agents/monthly_plan_constructor/shadow_hitl_store.py`
- `tests/test_monthly_plan_constructor_shadow_hitl_store.py`

Implementation provides:

- persistent Shadow HITL store
- existing `ConstructorHitlStore` Protocol implementation
- explicit `hitl.sqlite` bootstrap
- explicit SQLite connection ownership
- deterministic request persistence
- deterministic answer persistence
- reopen through **NEW** connection/store
- replay/idempotency protection
- cross-run / identity mismatch fail-closed behavior
- deterministic close semantics

------------------------------------------------------------
ARCHITECTURE MEANING
------------------------------------------------------------

11C.3 proves durability of **STRUCTURED HUMAN WAIT / HUMAN DECISION STATE**.

This is **HITL DECISION MEMORY**.

It is **NOT**:

- BUSINESS / ORGANIZATIONAL MEMORY
- LANGGRAPH CHECKPOINT MEMORY
- OBSERVABILITY / AUDIT MEMORY
- EXECUTION OWNERSHIP / AUTHORITY

Canonical law:

**REQUEST STORED** ≠ **ANSWER STORED** ≠ **ANSWER AUTHORIZED FOR RESUME** ≠ **RUN RESUMED**

------------------------------------------------------------
MEMORY LAYERS
------------------------------------------------------------

Durable layers remain separate. One does **NOT** replace another.

- **Supabase/PostgreSQL** = authoritative business / organizational state
- **checkpoints.sqlite** = Constructor LangGraph runtime checkpoint state
- **hitl.sqlite** = structured Human Wait / Human Decision state
- **observability** = audit / execution history

------------------------------------------------------------
EXISTING HITL CONTRACT
------------------------------------------------------------

11C.3 reuses the existing `ConstructorHitlStore` write API. The Protocol was **NOT** modified.

- `upsert_open_request(request)`
- `record_answer(interrupt_id=..., command=...)`

Concrete SQLite reads exist only on `ConstructorShadowHitlStore` for persistence / reopen proof.

------------------------------------------------------------
HITL IDENTITY LAW
------------------------------------------------------------

Authoritative Human Wait identity: `interrupt_id`.

- same real wait replay: **idempotent**
- same wait replay may have a different `created_at`: first persisted request remains authoritative
- multiple real waits in the same run: **distinct**
- `wait_ordinal`: 1, 2, ...
- `UNIQUE(run_id, wait_ordinal)`: protects collision

Authoritative answer identity: `decision_id`.

Answer binding requires `interrupt_id`, `run_id`, and `mission_id` to match the persisted request.

------------------------------------------------------------
REQUEST IMMUTABILITY
------------------------------------------------------------

HITL request rows remain immutable.

Answer existence is represented by a **separate answer row**.

Request status is **NOT** rewritten to `ANSWERED` as an authoritative workflow mutation.

No `CANCELLED` workflow was introduced.

Same-wait replay does not overwrite the first request.

Conflicting replay fails closed.

------------------------------------------------------------
ANSWER IDEMPOTENCY
------------------------------------------------------------

- no existing answer: **insert**
- identical answer replay: **idempotent no-op**
- conflicting `decision_id`: **fail closed**
- same `decision_id` with conflicting payload: **fail closed**
- different answer for an already answered interrupt: **fail closed**
- original persisted answer: **preserved**

No silent overwrite.

------------------------------------------------------------
JSON / SECURITY LAW
------------------------------------------------------------

Persistence format: deterministic JSON.

No:

- pickle
- JsonPlusSerializer
- repr fallback
- arbitrary class reconstruction

JSON settings use safe deterministic behavior equivalent to `ensure_ascii=False`, `sort_keys=True`, `allow_nan=False`.

Reconstruction uses existing trusted builders:

- `build_human_decision_request(...)`
- `build_resume_command(...)`

`AgentExecutionContext`: **NOT** persisted<br>
Secrets: **NOT** persisted<br>
DB / tool clients: **NOT** persisted<br>
`authorization_id_ref`: string reference only

------------------------------------------------------------
TIMESTAMP LAW
------------------------------------------------------------

- `created_at` comes from the Human Decision Request
- `submitted_at` comes from the Resume Command

The store does **NOT** invent authoritative professional timestamps using `datetime.now()`, local machine time, or an LLM.

Timestamps remain aware UTC.

------------------------------------------------------------
SQLITE / BOOTSTRAP LAW
------------------------------------------------------------

11C.3 owns **only**:

`<repository_root>/.runtime/shadow/constructor/hitl.sqlite`

Bootstrap:

- resolves the canonical path
- creates the runtime directory explicitly
- opens `hitl.sqlite`
- uses `sqlite3.connect(..., check_same_thread=False)`
- enables `PRAGMA foreign_keys = ON`
- creates schema
- returns owned `ConstructorShadowHitlStore`

Path resolution / import remains pure.

------------------------------------------------------------
CONNECTION OWNERSHIP
------------------------------------------------------------

`ConstructorShadowHitlStore` owns:

- `db_path`
- `sqlite3.Connection`

`close()`: deterministic and idempotent.

Read / write after close: fail closed.

If bootstrap / schema creation fails after `sqlite3.connect()`, the connection is closed and the original exception is re-raised.

No `__del__` correctness dependency.

------------------------------------------------------------
SCHEMA
------------------------------------------------------------

Conceptual durable schema:

`hitl_open_requests`

- `interrupt_id` PK
- `run_id`
- `mission_id`
- `wait_ordinal`
- `status`
- `reason_code`
- `created_at`
- `payload_json`
- `UNIQUE(run_id, wait_ordinal)`

`hitl_answers`

- `decision_id` PK
- `interrupt_id` UNIQUE
- `run_id`
- `mission_id`
- `decision`
- `submitted_at`
- `payload_json`
- FK to request `interrupt_id`

------------------------------------------------------------
REOPEN PROOF
------------------------------------------------------------

Store A: persist request → close<br>
Store B: **NEW** connection / **NEW** store → recover request → persist answer → close<br>
Store C: **NEW** connection / **NEW** store → recover request → recover answer

Reopen: **PASS**<br>
Same-wait replay: **PASS**<br>
First request preserved: **PASS**<br>
Multi-wait: **PASS**<br>
Original answer survives conflicting replay: **PASS**

------------------------------------------------------------
TRANSACTION / ATOMICITY LAW
------------------------------------------------------------

`upsert_open_request`: one SQLite transaction<br>
`record_answer`: one SQLite transaction

Rollback on failure preserves durable pre-call state.

**CROSS_STORE_ATOMICITY: NOT CLAIMED**

No atomicity is claimed across `hitl.sqlite`, `checkpoints.sqlite`, `observability.sqlite`, or `handoff.sqlite`.

Integrated crash consistency remains for 11C.5.

------------------------------------------------------------
LIVE RUNTIME ORDERING TRUTH
------------------------------------------------------------

Current live runtime remains **unchanged**.

`record_answer` is still called **AFTER** resume application in the live runtime path.

Therefore:

- **PERSISTENT_HITL_STORE:** **PROVEN**
- **LIVE_PRE_RESUME_ANSWER_DURABILITY:** **NOT IMPLEMENTED**

**ANSWER STORED** does **NOT** mean **RESUME AUTHORIZED**.

------------------------------------------------------------
AUTHORITY BOUNDARY
------------------------------------------------------------

11C.3 does **NOT** implement:

- resume authority
- operator resume
- RBAC authority
- decision authorization
- persistent worker
- execution lease
- kill / recovery authority

`expected_checkpoint_id` is persisted as part of the existing command contract.

Stale-decision enforcement remains outside 11C.3.

------------------------------------------------------------
FILE CREATION BOUNDARY
------------------------------------------------------------

11C.3 may create only `hitl.sqlite` in its runtime root.

It does **NOT** create:

- `checkpoints.sqlite`
- `handoff.sqlite`
- `observability.sqlite`

Real repository runtime root `C:\csv_fix\.runtime` was **NOT** created during tests.

Tests use `tmp_path`.

------------------------------------------------------------
BOUNDARIES
------------------------------------------------------------

11C.3 did **NOT** modify:

- LangGraph runtime
- checkpoint store
- observability
- Control Room
- Query Port
- handoff
- Supabase
- product data
- security layer
- Professional Passport

11C.4: **NOT STARTED**<br>
11C.5: **NOT STARTED**<br>
11D: **NOT STARTED**<br>
Real Shadow: **NOT STARTED**

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED: **18 / 18 PASS**<br>
HITL_NEIGHBOR: **63 / 63 PASS**<br>
DURABLE_NEIGHBOR: **39 / 39 PASS**<br>
POSTGRES_RESTART: **ENVIRONMENT_BLOCKED_NOT_REGRESSION**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
REQUEST_REOPEN: **PASS**<br>
ANSWER_REOPEN: **PASS**<br>
SAME_WAIT_REPLAY: **PASS**<br>
FIRST_REQUEST_PRESERVED: **PASS**<br>
MULTI_WAIT: **PASS**<br>
CONFLICTING_ANSWER: **FAIL_CLOSED**<br>
ORIGINAL_ANSWER_PRESERVED: **PASS**<br>
REAL_RUNTIME_ROOT_CREATED: **NO**<br>
PRODUCT_DATA_CHANGED: **NO**<br>
SUPABASE_CHANGED: **NO**<br>
REAL_SHADOW_RUN: **NOT STARTED**

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `4de43331ce52cfe140d8be3cc3842c5ee0832615`<br>
MESSAGE: `feat(agents): add persistent shadow hitl store`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **IN PROGRESS** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **DONE** |
| 11C.3 Persistent HITL Store | **DONE** |
| 11C.4 Persistent Handoff Store | **NOT STARTED** |
| 11C.5 Integrated Reopen / Restart Proof | **NOT STARTED** |
| 11D Resume / Operator Path | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11C.4 — Persistent Handoff Store**

Purpose: persist Constructor handoff state independently from process memory while preserving existing laws:

**CREATED** ≠ **PERSISTED** ≠ **RECEIVER_ACCEPTED**

Source completion ≠ orchestration completion.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11C.4 in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **DONE** · Increment 11C.3: **DONE** · Increment 11C.4: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-07
INCREMENT 11C.4
PERSISTENT HANDOFF STORE
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the persistent SQLite Constructor Shadow Handoff Store for durable `ConstructorHandoff` transfer state. Documentation only. **11C.5 is NOT implemented here.**

CODE COMMIT: `8092ab3d0468844bb21a7f108b7ddd23bd43599b`<br>
CODE MESSAGE: `feat(agents): add persistent shadow handoff store`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11C.4** — Persistent Constructor Shadow Handoff Store

11C overall: **IN PROGRESS** · 11C.1: **DONE** · 11C.2: **DONE** · 11C.3: **DONE** · 11C.4: **DONE** · 11C.5: **NOT STARTED**

------------------------------------------------------------
WHAT WAS IMPLEMENTED / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `agents/monthly_plan_constructor/shadow_handoff_store.py`
- `tests/test_monthly_plan_constructor_shadow_handoff_store.py`

Implementation provides:

- persistent Shadow handoff store (`ConstructorShadowHandoffStore`)
- existing `ConstructorHandoffStore` Protocol implementation
- exact store API: `get(handoff_id)` and `put_if_absent(handoff)`
- existing application helper unchanged: `persist_constructor_handoff(...)`
- explicit `handoff.sqlite` bootstrap via existing Shadow runtime path contract
- explicit SQLite connection ownership
- reopen through **NEW** connection/store
- identical-replay idempotency and conflicting-replay fail-closed behavior
- deterministic close semantics
- no import side effects

Bootstrap creates only the canonical runtime directory and `handoff.sqlite`.

------------------------------------------------------------
ARCHITECTURE MEANING
------------------------------------------------------------

11C.4 proves durability of **STRUCTURED CONSTRUCTOR HANDOFF TRANSFER STATE**.

This is **HANDOFF MEMORY**.

It is **NOT**:

- BUSINESS / ORGANIZATIONAL MEMORY
- LANGGRAPH CHECKPOINT MEMORY
- HITL DECISION MEMORY
- OBSERVABILITY / AUDIT MEMORY
- EXECUTION OWNERSHIP / AUTHORITY

Canonical law:

**HANDOFF CREATED** ≠ **HANDOFF PERSISTED** ≠ **RECEIVER ACCEPTED** ≠ **OWNERSHIP TRANSFERRED**

**SOURCE AGENT COMPLETED** ≠ **TARGET AGENT STARTED** ≠ **ORCHESTRATION COMPLETED**

------------------------------------------------------------
PERSISTENCE LAW
------------------------------------------------------------

Constructor handoff survives:

Store A: persist → close<br>
Store B: **NEW** sqlite3 connection / **NEW** store → recover<br>
Store C: **NEW** sqlite3 connection / **NEW** store → recover again

**PERSISTENT_HANDOFF_STORE:** **PROVEN**<br>
**PROCESS-INDEPENDENT_HANDOFF_MEMORY:** **PROVEN**<br>
**INTEGRATED_PROCESS_RESTART:** **NOT YET PROVEN** (11C.5)

------------------------------------------------------------
MEMORY LAYERS
------------------------------------------------------------

Durable layers remain separate. One does **NOT** replace another.

- **Supabase/PostgreSQL** = authoritative business / organizational / production reality
- **checkpoints.sqlite** = Constructor LangGraph runtime checkpoint state
- **hitl.sqlite** = structured Human Wait / Human Decision state
- **handoff.sqlite** = structured durable handoff transfer state
- **observability.sqlite** = audit / execution history

**CROSS_STORE_ATOMICITY: NOT CLAIMED**

------------------------------------------------------------
EXISTING HANDOFF CONTRACT
------------------------------------------------------------

11C.4 reuses the existing `ConstructorHandoffStore` write/read API. The Protocol was **NOT** modified.

- `get(handoff_id)`
- `put_if_absent(handoff)`

Application helper `persist_constructor_handoff(...)` remains unchanged.

Durable rows store the existing `ConstructorHandoff` contract, including `CandidatePackageReference`.

`handoff.sqlite` is **transfer memory**. It is **NOT** a duplicate CandidatePackage business database. Full `CandidatePackage.candidates` are **NOT** copied into `handoff.sqlite`.

------------------------------------------------------------
IDENTITY / IMMUTABILITY / REPLAY
------------------------------------------------------------

Authoritative identity: deterministic `handoff_id`.

Existing `compute_constructor_handoff_payload_digest(...)` remains the immutability fingerprint.

- identical replay: **IDEMPOTENT**
- same `handoff_id` + different immutable payload: **FAIL CLOSED**
- conflict code: `HANDOFF_IMMUTABILITY_CONFLICT`
- original first durable handoff: **preserved**

`created_at` is part of immutable payload meaning.

Same `handoff_id` + changed `created_at` = **CONFLICT**.

This is intentionally stricter than HITL same-wait `created_at` replay.

------------------------------------------------------------
TARGET ROLE LAW
------------------------------------------------------------

`target_role` = **INTENDED TARGET ROLE ONLY**.

Current Constructor flow: `MONTHLY_PLAN_ADMISSION_AGENT`.

This does **NOT** prove:

- receiver exists
- receiver accepted
- receiver started
- target run exists
- ownership transferred

------------------------------------------------------------
SOURCE COMPLETION LAW
------------------------------------------------------------

Current live runtime remains **unchanged**:

`HANDOFF_CREATED` → durable persist → `HANDOFF_PERSISTED` → `RUN_COMPLETED`

`RUN_COMPLETED` means Constructor completed its own professional work after successful durable handoff persistence.

It does **NOT** mean Admission accepted, Admission executed, ownership transferred, orchestration completed, or monthly plan approved.

Isolated store proof does **NOT** itself prove those live events.

- **PERSISTENT_HANDOFF_STORE:** **PROVEN**
- **LIVE_HANDOFF_WIRING_CHANGED:** **NO**
- **RUN_COMPLETION_SEMANTICS:** **UNCHANGED**

------------------------------------------------------------
AUTHORITY BOUNDARY
------------------------------------------------------------

11C.4 does **NOT** implement:

- receiver ACK
- target run
- receiver authority
- ownership transfer
- work claiming
- lease
- Admission activation
- Digital Work Board
- orchestration completion
- resume authority
- operator authority

Persistent state does **NOT** itself create authority.

A durable handoff record may later become an input to organizational work creation. 11C.4 does **NOT** create a work queue, assignment, claim/lease, or receiver acceptance.

------------------------------------------------------------
SQLITE / BOOTSTRAP / CONNECTION
------------------------------------------------------------

11C.4 owns **only**:

`<repository_root>/.runtime/shadow/constructor/handoff.sqlite`

Bootstrap:

- resolves the canonical path
- creates the runtime directory explicitly
- opens `handoff.sqlite`
- uses `sqlite3.connect(..., check_same_thread=False)`
- enables `PRAGMA foreign_keys = ON`
- creates schema
- returns owned `ConstructorShadowHandoffStore`

Path resolution / import remains pure.

`ConstructorShadowHandoffStore` owns `db_path` and `sqlite3.Connection`. `close()` is deterministic and idempotent. Access after close fails closed. If schema/bootstrap fails after `connect()`, the connection is closed and the original exception is re-raised.

Each `put_if_absent` is one SQLite transaction. Rollback on failure preserves prior durable state.

------------------------------------------------------------
JSON / SECURITY LAW
------------------------------------------------------------

Persistence format: deterministic JSON (`ensure_ascii=False`, `sort_keys=True`, `allow_nan=False`).

No pickle. No JsonPlusSerializer. No arbitrary class reconstruction. No `AgentExecutionContext` persistence. No secrets. No model access to raw SQL. No model-controlled runtime path.

Durable read recomputes `compute_constructor_handoff_payload_digest(...)` and compares it to stored `payload_digest`. First-class columns must match reconstructed payload. Malformed / corrupt / mismatched durable state fails closed. Silent overwrite is blocked.

EOS-SEC: **PASS**

------------------------------------------------------------
FILE CREATION BOUNDARY
------------------------------------------------------------

11C.4 may create only `handoff.sqlite` in its runtime root.

It does **NOT** create:

- `checkpoints.sqlite`
- `hitl.sqlite`
- `observability.sqlite`

Real repository runtime root `C:\csv_fix\.runtime` was **NOT** created during tests.

Tests use `tmp_path`.

------------------------------------------------------------
BOUNDARIES
------------------------------------------------------------

11C.4 did **NOT** modify:

- LangGraph runtime
- HITL store / contracts / resume
- checkpoint store
- observability
- Control Room
- Query Port
- Supabase
- product data
- security layer
- Professional Passport

11C.5: **NOT STARTED**<br>
11D: **NOT STARTED**<br>
Real Shadow: **NOT STARTED**

Constructor professional implementation remains **10 / 10**. That is **not** completion of the entire Agent Runtime program.

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED: **17 / 17 PASS**<br>
HANDOFF_NEIGHBOR: **96 / 96 PASS**<br>
DURABLE_NEIGHBOR: **41 / 41 PASS**<br>
POSTGRES_HANDOFF: **ENVIRONMENT_BLOCKED_NOT_REGRESSION**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
HANDOFF_REOPEN: **PASS**<br>
IDENTICAL_REPLAY: **IDEMPOTENT**<br>
CONFLICTING_REPLAY: **FAIL_CLOSED**<br>
ORIGINAL_HANDOFF_PRESERVED: **PASS**<br>
CREATED_AT_DRIFT: **FAIL_CLOSED**<br>
PAYLOAD_DIGEST: **PASS**<br>
COLUMN_PAYLOAD_MISMATCH: **FAIL_CLOSED**<br>
REAL_RUNTIME_ROOT_CREATED: **NO**<br>
PRODUCT_DATA_CHANGED: **NO**<br>
SUPABASE_CHANGED: **NO**<br>
REAL_SHADOW_RUN: **NOT STARTED**

Postgres handoff harness remains environment-blocked. That is **not** a product defect or regression.

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `8092ab3d0468844bb21a7f108b7ddd23bd43599b`<br>
MESSAGE: `feat(agents): add persistent shadow handoff store`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **IN PROGRESS** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **DONE** |
| 11C.3 Persistent HITL Store | **DONE** |
| 11C.4 Persistent Handoff Store | **DONE** |
| 11C.5 Integrated Reopen / Restart Proof | **NOT STARTED** |
| 11D Resume / Operator Path | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11C.5 — Integrated Reopen / Restart Proof**

Purpose: prove that the already-created durable runtime surfaces can participate in one coherent reopen/restart scenario while preserving their boundaries.

Expected conceptual proof:

checkpoint + HITL + handoff + observability → process/store objects closed → new process-independent store/runtime objects opened → durable state reconstructed consistently

WITHOUT fabricating authority, receiver acceptance, target run, ownership transfer, or orchestration completion.

11C.5 does **NOT** create another isolated store.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11C.5 in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **DONE** · Increment 11C.3: **DONE** · Increment 11C.4: **DONE** · Increment 11C.5: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-07
INCREMENT 11C.5
INTEGRATED REOPEN / RESTART PROOF
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the test-only integrated reopen / restart proof that Constructor durable operational state can survive process loss and be reconstructed from already-existing durable surfaces. Documentation only. **11D is NOT implemented here.**

CODE / TEST COMMIT: `3a1e0fffe5e20417f1befa937a6effeaab51a1b2`<br>
CODE MESSAGE: `test(agents): prove constructor process restart recovery`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11C.5** — Integrated Reopen / Restart Proof

11C overall: **DONE** · 11C.1: **DONE** · 11C.2: **DONE** · 11C.3: **DONE** · 11C.4: **DONE** · 11C.5: **DONE** · 11D: **NOT STARTED**

------------------------------------------------------------
WHAT WAS IMPLEMENTED / ЧТО СДЕЛАНО
------------------------------------------------------------

Created:

- `tests/test_monthly_plan_constructor_shadow_restart.py`

No production module was added. No Recovery Coordinator. No recovery service. No multi-store manager.

11C.5 is a **TEST-ONLY INTEGRATION PROOF**.

Process A:

- uses an isolated `tmp_path` repository root
- bootstraps existing durable stores
- executes Constructor through existing `run_constructor_langgraph(...)`
- persists legitimate WAIT or COMPLETE lifecycle state
- closes stores
- exits the Python process completely

Process B:

- is a brand-new Python interpreter (`sys.executable` + `subprocess.run(..., shell=False)`)
- receives only the isolated root and deterministic fixture identities
- creates new connections / store / runtime objects
- reconstructs persisted Constructor state
- performs no professional continuation
- performs no resume
- performs no write repair
- emits no fabricated authority
- exits

Parent pytest asserts Process A / Process B results. PIDs differ. Process A exits before Process B starts.

------------------------------------------------------------
PROVEN CLAIMS
------------------------------------------------------------

- **ACTUAL_PROCESS_BOUNDARY:** **PROVEN**
- **PROCESS_INDEPENDENT_STATE_RECONSTRUCTION:** **PROVEN**
- **INTEGRATED_DURABLE_STATE_REOPEN:** **PROVEN**
- **WAITING_FOR_HUMAN_RECOVERY:** **PASS**
- **COMPLETED_HANDOFF_RECOVERY:** **PASS**

Process B receives **no** live Python objects from Process A.

Durable surfaces involved:

- `checkpoints.sqlite`
- `hitl.sqlite`
- `handoff.sqlite`
- `observability.sqlite`

------------------------------------------------------------
LEGAL LIFECYCLE
------------------------------------------------------------

11C.5 did **not** fabricate an impossible all-stores-non-empty state.

**WAITING_FOR_HUMAN:**

- checkpoint: **YES**
- HITL open request: **YES**
- observability: **YES** (`WAITING_FOR_HUMAN` / `HUMAN_WAIT_STARTED`)
- handoff: **NO**

**COMPLETED / READY_FOR_HANDOFF** (no-wait path):

- checkpoint: **YES** (lifecycle remains `READY_FOR_HANDOFF`)
- handoff: **YES**
- observability: **YES** (`HANDOFF_PERSISTED` then `RUN_COMPLETED`)
- HITL: **ABSENT**

`READY_FOR_HANDOFF` lifecycle state and `RUN_COMPLETED` observability state may coexist. `RUN_COMPLETED` means Constructor source professional work completed after durable handoff persistence. It does **not** mean Admission accepted, target execution, orchestration completion, or monthly plan approval.

------------------------------------------------------------
EXPLICITLY NOT PROVEN / NOT IMPLEMENTED
------------------------------------------------------------

- **AUTOMATIC_EXECUTION_CONTINUATION_AFTER_PROCESS_DEATH:** **NOT PROVEN**
- **PROCESS_INDEPENDENT_EXECUTION:** **NOT PROVEN**
- **PRODUCTION_RECOVERY_COORDINATOR:** **NOT IMPLEMENTED**
- **PRODUCTION_CROSS_STORE_RECOVERY_POLICY:** **NOT IMPLEMENTED**
- **RESUME_AUTHORITY:** **NOT IMPLEMENTED**
- **RECEIVER_ACK:** **NOT IMPLEMENTED**
- **TARGET_RUN:** **NOT IMPLEMENTED**
- **OWNERSHIP_TRANSFER:** **NOT IMPLEMENTED**
- **CROSS_STORE_ATOMICITY:** **NOT CLAIMED**
- **RUN_CONTROL_RESERVATION_REHYDRATED:** **NO**

Managed launcher remains **THREAD**. Persistent memory does **not** imply a persistent worker.

Persisted memory ≠ live authority.<br>
State reconstruction ≠ execution continuation.<br>
Recovery inconsistency **detectability** in this test harness ≠ production recovery **enforcement**.

------------------------------------------------------------
MEMORY / AUTHORITY LAW
------------------------------------------------------------

BUSINESS / PRODUCTION REALITY ≠ RUNTIME CHECKPOINT MEMORY ≠ HITL DECISION MEMORY ≠ HANDOFF TRANSFER MEMORY ≠ OBSERVABILITY / AUDIT MEMORY ≠ EXECUTION OWNERSHIP

Process B may reconstruct durable state. It must **not** reconstruct privileges.

Persisted `authorization_id_ref` is memory only, not a current authorization token.<br>
Persisted pending HITL request ≠ permission to resume.<br>
Persisted handoff ≠ permission for a receiver to act.<br>
`target_role` remains **INTENDED TARGET ROLE ONLY** (`MONTHLY_PLAN_ADMISSION_AGENT`).

------------------------------------------------------------
SECURITY
------------------------------------------------------------

EOS-SEC: **PASS**

- `shell=False`
- `tmp_path` runtime only
- no pickle
- no secrets persisted
- no product DB
- no Supabase writes
- no authority rehydration
- no real Shadow run
- MODEL IS NOT SECURITY BOUNDARY
- DATA ≠ INSTRUCTION

Process B uses the existing 11C.2 safe checkpoint wrapper, structured HITL reconstruction, existing handoff digest / column validation, and the existing 10.4/10.5 observability store. It does **not** reimplement those stores.

------------------------------------------------------------
FILE CREATION BOUNDARY
------------------------------------------------------------

11C.5 created **only** the test file.

It did **not** create:

- `shadow_recovery.py`
- Recovery Coordinator
- identity sidecar / fifth recovery store
- production contracts
- migrations

Real repository runtime root `C:\csv_fix\.runtime` was **NOT** created.

Tests use `tmp_path` and `resolve_constructor_shadow_runtime_paths(...)`.

------------------------------------------------------------
BOUNDARIES
------------------------------------------------------------

11C.5 did **NOT** modify:

- LangGraph runtime
- HITL store / contracts / resume
- checkpoint store
- handoff store
- observability
- ConstructorShadowComposition
- ManagedLauncher
- Run Control
- Control Room
- Query Port
- Supabase
- product data
- security layer
- Professional Passport

11D: **NOT STARTED**<br>
Real Shadow: **NOT STARTED**

Constructor professional implementation remains **10 / 10**. That is **not** completion of the entire Agent Runtime program.

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED: **8 / 8 PASS**<br>
CHECKPOINT REGRESSION: **30 / 30 PASS**<br>
HITL REGRESSION: **65 / 65 PASS**<br>
HANDOFF REGRESSION: **113 / 113 PASS**<br>
OBSERVABILITY PROCESS DURABILITY: **32 / 32 PASS**<br>
RUNTIME CONTROL: **115 / 115 PASS**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
REAL_RUNTIME_ROOT_CREATED: **NO**<br>
PRODUCT_DATA_CHANGED: **NO**<br>
SUPABASE_CHANGED: **NO**<br>
REAL_SHADOW_RUN: **NOT STARTED**

A pre-existing managed-launcher thread-exception warning on the intentional worker-failure test remains **NON_BLOCKING_NOT_REGRESSION**. 11C.5 did not introduce it and added no warning filter.

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `3a1e0fffe5e20417f1befa937a6effeaab51a1b2`<br>
MESSAGE: `test(agents): prove constructor process restart recovery`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **DONE** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **DONE** |
| 11C.3 Persistent HITL Store | **DONE** |
| 11C.4 Persistent Handoff Store | **DONE** |
| 11C.5 Integrated Reopen / Restart Proof | **DONE** |
| 11D Resume / Operator Path | **NOT STARTED** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |
| Agent Runtime program | **NOT COMPLETE** |

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Increment 11D — Resume / Operator Path**

Purpose: prove the bounded lawful transition:

`WAITING_FOR_HUMAN` → persisted Human Decision → authority / decision validity check → expected checkpoint identity verification → controlled resume → Reality Refresh → professional execution continues → observability / audit records the consequence.

11D must **NOT** become:

- full enterprise IAM
- full RBAC platform
- Digital Work Board
- cluster recovery system
- automatic worker restart
- Control Room redesign

Keep 11D minimal and bounded.

**NO PRODUCT BUSINESS WRITES.** Do **not** implement 11D in this checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **DONE** · Increment 11C.3: **DONE** · Increment 11C.4: **DONE** · Increment 11C.5: **DONE** · Increment 11D: **NOT STARTED** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-09-07
INCREMENT 11D
BOUNDED OPERATOR / RESUME PATH
STATUS: DONE
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **DONE**

**Purpose:** record the bounded operator-controlled HITL resume path. Documentation only. **Real Shadow is NOT started here.**

CODE COMMIT: `cb8a1b6fb779b1f723b4db1034c61c5105cfde5b`<br>
CODE MESSAGE: `feat(agents): add bounded operator resume path`<br>
BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSH: **SUCCESS** · LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
STAGE / ЭТАП
------------------------------------------------------------

Increment **11D** — Bounded Operator / Resume Path

11C.1: **DONE** · 11C.2: **DONE** · 11C.3: **DONE** · 11C.4: **DONE** · 11C.5: **DONE** · 11D: **DONE**

Constructor professional implementation: **10 / 10**<br>
Constructor Runtime v0.1: **READY_FOR_SHADOW**<br>
Agent Runtime program: **v0.1 READY FOR SHADOW VALIDATION**

This is **not** platform-wide production completion.

------------------------------------------------------------
WHAT WAS IMPLEMENTED / ЧТО СДЕЛАНО
------------------------------------------------------------

Modified:

- `agents/monthly_plan_constructor/hitl_resume.py`
- `agents/monthly_plan_constructor/langgraph_runtime.py`

Created:

- `tests/test_monthly_plan_constructor_operator_resume.py`

No IAM. No operator registry. No Control Room write UI. No Digital Work Board. No scheduler. No worker restart. No Recovery Coordinator. No new HITL decisions. No new event catalog. No product writes.

11D is a **bounded Runtime v0.1 operator resume path**.

------------------------------------------------------------
PROVEN CLAIMS
------------------------------------------------------------

- **EXPLICIT_OPERATOR_RESUME:** **PROVEN**
- **RESUME_EXECUTION_AUTHORIZATION:** **PROVEN**
- **HUMAN_OPERATOR_DECLARATION:** **VALIDATED**
- **LIVE_CONTEXT_REQUIRED:** **YES**
- **PERSISTED_AUTHORIZATION_REF_USED_AS_TOKEN:** **NO**
- **PERSIST_BEFORE_APPLY:** **PROVEN**
- **CHECKPOINT_BOUND_RESUME:** **PROVEN**
- **INTERRUPT_BOUND_RESUME:** **PROVEN**
- **STALE_DECISION_REJECTED:** **PROVEN**
- **IDENTICAL_RETRY:** **SAFE**
- **CONFLICTING_REPLAY:** **FAIL_CLOSED**
- **DOUBLE_EXECUTION:** **BLOCKED**
- **REALITY_REFRESH_AFTER_RESUME:** **PROVEN**
- **REALITY_REFRESH_FAILURE:** **FAIL_CLOSED_OR_REWAIT**
- **ABORT_PATH:** **PASS**
- **FRESH_PROCESS_OPERATOR_RESUME:** **PROVEN**
- **AUDITABLE_CONSEQUENCE:** **PROVEN**
- **MODEL_AUTHORITY:** **NONE**

------------------------------------------------------------
AUTHORITY LAW
------------------------------------------------------------

Human Decision ≠ Execution Authorization<br>
`actor_id` ≠ authenticated enterprise identity<br>
`authorization_id_ref` ≠ live authorization token<br>
Persisted HITL answer ≠ permission to execute<br>
Live `AgentExecutionContext` = bounded current resume execution authorization

**HUMAN_OPERATOR_DECLARATION:** validated structured attribution only.<br>
**HUMAN_IDENTITY_AUTHENTICATION:** **NOT IMPLEMENTED**<br>
**ENTERPRISE_IAM:** **NOT IMPLEMENTED**

`actor_id` does **not** authenticate a human person. Current architecture has no enterprise identity provider, IAM, or RBAC.

Resume execution authorization is the existing live `AgentExecutionContext`. It must be live, not expired, read-only as required by current tool policy, bound to the correct project and run, and valid under existing authorization validation.

ConstructorResumeCommand must declare `actor_type = HUMAN` and a non-empty bounded `actor_id` that is not a reserved application/host identity (`EXECUTION_OS_LOCAL_HOST`, `LOCAL_APPLICATION`). That is attribution, not cryptographic identity.

Persisted `authorization_id_ref` remains **METADATA / PROVENANCE ONLY**. Reissued live authorization is allowed. The persisted reference is **not** compared as a token that authorizes the new resume.

------------------------------------------------------------
WRITE ORDER
------------------------------------------------------------

Final controlled resume order:

1. read pending Human Decision Request
2. validate structured `ConstructorResumeCommand`
3. validate live execution authorization
4. validate HUMAN operator declaration
5. validate run / mission / interrupt
6. validate exact `expected_checkpoint_id`
7. persist accepted HITL answer (`record_answer`)
8. apply controlled resume
9. Reality Refresh
10. professional continuation
11. observability / audit

Decision persistence now occurs **BEFORE** professional apply.

`LIVE_PRE_RESUME_ANSWER_DURABILITY` is therefore implemented on this bounded path.

------------------------------------------------------------
CHECKPOINT / INTERRUPT BINDING
------------------------------------------------------------

Operator resume requires `expected_checkpoint_id` and exact equality with the current durable checkpoint.

Decision reviewed against checkpoint X may resume checkpoint X only.

If actual checkpoint ≠ `expected_checkpoint_id`: **FAIL CLOSED**. No fallback to latest. No silent command rebinding.

Resume binds to the exact current pending wait:

- `run_id`
- `mission_id`
- `interrupt_id`
- current `WAITING_FOR_HUMAN` lifecycle
- wait identity / wait ordinal as existing contracts require

Same real wait replay → same `interrupt_id`.<br>
New real wait → wait ordinal increments → new `interrupt_id`.

Wrong / stale interrupt: **FAIL CLOSED**.

------------------------------------------------------------
DECISION ALLOWLIST
------------------------------------------------------------

No new decision types.

Existing structured decisions only:

- `CLARIFY_SCOPE`
- `ABORT_RUN`

Structured parameter validation is preserved. Arbitrary dict payload does **not** become executable instruction.

**DATA ≠ INSTRUCTION.** Decision ≠ authorization.

------------------------------------------------------------
CRASH / RETRY LAW
------------------------------------------------------------

**CROSS_STORE_ATOMICITY:** **NOT CLAIMED**

Accepted windows:

- validated → crash before `record_answer` → durable truth is WAIT + no answer; retry allowed
- answer persisted → crash before apply → durable truth is WAIT + accepted answer; **same exact command only** may retry
- apply begins → execution advances → the new checkpoint is authority for future stale-command rejection
- audit event failure → no automatic repair invented
- Reality Refresh failure → existing professional fail-closed / WAIT / FAILED mapping remains authoritative

Identical answer replay: **IDEMPOTENT**<br>
Conflicting answer for the same interrupt: **FAIL CLOSED**<br>
Old command after checkpoint advances: must **not** execute professional work again (**DOUBLE_EXECUTION: BLOCKED**)

------------------------------------------------------------
REALITY REFRESH LAW
------------------------------------------------------------

`CLARIFY_SCOPE` resume does **not** continue from stale reality.

After an accepted Human Decision:

- stale artifacts remain cleared as existing code requires
- state enters revalidation
- existing `revalidate_constructor_resume_reality` performs a fresh secure read
- professional continuation is based on refreshed reality

If refreshed reality is ambiguous: a new legitimate WAIT is permitted.<br>
If refresh / security / domain failure: existing fail-closed behavior is preserved.

**ABORT_RUN** keeps existing abort/failure semantics. It does not reinterpret abort as clarify. No Reality Refresh if current design skips it. No handoff fabrication.

------------------------------------------------------------
FRESH PROCESS LAW
------------------------------------------------------------

11C.5 proved: Process B can reconstruct durable WAIT state.

11D now proves: fresh Process B does **NOT** continue automatically.

Process A:

- legitimate WAIT
- checkpoint + HITL + observability durable
- close / process exits

Process B:

- new Python interpreter
- reopens WAIT state
- receives an explicit operator command
- receives a **NEW** live `AgentExecutionContext` through the existing trusted issuer
- validates bounded resume authorization and operator declaration
- validates checkpoint / interrupt
- persists the accepted answer
- controlled resume
- Reality Refresh
- continuation / audit

Process B does **not** deserialize the old `AgentExecutionContext`. No context persistence. No secret persistence. No authority rehydration from a HITL row. A new `authorization_id` differing from the historical reference is expected.

Therefore:

- **FRESH_PROCESS_OPERATOR_RESUME:** **PROVEN**
- **AUTOMATIC_PROCESS_RECOVERY:** **NOT IMPLEMENTED**
- **AUTOMATIC_EXECUTION_CONTINUATION_AFTER_PROCESS_DEATH:** remains **NOT PROVEN**

------------------------------------------------------------
EXPLICITLY NOT IMPLEMENTED
------------------------------------------------------------

- **HUMAN_IDENTITY_AUTHENTICATION:** **NOT IMPLEMENTED**
- **ENTERPRISE_IAM:** **NOT IMPLEMENTED**
- **CONTROL_ROOM_WRITE_UI:** **NOT IMPLEMENTED**
- **DIGITAL_WORK_BOARD:** **NOT IMPLEMENTED**
- **AUTOMATIC_PROCESS_RECOVERY:** **NOT IMPLEMENTED**
- **PRODUCTION_RECOVERY_COORDINATOR:** **NOT IMPLEMENTED**
- **RECEIVER_ACK:** **NOT IMPLEMENTED**
- **TARGET_RUN:** **NOT IMPLEMENTED**
- **OWNERSHIP_TRANSFER:** **NOT IMPLEMENTED**
- **CROSS_STORE_ATOMICITY:** **NOT CLAIMED**

Control Room Page 53 remains observe-only. Start reservation remains separate. No persistent Run Control reservation. No scheduler. No worker restart.

------------------------------------------------------------
MEMORY / AUTHORITY LAW
------------------------------------------------------------

BUSINESS / PRODUCTION REALITY ≠ RUNTIME CHECKPOINT MEMORY ≠ HITL DECISION MEMORY ≠ HANDOFF TRANSFER MEMORY ≠ OBSERVABILITY / AUDIT MEMORY ≠ EXECUTION OWNERSHIP

Observability is **audit / evidence only**. It is not resume authority, IAM, a business repair engine, or Run Control authority.

MODEL IS NOT SECURITY BOUNDARY.<br>
DATA ≠ INSTRUCTION.

------------------------------------------------------------
BOUNDARIES
------------------------------------------------------------

11D did **NOT** modify:

- Control Room write UI / `pages/53_AI_Центр_управления_агентами.py`
- Run Control
- Managed Launcher
- Digital Work Board
- ConstructorShadowComposition
- candidate package / mission scope / secure-read / lifecycle profession modules
- durable checkpoint store module
- HITL contracts module
- shadow HITL / checkpoint / handoff store modules
- observability event catalog
- Supabase
- product data
- Professional Passport
- IAM / users / roles / JWT / OAuth / SSO / RBAC

Real repository runtime root `C:\csv_fix\.runtime` was **NOT** created.

Fresh-process tests use `tmp_path` only.

------------------------------------------------------------
TEST / REVIEW EVIDENCE
------------------------------------------------------------

TARGETED: **16 / 16 PASS**<br>
HITL REGRESSION: **65 / 65 PASS**<br>
RUNTIME / REALITY REGRESSION: **120 / 120 PASS**<br>
RESTART REGRESSION: **8 / 8 PASS**<br>
py_compile: **PASS**<br>
EOS-SEC: **PASS**<br>
Architecture drift: **NO**<br>
REAL_RUNTIME_ROOT: **ABSENT**<br>
PRODUCT_DATA_CHANGED: **NO**<br>
SUPABASE_CHANGED: **NO**<br>
REAL_SHADOW_RUN: **NOT STARTED**

------------------------------------------------------------
GIT EVIDENCE
------------------------------------------------------------

CODE COMMIT: `cb8a1b6fb779b1f723b4db1034c61c5105cfde5b`<br>
MESSAGE: `feat(agents): add bounded operator resume path`<br>
PUSH: **SUCCESS**<br>
LOCAL == UPSTREAM: **YES**

------------------------------------------------------------
PROGRAM POSITION
------------------------------------------------------------

| Item | Status |
|------|--------|
| Constructor professional / runtime implementation | **10 / 10 DONE** |
| Professional Passport | **DONE** |
| 11A Real-Data Candidate Assembler | **DONE** |
| 11B Shadow Runtime Composition Root | **DONE** |
| 11C Persistent Shadow Runtime Stores | **DONE** |
| 11C.1 Runtime Root + Dependency Gate | **DONE** |
| 11C.2 Durable SQLite Checkpointer | **DONE** |
| 11C.3 Persistent HITL Store | **DONE** |
| 11C.4 Persistent Handoff Store | **DONE** |
| 11C.5 Integrated Reopen / Restart Proof | **DONE** |
| 11D Bounded Operator / Resume Path | **DONE** |
| Constructor Runtime v0.1 | **READY_FOR_SHADOW** |
| Agent Runtime program | **v0.1 READY FOR SHADOW VALIDATION** |
| Real September Shadow run | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

------------------------------------------------------------
FREEZE DECISION
------------------------------------------------------------

**CONSTRUCTOR_RUNTIME_V0_1:** **READY_FOR_SHADOW**

**ARCHITECTURAL EXPANSION:** **FROZEN UNTIL SHADOW RESULTS**

Meaning: no new runtime layers, no IAM, no Control Room write redesign, no Digital Work Board, no automatic process scheduler/recovery, no receiver ACK, no target run, no ownership transfer, no Admission implementation until Shadow reveals a real blocking requirement.

------------------------------------------------------------
NEXT
------------------------------------------------------------

**Constructor Shadow Preparation / Real September Shadow**

The primary question is now professional, not architectural:

Can Constructor independently form the correct monthly candidate package from real authoritative production reality with acceptable accuracy, completeness, explainability, and manual-review cost?

Shadow remains **blind**:

- the human manual list **MUST NOT** be input or hint
- it is benchmark only **AFTER** the agent package is frozen

**NO PRODUCT BUSINESS WRITES** in this documentation checkpoint.

Increment 11A: **DONE** · Increment 11B: **DONE** · Increment 11C.1: **DONE** · Increment 11C.2: **DONE** · Increment 11C.3: **DONE** · Increment 11C.4: **DONE** · Increment 11C.5: **DONE** · Increment 11D: **DONE** · Constructor Runtime v0.1: **READY_FOR_SHADOW** · Constructor: **10 / 10**

============================================================
CHECKPOINT — 2026-10-08 — CONSTRUCTOR RUNTIME-A/B
HUMAN REVIEW + HUMAN CONFIRM + DOCUMENTATION SYNC
============================================================

PROGRAM:
Monthly Planning Agentic Orchestration

AGENT:
MONTHLY_PLAN_CONSTRUCTOR

BRANCH:
`wip/increment-11c-persistent-shadow-stores`

HEAD:
`51062f4b7f889800e7207da995635767904b940f`

RUNTIME-A COMMIT:
`6fadb815d7970111e033386cb188a6e9393e148d`

RUNTIME-B COMMIT:
`51062f4b7f889800e7207da995635767904b940f`

------------------------------------------------------------
PROFESSIONAL RUNTIME STATES (CURRENT)
------------------------------------------------------------

- `WAITING_FOR_HUMAN_REVIEW`
- `APPLYING_HUMAN_REVIEW`
- `REVIEWED_PACKAGE_READY` — **not** completion
- `WAITING_FOR_HUMAN_CONFIRM` — **not** completion
- `APPLYING_HUMAN_CONFIRM`
- `PROFESSIONAL_WORK_COMPLETED` — professional terminal after Human Confirm

Human Confirm is required for the professional completion path.
No direct `REVIEWED_PACKAGE_READY` → completion.

------------------------------------------------------------
COMPLETION ROUTES (OPERATIONAL TRUTH)
------------------------------------------------------------

A. LEGACY HANDOFF ROUTE

`READY_FOR_HANDOFF` → durable handoff persistence → `RUN_COMPLETED`

B. PROFESSIONAL HUMAN-CONFIRM ROUTE

`REVIEWED_PACKAGE_READY`
→ `WAITING_FOR_HUMAN_CONFIRM`
→ `HumanConfirmEvent`
→ `PROFESSIONAL_WORK_COMPLETED`
→ `RUN_COMPLETED`
with `handoff_id = None` and **no** `HANDOFF_PERSISTED`

`RUN_COMPLETED` means only that the Constructor run completed through one valid Constructor completion route.

`RUN_COMPLETED` alone does **not** mean: `HANDOFF_PERSISTED`, receiver accepted, ownership transferred, Executability accepted, monthly commitment approved, Passport approved, or orchestration completed.

`HANDOFF_PERSISTED` means only durable handoff persistence — not receiver ACK / ownership / orchestration.

Authoritative distinction uses lifecycle status, typed `handoff_id`, presence/absence of handoff events, and structured semantic occurrence identity. Observability `detail` remains non-authoritative (§11 / AGENT_RUN_CONTROL).

AGENT_RUN_CONTROL §8 synchronized in this documentation checkpoint.

------------------------------------------------------------
ARCHITECTURAL REUSE PROOF #1 — PASS
------------------------------------------------------------

Human Review was connected to the existing digital-worker infrastructure without:

- second runtime
- second HITL engine
- new DB
- new persistence engine
- new security subsystem
- new managed launcher

Reused: LangGraph runtime · durable checkpoint · HITL infrastructure · security boundary · managed launcher.

Meaning: a professional capability can attach to the common Digital Worker Platform as specialization.

------------------------------------------------------------
ARCHITECTURAL REUSE PROOF #2 — PASS
------------------------------------------------------------

Human Confirm reused:

- runtime
- checkpoint
- HITL infrastructure
- professional resume pattern
- lifecycle extension pattern
- security boundary
- managed launcher

No new core infrastructure · no second runtime · no second HITL engine · no new DB · no new persistence engine.

Classification: **SPECIALIZATION EXTENSION** — not **NEW INFRASTRUCTURE**.

------------------------------------------------------------
DIGITAL WORKFORCE PLATFORM PRINCIPLE (EMERGING)
------------------------------------------------------------

Supported by two implementation proofs (#1 and #2):

> Common digital-worker infrastructure is built once.
> Professional capabilities are attached as specializations
> unless a genuinely new capability class requires new infrastructure.

This does **not** claim the whole platform is frozen or production-complete.

------------------------------------------------------------
CURRENT CONSTRUCTOR STATUS (HONEST)
------------------------------------------------------------

| Item | Status |
|------|--------|
| Professional contracts | **COMPLETE** |
| Professional runtime | **COMPLETE THROUGH HUMAN CONFIRM** |
| Human Review runtime | **DONE** |
| Human Confirm runtime | **DONE** |
| Checkpoint restart semantics | **TEST_PROVEN** |
| Live process restart Level 2 | **PROVEN** (clean new-interpreter restore) |
| Unclean crash recovery Level 3 | **NOT TESTED** |
| Full Constructor live proof | **IN PROGRESS** (Phases 0–4A PASS) |
| Professional observability detail | **GAP** |
| Control Room professional visualization | **GAP** |
| Constructor V0.1 | **NOT YET FROZEN** |
| Receiver ACK / ownership transfer | **NOT DONE** |
| Executability Agent integration | **NOT STARTED** |
| Admission Agent | **NOT STARTED** |

Do **not** overclaim: unclean crash recovery proven, professional Control Room complete, DYNAMIS Execution Fabric fully implemented, Constructor V0.1 frozen, full live proof complete.

============================================================
CHECKPOINT — 2026-10-08
FULL CONSTRUCTOR LIVE PROOF
PROGRESS THROUGH PHASE 4A
STATUS:
IN PROGRESS
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **LIVE PROOF IN PROGRESS**

**Purpose:** record authoritative live-proof progress before machine switch. Documentation only. **No second Human Review. No Human Confirm. No code/tests/product changes.**

BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
PUSHED BASE BEFORE THIS DOC: `e084f44265f590f822f553b97c6fe8e591946dc0`

------------------------------------------------------------
FULL CONSTRUCTOR LIVE PROOF = IN PROGRESS
------------------------------------------------------------

| Phase | Result |
|------|--------|
| PHASE 0 — read-only mission probe | **PASS** |
| PHASE 1 — Process A autonomous run to Human Review wait | **PASS** |
| PHASE 2 — Process B new-interpreter restore (Level 2) | **PASS / PROVEN** |
| PHASE 3 — Human Review / correction loop | **PASS / PROVEN** |
| PHASE 4A — clarification probe BOQ 2041-01-22-02 | **PASS** |
| Second Human Review | **NOT STARTED** |
| Human Confirm | **NOT REACHED** |
| PROFESSIONAL_WORK_COMPLETED / RUN_COMPLETED | **NO** |
| Constructor V0.1 freeze | **NOT FROZEN** |
| Full live proof | **NOT COMPLETE** |

------------------------------------------------------------
PHASE 0 = PASS
------------------------------------------------------------

Real mission:

- project: `PRJ_001_БХК`
- month: `октябрь-2026`
- facility: `16160-13`
- discipline: `Вентиляция`

Real candidate count = **2**

------------------------------------------------------------
PHASE 1 = PASS
------------------------------------------------------------

- `run_id`: `run-e1bed671-8ec6-42a4-a96d-c01865434baa`
- `mission_id`: `live-proof-mission-20261008T152235Z-40e1f516`
- `candidate_package_id`: `f2545f20-4db7-4aa7-821f-c9b3da9dd403`
- autonomous runtime reached `WAITING_FOR_HUMAN_REVIEW`
- no automatic human decision
- no handoff
- no `RUN_COMPLETED`
- no product writes

------------------------------------------------------------
PHASE 2 = PASS
LIVE PROCESS RESTART LEVEL 2 = PROVEN
------------------------------------------------------------

- new Python process restored same run / mission / package / wait
- restore from durable checkpoint only
- no rebuild from reality
- observability event count **18 → 18**
- no duplicate semantic events
- unclean crash recovery **NOT TESTED**

------------------------------------------------------------
PHASE 3 = PASS
HUMAN REVIEW / CORRECTION LOOP = PROVEN
------------------------------------------------------------

Human decisions (user-authorized live-proof actor `human-owner-live-proof`):

- BOQ `2041-01-22-02` → `REQUIRES_CLARIFICATION`
- BOQ `2041-01-27-02` → `REMOVE`

`reviewed_package_id`:
`4167aa7d8e54825fba432d5855334581242a48c494b9009144c608fba843deba`

Result:

- `INCLUDED` **0**
- `EXCLUDED` **1**
- `UNRESOLVED` **1**
- returned to `WAITING_FOR_HUMAN_REVIEW` (correction loop / wait ordinal **2**)
- Human Confirm **NOT** reached
- `RUN_COMPLETED` **NO**
- handoff **NO**
- product write **NO**

------------------------------------------------------------
PHASE 4A = PASS
CLARIFICATION PROBE — BOQ 2041-01-22-02
------------------------------------------------------------

Read-only probe (no resume, no new HumanReviewEvent, no runtime mutation):

| Field | Value |
|------|--------|
| source quantity | **16.08 m²** |
| manual executed before system | **7.0 m²** |
| planning remaining | **9.08 m²** |
| already planned | **9.07 m²** |
| available (float) | **0.00999999999999801** |
| exact Decimal result | **0.01 m²** |

Classification: **AUTHORITATIVE_DATA_INSUFFICIENT**

Important:

- **0.01 m² is NOT the same floating-point residual as candidate 2.**
- Candidate 1: exact **0.01** at stored precision, but remaining is accounting-derived from `manual_executed_before_system` and is **not** a measured/verified physical remainder.
- Current data cannot prove real executable physical work vs accounting/rounding leftover.
- Labor remains: **UNRESOLVED**
- ADD would professionally resolve: **NO**
- Recommended Human decision remains: **REQUIRES_CLARIFICATION**
- Existing quantity tolerance law: **NONE**
- Existing minimum executable quantity law: **NONE**

------------------------------------------------------------
CURRENT LIVE WAIT (AUTHORITATIVE)
------------------------------------------------------------

| Binding | Value |
|------|--------|
| `run_id` | `run-e1bed671-8ec6-42a4-a96d-c01865434baa` |
| lifecycle | `WAITING_FOR_HUMAN_REVIEW` |
| `interrupt_id` | `eos-int-d0901509cfb68e231ee38be2eac63972` |
| `wait_ordinal` | **2** |
| `expected_checkpoint_id` | `1f1c3390-2d00-6e89-8006-b5a400751a02` |
| `reviewed_package_id` | `4167aa7d8e54825fba432d5855334581242a48c494b9009144c608fba843deba` |

**NEXT STEP:** second Human Review only after clarification of BOQ `2041-01-22-02`.

Constructor V0.1: **NOT FROZEN**<br>
Full live proof: **NOT COMPLETE**

------------------------------------------------------------
OPEN FINDINGS
------------------------------------------------------------

**FINDING 1** — BOQ `2041-01-27-02`

Floating-point residual ≈ `2.22e-15` admitted as candidate.
Possible future epsilon / tolerance rule.
Status: **OPEN / NOT FIXED.**

**FINDING 2** — BOQ `2041-01-22-02`

Exact **0.01 m²** accounting remainder, but physical executability is not proven.
Possible future quantity provenance / physical remaining verification / minimum executable quantity law.
Status: **OPEN / NOT FIXED.**

------------------------------------------------------------
RUNTIME PORTABILITY (MACHINE SWITCH WARNING)
------------------------------------------------------------

Current live run is stored **locally** in:

- `.runtime/shadow/constructor/checkpoints.sqlite`
- `.runtime/shadow/constructor/hitl.sqlite`
- `.runtime/shadow/constructor/observability.sqlite`

These files **MUST NOT** be committed.

Git preserves code + documentation, **NOT** the active local run.

On another computer tomorrow, the live run will **not** automatically exist unless those local runtime files are copied by an explicit offline procedure outside Git.

------------------------------------------------------------
NEXT
------------------------------------------------------------

1. Clarify BOQ `2041-01-22-02` (0.01 m²) under Human Authority.
2. Second Human Review resume against wait ordinal **2** (same machine / restored runtime DBs).
3. If package becomes confirmable: Human Confirm → `PROFESSIONAL_WORK_COMPLETED` → `RUN_COMPLETED` without handoff for this mission shape.
4. Optional later: unclean crash recovery (Level 3); professional observability + Control Room visualization.
5. Then: Constructor V0.1 freeze.
**No second agent before Constructor V0.1 freeze.**

**NO PRODUCT BUSINESS WRITES** in this documentation checkpoint.
**NO CODE / TESTS / DB / SUPABASE CHANGES** in this documentation checkpoint.
**NO `.runtime/*.sqlite` IN GIT.**

============================================================
CHECKPOINT — 2026-10-09
FULL CONSTRUCTOR LIVE PROOF
STATUS:
BACKEND / RUNTIME LIVE PROOF COMPLETE
CONSTRUCTOR V0.1:
NOT FROZEN
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · STATUS: **BACKEND / RUNTIME LIVE PROOF COMPLETE · NOT FROZEN**

**Purpose:** record the completed real-runtime professional live proof and the replay classification. Documentation only. **No new Constructor run. No replay. No production code, tests, database, runtime stores, Supabase, Control Room, requirements, or .env changes.**

BRANCH: `wip/increment-11c-persistent-shadow-stores`<br>
CODE HEAD AT PROOF: `733b643c8e899379441363ca018f20eac9b337fd`

The 2026-10-08 checkpoint remains the in-progress record of `run-e1bed671-8ec6-42a4-a96d-c01865434baa` on the previous machine. That local runtime is not this proof. The authoritative completed run is the fresh run below.

------------------------------------------------------------
AUTHORITATIVE LIVE RUN
------------------------------------------------------------

| Binding | Value |
|------|--------|
| `run_id` | `run-119f4976-8d57-464d-b4d1-629a4128302d` |
| `mission_id` | `live-proof-mission-20261009T112532Z-9e64c943` |
| project | `PRJ_001_БХК` |
| month | `октябрь-2026` |
| facility | `16160-13` |
| discipline | `Вентиляция` |
| Candidate Package | `44b0e6d8-9f61-4076-93bb-644b773b74a6` |
| Reviewed Package | `db6ef3ebdd7a53ab22c61ffc6b9dfac01941c1cf0bb94271ec02a5471d01f8fb` |
| Human Confirm Event | `cfm-ea66c685c2d142538c8282e464db6a59` |
| `RUN_COMPLETED` Event | `crt-evt-02f77309f767f93aed3e40853de81d3633fb7364ded8746e5c18f561fbfe72a1` |
| final checkpoint | `1f1c3de5-3ea0-6dc3-8008-10931726e752` |
| final lifecycle | `PROFESSIONAL_WORK_COMPLETED` |

Human Review decisions, actor `human-owner-live-proof`:

- BOQ `2041-01-22-02` → `REMOVE` (`rev-774a7e96354d4cd7838ac7299ac3d97d`)
- BOQ `2041-01-27-02` → `REMOVE` (`rev-ed1c0866b4824b52be8c3ec5e7486ef3`)

Reviewed result: included **0** · excluded **2** · unresolved **0**.

------------------------------------------------------------
FULL PROFESSIONAL PATH = LIVE PROVEN
------------------------------------------------------------

Real Project Reality
→ Mission
→ autonomous source/scope processing
→ Candidate Package
→ `WAITING_FOR_HUMAN_REVIEW`
→ Human Review
→ Reviewed Candidate Package
→ `WAITING_FOR_HUMAN_CONFIRM`
→ Human Confirm
→ `PROFESSIONAL_WORK_COMPLETED`
→ `RUN_COMPLETED`

| Claim | Status |
|------|--------|
| Full professional path | **LIVE PROVEN** |
| Human Review process restart | **LIVE PROVEN** |
| Human Confirm process restart | **LIVE PROVEN** |
| Durable checkpoint recovery | **LIVE PROVEN** |
| `HumanConfirmEvent` exactly once | **LIVE PROVEN** |
| `RUN_COMPLETED` exactly once | **LIVE PROVEN** |
| Professional completion without handoff | **LIVE PROVEN** |
| `HANDOFF_CREATED` | **0** |
| `HANDOFF_PERSISTED` | **0** |
| `handoff_id` | **NONE** |
| Admission started | **NO** |
| Executability started | **NO** |
| Product data writes | **NO** |

`RUN_COMPLETED` on this path has `completion_source = HUMAN_CONFIRM`, `stage_id = RUN_COMPLETION`, `node_name = human_confirm_wait`, and `handoff_id = null`. Semantic completion count = **1**.

------------------------------------------------------------
REPLAY / IDEMPOTENCY CLASSIFICATION
------------------------------------------------------------

**SAME-WAIT CONFIRM IDEMPOTENCY: TEST-PROVEN**

Not live-proven as a separate durable graph replay.

Existing law:

same `confirm_event_id` + identical payload, within the current `WAITING_FOR_HUMAN_CONFIRM` sequence → the first semantic event is retained and the duplicate collapses.

Conflicting payload or a second confirm identity → fail closed.

**POST-COMPLETION STALE CONFIRM REPLAY: LIVE PROVEN SAFE STALE REJECTION**

| Fact | Value |
|------|--------|
| old confirm-wait checkpoint | `1f1c3dd0-3cf9-6cec-8007-b448806e4000` |
| current completed checkpoint | `1f1c3de5-3ea0-6dc3-8008-10931726e752` |
| rejection | `require_durable_resume_checkpoint` |
| reason | `expected_checkpoint_id mismatch` |

After rejection the durable state stayed:

- lifecycle `PROFESSIONAL_WORK_COMPLETED`
- `HumanConfirmEvent` count **1**
- `RUN_COMPLETED` count **1**
- semantic completion count **1**
- `HANDOFF_CREATED` **0**
- `HANDOFF_PERSISTED` **0**
- semantic mutation **NO**
- architecture defect **NO**

Law:

A HUMAN DECISION IS BOUND TO A SPECIFIC DURABLE WAIT REALITY.
A STALE DECISION MUST NOT BE REBOUND TO A NEWER REALITY.

------------------------------------------------------------
ORIGINAL REPLAY SCRIPT FINDING
------------------------------------------------------------

Original post-completion replay design: **PARTIALLY INCORRECT**

It attempted to prove same-wait idempotency by replaying an old `WAITING_FOR_HUMAN_CONFIRM` checkpoint after the durable thread had already advanced to `PROFESSIONAL_WORK_COMPLETED`.

These are different contracts:

1. same-wait duplicate replay
2. stale post-completion resume

The runtime correctly enforced #2. This is not a Constructor failure.

------------------------------------------------------------
LIVE-PROOF HARNESS FINDING
------------------------------------------------------------

The initial Human Confirm proof script exited code **3** because its reporting check did not correctly unwrap stored observability detail.

An independent checkpoint and observability read confirmed `completion_source = HUMAN_CONFIRM`.

Classification: **LIVE-PROOF / REPORTING HARNESS DEFECT**

This is not a professional runtime defect. Not fixed in this documentation increment.

------------------------------------------------------------
KNOWN DOMAIN FINDINGS / DEFERRED
------------------------------------------------------------

**A.** BOQ `2041-01-27-02` produced available quantity of approximately `2.22e-15` from a floating-point residual.

Future requirement: explicit quantity epsilon / tolerance law.

**B.** BOQ `2041-01-22-02` produced an exact accounting remainder of `0.01`. Current authoritative data cannot prove that this represents physically executable remaining work.

Future requirements:

- quantity provenance
- physical remainder verification
- minimum executable quantity / resolution law

These are domain and data-quality improvements. Constructor is not changed for them in this increment.

------------------------------------------------------------
NOT PROVEN / NOT CLAIMED
------------------------------------------------------------

| Item | Status |
|------|--------|
| Unclean crash recovery | **NOT TESTED** |
| Same-wait Confirm idempotency | **TEST-PROVEN**, not separately live-proven |
| Receiver ACK | **NOT MODELED** |
| Target agent run | **NOT MODELED** |
| Ownership transfer | **NOT PROVEN** |
| Admission acceptance | **NOT CLAIMED** |
| Executability acceptance | **NOT CLAIMED** |
| Monthly commitment approval | **NOT CLAIMED** |
| Orchestration completion | **NOT CLAIMED** |

------------------------------------------------------------
ACCEPTANCE STATUS
------------------------------------------------------------

CONSTRUCTOR V0.1 BACKEND / RUNTIME LIVE PROOF: **COMPLETE**

Constructor overall: **NOT FROZEN**

Remaining before V0.1 Freeze:

1. professional Control Room / Human Surface visualization
2. short final defect/deferred review
3. final Constructor V0.1 freeze checkpoint
4. Constructor Professional Passport AS BUILT V0.1 after freeze

No second professional agent before Constructor freeze.

**NO PRODUCT BUSINESS WRITES** in this documentation checkpoint.
**NO CODE / TESTS / DB / SUPABASE / RUNTIME STORE CHANGES** in this documentation checkpoint.
**NO `.runtime/*.sqlite` IN GIT.**
**NO NEW CONSTRUCTOR RUN. NO REPLAY.**

============================================================
CHECKPOINT — 2026-10-12
ROW DECISIONS + HUMAN SURFACE V0.4–V0.6E
STATUS:
CODE ACCEPTED
CONSTRUCTOR:
NOT COMPLETE
NOT FROZEN
============================================================

PROGRAM: Monthly Planning Agentic Orchestration · CURRENT AGENT: MONTHLY_PLAN_CONSTRUCTOR · BRANCH: `wip/increment-11c-persistent-shadow-stores`

Documentation only. No new Constructor run. No database change. `web/db.sqlite3` is not part of this checkpoint.

------------------------------------------------------------
CODE COMMITS
------------------------------------------------------------

| Commit | Message |
|------|--------|
| `4e80b33551856439129d45a110e0c9272c8499c2` (`4e80b33`) | `feat(agents): record constructor row-level decisions` |
| `e71b3405144df927788ba142af3d5babe2207c23` (`e71b340`) | `feat(agents): complete constructor human surface workspace` |

The second message means the Human Surface workspace is accepted. It does not mean Constructor is complete.

------------------------------------------------------------
ROW-LEVEL DECISIONS — ACCEPTED
------------------------------------------------------------

`4e80b33` records one decision for each source scope row.

- `ConstructorRowDecisionRecord`
- candidate / exclusion outcome
- reason
- invalid rows also receive a decision
- `row_decisions` are included in the proposal
- `row_decisions` pass through lifecycle
- `row_decisions` are allowed in the durable checkpoint
- the real-data assembler keeps decisions aligned with input rows
- BOQ partition returns kept + dropped
- the previous filter contract remains as a compatibility wrapper
- Row Decision tests are accepted with that commit

This layer does not finish Constructor.

------------------------------------------------------------
HUMAN SURFACE V0.4–V0.6E — ACCEPTED
------------------------------------------------------------

`e71b340` is the operator surface. It reuses the existing Constructor launcher. It does not write the product database.

**V0.4.** Global Quick Command. Text and voice are input. Voice transcription is not connected. Parse → preview → explicit apply. Real Work Context selectors.

**V0.5.** Full title identifiers. Mission Preview. Explicit ЗАПУСТИТЬ. Existing Constructor launcher/runtime is reused. Double-launch protection. `run_id` binding. No direct UI database write.

**V0.6.** Project, Month, contour, employee, and assignment are required. Queue, title, discipline, system, and package are optional narrowing filters. A broad scope is one mission and one run. An empty optional filter stays unrestricted inside the remaining context.

**V0.6A.** Queue is not sent to Constructor as `queue_scope`. Queue resolves through the authoritative work-context catalog into facilities. Selected titles intersect that facility set. An invalid queue/title combination fails closed.

**V0.6B.** Active `run_id` and `mission_id` stay bound to the Human Surface launch. An older run cannot masquerade as the new one.

**V0.6D.** Durable mission recovery after browser or session refresh. Session state is not authority. Only one matching unfinished Human Surface Constructor mission is restored. Ambiguity fails closed. Recovery never starts a new mission.

**V0.6E.** These blocks stay visible:

5. Результат работы
6. Решение человека
7. Итог
8. Передать дальше
9. Временный XLSX

Raw source rows are not shown as the professional result. HITL actions stay disabled and read-only until a safe command port is connected. The temporary pre-admission XLSX is built only from the professional Constructor result. The XLSX action is disabled when that result is absent. The workbook has `00_Свод`, dynamic discipline sheets, `98_Требует_решения`, and `99_Исключено`. The hierarchy is Month → Project → Queue → Title → Discipline → System → Package → Work Item, then master, crew, and week columns. Master, crew, and week values are not fabricated. Strings that would start an Excel formula stay text.

The XLSX is a temporary pre-admission production artifact. It is not an approved monthly commitment.

Live browser visual review of Page 53: **NOT PROVEN**. Tests are not browser proof.

------------------------------------------------------------
PROFESSIONAL RESULT / CONTROL ROOM READ LAYER
------------------------------------------------------------

- Constructor professional result reader is read-only.
- Query Port can read the professional result and the decision registry.
- DTO and presentation contracts were added in `e71b340`.
- Human Surface has no right to write Constructor persistence directly.
- Raw source data is not the digital employee's work result.

------------------------------------------------------------
AUTHORITY
------------------------------------------------------------

VOICE/TEXT → PARSE → COMMAND DRAFT → HUMAN PREVIEW → HUMAN CONFIRMATION → SAFE COMMAND PORT → AUTHORITATIVE ACTION

LLM IS NOT A SECURITY BOUNDARY.

UI DOES NOT WRITE DATABASE DIRECTLY.

Persistent session state is not execution authority.

Recovery cannot create a run.

------------------------------------------------------------
LIVE STATE — SEPTEMBER RUN, NOT OCTOBER EVIDENCE
------------------------------------------------------------

Constructor: **NOT COMPLETE**. Constructor: **NOT FROZEN**.

| Binding | Value |
|------|--------|
| `run_id` | `run-830bc0c5-5a10-4ab6-9a19-da822662e041` |
| `mission_id` | `mission-hs-0fb900b75f850c2d21ae53aa` |
| project | `PRJ_001_БХК` |
| month | `сентябрь-2026` |
| facilities | `16160-13`, `16160-17` |
| lifecycle | `REALITY_LOADED` |
| operational status | `RUNNING` |
| reality rows | **530** |
| Candidate Package | **NOT PRESENT** |
| Row Decisions | **0** |
| Professional result | **NOT AVAILABLE** |

Do not reuse this September run as October evidence.

The earlier narrow live proof (`run-119f4976-8d57-464d-b4d1-629a4128302d`) already showed that the Constructor backend can pass this path on a narrow mission. That proof is not this run.

------------------------------------------------------------
OPEN RUNTIME DEFECT
------------------------------------------------------------

`REALITY_LOADED` → `PACKAGE_BUILT`

The next technical cycle investigates only why this broad Human Surface run, after loading 530 rows, does not advance:

`REALITY_LOADED` → `PACKAGE_BUILT` → `LABOR_RESOLVED` → Row Decisions → `WAITING_FOR_HUMAN_REVIEW` → Professional Result

Do not reopen Human Surface, Work Context, queue → facilities resolution, `run_id` binding, recovery, or the XLSX architecture.

------------------------------------------------------------
NEXT
------------------------------------------------------------

1. Commit this documentation checkpoint separately.
2. Push the current WIP branch.
3. Confirm local HEAD equals upstream.
4. Leave the worktree clean except the allowed untracked `web/db.sqlite3`.
5. Stop.

The following work cycle fixes only `REALITY_LOADED` → `PACKAGE_BUILT`. After that fix, create one new October mission. Do not reuse the current September mission.

**NO PRODUCT BUSINESS WRITES** in this documentation checkpoint.
**NO CODE / TESTS / DB / SUPABASE / RUNTIME STORE CHANGES** in this documentation checkpoint.
**NO `.runtime/*.sqlite` IN GIT.**
**NO `web/db.sqlite3` IN GIT.**
**NO NEW CONSTRUCTOR RUN. NO REPLAY.**

============================================================
CHECKPOINT — 2026-12-09 — PSAA v0.2 DOCUMENTATION POINTER
============================================================

Этот checkpoint только указывает журнал PSAA. Записи Constructor выше не переписываются. Снимок Constructor в начале файла остаётся его собственной позицией. Открытый дефект `REALITY_LOADED` → `PACKAGE_BUILT` этим указателем не закрывается и не переносится в PSAA.

PSAA continuation: [PSAA_DEVELOPMENT_PROGRESS.md](PSAA_DEVELOPMENT_PROGRESS.md)<br>
Требования: [PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md](PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md)<br>
Кодовый baseline PSAA на момент указателя: `aa0fd07922e721134ecefb07434932474905bdf2`<br>
Последний подтверждённый набор PSAA: **486 PASS**<br>
Independent external research: **NOT PROVEN**<br>
Production readiness: **NOT PROVEN**

Следующая работа PSAA — компактная диагностика S11, затем I2-B. Новый платный запуск без нового явного разрешения владельца не выполнять. Файл полномочия вне Git не удалять.
