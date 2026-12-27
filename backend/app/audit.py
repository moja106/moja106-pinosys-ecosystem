"""Minimal append-only application audit writer with request correlation."""
import json
from contextvars import ContextVar
from uuid import uuid4
from .models import AuditLog

_request_id: ContextVar[str] = ContextVar("pinosys_request_id", default="")

def set_request_id(value: str):
    return _request_id.set(value)

def reset_request_id(token):
    _request_id.reset(token)

def write_audit(db, action: str, actor_user_id: str | None = None,
                organization_id: str | None = None, resource_type: str | None = None,
                resource_id: str | None = None, outcome: str = "success",
                metadata: dict | None = None):
    row = AuditLog(
        id=str(uuid4()), actor_user_id=actor_user_id,
        organization_id=organization_id, action=action,
        resource_type=resource_type, resource_id=resource_id,
        outcome=outcome, request_id=_request_id.get() or str(uuid4()),
        metadata_json=json.dumps(metadata or {}, ensure_ascii=False),
    )
    db.add(row)
    db.flush()
    return row
