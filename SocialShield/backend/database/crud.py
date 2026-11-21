import json
from sqlalchemy.orm import Session
from backend.database.models import AnalysisRecord, ClaimRecord, QualificationRecord, PredictionRecord
from typing import Dict, Any, List, Optional

def save_analysis_record(db: Session, result: Dict[str, Any], image_path: Optional[str] = None) -> AnalysisRecord:
    scores = result.get("manipulation_scores", {})
    gap_data = result.get("gap_analysis", {})

    record = AnalysisRecord(
        image_path=image_path or "",
        original_filename=result.get("original_filename", "upload.jpg"),
        extracted_text=result.get("extracted_text", ""),
        model_version=result.get("model_version", "1.0.0-tfidf-logistic"),
        has_gap_warning=gap_data.get("has_gap", False),
        prominence_ratio=float(gap_data.get("prominence_ratio", 1.0)),
        result_json=json.dumps(result)
    )
    db.add(record)
    db.flush()

    # Save Claims
    for c in result.get("main_claims", []):
        claim_rec = ClaimRecord(
            analysis_id=record.id,
            claim_text=c.get("text", ""),
            prominence_score=float(c.get("prominence_score", 0.0)),
            prominence_level=c.get("prominence_level", "HIGH"),
            bbox_json=json.dumps(c.get("bbox", {}))
        )
        db.add(claim_rec)

    # Save Qualifications
    for q in result.get("qualifications", []):
        qual_rec = QualificationRecord(
            analysis_id=record.id,
            qualification_text=q.get("text", ""),
            prominence_score=float(q.get("prominence_score", 0.0)),
            prominence_level=q.get("prominence_level", "LOW"),
            bbox_json=json.dumps(q.get("bbox", {}))
        )
        db.add(qual_rec)

    # Save Predictions
    pred_rec = PredictionRecord(
        analysis_id=record.id,
        urgency=float(scores.get("urgency", 0.0)),
        fomo=float(scores.get("fomo", 0.0)),
        social_pressure=float(scores.get("social_pressure", 0.0)),
        fear=float(scores.get("fear", 0.0)),
        sensationalism=float(scores.get("sensationalism", 0.0)),
        clickbait=float(scores.get("clickbait", 0.0)),
        neutral=float(scores.get("neutral", 0.0))
    )
    db.add(pred_rec)

    db.commit()
    db.refresh(record)
    return record

def get_analysis_by_id(db: Session, analysis_id: int) -> Optional[Dict[str, Any]]:
    record = db.query(AnalysisRecord).filter(AnalysisRecord.id == analysis_id).first()
    if not record:
        return None
    if record.result_json:
        data = json.loads(record.result_json)
        data["analysis_id"] = record.id
        return data
    return None

def list_recent_analyses(db: Session, limit: int = 15) -> List[Dict[str, Any]]:
    records = db.query(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).limit(limit).all()
    summaries = []
    for r in records:
        summaries.append({
            "id": r.id,
            "original_filename": r.original_filename,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "has_gap_warning": r.has_gap_warning,
            "prominence_ratio": r.prominence_ratio,
            "claim_count": len(r.claims),
            "qualification_count": len(r.qualifications),
            "model_version": r.model_version
        })
    return summaries
