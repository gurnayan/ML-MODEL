import os
import re
import pandas as pd
from typing import Dict, Any, List

try:
    import jieba
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
RAW_MMFA_DIR = os.path.join(PROJECT_ROOT, "ml", "data", "mmfa_raw")
OUTPUT_CSV = os.path.join(PROJECT_ROOT, "ml", "data", "mmfa_processed.csv")
INTEGRATED_CSV = os.path.join(PROJECT_ROOT, "ml", "data", "integrated_ad_dataset.csv")
BASELINE_CSV = os.path.join(PROJECT_ROOT, "ml", "data", "ad_language_dataset.csv")

def segment_text(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        return ""
    if JIEBA_AVAILABLE and re.search(r'[\u4e00-\u9fff]', text):
        return " ".join(jieba.cut(text))
    return text

def parse_mmfa_samples(file_path: str) -> pd.DataFrame:
    print(f"[*] Parsing MMFA dataset from {file_path}...")
    df = pd.read_excel(file_path)
    
    rows = []
    for _, row in df.iterrows():
        raw_text = str(row.get('content_cleaned', '')).strip()
        label = int(row.get('label', 0))

        if len(raw_text) < 5:
            continue

        # Segment with jieba if Chinese characters present
        segmented = segment_text(raw_text)

        # Multi-label assignment based on regulatory violation characteristics
        if label == 1:
            # Misleading medical / food claim (violates health advertising standards)
            urgency = 1 if any(k in raw_text for k in ['快速', '立即', '限時', '秒', '天內', '速效']) else 0
            fomo = 1 if any(k in raw_text for k in ['搶購', '限量', '熱銷', '唯一']) else 0
            social_pressure = 1 if any(k in raw_text for k in ['專家推薦', '醫師認證', '萬人見證', '好評']) else 0
            fear = 1 if any(k in raw_text for k in ['危險', '疾病', '癌', '病變', '失控', '傷害']) else 0
            sensationalism = 1 # Efficacy exaggeration is primary label=1 driver
            clickbait = 1 if any(k in raw_text for k in ['驚人', '震撼', '神奇', '秘密', '原來']) else 0
            neutral = 0
        else:
            # Compliant / normal ad
            urgency = 0
            fomo = 0
            social_pressure = 0
            fear = 0
            sensationalism = 0
            clickbait = 0
            neutral = 1

        rows.append({
            'text': segmented,
            'urgency': urgency,
            'fomo': fomo,
            'social_pressure': social_pressure,
            'fear': fear,
            'sensationalism': sensationalism,
            'clickbait': clickbait,
            'neutral': neutral
        })

    result_df = pd.DataFrame(rows)
    print(f"[+] Loaded {len(result_df)} samples from {file_path}")
    return result_df

def build_integrated_dataset():
    train_excel = os.path.join(RAW_MMFA_DIR, "train_Data.xlsx")
    test_excel = os.path.join(RAW_MMFA_DIR, "test_sample.xlsx")

    mmfa_dfs = []
    if os.path.exists(train_excel):
        mmfa_dfs.append(parse_mmfa_samples(train_excel))
    if os.path.exists(test_excel):
        mmfa_dfs.append(parse_mmfa_samples(test_excel))

    if mmfa_dfs:
        mmfa_combined = pd.concat(mmfa_dfs, ignore_index=True)
        mmfa_combined.to_csv(OUTPUT_CSV, index=False)
        print(f"[+] Saved processed MMFA dataset to: {OUTPUT_CSV}")
    else:
        mmfa_combined = pd.DataFrame()

    # Merge with English baseline dataset
    if os.path.exists(BASELINE_CSV):
        baseline_df = pd.read_csv(BASELINE_CSV)
        integrated = pd.concat([baseline_df, mmfa_combined], ignore_index=True)
    else:
        integrated = mmfa_combined

    integrated.to_csv(INTEGRATED_CSV, index=False)
    print(f"[+] Successfully built integrated dataset at {INTEGRATED_CSV} with {len(integrated)} total samples!")
    return integrated

if __name__ == "__main__":
    build_integrated_dataset()
