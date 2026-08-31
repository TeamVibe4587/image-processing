# ai.py
# سازگار با image_processor.py
# generate_background + PROMPTS

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
import random


# =========================================================
# PROMPTS  (لیست دیکشنری — همون شکلی که image_processor انتظار داره)
# =========================================================

PROMPTS = [
    {
        "name": "studio",
        "prompt": "professional luxury product photography, clean studio background, soft lighting"
    },
    {
        "name": "dark",
        "prompt": "professional product advertisement, modern dark background, cinematic lighting"
    },
    {
        "name": "elegant",
        "prompt": "premium commercial product photography, elegant environment, realistic shadows"
    },
    {
        "name": "futuristic",
        "prompt": "creative professional product advertisement, futuristic background, dramatic lighting"
    },
]


# =========================================================
# تولید پس‌زمینه (نسخه سبک بدون مدل سنگین)
# =========================================================

def _make_gradient(width, height, color_top, color_bottom, horizontal=False):
    """گرادیان ساده دو رنگ"""
    base = Image.new("RGB", (width, height), color_top)
    top = np.array(color_top, dtype=np.float32)
    bottom = np.array(color_bottom, dtype=np.float32)

    arr = np.zeros((height, width, 3), dtype=np.uint8)

    if horizontal:
        for x in range(width):
            t = x / max(width - 1, 1)
            color = top * (1 - t) + bottom * t
            arr[:, x] = color.astype(np.uint8)
    else:
        for y in range(height):
            t = y / max(height - 1, 1)
            color = top * (1 - t) + bottom * t
            arr[y, :] = color.astype(np.uint8)

    return Image.fromarray(arr, mode="RGB")


def _add_soft_light(img, intensity=0.25):
    """نور نرم مرکزی برای حس استودیو"""
    img = img.convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    w, h = img.size
    cx, cy = w // 2, h // 2
    max_r = int(min(w, h) * 0.55)

    for r in range(max_r, 0, -8):
        alpha = int(80 * (1 - r / max_r) * intensity)
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            fill=(255, 255, 255, alpha)
        )

    result = Image.alpha_composite(img, overlay)
    return result.convert("RGB")


def generate_background(prompt, seed=42, width=512, height=512):
    """
    بر اساس متن پرامپت یک پس‌زمینه مناسب می‌سازد.
    خروجی: PIL.Image (RGB)
    """

    random.seed(seed)
    np.random.seed(seed)

    prompt_lower = (prompt or "").lower()

    # ---------- استودیو روشن ----------
    if any(k in prompt_lower for k in ["studio", "clean", "soft lighting", "luxury product"]):
        bg = _make_gradient(
            width, height,
            color_top=(248, 248, 250),
            color_bottom=(220, 222, 228)
        )
        bg = _add_soft_light(bg, intensity=0.35)

    # ---------- تیره / سینمایی ----------
    elif any(k in prompt_lower for k in ["dark", "cinematic", "modern dark"]):
        bg = _make_gradient(
            width, height,
            color_top=(25, 28, 35),
            color_bottom=(8, 10, 15)
        )
        bg = _add_soft_light(bg, intensity=0.15)

    # ---------- شیک / گرم ----------
    elif any(k in prompt_lower for k in ["elegant", "premium", "realistic shadows"]):
        bg = _make_gradient(
            width, height,
            color_top=(245, 235, 220),
            color_bottom=(210, 185, 160)
        )
        bg = _add_soft_light(bg, intensity=0.28)

    # ---------- فوتوریستیک ----------
    else:
        # گرادیان بنفش-آبی
        bg = _make_gradient(
            width, height,
            color_top=(40, 20, 80),
            color_bottom=(10, 40, 90),
            horizontal=True
        )
        bg = _add_soft_light(bg, intensity=0.22)

        # کمی نویز خیلی ملایم برای حس دیجیتال
        arr = np.array(bg).astype(np.int16)
        noise = np.random.randint(-8, 9, arr.shape, dtype=np.int16)
        arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
        bg = Image.fromarray(arr, mode="RGB")

    # کمی شارپنس خیلی ملایم
    bg = bg.filter(ImageFilter.SMOOTH)

    return bg


# =========================================================
# توابع قبلی خودت (اختیاری — اگر جایی استفاده می‌کنی)
# =========================================================

def prepare_product_image(input_path, output_path):
    """
    پردازش اولیه محصول بدون تغییر دادن ظاهر اصلی آن
    """
    try:
        image = Image.open(input_path).convert("RGB")
        max_size = (1024, 1024)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        image = image.filter(ImageFilter.SHARPEN)
        image.save(output_path, quality=95)
        return output_path
    except Exception as e:
        print("AI processing error:", e)
        return None


def generate_prompts():
    """برگرداندن لیست متن پرامپت‌ها"""
    return [item["prompt"] for item in PROMPTS]
