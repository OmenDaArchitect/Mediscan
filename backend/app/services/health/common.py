"""Limits, rule-of-thumb thresholds and fixed wording shared by the HEALTH services.

Every threshold below is a general image-processing rule of thumb. None has been validated
for medical images, and none says anything about what an image shows.
"""

from app.core.config import get_settings

SUPPORTED_FORMATS = ("JPEG", "PNG")
SUPPORTED_MEDIA_TYPES = {"image/jpeg": "JPEG", "image/png": "PNG"}
MIN_SIDE_PX = 32            # smaller images are rejected
LOW_RESOLUTION_SIDE_PX = 256  # shorter side below this gets a note
ANALYSIS_MAX_SIDE_PX = 2048   # pixel statistics use a copy no larger than this
SHARPNESS_MAX_SIDE_PX = 1024  # sharpness uses a copy this size so images compare fairly
BLANK_STD = 0.5               # standard deviation below this: every pixel the same → rejected
HISTOGRAM_BINS = 64

# Rule-of-thumb thresholds for the quality notes (8-bit brightness scale 0–255).
DARK_MEAN = 40
BRIGHT_MEAN = 215
LOW_CONTRAST_STD = 20
NARROW_RANGE = 50
NEAR_BLACK = 5
NEAR_WHITE = 250
CLIPPED_DARK_PERCENT = 30
CLIPPED_BRIGHT_PERCENT = 5
LOW_SHARPNESS = 100
HIGH_COMPRESSION_BPP = 0.5    # JPEG bits per pixel
EXTREME_ASPECT = 10

DISCLAIMER = (
    "Technical image-quality indicators only. This is not a diagnosis, not clinical-grade image "
    "interpretation, and the thresholds are general rules of thumb that have not been validated "
    "for medical images."
)
PRIVACY_NOTE = (
    "The image was processed in memory and has not been stored. Its file name and embedded "
    "metadata (EXIF, including any location) were not read into the result or saved."
)


def max_bytes() -> int:
    return get_settings().max_upload_bytes


def max_megapixels() -> int:
    return get_settings().max_image_megapixels


def limits() -> dict:
    """Limits shown to the user and used by the frontend's early check."""
    return {
        "formats": list(SUPPORTED_FORMATS),
        "media_types": list(SUPPORTED_MEDIA_TYPES),
        "extensions": [".jpg", ".jpeg", ".png"],
        "max_bytes": max_bytes(),
        "max_megapixels": max_megapixels(),
        "min_side_px": MIN_SIDE_PX,
    }
