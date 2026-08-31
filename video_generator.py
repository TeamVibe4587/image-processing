import cv2
import os


# =========================================================
# KEN BURNS EFFECT
# =========================================================

def create_zoom_frame(
    image,
    progress,
    output_width,
    output_height
):

    h, w = image.shape[:2]

    scale = 1.0 + (
        0.08 * progress
    )

    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = cv2.resize(
        image,
        (new_w, new_h),
        interpolation=cv2.INTER_LINEAR
    )

    x = max(
        0,
        (new_w - output_width) // 2
    )

    y = max(
        0,
        (new_h - output_height) // 2
    )

    frame = resized[
        y:y + output_height,
        x:x + output_width
    ]

    if (
        frame.shape[1] != output_width
        or frame.shape[0] != output_height
    ):

        frame = cv2.resize(
            frame,
            (output_width, output_height)
        )

    return frame


# =========================================================
# CREATE VIDEO
# =========================================================

def create_promo_video(
    image_paths,
    video_path,
    seconds_per_image=2.0,
    fps=24
):

    try:

        if not image_paths:

            return False


        # -------------------------------------------------
        # Read first image
        # -------------------------------------------------

        first = cv2.imread(
            image_paths[0]
        )

        if first is None:

            print(
                "Could not read first image."
            )

            return False


        height, width = first.shape[:2]


        # -------------------------------------------------
        # Video writer
        # -------------------------------------------------

        fourcc = cv2.VideoWriter_fourcc(
            *"mp4v"
        )

        video = cv2.VideoWriter(
            video_path,
            fourcc,
            fps,
            (width, height)
        )


        frames_per_image = int(
            seconds_per_image * fps
        )


        previous = None


        # -------------------------------------------------
        # Each image
        # -------------------------------------------------

        for image_path in image_paths:

            image = cv2.imread(
                image_path
            )

            if image is None:

                continue


            image = cv2.resize(
                image,
                (width, height)
            )


            # ---------------------------------------------
            # Fade from previous
            # ---------------------------------------------

            if previous is not None:

                fade_frames = int(
                    fps * 0.5
                )

                for i in range(
                    fade_frames
                ):

                    alpha = (
                        i /
                        fade_frames
                    )

                    frame = cv2.addWeighted(
                        previous,
                        1 - alpha,
                        image,
                        alpha,
                        0
                    )

                    video.write(frame)


            # ---------------------------------------------
            # Zoom effect
            # ---------------------------------------------

            for i in range(
                frames_per_image
            ):

                progress = (
                    i /
                    max(
                        1,
                        frames_per_image - 1
                    )
                )

                frame = create_zoom_frame(
                    image,
                    progress,
                    width,
                    height
                )

                video.write(frame)


            previous = image


        video.release()


        if os.path.exists(video_path):

            print(
                f"Video saved: {video_path}"
            )

            return True


        return False


    except Exception as e:

        print(
            f"Video error: {e}"
        )

        return False