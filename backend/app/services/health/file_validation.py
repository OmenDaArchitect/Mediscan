"""Check that uploaded bytes are a real, safe-to-decode JPEG or PNG image.

The decision is made from the file's contents (its first bytes and Pillow's parser),
never from its name, extension or declared type. Image size is checked from the file
header BEFORE any pixels are decoded, so a small file that declares a huge image
(a "decompression bomb") is refused cheaply.
"""

import io
import warnings
from dataclasses import dataclass, field

from PIL import Image, UnidentifiedImageError

from app.domain.exceptions import InputValidationError, UnsupportedMediaError
from app.services.health.common import MIN_SIDE_PX, SUPPORTED_MEDIA_TYPES, max_megapixels

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Recognised but unsupported formats, so the message can say what the file is.
OTHER_SIGNATURES = (
    (b"GIF87a", "a GIF image"), (b"GIF89a", "a GIF image"),
    (b"II*\x00", "a TIFF image"), (b"MM\x00*", "a TIFF image"),
    (b"BM", "a BMP image"), (b"%PDF", "a PDF document"),
    (b"<?xml", "an XML/SVG file"), (b"<svg", "an SVG file"),
)


@dataclass(frozen=True)
class ImageCheck:
    format: str           # "JPEG" or "PNG"
    width: int
    height: int
    mode: str
    file_size_bytes: int
    notes: list[str] = field(default_factory=list)  # non-blocking remarks (e.g. type mismatch)


def sniff_format(data: bytes) -> str:
    """Format from the first bytes; raises 415 for anything that is not JPEG or PNG."""
    if data.startswith(JPEG_MAGIC):
        return "JPEG"
    if data.startswith(PNG_MAGIC):
        return "PNG"
    what = "not a recognised image"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        what = "a WebP image"
    elif data[128:132] == b"DICM":
        what = "a DICOM file"
    else:
        what = next((name for sig, name in OTHER_SIGNATURES if data.lstrip()[: len(sig)] == sig), what)
    raise UnsupportedMediaError(f"Only JPEG and PNG images are accepted. This file appears to be {what}.", field="file")


def corrupted(detail: str = "") -> InputValidationError:
    extra = f" ({detail})" if detail else ""
    return InputValidationError(f"The image could not be read; the file may be damaged or incomplete{extra}.", field="file")


def validate_image(data: bytes, declared_type: str | None = None) -> ImageCheck:
    """Validate without decoding pixels. Raises 415/400 with a user-facing message."""
    fmt = sniff_format(data)
    notes: list[str] = []
    declared = (declared_type or "").split(";")[0].strip().lower()
    if declared in SUPPORTED_MEDIA_TYPES and SUPPORTED_MEDIA_TYPES[declared] != fmt:
        notes.append(f"The file was sent as {declared} but its contents are {fmt}; the contents were used.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data), formats=[fmt]) as img:
                width, height, mode = img.width, img.height, img.mode
                frames = getattr(img, "n_frames", 1)
    except (UnidentifiedImageError, Image.DecompressionBombWarning, Image.DecompressionBombError) as exc:
        if isinstance(exc, (Image.DecompressionBombWarning, Image.DecompressionBombError)):
            raise InputValidationError("The image has too many pixels to analyse safely.", field="file") from None
        raise corrupted() from None
    except (OSError, SyntaxError, ValueError) as exc:
        raise corrupted(type(exc).__name__) from None

    limit = max_megapixels()
    if width * height > limit * 1_000_000:
        raise InputValidationError(
            f"The image is {width} × {height} pixels ({width * height / 1e6:.1f} megapixels); the limit is {limit} megapixels.",
            field="file",
        )
    if min(width, height) < MIN_SIDE_PX:
        raise InputValidationError(
            f"The image is {width} × {height} pixels; both sides must be at least {MIN_SIDE_PX} pixels.", field="file"
        )
    if frames > 1:
        raise InputValidationError("Animated or multi-frame images are not supported. Upload a single still image.", field="file")

    # Structural check of the whole file (PNG chunks and checksums). Pillow needs a fresh object afterwards.
    try:
        with Image.open(io.BytesIO(data), formats=[fmt]) as img:
            img.verify()
    except Exception as exc:  # noqa: BLE001 - any parser error means the file is damaged
        raise corrupted(type(exc).__name__) from None

    return ImageCheck(format=fmt, width=width, height=height, mode=mode, file_size_bytes=len(data), notes=notes)
