import os
import cv2
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime

from cv.ocr import ocr_processor
from cv.text_regions import analyze_spatial_layout
from cv.prominence import calculate_prominence_score, render_annotated_ad
from ml.models.classifier import classifier
from backend.services.claim_extractor import claim_extractor
from backend.services.gap_analyzer import gap_analyzer

class AnalysisPipeline:
    def __init__(self):
        pass

    def run_analysis(self, image_input: Any, original_filename: str = "upload.jpg") -> Dict[str, Any]:
        """
        Executes the end-to-end SocialShield AI transparency analysis:
        1. OCR Text & Bounding Boxes
        2. Spatial Geometry & Relative Sizing
        3. Prominence Scoring (0-100 & High/Med/Low)
        4. Claim & Qualification Extraction
        5. Claim-Qualification Prominence Gap Analysis
        6. NLP Multi-label Persuasive Language Classification
        7. Visual Annotation Overlay (Base64)
        """
        # 1. OCR Extraction
        ocr_result = ocr_processor.extract_text_and_boxes(image_input)
        full_text = ocr_result.get("full_text", "")
        text_blocks = ocr_result.get("text_blocks", [])
        img_dims = ocr_result.get("image_dimensions", {"width": 1000, "height": 1000})

        # 2. Spatial Layout Analysis
        layout = analyze_spatial_layout(text_blocks, img_dims)
        max_area = layout.get("max_area", 1000)
        max_font_h = layout.get("max_font_height", 24)
        regions = layout.get("regions", [])

        # 3. Visual Prominence Calculation per region
        prominence_map = {}
        for reg in regions:
            r_id = reg.get("region_id", 0)
            p_data = calculate_prominence_score(
                reg,
                max_area=max_area,
                max_font_height=max_font_h,
                img_height=img_dims.get("height", 1000)
            )
            prominence_map[r_id] = p_data
            reg["prominence_score"] = p_data["prominence_score"]
            reg["prominence_level"] = p_data["prominence_level"]
            reg["prominence_metrics"] = p_data["metrics"]

        # 4. Claim & Qualification Detection
        claims, qualifications = claim_extractor.extract_claims_and_qualifications(regions, prominence_map)

        # 5. Gap Analysis
        gap_res = gap_analyzer.analyze_gap(claims, qualifications)

        # 6. ML Persuasive Language Multi-label Analysis
        ml_res = classifier.analyze_and_explain(full_text)

        # Aggregate warnings and explanations
        all_warnings = list(gap_res.get("warnings", []))
        all_explanations = list(gap_res.get("explanations", []))
        all_explanations.extend(ml_res.get("explanations", []))

        # 7. Render Annotated Visual Overlay
        annotated_image_b64 = render_annotated_ad(
            image_input=image_input,
            claims=claims,
            qualifications=qualifications
        )

        return {
            "original_filename": original_filename,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "model_version": classifier.get_info().get("model_version", "1.0.0-tfidf-logistic"),
            "extracted_text": full_text,
            "text_blocks_count": len(text_blocks),
            "main_claims": claims,
            "qualifications": qualifications,
            "visual_analysis": {
                "image_dimensions": img_dims,
                "regions": regions,
                "max_text_area_px": max_area,
                "max_font_height_px": max_font_h,
                "primary_claim_prominence": gap_res.get("claim_prominence", "N/A"),
                "primary_qualification_prominence": gap_res.get("qualification_prominence", "N/A"),
                "prominence_ratio": gap_res.get("prominence_ratio", 1.0),
                "area_ratio": gap_res.get("area_ratio", 1.0),
                "has_prominence_gap": gap_res.get("has_gap", False)
            },
            "manipulation_scores": ml_res.get("manipulation_scores", {}),
            "detected_signals": ml_res.get("detected_signals", []),
            "gap_analysis": gap_res,
            "warnings": all_warnings,
            "explanation": all_explanations,
            "what_to_check": gap_res.get("what_to_check", []),
            "annotated_image": annotated_image_b64
        }

pipeline = AnalysisPipeline()
