# SocialShield AI 🛡️

**SocialShield AI** is an AI-powered advertisement transparency tool that combines natural language processing, optical character recognition, and computer vision to identify prominent promotional claims, detect qualifying information, analyze persuasive language, and highlight cases where important qualifications appear substantially less visually prominent than the claims they qualify.

---

## 🎯 Core Capabilities

1. **Promotional Claim Identification**: Extracts prominent headline promises, percentage claims (e.g. `99% EFFECTIVE`, `50% OFF`), and product claims.
2. **Qualification & Disclaimer Detection**: Detects conditions, stipulations, asterisk footnotes, and restrictive clauses (e.g. `*Results based on selected participants. Individual results may vary.`).
3. **Computer Vision Prominence Analysis**: Computes bounding box areas, relative line heights, position multipliers, and spatial prominence disparity ratios using OpenCV.
4. **Signature Claim–Qualification Gap Warning**: Flags instances where qualifying disclosures are significantly less visually prominent than the primary promotional claim.
5. **Persuasive Language Multi-Label Classification**: Classifies text across 7 categories using a TF-IDF + OneVsRest Logistic Regression model:
   - Urgency & Immediate Action
   - Fear of Missing Out (FOMO)
   - Social Proof & Pressure
   - Fear & Risk Amplification
   - Sensationalism & Hyperbole
   - Clickbait & Curiosity Gaps
   - Informational / Neutral Terms
6. **Transparent Explanation System**: Generates non-accusatory, objective explanations highlighting exact detected trigger phrases and providing structured consumer guidance ("What to Check").
7. **Model Transparency & Evaluation**: Live KPI metrics (Precision, Recall, F1-scores, Hamming Loss, Confusion Matrices) and dynamic in-app retraining.

---

## 🏗️ Architecture & Project Structure

```
SocialShield/
│
├── frontend/                     # React + Vite + Tailwind CSS dashboard
│   ├── src/
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── HeroUpload.jsx
│   │   │   ├── AnalysisReport.jsx
│   │   │   ├── ModelMetricsModal.jsx
│   │   │   └── HistoryDrawer.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── backend/                      # FastAPI backend application
│   ├── main.py                   # App config, CORS, lifespan, mounts
│   ├── routes/
│   │   └── analysis.py           # /analyze, /train, /model-info, /health, /samples
│   ├── services/
│   │   ├── claim_extractor.py    # Claim & disclaimer pattern extraction
│   │   ├── gap_analyzer.py       # Claim-qualification prominence gap detector
│   │   └── pipeline.py           # Unified CV + OCR + NLP analysis pipeline
│   ├── database/
│   │   ├── models.py             # SQLAlchemy ORM schemas
│   │   ├── session.py            # PostgreSQL with automatic SQLite fallback
│   │   └── crud.py               # Database persistence helpers
│   └── schemas/
│       └── analysis.py           # Pydantic request / response schemas
│
├── ml/                           # Machine Learning pipeline
│   ├── data/
│   │   └── ad_language_dataset.csv
│   ├── preprocessing/
│   │   └── text_cleaner.py       # NLP cleaner & trigger word extractors
│   ├── training/
│   │   └── train.py              # TF-IDF + OneVsRest Logistic Regression
│   ├── evaluation/
│   │   └── evaluate.py           # Multi-label metrics & confusion matrices
│   └── models/
│       ├── classifier.py         # Inference classifier interface
│       ├── model.joblib          # Trained multi-label model
│       ├── vectorizer.joblib     # Fitted TF-IDF vectorizer
│       └── metrics.json          # Evaluation report
│
├── cv/                           # Computer Vision & OCR
│   ├── ocr.py                    # Multi-pass Tesseract OCR text & bounding boxes
│   ├── text_regions.py           # Spatial geometry & relative scale analyzer
│   └── prominence.py             # Visual prominence scoring & OpenCV visual overlay
│
├── demo_samples/                 # Realistic sample ad images
│   ├── generate_sample_ads.py    # Sample image generator
│   ├── ad_weight_loss.jpg
│   ├── ad_acne_cream.jpg
│   ├── ad_telecom_data.jpg
│   └── ad_crypto_masterclass.jpg
│
├── tests/
│   └── test_pipeline.py          # Pytest unit & integration test suite
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.9+
- Node.js 18+ and npm
- Tesseract OCR (`brew install tesseract` on macOS or `apt install tesseract-ocr` on Linux)

### 2. Backend Setup & Run
```bash
cd SocialShield

# Install Python dependencies
pip install -r requirements.txt

# (Optional) Train the baseline ML model
python -m ml.training.train

# Start FastAPI backend server
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be available at: `http://localhost:8000/docs`

### 3. Frontend Setup & Run
```bash
cd frontend

# Install dependencies
npm install

# Start Vite React development server
npm run dev
```
Open `http://localhost:3000` in your browser.

---

## 🧪 Running Automated Tests

```bash
pytest tests/test_pipeline.py -v
```

---

## 🔌 API Endpoints Summary

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/analyze` | Uploads image or sample ID; executes OCR, CV prominence, NLP classification, and gap analysis. |
| `POST` | `/api/train` | Retrains baseline TF-IDF + Logistic Regression model and saves updated metrics. |
| `GET` | `/api/model-info` | Returns model architecture, version, class definitions, and evaluation metrics. |
| `GET` | `/api/health` | Returns backend, OCR, database, and model health status. |
| `GET` | `/api/samples` | Lists pre-loaded realistic sample advertisements for 1-click test runs. |
| `GET` | `/api/analyses` | Returns list of recent advertisement scans stored in database. |
| `GET` | `/api/analyses/{id}` | Retrieves full stored analysis report by ID. |

---

## 🛡️ Objective Principles & Positioning

SocialShield AI adheres to strict information-quality standards:
- **Never labels ads as "fake", "fraudulent", or "deceptive"**.
- Identifies **factual claim–qualification disparity** and explains why signals were triggered.
- Highlights exact detected trigger phrases and presents structured guidance to assist consumers and researchers.
