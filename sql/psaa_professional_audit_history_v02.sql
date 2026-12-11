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
-- I3-A.1 revises the security boundary. The revision is still not applied
-- and has not been executed on a PostgreSQL server.
--
-- The S01 table public.psaa_shift_audit_history is not altered.
-- Agent code has no SQL execution privilege and no DSN of its own.
-- No authentication secret is stored in this file.
--
-- EOS-SEC AgentExecutionContext is the application gate before the adapter.
-- It is a transitional local identity and is not verified project membership.
-- It is not the PostgreSQL authority. The grant table below is that authority.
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

    -- A CHECK result of NULL is a pass in PostgreSQL. Every comparison that
    -- can see a missing key or JSON null is coalesced to false.
    -- Equality of a column and payload_json->>field is structural consistency.
    -- It is not a cryptographic verification of the professional content.
    -- Content verification remains assert_record_integrity and the trusted readback.
    constraint psaa_professional_audit_history_required_keys_chk
        check (
            coalesce(payload_json ?& array[
                'artifact_id',
                'project_code',
                'record_content_hash',
                'input_content_hash',
                'artifact_content_hash',
                'schema_version',
                'lineage_kind'
            ], false)
            and coalesce(jsonb_typeof(payload_json->'artifact_id') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'project_code') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'record_content_hash') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'input_content_hash') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'artifact_content_hash') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'schema_version') = 'string', false)
            and coalesce(jsonb_typeof(payload_json->'lineage_kind') = 'string', false)
        ),
    constraint psaa_professional_audit_history_schema_chk
        check (
            schema_version = 'psaa.professional_audit_history.v0.2'
            and coalesce(payload_json->>'schema_version' = schema_version, false)
        ),
    constraint psaa_professional_audit_history_backend_chk
        check (storage_backend = 'POSTGRESQL_NOT_PRODUCTION'),
    constraint psaa_professional_audit_history_migration_chk
        check (production_migration_applied = false),
    constraint psaa_professional_audit_history_identity_chk
        check (
            artifact_id <> ''
            and coalesce(artifact_id = payload_json->>'artifact_id', false)
        ),
    constraint psaa_professional_audit_history_project_chk
        check (
            project_code <> ''
            and coalesce(project_code = payload_json->>'project_code', false)
        ),
    constraint psaa_professional_audit_history_record_hash_chk
        check (
            record_content_hash <> ''
            and coalesce(record_content_hash = payload_json->>'record_content_hash', false)
        ),
    constraint psaa_professional_audit_history_source_hash_chk
        check (
            input_content_hash <> ''
            and coalesce(input_content_hash = payload_json->>'input_content_hash', false)
        ),
    constraint psaa_professional_audit_history_artifact_hash_chk
        check (
            artifact_content_hash <> ''
            and coalesce(artifact_content_hash = payload_json->>'artifact_content_hash', false)
        ),
    constraint psaa_professional_audit_history_lineage_chk
        check (
            coalesce(payload_json->>'lineage_kind' in (
                'FIRST_AUDIT',
                'EXISTING_RESULT_READBACK',
                'SOURCE_CORRECTION',
                'SOURCE_RECORD_REVISION',
                'REAUDIT',
                'POLICY_CHANGE',
                'NEW_EVIDENCE',
                'NEW_INDEPENDENT_SOURCE',
                'UNSTATED'
            ), false)
        )
);

create index if not exists ix_psaa_professional_audit_history_grain
    on public.psaa_professional_audit_history (project_code, work_date, crew_id, shift_type);

create index if not exists ix_psaa_professional_audit_history_project
    on public.psaa_professional_audit_history (project_code, audited_at_utc);

-- Trusted project authority. One row means one LOGIN principal may select
-- that project. The session parameter only chooses among granted projects.
-- Changing psaa.project_code does not create a grant.
create table if not exists public.psaa_professional_history_project_grant (
    login_role text not null,
    project_code text not null,
    primary key (login_role, project_code),
    constraint psaa_professional_history_project_grant_role_chk
        check (
            login_role <> ''
            and login_role not in ('postgres', 'service_role')
        ),
    constraint psaa_professional_history_project_grant_project_chk
        check (project_code <> '')
);

create or replace function public.psaa_professional_history_reject_grant_target()
returns trigger
language plpgsql
set search_path = pg_catalog
as $$
begin
    if not exists (
        select 1
        from pg_catalog.pg_roles
        where rolname = new.login_role
          and rolcanlogin
          and not rolsuper
          and not rolbypassrls
          and rolname not in ('postgres', 'service_role')
    ) then
        raise exception 'PSAA_HISTORY_BLOCKER: grant target is not a limited login';
    end if;
    return new;
end;
$$;

drop trigger if exists psaa_professional_history_grant_target
    on public.psaa_professional_history_project_grant;
create trigger psaa_professional_history_grant_target
    before insert or update on public.psaa_professional_history_project_grant
    for each row
    execute function public.psaa_professional_history_reject_grant_target();

alter table public.psaa_professional_history_project_grant enable row level security;

create or replace function public.psaa_professional_history_project_allowed(p_project_code text)
returns boolean
language sql
stable
security definer
set search_path = pg_catalog, public
as $$
    select exists (
        select 1
        from public.psaa_professional_history_project_grant g
        where g.login_role = session_user::text
          and g.project_code = p_project_code
    );
$$;

revoke all on function public.psaa_professional_history_project_allowed(text) from public;
revoke all on function public.psaa_professional_history_reject_grant_target() from public;

create or replace function public.psaa_professional_audit_history_reject_mutation()
returns trigger
language plpgsql
set search_path = pg_catalog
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

drop trigger if exists psaa_professional_audit_history_no_truncate
    on public.psaa_professional_audit_history;
create trigger psaa_professional_audit_history_no_truncate
    before truncate on public.psaa_professional_audit_history
    for each statement
    execute function public.psaa_professional_audit_history_reject_mutation();

-- A stated prior artifact must already exist in the same project.
-- A missing or JSON-null prior is not a link. Another project's row is invisible
-- under the writer policy and is therefore not a valid link.
create or replace function public.psaa_professional_audit_history_require_prior()
returns trigger
language plpgsql
set search_path = pg_catalog, public
as $$
declare
    prior_value jsonb;
    prior_text text;
begin
    prior_value := new.payload_json->'prior_artifact_id';
    if prior_value is null or jsonb_typeof(prior_value) = 'null' then
        return new;
    end if;
    if jsonb_typeof(prior_value) <> 'string' then
        raise exception 'PSAA_HISTORY_BLOCKER: prior artifact link is not present in this project';
    end if;
    prior_text := btrim(prior_value #>> '{}');
    if prior_text = '' or not exists (
        select 1
        from public.psaa_professional_audit_history existing
        where existing.artifact_id = prior_text
          and existing.project_code = new.project_code
    ) then
        raise exception 'PSAA_HISTORY_BLOCKER: prior artifact link is not present in this project';
    end if;
    return new;
end;
$$;

drop trigger if exists psaa_professional_audit_history_prior_link
    on public.psaa_professional_audit_history;
create trigger psaa_professional_audit_history_prior_link
    before insert on public.psaa_professional_audit_history
    for each row
    execute function public.psaa_professional_audit_history_require_prior();

alter table public.psaa_professional_audit_history enable row level security;
alter table public.psaa_professional_audit_history force row level security;

revoke all on table public.psaa_professional_audit_history from public;
revoke all on table public.psaa_professional_history_project_grant from public;

do $psaa_role$
begin
    if not exists (select 1 from pg_catalog.pg_roles where rolname = 'psaa_professional_history_writer') then
        create role psaa_professional_history_writer
            nologin nosuperuser nobypassrls noinherit nocreatedb nocreaterole noreplication;
    end if;
    if not exists (select 1 from pg_catalog.pg_roles where rolname = 'psaa_professional_history_login') then
        create role psaa_professional_history_login
            login nosuperuser nobypassrls noinherit nocreatedb nocreaterole noreplication
            connection limit 8;
    end if;
end
$psaa_role$;

alter role psaa_professional_history_writer
    nologin nosuperuser nobypassrls noinherit nocreatedb nocreaterole noreplication;
alter role psaa_professional_history_login
    login nosuperuser nobypassrls noinherit nocreatedb nocreaterole noreplication
    connection limit 8;

grant psaa_professional_history_writer to psaa_professional_history_login;

revoke update, delete, truncate, trigger, references
    on table public.psaa_professional_audit_history
    from psaa_professional_history_writer;
grant select, insert on table public.psaa_professional_audit_history
    to psaa_professional_history_writer;

revoke all on table public.psaa_professional_audit_history
    from psaa_professional_history_login;
revoke all on table public.psaa_professional_history_project_grant
    from psaa_professional_history_writer, psaa_professional_history_login;
revoke create on schema public
    from psaa_professional_history_writer, psaa_professional_history_login;

grant execute on function public.psaa_professional_history_project_allowed(text)
    to psaa_professional_history_writer;

-- The session value selects one granted project. It is not the grant.
drop policy if exists psaa_professional_history_writer_select
    on public.psaa_professional_audit_history;
create policy psaa_professional_history_writer_select
    on public.psaa_professional_audit_history
    for select
    to psaa_professional_history_writer
    using (
        public.psaa_professional_history_project_allowed(project_code)
        and project_code = current_setting('psaa.project_code', true)
    );

drop policy if exists psaa_professional_history_writer_insert
    on public.psaa_professional_audit_history;
create policy psaa_professional_history_writer_insert
    on public.psaa_professional_audit_history
    for insert
    to psaa_professional_history_writer
    with check (
        public.psaa_professional_history_project_allowed(project_code)
        and project_code = current_setting('psaa.project_code', true)
    );

-- No policy for anon, authenticated, service_role, or the login principal.
-- No UPDATE, DELETE, or TRUNCATE policy for the writer role.
do $psaa_supabase_revoke$
begin
    if exists (select 1 from pg_catalog.pg_roles where rolname = 'anon') then
        execute 'revoke all on table public.psaa_professional_audit_history from anon';
        execute 'revoke all on table public.psaa_professional_history_project_grant from anon';
        execute 'revoke all on function public.psaa_professional_history_project_allowed(text) from anon';
    end if;
    if exists (select 1 from pg_catalog.pg_roles where rolname = 'authenticated') then
        execute 'revoke all on table public.psaa_professional_audit_history from authenticated';
        execute 'revoke all on table public.psaa_professional_history_project_grant from authenticated';
        execute 'revoke all on function public.psaa_professional_history_project_allowed(text) from authenticated';
    end if;
    if exists (select 1 from pg_catalog.pg_roles where rolname = 'service_role') then
        execute 'revoke all on table public.psaa_professional_audit_history from service_role';
        execute 'revoke all on table public.psaa_professional_history_project_grant from service_role';
        execute 'revoke all on function public.psaa_professional_history_project_allowed(text) from service_role';
    end if;
end
$psaa_supabase_revoke$;

comment on table public.psaa_professional_audit_history is
    'PSAA I3-A.1 proposal. Not applied. Not production persistence. Not a Supabase proof.';
comment on table public.psaa_professional_history_project_grant is
    'Owner-maintained project grants for the LOGIN principal. Not agent-writable.';

-- =============================================================================
-- Future owner-approved application sequence. Do not run it now.
-- =============================================================================
-- 1. Objects: history table, grant table, checks, indexes, immutability
--    triggers, prior-link trigger, and the security-definer allow function.
-- 2. Roles: psaa_professional_history_login is LOGIN, NOINHERIT, NOSUPERUSER,
--    NOBYPASSRLS. psaa_professional_history_writer is NOLOGIN with SELECT and
--    INSERT only. The login is a member of the writer and must SET ROLE
--    because it does not inherit. Neither role is postgres or service_role.
--    The migration owner sets authentication outside this file.
-- 3. Privileges: REVOKE ALL FROM PUBLIC. REVOKE UPDATE, DELETE, TRUNCATE from
--    the writer. The login has no table privileges of its own. The grant table
--    has no privileges for the agent roles and no RLS policy, so only its
--    owner can insert a grant. RLS on the grant table is enabled and not forced.
-- 4. RLS on the history table: ENABLE and FORCE. A row is visible or insertable
--    only when session_user has a grant for project_code AND the transaction-local
--    setting psaa.project_code equals that project. No anon, authenticated, or
--    service_role policy. No update, delete, or truncate policy.
-- 5. Migration: a human owner runs this file once against an approved isolated
--    target. The PSAA process does not run it. The agent connection is the
--    limited login, then SET LOCAL ROLE writer. It is not postgres, not a
--    superuser, not BYPASSRLS, and not service_role.
-- 6. Read-only post-migration verification:
--    SELECT to_regclass('public.psaa_professional_audit_history');
--    SELECT to_regclass('public.psaa_professional_history_project_grant');
--    SELECT relrowsecurity, relforcerowsecurity
--      FROM pg_class
--     WHERE oid = 'public.psaa_professional_audit_history'::regclass;
--    SELECT tgname FROM pg_trigger
--     WHERE tgrelid = 'public.psaa_professional_audit_history'::regclass
--       AND NOT tgisinternal;
--    SELECT polname, polcmd FROM pg_policy
--     WHERE polrelid = 'public.psaa_professional_audit_history'::regclass;
--    SELECT rolname, rolcanlogin, rolsuper, rolbypassrls, rolinherit
--      FROM pg_roles
--     WHERE rolname in (
--         'psaa_professional_history_login',
--         'psaa_professional_history_writer'
--     );
-- 7. Controlled write test and readback belong on a disposable database,
--    connected as psaa_professional_history_login, not as the administrator.
--    The owner inserts one synthetic grant. The adapter sets the local role
--    and the project selector, inserts one synthetic artifact, selects it
--    back, and compares hashes through the trusted content check.
-- 8. Cleanup of that proof is DROP DATABASE of the disposable database,
--    then DROP ROLE of any login created only for the proof.
--    Do not DELETE or UPDATE public.psaa_professional_audit_history.
--    The triggers reject UPDATE, DELETE, and TRUNCATE.
-- =============================================================================
