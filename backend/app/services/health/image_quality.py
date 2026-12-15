"""Pixel statistics of a greyscale array on the 0–255 scale (NumPy only).

    Mean brightness        mean of all pixels
    Contrast (RMS)         standard deviation of all pixels
    Tonal range            99th percentile − 1st percentile
    Clipping               % of pixels ≤ 5 (near black) and ≥ 250 (near white)
    Sharpness index        variance of the 4-neighbour Laplacian
                           (∇²g = g[x−1] + g[x+1] + g[y−1] + g[y+1] − 4·g), measured on a copy
                           whose longest side is at most 1024 px so different image sizes compare
    Histogram entropy      −Σ p·log₂ p over 256 grey levels (0 = one level, 8 = all levels equally)
"""

import numpy as np
from PIL import Image

from app.services.health.common import HISTOGRAM_BINS, NEAR_BLACK, NEAR_WHITE, SHARPNESS_MAX_SIDE_PX


def laplacian_variance(grey: np.ndarray) -> float:
    g = grey.astype(np.float64)
    if min(g.shape) < 3:
        return 0.0
    lap = g[1:-1, :-2] + g[1:-1, 2:] + g[:-2, 1:-1] + g[2:, 1:-1] - 4 * g[1:-1, 1:-1]
    return float(lap.var())


def sharpness_copy(grey: np.ndarray) -> np.ndarray:
    """Downscale (never upscale) so the longest side is at most SHARPNESS_MAX_SIDE_PX."""
    h, w = grey.shape
    longest = max(h, w)
    if longest <= SHARPNESS_MAX_SIDE_PX:
        return grey
    scale = SHARPNESS_MAX_SIDE_PX / longest
    size = (max(3, round(w * scale)), max(3, round(h * scale)))
    return np.asarray(Image.fromarray(grey.astype(np.float32), mode="F").resize(size, Image.Resampling.BOX))


def entropy_bits(grey: np.ndarray) -> float:
    counts = np.bincount(np.clip(np.rint(grey), 0, 255).astype(np.int64).ravel(), minlength=256)
    p = counts[counts > 0] / counts.sum()
    return float(-(p * np.log2(p)).sum()) + 0.0  # + 0.0 turns −0.0 into 0.0


def histogram_percent(grey: np.ndarray, bins: int = HISTOGRAM_BINS) -> list[float]:
    counts, _ = np.histogram(grey, bins=bins, range=(0, 256))
    return [round(float(c) * 100 / grey.size, 4) for c in counts]


def pixel_statistics(grey: np.ndarray) -> dict:
    g = grey.astype(np.float64)
    p1, p99 = np.percentile(g, [1, 99])
    sharp = sharpness_copy(grey)
    return {
        "mean": float(g.mean()),
        "std": float(g.std()),
        "p1": float(p1),
        "p99": float(p99),
        "tonal_range": float(p99 - p1),
        "near_black_percent": float(np.mean(g <= NEAR_BLACK) * 100),
        "near_white_percent": float(np.mean(g >= NEAR_WHITE) * 100),
        "sharpness": laplacian_variance(sharp),
        "sharpness_size": (sharp.shape[1], sharp.shape[0]),
        "entropy": entropy_bits(grey),
        "histogram": histogram_percent(grey),
    }
