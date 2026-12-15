"""HEALTH image loading, pixel statistics and quality notes.

Expected values are worked by hand from the synthetic images (tests/health_images.py).
"""

import json
import math
import re

import numpy as np
import pytest

from app.domain.exceptions import InputValidationError
from app.services.health import common as c
from app.services.health.analysis import analyse_image
from app.services.health.image_quality import entropy_bits, laplacian_variance, pixel_statistics
from tests import health_images as hi


def run(data: bytes, declared_type: str | None = None):
    result, summary = analyse_image(data, declared_type)
    metrics = {m.key: m for m in result.metrics}
    notes = {n["key"]: n for n in result.details["notes"]}
    return result, summary, metrics, notes


# ---------------------------------------------------------------- pure statistics
def test_two_level_image_statistics():
    # 100 × 100, left half 0, right half 255.
    s = pixel_statistics(np.asarray(hi.two_level(0, 255), dtype=np.float32))
    assert s["mean"] == pytest.approx(127.5)
    assert s["std"] == pytest.approx(127.5)
    assert s["tonal_range"] == pytest.approx(255)
    assert s["near_black_percent"] == pytest.approx(50) and s["near_white_percent"] == pytest.approx(50)
    assert s["entropy"] == pytest.approx(1.0)
    # Laplacian is ±255 in the 2 columns beside the edge, 0 elsewhere, over 98 interior columns:
    # variance = 255² × 2 / 98.
    assert s["sharpness"] == pytest.approx(255**2 * 2 / 98)
    assert sum(s["histogram"]) == pytest.approx(100)
    assert s["histogram"][0] == pytest.approx(50) and s["histogram"][-1] == pytest.approx(50)


def test_gradient_statistics():
    # 256 columns, one per grey level 0…255.
    s = pixel_statistics(np.asarray(hi.gradient(), dtype=np.float32))
    assert s["mean"] == pytest.approx(127.5)
    assert s["std"] == pytest.approx(math.sqrt((256**2 - 1) / 12))  # discrete uniform 0…255
    assert s["entropy"] == pytest.approx(8.0)                        # 256 equally common levels
    assert s["sharpness"] == pytest.approx(0.0)                      # a linear ramp has no curvature
    assert s["near_black_percent"] == pytest.approx(6 / 256 * 100)   # levels 0…5


def test_entropy_and_laplacian_edge_cases():
    assert entropy_bits(np.full((10, 10), 7.0)) == 0.0
    assert laplacian_variance(np.zeros((2, 50))) == 0.0


# ---------------------------------------------------------------- decoding
def test_sixteen_bit_is_scaled_to_the_8_bit_range():
    _, _, m, _ = run(hi.encode(hi.sixteen_bit_ramp()))
    assert m["bit_depth"].value == 16
    assert m["mean_brightness"].value == pytest.approx(127.5)  # 0…65535 maps onto 0…255
    assert m["entropy"].value == pytest.approx(8.0)


def test_colour_uses_bt601_luma():
    _, _, m, notes = run(hi.encode(hi.colourful()))
    # Left half pure red 220 → 0.299 × 220, right half pure blue 220 → 0.114 × 220.
    assert m["mean_brightness"].value == pytest.approx((0.299 * 220 + 0.114 * 220) / 2, abs=0.01)
    assert m["channels"].value == "colour"
    assert "colour" not in notes


def test_greyscale_content_stored_as_colour_is_noted():
    _, _, m, notes = run(hi.encode(hi.grey_as_rgb()))
    assert m["channels"].value == "colour"
    assert notes["colour"]["status"] == "info"
    assert m["mean_brightness"].value == pytest.approx(127.5)


def test_transparency_is_reported():
    _, _, m, notes = run(hi.encode(hi.rgba_half_transparent()))
    assert m["transparent_percent"].value == pytest.approx(50)
    assert notes["transparency"]["status"] == "info"


def test_large_image_is_analysed_on_a_reduced_copy():
    result, summary, m, notes = run(hi.encode(hi.checkerboard(size=(4100, 300), square=50)))
    w, h = result.details["analysed_size"]
    assert max(w, h) <= c.ANALYSIS_MAX_SIDE_PX
    assert notes["reduced"]["status"] == "info"
    assert (m["width"].value, m["height"].value) == (4100, 300)  # file size reported, not the copy
    assert summary == {"format": "PNG", "file_size_bytes": summary["file_size_bytes"], "width": 4100, "height": 300}


def test_large_jpeg_uses_reduced_decoding():
    result, *_ = run(hi.encode(hi.checkerboard(size=(5000, 3000), square=100).convert("RGB"), "JPEG", quality=90))
    assert max(result.details["analysed_size"]) <= c.ANALYSIS_MAX_SIDE_PX


def test_truncated_jpeg_is_rejected_when_decoding():
    data = hi.truncated(hi.encode(hi.checkerboard().convert("RGB"), "JPEG", quality=95), keep=0.6)
    with pytest.raises(InputValidationError, match="damaged or incomplete"):
        analyse_image(data)


@pytest.mark.parametrize("value", [0, 128, 255])
def test_blank_image_is_rejected(value):
    with pytest.raises(InputValidationError, match=f"blank.*{value} of 255"):
        analyse_image(hi.encode(hi.uniform(value)))


# ---------------------------------------------------------------- quality notes
def test_dark_image_note():
    _, _, m, notes = run(hi.encode(hi.two_level(10, 60, size=(300, 300))))
    assert m["mean_brightness"].value == pytest.approx(35)
    assert notes["brightness"]["status"] == "check" and notes["brightness"]["label"] == "Image appears dark"


def test_bright_image_note():
    _, _, _, notes = run(hi.encode(hi.two_level(200, 250, size=(300, 300))))
    assert notes["brightness"]["label"] == "Image appears very bright"
    assert notes["near_white"]["status"] == "check"  # 50 % at 250


def test_balanced_sharp_image_has_ok_notes():
    result, _, _, notes = run(hi.encode(hi.checkerboard(size=(512, 512), low=40, high=200)))
    for key in ("brightness", "contrast", "tonal_range", "near_black", "near_white", "sharpness", "resolution"):
        assert notes[key]["status"] == "ok", key
    assert result.warnings == []
    assert result.summary.endswith("no quality notes to check.")


def test_blurred_image_gets_sharpness_and_contrast_notes():
    result, _, m, notes = run(hi.encode(hi.blurred_checkerboard()))
    assert m["sharpness"].value < c.LOW_SHARPNESS
    assert notes["sharpness"]["status"] == "check"
    assert notes["contrast"]["status"] == "check"
    assert any(w.startswith("Possible blur") for w in result.warnings)


def test_low_resolution_and_compression_notes():
    _, _, _, notes = run(hi.encode(hi.checkerboard(size=(200, 100)).convert("RGB"), "JPEG", quality=20))
    assert notes["resolution"]["status"] == "check"
    assert notes["compression"]["status"] == "check"


def test_declared_type_mismatch_is_noted():
    _, _, _, notes = run(hi.encode(hi.checkerboard(), "JPEG"), declared_type="image/png")
    assert "contents are JPEG" in notes["file_note_0"]["value"]


# ---------------------------------------------------------------- privacy and wording
def test_exif_gps_and_camera_model_are_not_in_the_result():
    data = hi.jpeg_with_exif_gps()
    assert b"SECRET-CAMERA-MODEL" in data  # the metadata really is in the file
    result, summary, *_ = run(data)
    text = json.dumps(result.model_dump()) + json.dumps(summary)
    assert "SECRET-CAMERA-MODEL" not in text
    assert "GPS" not in text and "exif" not in text.lower().replace("(exif, including any location)", "")
    assert set(summary) == {"format", "file_size_bytes", "width", "height"}
    assert result.details["image_stored"] is False


DIAGNOSTIC = re.compile(
    r"diagnos|disease|patholog|tumou?r|lesion|fracture|cancer|abnormal|\bnormal\b|healthy|clinical(?!-grade image interpretation)"
    r"|accura|treat|recommend|\bsafe\b|approved|certified", re.I)

SAMPLES = [
    hi.encode(hi.two_level(0, 255)), hi.encode(hi.gradient()), hi.encode(hi.blurred_checkerboard()),
    hi.encode(hi.two_level(10, 60, size=(300, 300))), hi.encode(hi.two_level(200, 250, size=(300, 300))),
    hi.encode(hi.rgba_half_transparent()), hi.encode(hi.checkerboard(size=(4100, 300))),
    hi.encode(hi.checkerboard(size=(200, 100)).convert("RGB"), "JPEG", quality=20), hi.encode(hi.sixteen_bit_ramp()),
]


@pytest.mark.parametrize("data", SAMPLES)
def test_no_diagnostic_wording(data):
    result, *_ = run(data)
    texts = [result.title, result.summary, *result.warnings, *result.assumptions,
             *(m.label for m in result.metrics), *(m.description or "" for m in result.metrics),
             *(f"{n['label']} {n['rule']} {n['explanation']}" for n in result.details["notes"]),
             *result.limitations[1:]]
    for text in texts:
        assert not DIAGNOSTIC.search(text), text
    assert result.limitations[0] == c.DISCLAIMER
    assert result.module == "health"
