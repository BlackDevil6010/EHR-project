from rest_framework import viewsets, serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from .models import AuditLog
from .services import verify_audit_chain, anchor_root_hash, get_latest_anchor


class AuditLogSerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    hospital_name = serializers.CharField(source='hospital.name', read_only=True)
    patient_name = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = '__all__'

    def get_patient_name(self, obj):
        if obj.patient:
            return f"{obj.patient.first_name} {obj.patient.last_name}"
        return "System"


class AuditViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all().order_by('-timestamp')
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not user or not user.is_authenticated:
            return AuditLog.objects.none()

        qs = super().get_queryset()

        if user.role == 'patient':
            if hasattr(user, 'patient'):
                return qs.filter(patient=user.patient)
            return AuditLog.objects.none()

        elif user.role == 'doctor':
            if hasattr(user, 'doctor'):
                return qs.filter(doctor=user.doctor)
            return AuditLog.objects.none()

        elif user.is_staff or user.is_superuser:
            patient_id = self.request.query_params.get('patient_id')
            if patient_id:
                qs = qs.filter(patient_id=patient_id)
            return qs

        return AuditLog.objects.none()


class AuditVerifyView(APIView):
    """Verify cryptographic hash-chain and HMAC signatures of AuditLog."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(verify_audit_chain())


class AuditAnchorView(APIView):
    """Anchor or inspect the latest external root-hash receipt (zero PHI)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(get_latest_anchor())

    def post(self, request):
        if not (request.user.is_staff or request.user.role == 'doctor'):
            raise PermissionDenied("Only verified doctors or administrators can anchor audit hashes.")
        return Response(anchor_root_hash(), status=201)
