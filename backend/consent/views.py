from rest_framework import viewsets, serializers, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta

from .models import AccessGrant
from users.models import Doctor, Notification
from patients.models import Patient
from users.permissions import IsDoctorOrPatient, IsPatient, IsDoctor
from audit.models import AuditLog

class AccessGrantSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    hospital_name = serializers.CharField(source='doctor.hospital.name', read_only=True)
    patient_name = serializers.SerializerMethodField()
    patient_source_id = serializers.CharField(source='patient.source_id', read_only=True)
    
    class Meta:
        model = AccessGrant
        fields = '__all__'

    def get_patient_name(self, obj):
        if obj.patient:
            return f"{obj.patient.first_name} {obj.patient.last_name}"
        return "Unknown Patient"


class ConsentViewSet(viewsets.ModelViewSet):
    queryset = AccessGrant.objects.all().order_by('-request_date')
    serializer_class = AccessGrantSerializer
    permission_classes = [IsDoctorOrPatient]

    def get_queryset(self):
        user = self.request.user
        if not user or not user.is_authenticated:
            return AccessGrant.objects.none()

        qs = super().get_queryset()

        # Strict identity scoping: never trust query params over server-side identity
        if user.role == 'patient':
            if hasattr(user, 'patient'):
                qs = qs.filter(patient=user.patient)
            else:
                return AccessGrant.objects.none()
        elif user.role == 'doctor':
            if hasattr(user, 'doctor'):
                qs = qs.filter(doctor=user.doctor)
            else:
                return AccessGrant.objects.none()
        elif not (user.is_staff or user.is_superuser):
            return AccessGrant.objects.none()
            
        return qs

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        if request.user.role != 'patient' or not hasattr(request.user, 'patient'):
            raise PermissionDenied("Only patients can approve consent requests.")

        grant = self.get_object()

        # Enforce patient ownership: only the consenting patient can approve
        if grant.patient.user != request.user:
            raise PermissionDenied("You can only approve consent requests for your own records.")

        grant.status = 'approved'
        grant.approval_date = timezone.now()
        grant.expiry_date = timezone.now() + timedelta(days=30)
        
        # Validate scope
        requested_scope = request.data.get('scope', grant.scope)
        if isinstance(requested_scope, str):
            requested_scope = [requested_scope]
        grant.scope = requested_scope or ['full']
        grant.save()

        AuditLog.objects.create(
            action='PATIENT_ACCESS_APPROVED',
            patient=grant.patient,
            doctor=grant.doctor,
            hospital=grant.doctor.hospital,
            purpose=grant.purpose,
            metadata={'grant_id': str(grant.id), 'scope': grant.scope}
        )

        if grant.doctor.user:
            Notification.objects.create(
                recipient=grant.doctor.user,
                type='CONSENT_GRANTED',
                message=f"Patient {grant.patient.first_name} {grant.patient.last_name} approved your access request."
            )

        return Response({'status': 'approved', 'grant_id': str(grant.id), 'scope': grant.scope})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        if request.user.role != 'patient' or not hasattr(request.user, 'patient'):
            raise PermissionDenied("Only patients can reject consent requests.")

        grant = self.get_object()

        # Enforce patient ownership
        if grant.patient.user != request.user:
            raise PermissionDenied("You can only reject consent requests for your own records.")

        grant.status = 'rejected'
        grant.save()

        AuditLog.objects.create(
            action='PATIENT_ACCESS_REJECTED',
            patient=grant.patient,
            doctor=grant.doctor,
            hospital=grant.doctor.hospital,
            purpose=grant.purpose,
            metadata={'grant_id': str(grant.id)}
        )

        if grant.doctor.user:
            Notification.objects.create(
                recipient=grant.doctor.user,
                type='CONSENT_REJECTED',
                message=f"Patient {grant.patient.first_name} {grant.patient.last_name} denied your access request."
            )

        return Response({'status': 'rejected', 'grant_id': str(grant.id)})

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        if request.user.role != 'patient' or not hasattr(request.user, 'patient'):
            raise PermissionDenied("Only patients can revoke access.")

        grant = self.get_object()

        # Enforce patient ownership
        if grant.patient.user != request.user:
            raise PermissionDenied("You can only revoke consent for your own records.")

        grant.status = 'revoked'
        grant.save()

        AuditLog.objects.create(
            action='PATIENT_ACCESS_REVOKED',
            patient=grant.patient,
            doctor=grant.doctor,
            hospital=grant.doctor.hospital,
            purpose=grant.purpose,
            metadata={'grant_id': str(grant.id)}
        )

        if grant.doctor.user:
            Notification.objects.create(
                recipient=grant.doctor.user,
                type='CONSENT_REVOKED',
                message=f"Patient {grant.patient.first_name} {grant.patient.last_name} revoked your access."
            )

        return Response({'status': 'revoked', 'grant_id': str(grant.id)})

    @action(detail=False, methods=['post'])
    def request_access(self, request):
        if request.user.role != 'doctor' or not hasattr(request.user, 'doctor'):
            raise PermissionDenied("Only authenticated doctors can request record access.")

        doctor = request.user.doctor
        patient_id = request.data.get('patient_id')
        if not patient_id:
            raise ValidationError({'patient_id': 'Target patient ID is required.'})

        patient = get_object_or_404(Patient, id=patient_id)
        purpose = request.data.get('purpose', 'Clinical consultation').strip() or 'Clinical consultation'
        scope = request.data.get('scope', ['full'])
        if isinstance(scope, str):
            scope = [scope]
        is_break_glass = bool(request.data.get('is_break_glass', False))

        if is_break_glass:
            justification = request.data.get('justification', '').strip()
            if not justification:
                return Response({'error': 'Break-glass emergency access requires a valid clinical justification.'}, status=status.HTTP_400_BAD_REQUEST)

            grant = AccessGrant.objects.create(
                patient=patient,
                doctor=doctor,
                status='approved',
                scope=scope,
                purpose=purpose,
                is_break_glass=True,
                justification=justification,
                approval_date=timezone.now(),
                expiry_date=timezone.now() + timedelta(hours=24)
            )
            AuditLog.objects.create(
                action='BREAK_GLASS_ACCESS',
                patient=patient,
                doctor=doctor,
                hospital=doctor.hospital,
                purpose=purpose,
                metadata={'justification': justification, 'grant_id': str(grant.id)}
            )
            if patient.user:
                Notification.objects.create(
                    recipient=patient.user,
                    type='BREAK_GLASS_ACCESS',
                    message=f"EMERGENCY: Doctor {doctor.name} accessed your records using Break-Glass procedure. Reason: {justification}"
                )

            return Response(AccessGrantSerializer(grant).data, status=status.HTTP_201_CREATED)

        # Standard consent request
        grant = AccessGrant.objects.filter(patient=patient, doctor=doctor).order_by('-request_date').first()
        if grant and grant.status == 'pending':
            grant.scope = scope
            grant.purpose = purpose
            grant.save()
        else:
            grant = AccessGrant.objects.create(
                patient=patient,
                doctor=doctor,
                status='pending',
                scope=scope,
                purpose=purpose
            )

        AuditLog.objects.create(
            action='PATIENT_ACCESS_REQUESTED',
            patient=patient,
            doctor=doctor,
            hospital=doctor.hospital,
            purpose=purpose,
            metadata={'grant_id': str(grant.id)}
        )

        if patient.user:
            Notification.objects.create(
                recipient=patient.user,
                type='CONSENT_REQUESTED',
                message=f"Doctor {doctor.name} requested access to your medical records for: {purpose}."
            )

        return Response(AccessGrantSerializer(grant).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='emergency-access')
    def emergency_access(self, request):
        """
        30-minute time-bound Emergency QR Access for verified doctors.
        Requires health_id (or patient_id) and justification; returns only life-saving summary.
        """
        if request.user.role != 'doctor' or not hasattr(request.user, 'doctor'):
            raise PermissionDenied("Only verified doctors can initiate Emergency QR Access.")

        doctor = request.user.doctor
        health_id = (request.data.get('health_id') or '').strip()
        patient_id = request.data.get('patient_id')
        justification = (request.data.get('justification') or '').strip()

        if not justification:
            raise ValidationError({"justification": "Emergency reason / justification is required."})

        patient = None
        if health_id:
            patient = Patient.objects.filter(health_id__health_id_str__iexact=health_id).first()
        if not patient and patient_id:
            patient = Patient.objects.filter(id=patient_id).first()
        if not patient:
            return Response({"error": "Patient not found for the provided Health ID."}, status=status.HTTP_404_NOT_FOUND)

        now = timezone.now()
        expiry = now + timedelta(minutes=30)
        grant = AccessGrant.objects.create(
            patient=patient,
            doctor=doctor,
            hospital=doctor.hospital,
            status='approved',
            is_break_glass=True,
            scope=['emergency_summary'],
            purpose=f"EMERGENCY QR: {justification}",
            justification=justification,
            approval_date=now,
            expiry_date=expiry,
        )

        AuditLog.objects.create(
            action='EMERGENCY_QR_ACCESS',
            resource='Emergency Summary',
            patient=patient,
            doctor=doctor,
            hospital=doctor.hospital,
            purpose=justification,
            metadata={'grant_id': str(grant.id), 'expires_at': expiry.isoformat()}
        )

        if patient.user:
            Notification.objects.create(
                recipient=patient.user,
                type='EMERGENCY_ACCESS',
                message=f"EMERGENCY QR ACCESS: Dr. {doctor.name} accessed your life-saving summary for 30 minutes. Reason: {justification}"
            )

        summary = {
            "grant_id": str(grant.id),
            "expires_at": expiry.isoformat(),
            "duration_minutes": 30,
            "patient": {
                "id": str(patient.id),
                "name": f"{patient.first_name} {patient.last_name}".strip(),
                "gender": patient.gender,
                "dob": patient.dob.isoformat() if patient.dob else None,
                "blood_group": patient.blood_group,
                "emergency_contact": patient.emergency_contact,
                "emergency_phone": patient.emergency_phone,
            },
            "allergies": [
                {"allergen": a.allergen, "reaction": a.reaction, "severity": a.severity}
                for a in patient.allergies.all()
            ],
            "active_medications": [
                {"medication_name": m.medication_name, "dosage": m.dosage, "status": m.status}
                for m in patient.prescriptions.all()
            ],
            "major_conditions": [
                {"code": c.code, "description": c.description, "onset_date": c.onset_date.isoformat() if c.onset_date else None}
                for c in patient.conditions.all()
            ],
        }
        return Response(summary, status=status.HTTP_201_CREATED)
