import os
import django
import uuid
import datetime
from django.utils import timezone
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User, Doctor, Hospital
from patients.models import Patient, PatientHealthID
from records.models import Encounter, Condition, Prescription, Observation, AllergyRecord
from consent.models import AccessGrant

doctor = Doctor.objects.filter(source_id="DOC-SMITH-001").first() or Doctor.objects.first()
hospital = Hospital.objects.first()
all_doctors = list(Doctor.objects.all())
hashed_pw = make_password("password123")

MORE_PATIENTS = [
    # ==================== 1. INFECTIOUS & COMMUNICABLE DISEASES (6) ====================
    {
        "first_name": "Kieran", "last_name": "Donnelly", "gender": "M",
        "dob": datetime.date(1986, 3, 14), "blood_group": "O+",
        "address": "142 Cloverfield Way, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Infectious Disease Clinic", "start": datetime.datetime(2026, 3, 22, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 22, 10, 0, tzinfo=datetime.timezone.utc), "reason": "Follow-up on bacterial cellulitis of lower extremity and antibiotic response."}],
        "conditions": [
            {"code": "L03.115", "description": "Acute Bacterial Cellulitis of Right Lower Limb (Staphylococcus aureus)", "onset": datetime.date(2026, 3, 18)},
            {"code": "E11.9", "description": "Type 2 Diabetes Mellitus without Complications", "onset": datetime.date(2022, 7, 10)}
        ],
        "prescriptions": [
            {"name": "Trimethoprim 160 MG / Sulfamethoxazole 800 MG DS Tablet", "dosage": "1 DS tablet twice daily for 10 days", "status": "active"},
            {"name": "Metformin HCl 1000 MG Oral Tablet", "dosage": "1000mg twice daily with meals", "status": "active"}
        ],
        "observations": [
            {"name": "White Blood Cell Count (WBC)", "value": "12.9", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "C-Reactive Protein (CRP)", "value": "28.4", "units": "mg/L", "range": "0.0-3.0"},
            {"name": "Fasting Blood Glucose", "value": "134.0", "units": "mg/dL", "range": "70-99"}
        ],
        "allergies": [{"allergen": "Penicillin G", "reaction": "Pruritic maculopapular rash", "severity": "Moderate"}]
    },
    {
        "first_name": "Yasmine", "last_name": "Haddad", "gender": "F",
        "dob": datetime.date(1994, 8, 9), "blood_group": "A+",
        "address": "388 Olive Tree Ln, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Tropical & Travel Medicine", "start": datetime.datetime(2026, 3, 20, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Enteric fever antimicrobial course completion and blood culture clearance."}],
        "conditions": [
            {"code": "A01.00", "description": "Typhoid Fever (Salmonella enterica serovar Typhi)", "onset": datetime.date(2026, 3, 10)}
        ],
        "prescriptions": [
            {"name": "Azithromycin 500 MG Oral Tablet", "dosage": "500mg once daily for 7 days", "status": "active"},
            {"name": "Oral Electrolyte Rehydration Solution", "dosage": "250mL after each loose stool", "status": "active"}
        ],
        "observations": [
            {"name": "Body Temperature", "value": "99.4", "units": "deg F", "range": "97.0-99.0"},
            {"name": "WBC Count", "value": "5.2", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "ALT (Liver Transaminase)", "value": "46.0", "units": "U/L", "range": "7-56"}
        ],
        "allergies": [{"allergen": "Ciprofloxacin", "reaction": "Achilles tendonitis soreness", "severity": "Moderate"}]
    },
    {
        "first_name": "Benoit", "last_name": "Laurent", "gender": "M",
        "dob": datetime.date(1978, 11, 21), "blood_group": "B+",
        "address": "704 Versailles Ct, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Pulmonary Infectious Disease Clinic", "start": datetime.datetime(2026, 3, 18, 10, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 11, 30, tzinfo=datetime.timezone.utc), "reason": "Atypical Legionella pneumonia recovery and chest radiograph resolution."}],
        "conditions": [
            {"code": "A48.1", "description": "Legionnaires' Disease (Legionella pneumophila Pneumonia)", "onset": datetime.date(2026, 3, 4)}
        ],
        "prescriptions": [
            {"name": "Levofloxacin 750 MG Oral Tablet", "dosage": "750mg once daily for 10 days", "status": "active"}
        ],
        "observations": [
            {"name": "Legionella Urinary Antigen", "value": "Positive", "units": "Qualitative", "range": "Negative"},
            {"name": "Pulse Oximetry (SpO2)", "value": "96.0", "units": "%", "range": "95-100"},
            {"name": "Serum Sodium", "value": "134.0", "units": "mmol/L", "range": "135-145"}
        ],
        "allergies": []
    },
    {
        "first_name": "Farah", "last_name": "Siddiqui", "gender": "F",
        "dob": datetime.date(1990, 5, 17), "blood_group": "AB+",
        "address": "215 Jasmine Way, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Gastroenterology & Infectious Care", "start": datetime.datetime(2026, 3, 19, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Clostridioides difficile colitis targeted fidaxomicin therapy review."}],
        "conditions": [
            {"code": "A04.72", "description": "Enterocolitis due to Clostridioides difficile", "onset": datetime.date(2026, 3, 12)}
        ],
        "prescriptions": [
            {"name": "Fidaxomicin 200 MG Oral Tablet (Dificid)", "dosage": "200mg twice daily for 10 days", "status": "active"},
            {"name": "Saccharomyces boulardii Probiotic 250 MG", "dosage": "1 capsule twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "C. difficile Toxin A/B PCR", "value": "Detected", "units": "Qualitative", "range": "Not Detected"},
            {"name": "WBC Count", "value": "11.6", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "Serum Potassium", "value": "3.8", "units": "mmol/L", "range": "3.5-5.1"}
        ],
        "allergies": [{"allergen": "Clindamycin", "reaction": "Antibiotic-associated colitis trigger", "severity": "High"}]
    },
    {
        "first_name": "Nikolai", "last_name": "Volkov", "gender": "M",
        "dob": datetime.date(1981, 1, 29), "blood_group": "O-",
        "address": "519 Northern Lights Blvd, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Immunology & Viral Suppression Clinic", "start": datetime.datetime(2026, 3, 15, 9, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 15, 10, 30, tzinfo=datetime.timezone.utc), "reason": "Routine biannual viral load and CD4 lymphocyte count surveillance."}],
        "conditions": [
            {"code": "B20", "description": "Chronic Retroviral Infection (Sustained Undetectable Viral Load on ART)", "onset": datetime.date(2020, 6, 1)}
        ],
        "prescriptions": [
            {"name": "Bictegravir 50 MG / Emtricitabine 200 MG / Tenofovir Alafenamide 25 MG (Biktarvy)", "dosage": "1 tablet once daily", "status": "active"}
        ],
        "observations": [
            {"name": "HIV-1 RNA Quantitative PCR", "value": "19.0", "units": "copies/mL", "range": "< 20.0 (Undetectable)"},
            {"name": "CD4+ T-Lymphocyte Count", "value": "740.0", "units": "cells/uL", "range": "500-1500"},
            {"name": "Estimated GFR (eGFR)", "value": "94.0", "units": "mL/min/1.73m2", "range": "> 60.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Paloma", "last_name": "Castillo", "gender": "F",
        "dob": datetime.date(1996, 12, 11), "blood_group": "A-",
        "address": "832 Marigold St, Springfield",
        "category": "Infectious & Communicable Diseases", "prefix": "INF",
        "encounters": [{"type": "Mycology & Pulmonary Infectious Clinic", "start": datetime.datetime(2026, 3, 17, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 17, 14, 0, tzinfo=datetime.timezone.utc), "reason": "Pulmonary Valley Fever (Coccidioidomycosis) antifungal therapy follow-up."}],
        "conditions": [
            {"code": "B38.0", "description": "Acute Pulmonary Coccidioidomycosis (Valley Fever)", "onset": datetime.date(2026, 1, 20)}
        ],
        "prescriptions": [
            {"name": "Fluconazole 400 MG Oral Tablet", "dosage": "400mg once daily for 3 months", "status": "active"}
        ],
        "observations": [
            {"name": "Coccidioides Complement Fixation Titer", "value": "1:4", "units": "Titer", "range": "< 1:2"},
            {"name": "ESR (Sedimentation Rate)", "value": "22.0", "units": "mm/hr", "range": "0-20"},
            {"name": "ALT (Liver Function)", "value": "28.0", "units": "U/L", "range": "7-56"}
        ],
        "allergies": []
    },

    # ==================== 2. CANCERS (ONCOLOGY) (6) ====================
    {
        "first_name": "Leonard", "last_name": "Vance-Sterling", "gender": "M",
        "dob": datetime.date(1954, 6, 18), "blood_group": "A+",
        "address": "901 Heritage Oaks Dr, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Gastrointestinal Oncology Clinic", "start": datetime.datetime(2026, 3, 21, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 21, 11, 30, tzinfo=datetime.timezone.utc), "reason": "Post-Whipple adjuvant modified FOLFIRINOX surveillance and CA 19-9 check."}],
        "conditions": [
            {"code": "C25.0", "description": "Resected Ductal Adenocarcinoma of Head of Pancreas (Stage IIB, Post-Whipple)", "onset": datetime.date(2025, 8, 14)},
            {"code": "K90.3", "description": "Pancreatic Exocrine Insufficiency", "onset": datetime.date(2025, 10, 1)}
        ],
        "prescriptions": [
            {"name": "Pancrelipase 24,000 USP Units Delayed-Release Capsule (Creon)", "dosage": "2 capsules with every meal", "status": "active"},
            {"name": "Ondansetron 8 MG Oral Tablet", "dosage": "8mg every 8 hours PRN nausea", "status": "active"}
        ],
        "observations": [
            {"name": "Carbohydrate Antigen 19-9 (CA 19-9)", "value": "29.0", "units": "U/mL", "range": "< 37.0"},
            {"name": "Hemoglobin A1c (HbA1c)", "value": "6.1", "units": "%", "range": "4.0-5.6"},
            {"name": "Serum Albumin", "value": "3.9", "units": "g/dL", "range": "3.5-5.0"}
        ],
        "allergies": [{"allergen": "Oxaliplatin", "reaction": "Cold-induced peripheral dysesthesia", "severity": "Moderate"}]
    },
    {
        "first_name": "Genevieve", "last_name": "Rousseau", "gender": "F",
        "dob": datetime.date(1960, 2, 12), "blood_group": "O+",
        "address": "418 Chateau Ln, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Genitourinary Oncology Center", "start": datetime.datetime(2026, 3, 19, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 10, 30, tzinfo=datetime.timezone.utc), "reason": "Clear cell renal cell carcinoma targeted TKI + immunotherapy follow-up."}],
        "conditions": [
            {"code": "C64.1", "description": "Clear Cell Renal Cell Carcinoma of Right Kidney (Status Post Partial Nephrectomy)", "onset": datetime.date(2025, 4, 3)}
        ],
        "prescriptions": [
            {"name": "Axitinib 5 MG Oral Tablet (Inlyta)", "dosage": "5mg twice daily", "status": "active"},
            {"name": "Amlodipine Besylate 5 MG Tablet", "dosage": "5mg once daily for TKI-induced BP control", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "66.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Systolic Blood Pressure", "value": "128.0", "units": "mmHg", "range": "90-120"},
            {"name": "Hemoglobin (Hgb)", "value": "12.8", "units": "g/dL", "range": "12.0-16.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Malcolm", "last_name": "Pritchard", "gender": "M",
        "dob": datetime.date(1949, 10, 8), "blood_group": "B-",
        "address": "602 Canterbury Rd, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Urologic Oncology Cystoscopy Suite", "start": datetime.datetime(2026, 3, 16, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 16, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Surveillance cystoscopy and intravesical BCG maintenance for bladder cancer."}],
        "conditions": [
            {"code": "C67.9", "description": "Non-Muscle Invasive Urothelial Carcinoma of Bladder (Stage T1, High Grade)", "onset": datetime.date(2025, 5, 22)}
        ],
        "prescriptions": [
            {"name": "Intravesical BCG Live Immunotherapy", "dosage": "Weekly instillation x 3 weeks maintenance", "status": "active"},
            {"name": "Oxybutynin Chloride ER 10 MG Tablet", "dosage": "10mg once daily for bladder spasms", "status": "active"}
        ],
        "observations": [
            {"name": "Urine Cytology", "value": "Negative for High-Grade Urothelial Carcinoma", "units": "Finding", "range": "Negative"},
            {"name": "Serum Creatinine", "value": "1.08", "units": "mg/dL", "range": "0.7-1.3"}
        ],
        "allergies": []
    },
    {
        "first_name": "Rosalind", "last_name": "Chambers", "gender": "F",
        "dob": datetime.date(1959, 7, 19), "blood_group": "A+",
        "address": "325 Hawthorne Pl, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Gynecologic Oncology Clinic", "start": datetime.datetime(2026, 3, 14, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 14, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Stage IB Endometrioid Endometrial Carcinoma post-hysterectomy surveillance."}],
        "conditions": [
            {"code": "C54.1", "description": "Endometrioid Adenocarcinoma of Endometrium (Stage IB, MMR-Deficient)", "onset": datetime.date(2025, 2, 11)},
            {"code": "E11.9", "description": "Type 2 Diabetes Mellitus", "onset": datetime.date(2020, 9, 1)}
        ],
        "prescriptions": [
            {"name": "Megestrol Acetate 40 MG Oral Tablet", "dosage": "40mg twice daily", "status": "active"},
            {"name": "Metformin ER 750 MG Oral Tablet", "dosage": "750mg twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "CA-125 Tumor Marker", "value": "14.0", "units": "U/mL", "range": "< 35.0"},
            {"name": "Hemoglobin A1c (HbA1c)", "value": "6.4", "units": "%", "range": "4.0-5.6"}
        ],
        "allergies": [{"allergen": "Adhesive Tape", "reaction": "Localized contact erythema", "severity": "Mild"}]
    },
    {
        "first_name": "Alistair", "last_name": "Sinclair", "gender": "M",
        "dob": datetime.date(1951, 4, 2), "blood_group": "O+",
        "address": "741 Edinburgh Way, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Lymphoma & Hematology Clinic", "start": datetime.datetime(2026, 3, 20, 13, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 14, 45, tzinfo=datetime.timezone.utc), "reason": "BTK inhibitor targeted therapy check for Chronic Lymphocytic Leukemia (CLL)."}],
        "conditions": [
            {"code": "C91.10", "description": "Chronic Lymphocytic Leukemia (CLL) of B-Cell Type (IGHV Mutated)", "onset": datetime.date(2024, 9, 15)}
        ],
        "prescriptions": [
            {"name": "Acalabrutinib 100 MG Oral Capsule (Calquence)", "dosage": "100mg every 12 hours", "status": "active"},
            {"name": "Allopurinol 300 MG Oral Tablet", "dosage": "300mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "White Blood Cell Count (WBC)", "value": "8.9", "units": "10*3/uL", "range": "4.5-11.0"},
            {"name": "Hemoglobin (Hgb)", "value": "13.6", "units": "g/dL", "range": "13.5-17.5"},
            {"name": "Platelet Count", "value": "188.0", "units": "10*3/uL", "range": "150-450"}
        ],
        "allergies": []
    },
    {
        "first_name": "Mei-Ling", "last_name": "Zhao", "gender": "F",
        "dob": datetime.date(1964, 9, 28), "blood_group": "B+",
        "address": "109 Lotus Blossom Ct, Springfield",
        "category": "Cancers (Oncology)", "prefix": "ONC",
        "encounters": [{"type": "Hepatobiliary Oncology Clinic", "start": datetime.datetime(2026, 3, 18, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 11, 15, tzinfo=datetime.timezone.utc), "reason": "Post-TACE and immunotherapy surveillance for Hepatocellular Carcinoma."}],
        "conditions": [
            {"code": "C22.0", "description": "Hepatocellular Carcinoma (BCLC Stage A, Status Post TACE)", "onset": datetime.date(2025, 6, 12)}
        ],
        "prescriptions": [
            {"name": "Atezolizumab 1200 MG IV + Bevacizumab", "dosage": "Every 3 weeks infusion protocol", "status": "active"},
            {"name": "Entecavir 0.5 MG Oral Tablet", "dosage": "0.5mg once daily on empty stomach", "status": "active"}
        ],
        "observations": [
            {"name": "Alpha-Fetoprotein (AFP Tumor Marker)", "value": "9.2", "units": "ng/mL", "range": "< 10.0"},
            {"name": "Serum Total Bilirubin", "value": "1.0", "units": "mg/dL", "range": "0.2-1.2"},
            {"name": "Serum Albumin", "value": "4.0", "units": "g/dL", "range": "3.5-5.0"}
        ],
        "allergies": []
    },

    # ==================== 3. RESPIRATORY DISEASES (6) ====================
    {
        "first_name": "Callum", "last_name": "Fraser", "gender": "M",
        "dob": datetime.date(1999, 5, 11), "blood_group": "O+",
        "address": "254 Highland Glen, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Adult Cystic Fibrosis Center", "start": datetime.datetime(2026, 3, 21, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 21, 10, 30, tzinfo=datetime.timezone.utc), "reason": "CFTR triple-modulator therapy (Elexacaftor/Tezacaftor/Ivacaftor) spirometry check."}],
        "conditions": [
            {"code": "E84.0", "description": "Cystic Fibrosis with Pulmonary Manifestations (F508del Homozygous)", "onset": datetime.date(2000, 1, 15)}
        ],
        "prescriptions": [
            {"name": "Elexacaftor/Tezacaftor/Ivacaftor (Trikafta)", "dosage": "2 morning tablets + 1 evening tablet with fat-containing food", "status": "active"},
            {"name": "Dornase Alfa 2.5 MG/2.5ML Nebulizer Solution (Pulmozyme)", "dosage": "1 ampule nebulized once daily", "status": "active"}
        ],
        "observations": [
            {"name": "FEV1 (% Predicted)", "value": "88.0", "units": "%", "range": "> 80.0"},
            {"name": "Sweat Chloride Concentration", "value": "38.0", "units": "mmol/L", "range": "< 60.0 (On CFTR Modulator)"},
            {"name": "Pulse Oximetry (SpO2)", "value": "98.0", "units": "%", "range": "95-100"}
        ],
        "allergies": [{"allergen": "Piperacillin-Tazobactam", "reaction": "Drug fever", "severity": "Moderate"}]
    },
    {
        "first_name": "Nadine", "last_name": "Alvarez", "gender": "F",
        "dob": datetime.date(1971, 3, 27), "blood_group": "A+",
        "address": "680 Sunnyside Blvd, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Occupational & Environmental Pulmonary Clinic", "start": datetime.datetime(2026, 3, 18, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Hypersensitivity Pneumonitis antigen avoidance and pulmonary function test."}],
        "conditions": [
            {"code": "J67.9", "description": "Subacute Hypersensitivity Pneumonitis (Extrinsic Allergic Alveolitis)", "onset": datetime.date(2025, 9, 8)}
        ],
        "prescriptions": [
            {"name": "Budesonide 160 MCG / Formoterol 4.5 MCG Inhaler", "dosage": "2 inhalations twice daily", "status": "active"},
            {"name": "Mycophenolate Mofetil 500 MG Tablet", "dosage": "500mg twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "Forced Vital Capacity (FVC % Predicted)", "value": "82.0", "units": "%", "range": "> 80.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "96.0", "units": "%", "range": "95-100"}
        ],
        "allergies": [{"allergen": "Avian Feather / Mold Spores", "reaction": "Hypersensitivity alveolitis trigger", "severity": "High"}]
    },
    {
        "first_name": "Tyson", "last_name": "Miller", "gender": "M",
        "dob": datetime.date(1962, 12, 1), "blood_group": "B+",
        "address": "495 Timberline Rd, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Pulmonary Genetics & COPD Clinic", "start": datetime.datetime(2026, 3, 15, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 15, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Alpha-1 Antitrypsin Deficiency (PiZZ) augmentation therapy & spirometry."}],
        "conditions": [
            {"code": "E88.01", "description": "Alpha-1-Antitrypsin Deficiency with Panlobular Emphysema (PiZZ)", "onset": datetime.date(2023, 4, 19)},
            {"code": "J43.9", "description": "Emphysema", "onset": datetime.date(2023, 4, 19)}
        ],
        "prescriptions": [
            {"name": "Alpha-1-Proteinase Inhibitor Human (Prolastin-C)", "dosage": "60mg/kg IV infusion once weekly", "status": "active"},
            {"name": "Umeclidinium 62.5 MCG / Vilanterol 25 MCG Inhaler (Anoro)", "dosage": "1 inhalation once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Serum Alpha-1 Antitrypsin Level", "value": "118.0", "units": "mg/dL", "range": "90-200 (Augmented)"},
            {"name": "FEV1 (% Predicted)", "value": "68.0", "units": "%", "range": "> 80.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "94.0", "units": "%", "range": "95-100"}
        ],
        "allergies": []
    },
    {
        "first_name": "Kendra", "last_name": "Washington", "gender": "F",
        "dob": datetime.date(1984, 7, 23), "blood_group": "O-",
        "address": "112 Magnolia Park, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Pleural & Autoimmune Lung Clinic", "start": datetime.datetime(2026, 3, 19, 15, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 16, 30, tzinfo=datetime.timezone.utc), "reason": "Resolved recurrent serositis / pleural effusion follow-up ultrasound."}],
        "conditions": [
            {"code": "J90", "description": "Autoimmune Exudative Pleural Effusion (Resolved on Colchicine)", "onset": datetime.date(2025, 11, 30)}
        ],
        "prescriptions": [
            {"name": "Colchicine 0.6 MG Oral Tablet", "dosage": "0.6mg twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "Pulse Oximetry (SpO2)", "value": "98.0", "units": "%", "range": "95-100"},
            {"name": "C-Reactive Protein (CRP)", "value": "1.9", "units": "mg/L", "range": "0.0-3.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Soren", "last_name": "Lindholm", "gender": "M",
        "dob": datetime.date(1974, 9, 14), "blood_group": "A-",
        "address": "876 Fjord View Ln, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Allergy & Pulmonary Mycology Clinic", "start": datetime.datetime(2026, 3, 13, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 13, 11, 0, tzinfo=datetime.timezone.utc), "reason": "Allergic Bronchopulmonary Aspergillosis (ABPA) total IgE and inhaler review."}],
        "conditions": [
            {"code": "B44.81", "description": "Allergic Bronchopulmonary Aspergillosis (ABPA)", "onset": datetime.date(2025, 5, 10)},
            {"code": "J45.40", "description": "Moderate Persistent Asthma", "onset": datetime.date(2018, 2, 1)}
        ],
        "prescriptions": [
            {"name": "Itraconazole 100 MG Oral Capsule", "dosage": "200mg twice daily with meal", "status": "active"},
            {"name": "Mometasone 200 MCG / Formoterol 5 MCG Inhaler (Dulera)", "dosage": "2 inhalations twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "Total Serum IgE", "value": "410.0", "units": "IU/mL", "range": "< 100.0 (Declining >50% on therapy)"},
            {"name": "Absolute Eosinophil Count", "value": "290.0", "units": "cells/uL", "range": "0-450"},
            {"name": "Pulse Oximetry (SpO2)", "value": "97.0", "units": "%", "range": "95-100"}
        ],
        "allergies": [{"allergen": "Aspergillus fumigatus", "reaction": "Bronchospasm and mucus plugging", "severity": "High"}]
    },
    {
        "first_name": "Bianca", "last_name": "Moretti", "gender": "F",
        "dob": datetime.date(1980, 4, 8), "blood_group": "O+",
        "address": "339 Tuscany Dr, Springfield",
        "category": "Respiratory Diseases", "prefix": "RESP",
        "encounters": [{"type": "Post-PE Pulmonary Vascular Clinic", "start": datetime.datetime(2026, 3, 17, 9, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 17, 10, 0, tzinfo=datetime.timezone.utc), "reason": "Chronic Thromboembolic Pulmonary Hypertension (CTEPH) riociguat titration."}],
        "conditions": [
            {"code": "I27.24", "description": "Chronic Thromboembolic Pulmonary Hypertension (CTEPH)", "onset": datetime.date(2025, 3, 18)}
        ],
        "prescriptions": [
            {"name": "Riociguat 2 MG Oral Tablet (Adempas)", "dosage": "2mg three times daily", "status": "active"},
            {"name": "Apixaban 5 MG Oral Tablet (Eliquis)", "dosage": "5mg twice daily lifelong anticoagulation", "status": "active"}
        ],
        "observations": [
            {"name": "NT-proBNP", "value": "195.0", "units": "pg/mL", "range": "< 300.0"},
            {"name": "Pulse Oximetry (SpO2)", "value": "96.0", "units": "%", "range": "95-100"}
        ],
        "allergies": []
    },

    # ==================== 4. CARDIOVASCULAR & HEART DISEASES (6) ====================
    {
        "first_name": "Dominic", "last_name": "Russo", "gender": "M",
        "dob": datetime.date(1965, 11, 3), "blood_group": "A+",
        "address": "411 Verona Ter, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Heart Failure & Cardiomyopathy Clinic", "start": datetime.datetime(2026, 3, 22, 10, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 22, 11, 30, tzinfo=datetime.timezone.utc), "reason": "Non-ischemic Dilated Cardiomyopathy quadruple GDMT optimization."}],
        "conditions": [
            {"code": "I42.0", "description": "Dilated Cardiomyopathy (Recovered LVEF 48% on GDMT)", "onset": datetime.date(2024, 7, 15)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2021, 2, 10)}
        ],
        "prescriptions": [
            {"name": "Sacubitril 49 MG / Valsartan 51 MG Tablet (Entresto)", "dosage": "1 tablet twice daily", "status": "active"},
            {"name": "Carvedilol 25 MG Oral Tablet", "dosage": "25mg twice daily", "status": "active"},
            {"name": "Dapagliflozin 10 MG Oral Tablet (Farxiga)", "dosage": "10mg once daily", "status": "active"},
            {"name": "Eplerenone 25 MG Oral Tablet", "dosage": "25mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Left Ventricular Ejection Fraction (LVEF)", "value": "48.0", "units": "%", "range": "55-70"},
            {"name": "NT-proBNP", "value": "210.0", "units": "pg/mL", "range": "< 300.0"},
            {"name": "Systolic Blood Pressure", "value": "116.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Lisinopril", "reaction": "Dry ACE-inhibitor cough", "severity": "Moderate"}]
    },
    {
        "first_name": "Sylvia", "last_name": "Pendleton", "gender": "F",
        "dob": datetime.date(1953, 8, 19), "blood_group": "O+",
        "address": "920 Waverly Pl, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Cardiac Device & Electrophysiology Clinic", "start": datetime.datetime(2026, 3, 18, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 15, 0, tzinfo=datetime.timezone.utc), "reason": "Dual-chamber permanent pacemaker interrogation for Sick Sinus Syndrome."}],
        "conditions": [
            {"code": "I49.5", "description": "Sick Sinus Syndrome (Tachy-Brady Syndrome, Dual-Chamber Pacemaker In Situ)", "onset": datetime.date(2024, 11, 2)},
            {"code": "I48.0", "description": "Paroxysmal Atrial Fibrillation", "onset": datetime.date(2024, 11, 2)}
        ],
        "prescriptions": [
            {"name": "Apixaban 5 MG Oral Tablet (Eliquis)", "dosage": "5mg twice daily", "status": "active"},
            {"name": "Sotalol HCl 80 MG Oral Tablet", "dosage": "80mg twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "Pacemaker Battery Longevity", "value": "9.4", "units": "years", "range": "> 1.0"},
            {"name": "Atrial Pacing Burden", "value": "64.0", "units": "%", "range": "0-100"},
            {"name": "Heart Rate", "value": "65.0", "units": "bpm", "range": "60-100"}
        ],
        "allergies": []
    },
    {
        "first_name": "Cedric", "last_name": "Bellingham", "gender": "M",
        "dob": datetime.date(1958, 1, 26), "blood_group": "B+",
        "address": "615 Mayfair Ln, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Aortic Center & Vascular Surgery", "start": datetime.datetime(2026, 3, 16, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 16, 11, 0, tzinfo=datetime.timezone.utc), "reason": "6-month duplex ultrasound surveillance of infrarenal Abdominal Aortic Aneurysm (4.1 cm)."}],
        "conditions": [
            {"code": "I71.4", "description": "Abdominal Aortic Aneurysm, Without Rupture (4.1 cm, Stable Surveillance)", "onset": datetime.date(2024, 5, 14)},
            {"code": "I10", "description": "Essential Hypertension", "onset": datetime.date(2016, 3, 1)}
        ],
        "prescriptions": [
            {"name": "Nebivolol 5 MG Oral Tablet (Bystolic)", "dosage": "5mg once daily", "status": "active"},
            {"name": "Atorvastatin Calcium 40 MG Tablet", "dosage": "40mg once daily", "status": "active"},
            {"name": "Telmisartan 40 MG Oral Tablet", "dosage": "40mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Infrarenal Aortic Diameter (Ultrasound)", "value": "4.1", "units": "cm", "range": "< 5.5 (Surgical Threshold)"},
            {"name": "Systolic Blood Pressure", "value": "118.0", "units": "mmHg", "range": "90-120"},
            {"name": "LDL Cholesterol", "value": "71.0", "units": "mg/dL", "range": "< 70.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Anastasia", "last_name": "Morozova", "gender": "F",
        "dob": datetime.date(1985, 6, 12), "blood_group": "A-",
        "address": "208 Birchwood Cir, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Pericardial Disease Center", "start": datetime.datetime(2026, 3, 14, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 14, 14, 0, tzinfo=datetime.timezone.utc), "reason": "Recurrent Idiopathic Pericarditis IL-1 trap therapy & CRP check."}],
        "conditions": [
            {"code": "I30.1", "description": "Recurrent Idiopathic Pericarditis (In Clinical Remission)", "onset": datetime.date(2025, 7, 19)}
        ],
        "prescriptions": [
            {"name": "Colchicine 0.6 MG Oral Tablet", "dosage": "0.6mg once daily", "status": "active"},
            {"name": "Rilonacept 160 MG Subcutaneous Weekly (Arcalyst)", "dosage": "160mg SC once weekly", "status": "active"}
        ],
        "observations": [
            {"name": "High-Sensitivity CRP (hs-CRP)", "value": "1.1", "units": "mg/L", "range": "< 3.0"},
            {"name": "Heart Rate", "value": "70.0", "units": "bpm", "range": "60-100"}
        ],
        "allergies": [{"allergen": "Indomethacin", "reaction": "Gastric dyspepsia", "severity": "Moderate"}]
    },
    {
        "first_name": "Terrence", "last_name": "Bradshaw", "gender": "M",
        "dob": datetime.date(1970, 10, 17), "blood_group": "O-",
        "address": "509 Liberty Bell Rd, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Valvular Heart Clinic", "start": datetime.datetime(2026, 3, 20, 11, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 12, 30, tzinfo=datetime.timezone.utc), "reason": "Post-robotic mitral valve repair echocardiogram and beta-blocker check."}],
        "conditions": [
            {"code": "I34.1", "description": "Mitral Valve Prolapse with Status Post Mitral Annuloplasty Repair", "onset": datetime.date(2024, 12, 5)}
        ],
        "prescriptions": [
            {"name": "Metoprolol Tartrate 25 MG Oral Tablet", "dosage": "25mg twice daily", "status": "active"},
            {"name": "Aspirin 81 MG Enteric Coated Tablet", "dosage": "81mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Residual Mitral Regurgitation (Echo)", "value": "Trace / None", "units": "Grade", "range": "None"},
            {"name": "Left Ventricular Ejection Fraction (LVEF)", "value": "62.0", "units": "%", "range": "55-70"},
            {"name": "Systolic Blood Pressure", "value": "120.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": []
    },
    {
        "first_name": "Lydia", "last_name": "Kavanagh", "gender": "F",
        "dob": datetime.date(1992, 4, 29), "blood_group": "AB+",
        "address": "177 Clover Hill Dr, Springfield",
        "category": "Cardiovascular & Heart Diseases", "prefix": "CARD",
        "encounters": [{"type": "Autonomic & Electrophysiology Clinic", "start": datetime.datetime(2026, 3, 19, 10, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 11, 0, tzinfo=datetime.timezone.utc), "reason": "Inappropriate Sinus Tachycardia & POTS ivabradine rate control evaluation."}],
        "conditions": [
            {"code": "I47.1", "description": "Inappropriate Sinus Tachycardia with Orthostatic Intolerance", "onset": datetime.date(2025, 4, 10)}
        ],
        "prescriptions": [
            {"name": "Ivabradine 5 MG Oral Tablet (Corlanor)", "dosage": "5mg twice daily with meals", "status": "active"},
            {"name": "Sodium Chloride 1000 MG Oral Tablet", "dosage": "1g twice daily with water", "status": "active"}
        ],
        "observations": [
            {"name": "Resting Heart Rate", "value": "74.0", "units": "bpm", "range": "60-100"},
            {"name": "Systolic Blood Pressure", "value": "114.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Propranolol", "reaction": "Excessive fatigue and hypotension", "severity": "Moderate"}]
    },

    # ==================== 5. KIDNEY DISEASES (6) ====================
    {
        "first_name": "Harlan", "last_name": "Mercer", "gender": "M",
        "dob": datetime.date(1968, 2, 7), "blood_group": "O+",
        "address": "812 Clearwater Ln, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Glomerular Disease & Nephrology Clinic", "start": datetime.datetime(2026, 3, 21, 13, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 21, 14, 0, tzinfo=datetime.timezone.utc), "reason": "Focal Segmental Glomerulosclerosis (FSGS) SGLT2i + dual endothelin/ARB check."}],
        "conditions": [
            {"code": "N04.1", "description": "Focal and Segmental Glomerulosclerosis (FSGS) with Sub-Nephrotic Proteinuria", "onset": datetime.date(2024, 10, 5)},
            {"code": "N18.31", "description": "Chronic Kidney Disease, Stage 3a", "onset": datetime.date(2025, 1, 15)}
        ],
        "prescriptions": [
            {"name": "Sparsentan 400 MG Oral Tablet (Filspari)", "dosage": "400mg once daily", "status": "active"},
            {"name": "Dapagliflozin 10 MG Oral Tablet (Farxiga)", "dosage": "10mg once daily", "status": "active"},
            {"name": "Atorvastatin 20 MG Oral Tablet", "dosage": "20mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "54.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.42", "units": "mg/dL", "range": "0.7-1.3"},
            {"name": "Urine Protein-to-Creatinine Ratio (UPCR)", "value": "490.0", "units": "mg/g", "range": "< 150.0"}
        ],
        "allergies": [{"allergen": "Naproxen / NSAIDs", "reaction": "Acute kidney injury risk", "severity": "High"}]
    },
    {
        "first_name": "Clarissa", "last_name": "Whitmore", "gender": "F",
        "dob": datetime.date(1976, 9, 15), "blood_group": "A+",
        "address": "304 Brookside Way, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Metabolic Acidosis & Tubulointerstitial Renal Clinic", "start": datetime.datetime(2026, 3, 18, 9, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 18, 10, 30, tzinfo=datetime.timezone.utc), "reason": "Distal Renal Tubular Acidosis (Type 1 RTA) alkali therapy and potassium check."}],
        "conditions": [
            {"code": "N25.89", "description": "Distal Renal Tubular Acidosis (Type 1 RTA) with Nephrocalcinosis Prevention", "onset": datetime.date(2023, 8, 12)}
        ],
        "prescriptions": [
            {"name": "Potassium Citrate ER 15 MEQ (1620 MG) Tablet", "dosage": "2 tablets twice daily with meals", "status": "active"},
            {"name": "Sodium Bicarbonate 650 MG Oral Tablet", "dosage": "650mg twice daily", "status": "active"}
        ],
        "observations": [
            {"name": "Serum Bicarbonate (HCO3)", "value": "24.0", "units": "mmol/L", "range": "22-29"},
            {"name": "Serum Potassium", "value": "4.2", "units": "mmol/L", "range": "3.5-5.1"},
            {"name": "Estimated GFR (eGFR)", "value": "82.0", "units": "mL/min/1.73m2", "range": "> 60.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Bram", "last_name": "VanDerBeek", "gender": "M",
        "dob": datetime.date(1995, 5, 22), "blood_group": "B-",
        "address": "618 Windmill Ct, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Adult Minimal Change & Glomerular Clinic", "start": datetime.datetime(2026, 3, 15, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 15, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Minimal Change Disease complete remission check post-rituximab maintenance."}],
        "conditions": [
            {"code": "N04.0", "description": "Minimal Change Nephrotic Syndrome (Sustained Complete Remission)", "onset": datetime.date(2025, 2, 1)}
        ],
        "prescriptions": [
            {"name": "Lisinopril 10 MG Oral Tablet", "dosage": "10mg once daily", "status": "active"},
            {"name": "Cholecalciferol (Vitamin D3) 2000 IU", "dosage": "Once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Urine Albumin-to-Creatinine Ratio (UACR)", "value": "18.0", "units": "mg/g", "range": "< 30.0 (Complete Remission)"},
            {"name": "Serum Albumin", "value": "4.3", "units": "g/dL", "range": "3.5-5.0"},
            {"name": "Estimated GFR (eGFR)", "value": "98.0", "units": "mL/min/1.73m2", "range": "> 60.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Estelle", "last_name": "Beaumont", "gender": "F",
        "dob": datetime.date(1956, 12, 19), "blood_group": "O-",
        "address": "447 Normandy Dr, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Renovascular & Hypertension Nephrology Clinic", "start": datetime.datetime(2026, 3, 19, 14, 30, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 19, 15, 30, tzinfo=datetime.timezone.utc), "reason": "Fibromuscular Dysplasia post-renal angioplasty blood pressure and eGFR check."}],
        "conditions": [
            {"code": "I77.3", "description": "Renal Artery Fibromuscular Dysplasia (Status Post Balloon Angioplasty)", "onset": datetime.date(2024, 11, 20)},
            {"code": "N18.31", "description": "Chronic Kidney Disease, Stage 3a", "onset": datetime.date(2024, 11, 20)}
        ],
        "prescriptions": [
            {"name": "Candesartan Cilexetil 16 MG Oral Tablet", "dosage": "16mg once daily", "status": "active"},
            {"name": "Aspirin 81 MG Enteric Coated Tablet", "dosage": "81mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "58.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.12", "units": "mg/dL", "range": "0.6-1.2"},
            {"name": "Systolic Blood Pressure", "value": "124.0", "units": "mmHg", "range": "90-120"}
        ],
        "allergies": [{"allergen": "Gadolinium / Iodinated Contrast", "reaction": "Contrast-induced nephropathy precaution", "severity": "Moderate"}]
    },
    {
        "first_name": "Gideon", "last_name": "Osei", "gender": "M",
        "dob": datetime.date(1989, 7, 4), "blood_group": "B+",
        "address": "522 Gold Coast Ave, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Hereditary Nephrology & Genetics Clinic", "start": datetime.datetime(2026, 3, 17, 11, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 17, 12, 0, tzinfo=datetime.timezone.utc), "reason": "Alport Syndrome COL4A5 nephroprotective RAAS + SGLT2 blockade follow-up."}],
        "conditions": [
            {"code": "Q87.81", "description": "Alport Syndrome (Hereditary Nephritis with Sensorineural Hearing Monitoring)", "onset": datetime.date(2021, 5, 10)},
            {"code": "N18.2", "description": "Chronic Kidney Disease, Stage 2", "onset": datetime.date(2023, 3, 1)}
        ],
        "prescriptions": [
            {"name": "Ramipril 10 MG Oral Capsule", "dosage": "10mg once daily", "status": "active"},
            {"name": "Empagliflozin 10 MG Oral Tablet (Jardiance)", "dosage": "10mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "74.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.16", "units": "mg/dL", "range": "0.7-1.3"},
            {"name": "Urine Albumin-to-Creatinine Ratio (UACR)", "value": "210.0", "units": "mg/g", "range": "< 30.0"}
        ],
        "allergies": []
    },
    {
        "first_name": "Vivienne", "last_name": "StClair", "gender": "F",
        "dob": datetime.date(1961, 10, 31), "blood_group": "A+",
        "address": "980 Magnolia Estates, Springfield",
        "category": "Kidney Diseases", "prefix": "REN",
        "encounters": [{"type": "Chronic Interstitial Nephritis & Anemia Clinic", "start": datetime.datetime(2026, 3, 20, 14, 0, tzinfo=datetime.timezone.utc), "end": datetime.datetime(2026, 3, 20, 15, 0, tzinfo=datetime.timezone.utc), "reason": "CKD Stage 3b renal anemia HIF-PHI / iron optimization and phosphorus check."}],
        "conditions": [
            {"code": "N18.32", "description": "Chronic Kidney Disease, Stage 3b (Chronic Tubulointerstitial Nephritis)", "onset": datetime.date(2023, 11, 14)},
            {"code": "D63.1", "description": "Anemia in Chronic Kidney Disease", "onset": datetime.date(2024, 6, 1)}
        ],
        "prescriptions": [
            {"name": "Ferric Citrate 210 MG Ferric Iron Oral Tablet (Auryxia)", "dosage": "2 tablets three times daily with meals", "status": "active"},
            {"name": "Darbepoetin Alfa 40 MCG Subcutaneous Prefilled Syringe", "dosage": "40mcg SC every 4 weeks", "status": "active"},
            {"name": "Amlodipine 5 MG Oral Tablet", "dosage": "5mg once daily", "status": "active"}
        ],
        "observations": [
            {"name": "Estimated GFR (eGFR)", "value": "39.0", "units": "mL/min/1.73m2", "range": "> 60.0"},
            {"name": "Serum Creatinine", "value": "1.64", "units": "mg/dL", "range": "0.6-1.2"},
            {"name": "Hemoglobin (Hgb)", "value": "11.4", "units": "g/dL", "range": "12.0-16.0"},
            {"name": "Serum ferritin", "value": "240.0", "units": "ng/mL", "range": "100-500"}
        ],
        "allergies": [{"allergen": "Ketorolac / NSAIDs", "reaction": "Interstitial nephritis trigger", "severity": "Critical"}]
    }
]

added_count = 0
for idx, pdata in enumerate(MORE_PATIENTS):
    fname = pdata["first_name"]
    lname = pdata["last_name"]
    username = f"{fname.lower()}_{lname.lower().replace('-', '_')}"

    if Patient.objects.filter(first_name__iexact=fname, last_name__iexact=lname).exists():
        continue

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.com",
            "role": "patient",
            "first_name": fname,
            "last_name": lname,
            "password": hashed_pw
        }
    )

    source_id = f"PAT-{pdata['prefix']}-{201 + idx}"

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

    AccessGrant.objects.create(
        patient=patient,
        doctor=doctor,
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
