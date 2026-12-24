from datetime import date, timedelta
from unittest.mock import patch
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from audit.models import AuditLog
from config.encryption import encrypt_value, decrypt_value
from consent.models import AccessGrant
from patients.models import Patient, PatientHealthID
from records.models import Condition, Encounter, Observation, AllergyRecord, Prescription, Referral
from users.models import Doctor, Hospital, User


class Phase1SecurityAndConsentTests(TestCase):
    def setUp(self):
        self.hospital_a = Hospital.objects.create(name='Synthetic General Hospital A')
        self.hospital_b = Hospital.objects.create(name='Synthetic General Hospital B')

        self.doc_user = User.objects.create_user(username='doc_synth', password='Password123!', role='doctor')
        self.doctor = Doctor.objects.create(user=self.doc_user, name='Dr. Synth', source_id='DOC-SYNTH-1', hospital=self.hospital_a)

        self.spec_user = User.objects.create_user(username='spec_synth', password='Password123!', role='doctor')
        self.specialist = Doctor.objects.create(user=self.spec_user, name='Dr. Spec', source_id='DOC-SPEC-1', hospital=self.hospital_b)

        self.unverified_doc_user = User.objects.create_user(username='unverified_doc', password='Password123!', role='doctor')

        self.pat_user = User.objects.create_user(username='pat_synth', password='Password123!', role='patient')
        self.patient = Patient.objects.create(
            user=self.pat_user,
            first_name='Alice',
            last_name='Synthetic',
            gender='female',
            dob=date(1990, 5, 14),
            blood_group='O+',
            address='42 Synthetic Way',
            emergency_contact='Bob Synthetic',
            emergency_phone='+1-555-0199',
            primary_hospital=self.hospital_a,
        )
        self.health_id = PatientHealthID.objects.create(patient=self.patient, health_id_str='SYNTH1234567890A')

        self.pat2_user = User.objects.create_user(username='pat2_synth', password='Password123!', role='patient')
        self.patient2 = Patient.objects.create(
            user=self.pat2_user,
            first_name='Charlie',
            last_name='Synthetic',
            gender='male',
            dob=date(1985, 8, 20),
            blood_group='A+',
            address='99 Test Blvd',
            primary_hospital=self.hospital_a,
        )

        self.encounter = Encounter.objects.create(patient=self.patient, provider=self.doctor, hospital=self.hospital_a, encounter_type='Ambulatory')
        self.condition = Condition.objects.create(patient=self.patient, encounter=self.encounter, code='E11', description='Type 2 Diabetes')
        self.observation = Observation.objects.create(patient=self.patient, encounter=self.encounter, test_name='HbA1c', value='7.2', units='%')
        self.allergy = AllergyRecord.objects.create(patient=self.patient, allergen='Penicillin', severity='high', status='active')
        self.prescription = Prescription.objects.create(patient=self.patient, encounter=self.encounter, medication_name='Metformin', dosage='500mg')

        self.doc_client = APIClient()
        self.doc_client.force_authenticate(user=self.doc_user)
        self.pat_client = APIClient()
        self.pat_client.force_authenticate(user=self.pat_user)
        self.pat2_client = APIClient()
        self.pat2_client.force_authenticate(user=self.pat2_user)
        self.spec_client = APIClient()
        self.spec_client.force_authenticate(user=self.spec_user)

    def test_01_unauthenticated_and_cross_patient_denied(self):
        anon = APIClient()
        self.assertEqual(anon.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 401)
        # Patient 2 cannot read Patient 1 records
        self.assertEqual(self.pat2_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)
        # Unverified doctor (no Doctor profile) denied
        unv = APIClient()
        unv.force_authenticate(user=self.unverified_doc_user)
        self.assertEqual(unv.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)

    def test_02_minimal_patient_data_before_consent(self):
        resp = self.doc_client.get(f'/api/patients/{self.patient.id}/')
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn('address', resp.data)
        self.assertNotIn('dob', resp.data)
        self.assertNotIn('blood_group', resp.data)
        self.assertNotIn('emergency_contact', resp.data)
        self.assertNotIn('allergies_list', resp.data)
        self.assertEqual(resp.data['access_state'], 'NO_ACCESS')

    def test_03_consent_lifecycle_and_revocation_cannot_be_bypassed(self):
        # Request access with invalid scope rejected
        bad_scope = self.doc_client.post('/api/consents/request/', {
            'patient_id': str(self.patient.id),
            'scope': ['arbitrary_admin_scope'],
        }, format='json')
        self.assertEqual(bad_scope.status_code, 400)

        # Valid request -> 201 pending
        req_resp = self.doc_client.post('/api/consents/request/', {
            'patient_id': str(self.patient.id),
            'purpose': 'Consultation',
            'scope': ['encounters', 'conditions'],
        }, format='json')
        self.assertEqual(req_resp.status_code, 201)
        grant_id = req_resp.data['id']

        # Other patient cannot approve
        self.assertEqual(self.pat2_client.post(f'/api/consents/{grant_id}/approve/').status_code, 404)

        # Owning patient approves
        app_resp = self.pat_client.post(f'/api/consents/{grant_id}/approve/')
        self.assertEqual(app_resp.status_code, 200)

        # Doctor can access encounters, but NOT outside scope (observations)
        self.assertEqual(self.doc_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 200)
        self.assertEqual(self.doc_client.get(f'/api/patients/{self.patient.id}/observations/').status_code, 403)

        # Create an older approved grant in DB to verify revocation blocks ALL older grants
        AccessGrant.objects.create(
            patient=self.patient, doctor=self.doctor, status='approved',
            scope=['full'], expiry_date=timezone.now() + timedelta(days=5)
        )
        rev_resp = self.pat_client.post(f'/api/consents/{grant_id}/revoke/')
        self.assertEqual(rev_resp.status_code, 200)
        self.assertEqual(self.doc_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action='PATIENT_ACCESS_REVOKED').exists())

    def test_04_expired_grant_rejected(self):
        AccessGrant.objects.create(
            patient=self.patient, doctor=self.doctor, status='approved',
            scope=['full'], expiry_date=timezone.now() - timedelta(minutes=1)
        )
        self.assertEqual(self.doc_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action='PATIENT_ACCESS_EXPIRED').exists())

    def test_05_emergency_qr_access_30_min_and_restricted(self):
        # Missing justification -> 400
        bad = self.doc_client.post('/api/consents/emergency-access/', {'health_id': 'SYNTH1234567890A'}, format='json')
        self.assertEqual(bad.status_code, 400)

        ok = self.doc_client.post('/api/consents/emergency-access/', {
            'health_id': 'SYNTH1234567890A',
            'justification': 'Unconscious ER patient'
        }, format='json')
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(ok.data['duration_minutes'], 30)
        self.assertEqual(ok.data['patient']['blood_group'], 'O+')
        self.assertEqual(len(ok.data['allergies']), 1)

        # Emergency grant must NOT allow unrestricted full EHR endpoints
        self.assertEqual(self.doc_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)
        self.assertTrue(AuditLog.objects.filter(action='EMERGENCY_QR_ACCESS').exists())

    def test_06_referral_does_not_auto_grant_access(self):
        AccessGrant.objects.create(
            patient=self.patient, doctor=self.doctor, status='approved',
            scope=['full'], expiry_date=timezone.now() + timedelta(days=5)
        )
        ref_resp = self.doc_client.post('/api/referrals/', {
            'patient_id': str(self.patient.id),
            'specialist_id': 'DOC-SPEC-1',
            'specialty': 'Endocrinology',
            'reason': 'Glycemic review'
        }, format='json')
        self.assertEqual(ref_resp.status_code, 201)
        self.assertEqual(Referral.objects.filter(patient=self.patient, specialist=self.specialist).count(), 1)
        # Specialist must NOT have access before patient approves
        self.assertEqual(self.spec_client.get(f'/api/patients/{self.patient.id}/encounters/').status_code, 403)

    def test_07_fhir_bundle_export_import_security_and_out_of_order(self):
        AccessGrant.objects.create(
            patient=self.patient, doctor=self.doctor, status='approved',
            scope=['full'], expiry_date=timezone.now() + timedelta(days=5)
        )
        exp = self.doc_client.get(f'/api/fhir/Patient/{self.patient.id}/$everything/')
        self.assertEqual(exp.status_code, 200)
        self.assertEqual(exp.data['resourceType'], 'Bundle')
        self.assertGreaterEqual(exp.data['total'], 6)

        # Ordinary patient cannot import arbitrary FHIR bundles
        self.assertEqual(self.pat_client.post('/api/fhir/Bundle/', exp.data, format='json').status_code, 403)

        # Invalid bundle rejected atomically
        bad = self.spec_client.post('/api/fhir/Bundle/', {
            'resourceType': 'Bundle',
            'entry': [{'resource': {'resourceType': 'UnsupportedResource', 'id': 'x'}}]
        }, format='json')
        self.assertEqual(bad.status_code, 400)

        # Out-of-order bundle (Condition before Encounter) with new external patient
        ooo_bundle = {
            'resourceType': 'Bundle',
            'type': 'collection',
            'entry': [
                {'resource': {'resourceType': 'Patient', 'id': 'ext-pat-99', 'name': [{'family': 'External', 'given': ['Test']}], 'birthDate': '1992-01-01'}},
                {'resource': {'resourceType': 'Condition', 'id': 'ext-cond-1', 'code': {'text': 'Asthma'}, 'encounter': {'reference': 'Encounter/ext-enc-1'}}},
                {'resource': {'resourceType': 'Encounter', 'id': 'ext-enc-1', 'type': [{'text': 'ER'}]}},
            ]
        }
        imp = self.spec_client.post('/api/fhir/Bundle/', ooo_bundle, format='json')
        self.assertEqual(imp.status_code, 201)
        self.assertEqual(imp.data['imported_counts']['Encounter'], 1)
        self.assertEqual(imp.data['imported_counts']['Condition'], 1)
        cond = Condition.objects.get(source_id='fhir:Condition:ext-cond-1')
        self.assertIsNotNone(cond.encounter)

        # Duplicate name + DOB without verified identifier rejected
        dup_bundle = {
            'resourceType': 'Bundle',
            'type': 'collection',
            'entry': [
                {'resource': {'resourceType': 'Patient', 'id': 'no-match-id', 'name': [{'family': 'External', 'given': ['Test']}], 'birthDate': '1992-01-01'}},
            ]
        }
        dup_resp = self.spec_client.post('/api/fhir/Bundle/', dup_bundle, format='json')
        self.assertEqual(dup_resp.status_code, 400)

    def test_08_ai_unavailable_returns_503_no_fabricated_fallback(self):
        with patch('records.views.requests.post', side_effect=ConnectionError("AI down")):
            resp_ins = self.pat_client.get(f'/api/patients/{self.patient.id}/insights/')
            self.assertEqual(resp_ins.status_code, 503)
            self.assertTrue(resp_ins.data.get('service_unavailable'))

            resp_rev = self.pat_client.get(f'/api/patients/{self.patient.id}/ai-review-predict/')
            self.assertEqual(resp_rev.status_code, 503)
            self.assertTrue(resp_rev.data.get('service_unavailable'))

    def test_09_aes256_encryption_and_audit_immutability(self):
        ct = encrypt_value('Sensitive Address 42')
        self.assertTrue(ct.startswith('enc::v1::'))
        self.assertEqual(decrypt_value(ct), 'Sensitive Address 42')

        # AuditLog cannot be updated or deleted
        log = AuditLog.objects.create(action='TEST_AUDIT', patient=self.patient)
        with self.assertRaises(ValueError):
            log.action = 'TAMPERED'
            log.save()
        with self.assertRaises(ValueError):
            log.delete()

    def test_10_blockchain_grade_audit_chain_triggers_and_anchoring(self):
        from django.db import connection, DatabaseError

        log1 = AuditLog.objects.create(action='CHAIN_TEST_1', patient=self.patient)
        log2 = AuditLog.objects.create(action='CHAIN_TEST_2', patient=self.patient)
        self.assertEqual(log2.previous_hash, log1.record_hash)
        self.assertTrue(len(log2.signature) == 64)

        # Verify endpoint confirms intact chain
        verify_resp = self.doc_client.get('/api/audit/verify/')
        self.assertEqual(verify_resp.status_code, 200)
        self.assertTrue(verify_resp.data['valid'])
        self.assertGreaterEqual(verify_resp.data['total_checked'], 2)

        # DB-level triggers block raw SQL UPDATE and DELETE
        with connection.cursor() as cursor:
            with self.assertRaises(DatabaseError):
                cursor.execute("UPDATE audit_auditlog SET action = 'HACKED' WHERE id = %s", [str(log1.id).replace('-', '')])
            with self.assertRaises(DatabaseError):
                cursor.execute("DELETE FROM audit_auditlog WHERE id = %s", [str(log1.id).replace('-', '')])

        # External root-hash anchoring (zero PHI)
        anchor_post = self.doc_client.post('/api/audit/anchor/')
        self.assertEqual(anchor_post.status_code, 201)
        self.assertEqual(anchor_post.data['root_hash'], log2.record_hash)

        anchor_get = self.doc_client.get('/api/audit/anchor/')
        self.assertEqual(anchor_get.status_code, 200)
        self.assertTrue(anchor_get.data['anchored'])

        # Exported FHIR R4 Bundle includes HMAC-SHA256 signature
        AccessGrant.objects.create(
            patient=self.patient, doctor=self.doctor, status='approved',
            scope=['full'], expiry_date=timezone.now() + timedelta(days=5)
        )
        fhir_resp = self.doc_client.get(f'/api/fhir/Patient/{self.patient.id}/$everything/')
        self.assertEqual(fhir_resp.status_code, 200)
        self.assertEqual(fhir_resp.data['signature']['sigFormat'], 'application/hmac-sha256')
