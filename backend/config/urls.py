"""
URL configuration for MediLink EHR backend project.
Hardened with role permissions, centralized consent authorization, and ML prediction endpoints.
"""
from django.contrib import admin
from django.urls import path, include
from patients.views import PatientViewSet, get_health_id_qr, resolve_health_id
from records.views import (
    EncounterViewSet, ConditionViewSet, AllergyViewSet, PrescriptionViewSet,
    ObservationViewSet, ConfirmObservationView, ProcedureViewSet, PatientInsightsView, PatientTimelineView,
    PatientChatView, DoctorDiagnosisView, OcrExtractionView, ReferralViewSet,
    FhirPatientView, PatientReportUploadAnalysisView, PatientAiReviewPredictView,
    SecureRagQueryView, SecureRagAddRecordView
)
from records.prediction_views import (
    CardiovascularPredictionView, RespiratoryPredictionView,
    CancerPredictionView, DiabetesPredictionView, ModelMetadataView
)
from fhir.views import FhirPatientBundleExportView, FhirBundleImportView
from consent.views import ConsentViewSet
from audit.views import AuditViewSet, AuditVerifyView, AuditAnchorView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from users.views import (
    current_user, logout_view, register_view, NotificationViewSet,
    demo_login_as_patient, SpecialistSearchView
)
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/logout/', logout_view, name='logout'),
    path('api/register/', register_view, name='register'),
    path('api/demo-login-patient/<uuid:patient_id>/', demo_login_as_patient, name='demo_login_patient'),
    path('api/me/', current_user, name='current_user'),
    
    # Patient Records
    path('api/patients/', PatientViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:pk>/', PatientViewSet.as_view({'get': 'retrieve'})),
    path('api/patients/health-id/qr/', get_health_id_qr),
    path('api/patients/health-id/resolve/', resolve_health_id),
    
    path('api/patients/<uuid:patient_pk>/encounters/', EncounterViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/conditions/', ConditionViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/allergies/', AllergyViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/prescriptions/', PrescriptionViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/observations/', ObservationViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/observations/confirm/', ConfirmObservationView.as_view()),
    path('api/patients/<uuid:patient_pk>/procedures/', ProcedureViewSet.as_view({'get': 'list'})),
    path('api/patients/<uuid:patient_pk>/insights/', PatientInsightsView.as_view()),
    path('api/patients/<uuid:patient_pk>/timeline/', PatientTimelineView.as_view()),
    path('api/patients/<uuid:patient_pk>/chat/', PatientChatView.as_view()),
    path('api/patients/<uuid:patient_pk>/doctor-diagnosis/', DoctorDiagnosisView.as_view()),
    path('api/patients/<uuid:patient_pk>/ai-review-predict/', PatientAiReviewPredictView.as_view()),
    path('api/patients/<uuid:patient_pk>/rag/query/', SecureRagQueryView.as_view()),
    path('api/patients/<uuid:patient_pk>/rag/add-record/', SecureRagAddRecordView.as_view()),
    path('api/ocr/', OcrExtractionView.as_view()),
    path('api/analyze-report/', PatientReportUploadAnalysisView.as_view()),

    # Genuine Scikit-Learn Model Prediction Endpoints
    path('api/predict/cardiovascular/', CardiovascularPredictionView.as_view()),
    path('api/predict/respiratory/', RespiratoryPredictionView.as_view()),
    path('api/predict/cancer/', CancerPredictionView.as_view()),
    path('api/predict/diabetes/', DiabetesPredictionView.as_view()),
    path('api/models/metadata/', ModelMetadataView.as_view()),

    # Centralized Consent
    path('api/consents/', ConsentViewSet.as_view({'get': 'list'})),
    path('api/consents/request/', ConsentViewSet.as_view({'post': 'request_access'})),
    path('api/consents/emergency-access/', ConsentViewSet.as_view({'post': 'emergency_access'})),
    path('api/consents/<uuid:pk>/approve/', ConsentViewSet.as_view({'post': 'approve'})),
    path('api/consents/<uuid:pk>/reject/', ConsentViewSet.as_view({'post': 'reject'})),
    path('api/consents/<uuid:pk>/revoke/', ConsentViewSet.as_view({'post': 'revoke'})),
    
    # Audit & Referrals
    path('api/audit/', AuditViewSet.as_view({'get': 'list'})),
    path('api/audit/verify/', AuditVerifyView.as_view()),
    path('api/audit/anchor/', AuditAnchorView.as_view()),
    path('api/specialists/', SpecialistSearchView.as_view()),
    path('api/referrals/', ReferralViewSet.as_view({'post': 'create'})),
    path('fhir/Patient/<uuid:pk>/', FhirPatientView.as_view()),
    path('fhir/Patient/<uuid:pk>/$everything/', FhirPatientBundleExportView.as_view()),
    path('api/fhir/Patient/<uuid:pk>/$everything/', FhirPatientBundleExportView.as_view()),
    path('fhir/Bundle/', FhirBundleImportView.as_view()),
    path('api/fhir/Bundle/', FhirBundleImportView.as_view()),
]
