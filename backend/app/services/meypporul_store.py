"""Opt-in local JSONL research records, with owner scoping and durable appends.

Local file locks serialize threads/processes. fsync precedes success. A corrupt
file fails closed. No cloud/network-filesystem durability claim is made.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from uuid import UUID, uuid5, NAMESPACE_URL
import hashlib
import json
import os

from backend.app.services.meypporul import research_scenario, research_infer, submit_verification


class StoreUnavailable(RuntimeError):
    pass


class InvestigationConflict(ValueError):
    pass


_THREAD_LOCK = RLock()


def store_path():
    configured = os.getenv("MEYPPORUL_RESEARCH_STORE", "")
    if not configured:
        raise StoreUnavailable("Research persistence is disabled. Configure MEYPPORUL_RESEARCH_STORE for a local .jsonl file.")
    path = Path(configured).expanduser().resolve()
    if path.suffix.lower() != ".jsonl":
        raise StoreUnavailable("MEYPPORUL_RESEARCH_STORE must name a local .jsonl research file.")
    return path


@contextmanager
def locked_store():
    path = store_path()
    with _THREAD_LOCK:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with Path(str(path) + ".lock").open("a+b") as lock:
                lock.seek(0, 2)
                if lock.tell() == 0:
                    lock.write(b"0")
                    lock.flush()
                lock.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                try:
                    yield path
                finally:
                    lock.seek(0)
                    if os.name == "nt":
                        msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        except OSError as exc:
            raise StoreUnavailable("Local research storage is unavailable; check configured storage permissions and capacity.") from exc


def _read(path):
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8") as handle:
            records = [json.loads(line) for line in handle]
        if any(not isinstance(item, dict) or not all(k in item for k in ("investigation_id", "owner_user_id", "organization_id")) for item in records):
            raise ValueError("Unknown record format")
        return records
    except (ValueError, UnicodeError) as exc:
        raise StoreUnavailable("Research storage contains an unreadable record; operator review is required. No data was discarded.") from exc


def get_investigation(investigation_id, organization_id, user_id):
    target = str(UUID(str(investigation_id)))
    with locked_store() as path:
        record = next((r for r in _read(path) if r["investigation_id"] == target
                       and r["organization_id"] == str(organization_id) and r["owner_user_id"] == str(user_id)), None)
    if record is None:
        raise LookupError("Investigation not found or access denied.")
    return record


def persist_investigation(request, organization_id, user_id):
    """Recompute trusted assessment; never accept client assessments or owner IDs."""
    from backend.app.schemas.meypporul import InvestigationRequest
    payload = InvestigationRequest.model_validate(request).model_dump(mode="json")
    store_path()
    fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True, allow_nan=False).encode()).hexdigest()
    identifier = str(uuid5(NAMESPACE_URL, f"meypporul:{organization_id}:{user_id}:{payload['request_id']}"))
    with locked_store() as path:
        existing = next((r for r in _read(path) if r["investigation_id"] == identifier), None)
        if existing:
            if existing["request_hash"] != fingerprint:
                raise InvestigationConflict("This save request already exists with different content. Start a new review before saving changes.")
            return existing
        scenario = research_scenario(payload["scenario_id"])
        initial = research_infer(scenario["inference_input"])
        reassessment = submit_verification(payload["scenario_id"], payload["verification"]) if payload["verification"] else None
        now = datetime.now(timezone.utc).isoformat()
        record = {"schema_version": 1, "investigation_id": identifier, "request_hash": fingerprint,
                  "organization_id": str(organization_id), "owner_user_id": str(user_id),
                  "created_at": now, "data_source": "SYNTHETIC_RESEARCH", "scenario_id": payload["scenario_id"],
                  "scenario_name": scenario["name"], "model": initial["model"],
                  "initial_assessment": initial, "verification": payload["verification"],
                  "reassessment": reassessment, "review": {**payload["review"], "reviewer_id": str(user_id), "reviewed_at": now},
                  "review_status": "REVIEWED_ADVISORY_ONLY", "physical_diagnosis_confirmed": False}
        with path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, allow_nan=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
    return record
