# PinoSys full-stack deployment

## Canonical deployment model

The repository is the source of truth for application code and infrastructure configuration.

- One Render Web Service builds the Vite portal, runs FastAPI, and serves both from the same HTTPS origin.
- One managed Render PostgreSQL database stores application data.
- PostgreSQL is attached through Render's private network and has no public IP allow-list entries.
- Alembic migrations run before the API process starts.
- Render watches the canonical `main` branch and deploys commits after repository checks pass.
- No separate GitHub Pages deployment is required for the full-stack application.

## Render Blueprint

The root `render.yaml` declares the application service and database in Frankfurt. The application service uses a paid 0.5 CPU / 512 MB instance; the database uses the smallest paid PostgreSQL plan and a 5 GB disk. At current list prices this is approximately $14.50/month ($7 web service + $6 database compute + $1.50 database storage), before any bandwidth overages or optional add-ons. The Blueprint is intentionally not deployed automatically from a pull-request branch.

Before approving the first Blueprint plan, review the current Render pricing and confirm the monthly charge. Do not select a free PostgreSQL plan for persistent production data: Render documents that free Postgres expires after 30 days.

## One-time owner actions

1. Connect the Render account to GitHub and grant access only to `moja106/moja106-pinosys-ecosystem`.
2. After this foundation is accepted and merged to `main`, create a Blueprint in Render from this repository and the `main` branch.
3. Review the exact resources and monthly estimate shown in Render. Approve only if the charges are acceptable.
4. After the first successful deployment, open the Workspace, choose **Initial owner setup**, enter the generated `BOOTSTRAP_TOKEN` from the Render service's Environment page, and create the owner account. The bootstrap endpoint is one-time and refuses to run once any user exists. After successful setup, remove or rotate `BOOTSTRAP_TOKEN` in Render. Public registration remains disabled.
5. Add a custom domain only if desired; DNS changes require explicit owner approval.

## Release gates still required before public production use

- Security hardening of registration, login rate limiting, session lifecycle, security headers, and account recovery.
- A tested first-owner bootstrap flow; unrestricted registration must remain disabled.
- Browser end-to-end tests for Persian/English, RTL/LTR, authentication, organization isolation, and research workflows.
- PostgreSQL migration upgrade/rollback verification and backup/restore rehearsal.
- Review of all Git history for credentials and private material before changing repository visibility.
- Production observability, alerting, and an operational recovery runbook.

## Health checks

- `/health/live`: process liveness.
- `/health/ready`: database connectivity readiness.

## Data safety

Never commit production credentials, database URLs, session secrets, or Render tokens. Keep secrets in Render's environment settings. Database access should remain private to the application service. Verify backups and restore procedures before storing irreplaceable research data.
