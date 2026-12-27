# CONT-003 Database and Recovery

## Database

- Target: PostgreSQL 17.
- ORM: SQLAlchemy 2.
- Migration system: Alembic.
- Runtime database URL is supplied through `DATABASE_URL`.
- Local Compose persists database files in named volume `pinosys_pgdata`.
- API container applies Alembic migrations before starting.
- Outbox worker is a separate process and shares the PostgreSQL database.

## Local startup

From `backend/`:

1. Copy `.env.example` to `.env`.
2. Set independent random values for `POSTGRES_PASSWORD` and `BOOTSTRAP_TOKEN`.
3. Run `docker compose up --build -d`.
4. Check `docker compose logs -f api worker`.
5. Start the frontend separately from repository root using `npm ci && npm run dev`.
6. Open Workspace and perform one-time owner bootstrap.
7. Remove/rotate the bootstrap secret after initialization.

## Migration procedure

The full-stack CI job applies all migrations, downgrades to base and upgrades again against PostgreSQL 17. Destructive downgrade is a test-only operation against a disposable CI database. Never downgrade a production database without a separately approved backup and migration plan.

## Backup and restore

A tested backup/restore procedure is still outstanding. Until it is implemented and rehearsed:
- Do not use this deployment as a production data store.
- Do not claim offsite backups or point-in-time recovery.
- Local named-volume persistence is not a backup.
- A manual logical backup can be produced with `pg_dump`, but restore verification must be completed before claiming recoverability.

## Recovery evidence status

- PostgreSQL migration execution: pending exact-head CI.
- Cross-session persistence test: implemented; pending exact-head CI.
- Backup creation and integrity: not tested.
- Restore into clean database: not tested.
