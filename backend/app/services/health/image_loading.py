"""Decode a validated image once, in memory, into an 8-bit-scale greyscale array for analysis.

- Large images are reduced to at most ANALYSIS_MAX_SIDE_PX on the longest side (block
  averaging; JPEG uses Pillow's reduced-size decoding) to bound memory and time.
- 16-bit images are scaled to 0–255 so every metric uses the same brightness scale.
- Colour images become brightness (luma) with the ITU-R BT.601 weights 0.299 R + 0.587 G + 0.114 B.
- Transparency (alpha) is not blended; pixels keep their stored values and the transparent share is reported.
- EXIF and other embedded metadata are never read here.
"""

import io
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image

from app.services.health.common import ANALYSIS_MAX_SIDE_PX
from app.services.health.file_validation import ImageCheck, corrupted

SIXTEEN_BIT_MODES = ("I;16", "I;16B", "I;16L", "I")


@dataclass(frozen=True)
class LoadedImage:
    grey: np.ndarray                 # float32, 0–255, shape (height, width) of the analysis copy
    bit_depth: int                   # bits per channel as stored
    channels: str                    # "greyscale" or "colour" (as stored)
    colour_is_grey: bool | None      # colour image whose channels are (almost) equal; None for greyscale
    transparent_percent: float | None  # share of pixels with alpha < 255; None without alpha
    dpi: tuple[float, float] | None  # resolution stored in the file header, if any
    analysed_size: tuple[int, int]   # (width, height) of the analysis copy


def _bit_depth(data: bytes, check: ImageCheck, mode: str) -> int:
    if check.format == "PNG" and len(data) > 24:
        return data[24]  # IHDR bit depth (bytes 8–32 are the IHDR chunk)
    return 1 if mode == "1" else 8


def _block_mean(arr: np.ndarray, factor: int) -> np.ndarray:
    if factor <= 1:
        return arr
    h, w = (arr.shape[0] // factor) * factor, (arr.shape[1] // factor) * factor
    trimmed = arr[:h, :w]
    shape = (h // factor, factor, w // factor, factor) + trimmed.shape[2:]
    return trimmed.reshape(shape).mean(axis=(1, 3))


def _dpi(img: Image.Image) -> tuple[float, float] | None:
    raw = img.info.get("dpi")
    if not raw:
        return None
    try:
        x, y = float(raw[0]), float(raw[1])
    except (TypeError, ValueError, IndexError):
        return None
    return (round(x, 1), round(y, 1)) if x > 0 and y > 0 else None


def load_image(data: bytes, check: ImageCheck) -> LoadedImage:
    factor = math.ceil(max(check.width, check.height) / ANALYSIS_MAX_SIDE_PX)
    try:
        img = Image.open(io.BytesIO(data), formats=[check.format])
        if check.format == "JPEG" and factor > 1:
            img.draft(img.mode, (math.ceil(check.width / factor), math.ceil(check.height / factor)))
        img.load()
    except Exception as exc:  # noqa: BLE001 - truncated or damaged pixel data
        raise corrupted(type(exc).__name__) from None

    with img:
        bit_depth = _bit_depth(data, check, img.mode)
        dpi = _dpi(img)

        if img.mode in SIXTEEN_BIT_MODES:
            arr = np.asarray(img, dtype=np.float32) * (255.0 / (2**bit_depth - 1))
            remaining = math.ceil(max(arr.shape) / ANALYSIS_MAX_SIDE_PX)
            grey = _block_mean(arr, remaining).astype(np.float32)
            return LoadedImage(np.clip(grey, 0, 255), bit_depth, "greyscale", None, None, dpi, (grey.shape[1], grey.shape[0]))

        if img.mode == "P" or "transparency" in img.info:
            img = img.convert("RGBA")
        elif img.mode in ("1", "I;16N", "F"):
            img = img.convert("L")
        elif img.mode in ("PA",):
            img = img.convert("LA")
        elif img.mode not in ("L", "LA", "RGB", "RGBA"):
            img = img.convert("RGB")  # CMYK, YCbCr, ...

        remaining = math.ceil(max(img.size) / ANALYSIS_MAX_SIDE_PX)
        if remaining > 1:
            img = img.reduce(remaining)  # box average by an integer factor
        arr = np.asarray(img, dtype=np.float32)

    alpha = None
    if arr.ndim == 3 and arr.shape[2] in (2, 4):
        alpha, arr = arr[..., -1], arr[..., :-1]
    transparent = round(float(np.mean(alpha < 255) * 100), 3) if alpha is not None else None

    if arr.ndim == 3 and arr.shape[2] == 3:
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        grey = (0.299 * r + 0.587 * g + 0.114 * b).astype(np.float32)
        spread = np.maximum(np.abs(r - g), np.abs(g - b))
        colour_is_grey = bool(np.percentile(spread, 99) <= 2)
        channels = "colour"
    else:
        grey = arr[..., 0] if arr.ndim == 3 else arr
        colour_is_grey, channels = None, "greyscale"
    return LoadedImage(grey, bit_depth, channels, colour_is_grey, transparent, dpi, (grey.shape[1], grey.shape[0]))
