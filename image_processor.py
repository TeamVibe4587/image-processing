import os

from PIL import (
    Image,
    ImageFilter,
    ImageEnhance
)

from rembg import remove, new_session

from ai import generate_background, PROMPTS


# =========================================================
# BACKGROUND REMOVAL SESSION
# =========================================================

print("Loading background removal model...")

REMBG_SESSION = new_session(
    "isnet-general-use"
)

print("Background removal model loaded.")


# =========================================================
# REMOVE BACKGROUND
# =========================================================

def remove_background(input_path):

    try:

        image = Image.open(
            input_path
        ).convert("RGBA")


        result = remove(
            image,
            session=REMBG_SESSION
        )


        return result.convert("RGBA")


    except Exception as e:

        print(
            f"Background removal error: {e}"
        )

        return None


# =========================================================
# TRIM TRANSPARENT AREA
# =========================================================

def trim_transparent(image):

    image = image.convert("RGBA")

    alpha = image.getchannel("A")

    bbox = alpha.getbbox()

    if bbox is None:

        return image

    return image.crop(bbox)


# =========================================================
# RESIZE PRODUCT
# =========================================================

def resize_product(
    product,
    max_width=360,
    max_height=360
):

    product = product.copy()

    product.thumbnail(
        (max_width, max_height),
        Image.Resampling.LANCZOS
    )

    return product


# =========================================================
# CREATE PRODUCT SHADOW
# =========================================================

def create_shadow(
    product,
    blur=18,
    opacity=90
):

    alpha = product.getchannel("A")

    shadow = Image.new(
        "RGBA",
        product.size,
        (0, 0, 0, 0)
    )

    black = Image.new(
        "RGBA",
        product.size,
        (0, 0, 0, opacity)
    )

    shadow.putalpha(alpha)

    shadow = Image.alpha_composite(
        Image.new(
            "RGBA",
            product.size,
            (0, 0, 0, 0)
        ),
        black
    )

    shadow.putalpha(
        alpha.point(
            lambda p: int(
                p * opacity / 255
            )
        )
    )

    shadow = shadow.filter(
        ImageFilter.GaussianBlur(blur)
    )

    return shadow


# =========================================================
# COMPOSITE PRODUCT
# =========================================================

def composite_product(
    background,
    product,
    output_path
):

    background = background.convert("RGBA")

    # محصول اصلی را تغییر شکل نمی‌دهیم
    product = product.convert("RGBA")

    # فقط برای قرار گرفتن در کادر resize می‌شود
    product = resize_product(
        product,
        max_width=int(background.width * 0.62),
        max_height=int(background.height * 0.62)
    )


    # -----------------------------------------------------
    # Product position
    # -----------------------------------------------------

    x = (
        background.width -
        product.width
    ) // 2

    y = (
        background.height -
        product.height
    ) // 2


    # -----------------------------------------------------
    # Shadow
    # -----------------------------------------------------

    shadow = create_shadow(
        product,
        blur=20,
        opacity=75
    )


    shadow_x = x + 5
    shadow_y = y + 18


    background.alpha_composite(
        shadow,
        (
            shadow_x,
            shadow_y
        )
    )


    # -----------------------------------------------------
    # ORIGINAL PRODUCT
    # -----------------------------------------------------

    background.alpha_composite(
        product,
        (
            x,
            y
        )
    )


    # -----------------------------------------------------
    # SAVE
    # -----------------------------------------------------

    background.convert("RGB").save(
        output_path,
        "JPEG",
        quality=95
    )


    return output_path


# =========================================================
# GENERATE 4 PROMOTIONAL IMAGES
# =========================================================

def generate_promotional_images(
    product_img,
    output_folder,
    base_name
):

    os.makedirs(
        output_folder,
        exist_ok=True
    )


    # -----------------------------------------------------
    # Ensure product is RGBA
    # -----------------------------------------------------

    product_img = product_img.convert(
        "RGBA"
    )


    results = []


    # -----------------------------------------------------
    # Generate 4 backgrounds
    # -----------------------------------------------------

    for index, item in enumerate(
        PROMPTS,
        start=1
    ):

        print(
            f"\nGenerating advertisement {index}/4..."
        )


        background = generate_background(
            prompt=item["prompt"],
            seed=1000 + index,
            width=512,
            height=512
        )


        output_path = os.path.join(
            output_folder,
            f"ad_{index}.jpg"
        )


        composite_product(
            background=background,
            product=product_img,
            output_path=output_path
        )


        results.append(
            output_path
        )


        print(
            f"Saved: {output_path}"
        )


    return results