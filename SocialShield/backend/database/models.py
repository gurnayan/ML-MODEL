import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class AnalysisRecord(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    image_path = Column(String(500), nullable=True)
    original_filename = Column(String(255), nullable=True)
    extracted_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    model_version = Column(String(100), default="1.0.0-tfidf-logistic")
    has_gap_warning = Column(Boolean, default=False)
    prominence_ratio = Column(Float, default=1.0)
    
    # Store full JSON representation for quick retrieval
    result_json = Column(Text, nullable=True)

    claims = relationship("ClaimRecord", back_populates="analysis", cascade="all, delete-orphan")
    qualifications = relationship("QualificationRecord", back_populates="analysis", cascade="all, delete-orphan")
    prediction = relationship("PredictionRecord", uselist=False, back_populates="analysis", cascade="all, delete-orphan")

class ClaimRecord(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    claim_text = Column(Text, nullable=False)
    prominence_score = Column(Float, default=0.0)
    prominence_level = Column(String(50), default="HIGH")
    bbox_json = Column(String(500), nullable=True)

    analysis = relationship("AnalysisRecord", back_populates="claims")

class QualificationRecord(Base):
    __tablename__ = "qualifications"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    qualification_text = Column(Text, nullable=False)
    prominence_score = Column(Float, default=0.0)
    prominence_level = Column(String(50), default="LOW")
    bbox_json = Column(String(500), nullable=True)

    analysis = relationship("AnalysisRecord", back_populates="qualifications")

class PredictionRecord(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    urgency = Column(Float, default=0.0)
    fomo = Column(Float, default=0.0)
    social_pressure = Column(Float, default=0.0)
    fear = Column(Float, default=0.0)
    sensationalism = Column(Float, default=0.0)
    clickbait = Column(Float, default=0.0)
    neutral = Column(Float, default=0.0)

    analysis = relationship("AnalysisRecord", back_populates="prediction")
