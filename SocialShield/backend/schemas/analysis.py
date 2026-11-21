from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class BoundingBox(BaseModel):
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0
    area: int = 0

class ClaimItem(BaseModel):
    id: Optional[int] = 0
    text: str
    confidence: float = 0.0
    prominence_score: float = 0.0
    prominence_level: str = "HIGH"
    bbox: Optional[Dict[str, Any]] = None
    vertical_position: Optional[str] = "top"

class QualificationItem(BaseModel):
    id: Optional[int] = 0
    text: str
    confidence: float = 0.0
    prominence_score: float = 0.0
    prominence_level: str = "LOW"
    bbox: Optional[Dict[str, Any]] = None
    vertical_position: Optional[str] = "bottom"

class DetectedSignal(BaseModel):
    category: str
    display_name: str
    score: float
    percentage: int
    description: str
    trigger_phrases: List[str] = []
    explanation: str

class GapAnalysisResult(BaseModel):
    has_gap: bool = False
    signal_title: str
    signal_status: str
    primary_claim: str = ""
    primary_qualification: str = ""
    claim_prominence: str = "N/A"
    qualification_prominence: str = "N/A"
    claim_score: float = 0.0
    qualification_score: float = 0.0
    prominence_ratio: float = 1.0
    area_ratio: float = 1.0
    warnings: List[str] = []
    explanations: List[str] = []
    what_to_check: List[str] = []

class AnalysisResponse(BaseModel):
    analysis_id: Optional[int] = None
    original_filename: str = "upload.jpg"
    created_at: str
    model_version: str
    extracted_text: str
    text_blocks_count: int = 0
    main_claims: List[ClaimItem] = []
    qualifications: List[QualificationItem] = []
    manipulation_scores: Dict[str, float] = {}
    detected_signals: List[DetectedSignal] = []
    visual_analysis: Dict[str, Any] = {}
    gap_analysis: Optional[GapAnalysisResult] = None
    warnings: List[str] = []
    explanation: List[str] = []
    what_to_check: List[str] = []
    annotated_image: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    tesseract_available: bool
    ml_model_loaded: bool
    database_connected: bool
    timestamp: str

class ModelInfoResponse(BaseModel):
    model_version: str
    model_architecture: str
    classes: List[str]
    is_trained: bool
    metrics: Dict[str, Any]
    trained_at: str
