# MediLink

AI-Driven Intelligent Interoperable EHR System for Cross-Hospital Patient History Sharing

## Overview
MediLink is a healthcare application for patient medical record management, field-level encrypted sensitive demographics, and cross-hospital history sharing governed by patient consent, with an AI clinical decision-support engine.

## Architecture
- **Frontend**: React 19, Vite, Tailwind CSS, Axios, React Router
- **Backend**: Django, Django REST Framework, JWT Authentication, Celery, Redis, MySQL / PostgreSQL / SQLite
- **AI Engine**: FastAPI (port 8002), Scikit-learn, Tesseract OCR / `pypdf`
- **Interoperability**: HL7 FHIR R4 (`Bundle` export/import)

## Repository Structure
- `/frontend`: React frontend
- `/backend`: Django REST API
- `/ai-engine`: FastAPI Python AI services
- `/infrastructure`: Docker Compose configuration

## Setup Instructions

### Prerequisites
- Docker & Docker Compose
- Node.js (for local frontend dev)
- Python 3.10+ (for local backend dev)

### Docker Environment
```bash
cp .env.example .env
docker-compose up --build
```

### Local Development (Frontend)
```bash
cd frontend
npm install
npm run dev
```

### Local Development (Backend)
```bash
cd backend
python -m venv venv
# activate venv
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Local Development (AI Engine)
```bash
cd ai-engine
python -m venv venv
# activate venv
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

## Security & Privacy
- **Field-Level Encryption**: Selected sensitive patient fields (`address`, `emergency_contact`, `emergency_phone`) are encrypted at rest using AES-256-GCM (`FIELD_ENCRYPTION_KEY`) with key-rotation fallback support; not all database columns are encrypted.
- **Consent & Authorization**: Strict role-based access control (JWT), whitelisted consent scopes, revocation precedence over older grants, 30-minute time-bound Emergency QR Access (`emergency_summary` only), and referral-created pending grants requiring patient approval.
- **Audit Logging**: Access, denials, consent changes, FHIR imports/exports, and emergency accesses are logged to `AuditLog` (application-level update/delete protection; not claimed as cryptographic tamper-proofing or full regulatory HIPAA certification).
- **AI & OCR Limitations**: AI models (trained on UCI Cleveland Heart, UCI Thoracic Surgery, WDBC Breast Cancer, and NIDDK Pima Diabetes) are decision-support aids only, return `INSUFFICIENT_DATA` when required clinical inputs are missing, and return `503 Service Unavailable` if the AI engine is offline. OCR extractions require clinician confirmation (`POST /api/patients/<id>/observations/confirm/`) before saving to the EHR.

## Validation & Tests
```bash
# Backend
cd backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test

# AI Engine
cd ai-engine
pytest -v

# Frontend
cd frontend
npm run build
```
