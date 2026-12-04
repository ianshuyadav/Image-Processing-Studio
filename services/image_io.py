import io
from pathlib import Path
import numpy as np
from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_PIXELS = 20_000_000  # 20 million pixels


def validate_upload(uploaded_file) -> tuple[bool, str]:
    """Validate file extension, non-empty size, safe image decoding, and pixel count."""
    if uploaded_file is None:
        return False, "Please upload a JPG, JPEG or PNG image."

    ext = Path(uploaded_file.name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, "Please upload a JPG, JPEG or PNG image."

    file_bytes = uploaded_file.getvalue()
    if not file_bytes or len(file_bytes) == 0:
        return False, "The uploaded file is empty. Please choose a valid image."

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        size_mb = len(file_bytes) / (1024 * 1024)
        return (
            False,
            f"File is too large ({size_mb:.1f} MB). Maximum allowed size is 10 MB. "
            "Please resize or compress the image and try again.",
        )

    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            img.verify()

        with Image.open(io.BytesIO(file_bytes)) as img:
            width, height = img.size
            if width <= 0 or height <= 0:
                return False, "This file could not be read as an image."
            if width * height > MAX_PIXELS:
                return (
                    False,
                    f"Image resolution ({width}x{height}) exceeds the 20-megapixel limit. "
                    "Please resize the image to smaller dimensions.",
                )
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        return False, "This file could not be read as an image."

    return True, "Valid image"


def load_image(uploaded_file) -> np.ndarray:
    """Decode uploaded image into an RGB uint8 NumPy array in memory."""
    file_bytes = uploaded_file.getvalue()
    with Image.open(io.BytesIO(file_bytes)) as img:
        rgb_img = img.convert("RGB")
        return np.array(rgb_img, dtype=np.uint8)


def get_image_info(image: np.ndarray, file_name: str, file_size_bytes: int) -> dict:
    """Return dimensions, channels, dtype, colour mode, and formatted file size."""
    height, width = image.shape[:2]
    channels = image.shape[2] if image.ndim == 3 else 1

    if file_size_bytes >= 1024 * 1024:
        size_str = f"{file_size_bytes / (1024 * 1024):.2f} MB"
    else:
        size_str = f"{file_size_bytes / 1024:.1f} KB"

    return {
        "file_name": file_name,
        "width": width,
        "height": height,
        "channels": channels,
        "dtype": str(image.dtype),
        "color_mode": "RGB (3-channel)" if channels == 3 else "Grayscale (1-channel)",
        "file_size": size_str,
    }


def encode_png(image: np.ndarray) -> bytes:
    """Encode a 2D grayscale or 3D RGB NumPy array into PNG bytes in memory."""
    if image.ndim == 2:
        pil_img = Image.fromarray(image.astype(np.uint8), mode="L")
    else:
        pil_img = Image.fromarray(image.astype(np.uint8), mode="RGB")

    buffer = io.BytesIO()
    pil_img.save(buffer, format="PNG")
    return buffer.getvalue()