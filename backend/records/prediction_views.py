"""
Django proxy views for genuine Scikit-Learn Machine Learning Models.
Enforces verified user authentication, forwards requests with internal service key,
and returns evaluated risk predictions and model metadata.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from users.permissions import IsDoctorOrPatient
from records.views import get_internal_service_headers
import requests
import os

AI_ENGINE_BASE_URL = os.environ.get('AI_ENGINE_URL', 'http://127.0.0.1:8002')

class CardiovascularPredictionView(APIView):
    permission_classes = [IsDoctorOrPatient]

    def post(self, request):
        data = request.data
        try:
            resp = requests.post(
                f"{AI_ENGINE_BASE_URL}/predict/cardiovascular",
                json=data,
                headers=get_internal_service_headers(),
                timeout=10
            )
            return Response(resp.json(), status=resp.status_code)
        except Exception as e:
            return Response({"error": f"Failed to contact ML inference engine: {str(e)}"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class RespiratoryPredictionView(APIView):
    permission_classes = [IsDoctorOrPatient]

    def post(self, request):
        data = request.data
        try:
            resp = requests.post(
                f"{AI_ENGINE_BASE_URL}/predict/respiratory",
                json=data,
                headers=get_internal_service_headers(),
                timeout=10
            )
            return Response(resp.json(), status=resp.status_code)
        except Exception as e:
            return Response({"error": f"Failed to contact ML inference engine: {str(e)}"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class CancerPredictionView(APIView):
    permission_classes = [IsDoctorOrPatient]

    def post(self, request):
        data = request.data
        try:
            resp = requests.post(
                f"{AI_ENGINE_BASE_URL}/predict/cancer",
                json=data,
                headers=get_internal_service_headers(),
                timeout=10
            )
            return Response(resp.json(), status=resp.status_code)
        except Exception as e:
            return Response({"error": f"Failed to contact ML inference engine: {str(e)}"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class DiabetesPredictionView(APIView):
    permission_classes = [IsDoctorOrPatient]

    def post(self, request):
        data = request.data
        try:
            resp = requests.post(
                f"{AI_ENGINE_BASE_URL}/predict/diabetes",
                json=data,
                headers=get_internal_service_headers(),
                timeout=10
            )
            return Response(resp.json(), status=resp.status_code)
        except Exception as e:
            return Response({"error": f"Failed to contact ML inference engine: {str(e)}"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class ModelMetadataView(APIView):
    permission_classes = [IsDoctorOrPatient]

    def get(self, request):
        try:
            resp = requests.get(
                f"{AI_ENGINE_BASE_URL}/models/metadata/",
                headers=get_internal_service_headers(),
                timeout=5
            )
            return Response(resp.json(), status=resp.status_code)
        except Exception as e:
            return Response({"error": f"Failed to retrieve model metadata: {str(e)}"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

