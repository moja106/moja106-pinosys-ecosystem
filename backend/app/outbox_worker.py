"""PostgreSQL-backed at-least-once outbox dispatcher.

Run with: python -m app.outbox_worker
"""
import json
import logging
import os
import time
from datetime import timedelta
from sqlalchemy import select
from .db import SessionLocal
from .models import ManagerProjection, OutboxEvent, utcnow

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
log = logging.getLogger("pinosys.outbox")
MAX_ATTEMPTS = int(os.getenv("OUTBOX_MAX_ATTEMPTS", "8"))
POLL_SECONDS = float(os.getenv("OUTBOX_POLL_SECONDS", "2"))

def process_one() -> bool:
    """Claim and process one event atomically; safe for multiple PostgreSQL workers."""
    db = SessionLocal()
    try:
        now = utcnow()
        event = db.scalar(
            select(OutboxEvent)
            .where(OutboxEvent.status == "pending", OutboxEvent.available_at <= now)
            .order_by(OutboxEvent.created_at, OutboxEvent.id)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if event is None:
            db.rollback()
            return False
        payload = json.loads(event.payload)
        if event.contract_version != "1.0":
            raise ValueError(f"Unsupported contract version: {event.contract_version}")
        if event.event_type not in {"ResearchRecordCreated", "ResearchRecordUpdated"}:
            raise ValueError(f"Unsupported event type: {event.event_type}")
        required = {"record_id", "project_id", "title", "status", "updated_at", "organization_id"}
        if not required.issubset(payload):
            raise ValueError("Event payload is missing required contract fields")
        existing = db.scalar(select(ManagerProjection).where(
            ManagerProjection.source_event_id == event.id
        ))
        if existing is None:
            from datetime import datetime
            db.add(ManagerProjection(
                id=event.id, source_event_id=event.id,
                source_product=payload.get("source_product", "research-workspace"),
                source_record_id=payload["record_id"],
                organization_id=payload["organization_id"],
                project_id=payload["project_id"], title=payload["title"],
                status=payload["status"],
                source_updated_at=datetime.fromisoformat(payload["updated_at"]),
            ))
        event.status = "processed"
        event.processed_at = now
        event.last_error = None
        db.commit()
        log.info("outbox_event_processed event_id=%s type=%s", event.id, event.event_type)
        return True
    except Exception as exc:
        db.rollback()
        # Persist retry metadata separately so a failed consumer transaction cannot
        # roll back the attempt counter or terminal dead-letter state.
        try:
            event_id = locals().get("event").id
            failed = db.get(OutboxEvent, event_id)
            if failed is not None:
                failed.attempts += 1
                failed.last_error = f"{type(exc).__name__}: {exc}"[:1000]
                failed.processed_at = None
                if failed.attempts >= MAX_ATTEMPTS:
                    failed.status = "dead_letter"
                    failed.dead_lettered_at = utcnow()
                else:
                    failed.status = "pending"
                    failed.available_at = utcnow() + timedelta(seconds=min(300, 2 ** failed.attempts))
                db.commit()
                log.warning("outbox_event_failed event_id=%s attempts=%s state=%s", failed.id, failed.attempts, failed.status)
        except Exception:
            db.rollback()
            log.exception("outbox_failure_state_persist_failed")
        return True
    finally:
        db.close()

def run_forever() -> None:
    log.info("outbox_worker_started")
    while True:
        if not process_one():
            time.sleep(POLL_SECONDS)

if __name__ == "__main__":
    run_forever()
