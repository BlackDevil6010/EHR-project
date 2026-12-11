from rest_framework import serializers
from .models import Patient
from users.models import Hospital

import datetime

class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = '__all__'

class PatientSerializer(serializers.ModelSerializer):
    primary_hospital = HospitalSerializer(read_only=True)
    access_state = serializers.SerializerMethodField()
    primary_condition = serializers.SerializerMethodField()
    disease_category = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    health_id = serializers.SerializerMethodField()
    conditions_count = serializers.SerializerMethodField()
    prescriptions_count = serializers.SerializerMethodField()
    allergies_count = serializers.SerializerMethodField()
    allergies_list = serializers.SerializerMethodField()
    encounters_count = serializers.SerializerMethodField()
    latest_visit = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = '__all__'

    def get_age(self, obj):
        if not obj.dob:
            return None
        today = datetime.date.today()
        return today.year - obj.dob.year - ((today.month, today.day) < (obj.dob.month, obj.dob.day))

    def get_health_id(self, obj):
        if hasattr(obj, 'health_id') and obj.health_id:
            return obj.health_id.health_id_str
        return None

    def get_conditions_count(self, obj):
        return obj.conditions.count()

    def get_prescriptions_count(self, obj):
        return obj.prescriptions.count()

    def get_allergies_count(self, obj):
        return obj.allergies.count()

    def get_allergies_list(self, obj):
        return list(obj.allergies.values_list('allergen', flat=True)[:3])

    def get_encounters_count(self, obj):
        return obj.encounters.count()

    def get_latest_visit(self, obj):
        enc = obj.encounters.order_by('-start_date').first()
        if enc and enc.start_date:
            return enc.start_date.strftime('%Y-%m-%d')
        return None
        
    def get_primary_condition(self, obj):
        cond = obj.conditions.order_by('-onset_date').first()
        return cond.description if cond else 'General Health Evaluation'

    def get_disease_category(self, obj):
        conds = list(obj.conditions.values_list('description', flat=True))
        all_text = " ".join(conds).lower()
        
        # Check specific disease categories in priority order
        if any(w in all_text for w in ['kidney', 'renal', 'nephro', 'glomerular', 'ckd', 'dialysis', 'polycystic']):
            return 'Kidney Diseases'
        elif any(w in all_text for w in ['cancer', 'carcinoma', 'melanoma', 'lymphoma', 'leukemia', 'neoplasm', 'tumor', 'adenocarcinoma']):
            return 'Cancers (Oncology)'
        elif any(w in all_text for w in ['asthma', 'copd', 'bronchitis', 'pulmonary fibrosis', 'fibrosis', 'apnea', 'interstitial lung', 'emphysema']):
            return 'Respiratory Diseases'
        elif any(w in all_text for w in ['heart', 'cardio', 'coronary', 'stemi', 'infarction', 'artery', 'arrhythmia', 'angina', 'cardiac', 'atrial fibrillation', 'hypertension']):
            return 'Cardiovascular & Heart Diseases'
        elif any(w in all_text for w in ['covid', 'tuberculosis', 'pneumonia', 'hepatitis', 'infect', 'influenza', 'strep', 'viral', 'hiv', 'dengue']):
            return 'Infectious & Communicable Diseases'
            
        return 'Cardiovascular & Heart Diseases'
        
    def get_access_state(self, obj):
        request = self.context.get('request')
        if not request or not request.user or request.user.role != 'doctor':
            return 'NO_ACCESS'

        doctor = getattr(request.user, 'doctor', None)
        if not doctor:
            return 'NO_ACCESS'

        from consent.models import AccessGrant
        grants = AccessGrant.objects.filter(doctor=doctor, patient=obj).order_by('-approval_date', '-request_date')
        if not grants.exists():
            return 'NO_ACCESS'

        latest = grants.first()
        if latest.status == 'approved' and not latest.is_active:
            return 'EXPIRED'

        return latest.status.upper()


class PatientMinimalSerializer(serializers.ModelSerializer):
    """Minimal identification serializer for doctors without active patient consent."""
    primary_hospital = HospitalSerializer(read_only=True)
    access_state = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    disease_category = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = [
            'id', 'source_id', 'first_name', 'last_name', 'gender',
            'age', 'disease_category', 'access_state', 'primary_hospital'
        ]

    def get_age(self, obj):
        if not obj.dob:
            return None
        today = datetime.date.today()
        return today.year - obj.dob.year - ((today.month, today.day) < (obj.dob.month, obj.dob.day))

    def get_disease_category(self, obj):
        return PatientSerializer.get_disease_category(self, obj)

    def get_access_state(self, obj):
        return PatientSerializer.get_access_state(self, obj)
