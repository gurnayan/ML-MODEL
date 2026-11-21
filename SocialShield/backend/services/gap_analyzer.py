from typing import List, Dict, Any, Optional

class GapAnalyzer:
    """
    Evaluates the visual prominence disparity between detected claims and qualifications.
    Generates actionable transparency signals and objective consumer checklists.
    """

    def analyze_gap(
        self,
        claims: List[Dict[str, Any]],
        qualifications: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        has_gap = False
        warnings = []
        explanations = []
        prominence_ratio = 1.0
        area_ratio = 1.0
        primary_claim_text = ""
        primary_qual_text = ""
        claim_prominence_level = "N/A"
        qual_prominence_level = "N/A"
        claim_score = 0.0
        qual_score = 0.0

        if claims:
            # Pick highest prominence claim
            primary_claim = max(claims, key=lambda c: c.get("prominence_score", 0))
            primary_claim_text = primary_claim.get("text", "")
            claim_prominence_level = primary_claim.get("prominence_level", "HIGH")
            claim_score = primary_claim.get("prominence_score", 80.0)

        if qualifications:
            # Pick lowest prominence qualification to highlight fine print
            primary_qual = min(qualifications, key=lambda q: q.get("prominence_score", 100))
            primary_qual_text = primary_qual.get("text", "")
            qual_prominence_level = primary_qual.get("prominence_level", "LOW")
            qual_score = primary_qual.get("prominence_score", 25.0)

        # Gap Evaluation
        if claims and qualifications:
            prominence_ratio = round(claim_score / max(1.0, qual_score), 2)
            c_area = primary_claim.get("bbox", {}).get("area", 1)
            q_area = primary_qual.get("bbox", {}).get("area", 1)
            area_ratio = round(c_area / max(1.0, q_area), 2)

            if (claim_prominence_level in ["HIGH", "MEDIUM"] and qual_prominence_level == "LOW") or prominence_ratio >= 2.0:
                has_gap = True
                warnings.append("Potential claim–qualification prominence gap detected")
                explanations.append(
                    f"The advertisement presents a prominent promotional claim ('{primary_claim_text[:45]}...') while the detected qualifying information ('{primary_qual_text[:45]}...') appears substantially less visually prominent."
                )
        elif claims and not qualifications:
            # Ad makes promotional claim without any detected qualification
            explanations.append("Promotional claim detected. No explicit qualifying disclaimer was detected in the visible text.")

        checklist = [
            "Read the complete qualification and fine-print text carefully.",
            "Check the source, sample size, and clinical/empirical basis of the promotional claim.",
            "Verify whether the claim applies universally to all customers or only under restricted eligibility conditions.",
            "Look for independent supporting evidence, reviews, or regulatory compliance disclosures."
        ]

        return {
            "has_gap": has_gap,
            "signal_title": "Potential claim–qualification prominence gap detected" if has_gap else "Balanced visual presentation",
            "signal_status": "GAP_DETECTED" if has_gap else ("QUALIFICATION_PRESENT" if qualifications else "CLAIM_ONLY"),
            "primary_claim": primary_claim_text,
            "primary_qualification": primary_qual_text,
            "claim_prominence": claim_prominence_level,
            "qualification_prominence": qual_prominence_level,
            "claim_score": claim_score,
            "qualification_score": qual_score,
            "prominence_ratio": prominence_ratio,
            "area_ratio": area_ratio,
            "warnings": warnings,
            "explanations": explanations,
            "what_to_check": checklist
        }

gap_analyzer = GapAnalyzer()
