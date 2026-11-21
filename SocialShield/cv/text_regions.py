import numpy as np
from typing import List, Dict, Any, Tuple

def analyze_spatial_layout(text_blocks: List[Dict[str, Any]], img_dimensions: Dict[str, int]) -> Dict[str, Any]:
    """
    Computes spatial distribution, max region areas, max font sizes,
    and relative visual hierarchy of extracted text blocks.
    """
    if not text_blocks:
        return {
            "block_count": 0,
            "max_area": 0,
            "max_font_height": 0,
            "vertical_distribution": {"top": 0, "middle": 0, "bottom": 0},
            "regions": []
        }

    img_w = img_dimensions.get("width", 1)
    img_h = img_dimensions.get("height", 1)
    total_img_area = max(1, img_w * img_h)

    areas = [b["bbox"]["area"] for b in text_blocks]
    font_heights = [b.get("estimated_font_height", b["bbox"]["height"]) for b in text_blocks]

    max_area = max(areas) if areas else 1
    max_font_height = max(font_heights) if font_heights else 1

    vertical_dist = {"top": 0, "middle": 0, "bottom": 0}
    enriched_regions = []

    for idx, b in enumerate(text_blocks):
        box = b["bbox"]
        v_pos = b.get("vertical_position", "middle")
        vertical_dist[v_pos] = vertical_dist.get(v_pos, 0) + 1

        rel_area = box["area"] / max_area
        rel_font_h = b.get("estimated_font_height", box["height"]) / max_font_height
        img_area_coverage = box["area"] / total_img_area

        # Distance from horizontal & vertical center
        center_x = box["x"] + (box["width"] / 2.0)
        center_y = box["y"] + (box["height"] / 2.0)
        dist_from_center_x = abs(center_x - (img_w / 2.0)) / (img_w / 2.0)
        dist_from_center_y = abs(center_y - (img_h / 2.0)) / (img_h / 2.0)

        enriched_regions.append({
            "region_id": idx + 1,
            "text": b["text"],
            "bbox": box,
            "normalized_bbox": b.get("normalized_bbox", {}),
            "estimated_font_height": b.get("estimated_font_height", box["height"]),
            "relative_area_to_max": round(rel_area, 4),
            "relative_font_height_to_max": round(rel_font_h, 4),
            "image_area_coverage": round(img_area_coverage, 6),
            "vertical_position": v_pos,
            "distance_from_center": {
                "x_offset_ratio": round(dist_from_center_x, 4),
                "y_offset_ratio": round(dist_from_center_y, 4)
            }
        })

    return {
        "block_count": len(text_blocks),
        "max_area": max_area,
        "max_font_height": max_font_height,
        "vertical_distribution": vertical_dist,
        "regions": enriched_regions
    }
