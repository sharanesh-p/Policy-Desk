# ADR 8: Shared database with tenant_id over one database per customer
Status: accepted

## Context
PolicyDesk serves multiple organisations (such as `acme` and `globex`) with a small team, tight unit pricing (`NFR-COST-02`), and a strict zero-leak requirement (`NFR-SEC-02`).

## Options
Shared database with `tenant_id` on every table (plus PostgreSQL Row Level Security at scale); one SQLite file or database per customer; separate cloud clusters per customer.

## Decision
Use one shared database where every business query in `app/repo.py` filters by `tenant_id`, backed by `db/postgres/schema_rls.sql` (`FORCE ROW LEVEL SECURITY`) as a database-level second lock when moving to PostgreSQL.

## Strongest argument for one database per customer, and why we still reject it
A physical database per customer stops a missing `WHERE` clause from leaking another tenant's rows. However, for small customers it multiplies idle database cost, connection pools, backup schedules, and schema migrations across hundreds or thousands of databases—turning a 15-minute rollback (`NFR-DEP-02`) and low-margin pricing (`docs/PRD.md`) into operational risk. Two independent locks (centralized repository queries covered by cross-tenant release-gate tests, plus fail-closed PostgreSQL RLS when `app.tenant_id` is unset) achieve isolation without per-tenant schema sprawl.

## Consequences
One schema migration, one backup/restore drill, and shared cache/budget accounting. Every database query must stay inside `app/repo.py` and carry negative cross-tenant tests; tenant-level export/erase stays logical (`DELETE`/`UPDATE` by `tenant_id` and `user_id`).

## Revisit when
An enterprise contract mandates physical isolation, customer-managed encryption keys, region-pinned databases, or one tenant's load degrades others.
