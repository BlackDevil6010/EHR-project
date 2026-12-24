import hashlib
import hmac
import json
import os
import uuid
from django.db import models, transaction
from django.utils import timezone
from patients.models import Patient
from users.models import Doctor, Hospital


def _get_audit_signing_key() -> bytes:
    raw = os.environ.get("AUDIT_SIGNING_KEY") or "medilink-dev-audit-signing-key"
    return hashlib.sha256(raw.encode("utf-8")).digest()


def compute_audit_hash(
    previous_hash: str,
    timestamp_iso: str,
    action: str,
    resource: str,
    patient_id: str,
    doctor_id: str,
    hospital_id: str,
    purpose: str,
    metadata,
) -> str:
    canonical_meta = json.dumps(metadata or {}, sort_keys=True, separators=(",", ":"), default=str)
    payload = "|".join([
        previous_hash or ("0" * 64),
        timestamp_iso or "",
        action or "",
        resource or "",
        str(patient_id or ""),
        str(doctor_id or ""),
        str(hospital_id or ""),
        purpose or "",
        canonical_meta,
    ])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def sign_audit_hash(record_hash: str) -> str:
    return hmac.new(_get_audit_signing_key(), record_hash.encode("utf-8"), hashlib.sha256).hexdigest()


class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    timestamp = models.DateTimeField(default=timezone.now)

    action = models.CharField(max_length=255)  # e.g., PATIENT_RECORD_VIEWED, PATIENT_ACCESS_APPROVED
    resource = models.CharField(max_length=255, null=True, blank=True)  # e.g., Lab Reports, Prescription

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True)

    purpose = models.TextField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    previous_hash = models.CharField(max_length=64, default="0" * 64)
    record_hash = models.CharField(max_length=64, blank=True, default="")
    signature = models.CharField(max_length=64, blank=True, default="")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("AuditLog records cannot be modified after creation.")
        if not self.timestamp:
            self.timestamp = timezone.now()

        with transaction.atomic():
            if not self.record_hash:
                last = AuditLog.objects.order_by("-timestamp", "-id").first()
                self.previous_hash = last.record_hash if (last and last.record_hash) else ("0" * 64)
                self.record_hash = compute_audit_hash(
                    self.previous_hash,
                    self.timestamp.isoformat(),
                    self.action,
                    self.resource,
                    self.patient_id,
                    self.doctor_id,
                    self.hospital_id,
                    self.purpose,
                    self.metadata,
                )
            if not self.signature:
                self.signature = sign_audit_hash(self.record_hash)
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("AuditLog records cannot be deleted.")

    def __str__(self):
        return f"{self.timestamp} - {self.action}"

    class Meta:
        ordering = ["-timestamp"]
