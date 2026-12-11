# MediLink EHR — Comprehensive Project Documentation

**MediLink** is a full-stack Electronic Health Record (EHR) Interoperability, Patient Consent Governance, and AI Clinical Intelligence platform built with **React (Vite) + Tailwind CSS**, **Django REST Framework**, and **FastAPI (AI & Secure RAG Engine)**.

---

## 1. System Architecture Overview

```mermaid
flowchart LR
    subgraph Frontend["Frontend Portal (React 19 + Vite :5173)"]
        DocUI["Doctor Portal\n(Dashboard, Spotlight Registry,\nClinical Chart, Consents)"]
        PatUI["Patient Portal\n(Health Records, AI Review,\nSecure RAG, Lab Analyzer)"]
        NavUI["GooeyNav Capsule Bar\n& SpotlightCard UI"]
    end

    subgraph Backend["Core EHR Backend (Django REST :8000)"]
        Auth["JWT Auth & RBAC\n(SimpleJWT)"]
        PatientsAPI["Patients & Universal\nHealth ID + QR"]
        RecordsAPI["Clinical Records & HL7\nFHIR R4 Bundle Export"]
        ConsentAPI["Granular Consent Engine\n& Tamper-Evident Audit"]
        SQLite[("SQLite3 Database\n(80 Categorized Patients)")]
    end

    subgraph AIEngine["AI Clinical Microservice (FastAPI :8002)"]
        Rules["Clinical Decision Support\n& Differential Diagnosis"]
        RAG["Secure RAG Engine\n(BM25 + SHA-256 Hashing)"]
        ReportAI["Medical Lab Report\nOCR & Biomarker Parser"]
        Prognosis["Organ-System Review &\nPrognostic Risk Predictor"]
    end

    DocUI <-->|"REST + JWT"| Backend
    PatUI <-->|"REST + JWT"| Backend
    Backend <--> SQLite
    Backend <-->|"Internal HTTP Proxy"| AIEngine
```

---

## 2. Technology Stack

| Layer | Technology | Role & Responsibilities |
| :--- | :--- | :--- |
| **Frontend** | React 19, Vite 8, React Router v7, Tailwind CSS, Lucide Icons, Axios | Responsive Doctor & Patient portals, interactive `GooeyNav` capsule navigation, `SpotlightCard` patient registry, real-time consent & chart workflows. |
| **Backend API** | Python, Django 5.2, Django REST Framework, SimpleJWT, `qrcode`, `Pillow` | Role-based authentication, patient & hospital registry, clinical records CRUD, HL7 FHIR R4 bundle serialization, consent lifecycle management, and audit logging. |
| **AI Microservice** | FastAPI, Uvicorn, Pydantic, PyPDF, PyTesseract, Cryptographic SHA-256 | Differential diagnosis (`DISEASE_KNOWLEDGE_BASE`), Secure RAG over isolated patient records, biomarker regex extraction, and multi-system prognostic risk scoring. |
| **Database** | SQLite3 (`db.sqlite3`) | Relational storage for Users, Hospitals, Doctors, **80 Patients** (across 5 major disease categories), Encounters, Conditions, Prescriptions, Observations, Allergies, Access Grants, and Audit Logs. |

---

## 3. Core Modules & Features

### 3.1 Doctor Portal
1. **Clinical Dashboard (`frontend/src/pages/doctor/DoctorDashboard.jsx`)**
   - **Dynamic Active Patients Metric**: Automatically reflects the live count of registered clinical patients (**80 patients**).
   - **Universal Health ID / Patient Lookup**: Instant lookup by **UUID Health ID**, **Source ID** (e.g., `PAT-CARD-116`), **Name**, or **Primary Condition** with one-click chart access or consent request.
   - **Cohort Distribution**: Visual breakdown across the 5 clinical disease categories.
2. **Patient Disease Registry (`frontend/src/pages/doctor/DoctorPatients.jsx` & `SpotlightCard.jsx`)**
   - **5 Clinical Disease Categories** (16 patients per category, **80 total**):
     - *Infectious & Communicable Diseases*
     - *Cancers (Oncology)*
     - *Respiratory Diseases*
     - *Cardiovascular & Heart Diseases*
     - *Kidney Diseases (Renal)*
   - **Interactive `<SpotlightCard>` Grid**: Cursor-tracking radial spotlight (`spotlightSize={240}`, `borderGlow={0.6}`, `proximity={80}`, `flare`) displaying patient initials, Source ID, Universal Health ID (`HID`), Access State badge (`APPROVED`, `PENDING`, `NO_ACCESS`), Primary Clinical Condition, vital demographics (`Age`, `Gender`, `Blood Group`, `DOB`), record counts (`Conditions`, `Active Rx`, `Visits`), `Last Encounter`, `Address`, and `Allergies`.
   - **Doctor Access Authorization Modal**: Request scoped access (`full`, `encounters`, `conditions`, `prescriptions`, `labs`) with instant demo simulation buttons (**Patient: Accept Access** / **Patient: Deny Access**).
3. **Patient Clinical Chart (`frontend/src/pages/doctor/PatientDetails.jsx`)**
   - **Multi-Tab Clinical Chart**: Overview, AI Differential Diagnosis Assistant, Clinical Timeline, Lab Observations, Medications, and Document OCR Upload.
   - **`+ Add Clinical Entry` Modal**: Add new **Conditions/Diagnoses (ICD-10)**, **Prescriptions**, **Clinical Encounters**, or **Allergies** directly to the patient's chart.
   - **`HL7 FHIR R4 Bundle` Export**: Downloads a standards-compliant HL7 FHIR R4 JSON bundle (`Patient`, `Condition`, `MedicationRequest`, `Observation`, `Encounter`) for cross-hospital interoperability.
   - **Emergency Break-Glass Override**: Logged emergency access mechanism for critical care situations when prior consent is unavailable.
4. **Access Requests & Audit Governance (`frontend/src/pages/doctor/Consents.jsx`)**
   - Live summary counters (**Total Requests**, **Approved & Active**, **Pending Patient Action**, **Revoked / Expired**), status filters, search bar, and immutable clinical access audit logs.
5. **Doctor Profile (`frontend/src/pages/doctor/DoctorProfile.jsx`)**
   - Displays & updates physician credentials, specialty, license number, department, hospital affiliation, bio, and years of experience.

---

### 3.2 Patient Portal (`frontend/src/pages/patient/PatientPortal.jsx`)
1. **Digital Health ID & Emergency QR Code**
   - Every patient is assigned a unique UUID `PatientHealthID` and a downloadable QR code (`/api/patients/health-id/qr/`) for emergency first responders.
2. **Health Records & Vitals Overview**
   - Chronological view of hospital visits, lab results with reference ranges, active medications, and documented allergies.
3. **AI Record Review & Prognostic Risk Predictor**
   - Organ-system health scoring (**Cardiovascular**, **Metabolic & Glycemic**, **Renal & Kidney**, **Pharmacotherapy Safety**), overall **Wellness Score**, and 12–36 month prognostic risk predictions with preventive action plans.
4. **Secure RAG (Retrieval-Augmented Generation) & Self-Service Record Entry**
   - **Why RAG is used**: Eliminates medical hallucinations by grounding every answer strictly in the patient's own database records, attaches **SHA-256 cryptographic integrity hashes** (`SHA256:...`) and source citations (`cond-0`, `med-1`, `obs-2`) to every retrieved chunk, enforces strict UUID tenant isolation (`RESTRICTED-PHI`), and reflects newly added records immediately without model retraining.
5. **Medical Lab Report Upload & Biomarker Analyzer**
   - Parses uploaded PDF/text/image lab reports to extract 15+ clinical biomarkers (HbA1c, Fasting Glucose, Systolic BP, Creatinine, eGFR, LDL/HDL/Total Cholesterol, Triglycerides, WBC, Hemoglobin, Platelets, TSH, CRP, SpO2), flags abnormal values (`HIGH`/`LOW`/`NORMAL`), classifies disease category, and generates actionable recommendations.
6. **Granular Data Sharing & Consent Control**
   - Patients receive real-time prompts when a doctor requests chart access and can **Approve (Give Access)**, **Deny**, or **Revoke** permissions at any time.
7. **Audit Trail & AI Health Assistant**
   - Complete transparency log showing every doctor who viewed or modified the chart, plus an interactive context-aware clinical chat assistant.

---

## 4. Database Schema & Models

| Django App | Model | Key Fields | Description |
| :--- | :--- | :--- | :--- |
| **`users`** | `User` | `id (UUID)`, `username`, `role` (`patient` / `doctor` / `admin`) | Custom UUID user model supporting role-based access control. |
| **`users`** | `Hospital` | `id (UUID)`, `name`, `location`, `api_endpoint` | Healthcare institution registry. |
| **`users`** | `Doctor` | `user`, `hospital`, `source_id`, `specialization`, `license_number`, `department`, `experience_years` | Physician profile and clinical credentials. |
| **`patients`** | `Patient` | `id (UUID)`, `user`, `source_id`, `first_name`, `last_name`, `dob`, `gender`, `blood_group`, `address`, `primary_hospital` | Core patient demographic model (80 seeded patients). |
| **`patients`** | `PatientHealthID` | `health_id (UUID)`, `patient`, `created_at` | Universal Health Identifier for cross-hospital lookup & QR generation. |
| **`records`** | `Encounter` | `patient`, `provider`, `hospital`, `encounter_type`, `start_date`, `end_date`, `reason` | Outpatient, inpatient, emergency, and specialty clinical visits. |
| **`records`** | `Condition` | `patient`, `encounter`, `code (ICD-10)`, `description`, `onset_date` | Diagnosed clinical conditions and chronic diseases. |
| **`records`** | `Prescription` | `patient`, `provider`, `medication_name`, `dosage`, `status`, `start_date` | Active and historical medication orders. |
| **`records`** | `Observation` | `patient`, `encounter`, `test_name`, `value`, `units`, `reference_range`, `date` | Laboratory panels, biomarkers, and vital signs. |
| **`records`** | `AllergyRecord` | `patient`, `allergen`, `reaction`, `severity`, `status` | Documented drug, food, and environmental allergies. |
| **`consent`** | `AccessGrant` | `patient`, `doctor`, `hospital`, `scope (JSON)`, `purpose`, `status`, `expiry_date`, `is_emergency` | Patient-controlled data sharing grants (`pending`, `approved`, `revoked`). |
| **`audit`** | `AuditLog` | `actor_user`, `patient`, `action`, `resource`, `timestamp`, `details` | Immutable compliance trail of all record views, exports, and consent changes. |

---

## 5. Key API Endpoints

### 5.1 Backend REST API (`http://127.0.0.1:8000/api/`)
- **Authentication & Profile**
  - `POST /api/token/` — Obtain JWT `access` & `refresh` token pair.
  - `POST /api/token/refresh/` — Refresh access token automatically (handled by `frontend/src/api.js`).
  - `GET /api/me/` — Current authenticated user profile & role metadata.
  - `GET/PUT /api/doctor/profile/` — Retrieve or update physician profile.
- **Patients & Interoperability**
  - `GET /api/patients/` & `GET /api/patients/<uuid>/` — Returns `PatientMinimalSerializer` (minimal identification only) to doctors without active consent, and `PatientSerializer` (full demographics & summary counts) only when authorized.
  - `POST /api/patients/health-id/resolve/` — Resolve patient minimal identity from Health ID.
  - `GET /api/patients/health-id/qr/` — Generate Health ID QR code image for the authenticated patient.
  - `POST /api/patients/<uuid>/observations/confirm/` — Doctor confirms OCR-extracted lab values and saves `Observation` records.
  - `GET /api/fhir/Patient/<uuid>/$everything/` (and `/fhir/Patient/<uuid>/$everything/`) — Export consented patient chart as an **HL7 FHIR R4 Bundle** (`Patient`, `Encounter`, `Condition`, `Observation`, `MedicationRequest`, `AllergyIntolerance`).
  - `POST /api/fhir/Bundle/` (and `/fhir/Bundle/`) — Atomic FHIR R4 Bundle import (restricted to verified doctors/admins; rejects unverified name+DOB merges and resolves out-of-order Encounter references).
- **Consent & Audit Governance**
  - `GET /api/consents/` — List access grants scoped to the authenticated doctor or patient.
  - `POST /api/consents/request/` — Doctor requests scoped access (validated against `ALLOWED_SCOPES`).
  - `POST /api/consents/<uuid>/approve/` | `POST /api/consents/<uuid>/reject/` | `POST /api/consents/<uuid>/revoke/` — Owning patient approves (with expiry), rejects, or revokes access (revoking all active grants for that doctor-patient pair).
  - `POST /api/consents/emergency-access/` — 30-minute time-bound Emergency QR Access (`emergency_summary` only; requires justification, notifies patient, logs to `AuditLog`).
  - `GET /api/audit/` — Retrieve role-scoped audit logs (application-level immutability on `AuditLog`).

### 5.2 AI Clinical Engine API (`http://127.0.0.1:8002/`)
- `POST /analyze/` — Rule-based clinical safety checks (drug-drug interactions, drug-allergy alerts, duplicate Rx/labs, emergency vitals).
- `POST /doctor-diagnose/` — Physician differential diagnosis engine matching symptoms, history, and vitals against `DISEASE_KNOWLEDGE_BASE` with red-flag alerts and recommended stat orders.
- `POST /patient-review-predict/` — Multi-organ clinical review, wellness score calculation, and prognostic disease risk prediction.
- `POST /secure-rag/query/` — Privacy-preserving BM25 RAG over SHA-256 hashed patient record chunks with verified citations.
- `POST /analyze-report/` — Structured regex biomarker parser and diagnostic risk classifier for uploaded medical reports.
- `POST /ocr/` — PDF & image text extraction (`pypdf` / `pytesseract`).
- `POST /chat/` — Context-aware patient clinical AI assistant.

---

## 6. Running & Seeding the Project

### 6.1 Start All 3 Services
1. **AI Engine (Port `8002`)**
   ```powershell
   cd d:\EHR-project-master\EHR-project-master\ai-engine
   ..\backend\venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002
   ```
2. **Django Backend (Port `8000`)**
   ```powershell
   cd d:\EHR-project-master\EHR-project-master\backend
   .\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   ```
3. **React Frontend (Port `5173`)**
   ```powershell
   cd d:\EHR-project-master\EHR-project-master\frontend
   npm run dev -- --host 127.0.0.1 --port 5173
   ```

### 6.2 Default Demo Credentials
| Portal Role | Username | Password | Default Landing Route |
| :--- | :--- | :--- | :--- |
| **Doctor Portal** | `drsmith` | `password123` | `http://127.0.0.1:5173/doctor/patients` |
| **Patient Portal** | `janesmith` | `password123` | `http://127.0.0.1:5173/patient` |

### 6.3 Dataset Seeding Scripts
- `backend/seed_5_categories.py` — Seeds initial categorized clinical cohorts.
- `backend/add_categorized_dataset.py` — Adds 10 categorized clinical patients.
- `backend/add_24_patients.py` — Adds 24 detailed specialist clinical patients.
- `backend/add_more_patients.py` — Adds 30 additional patients (bringing the total registry to **80 patients**, 16 per category).
