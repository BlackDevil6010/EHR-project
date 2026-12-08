import os
import django
import uuid
import datetime
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User, Doctor, Hospital
from patients.models import Patient, PatientHealthID
from records.models import Encounter, Condition, Prescription, Observation, AllergyRecord
from consent.models import AccessGrant

doctor = Doctor.objects.filter(source_id="DOC-SMITH-001").first() or Doctor.objects.first()
hospital = Hospital.objects.first()

PATIENTS_24 = [
    # ==================== 1. INFECTIOUS & COMMUNICABLE DISEASES (5) ====================
    {
        "first_name": "Nadia", "last_name": "Koury", "gender": "F",
        "dob": datetime.date(1991, 2, 14), "blood_group": "A+",
        "address": "118 Magnolia Ter, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Infectious Disease Outpatient", "start": datetime.datetime(2026, 3, 21, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 21, 10, 0, tzinfo=datetime.timezone.utc), "reason": "Direct-acting antiviral therapy week-8 check for chronic Hepatitis C."}],
        "conditions": [
            {"code": "B18.2", "description": "Chronic Viral Hepatitis C Infection (Genotype 1a)", "onset": datetime.date(2025, 11, 10)},
            {"code": "R53.83", "description": "Chronic Post-Viral Fatigue Syndrome", "onset": datetime.date(2025, 12, 1)}
        ],
        "prescriptions": [
            {"name": "Sofosbuvir 400 MG / Velpatasvir 100 MG Oral Tablet", "dosage": "1 tablet once daily for 12 weeks", "status": "active"},
            {"name": "Vitamin D3 Cholecalciferol 2000 IU", "dosage": "Once daily with meal", "status": "active"}
        ],
        "observations": [
            {"name": "HCV RNA Quantitative PCR", "value": "15.0", "units": "IU/mL", "range": "< 15.0"},
            {"name": "ALT (Alanine Aminotransferase)", "value": "29.0", "units": "U/L", "range": "7-56"},
            {"name": "AST (Aspartate Aminotransferase)", "value": "26.0", "units": "U/L", "range": "10-40"}
        ],
        "allergies": [{"allergen": "Erythromycin", "reaction": "Gastrointestinal cramping", "severity": "Mild"}]
    },
    {
        "first_name": "Devon", "last_name": "Brooks", "gender": "M",
        "dob": datetime.date(1983, 7, 9), "blood_group": "O-",
        "address": "405 Sycamore Dr, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Acute Care & Travel Medicine", "start": datetime.datetime(2026, 3, 19, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Post-travel cyclical fever, chills, and diaphoresis evaluation."}],
        "conditions": [
            {"code": "B50.9", "description": "Plasmodium Falciparum Malaria (Uncomplicated)", "onset": datetime.date(2026, 3, 17)},
            {"code": "D64.9", "description": "Mild Hemolytic Anemia secondary to parasitemia", "onset": datetime.date(2026, 3, 19)}
        ],
        "prescriptions": [
            {"name": "Artemether 20 MG / Lumefantrine 120 MG Tablet", "dosage": "4 tablets twice daily for 3 days", "status": "active"},
            {"name": "Acetaminophen 500 MG Oral Tablet", "dosage": "Every 6 hours PRN fever", "status": "active"}
        ],
        "observations": [
            {"name": "Peripheral Blood Smear Parasitemia", "value": "0.8", "units": "% RBC", "range": "0.0"},
            {"name": "Hemoglobin (Hgb)", "value": "11.6", "units": "g/dL", "range": "13.5-17.5"},
            {"name": "Body Temperature", "value": "101.4", "units": "deg F", "range": "97.0-99.0"}
        ],
        "allergies": [{"allergen": "Chloroquine", "reaction": "Intense pruritus", "severity": "Moderate"}]
    },
    {
        "first_name": "Astrid", "last_name": "Nordin", "gender": "F",
        "dob": datetime.date(1998, 10, 3), "blood_group": "B+",
        "address": "229 Birchwood Ave, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Outpatient Infectious Clinic", "start": datetime.datetime(2026, 3, 15, 11, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 15, 12, 15, tzinfo=datetime.timezone.utc), "reason": "Erythema migrans rash and migratory arthralgia following tick exposure."}],
        "conditions": [
            {"code": "A69.20", "description": "Lyme Disease (Borrelia burgdorferi) with Early Disseminated Arthralgia", "onset": datetime.date(2026, 3, 5)}
        ],
        "prescriptions": [
            {"name": "Doxycycline Hyclate 100 MG Oral Capsule", "dosage": "100mg twice daily for 21 days", "status": "active"},
            {"name": "Naproxen 250 MG Oral Tablet", "dosage": "250mg twice daily with food PRN joint pain", "status": "active"}
        ],
        "observations": [
            {"name": "Lyme IgM/IgG Western Blot", "value": "Positive", "units": "Index", "range": "Negative"},
            {"name": "C-Reactive Protein (CRP)", "value": "14.2", "units": "mg/L", "range": "0.0-3.0"},
            {"name": "ESR (Erythrocyte Sedimentation Rate)", "value": "34.0", "units": "mm/hr", "range": "0-20"}
        ],
        "allergies": []
    },
    {
        "first_name": "Mateo", "last_name": "Silva", "gender": "M",
        "dob": datetime.date(1975, 5, 28), "blood_group": "AB+",
        "address": "640 Harbor View Rd, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Dermatology & Infectious Consultation", "start": datetime.datetime(2026, 3, 12, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 12, 10, 45, tzinfo=datetime.timezone.utc), "reason": "Unilateral T5 dermatomal vesicular eruption and acute neuritic pain."}],
        "conditions": [
            {"code": "B02.29", "description": "Herpes Zoster (Shingles) with Postherpetic Neuralgia Risk", "onset": datetime.date(2026, 3, 10)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2021, 6, 15)}
        ],
        "prescriptions": [
            {"name": "Valacyclovir Hydrochloride 1000 MG Tablet", "dosage": "1000mg three times daily for 7 days", "status": "active"},
            {"name": "Gabapentin 300 MG Oral Capsule", "dosage": "300mg at bedtime for neuropathic pain", "status": "active"},
            {"name": "Amlodipine 5 MG Oral Tablet", "dosage": "5mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "White Blood Cell Count (WBC)", "value": "9.4", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "Systolic Blood Pressure", "value": "132.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Codeine", "reaction": "Severe nausea and dizziness", "severity": "Moderate"}]
    },
    {
        "first_name": "Zainab", "last_name": "Okafor", "gender": "F",
        "dob": datetime.date(2001, 9, 19), "blood_group": "O+",
        "address": "95 University Pkwy, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Student Health & Infectious Care", "start": datetime.datetime(2026, 3, 18, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 14, 0, tzinfo=datetime.timezone.utc), "reason": "Exudative pharyngitis, posterior cervical lymphadenopathy, and splenomegaly."}],
        "conditions": [
            {"code": "B27.00", "description": "Infectious Mononucleosis (Epstein-Barr Virus / EBV)", "onset": datetime.date(2026, 3, 14)}
        ],
        "prescriptions": [
            {"name": "Benzydamine HCl Antiseptic Throat Lozenge", "dosage": "Every 4 hours PRN sore throat", "status": "active"},
            {"name": "Acetaminophen 500 MG Oral Tablet", "dosage": "500mg every 6 hours PRN fever", "status": "active"}
        ],
        "observations": [
            {"name": "Heterophile Antibody (Monospot) Test", "value": "Positive", "units": "Qualitative", "range": "Negative"},
            {"name": "Atypical Lymphocytes", "value": "24.0", "units": "%", "range": "< 5.0"},
            {"name": "WBC Count", "value": "13.8", "units": "10*3/uL", "range": "4.5-11.0"}
        ],
        "allergies": [{"allergen": "Ampicillin / Amoxicillin", "reaction": "Diffuse maculopapular EBV rash", "severity": "High"}]
    },

    # ==================== 2. CANCERS (ONCOLOGY) (5) ====================
    {
        "first_name": "Beatrice", "last_name": "Thornton", "gender": "F",
        "dob": datetime.date(1958, 12, 4), "blood_group": "A+",
        "address": "512 Kensington Ct, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Gynecologic Oncology Infusion Center", "start": datetime.datetime(2026, 3, 20, 8, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 12, 0, tzinfo=datetime.timezone.utc), "reason": "PARP inhibitor maintenance therapy evaluation and CA-125 tumor marker check."}],
        "conditions": [
            {"code": "C56.9", "description": "High-Grade Serous Ovarian Adenocarcinoma (Stage IIIA, BRCA1+)", "onset": datetime.date(2025, 3, 12)},
            {"code": "D63.0", "description": "Anemia in Neoplastic Disease", "onset": datetime.date(2025, 7, 1)}
        ],
        "prescriptions": [
            {"name": "Olaparib 150 MG Oral Tablet (Lynparza)", "dosage": "300mg (two 150mg tablets) twice daily", "status": "active"},
            {"name": "Ondansetron 8 MG Oral Dissolving Tablet", "dosage": "8mg PRN nausea 30 mins before dose", "status": "active"}
        ],
        "observations": [
            {"name": "Cancer Antigen 125 (CA-125)", "value": "21.4", "units": "U/mL", "range": "< 35.0"},
            {"name": "Hemoglobin (Hgb)", "value": "10.9", "units": "g/dL", "range": "12.0-16.0"},
            {"name": "Platelets", "value": "192.0", "units": "10*3/uL", "range": "150-450"}
        ],
        "allergies": [{"allergen": "Carboplatin", "reaction": "Mild infusion hypersensitivity", "severity": "Moderate"}]
    },
    {
        "first_name": "Raymond", "last_name": "Kowalski", "gender": "M",
        "dob": datetime.date(1952, 3, 22), "blood_group": "O+",
        "address": "889 Foundry St, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Hematologic Oncology Clinic", "start": datetime.datetime(2026, 3, 17, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 17, 11, 30, tzinfo=datetime.timezone.utc), "reason": "Immunomodulatory therapy cycle review for IgG Kappa Multiple Myeloma."}],
        "conditions": [
            {"code": "C90.00", "description": "Multiple Myeloma (IgG Kappa Paraproteinemia, ISS Stage II)", "onset": datetime.date(2025, 1, 19)},
            {"code": "M81.0", "description": "Osteopenia & Lytic Bone Disease Prophylaxis", "onset": datetime.date(2025, 2, 10)}
        ],
        "prescriptions": [
            {"name": "Lenalidomide 25 MG Oral Capsule (Revlimid)", "dosage": "25mg once daily Days 1-21 of 28-day cycle", "status": "active"},
            {"name": "Dexamethasone 40 MG Oral Tablet", "dosage": "40mg once weekly", "status": "active"},
            {"name": "Aspirin 81 MG Enteric Coated Tablet", "dosage": "81mg daily thromboprophylaxis", "status": "active"}
        ],
        "observations": [
            {"name": "Serum M-Spike (Monoclonal Protein)", "value": "0.4", "units": "g/dL", "range": "0.0"},
            {"name": "Serum Calcium", "value": "9.6", "units": "mg/dL", "range": "8.5-10.2"},
            {"name": "Serum Creatinine", "value": "1.18", "units": "mg/dL", "range": "0.7-1.3"}
        ],
        "allergies": []
    },
    {
        "first_name": "Chloe", "last_name": "Mercier", "gender": "F",
        "dob": datetime.date(1987, 6, 30), "blood_group": "A-",
        "address": "342 Rosewood Blvd, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Endocrine Oncology & Nuclear Medicine", "start": datetime.datetime(2026, 3, 14, 9, 15, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 14, 10, 15, tzinfo=datetime.timezone.utc), "reason": "Post-thyroidectomy TSH suppression and thyroglobulin tumor surveillance."}],
        "conditions": [
            {"code": "C73", "description": "Papillary Thyroid Carcinoma (Post-Total Thyroidectomy, Stage I)", "onset": datetime.date(2025, 6, 8)},
            {"code": "E89.0", "description": "Postprocedural Hypothyroidism", "onset": datetime.date(2025, 7, 1)}
        ],
        "prescriptions": [
            {"name": "Levothyroxine Sodium 150 MCG Oral Tablet", "dosage": "150mcg every morning on empty stomach", "status": "active"},
            {"name": "Calcium Carbonate 500 MG + Vitamin D", "dosage": "Twice daily with meals", "status": "active"}
        ],
        "observations": [
            {"name": "Thyroid Stimulating Hormone (TSH)", "value": "0.18", "units": "uIU/mL", "range": "0.1-0.5 (Target Suppressed)"},
            {"name": "Serum Thyroglobulin Tumor Marker", "value": "0.1", "units": "ng/mL", "range": "< 0.2"},
            {"name": "Free T4 (Thyroxine)", "value": "1.5", "units": "ng/dL", "range": "0.8-1.8"}
        ],
        "allergies": [{"allergen": "Shellfish / Iodine Contrast", "reaction": "Urticaria", "severity": "Moderate"}]
    },
    {
        "first_name": "Victor", "last_name": "Delgado", "gender": "M",
        "dob": datetime.date(1961, 11, 11), "blood_group": "B+",
        "address": "715 Highland Ave, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Cutaneous & Medical Oncology", "start": datetime.datetime(2026, 3, 18, 13, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 15, 0, tzinfo=datetime.timezone.utc), "reason": "PD-1 checkpoint inhibitor immunotherapy cycle 6 evaluation."}],
        "conditions": [
            {"code": "C43.59", "description": "Malignant Melanoma of Trunk (Stage IIIB, BRAF Wild-Type)", "onset": datetime.date(2025, 9, 14)}
        ],
        "prescriptions": [
            {"name": "Pembrolizumab 200 MG IV Infusion (Keytruda)", "dosage": "200mg IV every 3 weeks", "status": "active"},
            {"name": "Hydroxyzine HCl 25 MG Tablet", "dosage": "25mg PRN mild immunotherapy-related pruritus", "status": "active"}
        ],
        "observations": [
            {"name": "Serum Lactate Dehydrogenase (LDH)", "value": "188.0", "units": "U/L", "range": "140-280"},
            {"name": "Thyroid Stimulating Hormone (TSH)", "value": "2.4", "units": "uIU/mL", "range": "0.4-4.0"},
            {"name": "ALT (Liver Function)", "value": "31.0", "units": "U/L", "range": "7-56"}
        ],
        "allergies": []
    },
    {
        "first_name": "Simone", "last_name": "Fontaine", "gender": "F",
        "dob": datetime.date(1966, 4, 25), "blood_group": "O-",
        "address": "194 Crescent Pkwy, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Hematology & Leukemia Clinic", "start": datetime.datetime(2026, 3, 16, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 16, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Tyrosine kinase inhibitor (TKI) molecular response monitoring (BCR-ABL1)."}],
        "conditions": [
            {"code": "C92.10", "description": "Chronic Myeloid Leukemia (CML), BCR-ABL1 Positive (Major Molecular Response)", "onset": datetime.date(2024, 5, 19)}
        ],
        "prescriptions": [
            {"name": "Imatinib Mesylate 400 MG Oral Tablet (Gleevec)", "dosage": "400mg once daily with large meal and water", "status": "active"}
        ],
        "observations": [
            {"name": "BCR-ABL1 Quantitative PCR (IS)", "value": "0.04", "units": "% IS", "range": "< 0.1 (MMR)"},
            {"name": "White Blood Cell Count (WBC)", "value": "6.8", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "Platelet Count", "value": "245.0", "units": "10*3/uL", "range": "150-450"}
        ],
        "allergies": [{"allergen": "Latex", "reaction": "Contact dermatitis", "severity": "Mild"}]
    },

    # ==================== 3. RESPIRATORY DISEASES (5) ====================
    {
        "first_name": "Gavin", "last_name": "McAllister", "gender": "M",
        "dob": datetime.date(1955, 8, 2), "blood_group": "A+",
        "address": "480 Pinecrest Way, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Interstitial Lung Disease Clinic", "start": datetime.datetime(2026, 3, 19, 9, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 10, 45, tzinfo=datetime.timezone.utc), "reason": "Antifibrotic pulmonary therapy and FVC/DLCO spirometry monitoring."}],
        "conditions": [
            {"code": "J84.112", "description": "Idiopathic Pulmonary Fibrosis (IPF)", "onset": datetime.date(2024, 10, 12)},
            {"code": "K21.9", "description": "Gastroesophageal Reflux Disease (GERD)", "onset": datetime.date(2022, 4, 1)}
        ],
        "prescriptions": [
            {"name": "Pirfenidone 801 MG Oral Tablet (Esbriet)", "dosage": "801mg three times daily with food", "status": "active"},
            {"name": "Omeprazole 20 MG Delayed-Release Capsule", "dosage": "20mg once daily before breakfast", "status": "active"}
        ],
        "observations": [
            {"name": "Forced Vital Capacity (FVC % Predicted)", "value": "74.0", "units": "%", "range": "> 80.0"},
            {"name": "DLCO (Diffusing Capacity)", "value": "62.0", "units": "%", "range": "> 75.0"},
            {"name": "Pulse Oximetry (SpO2 at Rest)", "value": "94.0", "units": "%", "range": "95-100"}
        ],
        "allergies": []
    },
    {
        "first_name": "Celeste", "last_name": "Moreau", "gender": "F",
        "dob": datetime.date(1993, 1, 15), "blood_group": "B-",
        "address": "612 Willow Creek Dr, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Pulmonary & Bronchiectasis Center", "start": datetime.datetime(2026, 3, 14, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 14, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Airway clearance regimen and macrolide immunomodulation follow-up."}],
        "conditions": [
            {"code": "J47.9", "description": "Non-Cystic Fibrosis Cylindrical Bronchiectasis", "onset": datetime.date(2024, 2, 18)},
            {"code": "J32.9", "description": "Chronic Maxillary Sinusitis", "onset": datetime.date(2023, 9, 5)}
        ],
        "prescriptions": [
            {"name": "Hypertonic Saline 7% Nebulizer Solution", "dosage": "4mL nebulized twice daily with airway clearance", "status": "active"},
            {"name": "Azithromycin 250 MG Oral Tablet", "dosage": "250mg Mon/Wed/Fri anti-inflammatory prophylaxis", "status": "active"},
            {"name": "Albuterol Sulfate 90 MCG HFA Inhaler", "dosage": "2 puffs prior to saline nebulization", "status": "active"}
        ],
        "observations": [
            {"name": "FEV1 (% Predicted)", "value": "81.0", "units": "%", "range": "> 80.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "97.0", "units": "%", "range": "95-100"},
            {"name": "C-Reactive Protein (CRP)", "value": "3.8", "units": "mg/L", "range": "0.0-3.0"}
        ],
        "allergies": [{"allergen": "Cephalexin", "reaction": "Mild skin hives", "severity": "Moderate"}]
    },
    {
        "first_name": "Darius", "last_name": "Vance", "gender": "M",
        "dob": datetime.date(1972, 10, 29), "blood_group": "O+",
        "address": "305 Summit Ridge Rd, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Pulmonary Sarcoidosis Specialty Clinic", "start": datetime.datetime(2026, 3, 11, 10, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 11, 11, 30, tzinfo=datetime.timezone.utc), "reason": "Stage II Pulmonary Sarcoidosis steroid-sparing therapy review."}],
        "conditions": [
            {"code": "D86.0", "description": "Pulmonary Sarcoidosis with Bilateral Hilar Lymphadenopathy", "onset": datetime.date(2025, 1, 10)}
        ],
        "prescriptions": [
            {"name": "Prednisone 10 MG Oral Tablet", "dosage": "10mg once daily maintenance taper", "status": "active"},
            {"name": "Methotrexate 15 MG Oral Weekly", "dosage": "15mg once weekly (steroid-sparing)", "status": "active"},
            {"name": "Folic Acid 1 MG Oral Tablet", "dosage": "1mg daily", "status": "active"}
        ],
        "observations": [
            {"name": "Serum Angiotensin-Converting Enzyme (ACE)", "value": "58.0", "units": "U/L", "range": "14-82"},
            {"name": "Pulse Oximetry (SpO2)", "value": "96.0", "units": "%", "range": "95-100"},
            {"name": "Serum Calcium", "value": "9.8", "units": "mg/dL", "range": "8.5-10.2"}
        ],
        "allergies": []
    },
    {
        "first_name": "Elena", "last_name": "Petrova", "gender": "F",
        "dob": datetime.date(1969, 5, 6), "blood_group": "A+",
        "address": "910 Lakeview Dr, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Pulmonary Vascular Hypertension Clinic", "start": datetime.datetime(2026, 3, 16, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 16, 14, 15, tzinfo=datetime.timezone.utc), "reason": "WHO Group 1 Pulmonary Arterial Hypertension 6-minute walk test & vasodilator titration."}],
        "conditions": [
            {"code": "I27.0", "description": "Primary Pulmonary Arterial Hypertension (WHO Functional Class II)", "onset": datetime.date(2024, 8, 22)}
        ],
        "prescriptions": [
            {"name": "Ambrisentan 10 MG Oral Tablet (Letairis)", "dosage": "10mg once daily", "status": "active"},
            {"name": "Tadalafil 40 MG Oral Tablet (Adcirca)", "dosage": "40mg once daily", "status": "active"},
            {"name": "Torsemide 10 MG Oral Tablet", "dosage": "10mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "6-Minute Walk Distance (6MWD)", "value": "435.0", "units": "meters", "range": "> 400"},
            {"name": "NT-proBNP", "value": "240.0", "units": "pg/mL", "range": "< 300.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "95.0", "units": "%", "range": "95-100"}
        ],
        "allergies": [{"allergen": "Nitrates / Nitroglycerin", "reaction": "Severe hypotension contraindicating PDE5i co-use", "severity": "Critical"}]
    },
    {
        "first_name": "Lucas", "last_name": "Bennett", "gender": "M",
        "dob": datetime.date(2000, 12, 18), "blood_group": "AB-",
        "address": "144 College Station Rd, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Allergy & Asthma Biologics Clinic", "start": datetime.datetime(2026, 3, 20, 15, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 16, 0, tzinfo=datetime.timezone.utc), "reason": "Severe Eosinophilic Asthma biologic injection and FeNO airway inflammation check."}],
        "conditions": [
            {"code": "J45.50", "description": "Severe Persistent Eosinophilic Bronchial Asthma", "onset": datetime.date(2021, 3, 10)},
            {"code": "J30.1", "description": "Allergic Rhinitis due to Pollen", "onset": datetime.date(2019, 4, 15)}
        ],
        "prescriptions": [
            {"name": "Dupilumab 300 MG/2ML Subcutaneous Pen (Dupixent)", "dosage": "300mg SC every 2 weeks", "status": "active"},
            {"name": "Fluticasone Furoate 200 MCG / Vilanterol 25 MCG Inhaler (Breo)", "dosage": "1 inhalation once daily", "status": "active"},
            {"name": "Albuterol 90 MCG Rescue Inhaler", "dosage": "2 puffs PRN bronchospasm", "status": "active"}
        ],
        "observations": [
            {"name": "Fractional Exhaled Nitric Oxide (FeNO)", "value": "22.0", "units": "ppb", "range": "< 25.0"},
            {"name": "FEV1 (% Predicted)", "value": "92.0", "units": "%", "range": "> 80.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "99.0", "units": "%", "range": "95-100"}
        ],
        "allergies": [{"allergen": "Aspirin / NSAIDs", "reaction": "Aspirin-Exacerbated Respiratory Disease (Wheezing)", "severity": "High"}]
    },

    # ==================== 4. CARDIOVASCULAR & HEART DISEASES (5) ====================
    {
        "first_name": "Franklin", "last_name": "Sterling", "gender": "M",
        "dob": datetime.date(1950, 9, 7), "blood_group": "O+",
        "address": "77 Windsor Estates, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Structural Heart & Valve Clinic", "start": datetime.datetime(2026, 3, 18, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 10, 30, tzinfo=datetime.timezone.utc), "reason": "Post-TAVR echocardiographic valve gradient check and antiplatelet review."}],
        "conditions": [
            {"code": "I35.0", "description": "Nonrheumatic Calcific Aortic Valve Stenosis (Status Post TAVR)", "onset": datetime.date(2025, 2, 14)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2017, 6, 1)}
        ],
        "prescriptions": [
            {"name": "Clopidogrel Bisulfate 75 MG Oral Tablet (Plavix)", "dosage": "75mg once daily", "status": "active"},
            {"name": "Aspirin 81 MG Enteric Coated Tablet", "dosage": "81mg once daily", "status": "active"},
            {"name": "Rosuvastatin Calcium 20 MG Tablet", "dosage": "20mg once daily at bedtime", "status": "active"},
            {"name": "Losartan Potassium 50 MG Tablet", "dosage": "50mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Mean Aortic Valve Gradient (Echo)", "value": "11.0", "units": "mmHg", "range": "< 20.0 (Normal Prosthetic)"},
            {"name": "Left Ventricular Ejection Fraction (LVEF)", "value": "60.0", "units": "%", "range": "55-70"},
            {"name": "Systolic Blood Pressure", "value": "126.0", "units": "mmHg", "range": "90-120"},
            {"name": "LDL Cholesterol", "value": "68.0", "units": "mg/dL", "range": "< 70.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Valerie", "last_name": "Dubois", "gender": "F",
        "dob": datetime.date(1979, 2, 20), "blood_group": "A+",
        "address": "530 Regency Park, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Inherited Cardiomyopathy Center", "start": datetime.datetime(2026, 3, 15, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 15, 11, 15, tzinfo=datetime.timezone.utc), "reason": "Hypertrophic Cardiomyopathy (HCM) LVOT gradient and cardiac myosin inhibitor check."}],
        "conditions": [
            {"code": "I42.1", "description": "Obstructive Hypertrophic Cardiomyopathy (HCM)", "onset": datetime.date(2023, 11, 8)}
        ],
        "prescriptions": [
            {"name": "Mavacamten 5 MG Oral Capsule (Camzyos)", "dosage": "5mg once daily", "status": "active"},
            {"name": "Metoprolol Succinate ER 100 MG Tablet", "dosage": "100mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Resting LVOT Peak Gradient", "value": "18.0", "units": "mmHg", "range": "< 30.0"},
            {"name": "Heart Rate", "value": "62.0", "units": "bpm", "range": "60-100"},
            {"name": "Systolic Blood Pressure", "value": "118.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Diltiazem", "reaction": "Ankle edema", "severity": "Mild"}]
    },
    {
        "first_name": "Hector", "last_name": "Mendoza", "gender": "M",
        "dob": datetime.date(1960, 7, 13), "blood_group": "B+",
        "address": "842 Westgate Ave, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Vascular & Cardiology Outpatient", "start": datetime.datetime(2026, 3, 13, 14, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 13, 15, 30, tzinfo=datetime.timezone.utc), "reason": "Intermittent calf claudication, Ankle-Brachial Index (ABI), and lipid management."}],
        "conditions": [
            {"code": "I73.9", "description": "Peripheral Arterial Disease (PAD) of Bilateral Lower Extremities", "onset": datetime.date(2024, 9, 3)},
            {"code": "E78.5", "description": "Mixed Hyperlipidemia", "onset": datetime.date(2020, 4, 19)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2019, 8, 12)}
        ],
        "prescriptions": [
            {"name": "Cilostazol 100 MG Oral Tablet (Pletal)", "dosage": "100mg twice daily 30 mins before meals", "status": "active"},
            {"name": "Atorvastatin Calcium 80 MG Tablet", "dosage": "80mg once daily", "status": "active"},
            {"name": "Ramipril 10 MG Oral Capsule", "dosage": "10mg once daily", "status": "active"},
            {"name": "Aspirin 81 MG Oral Tablet", "dosage": "81mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Ankle-Brachial Index (ABI Right)", "value": "0.74", "units": "Ratio", "range": "0.90-1.30"},
            {"name": "LDL Cholesterol", "value": "76.0", "units": "mg/dL", "range": "< 70.0"},
            {"name": "Systolic Blood Pressure", "value": "134.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": []
    },
    {
        "first_name": "Miriam", "last_name": "Goldstein", "gender": "F",
        "dob": datetime.date(1967, 11, 27), "blood_group": "O-",
        "address": "265 Belmont Cir, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Electrophysiology & Arrhythmia Clinic", "start": datetime.datetime(2026, 3, 21, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 21, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Post-cavotricuspid isthmus ablation Holter review for Atrial Flutter."}],
        "conditions": [
            {"code": "I48.3", "description": "Typical Atrial Flutter (Status Post Catheter Ablation)", "onset": datetime.date(2025, 10, 1)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2022, 3, 15)}
        ],
        "prescriptions": [
            {"name": "Rivaroxaban 20 MG Oral Tablet (Xarelto)", "dosage": "20mg once daily with evening meal", "status": "active"},
            {"name": "Bisoprolol Fumarate 5 MG Oral Tablet", "dosage": "5mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Resting Heart Rate (Sinus Rhythm)", "value": "68.0", "units": "bpm", "range": "60-100"},
            {"name": "Systolic Blood Pressure", "value": "122.0", "units": "mmHg", "range": "90-120"},
            {"name": "Serum Creatinine", "value": "0.88", "units": "mg/dL", "range": "0.6-1.2"}
        ],
        "allergies": [{"allergen": "Amiodarone", "reaction": "Photosensitivity skin reaction", "severity": "Moderate"}]
    },
    {
        "first_name": "Warren", "last_name": "Callahan", "gender": "M",
        "dob": datetime.date(1957, 4, 3), "blood_group": "A-",
        "address": "619 Foxcroft Ln, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Preventive Cardiology & Lipid Clinic", "start": datetime.datetime(2026, 3, 17, 15, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 17, 16, 0, tzinfo=datetime.timezone.utc), "reason": "Stable Microvascular Angina and PCSK9 inhibitor lipid lowering check."}],
        "conditions": [
            {"code": "I20.8", "description": "Chronic Stable Coronary Microvascular Angina", "onset": datetime.date(2024, 6, 20)},
            {"code": "E78.01", "description": "Familial Hypercholesterolemia", "onset": datetime.date(2018, 1, 10)}
        ],
        "prescriptions": [
            {"name": "Evolocumab 140 MG/ML Autoinjector (Repatha)", "dosage": "140mg subcutaneously every 2 weeks", "status": "active"},
            {"name": "Ranolazine ER 500 MG Tablet (Ranexa)", "dosage": "500mg twice daily", "status": "active"},
            {"name": "Ezetimibe 10 MG Oral Tablet", "dosage": "10mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "LDL Cholesterol", "value": "48.0", "units": "mg/dL", "range": "< 55.0"},
            {"name": "Total Cholesterol", "value": "124.0", "units": "mg/dL", "range": "125-200"},
            {"name": "Systolic Blood Pressure", "value": "124.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Simvastatin", "reaction": "Statin-associated myalgia", "severity": "Moderate"}]
    },

    # ==================== 5. KIDNEY DISEASES (4) ====================
    {
        "first_name": "Sonia", "last_name": "Bhattacharya", "gender": "F",
        "dob": datetime.date(1988, 8, 24), "blood_group": "B+",
        "address": "402 Emerald Way, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Autoimmune Glomerulonephritis & Renal Clinic", "start": datetime.datetime(2026, 3, 19, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 12, 15, tzinfo=datetime.timezone.utc), "reason": "Lupus Nephritis Class IV remission maintenance and proteinuria quantification."}],
        "conditions": [
            {"code": "M32.14", "description": "Glomerular Disease in Systemic Lupus Erythematosus (Lupus Nephritis Class IV)", "onset": datetime.date(2024, 4, 15)},
            {"code": "I15.0", "description": "Renovascular Hypertension", "onset": datetime.date(2024, 5, 1)}
        ],
        "prescriptions": [
            {"name": "Mycophenolate Mofetil 500 MG Tablet (CellCept)", "dosage": "1000mg twice daily", "status": "active"},
            {"name": "Hydroxychloroquine Sulfate 200 MG Tablet", "dosage": "200mg once daily", "status": "active"},
            {"name": "Irbesartan 150 MG Oral Tablet", "dosage": "150mg once daily for antiproteinuric effect", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "71.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.05", "units": "mg/dL", "range": "0.6-1.2"},
            {"name": "Urine Protein-to-Creatinine Ratio (UPCR)", "value": "320.0", "units": "mg/g", "range": "< 150.0"}
        ],
        "allergies": [{"allergen": "Trimethoprim-Sulfamethoxazole", "reaction": "Photosensitive lupus flare", "severity": "High"}]
    },
    {
        "first_name": "Desmond", "last_name": "Gallagher", "gender": "M",
        "dob": datetime.date(1963, 1, 9), "blood_group": "O+",
        "address": "785 Riverbend Dr, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Diabetic Kidney Disease & Nephrology Clinic", "start": datetime.datetime(2026, 3, 16, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 16, 10, 0, tzinfo=datetime.timezone.utc), "reason": "CKD Stage 3b non-steroidal mineralocorticoid receptor antagonist titration."}],
        "conditions": [
            {"code": "E11.22", "description": "Type 2 Diabetes Mellitus with Diabetic Chronic Kidney Disease (CKD Stage 3b)", "onset": datetime.date(2023, 5, 20)},
            {"code": "I12.9", "description": "Hypertensive Chronic Kidney Disease", "onset": datetime.date(2021, 9, 10)}
        ],
        "prescriptions": [
            {"name": "Finerenone 10 MG Oral Tablet (Kerendia)", "dosage": "10mg once daily", "status": "active"},
            {"name": "Empagliflozin 10 MG Oral Tablet (Jardiance)", "dosage": "10mg once daily", "status": "active"},
            {"name": "Valsartan 160 MG Oral Tablet", "dosage": "160mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "41.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.72", "units": "mg/dL", "range": "0.7-1.3"},
            {"name": "Hemoglobin A1c (HbA1c)", "value": "6.9", "units": "%", "range": "4.0-5.6"},
            {"name": "Serum Potassium", "value": "4.6", "units": "mmol/L", "range": "3.5-5.1"}
        ],
        "allergies": [{"allergen": "Ibuprofen / NSAIDs", "reaction": "Nephrotoxicity / acute eGFR drop", "severity": "High"}]
    },
    {
        "first_name": "Nolan", "last_name": "Gillespie", "gender": "M",
        "dob": datetime.date(1977, 6, 14), "blood_group": "A+",
        "address": "133 Oakridge Ct, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Renal Transplant & Immunosuppression Clinic", "start": datetime.datetime(2026, 3, 20, 10, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 11, 45, tzinfo=datetime.timezone.utc), "reason": "Living-donor kidney allograft surveillance and tacrolimus trough check."}],
        "conditions": [
            {"code": "Z94.0", "description": "Kidney Transplant Status (Stable Allograft Function, 2 Years Post-Transplant)", "onset": datetime.date(2024, 3, 15)},
            {"code": "N18.2", "description": "Chronic Kidney Disease, Stage 2 (Mild, Transplant Allograft)", "onset": datetime.date(2024, 4, 1)}
        ],
        "prescriptions": [
            {"name": "Tacrolimus 2 MG Extended-Release Capsule", "dosage": "4mg once daily every morning", "status": "active"},
            {"name": "Mycophenolate Sodium 360 MG Delayed-Release Tablet", "dosage": "360mg twice daily", "status": "active"},
            {"name": "Prednisone 5 MG Oral Tablet", "dosage": "5mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "68.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.14", "units": "mg/dL", "range": "0.7-1.3"},
            {"name": "Tacrolimus Whole Blood Trough", "value": "6.4", "units": "ng/mL", "range": "5.0-8.0"}
        ],
        "allergies": [{"allergen": "Grapefruit / CYP3A4 Inhibitors", "reaction": "Tacrolimus toxicity risk", "severity": "High"}]
    },
    {
        "first_name": "Camila", "last_name": "Rojas", "gender": "F",
        "dob": datetime.date(1992, 11, 5), "blood_group": "O+",
        "address": "290 Meadowbrook Ln, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Glomerular Disease & Nephrotic Clinic", "start": datetime.datetime(2026, 3, 18, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 14, 0, tzinfo=datetime.timezone.utc), "reason": "Membranous Nephropathy anti-PLA2R titer and edema check."}],
        "conditions": [
            {"code": "N04.2", "description": "Primary Membranous Nephropathy with Nephrotic Syndrome (PLA2R+)", "onset": datetime.date(2025, 7, 11)},
            {"code": "E78.00", "description": "Secondary Hypercholesterolemia due to Nephrotic Syndrome", "onset": datetime.date(2025, 8, 1)}
        ],
        "prescriptions": [
            {"name": "Telmisartan 80 MG Oral Tablet", "dosage": "80mg once daily", "status": "active"},
            {"name": "Bumetanide 1 MG Oral Tablet", "dosage": "1mg once daily in the morning for edema", "status": "active"},
            {"name": "Rosuvastatin 10 MG Oral Tablet", "dosage": "10mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "76.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "0.94", "units": "mg/dL", "range": "0.6-1.2"},
            {"name": "Serum Albumin", "value": "3.4", "units": "g/dL", "range": "3.5-5.0"},
            {"name": "Urine Albumin-to-Creatinine Ratio (UACR)", "value": "680.0", "units": "mg/g", "range": "< 30.0"}
        ],
        "allergies": []
    }
]

added_count = 0
for idx, pdata in enumerate(PATIENTS_24):
    fname = pdata["first_name"].capitalize()
    lname = pdata["last_name"]
    username = f"{fname.lower()}_{lname.lower().replace(chr(39), '')}"

    if Patient.objects.filter(first_name__iexact=fname, last_name__iexact=lname).exists():
        print(f"Skipping existing patient: {fname} {lname}")
        continue

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.com",
            "role": "patient",
            "first_name": fname,
            "last_name": lname
        }
    )
    if created:
        user.set_password("password123")
        user.save()

    source_id = f"PAT-{pdata['prefix']}-{101 + idx}"

    patient = Patient.objects.create(
        user=user,
        source_id=source_id,
        first_name=fname,
        last_name=lname,
        dob=pdata["dob"],
        gender=pdata["gender"],
        blood_group=pdata["blood_group"],
        address=pdata["address"],
        primary_hospital=hospital
    )
    PatientHealthID.objects.create(patient=patient)

    demo_doc = Doctor.objects.filter(source_id="DOC-SMITH-001").first()
    if demo_doc:
        AccessGrant.objects.create(
            patient=patient,
            doctor=demo_doc,
            hospital=hospital,
            scope=["full"],
            purpose=f"Active Clinical Care & Diagnostic Management ({pdata['category']})",
            status="approved",
            expiry_date=timezone.now() + datetime.timedelta(days=365)
        )

    for enc_data in pdata["encounters"]:
        encounter = Encounter.objects.create(
            patient=patient,
            provider=doctor,
            hospital=hospital,
            source_id=f"ENC-{uuid.uuid4().hex[:8].upper()}",
            encounter_type=enc_data["type"],
            start_date=enc_data["start"],
            end_date=enc_data["end"],
            reason=enc_data["reason"]
        )

        for cond_data in pdata["conditions"]:
            Condition.objects.create(
                patient=patient,
                encounter=encounter,
                source_id=f"COND-{uuid.uuid4().hex[:8].upper()}",
                code=cond_data["code"],
                description=cond_data["description"],
                onset_date=cond_data["onset"]
            )

        for rx_data in pdata["prescriptions"]:
            Prescription.objects.create(
                patient=patient,
                provider=doctor,
                hospital=hospital,
                encounter=encounter,
                source_id=f"RX-{uuid.uuid4().hex[:8].upper()}",
                medication_name=rx_data["name"],
                dosage=rx_data["dosage"],
                status=rx_data["status"],
                start_date=enc_data["start"]
            )

        for obs_data in pdata["observations"]:
            Observation.objects.create(
                patient=patient,
                encounter=encounter,
                source_id=f"OBS-{uuid.uuid4().hex[:8].upper()}",
                test_name=obs_data["name"],
                value=obs_data["value"],
                units=obs_data["units"],
                reference_range=obs_data.get("range", ""),
                status="final",
                date=enc_data["start"]
            )

    for all_data in pdata["allergies"]:
        AllergyRecord.objects.create(
            patient=patient,
            source_id=f"ALL-{uuid.uuid4().hex[:8].upper()}",
            allergen=all_data["allergen"],
            reaction=all_data["reaction"],
            severity=all_data["severity"],
            status="active"
        )

    added_count += 1

print(f"Successfully added {added_count} new patient records.")
print(f"Total patients in database: {Patient.objects.count()}")
