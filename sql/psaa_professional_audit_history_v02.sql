-- =============================================================================
-- PSAA Professional Audit History V0.2 — proposal only
-- =============================================================================
-- File:    sql/psaa_professional_audit_history_v02.sql
-- Status:  NOT APPLIED.
--          Do not run this file against production Supabase.
--          The application adapter does not execute this file.
--          Local PostgreSQL proof of this contract is NOT PERFORMED.
--          Production migration applied: NO.
--          Production persistence proven: NO.
--
-- These states are not equivalent:
--   1. PostgreSQL adapter implemented in Python.
--   2. This SQL contract is ready for owner review.
--   3. Local PostgreSQL proof.
--   4. Production migration applied.
--   5. Production persistence proven.
--
-- The S01 table public.psaa_shift_audit_history is not altered.
-- Agent code has no SQL execution privilege and no DSN of its own.
-- =============================================================================

create table if not exists public.psaa_professional_audit_history (
    artifact_id text primary key,
    project_code text not null,
    work_date text not null,
    shift_type text,
    crew_id text not null,
    record_content_hash text not null,
    input_content_hash text not null,
    artifact_content_hash text not null,
    audited_at_utc timestamptz not null,
    persisted_at_utc timestamptz not null,
    payload_json jsonb not null,
    schema_version text not null default 'psaa.professional_audit_history.v0.2',
    storage_backend text not null default 'POSTGRESQL_NOT_PRODUCTION',
    production_migration_applied boolean not null default false,

    constraint psaa_professional_audit_history_schema_chk
        check (schema_version = 'psaa.professional_audit_history.v0.2'),
    constraint psaa_professional_audit_history_backend_chk
        check (storage_backend = 'POSTGRESQL_NOT_PRODUCTION'),
    constraint psaa_professional_audit_history_migration_chk
        check (production_migration_applied = false),
    constraint psaa_professional_audit_history_identity_chk
        check (artifact_id = payload_json->>'artifact_id'),
    constraint psaa_professional_audit_history_project_chk
        check (project_code = payload_json->>'project_code'),
    constraint psaa_professional_audit_history_record_hash_chk
        check (record_content_hash = payload_json->>'record_content_hash'),
    constraint psaa_professional_audit_history_source_hash_chk
        check (input_content_hash = payload_json->>'input_content_hash'),
    constraint psaa_professional_audit_history_artifact_hash_chk
        check (artifact_content_hash = payload_json->>'artifact_content_hash'),
    constraint psaa_professional_audit_history_lineage_chk
        check (payload_json->>'lineage_kind' in (
            'FIRST_AUDIT',
            'EXISTING_RESULT_READBACK',
            'SOURCE_CORRECTION',
            'SOURCE_RECORD_REVISION',
            'REAUDIT',
            'POLICY_CHANGE',
            'NEW_EVIDENCE',
            'NEW_INDEPENDENT_SOURCE',
            'UNSTATED'
        ))
);

create index if not exists ix_psaa_professional_audit_history_grain
    on public.psaa_professional_audit_history (project_code, work_date, crew_id, shift_type);

create index if not exists ix_psaa_professional_audit_history_project
    on public.psaa_professional_audit_history (project_code, audited_at_utc);

create or replace function public.psaa_professional_audit_history_reject_mutation()
returns trigger
language plpgsql
as $$
begin
    raise exception 'PSAA_HISTORY_IMMUTABLE: update and delete are rejected';
end;
$$;

drop trigger if exists psaa_professional_audit_history_no_update
    on public.psaa_professional_audit_history;
create trigger psaa_professional_audit_history_no_update
    before update on public.psaa_professional_audit_history
    for each row
    execute function public.psaa_professional_audit_history_reject_mutation();

drop trigger if exists psaa_professional_audit_history_no_delete
    on public.psaa_professional_audit_history;
create trigger psaa_professional_audit_history_no_delete
    before delete on public.psaa_professional_audit_history
    for each row
    execute function public.psaa_professional_audit_history_reject_mutation();

alter table public.psaa_professional_audit_history enable row level security;
alter table public.psaa_professional_audit_history force row level security;

revoke all on table public.psaa_professional_audit_history from public;

do $psaa_role$
begin
    if not exists (select 1 from pg_roles where rolname = 'psaa_professional_history_writer') then
        create role psaa_professional_history_writer nologin;
    end if;
end
$psaa_role$;

revoke update, delete on table public.psaa_professional_audit_history
    from psaa_professional_history_writer;
grant select, insert on table public.psaa_professional_audit_history
    to psaa_professional_history_writer;

drop policy if exists psaa_professional_history_writer_select
    on public.psaa_professional_audit_history;
create policy psaa_professional_history_writer_select
    on public.psaa_professional_audit_history
    for select
    to psaa_professional_history_writer
    using (project_code = current_setting('psaa.project_code', true));

drop policy if exists psaa_professional_history_writer_insert
    on public.psaa_professional_audit_history;
create policy psaa_professional_history_writer_insert
    on public.psaa_professional_audit_history
    for insert
    to psaa_professional_history_writer
    with check (project_code = current_setting('psaa.project_code', true));

-- No INSERT/UPDATE/DELETE policy for anon or authenticated.
-- No UPDATE or DELETE policy for the writer role.
do $psaa_supabase_revoke$
begin
    if exists (select 1 from pg_roles where rolname = 'anon') then
        execute 'revoke all on table public.psaa_professional_audit_history from anon';
    end if;
    if exists (select 1 from pg_roles where rolname = 'authenticated') then
        execute 'revoke all on table public.psaa_professional_audit_history from authenticated';
    end if;
end
$psaa_supabase_revoke$;

comment on table public.psaa_professional_audit_history is
    'PSAA I3-A proposal. Not applied. Not production persistence. Not a Supabase proof.';

-- =============================================================================
-- Future owner-approved application sequence. Do not run it now.
-- =============================================================================
-- 1. Objects: table, checks, indexes, immutability triggers above.
-- 2. Role: psaa_professional_history_writer, NOLOGIN, INSERT and SELECT only.
-- 3. Privileges: REVOKE ALL FROM PUBLIC; REVOKE UPDATE, DELETE from the writer.
-- 4. RLS: ENABLE and FORCE. Select/insert only when
--    project_code = current_setting('psaa.project_code', true).
--    No anon or authenticated policy. No update or delete policy.
-- 5. Migration: a human owner runs this file once against the approved target.
--    The PSAA process does not run it and does not receive a database login.
-- 6. Read-only post-migration verification:
--    SELECT to_regclass('public.psaa_professional_audit_history');
--    SELECT relrowsecurity, relforcerowsecurity
--      FROM pg_class
--     WHERE oid = 'public.psaa_professional_audit_history'::regclass;
--    SELECT tgname FROM pg_trigger
--     WHERE tgrelid = 'public.psaa_professional_audit_history'::regclass
--       AND NOT tgisinternal;
--    SELECT polname, polcmd FROM pg_policy
--     WHERE polrelid = 'public.psaa_professional_audit_history'::regclass;
-- 7. Controlled write test and readback belong on a disposable schema,
--    not on production rows. The writer sets psaa.project_code locally,
--    inserts one synthetic artifact, selects it back, and compares hashes.
-- 8. Cleanup of that proof is DROP SCHEMA of the disposable schema.
--    Do not DELETE or UPDATE public.psaa_professional_audit_history.
--    The triggers reject both.
-- =============================================================================
