"""
Direct Unit Tests for FastAPI AI Engine endpoints, schemas, and models.
Tests:
- Service key verification (correct key passes, missing/invalid key raises HTTPException 401).
- Scikit-learn model inference for all 3 models (cardiovascular, respiratory, cancer).
- Pydantic schema validation (out-of-bounds inputs raise ValidationError).
- Model metadata integrity and non-zero metrics.
"""

import unittest
import os
import sys
from pydantic import ValidationError
from fastapi import HTTPException

# Add ai-engine to path
sys.path.insert(0, os.path.dirname(__file__))

from app.main import (
    verify_service_key, health_check, get_models_metadata,
    predict_cardiovascular, predict_respiratory, predict_cancer,
    CardiovascularInput, RespiratoryInput, CancerInput,
    cardio_model, resp_model, cancer_model, model_metadata
)

class AIModelsAndSecurityTests(unittest.TestCase):
    def test_models_loaded_successfully(self):
        """All three scikit-learn model artifacts must be loaded in memory."""
        self.assertIsNotNone(cardio_model, "Cardiovascular model must be loaded")
        self.assertIsNotNone(resp_model, "Respiratory model must be loaded")
        self.assertIsNotNone(cancer_model, "Cancer model must be loaded")
        self.assertTrue(len(model_metadata) > 0, "Model metadata must be loaded")

    def test_health_check(self):
        """Health check returns healthy status with all models confirmed."""
        res = health_check()
        self.assertEqual(res["status"], "healthy")
        self.assertTrue(res["models_loaded"]["cardiovascular"])
        self.assertTrue(res["models_loaded"]["respiratory"])
        self.assertTrue(res["models_loaded"]["cancer"])

    def test_verify_service_key_valid(self):
        """Valid internal service key passes verification."""
        import asyncio
        from app.main import DEFAULT_DEV_INTERNAL_KEY
        valid_key = os.environ.get('INTERNAL_SERVICE_KEY', DEFAULT_DEV_INTERNAL_KEY)
        result = asyncio.run(verify_service_key(valid_key))
        self.assertTrue(result)

    def test_verify_service_key_invalid(self):
        """Invalid or missing key raises HTTPException 401."""
        import asyncio
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(verify_service_key('wrong-key'))
        self.assertEqual(ctx.exception.status_code, 401)

        with self.assertRaises(HTTPException) as ctx2:
            asyncio.run(verify_service_key(None))
        self.assertEqual(ctx2.exception.status_code, 401)

    def test_cardiovascular_prediction(self):
        """Cardiovascular model predicts valid probability, tier, and disclaimer."""
        payload = CardiovascularInput(
            age=62.0,
            sex=1,
            chest_pain_type=0,
            resting_bp=150.0,
            cholesterol=265.0,
            fasting_bs=1,
            rest_ecg=1,
            max_heart_rate=125.0,
            exercise_angina=1,
            oldpeak=2.5,
            st_slope=1
        )
        res = predict_cardiovascular(payload)
        self.assertIn("predicted_class", res)
        self.assertIn(res["predicted_class"], [0, 1])
        self.assertIn("risk_probability", res)
        self.assertTrue(0.0 <= res["risk_probability"] <= 1.0)
        self.assertIn("risk_tier", res)
        self.assertIn("clinical_disclaimer", res)

    def test_cardiovascular_input_validation_bounds(self):
        """Out-of-range inputs are rejected by Pydantic schema validation."""
        with self.assertRaises(ValidationError):
            CardiovascularInput(
                age=250.0,  # Invalid: > 120
                sex=1,
                chest_pain_type=0,
                resting_bp=150.0,
                cholesterol=265.0,
                fasting_bs=1,
                rest_ecg=1,
                max_heart_rate=125.0,
                exercise_angina=1,
                oldpeak=2.5,
                st_slope=1
            )

    def test_respiratory_prediction(self):
        """Respiratory model predicts valid exacerbation probability and tier."""
        payload = RespiratoryInput(
            age=55.0,
            gender=1,
            smoking_pack_years=30.0,
            bmi=28.0,
            wheezing=1,
            shortness_of_breath=1,
            chronic_cough=1,
            chest_tightness=1,
            peak_expiratory_flow_pct=60.0,
            fev1_fvc_ratio=0.60
        )
        res = predict_respiratory(payload)
        self.assertIn("predicted_class", res)
        self.assertIn(res["predicted_class"], [0, 1])
        self.assertIn("risk_probability", res)
        self.assertTrue(0.0 <= res["risk_probability"] <= 1.0)
        self.assertIn("risk_tier", res)

    def test_cancer_prediction(self):
        """Cancer model predicts malignancy probability and tier."""
        payload = CancerInput(
            mean_radius=17.99,
            mean_texture=10.38,
            mean_perimeter=122.8,
            mean_area=1001.0,
            mean_smoothness=0.1184,
            mean_compactness=0.2776,
            mean_concavity=0.3001,
            mean_concave_points=0.1471,
            mean_symmetry=0.2419,
            worst_area=2019.0
        )
        res = predict_cancer(payload)
        self.assertIn("predicted_class", res)
        self.assertIn(res["predicted_class"], [0, 1])
        self.assertIn("malignancy_probability", res)
        self.assertTrue(0.0 <= res["malignancy_probability"] <= 1.0)
        self.assertIn("risk_tier", res)

    def test_model_metadata_metrics(self):
        """Model metadata contains genuine evaluation metrics on held-out test splits."""
        meta = get_models_metadata()
        self.assertIn("models", meta)
        for name in ["cardiovascular", "respiratory", "cancer"]:
            m = meta["models"][name]
            self.assertIn("accuracy", m)
            self.assertGreater(m["accuracy"], 0.70)
            self.assertIn("roc_auc", m)
            self.assertGreater(m["roc_auc"], 0.60)
            self.assertIn("confusion_matrix", m)

if __name__ == '__main__':
    unittest.main()
