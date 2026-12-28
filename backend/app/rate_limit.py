"""Database-backed, atomic rate limiting for authentication endpoints.

The implementation supports the PostgreSQL production database and SQLite test
database. Bucket keys are SHA-256 digests; raw client addresses are not stored.
The caller must configure the ASGI server's trusted proxy list correctly when
running behind a reverse proxy. X-Forwarded-For is deliberately not trusted here.
"""
from __future__ import annotations

import hashlib
import os
import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request
from sqlalchemy import case, delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from .models import AuthRateLimitBucket


def client_address(request: Request) -> str:
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def enforce_auth_rate_limit(
    db: Session,
    request: Request,
    scope: str,
    *,
    limit: int,
    window_seconds: int = 60,
) -> None:
    """Atomically count attempts per client address and scope.

    A new fixed window starts at each integer window boundary. The upsert is
    atomic across API workers sharing PostgreSQL; SQLite is supported for tests.
    """
    if limit < 1 or window_seconds < 1:
        raise ValueError("Rate-limit settings must be positive")

    now_epoch = int(time.time())
    window_id = now_epoch // window_seconds
    now = datetime.now(timezone.utc)
    material = f"{scope}:{client_address(request)}".encode("utf-8")
    bucket_key = hashlib.sha256(material).hexdigest()
    dialect = db.get_bind().dialect.name

    if dialect == "postgresql":
        insert = pg_insert(AuthRateLimitBucket)
    elif dialect == "sqlite":
        insert = sqlite_insert(AuthRateLimitBucket)
    else:
        raise RuntimeError(f"Unsupported rate-limit database dialect: {dialect}")

    statement = insert.values(
        bucket_key=bucket_key,
        window_id=window_id,
        request_count=1,
        updated_at=now,
    )
    statement = statement.on_conflict_do_update(
        index_elements=[AuthRateLimitBucket.bucket_key],
        set_={
            "window_id": window_id,
            "request_count": case(
                (AuthRateLimitBucket.window_id == window_id,
                 AuthRateLimitBucket.request_count + 1),
                else_=1,
            ),
            "updated_at": now,
        },
    ).returning(AuthRateLimitBucket.request_count)

    count = db.execute(statement).scalar_one()
    # Opportunistic bounded-retention cleanup. It is not on the critical path
    # for correctness and only removes buckets inactive for more than 24 hours.
    db.execute(delete(AuthRateLimitBucket).where(
        AuthRateLimitBucket.updated_at < now - timedelta(hours=24)
    ))
    db.commit()

    if count > limit:
        retry_after = window_seconds - (now_epoch % window_seconds)
        raise HTTPException(
            status_code=429,
            detail="Too many authentication attempts. Try again later.",
            headers={"Retry-After": str(max(1, retry_after))},
        )


def configured_limit(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except ValueError:
        return default
