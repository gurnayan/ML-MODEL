import os
import json
import joblib
import pandas as pd
from sklearn.metrics import classification_report, multilabel_confusion_matrix, hamming_loss, precision_recall_fscore_support
from ml.preprocessing.text_cleaner import clean_text, CATEGORIES

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "ml", "models")
DATA_PATH = os.path.join(PROJECT_ROOT, "ml", "data", "ad_language_dataset.csv")

def evaluate_saved_model():
    model_path = os.path.join(MODELS_DIR, "model.joblib")
    vec_path = os.path.join(MODELS_DIR, "vectorizer.joblib")
    metrics_path = os.path.join(MODELS_DIR, "metrics.json")
    
    if not os.path.exists(model_path) or not os.path.exists(vec_path):
        raise FileNotFoundError("Trained model or vectorizer not found. Please train first.")
        
    model = joblib.load(model_path)
    vectorizer = joblib.load(vec_path)
    
    df = pd.read_csv(DATA_PATH)
    df["clean_text"] = df["text"].apply(clean_text)
    
    labels = [cat for cat in CATEGORIES if cat in df.columns]
    X = df["clean_text"].values
    Y = df[labels].values
    
    X_tfidf = vectorizer.transform(X)
    Y_pred = model.predict(X_tfidf)
    Y_pred_proba = model.predict_proba(X_tfidf)
    
    report = classification_report(Y, Y_pred, target_names=labels, output_dict=True, zero_division=0)
    cm = multilabel_confusion_matrix(Y, Y_pred)
    h_loss = hamming_loss(Y, Y_pred)
    
    eval_results = {
        "dataset_size": len(df),
        "hamming_loss": round(float(h_loss), 4),
        "classification_report": report,
        "confusion_matrices": {label: cm[i].tolist() for i, label in enumerate(labels)}
    }
    
    print("=== Model Evaluation Report ===")
    print(f"Dataset Size: {len(df)}")
    print(f"Hamming Loss: {round(float(h_loss), 4)}")
    print(classification_report(Y, Y_pred, target_names=labels, zero_division=0))
    
    return eval_results

if __name__ == "__main__":
    evaluate_saved_model()
