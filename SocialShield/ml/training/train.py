import os
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_recall_fscore_support,
    hamming_loss,
    classification_report,
    multilabel_confusion_matrix
)

from ml.preprocessing.text_cleaner import clean_text, CATEGORIES

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
INTEGRATED_DATA_PATH = os.path.join(PROJECT_ROOT, "ml", "data", "integrated_ad_dataset.csv")
BASELINE_DATA_PATH = os.path.join(PROJECT_ROOT, "ml", "data", "ad_language_dataset.csv")
MODELS_DIR = os.path.join(PROJECT_ROOT, "ml", "models")

os.makedirs(MODELS_DIR, exist_ok=True)

MODEL_VERSION = "1.2.0-mmfa-integrated"

def train_model(data_path: str = None):
    if data_path is None:
        data_path = INTEGRATED_DATA_PATH if os.path.exists(INTEGRATED_DATA_PATH) else BASELINE_DATA_PATH

    print(f"[*] Loading dataset from: {data_path}")
    df = pd.read_csv(data_path)
    
    # Clean text
    df["clean_text"] = df["text"].astype(str).apply(clean_text)
    
    # Target categories
    labels = [cat for cat in CATEGORIES if cat in df.columns]
    X = df["clean_text"].values
    Y = df[labels].values
    
    print(f"[*] Dataset shape: {df.shape}, Targets: {labels}")
    
    # Train / Val / Test split (70% train, 15% val, 15% test)
    X_train_val, X_test, Y_train_val, Y_test = train_test_split(
        X, Y, test_size=0.15, random_state=42, shuffle=True
    )
    X_train, X_val, Y_train, Y_val = train_test_split(
        X_train_val, Y_train_val, test_size=0.176, random_state=42, shuffle=True
    )
    
    print(f"[*] Splits - Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
    
    # Vectorizer (supports n-grams and sublinear TF scaling)
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_features=5000,
        sublinear_tf=True
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_val_tfidf = vectorizer.transform(X_val)
    X_test_tfidf = vectorizer.transform(X_test)
    
    # Model
    base_clf = LogisticRegression(
        C=2.0,
        max_iter=1000,
        solver="liblinear",
        class_weight="balanced",
        random_state=42
    )
    
    ovr_model = OneVsRestClassifier(base_clf)
    ovr_model.fit(X_train_tfidf, Y_train)
    
    # Evaluate on Test Set
    Y_pred = ovr_model.predict(X_test_tfidf)
    Y_pred_proba = ovr_model.predict_proba(X_test_tfidf)
    
    # Metrics
    prec_macro, rec_macro, f1_macro, _ = precision_recall_fscore_support(
        Y_test, Y_pred, average="macro", zero_division=0
    )
    prec_micro, rec_micro, f1_micro, _ = precision_recall_fscore_support(
        Y_test, Y_pred, average="micro", zero_division=0
    )
    h_loss = float(hamming_loss(Y_test, Y_pred))
    
    per_class_p, per_class_r, per_class_f1, per_class_supp = precision_recall_fscore_support(
        Y_test, Y_pred, average=None, zero_division=0
    )
    
    per_class_metrics = {}
    for i, label in enumerate(labels):
        per_class_metrics[label] = {
            "precision": round(float(per_class_p[i]), 4),
            "recall": round(float(per_class_r[i]), 4),
            "f1_score": round(float(per_class_f1[i]), 4),
            "support": int(per_class_supp[i])
        }
    
    confusion_matrices = multilabel_confusion_matrix(Y_test, Y_pred)
    cm_dict = {}
    for i, label in enumerate(labels):
        cm_dict[label] = confusion_matrices[i].tolist()
    
    metrics = {
        "model_version": MODEL_VERSION,
        "model_type": "OneVsRestClassifier(LogisticRegression)",
        "vectorizer_type": "TfidfVectorizer(ngram_range=(1,2))",
        "dataset_source": "MMFA-2025 (Taipei Medical University) + Multi-Label Ad Transparency Dataset",
        "dataset_citation": "Shao, H.-L. (2025). Misleading Medical and Food Advertisements Dataset (MMFA-2025). Taipei Medical University.",
        "vocabulary_size": len(vectorizer.vocabulary_),
        "num_samples_total": len(df),
        "num_samples_train": len(X_train),
        "num_samples_val": len(X_val),
        "num_samples_test": len(X_test),
        "macro_precision": round(float(prec_macro), 4),
        "macro_recall": round(float(rec_macro), 4),
        "macro_f1": round(float(f1_macro), 4),
        "micro_f1": round(float(f1_micro), 4),
        "hamming_loss": round(h_loss, 4),
        "per_class_metrics": per_class_metrics,
        "confusion_matrices": cm_dict,
        "classes": labels,
        "trained_at": datetime.utcnow().isoformat() + "Z"
    }
    
    # Save artifacts
    model_path = os.path.join(MODELS_DIR, "model.joblib")
    vec_path = os.path.join(MODELS_DIR, "vectorizer.joblib")
    metrics_path = os.path.join(MODELS_DIR, "metrics.json")
    
    joblib.dump(ovr_model, model_path)
    joblib.dump(vectorizer, vec_path)
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"[+] Model saved to: {model_path}")
    print(f"[+] Vectorizer saved to: {vec_path}")
    print(f"[+] Metrics saved to: {metrics_path}")
    print(f"[+] Macro F1: {metrics['macro_f1']}, Micro F1: {metrics['micro_f1']}")
    
    return metrics

if __name__ == "__main__":
    train_model()
