# 🛡️ SocialShield AI — Complete Presentation & Project Defense Guide

> **Official Project Definition**:  
> *"SocialShield AI is an AI-powered advertisement transparency tool that combines natural language processing, optical character recognition, and computer vision to identify prominent promotional claims, detect qualifying information, analyze persuasive language, and highlight cases where important qualifications appear substantially less visually prominent than the claims they qualify."*

---

## 📑 Slide-by-Slide Presentation Structure

```
[Slide 1: Title & Positioning] ──> [Slide 2: The Core Problem] ──> [Slide 3: System Architecture]
            │                                  │                               │
            ▼                                  ▼                               ▼
[Slide 4: Computer Vision & OCR] ─> [Slide 5: ML NLP Engine] ───> [Slide 6: Gap Analysis]
            │                                  │                               │
            ▼                                  ▼                               ▼
[Slide 7: Live Demonstration] ───> [Slide 8: Metrics & Validation] ─> [Slide 9: Q&A Defense]
```

---

## 🎯 1. Executive Summary & Problem Formulation

### The Problem
In modern digital advertising, marketing messages frequently present **large, high-contrast, prominent promotional claims** (e.g., *"LOSE 10 KG IN 10 DAYS!"*, *"99% EFFECTIVE"*, *"UNLIMITED DATA"*), while placing crucial limitations, conditions, study methodologies, or fees in **low-contrast, tiny fine-print disclaimers** at the bottom of the ad.

### What SocialShield AI Does
- **Extracts text & spatial geometry** using high-resolution, multi-pass OCR.
- **Identifies promotional claims vs. qualifying disclosures**.
- **Quantifies visual prominence** using bounding box pixel area, font height ratios, and position weighting.
- **Flags the Signature "Claim–Qualification Prominence Gap"** with exact disparity ratios (e.g. 2.92x).
- **Classifies persuasive / manipulation language** using multi-label NLP models across 7 categories.
- **Provides objective consumer guidance ("What to Check")** without making unsubstantiated accusations or calling ads "fake".

---

## 🏗️ 2. High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          REACT + TAILWIND FRONTEND                          │
│   • Image Dropzone / 1-Click Samples  • CV Annotated Bounding Box Inspector │
│   • Claim-Qualification Gap Banner   • Persuasive Radar • Model Metrics     │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ REST API (JSON / FormData)
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FASTAPI BACKEND SERVER                             │
│   • POST /api/analyze   • POST /api/train   • GET /api/model-info           │
│   • GET /api/samples    • GET /api/health   • GET /api/analyses             │
└──────┬───────────────────────────────┬───────────────────────────────┬──────┘
       │                               │                               │
       ▼                               ▼                               ▼
┌──────────────┐              ┌─────────────────┐             ┌───────────────┐
│ COMPUTER     │              │ NLP & MACHINE   │             │ PERSISTENCE   │
│ VISION (CV)  │              │ LEARNING (ML)   │             │ LAYER         │
├──────────────┤              ├─────────────────┤             ├───────────────┤
│ • Tesseract  │              │ • MMFA-2025     │             │ • PostgreSQL  │
│   Multi-pass │              │   Dataset       │             │   / SQLite    │
│ • OpenCV     │              │   (1,787 items) │             │ • SQLAlchemy  │
│   Geometry   │              │ • TF-IDF (1-2)  │             │   ORM Models  │
│ • Prominence │              │ • OneVsRest     │             │ • Claims &    │
│   Disparity  │              │   Logistic Reg  │             │   Predictions │
│ • Annotator  │              │ • Multi-Label   │             │ • Audit Log   │
└──────────────┘              └─────────────────┘             └───────────────┘
```

---

## 🔬 3. Technical Modules Breakdown

### A. Computer Vision & OCR Engine (`cv/`)
1. **Multi-Pass OCR (`cv/ocr.py`)**:
   - Applies cubic scaling ($2.0\times$) and CLAHE adaptive contrast enhancement.
   - Accurately captures both giant hero headlines ($44\text{pt}+$) and tiny disclaimers ($10\text{pt}-13\text{pt}$).
2. **Prominence Formulation (`cv/prominence.py`)**:
   $$\text{Prominence Score} = (0.45 \times \text{Rel Font Height}) + (0.35 \times \text{Rel Area}) + (0.20 \times \text{Position Weight})$$
   - Categorized into discrete levels: `HIGH` (65–100), `MEDIUM` (38–64), `LOW` (0–37).
3. **OpenCV Visual Overlay**:
   - Generates high-contrast color-coded bounding boxes:
     - **Cyan** (`#06b6d4`): Main Claim `[HIGH]`
     - **Amber** (`#f59e0b`): Qualification / Disclaimer `[LOW]`

### B. Machine Learning Multi-Label Classification (`ml/`)
1. **Dataset**:
   - Integrated **MMFA-2025** (*Misleading Medical and Food Advertisements Dataset*, Taipei Medical University) + calibrated multi-label advertising copy dataset.
   - **Total dataset size**: 1,787 labeled samples.
2. **Categories**:
   - `urgency`: Countdowns, deadlines, time limits.
   - `fomo`: Scarcity and fear of missing out.
   - `social_pressure`: Crowd adoption, peer validation, isolation.
   - `fear`: Hazard amplification, negative outcomes.
   - `sensationalism`: Exaggeration, miracle framing, superlatives.
   - `clickbait`: Curiosity gaps and intrigue.
   - `neutral`: Factual statements and routine operational terms.
3. **Model**:
   - `TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True)` + `OneVsRestClassifier(LogisticRegression(class_weight='balanced'))`.
   - **Test Metrics**: Micro F1: **83.46%**, Hamming Loss: **0.089**.

### C. Signature Gap Analyzer (`backend/services/gap_analyzer.py`)
- Compares Main Claim vs Qualifying Disclaimers.
- Flags disparity when Prominence Ratio $\ge 2.0\times$ or Claim is `HIGH` and Disclaimer is `LOW`.
- Generates transparent explanations and structured checklist ("What to Check").

---

## 🎬 4. Live Demonstration Script (Step-by-Step)

| Step | Action in UI | What to Say / Highlight |
|---|---|---|
| **1. Overview** | Open `http://localhost:3000` | *"Notice our clean, modern transparency dashboard. SocialShield AI analyzes ads objectively without calling them 'fake'."* |
| **2. Sample 1** | Click *"Diet & Weight Loss Ad"* -> *"Analyze Advertisement"* | *"Here, the ad makes a large headline claim: 'LOSE 10 KG IN 10 DAYS!' (HIGH prominence: 100). At the bottom, the disclaimer '*Results based on selected participants...' has LOW prominence (34.3). The system flags a 2.91x Claim–Qualification Prominence Gap."* |
| **3. CV Overlay** | Toggle *"CV Overlay"* vs *"Original"* | *"OpenCV visual bounding boxes highlight exactly where the claim is placed in Cyan and the disclaimer in Amber."* |
| **4. Sample 2** | Select *"Telecom Unlimited 5G Plan"* -> *"Analyze"* | *"In this telecom ad, 'UNLIMITED 5G DATA' is headline prominent, but the 128kbps speed throttling limitation is qualified in tiny footer text."* |
| **5. Model Info** | Click *"Model Transparency"* in navbar | *"We display full ML metrics: Macro/Micro F1 scores, dataset attribution to Taipei Medical University (MMFA-2025, 1,787 samples), and an in-app Retrain button."* |
| **6. History** | Click *"Scan History"* in navbar | *"All analyses, bounding boxes, and multi-label scores are saved to the PostgreSQL/SQLite database via SQLAlchemy."* |

---

## 🛡️ 5. Key Defense Questions & Model Answers

### Q1: Why did you not use a general LLM API (like ChatGPT) as the classifier?
**Answer**:  
1. LLMs are non-deterministic, expensive for high-volume automated ad moderation, and represent a "black box".  
2. SocialShield uses a dedicated, reproducible multi-label NLP pipeline trained on the peer-reviewed **MMFA-2025** dataset with deterministic token-level feature weights, sublinear TF-IDF, and exact trigger phrase extraction.  
3. The modular architecture is structured so that a fine-tuned transformer like **DistilBERT** can be slotted in as a drop-in replacement.

### Q2: How is visual prominence computed?
**Answer**:  
Visual prominence is computed deterministically using OpenCV and OCR bounding box metadata:
$$\text{Score} = 0.45 \times (\text{Font Height Ratio}) + 0.35 \times (\text{Area Ratio}) + 0.20 \times (\text{Position Multiplier})$$
Hero banners at the top receive high position weight ($1.0$), while footer text receives lower position weight ($0.50$). This quantifies relative visual emphasis mathematically.

### Q3: Why is SocialShield positioned as a "Transparency Engine" rather than a "Fake Ad Detector"?
**Answer**:  
Labeling an ad as "fake" is legally subjective and often unprovable from image copy alone. Disclaimers are legally necessary and normal; the critical transparency issue is **visual disparity** (when qualifiers are made virtually invisible). SocialShield focuses on verifiable visual signals and consumer checklists.
