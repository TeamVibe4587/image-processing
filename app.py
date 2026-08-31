from flask import Flask, render_template, request, jsonify, send_file
import os
from werkzeug.utils import secure_filename
from datetime import datetime

from image_processor import (
    remove_background,
    trim_transparent,
    generate_promotional_images
)

from video_generator import create_promo_video


app = Flask(__name__)

# ==========================================
# CONFIG
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "static", "outputs")

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp",
    "bmp"
}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024


# ==========================================
# CREATE DIRECTORIES
# ==========================================

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ==========================================
# HELPERS
# ==========================================

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# ==========================================
# HOME
# ==========================================

@app.route("/")
def index():
    return render_template("index.html")


# ==========================================
# UPLOAD + AI PROCESSING
# ==========================================

@app.route("/upload", methods=["POST"])
def upload_file():

    try:

        # ------------------------------
        # Check file
        # ------------------------------

        if "file" not in request.files:
            return jsonify({
                "success": False,
                "error": "فایلی آپلود نشده است."
            }), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "error": "فایلی انتخاب نشده است."
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                "success": False,
                "error": "فرمت فایل مجاز نیست."
            }), 400


        # ------------------------------
        # Generate unique ID
        # ------------------------------

        filename = secure_filename(file.filename)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        name_part, ext_part = os.path.splitext(filename)

        base_name = f"{timestamp}_{name_part}"

        job_folder = os.path.join(
            app.config["OUTPUT_FOLDER"],
            base_name
        )

        os.makedirs(job_folder, exist_ok=True)


        # ------------------------------
        # Save original
        # ------------------------------

        input_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            f"{base_name}{ext_part}"
        )

        file.save(input_path)

        print("\n======================================")
        print("NEW IMAGE JOB")
        print("======================================")
        print(f"Input: {input_path}")


        # ==========================================
        # STEP 1
        # REMOVE BACKGROUND
        # ==========================================

        print("[1/3] Removing background...")

        product_img = remove_background(input_path)

        if product_img is None:
            raise RuntimeError(
                "حذف پس‌زمینه محصول انجام نشد."
            )

        product_img = trim_transparent(product_img)

        product_path = os.path.join(
            job_folder,
            "product.png"
        )

        product_img.save(
            product_path,
            "PNG"
        )

        print(f"Product extracted: {product_path}")


        # ==========================================
        # STEP 2
        # GENERATE 4 ADS
        # ==========================================

        print("[2/3] Generating promotional images...")

        promo_paths = generate_promotional_images(
            product_img=product_img,
            output_folder=job_folder,
            base_name=base_name
        )

        if not promo_paths:
            raise RuntimeError(
                "ساخت تصاویر تبلیغاتی انجام نشد."
            )

        print(f"Generated {len(promo_paths)} images.")


        # ==========================================
        # STEP 3
        # VIDEO
        # ==========================================

        print("[3/3] Creating promotional video...")

        video_path = os.path.join(
            job_folder,
            "promo.mp4"
        )

        video_ok = create_promo_video(
            promo_paths,
            video_path
        )


        # ==========================================
        # RESPONSE
        # ==========================================

        response = {
            "success": True,

            "product": (
                "/" +
                product_path
                .replace(os.sep, "/")
                .replace("\\", "/")
            ),

            "images": [
                "/" +
                path
                .replace(os.sep, "/")
                .replace("\\", "/")
                for path in promo_paths
            ],

            "video": None
        }


        if video_ok:

            response["video"] = (
                "/" +
                video_path
                .replace(os.sep, "/")
                .replace("\\", "/")
            )

        else:

            response["video_error"] = (
                "ساخت ویدیو انجام نشد."
            )


        print("======================================")
        print("JOB FINISHED")
        print("======================================\n")


        return jsonify(response)


    except Exception as e:

        print("\nERROR:")
        print(str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==========================================
# DOWNLOAD
# ==========================================

@app.route("/download/<path:filename>")
def download_file(filename):

    try:

        file_path = os.path.join(
            app.config["OUTPUT_FOLDER"],
            filename
        )

        if os.path.exists(file_path):

            return send_file(
                file_path,
                as_attachment=True
            )

        return jsonify({
            "error": "File not found"
        }), 404

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )