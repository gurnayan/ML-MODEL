import os
import cv2
import numpy as np
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLES_DIR = CURRENT_DIR

os.makedirs(SAMPLES_DIR, exist_ok=True)

def create_sample_ad_image(
    filename: str,
    bg_gradient: Tuple[Tuple[int, int, int], Tuple[int, int, int]],
    headline_text: str,
    sub_text: str,
    persuasive_badge: str,
    disclaimer_text: str
):
    w, h = 800, 600
    # Create gradient background
    img = Image.new("RGB", (w, h), color=bg_gradient[0])
    draw = ImageDraw.Draw(img)

    # Simple vertical gradient
    for y in range(h):
        r = int(bg_gradient[0][0] + (bg_gradient[1][0] - bg_gradient[0][0]) * (y / h))
        g = int(bg_gradient[0][1] + (bg_gradient[1][1] - bg_gradient[0][1]) * (y / h))
        b = int(bg_gradient[0][2] + (bg_gradient[1][2] - bg_gradient[0][2]) * (y / h))
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Try loading default font or PIL default
    try:
        # Mac system fonts
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
        font_med = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        font_badge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
    except Exception:
        font_large = ImageFont.load_default()
        font_med = ImageFont.load_default()
        font_badge = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Draw Badge
    if persuasive_badge:
        draw.rectangle([(50, 45), (280, 85)], fill=(239, 68, 68), outline=(255, 255, 255), width=2)
        draw.text((65, 52), persuasive_badge, font=font_badge, fill=(255, 255, 255))

    # Draw Main Headline (Huge text - High prominence)
    draw.text((50, 130), headline_text, font=font_large, fill=(255, 255, 255))

    # Draw Sub-headline (Medium text)
    if sub_text:
        draw.text((50, 210), sub_text, font=font_med, fill=(254, 240, 138))

    # Decorative Card in center
    draw.rounded_rectangle([(50, 270), (750, 480)], radius=15, fill=(255, 255, 255, 30), outline=(255, 255, 255, 80), width=2)
    draw.text((80, 310), "SPECIAL PROMOTIONAL CAMPAIGN", font=font_med, fill=(255, 255, 255))
    draw.text((80, 355), "ACT NOW TO CLAIM YOUR EXCLUSIVE TRIAL DISCOUNT!", font=font_med, fill=(253, 224, 71))
    draw.text((80, 405), "Everyone is switching today - Don't be left behind!", font=font_med, fill=(229, 231, 235))

    # Draw Footer Qualification / Fine Print (Small text - Low prominence at bottom)
    draw.line([(50, 520), (750, 520)], fill=(156, 163, 175), width=1)
    draw.text((50, 545), disclaimer_text, font=font_small, fill=(209, 213, 219))

    out_path = os.path.join(SAMPLES_DIR, filename)
    img.save(out_path, "JPEG", quality=95)
    print(f"[+] Created sample ad: {out_path}")
    return out_path

def generate_all_samples():
    create_sample_ad_image(
        filename="ad_weight_loss.jpg",
        bg_gradient=((24, 24, 27), (39, 39, 42)),
        headline_text="LOSE 10 KG IN 10 DAYS!",
        sub_text="Miracle Diet Formula Proven by Science!",
        persuasive_badge="FLASH SALE: 70% OFF",
        disclaimer_text="*Results based on selected participants. Individual results may vary."
    )

    create_sample_ad_image(
        filename="ad_acne_cream.jpg",
        bg_gradient=((15, 23, 42), (30, 41, 59)),
        headline_text="99% EFFECTIVE ACNE CLEAR!",
        sub_text="Erase Wrinkles & Blemishes Overnight!",
        persuasive_badge="LIMITED TIME ONLY",
        disclaimer_text="*Based on an independent clinical trial of 50 participants. Terms apply."
    )

    create_sample_ad_image(
        filename="ad_telecom_data.jpg",
        bg_gradient=((17, 24, 39), (31, 41, 55)),
        headline_text="UNLIMITED 5G DATA FOR $20/MO!",
        sub_text="Nationwide High-Speed Coverage Everywhere!",
        persuasive_badge="TODAY ONLY DEAL",
        disclaimer_text="*Speeds reduced to 128kbps after 2GB. Requires 24-month agreement."
    )

    create_sample_ad_image(
        filename="ad_crypto_masterclass.jpg",
        bg_gradient=((20, 10, 30), (45, 20, 65)),
        headline_text="EARN $5,000 PER WEEK AT HOME!",
        sub_text="Join 100,000+ Students Mastering Automation!",
        persuasive_badge="LAST 5 SPOTS LEFT",
        disclaimer_text="*Earnings disclaimer: Typical student earns between $0 and $100."
    )

if __name__ == "__main__":
    generate_all_samples()
