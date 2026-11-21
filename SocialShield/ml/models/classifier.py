import os
import json
import joblib
import numpy as np
from typing import Dict, List, Any, Optional
from ml.preprocessing.text_cleaner import (
    clean_text,
    CATEGORIES,
    CATEGORY_DISPLAY_NAMES,
    CATEGORY_DESCRIPTIONS,
    extract_trigger_keywords
)

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "ml", "models")
MODEL_PATH = os.path.join(MODELS_DIR, "model.joblib")
VEC_PATH = os.path.join(MODELS_DIR, "vectorizer.joblib")
METRICS_PATH = os.path.join(MODELS_DIR, "metrics.json")

class AdLanguageClassifier:
    """
    Multi-label advertising language classifier.
    Exposes predict(), explain(), and get_model_info().
    Modular design allows swapping baseline TF-IDF with transformer (e.g. DistilBERT).
    """
    def __init__(self, model_path: str = MODEL_PATH, vectorizer_path: str = VEC_PATH):
        self.model_path = model_path
        self.vectorizer_path = vectorizer_path
        self.model = None
        self.vectorizer = None
        self.metrics = {}
        self.load_model()

    def load_model(self):
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path):
                self.model = joblib.load(self.model_path)
                self.vectorizer = joblib.load(self.vectorizer_path)
            if os.path.exists(METRICS_PATH):
                with open(METRICS_PATH, "r", encoding="utf-8") as f:
                    self.metrics = json.load(f)
        except Exception as e:
            print(f"[!] Warning: Could not load saved ML model: {e}")
            self.model = None
            self.vectorizer = None

    def predict_proba(self, text: str) -> Dict[str, float]:
        """
        Returns probability dictionary for each category (0.0 to 1.0).
        """
        cleaned = clean_text(text)
        if not cleaned:
            return {cat: 0.0 for cat in CATEGORIES}

        scores = {cat: 0.0 for cat in CATEGORIES}

        if self.model is not None and self.vectorizer is not None:
            try:
                tfidf_vec = self.vectorizer.transform([cleaned])
                probas = self.model.predict_proba(tfidf_vec) # List of (N, 2) arrays for OneVsRest
                
                # In OneVsRestClassifier with predict_proba, probas is an array of shape (N_samples, N_classes)
                # or list of arrays depending on sklearn version
                if isinstance(probas, list):
                    for i, cat in enumerate(CATEGORIES):
                        if i < len(probas):
                            scores[cat] = float(probas[i][0][1]) if probas[i].shape[1] > 1 else float(probas[i][0][0])
                elif isinstance(probas, np.ndarray):
                    for i, cat in enumerate(CATEGORIES):
                        if i < probas.shape[1]:
                            scores[cat] = float(probas[0][i])
            except Exception as e:
                print(f"[!] ML prediction error: {e}")
                scores = self._fallback_rule_scores(cleaned)
        else:
            scores = self._fallback_rule_scores(cleaned)

        # Enhance with transparent trigger word boosts to ensure high precision on obvious ad patterns
        for cat in CATEGORIES:
            triggers = extract_trigger_keywords(cleaned, cat)
            if triggers:
                boost = min(0.35, len(triggers) * 0.15)
                scores[cat] = min(0.99, max(scores[cat], 0.60 + boost))

        # Clamp and round
        return {cat: round(float(np.clip(val, 0.0, 1.0)), 3) for cat, val in scores.items()}

    def _fallback_rule_scores(self, text: str) -> Dict[str, float]:
        scores = {}
        for cat in CATEGORIES:
            triggers = extract_trigger_keywords(text, cat)
            if triggers:
                scores[cat] = min(0.95, 0.5 + len(triggers) * 0.2)
            else:
                scores[cat] = 0.05
        return scores

    def analyze_and_explain(self, text: str, threshold: float = 0.40) -> Dict[str, Any]:
        """
        Runs prediction, identifies active signals above threshold,
        and constructs user-friendly, non-accusatory explanations.
        """
        probas = self.predict_proba(text)
        active_signals = []
        detailed_explanations = []

        for cat in CATEGORIES:
            score = probas.get(cat, 0.0)
            if cat == "neutral":
                continue

            triggers = extract_trigger_keywords(text, cat)
            is_active = score >= threshold or len(triggers) > 0

            if is_active:
                display_name = CATEGORY_DISPLAY_NAMES.get(cat, cat.capitalize())
                description = CATEGORY_DESCRIPTIONS.get(cat, "")
                
                # Construct objective explanation
                if triggers:
                    trigger_str = ", ".join([f"'{t.upper()}'" for t in triggers[:3]])
                    explanation = f"{display_name} signal detected because the advertisement uses phrases such as {trigger_str}."
                else:
                    explanation = f"{display_name} signal detected based on language patterns matching promotional persuasion models."

                active_signals.append({
                    "category": cat,
                    "display_name": display_name,
                    "score": score,
                    "percentage": int(score * 100),
                    "description": description,
                    "trigger_phrases": triggers,
                    "explanation": explanation
                })
                detailed_explanations.append(explanation)

        # Sort by score descending
        active_signals.sort(key=lambda x: x["score"], reverse=True)

        return {
            "manipulation_scores": probas,
            "detected_signals": active_signals,
            "signal_count": len(active_signals),
            "explanations": detailed_explanations
        }

    def get_info(self) -> Dict[str, Any]:
        return {
            "model_version": self.metrics.get("model_version", "1.0.0-tfidf-logistic"),
            "model_architecture": "TF-IDF (1-2 ngrams) + Multi-label OneVsRest Logistic Regression",
            "future_upgrade_path": "DistilBERT / RoBERTa multi-label sequence classification",
            "is_trained": self.model is not None,
            "classes": CATEGORIES,
            "category_display_names": CATEGORY_DISPLAY_NAMES,
            "metrics": self.metrics,
            "trained_at": self.metrics.get("trained_at", "N/A")
        }

# Global singleton
classifier = AdLanguageClassifier()
