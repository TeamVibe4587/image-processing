import os
from PIL import Image, ImageFilter
import numpy as np


def prepare_product_image(input_path, output_path):
    """
    پردازش اولیه محصول بدون تغییر دادن ظاهر اصلی آن
    """

    try:
        image = Image.open(input_path).convert("RGB")

        # حفظ نسبت تصویر
        max_size = (1024, 1024)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)

        # کمی شارپ‌تر کردن تصویر
        image = image.filter(ImageFilter.SHARPEN)

        image.save(output_path, quality=95)

        return output_path

    except Exception as e:
        print("AI processing error:", e)
        return None


def generate_prompts():
    """
    پرامپت‌های مختلف برای تولید تصاویر تبلیغاتی
    """

    prompts = [
        "professional luxury product photography, clean studio background, soft lighting",

        "professional product advertisement, modern dark background, cinematic lighting",

        "premium commercial product photography, elegant environment, realistic shadows",

        "creative professional product advertisement, futuristic background, dramatic lighting"
    ]

    return prompts
