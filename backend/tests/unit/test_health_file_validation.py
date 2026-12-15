"""HEALTH file validation: contents decide, limits are checked before decoding."""

import pytest

from app.domain.exceptions import InputValidationError, UnsupportedMediaError
from app.services.health.file_validation import validate_image
from tests import health_images as hi


def test_accepts_png_and_jpeg():
    png = validate_image(hi.encode(hi.gradient()))
    assert (png.format, png.width, png.height, png.mode) == ("PNG", 256, 256, "L")
    jpg = validate_image(hi.encode(hi.grey_as_rgb(), "JPEG"))
    assert jpg.format == "JPEG" and jpg.mode == "RGB"
    assert png.file_size_bytes > 0 and png.notes == []


def test_extension_and_declared_type_do_not_decide():
    data = hi.encode(hi.gradient(), "JPEG")
    check = validate_image(data, declared_type="image/png")
    assert check.format == "JPEG"
    assert "contents are JPEG" in check.notes[0]
    assert validate_image(data, declared_type="application/octet-stream").notes == []


@pytest.mark.parametrize("data, what", [
    (b"This is a text file pretending to be a PNG image.", "not a recognised image"),
    (hi.encode(hi.gradient(), "GIF"), "GIF"),
    (hi.encode(hi.gradient(), "TIFF"), "TIFF"),
    (hi.encode(hi.gradient(), "BMP"), "BMP"),
    (hi.encode(hi.gradient().convert("RGB"), "WEBP"), "WebP"),
    (b"\x00" * 128 + b"DICM" + b"\x00" * 64, "DICOM"),
    (b"%PDF-1.7\n", "PDF"),
])
def test_rejects_other_file_types_with_415(data, what):
    with pytest.raises(UnsupportedMediaError) as err:
        validate_image(data)
    assert what in err.value.message
    assert err.value.status_code == 415 and err.value.field == "file"


@pytest.mark.parametrize("data", [
    hi.truncated(hi.encode(hi.checkerboard())),          # PNG cut in half
    hi.encode(hi.checkerboard())[:40],                   # PNG header only
    b"\x89PNG\r\n\x1a\n" + b"garbage" * 20,               # PNG signature, no valid chunks
    b"\xff\xd8\xff" + b"\x00" * 50,                       # JPEG signature, nothing else
])
def test_rejects_damaged_files(data):
    with pytest.raises(InputValidationError, match="damaged or incomplete"):
        validate_image(data)


def test_rejects_too_many_pixels_before_decoding():
    data = hi.huge_declared_png()
    assert len(data) < 200_000  # tiny file, 48 megapixels declared
    with pytest.raises(InputValidationError, match=r"48\.0 megapixels\); the limit is 40"):
        validate_image(data)


@pytest.mark.parametrize("size", [(31, 500), (500, 20), (1, 1)])
def test_rejects_too_small(size):
    with pytest.raises(InputValidationError, match="at least 32 pixels"):
        validate_image(hi.encode(hi.uniform(size=size)))


def test_accepts_extreme_but_allowed_dimensions():
    check = validate_image(hi.encode(hi.uniform(size=(32, 4000))))
    assert (check.width, check.height) == (32, 4000)


def test_rejects_animated_png():
    with pytest.raises(InputValidationError, match="multi-frame"):
        validate_image(hi.animated_png())


def test_accepts_sixteen_bit_and_rgba():
    assert validate_image(hi.encode(hi.sixteen_bit_ramp())).mode.startswith("I")
    assert validate_image(hi.encode(hi.rgba_half_transparent())).mode == "RGBA"
