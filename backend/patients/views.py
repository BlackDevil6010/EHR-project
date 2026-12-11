from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from io import BytesIO
import qrcode
from django.http import HttpResponse

from .models import Patient, PatientHealthID
from .serializers import PatientSerializer, PatientMinimalSerializer
from users.permissions import IsDoctorOrPatient, IsDoctor, IsPatient
from audit.models import AuditLog
from consent.services import validate_doctor_consent


class PatientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsDoctorOrPatient]

    def get_queryset(self):
        user = self.request.user
        if not user or not user.is_authenticated:
            return self.queryset.none()

        if user.role == 'patient':
            if hasattr(user, 'patient'):
                return self.queryset.filter(user=user)
            return self.queryset.none()

        if user.role == 'doctor':
            if hasattr(user, 'doctor'):
                return self.queryset.all()
            return self.queryset.none()

        if user.is_staff or user.is_superuser:
            return self.queryset.all()

        return self.queryset.none()

    def _has_full_consent(self, user, patient, log_audit=False):
        if user.role == 'patient' and hasattr(user, 'patient') and user.patient == patient:
            return True
        if user.is_staff or user.is_superuser:
            return True
        if user.role == 'doctor' and hasattr(user, 'doctor'):
            is_auth, grant, _ = validate_doctor_consent(
                user.doctor, patient, resource_name='full', action='read', log_audit=log_audit
            )
            return bool(is_auth and grant and 'emergency_summary' not in (grant.scope or []))
        return False

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        data = []
        for patient in queryset:
            if self._has_full_consent(request.user, patient):
                data.append(PatientSerializer(patient, context={'request': request}).data)
            else:
                data.append(PatientMinimalSerializer(patient, context={'request': request}).data)
        return Response(data)

    def retrieve(self, request, *args, **kwargs):
        patient = self.get_object()
        if self._has_full_consent(request.user, patient):
            serializer = PatientSerializer(patient, context={'request': request})
        else:
            serializer = PatientMinimalSerializer(patient, context={'request': request})
        return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsDoctor])
def resolve_health_id(request):
    if not hasattr(request.user, 'doctor'):
        raise PermissionDenied("Only verified doctors can scan Patient Health IDs.")

    health_id_str = request.data.get('health_id', '').strip()
    if not health_id_str:
        return Response({"error": "health_id is required"}, status=400)

    try:
        health_id_obj = PatientHealthID.objects.get(health_id_str=health_id_str)
        patient = health_id_obj.patient

        AuditLog.objects.create(
            action='HEALTH_ID_SCANNED',
            patient=patient,
            doctor=request.user.doctor,
            hospital=request.user.doctor.hospital,
            metadata={"health_id_str": health_id_str}
        )

        return Response({
            "patient_id": str(patient.id),
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "gender": patient.gender
        })
    except PatientHealthID.DoesNotExist:
        return Response({"error": "Invalid Health ID"}, status=404)


@api_view(['GET'])
@permission_classes([IsPatient])
def get_health_id_qr(request):
    if not hasattr(request.user, 'patient'):
        raise PermissionDenied("Only registered patients have Health ID QR codes.")

    patient = request.user.patient
    health_id_obj, _ = PatientHealthID.objects.get_or_create(patient=patient)

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(health_id_obj.health_id_str)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")

    return HttpResponse(buffer.getvalue(), content_type="image/png")
