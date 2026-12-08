"""
Reproducible procedure for resetting overly broad synthetic demo consent grants.
Safely cleans up synthetic orphaned provider grants without deleting legitimate user-created grants.
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from consent.models import AccessGrant
from users.models import Doctor

def reset_demo_consent():
    total_before = AccessGrant.objects.count()
    print(f"Total AccessGrant records before cleanup: {total_before}")

    # Identify synthetic grants assigned to doctors who have no linked user account
    orphaned_grants = AccessGrant.objects.filter(
        doctor__user__isnull=True,
        purpose__startswith='Active Clinical Care & Diagnostic Management'
    )
    orphaned_count = orphaned_grants.count()
    print(f"Found {orphaned_count} synthetic grants linked to unauthenticated provider records.")

    # Delete only the synthetic unlinked provider grants
    deleted_count, _ = orphaned_grants.delete()
    print(f"Successfully removed {deleted_count} overly broad synthetic grants.")

    total_after = AccessGrant.objects.count()
    print(f"Total AccessGrant records after cleanup: {total_after}")
    print("Legitimate active grants and real doctor accounts preserved:")
    for doc in Doctor.objects.filter(user__isnull=False):
        c = AccessGrant.objects.filter(doctor=doc).count()
        print(f"  - Doctor {doc.name} ({doc.user.username}): {c} grants")

if __name__ == '__main__':
    reset_demo_consent()
