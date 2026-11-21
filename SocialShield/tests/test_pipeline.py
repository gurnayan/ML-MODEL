import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from ml.preprocessing.text_cleaner import clean_text, extract_trigger_keywords, CATEGORIES
from ml.models.classifier import classifier
from cv.ocr import ocr_processor
from cv.prominence import calculate_prominence_score, compare_prominence
from backend.services.claim_extractor import claim_extractor
from backend.services.gap_analyzer import gap_analyzer
from backend.services.pipeline import pipeline

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "SocialShield AI Transparency Engine"
    assert "tesseract_available" in data
    assert "database_connected" in data

def test_model_info_endpoint():
    response = client.get("/model-info")
    assert response.status_code == 200
    data = response.json()
    assert "model_version" in data
    assert "classes" in data
    assert len(data["classes"]) >= 6

def test_samples_endpoint():
    response = client.get("/api/samples")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 4
    sample_ids = [s["id"] for s in data]
    assert "ad_weight_loss" in sample_ids

def test_text_cleaner():
    raw = "  ACT NOW!  Visit https://example.com/deal for 50% OFF! “Special Offer”  "
    cleaned = clean_text(raw)
    assert "https" not in cleaned
    assert "ACT NOW!" in cleaned
    assert "“" not in cleaned
    
    triggers = extract_trigger_keywords("FLASH SALE! ACT NOW before midnight!", "urgency")
    assert "act now" in triggers or "flash sale" in triggers

def test_ml_classifier():
    res = classifier.analyze_and_explain("ACT NOW! Everyone is buying this miracle cream! Don't miss out!")
    assert "manipulation_scores" in res
    assert res["manipulation_scores"]["urgency"] > 0.4
    assert res["signal_count"] >= 1
    assert len(res["explanations"]) >= 1

def test_prominence_calculation():
    # Large hero region
    hero_region = {
        "bbox": {"x": 50, "y": 100, "width": 600, "height": 80, "area": 48000},
        "estimated_font_height": 50
    }
    hero_prom = calculate_prominence_score(hero_region, max_area=48000, max_font_height=50, img_height=1000)
    assert hero_prom["prominence_level"] == "HIGH"
    assert hero_prom["prominence_score"] >= 70

    # Tiny footer disclaimer region
    footer_region = {
        "bbox": {"x": 50, "y": 920, "width": 400, "height": 14, "area": 5600},
        "estimated_font_height": 12
    }
    footer_prom = calculate_prominence_score(footer_region, max_area=48000, max_font_height=50, img_height=1000)
    assert footer_prom["prominence_level"] == "LOW"
    assert footer_prom["prominence_score"] < 45

    # Gap comparison
    comp = compare_prominence(hero_prom, footer_prom)
    assert comp["has_prominence_gap"] is True
    assert comp["prominence_ratio"] > 2.0

def test_claim_qualification_and_gap():
    claims = [
        {"id": 1, "text": "LOSE 10 KG IN 10 DAYS!", "prominence_score": 95.0, "prominence_level": "HIGH", "bbox": {"area": 25000}}
    ]
    qualifications = [
        {"id": 2, "text": "*Results based on selected participants. Individual results may vary.", "prominence_score": 30.0, "prominence_level": "LOW", "bbox": {"area": 2500}}
    ]

    gap_res = gap_analyzer.analyze_gap(claims, qualifications)
    assert gap_res["has_gap"] is True
    assert "Potential claim–qualification prominence gap detected" in gap_res["warnings"]
    assert len(gap_res["what_to_check"]) >= 3

def test_pipeline_on_sample_ad():
    sample_path = os.path.join(os.path.dirname(__file__), "..", "demo_samples", "ad_weight_loss.jpg")
    if os.path.exists(sample_path):
        res = pipeline.run_analysis(sample_path)
        assert len(res["main_claims"]) >= 1
        assert len(res["qualifications"]) >= 1
        assert res["gap_analysis"]["has_gap"] is True
        assert "LOSE 10 KG" in res["gap_analysis"]["primary_claim"]
        assert res["annotated_image"].startswith("data:image/jpeg;base64,")

def test_analyze_api_sample_id():
    response = client.post("/api/analyze", data={"sample_id": "ad_weight_loss"})
    assert response.status_code == 200
    data = response.json()
    assert "main_claims" in data
    assert "qualifications" in data
    assert "manipulation_scores" in data
    assert "gap_analysis" in data
    assert data["gap_analysis"]["has_gap"] is True
