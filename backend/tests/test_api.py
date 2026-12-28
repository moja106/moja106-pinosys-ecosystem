import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["AUTO_CREATE_SCHEMA"] = "false"
os.environ["ALLOW_PUBLIC_REGISTRATION"] = "true"
os.environ["BOOTSTRAP_TOKEN"] = "test-bootstrap-token"

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base, get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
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
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

def register(email="owner@example.test"):
    response = client.post("/api/v1/auth/register", json={
        "email": email, "password": "correct horse battery staple", "display_name": "Test Owner"})
    assert response.status_code == 201
    return response.json()["csrf_token"]

def test_authenticated_research_to_manager_projection_and_outbox():
    csrf = register()
    org = client.post("/api/v1/organizations", json={"name":"Research Org"},
                      headers={"X-CSRF-Token":csrf}).json()
    headers = {"X-CSRF-Token":csrf, "X-Organization-Id":org["id"]}
    project = client.post("/api/v1/research/projects", headers=headers, json={
        "title":"Materials study","objective":"Assess material performance"}).json()
    created = client.post("/api/v1/research/records", headers=headers, json={
        "project_id":project["id"], "title":"Initial finding",
        "record_type":"finding", "content":"Measured evidence"})
    assert created.status_code == 201
    persisted = client.get("/api/v1/research/records", params={"project_id":project["id"]},
                           headers=headers).json()
    assert persisted[0]["id"] == created.json()["id"]
    from app import outbox_worker
    outbox_worker.SessionLocal = TestingSession
    assert outbox_worker.process_one() is True
    projections = client.get("/api/v1/rdm/research-projections", headers=headers).json()
    assert len(projections) == 1
    assert projections[0]["source_record_id"] == created.json()["id"]
    events = client.get("/api/v1/integration/events", headers=headers).json()
    assert len(events) == 1 and events[0]["contract_version"] == "1.0"
    updated = client.patch("/api/v1/research/records/" + created.json()["id"],
        headers=headers, json={"status":"review","content":"Reviewed evidence"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "review"
    assert outbox_worker.process_one() is True
    projections = client.get("/api/v1/rdm/research-projections", headers=headers).json()
    assert len(projections) == 2
    assert {p["status"] for p in projections} == {"draft", "review"}
    events = client.get("/api/v1/integration/events", headers=headers).json()
    assert {e["event_type"] for e in events} == {"ResearchRecordCreated", "ResearchRecordUpdated"}

def test_organization_isolation_and_csrf():
    csrf = register()
    org = client.post("/api/v1/organizations", json={"name":"Org One"},
                      headers={"X-CSRF-Token":csrf}).json()
    assert client.post("/api/v1/research/projects", headers={"X-Organization-Id":org["id"]},
                       json={"title":"Should fail"}).status_code == 403
    assert client.get("/api/v1/research/projects",
                      headers={"X-Organization-Id":"not-a-member"}).status_code == 404

def test_login_logout_and_protected_endpoint():
    csrf = register()
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token":csrf}).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 401
    login = client.post("/api/v1/auth/login", json={
        "email":"owner@example.test", "password":"correct horse battery staple"})
    assert login.status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200

def test_invalid_login_is_rejected():
    register()
    assert client.post("/api/v1/auth/login", json={
        "email":"owner@example.test", "password":"wrong password"}).status_code == 401


def test_first_owner_bootstrap_is_one_time():
    response = client.post(
        "/api/v1/auth/bootstrap",
        headers={"X-Bootstrap-Token": "test-bootstrap-token"},
        json={"email": "first-owner@example.test", "password": "correct horse battery staple",
              "display_name": "First Owner"},
    )
    assert response.status_code == 201
    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["organizations"][0]["role"] == "owner"
    second = client.post(
        "/api/v1/auth/bootstrap",
        headers={"X-Bootstrap-Token": "test-bootstrap-token"},
        json={"email": "second-owner@example.test", "password": "correct horse battery staple",
              "display_name": "Second Owner"},
    )
    assert second.status_code == 409


def test_bootstrap_rejects_invalid_token():
    response = client.post(
        "/api/v1/auth/bootstrap",
        headers={"X-Bootstrap-Token": "wrong-token"},
        json={"email": "first-owner@example.test", "password": "correct horse battery staple",
              "display_name": "First Owner"},
    )
    assert response.status_code == 404


def test_auth_rate_limit_is_atomic_and_scoped_to_client():
    from app.rate_limit import enforce_auth_rate_limit
    from starlette.requests import Request

    request = Request({
        "type": "http",
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/v1/auth/login",
        "raw_path": b"/api/v1/auth/login",
        "query_string": b"",
        "headers": [],
        "client": ("192.0.2.10", 12345),
        "server": ("testserver", 80),
    })
    db = TestingSession()
    try:
        enforce_auth_rate_limit(db, request, "login", limit=2, window_seconds=60)
        enforce_auth_rate_limit(db, request, "login", limit=2, window_seconds=60)
        with pytest.raises(HTTPException) as limited:
            enforce_auth_rate_limit(db, request, "login", limit=2, window_seconds=60)
        assert limited.value.status_code == 429
        assert int(limited.value.headers["Retry-After"]) > 0

        # A separate endpoint scope has an independent counter.
        enforce_auth_rate_limit(db, request, "bootstrap", limit=1, window_seconds=60)
    finally:
        db.close()


def test_login_endpoint_rate_limit(monkeypatch):
    register()
    monkeypatch.setenv('AUTH_RATE_LIMIT_LOGIN_PER_MINUTE', '2')
    data = {'email': 'owner@example.test', 'password': 'incorrect password'}
    assert client.post('/api/v1/auth/login', json=data).status_code == 401
    assert client.post('/api/v1/auth/login', json=data).status_code == 401
    response = client.post('/api/v1/auth/login', json=data)
    assert response.status_code == 429
    assert int(response.headers['Retry-After']) > 0


def test_organization_membership_roles_and_lifecycle():
    owner_csrf = register("rbac-owner@example.test")
    org = client.post(
        "/api/v1/organizations",
        headers={"X-CSRF-Token": owner_csrf},
        json={"name": "RBAC Organization"},
    ).json()
    owner_headers = {"X-CSRF-Token": owner_csrf, "X-Organization-Id": org["id"]}

    viewer_client = TestClient(app)
    viewer_register = viewer_client.post("/api/v1/auth/register", json={
        "email": "rbac-viewer@example.test",
        "password": "correct horse battery staple",
        "display_name": "RBAC Viewer",
    })
    assert viewer_register.status_code == 201
    viewer_csrf = viewer_register.json()["csrf_token"]

    added = client.post(
        f"/api/v1/organizations/{org['id']}/members",
        headers={"X-CSRF-Token": owner_csrf},
        json={"email": "rbac-viewer@example.test", "role": "viewer"},
    )
    assert added.status_code == 201
    viewer_headers = {"X-Organization-Id": org["id"], "X-CSRF-Token": viewer_csrf}

    project = client.post(
        "/api/v1/research/projects",
        headers=owner_headers,
        json={"title": "RBAC Readable Project"},
    )
    assert project.status_code == 201
    assert viewer_client.get(
        "/api/v1/research/projects",
        headers={"X-Organization-Id": org["id"]},
    ).status_code == 200
    denied = viewer_client.post(
        "/api/v1/research/projects",
        headers=viewer_headers,
        json={"title": "Viewer Must Not Write"},
    )
    assert denied.status_code == 403
    assert viewer_client.get(
        f"/api/v1/organizations/{org['id']}/members"
    ).status_code == 403

    members = client.get(
        f"/api/v1/organizations/{org['id']}/members",
        headers={"X-Organization-Id": org["id"]},
    )
    assert members.status_code == 200
    viewer_membership = next(x for x in members.json() if x["email"] == "rbac-viewer@example.test")
    owner_membership = next(x for x in members.json() if x["email"] == "rbac-owner@example.test")

    promoted = client.patch(
        f"/api/v1/organizations/{org['id']}/members/{viewer_membership['membership_id']}",
        headers={"X-CSRF-Token": owner_csrf},
        json={"role": "member"},
    )
    assert promoted.status_code == 200
    assert viewer_client.post(
        "/api/v1/research/projects",
        headers=viewer_headers,
        json={"title": "Member Can Write"},
    ).status_code == 201

    owner_change = client.patch(
        f"/api/v1/organizations/{org['id']}/members/{owner_membership['membership_id']}",
        headers={"X-CSRF-Token": owner_csrf},
        json={"role": "viewer"},
    )
    assert owner_change.status_code == 409

    removed = client.delete(
        f"/api/v1/organizations/{org['id']}/members/{viewer_membership['membership_id']}",
        headers={"X-CSRF-Token": owner_csrf},
    )
    assert removed.status_code == 204
    assert viewer_client.get(
        "/api/v1/research/projects",
        headers={"X-Organization-Id": org["id"]},
    ).status_code == 404


def test_session_inventory_and_self_service_revocation():
    csrf = register("sessions-owner@example.test")
    password = "correct horse battery staple"

    second_client = TestClient(app)
    second_login = second_client.post("/api/v1/auth/login", json={
        "email": "sessions-owner@example.test", "password": password,
    })
    assert second_login.status_code == 200
    second_csrf = second_login.json()["csrf_token"]

    inventory = client.get("/api/v1/auth/sessions")
    assert inventory.status_code == 200
    assert len(inventory.json()) == 2
    assert sum(1 for item in inventory.json() if item["current"]) == 1
    assert all(item["created_at"] and item["last_seen_at"] and item["expires_at"]
               for item in inventory.json())
    second_session = next(item for item in inventory.json() if not item["current"])

    revoked = client.delete(
        f"/api/v1/auth/sessions/{second_session['id']}",
        headers={"X-CSRF-Token": csrf},
    )
    assert revoked.status_code == 204
    assert second_client.get("/api/v1/auth/me").status_code == 401

    current = client.get("/api/v1/auth/sessions").json()[0]
    cannot_revoke_current = client.delete(
        f"/api/v1/auth/sessions/{current['id']}",
        headers={"X-CSRF-Token": csrf},
    )
    assert cannot_revoke_current.status_code == 409

    third_client = TestClient(app)
    third_login = third_client.post("/api/v1/auth/login", json={
        "email": "sessions-owner@example.test", "password": password,
    })
    assert third_login.status_code == 200
    revoked_others = client.delete(
        "/api/v1/auth/sessions/others",
        headers={"X-CSRF-Token": csrf},
    )
    assert revoked_others.status_code == 200
    assert revoked_others.json()["revoked_count"] == 1
    assert third_client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 200


def test_owner_can_revoke_member_sessions_and_audit_it():
    owner_csrf = register("session-admin@example.test")
    org = client.post(
        "/api/v1/organizations",
        headers={"X-CSRF-Token": owner_csrf},
        json={"name": "Session Administration"},
    ).json()

    member_client = TestClient(app)
    member_register = member_client.post("/api/v1/auth/register", json={
        "email": "session-member@example.test",
        "password": "correct horse battery staple",
        "display_name": "Session Member",
    })
    assert member_register.status_code == 201

    added = client.post(
        f"/api/v1/organizations/{org['id']}/members",
        headers={"X-CSRF-Token": owner_csrf},
        json={"email": "session-member@example.test", "role": "member"},
    )
    assert added.status_code == 201

    revoked = client.delete(
        f"/api/v1/organizations/{org['id']}/members/{added.json()['membership_id']}/sessions",
        headers={"X-CSRF-Token": owner_csrf},
    )
    assert revoked.status_code == 200
    assert revoked.json()["revoked_count"] == 1
    assert member_client.get("/api/v1/auth/me").status_code == 401

    audit = client.get(
        "/api/v1/audit",
        headers={"X-Organization-Id": org["id"]},
    )
    assert audit.status_code == 200
    assert any(item["action"] == "organization.member.sessions_revoked" for item in audit.json())


def test_research_artifact_domain_workflow_traceability_and_versioning():
    csrf = register("research-domain@example.test")
    org = client.post(
        "/api/v1/organizations",
        headers={"X-CSRF-Token": csrf},
        json={"name": "Research Domain"},
    ).json()
    headers = {"X-CSRF-Token": csrf, "X-Organization-Id": org["id"]}
    project = client.post(
        "/api/v1/research/projects",
        headers=headers,
        json={"title": "Causal Research Workflow", "objective": "Test a traceable research chain"},
    )
    assert project.status_code == 201
    project_id = project.json()["id"]

    def create(kind, title, *, provenance=None, structured_data=None):
        response = client.post(
            "/api/v1/research/artifacts",
            headers=headers,
            json={
                "project_id": project_id,
                "artifact_type": kind,
                "title": title,
                "content": f"Content for {title}",
                "structured_data": structured_data or {},
                "provenance": provenance or {},
            },
        )
        assert response.status_code == 201, response.text
        return response.json()

    question = create("question", "Does intervention X improve outcome Y?")
    hypothesis = create("hypothesis", "Intervention X improves outcome Y")
    method = create("method", "Controlled comparative method")
    activity = create("activity", "Run controlled comparison")
    observation = create("observation", "Outcome measurement", structured_data={"observed_at": "2026-12-28T00:00:00Z"})
    evidence = create("evidence", "Dataset measurement", provenance={"source_uri": "https://example.test/dataset/1", "content_sha256": "a" * 64})
    finding = create("finding", "Outcome improved in treatment group")
    argument = create("argument", "Evidence supports the hypothesis")
    conclusion = create("conclusion", "Intervention X is promising")

    def link(source, target, relation):
        response = client.post(
            f"/api/v1/research/artifacts/{source['id']}/links",
            headers=headers,
            json={"target_artifact_id": target["id"], "relation_type": relation},
        )
        assert response.status_code == 201, response.text
        return response.json()

    link(question, hypothesis, "motivates")
    link(question, method, "investigates")
    link(hypothesis, method, "tests")
    link(method, activity, "guides")
    link(activity, observation, "produces")
    link(evidence, finding, "supports")
    link(finding, argument, "premise_of")
    link(evidence, argument, "supports")
    link(argument, conclusion, "supports")
    link(finding, question, "answers")

    invalid = client.post(
        f"/api/v1/research/artifacts/{question['id']}/links",
        headers=headers,
        json={"target_artifact_id": conclusion["id"], "relation_type": "supports"},
    )
    assert invalid.status_code == 422

    missing_provenance = client.post(
        "/api/v1/research/artifacts",
        headers=headers,
        json={"project_id": project_id, "artifact_type": "evidence", "title": "Unprovenanced evidence"},
    )
    assert missing_provenance.status_code == 422

    versions = client.post(
        f"/api/v1/research/artifacts/{evidence['id']}/versions",
        headers=headers,
        json={"content": "Corrected dataset measurement", "provenance": {"source_uri": "https://example.test/dataset/1", "content_sha256": "b" * 64}},
    )
    assert versions.status_code == 201, versions.text
    assert versions.json()["version"] == 2
    assert versions.json()["supersedes_id"] == evidence["id"]
    assert client.get(
        f"/api/v1/research/artifacts/{evidence['id']}",
        headers={"X-Organization-Id": org["id"]},
    ).json()["status"] == "superseded"

    history = client.get(
        f"/api/v1/research/artifacts/{evidence['id']}/versions",
        headers={"X-Organization-Id": org["id"]},
    )
    assert history.status_code == 200
    assert [item["version"] for item in history.json()] == [1, 2]

    evidence_links = client.get(
        f"/api/v1/research/artifacts/{evidence['id']}/links",
        headers={"X-Organization-Id": org["id"]},
    )
    assert evidence_links.status_code == 200
    assert len(evidence_links.json()) == 2
    assert all(item["direction"] == "outgoing" for item in evidence_links.json())

    all_artifacts = client.get(
        f"/api/v1/research/artifacts?project_id={project_id}",
        headers={"X-Organization-Id": org["id"]},
    )
    assert all_artifacts.status_code == 200
    assert len(all_artifacts.json()) == 10
    assert {item["artifact_type"] for item in all_artifacts.json()} == {
        "question", "hypothesis", "method", "activity", "observation",
        "evidence", "finding", "argument", "conclusion",
    }

    other_project = client.post(
        "/api/v1/research/projects",
        headers=headers,
        json={"title": "Separate Research Project"},
    ).json()
    other_artifact = client.post(
        "/api/v1/research/artifacts",
        headers=headers,
        json={"project_id": other_project["id"], "artifact_type": "hypothesis", "title": "Other project hypothesis"},
    ).json()
    cross_project_link = client.post(
        f"/api/v1/research/artifacts/{question['id']}/links",
        headers=headers,
        json={"target_artifact_id": other_artifact["id"], "relation_type": "motivates"},
    )
    assert cross_project_link.status_code == 422

    viewer_client = TestClient(app)
    viewer_register = viewer_client.post("/api/v1/auth/register", json={
        "email": "research-viewer@example.test",
        "password": "correct horse battery staple",
        "display_name": "Research Viewer",
    })
    assert viewer_register.status_code == 201
    viewer_csrf = viewer_register.json()["csrf_token"]
    added_viewer = client.post(
        f"/api/v1/organizations/{org['id']}/members",
        headers={"X-CSRF-Token": csrf},
        json={"email": "research-viewer@example.test", "role": "viewer"},
    )
    assert added_viewer.status_code == 201
    viewer_headers = {"X-Organization-Id": org["id"], "X-CSRF-Token": viewer_csrf}
    assert viewer_client.get(
        f"/api/v1/research/artifacts?project_id={project_id}",
        headers={"X-Organization-Id": org["id"]},
    ).status_code == 200
    viewer_write = viewer_client.post(
        "/api/v1/research/artifacts",
        headers=viewer_headers,
        json={"project_id": project_id, "artifact_type": "question", "title": "Forbidden viewer question"},
    )
    assert viewer_write.status_code == 403
