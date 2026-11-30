import os
import shutil
import base64
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime

from backend.database.session import get_db
from backend.database.crud import save_analysis_record, get_analysis_by_id, list_recent_analyses
from backend.services.pipeline import pipeline
from ml.models.classifier import classifier
from ml.training.train import train_model
from cv.ocr import ocr_processor

router = APIRouter()

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
UPLOADS_DIR = os.path.join(PROJECT_ROOT, "uploads")
SAMPLES_DIR = os.path.join(PROJECT_ROOT, "demo_samples")

os.makedirs(UPLOADS_DIR, exist_ok=True)

@router.get("/health")
@router.get("/api/health")
def get_health(db: Session = Depends(get_db)):
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except SQLAlchemyError:
        db_ok = False

    return {
        "status": "healthy" if db_ok else "degraded",
        "service": "SocialShield AI Transparency Engine",
        "tesseract_available": ocr_processor.tesseract_available,
        "ml_model_loaded": classifier.model is not None,
        "database_connected": db_ok,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@router.get("/model-info")
@router.get("/api/model-info")
def get_model_info():
    return classifier.get_info()

@router.post("/train")
@router.post("/api/train")
def train_baseline_model():
    try:
        metrics = train_model()
        classifier.load_model()
        return {
            "status": "success",
            "message": "Baseline TF-IDF + Logistic Regression model successfully trained.",
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@router.post("/analyze")
@router.post("/api/analyze")
async def analyze_advertisement(
    file: Optional[UploadFile] = File(None),
    sample_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Accepts either an uploaded image file (PNG/JPG/JPEG) or a sample_id.
    Executes OCR, Prominence Scoring, Claim Extraction, Language Analysis,
    and Claim-Qualification Gap Detection.
    """
    target_path = None
    original_filename = "advertisement.jpg"

    if file and file.filename:
        safe_name = os.path.basename(file.filename)
        original_filename = safe_name
        ext = os.path.splitext(safe_name)[1].lower()
        if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
            raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PNG, JPG, JPEG, or WebP.")
        
        timestamp_prefix = datetime.utcnow().strftime("%Y%m%d_%H%M%S_")
        target_path = os.path.join(UPLOADS_DIR, timestamp_prefix + safe_name)
        with open(target_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    elif sample_id:
        sample_path = os.path.join(SAMPLES_DIR, f"{sample_id}.jpg")
        if not os.path.exists(sample_path):
            sample_path = os.path.join(SAMPLES_DIR, sample_id)
        if not os.path.exists(sample_path):
            raise HTTPException(status_code=404, detail=f"Sample ad '{sample_id}' not found.")
        target_path = sample_path
        original_filename = os.path.basename(sample_path)
    else:
        raise HTTPException(status_code=400, detail="No image file or sample_id provided.")

    try:
        # Run Pipeline
        analysis_result = pipeline.run_analysis(target_path, original_filename=original_filename)

        # Save to Database
        db_record = save_analysis_record(db, analysis_result, image_path=target_path)
        analysis_result["analysis_id"] = db_record.id

        return analysis_result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis pipeline error: {str(e)}")

@router.get("/analyze/sample/{sample_id}")
@router.get("/api/analyze/sample/{sample_id}")
async def analyze_sample_ad(sample_id: str, db: Session = Depends(get_db)):
    return await analyze_advertisement(file=None, sample_id=sample_id, db=db)

@router.get("/history")
@router.get("/api/analyses")
def get_analyses_history(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    return list_recent_analyses(db, limit=limit)

@router.get("/history/{analysis_id}")
@router.get("/api/analyses/{analysis_id}")
def get_analysis_detail(analysis_id: int, db: Session = Depends(get_db)):
    data = get_analysis_by_id(db, analysis_id)
    if not data:
        raise HTTPException(status_code=404, detail="Analysis record not found.")
    return data

@router.get("/samples")
@router.get("/api/samples")
def list_sample_ads():
    sample_files = [
        {
            "id": "ad_weight_loss",
            "title": "Diet & Weight Loss Ad",
            "headline": "LOSE 10 KG IN 10 DAYS!",
            "disclaimer_hint": "*Results based on selected participants. Individual results may vary.",
            "category": "Health & Fitness",
            "expected_signals": ["Sensationalism", "Claim–Qualification Gap"]
        },
        {
            "id": "ad_acne_cream",
            "title": "Anti-Aging Skincare Ad",
            "headline": "99% EFFECTIVE ACNE CLEAR!",
            "disclaimer_hint": "*Based on clinical study of 50 participants.",
            "category": "Cosmetics",
            "expected_signals": ["Promotional Superlative", "Fine-Print Condition"]
        },
        {
            "id": "ad_telecom_data",
            "title": "Telecom Unlimited 5G Plan",
            "headline": "UNLIMITED 5G DATA FOR $20/MO!",
            "disclaimer_hint": "*Speeds reduced to 128kbps after 2GB.",
            "category": "Technology & Services",
            "expected_signals": ["Promotional Discount", "Throttling Limitation"]
        },
        {
            "id": "ad_crypto_masterclass",
            "title": "Work From Home Opportunity",
            "headline": "EARN $5,000 PER WEEK AT HOME!",
            "disclaimer_hint": "*Typical student earns between $0 and $100.",
            "category": "Business & Finance",
            "expected_signals": ["High Income Claim", "Social Proof", "Income Disclaimer"]
        }
    ]
    return sample_files

@router.get("/api/samples/{filename}")
def serve_sample_image(filename: str):
    if not filename.endswith((".jpg", ".png", ".jpeg")):
        filename = f"{filename}.jpg"
    file_path = os.path.join(SAMPLES_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Sample image not found")
    return FileResponse(file_path, media_type="image/jpeg")
