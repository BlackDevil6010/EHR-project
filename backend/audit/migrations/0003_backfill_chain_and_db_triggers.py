from django.db import migrations
from audit.models import compute_audit_hash, sign_audit_hash


def backfill_audit_chain(apps, schema_editor):
    AuditLog = apps.get_model("audit", "AuditLog")
    prev = "0" * 64
    for row in AuditLog.objects.order_by("timestamp", "id"):
        ts_iso = row.timestamp.isoformat() if row.timestamp else ""
        rec_hash = compute_audit_hash(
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
        sig = sign_audit_hash(rec_hash)
        AuditLog.objects.filter(pk=row.pk).update(
            previous_hash=prev,
            record_hash=rec_hash,
            signature=sig,
        )
        prev = rec_hash


def install_append_only_triggers(apps, schema_editor):
    vendor = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cursor:
        if vendor == "sqlite":
            cursor.execute(
                """
                CREATE TRIGGER IF NOT EXISTS audit_prevent_update
                BEFORE UPDATE ON audit_auditlog
                BEGIN
                    SELECT RAISE(ABORT, 'AuditLog rows are append-only and cannot be updated.');
                END;
                """
            )
            cursor.execute(
                """
                CREATE TRIGGER IF NOT EXISTS audit_prevent_delete
                BEFORE DELETE ON audit_auditlog
                BEGIN
                    SELECT RAISE(ABORT, 'AuditLog rows are append-only and cannot be deleted.');
                END;
                """
            )
        elif vendor == "postgresql":
            cursor.execute(
                """
                CREATE OR REPLACE FUNCTION prevent_audit_mutation()
                RETURNS trigger AS $$
                BEGIN
                    RAISE EXCEPTION 'AuditLog rows are append-only and cannot be modified or deleted.';
                END;
                $$ LANGUAGE plpgsql;
                """
            )
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_update ON audit_auditlog;")
            cursor.execute(
                """
                CREATE TRIGGER audit_prevent_update
                BEFORE UPDATE ON audit_auditlog
                FOR EACH ROW EXECUTE FUNCTION prevent_audit_mutation();
                """
            )
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_delete ON audit_auditlog;")
            cursor.execute(
                """
                CREATE TRIGGER audit_prevent_delete
                BEFORE DELETE ON audit_auditlog
                FOR EACH ROW EXECUTE FUNCTION prevent_audit_mutation();
                """
            )


def remove_append_only_triggers(apps, schema_editor):
    vendor = schema_editor.connection.vendor
    with schema_editor.connection.cursor() as cursor:
        if vendor == "sqlite":
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_update;")
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_delete;")
        elif vendor == "postgresql":
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_update ON audit_auditlog;")
            cursor.execute("DROP TRIGGER IF EXISTS audit_prevent_delete ON audit_auditlog;")
            cursor.execute("DROP FUNCTION IF EXISTS prevent_audit_mutation();")


class Migration(migrations.Migration):

    dependencies = [
        ("audit", "0002_auditlog_previous_hash_auditlog_record_hash_and_more"),
    ]

    operations = [
        migrations.RunPython(backfill_audit_chain, migrations.RunPython.noop),
        migrations.RunPython(install_append_only_triggers, remove_append_only_triggers),
    ]
