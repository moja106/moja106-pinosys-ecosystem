import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession
from .db import get_db
from .models import Session, User

COOKIE_NAME = "pinosys_session"
SESSION_HOURS = int(os.getenv("SESSION_HOURS", "12"))

def hash_secret(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return "scrypt$" + salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt_hex, digest_hex = stored.split("$", 2)
        if scheme != "scrypt":
            return False
        actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        return hmac.compare_digest(actual.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def create_session(db: DBSession, user_id: str):
    raw = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(32)
    row = Session(id=str(uuid4()), token_hash=hash_secret(raw), csrf_token=csrf,
                  user_id=user_id, expires_at=datetime.now(timezone.utc)+timedelta(hours=SESSION_HOURS))
    db.add(row)
    db.commit()
    return raw, csrf, row.expires_at

def current_session(request: Request, db: DBSession = Depends(get_db)):
    raw = request.cookies.get(COOKIE_NAME)
    if not raw:
        raise HTTPException(status_code=401, detail="Authentication required")
    row = db.scalar(select(Session).where(Session.token_hash == hash_secret(raw)))
    now = datetime.now(timezone.utc)
    if not row or row.expires_at.replace(tzinfo=timezone.utc) <= now:
        if row:
            db.delete(row); db.commit()
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    user = db.get(User, row.user_id)
    if not user or not user.active:
        raise HTTPException(status_code=401, detail="Account inactive")
    return row, user

def require_csrf(x_csrf_token: str | None = Header(default=None), session=Depends(current_session)):
    row, _ = session
    if not x_csrf_token or not hmac.compare_digest(x_csrf_token, row.csrf_token):
        raise HTTPException(status_code=403, detail="CSRF validation failed")
    return session
