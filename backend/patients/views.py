from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from io import BytesIO
import qrcode
from django.http import HttpResponse

from .models import Patient, PatientHealthID
from .serializers import PatientSerializer
from users.permissions import IsDoctorOrPatient, IsDoctor, IsPatient
from audit.models import AuditLog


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
            "gender": patient.gender,
            "dob": str(patient.dob)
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
