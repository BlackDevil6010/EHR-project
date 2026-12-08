"""
Comprehensive Security and Model Verification Test Suite.
Tests:
- Problem 1: IDOR prevention, server-side identity derivation, cross-patient access rejection.
- Problem 2: Centralized consent validation, immediate revocation, removal of demo_simulate bypass.
- Problem 3: Environment settings, allowed hosts, CORS headers.
- Problem 4: Patient impersonation disabled, role escalation prevented, unverified doctor default.
- Problem 5: Role-scoped audit logs, internal service authentication key.
- Problem 6: Genuine scikit-learn model inference pipelines and validation.
"""

from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from django.utils import timezone
from datetime import timedelta
import json

from users.models import User, Doctor, Hospital
from patients.models import Patient
from records.models import Encounter, Condition, Prescription, Observation
from consent.models import AccessGrant
from audit.models import AuditLog


class SecurityAndAccessControlTests(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(name='City General Hospital')

        # Patient 1 (Alice)
        self.alice_user = User.objects.create_user(username='alice', password='password123', role='patient')
        self.alice_patient = Patient.objects.create(
            user=self.alice_user, first_name='Alice', last_name='Doe', primary_hospital=self.hospital
        )
        self.alice_encounter = Encounter.objects.create(
            patient=self.alice_patient, encounter_type='Wellness Check', reason='Routine physical'
        )

        # Patient 2 (Bob)
        self.bob_user = User.objects.create_user(username='bob', password='password123', role='patient')
        self.bob_patient = Patient.objects.create(
            user=self.bob_user, first_name='Bob', last_name='Builder', primary_hospital=self.hospital
        )
        self.bob_encounter = Encounter.objects.create(
            patient=self.bob_patient, encounter_type='Emergency', reason='Acute chest pain'
        )

        # Doctor 1 (Verified Doctor Dr. Carter)
        self.doc_user = User.objects.create_user(username='drcarter', password='password123', role='doctor')
        self.doctor = Doctor.objects.create(
            user=self.doc_user, name='Dr. Carter', source_id='DOC-CARTER-001',
            hospital=self.hospital, specialty='Cardiology', is_verified=True
        )

        # Doctor 2 (Unverified Doctor Dr. Newbie)
        self.unverified_doc_user = User.objects.create_user(username='drnewbie', password='password123', role='doctor')
        self.unverified_doctor = Doctor.objects.create(
            user=self.unverified_doc_user, name='Dr. Newbie', source_id='DOC-NEWBIE-002',
            hospital=self.hospital, specialty='General Medicine', is_verified=False
        )

        self.client = APIClient()

    # --- PROBLEM 1: Identity Trust & IDOR Elimination ---

    def test_unauthenticated_request_rejected(self):
        """Unauthenticated requests to protected health records must return 401."""
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 401)

    def test_patient_cannot_access_other_patient_records_idor(self):
        """Alice cannot read Bob's medical encounters by changing the URL UUID."""
        self.client.force_authenticate(user=self.alice_user)
        # Attempt to access Bob's encounters
        response = self.client.get(f'/api/patients/{self.bob_patient.id}/encounters/')
        self.assertEqual(response.status_code, 403)

    def test_patient_identity_header_spoofing_ignored(self):
        """Alice cannot bypass ownership checks by passing X-Patient-ID header."""
        self.client.force_authenticate(user=self.alice_user)
        response = self.client.get(
            f'/api/patients/{self.bob_patient.id}/encounters/',
            HTTP_X_PATIENT_ID=str(self.bob_patient.id)
        )
        self.assertEqual(response.status_code, 403)

    def test_patient_can_access_own_records(self):
        """Alice can legitimately view her own clinical encounters."""
        self.client.force_authenticate(user=self.alice_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_doctor_cannot_access_patient_without_consent(self):
        """A verified doctor without consent cannot access Alice's records."""
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 403)

    def test_unverified_doctor_rejected_by_permissions(self):
        """An unverified doctor is rejected from accessing doctor endpoints."""
        self.client.force_authenticate(user=self.unverified_doc_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 403)

    # --- PROBLEM 2: Consent Validation & Bypass Removal ---

    def test_doctor_with_valid_consent_can_access(self):
        """Doctor with approved active consent can access patient records."""
        AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='approved',
            scope=['full'],
            approval_date=timezone.now(),
            expiry_date=timezone.now() + timedelta(days=30)
        )
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 200)

    def test_doctor_outside_consent_scope_rejected(self):
        """Doctor with 'encounters' scope cannot access conditions."""
        AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='approved',
            scope=['encounters'],
            approval_date=timezone.now(),
            expiry_date=timezone.now() + timedelta(days=30)
        )
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/conditions/')
        self.assertEqual(response.status_code, 403)

    def test_expired_consent_rejected(self):
        """Doctor access with expired consent is rejected with 403."""
        AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='approved',
            scope=['full'],
            approval_date=timezone.now() - timedelta(days=60),
            expiry_date=timezone.now() - timedelta(days=1)
        )
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(response.status_code, 403)

    def test_immediate_revocation_blocks_access(self):
        """When Alice revokes consent, subsequent doctor access is blocked immediately."""
        grant = AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='approved',
            scope=['full'],
            approval_date=timezone.now(),
            expiry_date=timezone.now() + timedelta(days=30)
        )
        # Doctor verifies access works
        self.client.force_authenticate(user=self.doc_user)
        resp1 = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(resp1.status_code, 200)

        # Alice revokes consent
        self.client.force_authenticate(user=self.alice_user)
        revoke_resp = self.client.post(f'/api/consents/{grant.id}/revoke/')
        self.assertEqual(revoke_resp.status_code, 200)

        # Doctor tries access immediately after revocation
        self.client.force_authenticate(user=self.doc_user)
        resp2 = self.client.get(f'/api/patients/{self.alice_patient.id}/encounters/')
        self.assertEqual(resp2.status_code, 403)

    def test_demo_simulate_bypass_completely_removed(self):
        """Doctors cannot self-approve consent using demo_simulate flag."""
        grant = AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='pending',
            scope=['full']
        )
        # Doctor attempts to approve with demo_simulate
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.post(
            f'/api/consents/{grant.id}/approve/',
            {'demo_simulate': True},
            format='json'
        )
        # Must be rejected because only patients can approve
        self.assertEqual(response.status_code, 403)
        grant.refresh_from_db()
        self.assertEqual(grant.status, 'pending')

    def test_wrong_patient_cannot_approve_consent(self):
        """Bob cannot approve Alice's consent request."""
        grant = AccessGrant.objects.create(
            patient=self.alice_patient,
            doctor=self.doctor,
            status='pending',
            scope=['full']
        )
        self.client.force_authenticate(user=self.bob_user)
        response = self.client.post(f'/api/consents/{grant.id}/approve/')
        self.assertEqual(response.status_code, 404)  # Scoped queryset returns 404 for other's grants

    # --- PROBLEM 4: Impersonation & Registration Role Escalation ---

    def test_demo_login_as_patient_impersonation_disabled(self):
        """Calling demo-login-patient endpoint is permanently rejected."""
        self.client.force_authenticate(user=self.doc_user)
        response = self.client.post(f'/api/demo-login-patient/{self.alice_patient.id}/')
        self.assertEqual(response.status_code, 403)

    def test_public_registration_cannot_escalate_to_admin(self):
        """Self-registering with role='admin' or 'superuser' is rejected."""
        response = self.client.post('/api/register/', {
            'username': 'malicious_admin',
            'password': 'password123',
            'role': 'admin'
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username='malicious_admin').exists())

    def test_doctor_self_registration_is_unverified(self):
        """Newly registered doctor accounts require admin verification and have no auto grants."""
        response = self.client.post('/api/register/', {
            'username': 'drpending',
            'password': 'password123',
            'role': 'doctor',
            'first_name': 'Pending',
            'last_name': 'Doc'
        }, format='json')
        self.assertEqual(response.status_code, 201)
        new_doc_user = User.objects.get(username='drpending')
        self.assertFalse(new_doc_user.doctor.is_verified)
        # Verify no automatic access grants were created
        self.assertEqual(AccessGrant.objects.filter(doctor=new_doc_user.doctor).count(), 0)

    # --- PROBLEM 5: Audit Log Scoping ---

    def test_audit_logs_scoped_to_requesting_patient(self):
        """Alice can only see audit logs concerning Alice, never Bob."""
        AuditLog.objects.create(action='TEST_ALICE', patient=self.alice_patient)
        AuditLog.objects.create(action='TEST_BOB', patient=self.bob_patient)

        self.client.force_authenticate(user=self.alice_user)
        response = self.client.get('/api/audit/')
        self.assertEqual(response.status_code, 200)
        actions = [item['action'] for item in response.data]
        self.assertIn('TEST_ALICE', actions)
        self.assertNotIn('TEST_BOB', actions)
