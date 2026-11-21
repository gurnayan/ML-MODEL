import cv2
import base64
import numpy as np
from typing import List, Dict, Any, Tuple, Optional

def calculate_prominence_score(
    region: Dict[str, Any],
    max_area: float,
    max_font_height: float,
    img_height: int = 1000
) -> Dict[str, Any]:
    """
    Calculates a normalized visual prominence score (0 to 100) and discrete level
    based on relative text area, font height, and vertical positioning.
    
    Formula weights:
    - 45% Font height relative to max font height in the ad
    - 35% Bounding-box area relative to max text region
    - 20% Position weight (hero/top/center = 1.0, middle = 0.85, footer/bottom = 0.50)
    """
    box = region.get("bbox", {})
    area = box.get("area", 0)
    font_h = region.get("estimated_font_height", box.get("height", 0))
    y_pos = box.get("y", 0)

    rel_area = min(1.0, area / max(1.0, max_area))
    rel_font = min(1.0, font_h / max(1.0, max_font_height))

    # Vertical position weight
    norm_y = y_pos / max(1, img_height)
    if norm_y < 0.40:
        pos_weight = 1.0   # Hero banner / Top
    elif norm_y < 0.75:
        pos_weight = 0.85  # Middle body
    else:
        pos_weight = 0.50  # Bottom / Footer fine-print

    # Weighted composite score
    composite_raw = (0.45 * rel_font) + (0.35 * rel_area) + (0.20 * pos_weight)
    score_100 = round(float(np.clip(composite_raw * 100, 0, 100)), 1)

    if score_100 >= 65:
        level = "HIGH"
    elif score_100 >= 38:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "prominence_score": score_100,
        "prominence_level": level,
        "metrics": {
            "relative_font_height": round(rel_font, 3),
            "relative_area": round(rel_area, 3),
            "position_multiplier": pos_weight,
            "bounding_box_area_px": area,
            "font_height_px": font_h
        }
    }

def compare_prominence(claim_prominence: Dict[str, Any], qual_prominence: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compares visual prominence between a claim and its qualification.
    """
    c_score = claim_prominence.get("prominence_score", 50.0)
    q_score = qual_prominence.get("prominence_score", 50.0)
    
    c_area = claim_prominence.get("metrics", {}).get("bounding_box_area_px", 1)
    q_area = qual_prominence.get("metrics", {}).get("bounding_box_area_px", 1)
    
    ratio = round(c_score / max(1.0, q_score), 2)
    area_ratio = round(c_area / max(1.0, q_area), 2)
    
    has_gap = False
    c_lvl = claim_prominence.get("prominence_level", "MEDIUM")
    q_lvl = qual_prominence.get("prominence_level", "MEDIUM")
    
    if (c_lvl in ["HIGH", "MEDIUM"] and q_lvl == "LOW") or ratio >= 2.2 or area_ratio >= 3.0:
        has_gap = True

    return {
        "claim_level": c_lvl,
        "qualification_level": q_lvl,
        "claim_score": c_score,
        "qualification_score": q_score,
        "prominence_ratio": ratio,
        "area_ratio": area_ratio,
        "has_prominence_gap": has_gap
    }

def render_annotated_ad(
    image_input: Any,
    claims: List[Dict[str, Any]],
    qualifications: List[Dict[str, Any]],
    triggers: Optional[List[Dict[str, Any]]] = None
) -> str:
    """
    Draws styled bounding boxes, overlays, and category tags onto the advertisement image.
    Returns base64 encoded JPEG/PNG.
    """
    if isinstance(image_input, str):
        img = cv2.imread(image_input)
    elif isinstance(image_input, np.ndarray):
        img = image_input.copy()
    else:
        return ""

    if img is None:
        return ""

    annotated = img.copy()
    h_img, w_img = annotated.shape[:2]

    # Draw Qualifications (Amber/Orange)
    # BGR format: Amber = (0, 165, 245) or (30, 158, 245)
    for q in qualifications:
        box = q.get("bbox", {})
        x, y, w, h = box.get("x", 0), box.get("y", 0), box.get("width", 0), box.get("height", 0)
        if w > 0 and h > 0:
            # Semi-transparent overlay box
            overlay = annotated.copy()
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 165, 245), -1)
            cv2.addWeighted(overlay, 0.25, annotated, 0.75, 0, annotated)
            # Border
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 165, 245), 2)
            # Label
            label = f"QUALIFICATION [{q.get('prominence_level', 'LOW')}]"
            _draw_tag(annotated, label, x, max(15, y - 6), (0, 165, 245), (255, 255, 255))

    # Draw Main Claims (Cyan/Electric Blue: (212, 182, 6) in BGR -> Cyan is (212, 182, 6) or (245, 180, 0))
    for c in claims:
        box = c.get("bbox", {})
        x, y, w, h = box.get("x", 0), box.get("y", 0), box.get("width", 0), box.get("height", 0)
        if w > 0 and h > 0:
            overlay = annotated.copy()
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (212, 182, 6), -1)
            cv2.addWeighted(overlay, 0.22, annotated, 0.78, 0, annotated)
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (212, 182, 6), 3)
            label = f"MAIN CLAIM [{c.get('prominence_level', 'HIGH')}]"
            _draw_tag(annotated, label, x, max(15, y - 8), (212, 182, 6), (0, 0, 0))

    # Encode to base64
    _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 90])
    b64_str = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{b64_str}"

def _draw_tag(img: np.ndarray, text: str, x: int, y: int, bg_color: Tuple[int, int, int], text_color: Tuple[int, int, int]):
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.45
    thickness = 1
    (t_w, t_h), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    box_x1 = max(0, x)
    box_y1 = max(0, y - t_h - 4)
    box_x2 = min(img.shape[1], box_x1 + t_w + 8)
    box_y2 = min(img.shape[0], y + baseline)
    
    cv2.rectangle(img, (box_x1, box_y1), (box_x2, box_y2), bg_color, -1)
    cv2.putText(img, text, (box_x1 + 4, box_y2 - 3), font, font_scale, text_color, thickness, cv2.LINE_AA)
