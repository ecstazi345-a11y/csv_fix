-- =============================================================================
-- PSAA Professional Audit History V0.2 — proposal only
-- =============================================================================
-- File:    sql/psaa_professional_audit_history_v02.sql
-- Status:  NOT APPLIED. Do not run this file against production Supabase.
--          I2-B durability is proven on an isolated local SQLite file.
--          This script is the future PostgreSQL contract, not a migration
--          that has been executed and not a production adapter.
--
-- The S01 table public.psaa_shift_audit_history is not altered.
-- =============================================================================

create table if not exists public.psaa_professional_audit_history (
    artifact_id text primary key,
    project_code text not null,
    work_date text not null,
    shift_type text,
    crew_id text not null,
    record_content_hash text not null,
    audited_at_utc timestamptz not null,
    persisted_at_utc timestamptz not null default now(),
    payload_json jsonb not null,
    schema_version text not null default 'psaa.professional_audit_history.v0.2',

    constraint psaa_professional_audit_history_schema_chk
        check (schema_version = 'psaa.professional_audit_history.v0.2')
);

create index if not exists ix_psaa_professional_audit_history_grain
    on public.psaa_professional_audit_history (project_code, work_date, crew_id, shift_type);

comment on table public.psaa_professional_audit_history is
    'PSAA I2-B proposal. Not applied. Not proof of Supabase persistence.';
