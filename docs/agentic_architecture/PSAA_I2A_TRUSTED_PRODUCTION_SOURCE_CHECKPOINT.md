# PSAA I2-A — Trusted Production Source Checkpoint

Compact documentation checkpoint for the I2-A code already committed.
**Not** a new master architecture. **Not** a second progress journal.
**Not** a production-readiness declaration. **Not** I2-B.

Canonical references:

- Profession: [`PRODUCTION_SHIFT_AUDITOR_PROFESSIONAL_PASSPORT_V0_1.md`](PRODUCTION_SHIFT_AUDITOR_PROFESSIONAL_PASSPORT_V0_1.md)
- Core freeze: [`PSAA_PROFESSIONAL_CORE_COMPLETION_V0_1.md`](PSAA_PROFESSIONAL_CORE_COMPLETION_V0_1.md)
- Previous integration: [`PSAA_I1_MANAGED_RUNTIME_CHECKPOINT.md`](PSAA_I1_MANAGED_RUNTIME_CHECKPOINT.md)
- Requirements v0.2: [`PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md`](PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md)
- Agentic law: [`ARCHITECTURE_BASELINE.md`](ARCHITECTURE_BASELINE.md)
- Security: `security/*.md` (EOS-SEC)
- Methodology: Lessons_2 (external READ-ONLY)

Constructor journal [`AGENT_RUNTIME_PROGRESS.md`](AGENT_RUNTIME_PROGRESS.md) is **not** rewritten here.
The v0.1 passport is **not** rewritten as v0.2.

---

## 1. AUTHORITATIVE GIT CHECKPOINT

| Field | Value |
|-------|--------|
| Branch | `wip/increment-11c-persistent-shadow-stores` |
| Code commit | `4471aa38f795798ae4fdef999cb84fd9c5c375da` |
| Message | `feat(agents): connect PSAA to trusted production source` |
| Commit date | 2026-11-26 |
| Documentation date | 2026-12-09 |
| Professional Core v0.1 | **FROZEN** |
| Skill engines | **12/12**, unchanged by I2-A |
| I2-B | **NOT STARTED** |
| Architecture Drift | **NO** |

This file records the code that is already on that commit. It does not move HEAD.

---

## 2. ACCEPTED CODE PATH

```
AgentExecutionContext
  → load_shift_daily_progress
  → EOS-SEC trusted READ
  → services/psaa_shift_read_service.py
  → daily_progress_active
  → rows_to_shift_audit_input
  → ProductionSourceSnapshot (process-local)
  → PsaaManagedRuntimeLauncher
  → assess_shift
```

Constant `SOURCE_ACQUISITION_PATH` in `production_source.py` names that chain.
Default loader is the existing tool façade. Tests may inject `read_loader`.
The injected loader is not a live Supabase call.

I2-A does **not** persist durable history. The snapshot field
`durable_history_persisted` is false. A content hash is **not** a source version.

---

## 3. WHAT THE COMMITTED CODE DOES

| Piece | Role |
|-------|------|
| `TrustedProductionAuditInputResolver` | Authorized production resolver for the managed launcher |
| `ProductionSourceSnapshot` | Immutable process-local copy of the rows that were read |
| `build_trusted_production_audit_input_resolver` | Factory. Default loader is the trusted tool |
| `rows_to_shift_audit_input` | Existing grain checks. Refuses mixed project, crew, date, shift, or crew size |
| `tests/test_psaa_i2a_production_source.py` | Deterministic tests through an injected loader |

The read service selects `airtable_record_id`, `project_code`, `work_date`,
`shift_type`, `crew_id`, `crew_size`, `foreman`, `facility_building`,
`construction_discipline`, `boq`, `boq_name`, `unit_of_measure`,
`quantity_today`, `direct_work_hours`, `productive_work_hours`, `idle_hours`,
`idle_reason`, `operation_type`, `operation_quantity`,
`operation_main_parameter`, `operation_location`, `operation_comment`,
`comment_foreman`, `system_label`, `iwp_id`. Row limit is 5000.

The mapper carries project, date, shift, crew, one consistent `crew_size`,
foreman, facility, discipline, operation name, `direct_work_hours` as
`HOUR_FIELD_UNPROVEN`, quantity, unit, and source record ids.
`source_version_ref` stays empty. Productive hours, idle, location, main
parameter, system, IWP, and comments are selected and not mapped into
`ShiftAuditInput`. Mapping those already-read fields is a later increment.

Known limitations stored on every snapshot:

- `LEGACY_BHK_AIRTABLE_SYNC_OVERWRITE_SEMANTICS`
- `COMPOSITE_QUERY_GRAIN_NOT_PERMANENT_SHIFT_IDENTITY`
- `DIRECT_WORK_HOURS_SEMANTICS_PARTIALLY_PROVEN`
- `CREW_SIZE_NOT_PROVEN_HEADCOUNT`
- `NO_VERIFIED_PHYSICAL_EXECUTION_AUTHORITY`
- `SOURCE_VERSION_REF_TYPICALLY_ABSENT`
- `PILOT_SOURCE_NOT_TARGET_SINTARK`
- `HOUR_FIELD_UNPROVEN_NUMERIC_VALUE_IS_NOT_PROVEN_MAN_MINUTES`
- `MISSING_DIRECT_WORK_HOURS_MAY_APPEAR_AS_NUMERIC_ZERO_PLACEHOLDER`

Legacy `daily_progress_active` / BHK is a pilot source. It is not the target
SINTARK production model.

---

## 4. WHAT THE COMMITTED TESTS PROVE

Within `tests/test_psaa_i2a_production_source.py`, with an injected loader:

- scope and grain failures fail closed;
- a content hash is not promoted to `source_version_ref`;
- labor stays `PARTIALLY_PROVEN` / `HOUR_FIELD_UNPROVEN`;
- a numeric placeholder is not treated as proven man-minutes;
- `test_joint_12_skill_managed_execution_from_production_resolver` runs
  S01–S12 through the resolver and leaves managerial acceptance `NOT_IN_SCOPE`.

The loader in that test fabricates `live_data_proof = OK`. That string is
copied from loader metadata. It is not evidence that this documentation
session opened Supabase.

---

## 5. HISTORICAL REPORTED EVIDENCE

Earlier BHK live-read results remain **historical reported evidence**.

This checkpoint does **not** claim that a live Supabase read was repeated on
the computer where the checkpoint was written (2026-12-09). No live proof was
executed while writing this file.

---

## 6. SECURITY

EOS-SEC stays mandatory. The resolver requires `AgentExecutionContext` and the
existing allowlisted read tool. `write_allowed` stays false. No new tool, no
write, no credential in the agent context. I2-A does not add a second security
policy.

---

## 7. BOUNDARY

- Professional Core v0.1 remains frozen.
- I2-B durable professional history is not started.
- `sql/psaa_shift_audit_history_v1.sql` is unchanged and remains the S01 history contract.
- No Django, HTML, CAD, payroll, or norm approval is authorized here.
- v0.2 requirements live in [`PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md`](PSAA_PROFESSIONAL_STANDARD_V0_2_RU.md). That document does not make I2-A a live-proof rerun and does not replace the v0.1 passport.
