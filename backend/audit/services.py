import hmac
import json
import os
from datetime import datetime, timezone
from django.conf import settings
import requests
from .models import AuditLog, compute_audit_hash, sign_audit_hash


def verify_audit_chain() -> dict:
    """Verify hash-chain linkage and HMAC-SHA256 signatures across all AuditLog rows."""
    rows = AuditLog.objects.order_by("timestamp", "id")
    prev = "0" * 64
    tampered_ids = []
    total = 0
    latest_hash = prev

    for row in rows:
        total += 1
        ts_iso = row.timestamp.isoformat() if row.timestamp else ""
        expected_hash = compute_audit_hash(
            prev,
            ts_iso,
            row.action,
            row.resource,
            row.patient_id,
            row.doctor_id,
            row.hospital_id,
            row.purpose,
            row.metadata,
        )
        expected_sig = sign_audit_hash(expected_hash)
        link_ok = hmac.compare_digest(row.previous_hash or "", prev)
        hash_ok = hmac.compare_digest(row.record_hash or "", expected_hash)
        sig_ok = hmac.compare_digest(row.signature or "", expected_sig)

        if not (link_ok and hash_ok and sig_ok):
            tampered_ids.append(str(row.id))

        prev = row.record_hash or expected_hash
        latest_hash = prev

    return {
        "valid": len(tampered_ids) == 0,
        "total_checked": total,
        "tampered_ids": tampered_ids,
        "latest_root_hash": latest_hash,
    }


def _anchor_file_path() -> str:
    root_dir = getattr(settings, "ROOT_DIR", settings.BASE_DIR.parent)
    logs_dir = os.path.join(str(root_dir), "logs")
    os.makedirs(logs_dir, exist_ok=True)
    return os.path.join(logs_dir, "audit_anchors.jsonl")


def anchor_root_hash() -> dict:
    """Anchor the current AuditLog root hash externally (zero PHI) to WORM log and optional webhook."""
    last = AuditLog.objects.order_by("-timestamp", "-id").first()
    root_hash = last.record_hash if (last and last.record_hash) else ("0" * 64)
    total_records = AuditLog.objects.count()
    anchored_at = datetime.now(timezone.utc).isoformat()
    receipt = {
        "root_hash": root_hash,
        "signature": sign_audit_hash(f"{root_hash}|{total_records}|{anchored_at}"),
        "total_records": total_records,
        "anchored_at": anchored_at,
        "external_webhook_status": "not_configured",
    }

    webhook_url = os.environ.get("AUDIT_ANCHOR_WEBHOOK_URL", "").strip()
    if webhook_url:
        try:
            resp = requests.post(webhook_url, json=receipt, timeout=5)
            receipt["external_webhook_status"] = f"http_{resp.status_code}"
        except Exception as exc:
            receipt["external_webhook_status"] = f"error: {exc}"

    with open(_anchor_file_path(), "a", encoding="utf-8") as f:
        f.write(json.dumps(receipt) + "\n")

    return receipt


def get_latest_anchor() -> dict:
    path = _anchor_file_path()
    if not os.path.exists(path):
        return {"anchored": False}
    last_line = ""
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                last_line = line.strip()
    if not last_line:
        return {"anchored": False}
    data = json.loads(last_line)
    data["anchored"] = True
    return data
