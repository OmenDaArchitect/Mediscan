"""Synthetic test images, generated in memory. None of them is a medical image."""

import io

import numpy as np
from PIL import Image, ImageFilter


def encode(img: Image.Image, fmt: str = "PNG", **kwargs) -> bytes:
    buffer = io.BytesIO()
    img.save(buffer, format=fmt, **kwargs)
    return buffer.getvalue()


def uniform(value: int = 128, size=(64, 64), mode: str = "L") -> Image.Image:
    return Image.new(mode, size, value if mode == "L" else (value,) * len(mode))


def gradient(size=(256, 256)) -> Image.Image:
    """Horizontal ramp 0 → 255: every column one grey level (mean 127.5)."""
    row = np.linspace(0, 255, size[0]).round().astype(np.uint8)
    return Image.fromarray(np.tile(row, (size[1], 1)), mode="L")


def checkerboard(size=(256, 256), square: int = 8, low: int = 0, high: int = 255) -> Image.Image:
    """Sharp black/white squares: maximum contrast, many edges."""
    y, x = np.indices((size[1], size[0]))
    board = np.where(((x // square) + (y // square)) % 2 == 0, low, high).astype(np.uint8)
    return Image.fromarray(board, mode="L")


def blurred_checkerboard(radius: float = 6) -> Image.Image:
    return checkerboard().filter(ImageFilter.GaussianBlur(radius))


def two_level(dark: int, bright: int, size=(100, 100), dark_fraction: float = 0.5) -> Image.Image:
    """Left part `dark`, right part `bright` (for exact clipping and mean values)."""
    arr = np.full((size[1], size[0]), bright, dtype=np.uint8)
    arr[:, : int(size[0] * dark_fraction)] = dark
    return Image.fromarray(arr, mode="L")


def sixteen_bit_ramp(size=(256, 64)) -> Image.Image:
    """16-bit greyscale ramp 0 → 65535."""
    row = np.linspace(0, 65535, size[0]).round().astype(np.uint16)
    return Image.fromarray(np.tile(row, (size[1], 1)))


def grey_as_rgb() -> Image.Image:
    return checkerboard().convert("RGB")


def colourful() -> Image.Image:
    """Red / blue halves: clearly a colour image."""
    arr = np.zeros((64, 64, 3), dtype=np.uint8)
    arr[:, :32, 0] = 220
    arr[:, 32:, 2] = 220
    return Image.fromarray(arr, mode="RGB")


def rgba_half_transparent() -> Image.Image:
    img = checkerboard().convert("RGBA")
    alpha = np.full((256, 256), 255, dtype=np.uint8)
    alpha[:, :128] = 0
    img.putalpha(Image.fromarray(alpha, mode="L"))
    return img


def animated_png() -> bytes:
    frames = [uniform(50), uniform(200)]
    return encode(frames[0], "PNG", save_all=True, append_images=frames[1:])


def huge_declared_png(width: int = 8000, height: int = 6000) -> bytes:
    """48 megapixels in a tiny file (1-bit, all zero, compresses to a few KB)."""
    return encode(Image.new("1", (width, height)), "PNG")


def truncated(data: bytes, keep: float = 0.5) -> bytes:
    return data[: int(len(data) * keep)]


def jpeg_with_exif_gps() -> bytes:
    """A JPEG carrying EXIF with a GPS block and a camera model, to prove neither is returned."""
    img = checkerboard().convert("RGB")
    exif = Image.Exif()
    exif[0x0110] = "SECRET-CAMERA-MODEL"   # Model
    exif[0x8825] = {1: "N", 2: (51.0, 30.0, 0.0), 3: "W", 4: (0.0, 7.0, 0.0)}  # GPS IFD
    return encode(img, "JPEG", quality=90, exif=exif)
