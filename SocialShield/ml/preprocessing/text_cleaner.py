import re
import string
from typing import List, Dict, Any

try:
    import jieba
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False

CATEGORIES = [
    "urgency",
    "fomo",
    "social_pressure",
    "fear",
    "sensationalism",
    "clickbait",
    "neutral"
]

CATEGORY_DISPLAY_NAMES = {
    "urgency": "Urgency & Immediate Action",
    "fomo": "Fear of Missing Out (FOMO)",
    "social_pressure": "Social Proof & Pressure",
    "fear": "Fear & Risk Amplification",
    "sensationalism": "Sensationalism & Exaggeration",
    "clickbait": "Clickbait & Curiosity Gaps",
    "neutral": "Informational / Standard Terms"
}

CATEGORY_DESCRIPTIONS = {
    "urgency": "Encourages rapid decision-making with countdowns, deadlines, or limited inventory cues.",
    "fomo": "Highlights scarcity or rapid adoption to induce anxiety about missing out.",
    "social_pressure": "Uses crowd adoption, peer validation, or isolation framing to influence action.",
    "fear": "Emphasizes negative outcomes, hazards, or vulnerabilities to compel protection.",
    "sensationalism": "Uses high-potency superlatives, miracle framing, or emotional hyperbole.",
    "clickbait": "Withholds key information or uses dramatic intrigue to force engagement.",
    "neutral": "Factual description, standard operational terms, or routine qualifications."
}

# Explicit keyword indicators used for transparent explanation extraction (English + Multilingual)
CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "urgency": [
        "act now", "limited time", "flash sale", "expires", "midnight",
        "last chance", "hurry", "final clearance", "buy one get one", "don't wait",
        "today only", "time is running out", "clock is ticking", "rush your order",
        "only a few left", "final call", "immediately", "urgent", "24 hours",
        "ending soon", "last day", "doorbuster", "stop scrolling", "快速", "立即", "限時", "速效"
    ],
    "fomo": [
        "don't miss out", "before it runs out", "everyone is buying", "exclusive",
        "limited seats", "secret", "don't get left behind", "pre-order discount",
        "be the first", "while supplies last", "before we sell out", "missing out",
        "doorbuster", "exclusive reservation", "搶購", "限量", "熱銷"
    ],
    "social_pressure": [
        "everyone is", "join over", "satisfied customers", "rated #1",
        "thousands of", "nine out of ten", "over 100,000", "trusted by",
        "your competitors", "millions of", "join the revolution", "community",
        "everybody", "popular choice", "endorsed by", "loved by millions", "專家推薦", "醫師認證", "萬人見證"
    ],
    "fear": [
        "don't risk", "losing your", "plumbing disasters", "throwing your money",
        "contaminated", "danger", "destroying", "silent killer", "fail when you need",
        "mistake every", "identity theft", "cyber criminals", "at risk",
        "disaster strikes", "unclaimed tax", "regret missing", "warning", "危險", "疾病", "失控", "傷害"
    ],
    "sensationalism": [
        "miraculous", "breakthrough", "stunned", "unbelievable", "shocking",
        "miracle", "revolutionary", "dissolves", "never suffer", "mind-blowing",
        "game changer", "secret billionaires", "completely speechless",
        "historic", "erases wrinkles", "magic tea", "absolute game changer", "guaranteed", "特效", "根治", "神奇"
    ],
    "clickbait": [
        "you won't believe", "the shocking truth", "why is everyone", "5-second trick",
        "the secret", "what happened to", "what they found inside", "the one mistake",
        "dirt-cheap item", "tiktok is raving", "bizarre nightly routine",
        "never reveal", "how this 22-year-old", "are you making these", "驚人", "震撼", "秘密", "原來"
    ]
}

def clean_text(text: str) -> str:
    """
    Cleans and normalizes text for NLP feature extraction.
    Supports English & Chinese segmentation via jieba.
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    
    # Standardize whitespace and linebreaks
    text = re.sub(r'\s+', ' ', text)
    
    # Normalize quotes and special characters
    text = text.replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'")

    # Segment with jieba if Chinese characters present
    if JIEBA_AVAILABLE and re.search(r'[\u4e00-\u9fff]', text):
        text = " ".join(jieba.cut(text))
    
    return text.strip()

def tokenize_simple(text: str) -> List[str]:
    """
    Lightweight regex tokenizer for rule checks.
    """
    cleaned = clean_text(text).lower()
    return re.findall(r'\b[a-z0-9%$]+\b', cleaned)

def extract_trigger_keywords(text: str, category: str) -> List[str]:
    """
    Finds exact matching keyword phrases from the category dictionary in the given text.
    Used for transparent explanatory output.
    """
    if not text or category not in CATEGORY_KEYWORDS:
        return []
    
    lowered = text.lower()
    found = []
    for kw in CATEGORY_KEYWORDS[category]:
        if re.search(r'\b' + re.escape(kw) + r'\b', lowered, re.IGNORECASE) or kw in lowered:
            found.append(kw)
    return found
