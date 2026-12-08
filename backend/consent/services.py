import logging
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from .models import AccessGrant
from audit.models import AuditLog

logger = logging.getLogger(__name__)

def parse_scopes(scope_data):
    """Safely parse scope list from JSONField, list, or string representation."""
    if isinstance(scope_data, list):
        return [str(s).strip() for s in scope_data]
    if isinstance(scope_data, str):
        try:
            import ast
            if scope_data.startswith('['):
                parsed = ast.literal_eval(scope_data)
                if isinstance(parsed, list):
                    return [str(s).strip() for s in parsed]
        except Exception:
            pass
        return [scope_data.strip()]
    return []

def validate_doctor_consent(doctor, patient, resource_name='full', action='read'):
    """
    Centralized consent authorization service.
    Validates:
      - Authenticated doctor account
      - Target patient identity
      - Approved, active, unexpired, non-revoked consent
      - Resource scope match
    Logs security audit events for both allowed and denied accesses.
    Returns (is_authorized: bool, grant: AccessGrant or None, reason: str)
    """
    if not doctor or not patient:
        return False, None, "Missing doctor or patient identifier."

    # Look up active approved grants
    now = timezone.now()
    grants = AccessGrant.objects.filter(
        doctor=doctor,
        patient=patient,
        status='approved'
    ).order_by('-approval_date', '-request_date')

    valid_grant = None
    expired_grant = None

    for grant in grants:
        if grant.expiry_date and grant.expiry_date <= now:
            if not expired_grant:
                expired_grant = grant
            continue
        if grant.status != 'approved':
            continue
        valid_grant = grant
        break

    if not valid_grant:
        if expired_grant:
            AuditLog.objects.create(
                action='PATIENT_ACCESS_EXPIRED',
                patient=patient,
                doctor=doctor,
                hospital=doctor.hospital,
                resource=resource_name,
                metadata={'grant_id': str(expired_grant.id), 'action': action}
            )
            return False, None, "Consent grant has expired."
        else:
            AuditLog.objects.create(
                action='PATIENT_RECORD_ACCESS_DENIED',
                patient=patient,
                doctor=doctor,
                hospital=doctor.hospital,
                resource=resource_name,
                metadata={'reason': 'No active consent grant found', 'action': action}
            )
            return False, None, "No active patient consent grant found."

    # Scope verification
    scopes = parse_scopes(valid_grant.scope)
    allowed = False
    if 'full' in scopes:
        allowed = True
    elif resource_name in scopes:
        allowed = True
    elif resource_name == 'observations' and ('labs' in scopes or 'lab_reports' in scopes):
        allowed = True
    elif resource_name == 'prescriptions' and 'medications' in scopes:
        allowed = True
    elif resource_name in ['insights', 'timeline', 'chat', 'doctor_diagnostic_assistant'] and 'clinical_review' in scopes:
        allowed = True

    if not allowed:
        AuditLog.objects.create(
            action='PATIENT_RECORD_ACCESS_DENIED',
            patient=patient,
            doctor=doctor,
            hospital=doctor.hospital,
            resource=resource_name,
            metadata={'reason': 'Requested resource is outside authorized scope', 'scope': scopes, 'action': action}
        )
        return False, valid_grant, f"Resource '{resource_name}' is outside authorized consent scope: {scopes}."

    # Audit log successful authorized record access
    AuditLog.objects.create(
        action='PATIENT_RECORD_VIEWED' if action == 'read' else 'PATIENT_RECORD_MODIFIED',
        patient=patient,
        doctor=doctor,
        hospital=doctor.hospital,
        resource=resource_name,
        purpose=valid_grant.purpose or 'Clinical Care',
        metadata={'grant_id': str(valid_grant.id), 'action': action}
    )

    return True, valid_grant, "Authorized"
