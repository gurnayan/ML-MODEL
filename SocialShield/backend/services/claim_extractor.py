import re
from typing import List, Dict, Any, Tuple

# Patterns that indicate strong promotional claims
PROMOTIONAL_CLAIM_PATTERNS = [
    r'\b(?:\d+%\s*(?:off|effective|guaranteed|faster|cheaper|discount|cashback|savings))\b',
    r'\b(?:lose\s+\d+\s*(?:kg|lbs|pounds|kilos)\s+in\s+\d+\s*(?:days|weeks))\b',
    r'\b(?:no\.?\s*1|#1|best|top\s*rated|guaranteed\s*results|miracle|breakthrough)\b',
    r'\b(?:up\s*to\s*\d+%\s*off|free\s+[a-z]+|save\s*\$\d+|\$\d+\s*(?:per|/)\s*(?:mo|month|week))\b',
    r'\b(?:earn\s*\$\d+|zero\s*down|unlimited\s+[a-z]+|erase\s+wrinkles|double\s+your)\b',
    r'\b(?:100%\s*(?:money\s*back|satisfaction|guaranteed|natural|pure))\b'
]

# Patterns that indicate disclaimers, stipulations, conditions, or qualifications
QUALIFICATION_PATTERNS = [
    r'(?:\*|\bterms\s+and\s+conditions\s+apply\b|\bconditions\s+apply\b|\bt&c\s+apply\b|\bterms\s+apply\b)',
    r'\b(?:results\s+(?:may\s+vary|based\s+on))\b',
    r'\b(?:based\s+on\s+(?:a\s+study|selected|an\s+independent|clinical|\d+))\b',
    r'\b(?:individual\s+results\s+may\s+vary)\b',
    r'\b(?:subject\s+to\s+(?:eligibility|credit|status|terms|approval))\b',
    r'\b(?:limited\s+(?:availability|time\s+only|quantities|stock))\b',
    r'\b(?:additional\s+(?:charges|fees|taxes)\s+may\s+apply)\b',
    r'\b(?:offer\s+valid\s+(?:for|while))\b',
    r'\b(?:illustrative\s+purposes\s+only|for\s+demonstration\s+purposes)\b',
    r'\b(?:selected\s+products\s+only|participating\s+locations|select\s+styles)\b',
    r'\b(?:speeds\s+reduced|reduced\s+to|kbps|gb\s+of|monthly\s+data)\b',
    r'\b(?:requires\s+\d+|requires\s+tier|agreement|contract|minimum\s+monthly|cancel\s+anytime)\b',
    r'\b(?:earnings\s+disclaimer|typical\s+student|port\s+taxes|dealer\s+(?:doc\s+)?fee)\b',
    r'\b(?:assumes\s+\d+\s+hours|survey\s+conducted|while\s+supplies\s+last)\b'
]

class ClaimExtractor:
    """
    Identifies promotional claims and qualifying / disclaimer statements
    from OCR text regions and layout geometry.
    """

    def is_promotional_claim(self, text: str, prominence_score: float) -> Tuple[bool, float]:
        cleaned = text.strip()
        if len(cleaned) < 4:
            return False, 0.0

        confidence = 0.0
        lowered = cleaned.lower()

        # Check regex promotional claim patterns
        for pat in PROMOTIONAL_CLAIM_PATTERNS:
            if re.search(pat, lowered, re.IGNORECASE):
                confidence += 0.50
                break

        # High visual prominence or ALL CAPS headline boosts claim probability
        if prominence_score >= 65:
            confidence += 0.35
        elif prominence_score >= 40:
            confidence += 0.15

        if cleaned.isupper() and len(cleaned.split()) >= 2:
            confidence += 0.20

        if "!" in cleaned or "%" in cleaned or "$" in cleaned:
            confidence += 0.15

        # Disqualify if it's explicitly a disclaimer
        for q_pat in QUALIFICATION_PATTERNS:
            if re.search(q_pat, lowered, re.IGNORECASE):
                return False, 0.0

        is_claim = confidence >= 0.40
        return is_claim, min(1.0, confidence)

    def is_qualification(self, text: str, prominence_score: float) -> Tuple[bool, float]:
        cleaned = text.strip()
        if len(cleaned) < 3:
            return False, 0.0

        confidence = 0.0
        lowered = cleaned.lower()

        # Check qualification patterns
        for pat in QUALIFICATION_PATTERNS:
            if re.search(pat, lowered, re.IGNORECASE):
                confidence += 0.65
                break

        # Check asterisk or footnote start
        if cleaned.startswith("*") or cleaned.startswith("†") or cleaned.startswith("‡"):
            confidence += 0.40

        # Small font / low prominence at bottom of ad strongly suggests qualification
        if prominence_score < 40:
            confidence += 0.25
        elif prominence_score < 60:
            confidence += 0.10

        # Common qualification keywords
        qual_keywords = ["disclaimer", "eligibility", "exception", "excludes", "varies", "non-refundable"]
        for kw in qual_keywords:
            if kw in lowered:
                confidence += 0.30
                break

        is_qual = confidence >= 0.45
        return is_qual, min(1.0, confidence)

    def extract_claims_and_qualifications(
        self,
        regions: List[Dict[str, Any]],
        prominence_map: Dict[int, Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Classifies each region into Main Claims, Qualifications, or General Text.
        """
        claims = []
        qualifications = []

        for reg in regions:
            reg_id = reg.get("region_id", 0)
            text = reg.get("text", "").strip()
            prom_data = prominence_map.get(reg_id, {"prominence_score": 50.0, "prominence_level": "MEDIUM"})
            p_score = prom_data["prominence_score"]
            p_level = prom_data["prominence_level"]

            is_qual, q_conf = self.is_qualification(text, p_score)
            if is_qual:
                qualifications.append({
                    "id": reg_id,
                    "text": text,
                    "confidence": round(q_conf, 2),
                    "prominence_score": p_score,
                    "prominence_level": p_level,
                    "bbox": reg.get("bbox", {}),
                    "vertical_position": reg.get("vertical_position", "bottom")
                })
                continue

            is_claim, c_conf = self.is_promotional_claim(text, p_score)
            if is_claim:
                claims.append({
                    "id": reg_id,
                    "text": text,
                    "confidence": round(c_conf, 2),
                    "prominence_score": p_score,
                    "prominence_level": p_level,
                    "bbox": reg.get("bbox", {}),
                    "vertical_position": reg.get("vertical_position", "top")
                })

        # If no explicit claims found via pattern, pick top highest-prominence block as primary headline
        if not claims and regions:
            sorted_by_prom = sorted(
                regions,
                key=lambda r: prominence_map.get(r.get("region_id", 0), {}).get("prominence_score", 0),
                reverse=True
            )
            for candidate in sorted_by_prom:
                cand_id = candidate.get("region_id", 0)
                cand_text = candidate.get("text", "").strip()
                # Skip if already in qualifications
                if any(q["id"] == cand_id for q in qualifications):
                    continue
                if len(cand_text.split()) >= 2:
                    p_info = prominence_map.get(cand_id, {"prominence_score": 75.0, "prominence_level": "HIGH"})
        # Deduplicate qualifications and claims that refer to the same region
        claims = self._deduplicate_items(claims)
        qualifications = self._deduplicate_items(qualifications)

        return claims, qualifications

    def _deduplicate_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not items:
            return []
        unique = []
        for itm in items:
            text_norm = itm["text"].lower().strip("\"' *†‡")
            # Check if an existing item already contains or matches this text
            duplicate = False
            for u in unique:
                u_norm = u["text"].lower().strip("\"' *†‡")
                if text_norm in u_norm or u_norm in text_norm:
                    duplicate = True
                    # Keep the longer / cleaner one
                    if len(itm["text"]) > len(u["text"]):
                        u["text"] = itm["text"]
                        u["bbox"] = itm["bbox"]
                        u["prominence_score"] = itm["prominence_score"]
                        u["prominence_level"] = itm["prominence_level"]
                    break
            if not duplicate:
                unique.append(itm)
        return unique

claim_extractor = ClaimExtractor()
