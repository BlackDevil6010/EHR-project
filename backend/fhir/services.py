"""
FHIR R4 Bundle Export & Import services aligned with India's ABDM / HL7 FHIR R4 profiles.
Supports: Patient, Encounter, Condition, Observation, MedicationRequest, AllergyIntolerance.
"""

import hashlib
import json
import uuid
from datetime import datetime, timezone
from django.db import transaction
from audit.models import sign_audit_hash
from patients.models import Patient, PatientHealthID
from records.models import (
    Encounter, Condition, AllergyRecord, Prescription, Observation
)


def _iso(dt):
    if dt is None:
        return None
    if hasattr(dt, "isoformat"):
        return dt.isoformat()
    return str(dt)


def export_patient_bundle(patient: Patient) -> dict:
    """Serialize a Patient and all clinical records into a FHIR R4 Bundle."""
    entries = []
    patient_ref = f"Patient/{patient.id}"

    health_id_str = None
    if hasattr(patient, "health_id") and patient.health_id:
        health_id_str = patient.health_id.health_id_str

    patient_resource = {
        "resourceType": "Patient",
        "id": str(patient.id),
        "meta": {
            "profile": ["https://nrces.in/ndhm/fhir/r4/StructureDefinition/Patient"]
        },
        "identifier": [
            {
                "system": "https://healthid.ndhm.gov.in",
                "value": health_id_str or str(patient.id),
            }
        ],
        "name": [
            {
                "use": "official",
                "family": patient.last_name or "",
                "given": [patient.first_name or ""],
                "text": f"{patient.first_name} {patient.last_name}".strip(),
            }
        ],
        "gender": (patient.gender or "unknown").lower(),
    }
    if patient.dob:
        patient_resource["birthDate"] = _iso(patient.dob)
    if patient.address:
        patient_resource["address"] = [{"text": patient.address}]
    if patient.emergency_contact or patient.emergency_phone:
        contact_entry = {"relationship": [{"text": "Emergency Contact"}]}
        if patient.emergency_contact:
            contact_entry["name"] = {"text": patient.emergency_contact}
        if patient.emergency_phone:
            contact_entry["telecom"] = [{"system": "phone", "value": patient.emergency_phone}]
        patient_resource["contact"] = [contact_entry]
    if patient.blood_group:
        patient_resource["extension"] = [
            {
                "url": "https://medilink.ehr/fhir/StructureDefinition/blood-group",
                "valueString": patient.blood_group,
            }
        ]

    entries.append({"fullUrl": f"urn:uuid:{patient.id}", "resource": patient_resource})

    for enc in patient.encounters.all():
        res = {
            "resourceType": "Encounter",
            "id": str(enc.id),
            "status": "finished",
            "class": {"code": "AMB", "display": enc.encounter_type or "Ambulatory"},
            "type": [{"text": enc.encounter_type or "Clinical Encounter"}],
            "subject": {"reference": patient_ref},
        }
        if enc.start_date or enc.end_date:
            res["period"] = {}
            if enc.start_date:
                res["period"]["start"] = _iso(enc.start_date)
            if enc.end_date:
                res["period"]["end"] = _iso(enc.end_date)
        if enc.reason:
            res["reasonCode"] = [{"text": enc.reason}]
        entries.append({"fullUrl": f"urn:uuid:{enc.id}", "resource": res})

    for cond in patient.conditions.all():
        res = {
            "resourceType": "Condition",
            "id": str(cond.id),
            "clinicalStatus": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                    "code": "resolved" if cond.resolved_date else "active",
                }]
            },
            "code": {
                "coding": [{"code": cond.code or "unknown", "display": cond.description}],
                "text": cond.description,
            },
            "subject": {"reference": patient_ref},
        }
        if cond.onset_date:
            res["onsetDateTime"] = _iso(cond.onset_date)
        if cond.resolved_date:
            res["abatementDateTime"] = _iso(cond.resolved_date)
        if cond.encounter_id:
            res["encounter"] = {"reference": f"Encounter/{cond.encounter_id}"}
        entries.append({"fullUrl": f"urn:uuid:{cond.id}", "resource": res})

    for obs in patient.observations.all():
        res = {
            "resourceType": "Observation",
            "id": str(obs.id),
            "status": (obs.status or "final").lower(),
            "code": {"text": obs.test_name},
            "subject": {"reference": patient_ref},
        }
        if obs.date:
            res["effectiveDateTime"] = _iso(obs.date)
        if obs.value is not None:
            try:
                num_val = float(obs.value)
                res["valueQuantity"] = {"value": num_val, "unit": obs.units or ""}
            except (ValueError, TypeError):
                res["valueString"] = str(obs.value)
        if obs.reference_range:
            res["referenceRange"] = [{"text": obs.reference_range}]
        if obs.encounter_id:
            res["encounter"] = {"reference": f"Encounter/{obs.encounter_id}"}
        entries.append({"fullUrl": f"urn:uuid:{obs.id}", "resource": res})

    for rx in patient.prescriptions.all():
        res = {
            "resourceType": "MedicationRequest",
            "id": str(rx.id),
            "status": (rx.status or "active").lower(),
            "intent": "order",
            "medicationCodeableConcept": {
                "coding": [{"code": rx.medication_code or "unknown", "display": rx.medication_name}],
                "text": rx.medication_name,
            },
            "subject": {"reference": patient_ref},
        }
        if rx.start_date:
            res["authoredOn"] = _iso(rx.start_date)
        if rx.dosage:
            res["dosageInstruction"] = [{"text": rx.dosage}]
        if rx.encounter_id:
            res["encounter"] = {"reference": f"Encounter/{rx.encounter_id}"}
        entries.append({"fullUrl": f"urn:uuid:{rx.id}", "resource": res})

    for alg in patient.allergies.all():
        res = {
            "resourceType": "AllergyIntolerance",
            "id": str(alg.id),
            "clinicalStatus": {
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                    "code": (alg.status or "active").lower(),
                }]
            },
            "code": {"text": alg.allergen},
            "patient": {"reference": patient_ref},
        }
        if alg.reaction or alg.severity:
            reaction_obj = {}
            if alg.reaction:
                reaction_obj["manifestation"] = [{"text": alg.reaction}]
            if alg.severity:
                reaction_obj["severity"] = alg.severity.lower()
            res["reaction"] = [reaction_obj]
        entries.append({"fullUrl": f"urn:uuid:{alg.id}", "resource": res})

    bundle_id = str(uuid.uuid4())
    canonical_entries = json.dumps(entries, sort_keys=True, separators=(",", ":"), default=str)
    content_hash = hashlib.sha256(canonical_entries.encode("utf-8")).hexdigest()

    return {
        "resourceType": "Bundle",
        "id": bundle_id,
        "type": "collection",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": len(entries),
        "entry": entries,
        "signature": {
            "type": [{"system": "urn:iso-astm:E1762-95:2013", "code": "1.2.840.10065.1.12.1.1"}],
            "when": datetime.now(timezone.utc).isoformat(),
            "sigFormat": "application/hmac-sha256",
            "data": sign_audit_hash(content_hash),
            "contentHashSha256": content_hash,
        },
    }


SUPPORTED_RESOURCE_TYPES = {
    "Patient", "Encounter", "Condition", "Observation", "MedicationRequest", "AllergyIntolerance"
}


@transaction.atomic
def import_fhir_bundle(bundle_data: dict, target_hospital=None) -> dict:
    """Import a FHIR R4 Bundle (Patient + clinical resources) into MediLink."""
    if not isinstance(bundle_data, dict) or bundle_data.get("resourceType") != "Bundle":
        raise ValueError("Invalid payload: expected a FHIR R4 Bundle with resourceType='Bundle'.")

    entries = bundle_data.get("entry")
    if not isinstance(entries, list) or not entries:
        raise ValueError("FHIR Bundle must contain a non-empty 'entry' list.")

    resources = []
    for e in entries:
        if not isinstance(e, dict) or not isinstance(e.get("resource"), dict):
            raise ValueError("Malformed Bundle entry: each entry must contain a resource object.")
        res = e["resource"]
        rtype = res.get("resourceType")
        if rtype not in SUPPORTED_RESOURCE_TYPES:
            raise ValueError(f"Unsupported FHIR resourceType: '{rtype}'.")
        resources.append(res)

    patient_res = next((r for r in resources if r.get("resourceType") == "Patient"), None)
    if not patient_res:
        raise ValueError("FHIR Bundle must contain a Patient resource.")

    ext_id = str(patient_res.get("id") or "").strip()
    names = patient_res.get("name") or [{}]
    name_obj = names[0] if names else {}
    given = name_obj.get("given") or [""]
    first_name = given[0] if given else (name_obj.get("text", "Imported").split(" ")[0])
    last_name = name_obj.get("family") or "Patient"
    birth_date = patient_res.get("birthDate")

    # Extract verified Health ID identifier if present
    ndhm_id = None
    for ident in patient_res.get("identifier") or []:
        if isinstance(ident, dict) and ident.get("value"):
            if "healthid" in (ident.get("system") or "").lower() or not ndhm_id:
                ndhm_id = str(ident["value"]).strip()

    blood_group = None
    for ext in patient_res.get("extension") or []:
        if "blood-group" in ext.get("url", ""):
            blood_group = ext.get("valueString")

    address_text = None
    if patient_res.get("address"):
        address_text = patient_res["address"][0].get("text")

    emergency_contact = None
    emergency_phone = None
    if patient_res.get("contact"):
        c0 = patient_res["contact"][0]
        emergency_contact = (c0.get("name") or {}).get("text")
        if c0.get("telecom"):
            emergency_phone = c0["telecom"][0].get("value")

    source_key = f"fhir:{ext_id}" if ext_id else None
    patient = None
    if ndhm_id:
        hid_obj = PatientHealthID.objects.filter(health_id_str=ndhm_id).select_related("patient").first()
        if hid_obj:
            patient = hid_obj.patient
    if not patient and source_key:
        patient = Patient.objects.filter(source_id=source_key).first()

    if not patient:
        # Guard against silent auto-merge on name + DOB without a verified identifier
        if first_name and last_name and birth_date:
            ambiguous = Patient.objects.filter(
                first_name__iexact=first_name,
                last_name__iexact=last_name,
                dob=birth_date
            ).exists()
            if ambiguous:
                raise ValueError(
                    "Potential duplicate patient detected by name and date of birth without a matching verified identifier; route for manual review."
                )

        patient = Patient.objects.create(
            source_id=source_key,
            first_name=first_name,
            last_name=last_name,
            gender=patient_res.get("gender"),
            dob=birth_date,
            blood_group=blood_group,
            address=address_text,
            emergency_contact=emergency_contact,
            emergency_phone=emergency_phone,
            primary_hospital=target_hospital,
        )
        PatientHealthID.objects.get_or_create(patient=patient)

    counts = {
        "Encounter": 0,
        "Condition": 0,
        "Observation": 0,
        "MedicationRequest": 0,
        "AllergyIntolerance": 0,
    }
    encounter_map = {}

    # Pass 1: Process all Encounters first so out-of-order references resolve cleanly
    for res in [r for r in resources if r.get("resourceType") == "Encounter"]:
        rid = str(res.get("id") or uuid.uuid4())
        r_source = f"fhir:Encounter:{rid}"
        period = res.get("period") or {}
        enc_type = (res.get("type") or [{}])[0].get("text") or (res.get("class") or {}).get("display") or "Ambulatory"
        reason = (res.get("reasonCode") or [{}])[0].get("text")
        enc, created = Encounter.objects.get_or_create(
            source_id=r_source,
            defaults={
                "patient": patient,
                "hospital": target_hospital,
                "encounter_type": enc_type,
                "start_date": period.get("start"),
                "end_date": period.get("end"),
                "reason": reason,
            },
        )
        encounter_map[f"Encounter/{rid}"] = enc
        if created:
            counts["Encounter"] += 1

    # Pass 2: Process clinical resources referencing Encounters
    for res in [r for r in resources if r.get("resourceType") not in ("Patient", "Encounter")]:
        rtype = res.get("resourceType")
        rid = str(res.get("id") or uuid.uuid4())
        r_source = f"fhir:{rtype}:{rid}"

        if rtype == "Condition":
            code_obj = res.get("code") or {}
            coding = (code_obj.get("coding") or [{}])[0]
            desc = code_obj.get("text") or coding.get("display") or "Imported Condition"
            enc_ref = (res.get("encounter") or {}).get("reference")
            _, created = Condition.objects.get_or_create(
                source_id=r_source,
                defaults={
                    "patient": patient,
                    "encounter": encounter_map.get(enc_ref),
                    "code": coding.get("code"),
                    "description": desc,
                    "onset_date": (res.get("onsetDateTime") or "")[:10] or None,
                    "resolved_date": (res.get("abatementDateTime") or "")[:10] or None,
                },
            )
            if created:
                counts["Condition"] += 1

        elif rtype == "Observation":
            code_obj = res.get("code") or {}
            test_name = code_obj.get("text") or ((code_obj.get("coding") or [{}])[0].get("display")) or "Lab Observation"
            vq = res.get("valueQuantity") or {}
            val = str(vq.get("value")) if vq.get("value") is not None else res.get("valueString")
            units = vq.get("unit")
            ref_range = (res.get("referenceRange") or [{}])[0].get("text")
            enc_ref = (res.get("encounter") or {}).get("reference")
            _, created = Observation.objects.get_or_create(
                source_id=r_source,
                defaults={
                    "patient": patient,
                    "encounter": encounter_map.get(enc_ref),
                    "date": res.get("effectiveDateTime"),
                    "test_name": test_name,
                    "value": val,
                    "units": units,
                    "reference_range": ref_range,
                    "status": res.get("status") or "final",
                },
            )
            if created:
                counts["Observation"] += 1

        elif rtype == "MedicationRequest":
            med_obj = res.get("medicationCodeableConcept") or {}
            coding = (med_obj.get("coding") or [{}])[0]
            med_name = med_obj.get("text") or coding.get("display") or "Imported Medication"
            dosage = (res.get("dosageInstruction") or [{}])[0].get("text")
            enc_ref = (res.get("encounter") or {}).get("reference")
            _, created = Prescription.objects.get_or_create(
                source_id=r_source,
                defaults={
                    "patient": patient,
                    "hospital": target_hospital,
                    "encounter": encounter_map.get(enc_ref),
                    "medication_name": med_name,
                    "medication_code": coding.get("code"),
                    "start_date": res.get("authoredOn"),
                    "dosage": dosage,
                    "status": res.get("status") or "active",
                },
            )
            if created:
                counts["MedicationRequest"] += 1

        elif rtype == "AllergyIntolerance":
            allergen = (res.get("code") or {}).get("text") or "Unknown Allergen"
            react0 = (res.get("reaction") or [{}])[0]
            manifestation = (react0.get("manifestation") or [{}])[0].get("text")
            severity = react0.get("severity")
            status_code = ((res.get("clinicalStatus") or {}).get("coding") or [{}])[0].get("code") or "active"
            _, created = AllergyRecord.objects.get_or_create(
                source_id=r_source,
                defaults={
                    "patient": patient,
                    "allergen": allergen,
                    "reaction": manifestation,
                    "severity": severity,
                    "status": status_code,
                },
            )
            if created:
                counts["AllergyIntolerance"] += 1

    return {
        "patient_id": str(patient.id),
        "patient_name": f"{patient.first_name} {patient.last_name}".strip(),
        "imported_counts": counts,
    }
