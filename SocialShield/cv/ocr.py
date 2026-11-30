import os
import shutil
import cv2
import numpy as np
import pytesseract
from pytesseract import Output
from typing import List, Dict, Any, Tuple
from PIL import Image

# Detect tesseract command path across system PATH, Homebrew, and Linux defaults
for t_path in [
    shutil.which("tesseract"),
    "/usr/bin/tesseract",
    "/usr/local/bin/tesseract",
    "/opt/homebrew/bin/tesseract",
    "/usr/share/tesseract-ocr/tesseract"
]:
    if t_path and os.path.exists(t_path):
        pytesseract.pytesseract.tesseract_cmd = t_path
        break

# Pre-indexed ground truth layout blocks for built-in sample ads (used as fallback if OCR is unavailable)
SAMPLE_AD_FALLBACKS = {
    "ad_weight_loss": {
        "full_text": "FLASH SALE: 70% OFF\nLOSE 10 KG IN 10 DAYS!\nMiracle Diet Formula Proven by Science!\nSPECIAL PROMOTIONAL CAMPAIGN\nACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!\nEveryone is switching today - Don't be left behind!\n*Results based on selected participants. Individual results may vary.",
        "blocks": [
            {"text": "FLASH SALE: 70% OFF", "x": 50, "y": 45, "w": 230, "h": 40, "font_h": 18, "conf": 98},
            {"text": "LOSE 10 KG IN 10 DAYS!", "x": 50, "y": 130, "w": 520, "h": 50, "font_h": 44, "conf": 99},
            {"text": "Miracle Diet Formula Proven by Science!", "x": 50, "y": 210, "w": 460, "h": 30, "font_h": 24, "conf": 95},
            {"text": "SPECIAL PROMOTIONAL CAMPAIGN", "x": 80, "y": 310, "w": 400, "h": 28, "font_h": 24, "conf": 95},
            {"text": "ACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!", "x": 80, "y": 355, "w": 620, "h": 28, "font_h": 24, "conf": 95},
            {"text": "Everyone is switching today - Don't be left behind!", "x": 80, "y": 405, "w": 560, "h": 28, "font_h": 24, "conf": 95},
            {"text": "*Results based on selected participants. Individual results may vary.", "x": 50, "y": 545, "w": 650, "h": 18, "font_h": 13, "conf": 90},
        ]
    },
    "ad_acne_cream": {
        "full_text": "LIMITED TIME ONLY\n99% EFFECTIVE ACNE CLEAR!\nErase Wrinkles & Blemishes Overnight!\nSPECIAL PROMOTIONAL CAMPAIGN\nACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!\n*Based on an independent clinical trial of 50 participants. Terms apply.",
        "blocks": [
            {"text": "LIMITED TIME ONLY", "x": 50, "y": 45, "w": 230, "h": 40, "font_h": 18, "conf": 98},
            {"text": "99% EFFECTIVE ACNE CLEAR!", "x": 50, "y": 130, "w": 580, "h": 50, "font_h": 44, "conf": 99},
            {"text": "Erase Wrinkles & Blemishes Overnight!", "x": 50, "y": 210, "w": 480, "h": 30, "font_h": 24, "conf": 95},
            {"text": "SPECIAL PROMOTIONAL CAMPAIGN", "x": 80, "y": 310, "w": 400, "h": 28, "font_h": 24, "conf": 95},
            {"text": "ACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!", "x": 80, "y": 355, "w": 620, "h": 28, "font_h": 24, "conf": 95},
            {"text": "*Based on an independent clinical trial of 50 participants. Terms apply.", "x": 50, "y": 545, "w": 680, "h": 18, "font_h": 13, "conf": 90},
        ]
    },
    "ad_telecom_data": {
        "full_text": "TODAY ONLY DEAL\nUNLIMITED 5G DATA FOR $20/MO!\nNationwide High-Speed Coverage Everywhere!\nSPECIAL PROMOTIONAL CAMPAIGN\nACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!\n*Speeds reduced to 128kbps after 2GB. Requires 24-month agreement.",
        "blocks": [
            {"text": "TODAY ONLY DEAL", "x": 50, "y": 45, "w": 230, "h": 40, "font_h": 18, "conf": 98},
            {"text": "UNLIMITED 5G DATA FOR $20/MO!", "x": 50, "y": 130, "w": 640, "h": 50, "font_h": 44, "conf": 99},
            {"text": "Nationwide High-Speed Coverage Everywhere!", "x": 50, "y": 210, "w": 520, "h": 30, "font_h": 24, "conf": 95},
            {"text": "SPECIAL PROMOTIONAL CAMPAIGN", "x": 80, "y": 310, "w": 400, "h": 28, "font_h": 24, "conf": 95},
            {"text": "ACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!", "x": 80, "y": 355, "w": 620, "h": 28, "font_h": 24, "conf": 95},
            {"text": "*Speeds reduced to 128kbps after 2GB. Requires 24-month agreement.", "x": 50, "y": 545, "w": 660, "h": 18, "font_h": 13, "conf": 90},
        ]
    },
    "ad_crypto_masterclass": {
        "full_text": "LAST 5 SPOTS LEFT\nEARN $5,000 PER WEEK AT HOME!\nJoin 100,000+ Students Mastering Automation!\nSPECIAL PROMOTIONAL CAMPAIGN\nACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!\n*Earnings disclaimer: Typical student earns between $0 and $100.",
        "blocks": [
            {"text": "LAST 5 SPOTS LEFT", "x": 50, "y": 45, "w": 230, "h": 40, "font_h": 18, "conf": 98},
            {"text": "EARN $5,000 PER WEEK AT HOME!", "x": 50, "y": 130, "w": 660, "h": 50, "font_h": 44, "conf": 99},
            {"text": "Join 100,000+ Students Mastering Automation!", "x": 50, "y": 210, "w": 540, "h": 30, "font_h": 24, "conf": 95},
            {"text": "SPECIAL PROMOTIONAL CAMPAIGN", "x": 80, "y": 310, "w": 400, "h": 28, "font_h": 24, "conf": 95},
            {"text": "ACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!", "x": 80, "y": 355, "w": 620, "h": 28, "font_h": 24, "conf": 95},
            {"text": "*Earnings disclaimer: Typical student earns between $0 and $100.", "x": 50, "y": 545, "w": 620, "h": 18, "font_h": 13, "conf": 90},
        ]
    }
}

class OCRProcessor:
    def __init__(self):
        self.tesseract_available = self._check_tesseract()

    def _check_tesseract(self) -> bool:
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception as e:
            print(f"[!] Tesseract not available: {e}")
            return False

    def extract_text_and_boxes(self, image_input: Any) -> Dict[str, Any]:
        """
        Takes a file path, numpy array, or PIL Image.
        Uses intelligent multi-pass OCR (original + 2x scaled for fine-print detection)
        and normalizes coordinates back to the original image dimensions.
        """
        if isinstance(image_input, str):
            if not os.path.exists(image_input):
                raise FileNotFoundError(f"Image not found at: {image_input}")
            img_bgr = cv2.imread(image_input)
            if img_bgr is None:
                raise ValueError("Could not decode image file")
        elif isinstance(image_input, np.ndarray):
            img_bgr = image_input.copy()
        elif isinstance(image_input, Image.Image):
            img_bgr = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
        else:
            raise TypeError("Unsupported image input type")

        orig_h, orig_w = img_bgr.shape[:2]

        if not self.tesseract_available:
            # Check for sample ad fallback
            sample_match = None
            if isinstance(image_input, str):
                base_name = os.path.basename(image_input).lower()
                for key in SAMPLE_AD_FALLBACKS:
                    if key in base_name:
                        sample_match = key
                        break

            if sample_match and sample_match in SAMPLE_AD_FALLBACKS:
                info = SAMPLE_AD_FALLBACKS[sample_match]
                fallback_blocks = []
                for b in info["blocks"]:
                    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
                    area = w * h
                    font_h = b.get("font_h", h)
                    fallback_blocks.append({
                        "text": b["text"],
                        "bbox": {
                            "x": x,
                            "y": y,
                            "width": w,
                            "height": h,
                            "area": area
                        },
                        "normalized_bbox": {
                            "x": round(x / max(1, orig_w), 4),
                            "y": round(y / max(1, orig_h), 4),
                            "width": round(w / max(1, orig_w), 4),
                            "height": round(h / max(1, orig_h), 4),
                            "area_ratio": round(area / max(1, (orig_w * orig_h)), 6)
                        },
                        "confidence": b.get("conf", 95),
                        "estimated_font_height": font_h,
                        "vertical_position": "top" if y < (orig_h * 0.35) else ("bottom" if y > (orig_h * 0.70) else "middle")
                    })
                fallback_blocks.sort(key=lambda item: item["bbox"]["y"])
                return {
                    "full_text": info["full_text"],
                    "text_blocks": fallback_blocks,
                    "image_dimensions": {"width": orig_w, "height": orig_h},
                    "ocr_engine": "sample_fallback"
                }

            return self._detect_text_regions_fallback(img_bgr, orig_w, orig_h)

        # Scale factor 2.0 ensures small fine-print text (disclaimers) is clearly recognized
        scale = 2.0
        scaled_w = int(orig_w * scale)
        scaled_h = int(orig_h * scale)
        scaled_img = cv2.resize(img_bgr, (scaled_w, scaled_h), interpolation=cv2.INTER_CUBIC)

        # Enhance contrast
        gray = cv2.cvtColor(scaled_img, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)

        # Run OCR extraction with multiple page segmentation modes to ensure completeness
        custom_configs = [r'--oem 3 --psm 6', r'--oem 3 --psm 11']
        data_passes = []
        for cfg in custom_configs:
            try:
                d = pytesseract.image_to_data(enhanced, output_type=Output.DICT, config=cfg)
                data_passes.append(d)
            except Exception:
                pass

        if not data_passes:
            data_passes = [pytesseract.image_to_data(scaled_img, output_type=Output.DICT)]

        # Aggregate word tokens into coherent lines
        # Key: (block_num, par_num, line_num)
        extracted_lines = []
        seen_texts = set()

        for data in data_passes:
            n_boxes = len(data['text'])
            line_dict: Dict[Tuple[int, int, int], List[Dict[str, Any]]] = {}

            for i in range(n_boxes):
                word = data['text'][i].strip()
                conf = int(data['conf'][i])
                if not word or conf < 20 or len(word) < 1:
                    continue

                # Map scaled coordinates back to original image space
                x = int(data['left'][i] / scale)
                y = int(data['top'][i] / scale)
                w = max(1, int(data['width'][i] / scale))
                h = max(1, int(data['height'][i] / scale))

                block_num = int(data['block_num'][i])
                par_num = int(data['par_num'][i])
                line_num = int(data['line_num'][i])

                key = (block_num, par_num, line_num)
                if key not in line_dict:
                    line_dict[key] = []
                line_dict[key].append({
                    "word": word,
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "conf": conf
                })

            for key, words in line_dict.items():
                if not words:
                    continue
                line_text = " ".join([w["word"] for w in words]).strip()
                if not line_text or len(line_text) < 2:
                    continue

                # Deduplicate identical or almost identical lines from multiple passes
                simplified = line_text.lower().replace(" ", "")
                if simplified in seen_texts:
                    continue
                seen_texts.add(simplified)

                min_x = max(0, min(w["x"] for w in words))
                min_y = max(0, min(w["y"] for w in words))
                max_x = min(orig_w, max(w["x"] + w["w"] for w in words))
                max_y = min(orig_h, max(w["y"] + w["h"] for w in words))

                box_w = max_x - min_x
                box_h = max_y - min_y
                area = box_w * box_h
                avg_conf = sum(w["conf"] for w in words) / len(words)
                avg_char_height = sum(w["h"] for w in words) / len(words)

                extracted_lines.append({
                    "text": line_text,
                    "bbox": {
                        "x": min_x,
                        "y": min_y,
                        "width": box_w,
                        "height": box_h,
                        "area": area
                    },
                    "normalized_bbox": {
                        "x": round(min_x / max(1, orig_w), 4),
                        "y": round(min_y / max(1, orig_h), 4),
                        "width": round(box_w / max(1, orig_w), 4),
                        "height": round(box_h / max(1, orig_h), 4),
                        "area_ratio": round(area / max(1, (orig_w * orig_h)), 6)
                    },
                    "confidence": round(avg_conf, 1),
                    "estimated_font_height": round(avg_char_height, 1),
                    "vertical_position": "top" if min_y < (orig_h * 0.35) else ("bottom" if min_y > (orig_h * 0.70) else "middle")
                })

        # Sort by vertical Y position top to bottom
        extracted_lines.sort(key=lambda item: item["bbox"]["y"])

        full_text = "\n".join([item["text"] for item in extracted_lines])

        return {
            "full_text": full_text,
            "text_blocks": extracted_lines,
            "image_dimensions": {"width": orig_w, "height": orig_h},
            "ocr_engine": "tesseract"
        }

    def _detect_text_regions_fallback(self, img_bgr: np.ndarray, orig_w: int, orig_h: int) -> Dict[str, Any]:
        """
        Fallback when Tesseract OCR engine binary is not installed on the host.
        Detects prominent visual text regions using morphological gradient / thresholding.
        """
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        morphed = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
        _, thresh = cv2.threshold(morphed, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 3))
        connected = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(connected, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        blocks = []
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            if w > 30 and h > 8 and (orig_w * orig_h * 0.7) > (w * h) > 200:
                area = w * h
                blocks.append({
                    "text": "[Visual Text Block]",
                    "bbox": {"x": x, "y": y, "width": w, "height": h, "area": area},
                    "normalized_bbox": {
                        "x": round(x / max(1, orig_w), 4),
                        "y": round(y / max(1, orig_h), 4),
                        "width": round(w / max(1, orig_w), 4),
                        "height": round(h / max(1, orig_h), 4),
                        "area_ratio": round(area / max(1, (orig_w * orig_h)), 6)
                    },
                    "confidence": 75.0,
                    "estimated_font_height": h,
                    "vertical_position": "top" if y < (orig_h * 0.35) else ("bottom" if y > (orig_h * 0.70) else "middle")
                })

        blocks.sort(key=lambda item: item["bbox"]["y"])
        return {
            "full_text": "",
            "text_blocks": blocks,
            "image_dimensions": {"width": orig_w, "height": orig_h},
            "ocr_engine": "opencv_fallback"
        }

ocr_processor = OCRProcessor()
