import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# ─────────────────────────── USER ───────────────────────────
class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name          = Column(String(150), nullable=False)
    email         = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at    = Column(DateTime, default=datetime.utcnow)
    is_active     = Column(Boolean, default=True)

    analyses = relationship("AnalysisRecord", back_populates="user", cascade="all, delete-orphan")


# ─────────────────────────── ANALYSIS ───────────────────────────
class AnalysisRecord(Base):
    __tablename__ = "analyses"

    id                = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id           = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    image_path        = Column(String(500), nullable=True)
    original_filename = Column(String(255), nullable=True)
    extracted_text    = Column(Text, nullable=True)
    created_at        = Column(DateTime, default=datetime.utcnow)
    model_version     = Column(String(100), default="1.0.0-tfidf-logistic")
    has_gap_warning   = Column(Boolean, default=False)
    prominence_ratio  = Column(Float, default=1.0)
    result_json       = Column(Text, nullable=True)

    user           = relationship("User", back_populates="analyses")
    claims         = relationship("ClaimRecord", back_populates="analysis", cascade="all, delete-orphan")
    qualifications = relationship("QualificationRecord", back_populates="analysis", cascade="all, delete-orphan")
    prediction     = relationship("PredictionRecord", uselist=False, back_populates="analysis", cascade="all, delete-orphan")


class ClaimRecord(Base):
    __tablename__ = "claims"

    id               = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id      = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    claim_text       = Column(Text, nullable=False)
    prominence_score = Column(Float, default=0.0)
    prominence_level = Column(String(50), default="HIGH")
    bbox_json        = Column(String(500), nullable=True)

    analysis = relationship("AnalysisRecord", back_populates="claims")


class QualificationRecord(Base):
    __tablename__ = "qualifications"

    id               = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id      = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    qualification_text = Column(Text, nullable=False)
    prominence_score = Column(Float, default=0.0)
    prominence_level = Column(String(50), default="LOW")
    bbox_json        = Column(String(500), nullable=True)

    analysis = relationship("AnalysisRecord", back_populates="qualifications")


class PredictionRecord(Base):
    __tablename__ = "predictions"

    id              = Column(Integer, primary_key=True, index=True, autoincrement=True)
    analysis_id     = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    urgency         = Column(Float, default=0.0)
    fomo            = Column(Float, default=0.0)
    social_pressure = Column(Float, default=0.0)
    fear            = Column(Float, default=0.0)
    sensationalism  = Column(Float, default=0.0)
    clickbait       = Column(Float, default=0.0)
    neutral         = Column(Float, default=0.0)

    analysis = relationship("AnalysisRecord", back_populates="prediction")
