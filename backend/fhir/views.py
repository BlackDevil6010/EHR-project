from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from patients.models import Patient
from users.permissions import IsDoctorOrPatient
from consent.services import validate_doctor_consent
from audit.models import AuditLog
from .services import export_patient_bundle, import_fhir_bundle


class FhirPatientBundleExportView(APIView):
    """Exports a complete FHIR R4 Bundle ($everything) for a patient."""
    permission_classes = [IsDoctorOrPatient]

    def get(self, request, pk):
        patient = get_object_or_404(Patient, id=pk)
        user = request.user
        doctor = None
        hospital = None

        if user.role == "patient":
            if patient.user != user:
                raise PermissionDenied("You may only export your own FHIR Bundle.")
        elif user.role == "doctor" and hasattr(user, "doctor"):
            doctor = user.doctor
            hospital = doctor.hospital
            is_allowed, _, reason = validate_doctor_consent(
                doctor, patient, resource_name="full", action="fhir_bundle_export"
            )
            if not is_allowed:
                raise PermissionDenied(reason)
        else:
            raise PermissionDenied("Unauthorized role for FHIR export.")

        bundle = export_patient_bundle(patient)

        AuditLog.objects.create(
            action="FHIR_BUNDLE_EXPORT",
            resource="FHIR Bundle",
            patient=patient,
            doctor=doctor,
            hospital=hospital,
            purpose="Full FHIR R4 Bundle export",
            metadata={"total_resources": bundle["total"]},
        )
        return Response(bundle, status=status.HTTP_200_OK)


class FhirBundleImportView(APIView):
    """Imports a FHIR R4 Bundle into MediLink (used for cross-hospital exchange)."""
    permission_classes = [IsDoctorOrPatient]

    def post(self, request):
        doctor = getattr(request.user, "doctor", None) if request.user.role == "doctor" else None
        target_hospital = doctor.hospital if doctor else None

        try:
            result = import_fhir_bundle(request.data, target_hospital=target_hospital)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        patient = Patient.objects.filter(id=result["patient_id"]).first()
        AuditLog.objects.create(
            action="FHIR_BUNDLE_IMPORT",
            resource="FHIR Bundle",
            patient=patient,
            doctor=doctor,
            hospital=target_hospital,
            purpose="Cross-hospital FHIR R4 Bundle import",
            metadata={"imported_counts": result["imported_counts"]},
        )
        return Response(result, status=status.HTTP_201_CREATED)
