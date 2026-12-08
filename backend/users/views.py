from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework_simplejwt.tokens import RefreshToken
import uuid

from users.models import User, Doctor, Hospital, Notification
from patients.models import Patient
from users.permissions import IsDoctor

@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user
    
    if request.method in ['PUT', 'PATCH']:
        first_name = request.data.get('first_name')
        last_name = request.data.get('last_name')
        email = request.data.get('email')
        
        if email is not None:
            user.email = email
            user.save(update_fields=['email'])
            
        if user.role == 'doctor' and hasattr(user, 'doctor'):
            doctor = user.doctor
            if first_name is not None or last_name is not None:
                f_name = first_name if first_name is not None else user.first_name
                l_name = last_name if last_name is not None else user.last_name
                full = f"{f_name} {l_name}".strip()
                if full and not full.lower().startswith('dr.'):
                    full = f"Dr. {full}"
                doctor.name = full or doctor.name
            if 'specialty' in request.data:
                doctor.specialty = request.data.get('specialty')
            doctor.save()
            
        elif user.role == 'patient' and hasattr(user, 'patient'):
            patient = user.patient
            if first_name is not None: patient.first_name = first_name
            if last_name is not None: patient.last_name = last_name
            if 'gender' in request.data: patient.gender = request.data.get('gender')
            if 'dob' in request.data: patient.dob = request.data.get('dob')
            if 'blood_group' in request.data: patient.blood_group = request.data.get('blood_group')
            if 'address' in request.data: patient.address = request.data.get('address')
            patient.save()

    data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'date_joined': user.date_joined.isoformat() if hasattr(user, 'date_joined') and user.date_joined else None,
    }
    if user.role == 'doctor' and hasattr(user, 'doctor'):
        doc = user.doctor
        data['doctor_id'] = doc.source_id
        data['name'] = doc.name
        data['specialty'] = doc.specialty or 'General Medicine'
        data['hospital'] = doc.hospital.name if doc.hospital else 'General Hospital'
        data['hospital_id'] = str(doc.hospital.id) if doc.hospital else None
        data['is_verified'] = doc.is_verified
    elif user.role == 'patient' and hasattr(user, 'patient'):
        p = user.patient
        data['patient_id'] = str(p.id)
        data['first_name'] = p.first_name
        data['last_name'] = p.last_name
        data['name'] = f"{p.first_name} {p.last_name}".strip()
        data['gender'] = p.gender or 'Not Specified'
        data['dob'] = str(p.dob) if p.dob else None
        data['blood_group'] = p.blood_group or 'Unknown'
        data['address'] = p.address or ''
        data['hospital'] = p.primary_hospital.name if p.primary_hospital else 'Central Health System'
        if hasattr(p, 'health_id'):
            data['health_id'] = p.health_id.health_id_str
    return Response(data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()
        
        from django.core.cache import cache
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            access_token = auth_header.split(' ')[1]
            cache.set(f"blacklisted_{access_token}", True, timeout=3600)
            
        return Response(status=status.HTTP_205_RESET_CONTENT)
    except Exception:
        return Response(status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def demo_login_as_patient(request, patient_id):
    """
    Impersonation endpoint is permanently rejected in secure operation.
    """
    raise PermissionDenied("Patient impersonation is prohibited for clinical safety and HIPAA compliance.")

@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """
    Public registration endpoint with strict role validation.
    - Prevents privilege escalation (rejects admin/staff self-assignment).
    - Requires independent administrator verification for doctor accounts (is_verified=False).
    - Does NOT auto-create unauthorized patient access grants.
    """
    username = request.data.get('username', '').strip()
    password = request.data.get('password', '')
    role = request.data.get('role', 'patient').strip().lower()
    first_name = request.data.get('first_name', '').strip()
    last_name = request.data.get('last_name', '').strip()
    
    if not username or not password:
        return Response({'error': 'Username and password are required.'}, status=status.HTTP_400_BAD_REQUEST)
        
    # Prevent privilege escalation: only patient self-registration or pending doctor onboarding allowed
    if role in ['admin', 'hospital_admin', 'staff', 'superuser']:
        return Response({'error': 'Privileged roles cannot be self-assigned via public registration.'}, status=status.HTTP_400_BAD_REQUEST)
        
    if role not in ['patient', 'doctor']:
        return Response({'error': 'Invalid role specified.'}, status=status.HTTP_400_BAD_REQUEST)
        
    if User.objects.filter(username=username).exists():
        return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)

    # Never allow client-supplied is_staff or is_superuser
    user = User.objects.create_user(
        username=username,
        password=password,
        role=role,
        is_staff=False,
        is_superuser=False
    )
    
    if role == 'patient':
        gender = request.data.get('gender', '')
        dob = request.data.get('dob') or None
        blood_group = request.data.get('blood_group', '')
        address = request.data.get('address', '')
        hospital_name = request.data.get('hospital_name')
        primary_hospital = None
        if hospital_name:
            primary_hospital = Hospital.objects.filter(name__icontains=hospital_name).first()
        if not primary_hospital:
            primary_hospital = Hospital.objects.first()

        Patient.objects.create(
            user=user,
            first_name=first_name or username,
            last_name=last_name,
            gender=gender,
            dob=dob,
            blood_group=blood_group,
            address=address,
            primary_hospital=primary_hospital
        )
        return Response({'status': 'Patient registration successful. You can now log in.'}, status=status.HTTP_201_CREATED)

    elif role == 'doctor':
        # New doctor accounts require administrator verification
        source_id = str(uuid.uuid4())
        raw_doc_name = f"{first_name} {last_name}".strip() or username
        doc_name = raw_doc_name if raw_doc_name.lower().startswith('dr.') else f"Dr. {raw_doc_name}"
        specialty = request.data.get('specialty', 'General Medicine')
        hospital_name = request.data.get('hospital_name')
        selected_hospital = None
        if hospital_name:
            selected_hospital = Hospital.objects.filter(name__icontains=hospital_name).first()
        if not selected_hospital:
            selected_hospital = Hospital.objects.first()

        Doctor.objects.create(
            name=doc_name,
            source_id=source_id,
            user=user,
            hospital=selected_hospital,
            specialty=specialty,
            is_verified=False  # Must be approved by administrator
        )
        return Response({
            'status': 'Doctor account registration submitted. Account is pending administrative verification before clinical access is granted.'
        }, status=status.HTTP_201_CREATED)

from rest_framework import viewsets, mixins
from rest_framework.decorators import action

class NotificationViewSet(viewsets.GenericViewSet, mixins.ListModelMixin):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)
        
    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        data = [{
            'id': n.id,
            'type': n.type,
            'message': n.message,
            'is_read': n.is_read,
            'created_at': n.created_at
        } for n in qs]
        return Response(data)
        
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        try:
            n = self.get_queryset().get(id=pk)
            n.is_read = True
            n.save()
            return Response({'status': 'ok'})
        except Exception:
            return Response({'error': 'not found'}, status=status.HTTP_404_NOT_FOUND)
            
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'status': 'ok'})

from rest_framework.views import APIView

class SpecialistSearchView(APIView):
    permission_classes = [IsDoctor]
    
    def get(self, request):
        specialty = request.query_params.get('specialty', '').lower()
        name = request.query_params.get('name', '').lower()
        
        qs = Doctor.objects.filter(is_verified=True)
        if specialty:
            qs = qs.filter(specialty__icontains=specialty)
        if name:
            qs = qs.filter(name__icontains=name)
            
        data = [{
            'id': str(d.source_id),
            'name': d.name,
            'specialty': getattr(d, 'specialty', 'General'),
            'hospital': d.hospital.name if d.hospital else None
        } for d in qs]
        
        return Response(data)
