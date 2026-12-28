import json
import hmac
import os
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, delete
from sqlalchemy.orm import Session as DBSession
from .db import Base, engine, get_db
from .audit import reset_request_id, set_request_id, write_audit
from .models import (Membership, Organization, OutboxEvent, ManagerProjection,
                     ResearchProject, ResearchRecord, ResearchArtifact, ResearchArtifactLink, User, AuditLog, Session, utcnow)
from .schemas import (RegisterIn, LoginIn, OrganizationIn, ProjectIn, RecordIn, RecordUpdateIn,
                      OrganizationMemberIn, OrganizationMemberRoleIn, ResearchArtifactIn, ResearchArtifactVersionIn, ResearchArtifactLinkIn)
from .security import COOKIE_NAME, create_session, current_session, hash_password, require_csrf, verify_password
from .rate_limit import configured_limit, enforce_auth_rate_limit
from .authorization import require_permission

RESEARCH_ARTIFACT_TYPES = {
    "question", "hypothesis", "method", "activity", "observation",
    "evidence", "finding", "argument", "conclusion",
}
ALLOWED_RESEARCH_LINKS = {
    ("question", "hypothesis"): {"motivates"},
    ("question", "method"): {"investigates"},
    ("hypothesis", "method"): {"tests"},
    ("method", "activity"): {"guides"},
    ("activity", "observation"): {"produces"},
    ("evidence", "finding"): {"supports", "challenges"},
    ("finding", "argument"): {"premise_of"},
    ("evidence", "argument"): {"supports", "challenges"},
    ("argument", "conclusion"): {"supports", "qualifies"},
    ("finding", "question"): {"answers"},
}


app = FastAPI(title="PinoSys Platform API", version="1.0.0",
              description="Versioned API foundation for PinoSys Shared Platform and Research Workspace.")

@app.middleware("http")
async def request_correlation(request, call_next):
    supplied = request.headers.get("X-Request-ID", "")
    try:
        request_id = str(__import__("uuid").UUID(supplied)) if supplied else str(uuid4())
    except ValueError:
        request_id = str(uuid4())
    token = set_request_id(request_id)
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        reset_request_id(token)

origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PATCH", "DELETE"],
                   allow_headers=["Content-Type", "X-CSRF-Token", "X-Organization-Id"])

@app.on_event("startup")
def startup():
    if os.getenv("AUTO_CREATE_SCHEMA", "false").lower() == "true":
        Base.metadata.create_all(bind=engine)

@app.get("/health/live")
def live():
    return {"status": "live"}

@app.get("/health/ready")
def ready(db: DBSession = Depends(get_db)):
    from sqlalchemy import text
    db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "reachable"}

def membership_for(db: DBSession, user: User, org_id: str):
    membership = db.scalar(select(Membership).where(
        Membership.organization_id == org_id, Membership.user_id == user.id))
    if not membership:
        raise HTTPException(status_code=404, detail="Organization not found")
    return membership

def require_org_permission(db: DBSession, user: User, org_id: str, permission: str):
    membership = membership_for(db, user, org_id)
    require_permission(membership, permission)
    return membership

def serialize_research_artifact(item: ResearchArtifact):
    return {
        "id": item.id,
        "logical_id": item.logical_id,
        "organization_id": item.organization_id,
        "project_id": item.project_id,
        "artifact_type": item.artifact_type,
        "title": item.title,
        "content": item.content,
        "status": item.status,
        "version": item.version,
        "structured_data": json.loads(item.structured_data or "{}"),
        "provenance": json.loads(item.provenance or "{}"),
        "supersedes_id": item.supersedes_id,
        "created_by": item.created_by,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


def emit_event(db: DBSession, event_type: str, aggregate_id: str, org_id: str, payload: dict):
    """Persist the domain event in the same transaction as its source record."""
    event = OutboxEvent(
        id=str(uuid4()), event_type=event_type, contract_version="1.0",
        aggregate_id=aggregate_id, organization_id=org_id,
        payload=json.dumps(payload, ensure_ascii=False), status="pending",
        attempts=0, available_at=utcnow(),
    )
    db.add(event)
    db.flush()
    return event

@app.post("/api/v1/auth/register", status_code=201)
def register(data: RegisterIn, response: Response, request: Request, db: DBSession = Depends(get_db)):
    enforce_auth_rate_limit(db, request, "register", limit=configured_limit("AUTH_RATE_LIMIT_REGISTER_PER_MINUTE", 5))
    if os.getenv("ALLOW_PUBLIC_REGISTRATION", "false").lower() != "true":
        raise HTTPException(status_code=403, detail="Public registration is disabled")
    email = data.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(id=str(uuid4()), email=email, password_hash=hash_password(data.password),
                display_name=data.display_name.strip())
    db.add(user)
    db.flush()
    write_audit(db, "auth.register.success", actor_user_id=user.id, resource_type="user", resource_id=user.id)
    db.commit()
    raw, csrf, expires = create_session(db, user.id)
    response.set_cookie(COOKIE_NAME, raw, httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="lax", max_age=int((expires-datetime.now(timezone.utc)).total_seconds()), path="/")
    return {"user": {"id": user.id, "email": user.email, "display_name": user.display_name},
            "csrf_token": csrf}


@app.post("/api/v1/auth/bootstrap", status_code=201)
def bootstrap_owner(
    data: RegisterIn,
    response: Response,
    request: Request,
    x_bootstrap_token: str | None = Header(default=None, alias="X-Bootstrap-Token"),
    db: DBSession = Depends(get_db),
):
    """Create the first owner exactly once using a one-time owner bootstrap secret configured outside source control."""
    enforce_auth_rate_limit(db, request, "bootstrap", limit=configured_limit("AUTH_RATE_LIMIT_BOOTSTRAP_PER_MINUTE", 5))
    configured_token = os.getenv("BOOTSTRAP_TOKEN", "")
    if not configured_token or not x_bootstrap_token or not hmac.compare_digest(
        configured_token, x_bootstrap_token
    ):
        raise HTTPException(status_code=404, detail="Bootstrap is unavailable")

    # Serialize concurrent first-owner attempts on PostgreSQL.
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        from sqlalchemy import text
        db.execute(text("SELECT pg_advisory_xact_lock(741928301)"))

    if db.scalar(select(User.id).limit(1)):
        raise HTTPException(status_code=409, detail="Initial owner is already configured")

    email = data.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        id=str(uuid4()),
        email=email,
        password_hash=hash_password(data.password),
        display_name=data.display_name.strip(),
    )
    organization = Organization(
        id=str(uuid4()), name="PinoSys", created_by=user.id
    )
    db.add(user)
    db.flush()
    # Use ordered Core inserts for bootstrap's FK chain; this avoids relying on
    # ORM unit-of-work ordering for the first owner/organization/membership.
    db.execute(Organization.__table__.insert().values(
        id=organization.id, name=organization.name, created_by=user.id, created_at=utcnow()
    ))
    db.execute(Membership.__table__.insert().values(
        id=str(uuid4()), organization_id=organization.id, user_id=user.id, role="owner"
    ))
    # The user and organization are now persisted before the audit FK row.
    write_audit(db, "auth.bootstrap.success", actor_user_id=user.id,
                organization_id=organization.id, resource_type="organization", resource_id=organization.id)
    db.commit()

    raw, csrf, expires = create_session(db, user.id)
    response.set_cookie(
        COOKIE_NAME, raw, httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="lax", max_age=int((expires-datetime.now(timezone.utc)).total_seconds()),
        path="/",
    )
    return {
        "user": {"id": user.id, "email": user.email, "display_name": user.display_name},
        "csrf_token": csrf,
        "organization": {"id": organization.id, "name": organization.name, "role": "owner"},
    }

@app.post("/api/v1/auth/login")
def login(data: LoginIn, response: Response, request: Request, db: DBSession = Depends(get_db)):
    enforce_auth_rate_limit(db, request, "login", limit=configured_limit("AUTH_RATE_LIMIT_LOGIN_PER_MINUTE", 10))
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if not user or not user.active or not verify_password(data.password, user.password_hash):
        write_audit(db, "auth.login.failure", outcome="failure", metadata={"reason": "invalid_credentials"})
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid credentials")
    write_audit(db, "auth.login.success", actor_user_id=user.id, resource_type="user", resource_id=user.id)
    db.commit()
    raw, csrf, expires = create_session(db, user.id)
    response.set_cookie(COOKIE_NAME, raw, httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="lax", max_age=int((expires-datetime.now(timezone.utc)).total_seconds()), path="/")
    return {"user": {"id": user.id, "email": user.email, "display_name": user.display_name},
            "csrf_token": csrf}

@app.get("/api/v1/auth/me")
def me(session=Depends(current_session), db: DBSession = Depends(get_db)):
    row, user = session
    memberships = db.scalars(select(Membership).where(Membership.user_id == user.id)).all()
    return {"user": {"id": user.id, "email": user.email, "display_name": user.display_name},
            "csrf_token": row.csrf_token,
            "organizations": [{"id": o.id, "name": o.name, "role": m.role}
                              for m in memberships if (o := db.get(Organization, m.organization_id))]}

@app.post("/api/v1/auth/logout")
def logout(response: Response, session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    row, _ = session
    write_audit(db, "auth.logout", actor_user_id=row.user_id, resource_type="session", resource_id=row.id)
    db.delete(row)
    db.commit()
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"status": "logged_out"}

@app.get("/api/v1/auth/sessions")
def list_auth_sessions(session=Depends(current_session), db: DBSession = Depends(get_db)):
    current, user = session
    now = datetime.now(timezone.utc)
    rows = db.scalars(select(Session).where(
        Session.user_id == user.id,
        Session.expires_at > now,
    ).order_by(Session.created_at.desc())).all()
    return [{
        "id": item.id,
        "created_at": item.created_at,
        "last_seen_at": item.last_seen_at,
        "expires_at": item.expires_at,
        "current": item.id == current.id,
    } for item in rows]


@app.delete("/api/v1/auth/sessions/others")
def revoke_other_auth_sessions(session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    current, user = session
    result = db.execute(delete(Session).where(
        Session.user_id == user.id,
        Session.id != current.id,
    ))
    revoked_count = result.rowcount or 0
    write_audit(
        db, "auth.sessions.others_revoked", actor_user_id=user.id,
        resource_type="session", resource_id=current.id,
        metadata={"revoked_count": revoked_count},
    )
    db.commit()
    return {"revoked_count": revoked_count}


@app.delete("/api/v1/auth/sessions/{session_id}", status_code=204)
def revoke_auth_session(
    session_id: str,
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    current, user = session
    if session_id == current.id:
        raise HTTPException(status_code=409, detail="Use logout to revoke the current session")
    target = db.scalar(select(Session).where(
        Session.id == session_id,
        Session.user_id == user.id,
    ))
    if target is None:
        raise HTTPException(status_code=404, detail="Session not found")
    db.delete(target)
    write_audit(
        db, "auth.session.revoked", actor_user_id=user.id,
        resource_type="session", resource_id=target.id,
        metadata={"self_service": True},
    )
    db.commit()
    return Response(status_code=204)


@app.get("/api/v1/organizations")
def list_organizations(session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    memberships = db.scalars(select(Membership).where(Membership.user_id == user.id)).all()
    return [{"id": o.id, "name": o.name, "role": m.role}
            for m in memberships if (o := db.get(Organization, m.organization_id))]

@app.get("/api/v1/organizations/{org_id}/members")
def list_organization_members(
    org_id: str,
    session=Depends(current_session),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, org_id, "organization.members.read")
    rows = db.scalars(select(Membership).where(
        Membership.organization_id == org_id
    ).order_by(Membership.role, Membership.id)).all()
    result = []
    for row in rows:
        member = db.get(User, row.user_id)
        if member:
            result.append({
                "membership_id": row.id,
                "user_id": member.id,
                "email": member.email,
                "display_name": member.display_name,
                "role": row.role,
            })
    return result


@app.delete("/api/v1/organizations/{org_id}/members/{membership_id}/sessions")
def revoke_member_sessions(
    org_id: str,
    membership_id: str,
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    current, actor = session
    require_org_permission(db, actor, org_id, "organization.members.manage")
    target = db.scalar(select(Membership).where(
        Membership.id == membership_id,
        Membership.organization_id == org_id,
    ))
    if target is None:
        raise HTTPException(status_code=404, detail="Organization membership not found")
    result = db.execute(delete(Session).where(
        Session.user_id == target.user_id,
        Session.id != current.id,
    ))
    revoked_count = result.rowcount or 0
    write_audit(
        db, "organization.member.sessions_revoked", actor_user_id=actor.id,
        organization_id=org_id, resource_type="membership",
        resource_id=target.id, metadata={"revoked_count": revoked_count},
    )
    db.commit()
    return {"revoked_count": revoked_count}


@app.post("/api/v1/organizations/{org_id}/members", status_code=201)
def add_organization_member(
    org_id: str,
    data: OrganizationMemberIn,
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, org_id, "organization.members.manage")
    email = data.email.strip().lower()
    member = db.scalar(select(User).where(User.email == email))
    if member is None:
        raise HTTPException(status_code=404, detail="User must have an existing account")
    existing = db.scalar(select(Membership).where(
        Membership.organization_id == org_id,
        Membership.user_id == member.id,
    ))
    if existing:
        raise HTTPException(status_code=409, detail="User is already an organization member")
    membership = Membership(
        id=str(uuid4()),
        organization_id=org_id,
        user_id=member.id,
        role=data.role,
    )
    db.add(membership)
    db.flush()
    write_audit(
        db, "organization.member.added", actor_user_id=user.id,
        organization_id=org_id, resource_type="membership",
        resource_id=membership.id, metadata={"role": data.role},
    )
    db.commit()
    return {
        "membership_id": membership.id,
        "user_id": member.id,
        "email": member.email,
        "display_name": member.display_name,
        "role": membership.role,
    }


@app.patch("/api/v1/organizations/{org_id}/members/{membership_id}")
def update_organization_member(
    org_id: str,
    membership_id: str,
    data: OrganizationMemberRoleIn,
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, org_id, "organization.members.manage")
    target = db.scalar(select(Membership).where(
        Membership.id == membership_id,
        Membership.organization_id == org_id,
    ))
    if target is None:
        raise HTTPException(status_code=404, detail="Organization membership not found")
    if target.role == "owner":
        raise HTTPException(status_code=409, detail="Owner membership cannot be changed through this endpoint")
    previous_role = target.role
    target.role = data.role
    write_audit(
        db, "organization.member.role_changed", actor_user_id=user.id,
        organization_id=org_id, resource_type="membership",
        resource_id=target.id,
        metadata={"previous_role": previous_role, "new_role": data.role},
    )
    db.commit()
    return {"membership_id": target.id, "user_id": target.user_id, "role": target.role}


@app.delete("/api/v1/organizations/{org_id}/members/{membership_id}", status_code=204)
def remove_organization_member(
    org_id: str,
    membership_id: str,
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, org_id, "organization.members.manage")
    target = db.scalar(select(Membership).where(
        Membership.id == membership_id,
        Membership.organization_id == org_id,
    ))
    if target is None:
        raise HTTPException(status_code=404, detail="Organization membership not found")
    if target.role == "owner":
        raise HTTPException(status_code=409, detail="Owner membership cannot be removed through this endpoint")
    write_audit(
        db, "organization.member.removed", actor_user_id=user.id,
        organization_id=org_id, resource_type="membership", resource_id=target.id,
        metadata={"role": target.role},
    )
    db.delete(target)
    db.commit()
    return Response(status_code=204)


@app.post("/api/v1/organizations", status_code=201)
def create_organization(data: OrganizationIn, session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    _, user = session
    org = Organization(id=str(uuid4()), name=data.name.strip(), created_by=user.id)
    db.add(org)
    db.flush()
    db.add(Membership(id=str(uuid4()), organization_id=org.id, user_id=user.id, role="owner"))
    write_audit(db, "organization.created", actor_user_id=user.id, organization_id=org.id,
                resource_type="organization", resource_id=org.id)
    db.commit()
    return {"id": org.id, "name": org.name, "role": "owner"}

@app.post("/api/v1/research/projects", status_code=201)
def create_project(data: ProjectIn, x_organization_id: str = Header(alias="X-Organization-Id"),
                   session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    now = utcnow()
    project = ResearchProject(id=str(uuid4()), organization_id=x_organization_id,
        title=data.title.strip(), description=data.description, objective=data.objective,
        status=data.status, created_by=user.id, created_at=now, updated_at=now)
    db.add(project)
    write_audit(db, "research.project.created", actor_user_id=user.id,
                organization_id=x_organization_id, resource_type="research_project", resource_id=project.id)
    db.commit()
    return {"id": project.id, "organization_id": project.organization_id,
            "title": project.title, "description": project.description,
            "objective": project.objective, "status": project.status, "created_by": project.created_by}

@app.get("/api/v1/research/projects")
def list_projects(x_organization_id: str = Header(alias="X-Organization-Id"),
                  session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    rows = db.scalars(select(ResearchProject).where(
        ResearchProject.organization_id == x_organization_id).order_by(ResearchProject.created_at.desc())).all()
    return [{"id": p.id, "organization_id": p.organization_id, "title": p.title,
             "description": p.description, "objective": p.objective, "status": p.status,
             "created_by": p.created_by} for p in rows]

@app.post("/api/v1/research/records", status_code=201)
def create_record(data: RecordIn, x_organization_id: str = Header(alias="X-Organization-Id"),
                  session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    project = db.scalar(select(ResearchProject).where(
        ResearchProject.id == data.project_id, ResearchProject.organization_id == x_organization_id))
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")
    now = utcnow()
    record = ResearchRecord(id=str(uuid4()), organization_id=x_organization_id,
        project_id=project.id, title=data.title.strip(), record_type=data.record_type,
        content=data.content, status=data.status, created_by=user.id, created_at=now, updated_at=now)
    db.add(record)
    db.flush()
    emit_event(db, "ResearchRecordCreated", record.id, x_organization_id, {
        "contract_version": "1.0", "source_product": "research-workspace",
        "record_id": record.id, "project_id": project.id, "title": record.title,
        "status": record.status, "updated_at": now.isoformat(),
        "organization_id": x_organization_id, "created_by": user.id})
    write_audit(db, "research.record.created", actor_user_id=user.id,
                organization_id=x_organization_id, resource_type="research_record", resource_id=record.id)
    db.commit()
    return {"id": record.id, "organization_id": record.organization_id,
            "project_id": record.project_id, "title": record.title, "record_type": record.record_type,
            "content": record.content, "status": record.status, "created_by": record.created_by}

@app.get("/api/v1/research/records")
def list_records(project_id: str, x_organization_id: str = Header(alias="X-Organization-Id"),
                 session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    project = db.scalar(select(ResearchProject).where(
        ResearchProject.id == project_id, ResearchProject.organization_id == x_organization_id))
    if not project:
        raise HTTPException(status_code=404, detail="Research project not found")
    rows = db.scalars(select(ResearchRecord).where(
        ResearchRecord.project_id == project_id, ResearchRecord.organization_id == x_organization_id
    ).order_by(ResearchRecord.created_at.desc())).all()
    return [{"id": r.id, "organization_id": r.organization_id, "project_id": r.project_id,
             "title": r.title, "record_type": r.record_type, "content": r.content,
             "status": r.status, "created_by": r.created_by} for r in rows]

@app.post("/api/v1/research/artifacts", status_code=201)
def create_research_artifact(
    data: ResearchArtifactIn,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    project = db.scalar(select(ResearchProject).where(
        ResearchProject.id == data.project_id,
        ResearchProject.organization_id == x_organization_id,
    ))
    if project is None:
        raise HTTPException(status_code=404, detail="Research project not found")
    if data.artifact_type == "evidence":
        provenance_keys = ("source_uri", "source_record_id", "content_sha256", "dataset_id")
        if not any(data.provenance.get(key) for key in provenance_keys):
            raise HTTPException(status_code=422, detail="Evidence requires source provenance")
    now = utcnow()
    artifact = ResearchArtifact(
        id=str(uuid4()),
        logical_id=str(uuid4()),
        organization_id=x_organization_id,
        project_id=project.id,
        artifact_type=data.artifact_type,
        title=data.title.strip(),
        content=data.content,
        status=data.status,
        version=1,
        structured_data=json.dumps(data.structured_data, sort_keys=True),
        provenance=json.dumps(data.provenance, sort_keys=True),
        created_by=user.id,
        created_at=now,
        updated_at=now,
    )
    db.add(artifact)
    db.flush()
    write_audit(
        db, "research.artifact.created", actor_user_id=user.id,
        organization_id=x_organization_id, resource_type="research_artifact",
        resource_id=artifact.id, metadata={"artifact_type": artifact.artifact_type, "version": 1},
    )
    db.commit()
    return serialize_research_artifact(artifact)


@app.get("/api/v1/research/artifacts")
def list_research_artifacts(
    project_id: str,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(current_session),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    project = db.scalar(select(ResearchProject).where(
        ResearchProject.id == project_id,
        ResearchProject.organization_id == x_organization_id,
    ))
    if project is None:
        raise HTTPException(status_code=404, detail="Research project not found")
    rows = db.scalars(select(ResearchArtifact).where(
        ResearchArtifact.project_id == project_id,
        ResearchArtifact.organization_id == x_organization_id,
    ).order_by(ResearchArtifact.created_at.desc(), ResearchArtifact.version.desc())).all()
    return [serialize_research_artifact(item) for item in rows]


@app.get("/api/v1/research/artifacts/{artifact_id}")
def get_research_artifact(
    artifact_id: str,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(current_session),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    artifact = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    if artifact is None:
        raise HTTPException(status_code=404, detail="Research artifact not found")
    return serialize_research_artifact(artifact)


@app.post("/api/v1/research/artifacts/{artifact_id}/links", status_code=201)
def create_research_artifact_link(
    artifact_id: str,
    data: ResearchArtifactLinkIn,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    source = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    target = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == data.target_artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    if source is None or target is None:
        raise HTTPException(status_code=404, detail="Research artifact not found")
    if source.project_id != target.project_id:
        raise HTTPException(status_code=422, detail="Traceability links must remain within one research project")
    allowed = ALLOWED_RESEARCH_LINKS.get((source.artifact_type, target.artifact_type), set())
    if data.relation_type not in allowed:
        raise HTTPException(status_code=422, detail="Relation type is not valid for these artifact types")
    duplicate = db.scalar(select(ResearchArtifactLink).where(
        ResearchArtifactLink.source_artifact_id == source.id,
        ResearchArtifactLink.target_artifact_id == target.id,
        ResearchArtifactLink.relation_type == data.relation_type,
    ))
    if duplicate:
        raise HTTPException(status_code=409, detail="Traceability link already exists")
    link = ResearchArtifactLink(
        id=str(uuid4()),
        organization_id=x_organization_id,
        project_id=source.project_id,
        source_artifact_id=source.id,
        target_artifact_id=target.id,
        relation_type=data.relation_type,
        created_by=user.id,
        created_at=utcnow(),
    )
    db.add(link)
    db.flush()
    write_audit(
        db, "research.artifact.linked", actor_user_id=user.id,
        organization_id=x_organization_id, resource_type="research_artifact_link",
        resource_id=link.id, metadata={
            "source_artifact_id": source.id,
            "target_artifact_id": target.id,
            "relation_type": data.relation_type,
        },
    )
    db.commit()
    return {
        "id": link.id,
        "project_id": link.project_id,
        "source_artifact_id": link.source_artifact_id,
        "target_artifact_id": link.target_artifact_id,
        "relation_type": link.relation_type,
    }


@app.get("/api/v1/research/artifacts/{artifact_id}/links")
def list_research_artifact_links(
    artifact_id: str,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(current_session),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    artifact = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    if artifact is None:
        raise HTTPException(status_code=404, detail="Research artifact not found")
    rows = db.scalars(select(ResearchArtifactLink).where(
        ResearchArtifactLink.project_id == artifact.project_id,
        (ResearchArtifactLink.source_artifact_id == artifact_id) |
        (ResearchArtifactLink.target_artifact_id == artifact_id),
    ).order_by(ResearchArtifactLink.created_at.asc())).all()
    result = []
    for link in rows:
        source = db.get(ResearchArtifact, link.source_artifact_id)
        target = db.get(ResearchArtifact, link.target_artifact_id)
        if source and target:
            result.append({
                "id": link.id,
                "source_artifact_id": source.id,
                "source_type": source.artifact_type,
                "source_title": source.title,
                "target_artifact_id": target.id,
                "target_type": target.artifact_type,
                "target_title": target.title,
                "relation_type": link.relation_type,
                "direction": "outgoing" if source.id == artifact_id else "incoming",
            })
    return result


@app.post("/api/v1/research/artifacts/{artifact_id}/versions", status_code=201)
def create_research_artifact_version(
    artifact_id: str,
    data: ResearchArtifactVersionIn,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(require_csrf),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    current = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    if current is None:
        raise HTTPException(status_code=404, detail="Research artifact not found")
    if current.status == "archived":
        raise HTTPException(status_code=409, detail="Archived artifacts cannot be versioned")
    latest = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.logical_id == current.logical_id,
    ).order_by(ResearchArtifact.version.desc()).limit(1))
    if latest is None or latest.id != current.id:
        raise HTTPException(status_code=409, detail="Create a new version from the latest artifact version")
    changes = data.model_dump(exclude_unset=True)
    structured_data = changes.get("structured_data", json.loads(current.structured_data or "{}"))
    provenance = changes.get("provenance", json.loads(current.provenance or "{}"))
    if current.artifact_type == "evidence":
        provenance_keys = ("source_uri", "source_record_id", "content_sha256", "dataset_id")
        if not any(provenance.get(key) for key in provenance_keys):
            raise HTTPException(status_code=422, detail="Evidence requires source provenance")
    now = utcnow()
    new_version = ResearchArtifact(
        id=str(uuid4()),
        logical_id=current.logical_id,
        organization_id=current.organization_id,
        project_id=current.project_id,
        artifact_type=current.artifact_type,
        title=(changes.get("title") or current.title).strip(),
        content=changes.get("content", current.content),
        status=changes.get("status", "draft"),
        version=current.version + 1,
        structured_data=json.dumps(structured_data, sort_keys=True),
        provenance=json.dumps(provenance, sort_keys=True),
        created_by=user.id,
        supersedes_id=current.id,
        created_at=now,
        updated_at=now,
    )
    current.status = "superseded"
    current.updated_at = now
    db.add(new_version)
    db.flush()
    write_audit(
        db, "research.artifact.version_created", actor_user_id=user.id,
        organization_id=x_organization_id, resource_type="research_artifact",
        resource_id=new_version.id, metadata={
            "logical_id": new_version.logical_id,
            "version": new_version.version,
            "supersedes_id": current.id,
        },
    )
    db.commit()
    return serialize_research_artifact(new_version)


@app.get("/api/v1/research/artifacts/{artifact_id}/versions")
def list_research_artifact_versions(
    artifact_id: str,
    x_organization_id: str = Header(alias="X-Organization-Id"),
    session=Depends(current_session),
    db: DBSession = Depends(get_db),
):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    artifact = db.scalar(select(ResearchArtifact).where(
        ResearchArtifact.id == artifact_id,
        ResearchArtifact.organization_id == x_organization_id,
    ))
    if artifact is None:
        raise HTTPException(status_code=404, detail="Research artifact not found")
    rows = db.scalars(select(ResearchArtifact).where(
        ResearchArtifact.logical_id == artifact.logical_id,
    ).order_by(ResearchArtifact.version.asc())).all()
    return [serialize_research_artifact(item) for item in rows]


@app.get("/api/v1/rdm/research-projections")
def manager_research_projections(x_organization_id: str = Header(alias="X-Organization-Id"),
                                 session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.read")
    rows = db.scalars(select(ManagerProjection).where(
        ManagerProjection.organization_id == x_organization_id
    ).order_by(ManagerProjection.received_at.desc())).all()
    return [{"id": p.id, "source_product": p.source_product,
             "source_record_id": p.source_record_id, "organization_id": p.organization_id,
             "project_id": p.project_id, "title": p.title, "status": p.status,
             "source_updated_at": p.source_updated_at.isoformat(),
             "received_at": p.received_at.isoformat()} for p in rows]


@app.get("/api/v1/audit")
def list_audit(x_organization_id: str = Header(alias="X-Organization-Id"),
               session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "audit.read")
    rows = db.scalars(select(AuditLog).where(
        AuditLog.organization_id == x_organization_id
    ).order_by(AuditLog.created_at.desc()).limit(200)).all()
    return [{
        "id": row.id, "actor_user_id": row.actor_user_id, "organization_id": row.organization_id,
        "action": row.action, "resource_type": row.resource_type, "resource_id": row.resource_id,
        "outcome": row.outcome, "request_id": row.request_id,
        "metadata": json.loads(row.metadata_json), "created_at": row.created_at.isoformat(),
    } for row in rows]

@app.get("/api/v1/integration/events")
def list_events(x_organization_id: str = Header(alias="X-Organization-Id"),
                session=Depends(current_session), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "integration.read")
    rows = db.scalars(select(OutboxEvent).where(
        OutboxEvent.organization_id == x_organization_id
    ).order_by(OutboxEvent.created_at.desc()).limit(100)).all()
    return [{"event_id": e.id, "event_type": e.event_type, "contract_version": e.contract_version,
             "aggregate_id": e.aggregate_id, "organization_id": e.organization_id,
             "payload": json.loads(e.payload), "created_at": e.created_at.isoformat(),
             "status": e.status, "attempts": e.attempts, "last_error": e.last_error,
             "processed_at": e.processed_at.isoformat() if e.processed_at else None} for e in rows]


@app.patch("/api/v1/research/records/{record_id}")
def update_record(record_id: str, data: RecordUpdateIn,
                  x_organization_id: str = Header(alias="X-Organization-Id"),
                  session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "research.write")
    record = db.scalar(select(ResearchRecord).where(
        ResearchRecord.id == record_id,
        ResearchRecord.organization_id == x_organization_id))
    if not record:
        raise HTTPException(status_code=404, detail="Research record not found")
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one update field is required")
    for key, value in changes.items():
        setattr(record, key, value.strip() if key == "title" else value)
    record.updated_at = utcnow()
    db.flush()
    emit_event(db, "ResearchRecordUpdated", record.id, x_organization_id, {
        "contract_version": "1.0", "source_product": "research-workspace",
        "record_id": record.id, "project_id": record.project_id, "title": record.title,
        "status": record.status, "updated_at": record.updated_at.isoformat(),
        "organization_id": x_organization_id, "updated_by": user.id})
    write_audit(db, "research.record.updated", actor_user_id=user.id,
                organization_id=x_organization_id, resource_type="research_record", resource_id=record.id,
                metadata={"changed_fields": sorted(changes.keys())})
    db.commit()
    return {"id": record.id, "organization_id": record.organization_id,
            "project_id": record.project_id, "title": record.title,
            "record_type": record.record_type, "content": record.content,
            "status": record.status, "created_by": record.created_by}

@app.post("/api/v1/integration/events/{event_id}/replay")
def replay_event(event_id: str, x_organization_id: str = Header(alias="X-Organization-Id"),
                 session=Depends(require_csrf), db: DBSession = Depends(get_db)):
    _, user = session
    require_org_permission(db, user, x_organization_id, "integration.replay")
    event = db.scalar(select(OutboxEvent).where(
        OutboxEvent.id == event_id, OutboxEvent.organization_id == x_organization_id))
    if event is None:
        raise HTTPException(status_code=404, detail="Integration event not found")
    if event.status != "dead_letter":
        raise HTTPException(status_code=409, detail="Only dead-letter events can be replayed")
    event.status = "pending"
    event.attempts = 0
    event.available_at = utcnow()
    event.dead_lettered_at = None
    event.last_error = None
    event.processed_at = None
    write_audit(db, "integration.event.replayed", actor_user_id=user.id,
                organization_id=x_organization_id, resource_type="outbox_event", resource_id=event.id)
    db.commit()
    return {"event_id": event.id, "status": event.status}


# Serve the compiled React portal and API from one origin in production.
# This keeps session cookies same-origin and avoids cross-origin auth complexity.
frontend_dir = Path(__file__).parent / "static"
if frontend_dir.is_dir():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
