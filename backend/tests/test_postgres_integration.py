"""PostgreSQL-backed API integration tests.

Run only against a disposable test database after applying Alembic migrations.
"""
import os
import pytest
from fastapi import HTTPException
from starlette.requests import Request
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

DATABASE_URL = os.environ["DATABASE_URL"]
assert DATABASE_URL.startswith(("postgresql://", "postgresql+psycopg://")), "PostgreSQL is mandatory for this suite"
os.environ.setdefault("ALLOW_PUBLIC_REGISTRATION", "true")
os.environ.setdefault("BOOTSTRAP_TOKEN", "test-bootstrap-token")
os.environ.setdefault("COOKIE_SECURE", "false")

from app.db import get_db
from app.main import app
from app.models import Base, User, ResearchProject, ResearchRecord, OutboxEvent, ManagerProjection

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_db
client = TestClient(app)

def setup_function():
    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())

def register(email="postgres-owner@example.test"):
    response = client.post("/api/v1/auth/register", json={
        "email": email, "password": "correct horse battery staple", "display_name": "Postgres Owner"
    })
    assert response.status_code == 201, response.text
    return response.json()["csrf_token"]

def test_postgres_persistence_restart_and_projection():
    csrf = register()
    org_response = client.post("/api/v1/organizations", headers={"X-CSRF-Token": csrf},
                               json={"name": "PostgreSQL Research"})
    assert org_response.status_code == 201
    org = org_response.json()
    headers = {"X-CSRF-Token": csrf, "X-Organization-Id": org["id"]}
    project_response = client.post("/api/v1/research/projects", headers=headers,
                                   json={"title": "Postgres durability", "objective": "Verify durable writes"})
    assert project_response.status_code == 201, project_response.text
    project = project_response.json()
    record_response = client.post("/api/v1/research/records", headers=headers, json={
        "project_id": project["id"], "title": "Durable finding", "record_type": "finding",
        "content": "Persisted in PostgreSQL"
    })
    assert record_response.status_code == 201, record_response.text
    record_id = record_response.json()["id"]
    audit = client.get("/api/v1/audit", headers=headers)
    assert audit.status_code == 200
    assert {row["action"] for row in audit.json()} >= {"research.project.created", "research.record.created"}
    from app.outbox_worker import process_one
    from app.models import utcnow
    assert process_one() is True
    with TestingSession() as db:
        event = db.scalar(select(OutboxEvent).where(OutboxEvent.aggregate_id == record_id))
        assert event is not None
        event.status = "pending"  # simulate at-least-once redelivery with the same event ID
        event.processed_at = None
        event.available_at = utcnow()
        db.commit()
    assert process_one() is True

    # A new DB session and a new HTTP client simulate process/session replacement.
    with TestingSession() as db:
        assert db.get(ResearchRecord, record_id).content == "Persisted in PostgreSQL"
        event = db.scalar(select(OutboxEvent).where(OutboxEvent.aggregate_id == record_id))
        assert event is not None
        projections = db.scalars(select(ManagerProjection).where(ManagerProjection.source_event_id == event.id)).all()
        assert len(projections) == 1
    new_client = TestClient(app)
    new_client.cookies.update(client.cookies)
    fetched = new_client.get("/api/v1/research/records", params={"project_id": project["id"]}, headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()[0]["id"] == record_id

    updated = new_client.patch(f"/api/v1/research/records/{record_id}", headers=headers,
                               json={"status": "review", "content": "Updated durable evidence"})
    assert updated.status_code == 200
    assert process_one() is True
    with TestingSession() as db:
        assert db.get(ResearchRecord, record_id).content == "Updated durable evidence"
        events = db.scalars(select(OutboxEvent).where(OutboxEvent.aggregate_id == record_id)).all()
        assert {event.event_type for event in events} == {"ResearchRecordCreated", "ResearchRecordUpdated"}

def test_postgres_tenant_isolation():
    csrf_a = register("tenant-a@example.test")
    org_a = client.post("/api/v1/organizations", headers={"X-CSRF-Token": csrf_a},
                        json={"name": "Tenant A"}).json()
    project_a = client.post("/api/v1/research/projects",
        headers={"X-CSRF-Token": csrf_a, "X-Organization-Id": org_a["id"]},
        json={"title": "Private A"}).json()

    csrf_b = register("tenant-b@example.test")
    org_b = client.post("/api/v1/organizations", headers={"X-CSRF-Token": csrf_b},
                        json={"name": "Tenant B"}).json()
    denied = client.get("/api/v1/research/projects",
        headers={"X-Organization-Id": org_a["id"]})
    assert denied.status_code == 404
    cross_tenant_record = client.post("/api/v1/research/records",
        headers={"X-CSRF-Token": csrf_b, "X-Organization-Id": org_b["id"]},
        json={"project_id": project_a["id"], "title": "Cross tenant", "content": "must fail"})
    assert cross_tenant_record.status_code == 404
    with TestingSession() as db:
        assert db.scalar(select(ResearchProject).where(ResearchProject.id == project_a["id"])) is not None


def test_outbox_retry_dead_letter_and_owner_replay():
    from datetime import timedelta
    from app import outbox_worker
    from app.models import OutboxEvent, utcnow
    outbox_worker.MAX_ATTEMPTS = 2
    csrf = register("outbox-owner@example.test")
    org = client.post("/api/v1/organizations", headers={"X-CSRF-Token": csrf},
                      json={"name": "Outbox Recovery"}).json()
    event = OutboxEvent(
        id="00000000-0000-4000-8000-000000000123",
        event_type="UnsupportedEvent", contract_version="9.9",
        aggregate_id="00000000-0000-4000-8000-000000000456",
        organization_id=org["id"], payload="{}",
        status="pending", attempts=0, available_at=utcnow(),
    )
    with TestingSession() as db:
        db.add(event)
        db.commit()

    assert outbox_worker.process_one() is True
    with TestingSession() as db:
        failed = db.get(OutboxEvent, event.id)
        assert failed.status == "pending" and failed.attempts == 1
        failed.available_at = utcnow() - timedelta(seconds=1)
        db.commit()

    assert outbox_worker.process_one() is True
    with TestingSession() as db:
        failed = db.get(OutboxEvent, event.id)
        assert failed.status == "dead_letter" and failed.attempts == 2
        assert failed.last_error

    replay = client.post(
        f"/api/v1/integration/events/{event.id}/replay",
        headers={"X-CSRF-Token": csrf, "X-Organization-Id": org["id"]},
    )
    assert replay.status_code == 200
    assert replay.json()["status"] == "pending"
    with TestingSession() as db:
        recovered = db.get(OutboxEvent, event.id)
        assert recovered.attempts == 0 and recovered.dead_lettered_at is None


def test_postgres_auth_rate_limit_persists_between_database_sessions():
    register("rate-limit-owner@example.test")
    from app.rate_limit import enforce_auth_rate_limit

    request = Request({
        "type": "http",
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/v1/auth/login",
        "raw_path": b"/api/v1/auth/login",
        "query_string": b"",
        "headers": [],
        "client": ("198.51.100.25", 443),
        "server": ("testserver", 80),
    })
    with TestingSession() as first_session:
        enforce_auth_rate_limit(first_session, request, "login", limit=1, window_seconds=60)

    # A new SQLAlchemy session must observe the same persisted counter.
    with TestingSession() as second_session:
        with pytest.raises(HTTPException) as limited:
            enforce_auth_rate_limit(second_session, request, "login", limit=1, window_seconds=60)
        assert limited.value.status_code == 429
        assert int(limited.value.headers["Retry-After"]) > 0
