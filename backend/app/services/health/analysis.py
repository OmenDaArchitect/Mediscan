"""MEDISCAN HEALTH: validate → decode → measure → ResultEnvelope with neutral quality notes.

The result contains no file name, no EXIF/GPS metadata and no image data. Quality notes
describe the image as a picture (brightness, contrast, sharpness...), never its content.
"""

from dataclasses import asdict, dataclass

import numpy as np
import PIL

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, Provenance, ResultEnvelope
from app.services.calculators.common import rounded
from app.services.health import common as c
from app.services.health.file_validation import ImageCheck, validate_image
from app.services.health.image_loading import LoadedImage, load_image
from app.services.health.image_quality import pixel_statistics
from app.services.history_service import utc_now_iso


@dataclass(frozen=True)
class QualityNote:
    key: str
    label: str
    status: str        # "ok" (within the rule-of-thumb range), "check" (worth a look) or "info"
    value: str
    rule: str          # the rule of thumb used, in words
    explanation: str


def _f(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}"


def quality_notes(check: ImageCheck, img: LoadedImage, s: dict) -> list[QualityNote]:
    notes: list[QualityNote] = []

    def add(key, ok, ok_label, check_label, value, rule, explanation, *, info=False):
        status = "info" if info else ("ok" if ok else "check")
        notes.append(QualityNote(key, ok_label if ok and not info else check_label, status, value, rule, explanation))

    mean = s["mean"]
    if mean < c.DARK_MEAN:
        add("brightness", False, "", "Image appears dark", _f(mean), f"mean brightness below {c.DARK_MEAN} of 255",
            "Detail in dark regions may be hard to see.")
    elif mean > c.BRIGHT_MEAN:
        add("brightness", False, "", "Image appears very bright", _f(mean), f"mean brightness above {c.BRIGHT_MEAN} of 255",
            "Detail in bright regions may be hard to see.")
    else:
        add("brightness", True, "Brightness within the typical range", "", _f(mean),
            f"mean brightness between {c.DARK_MEAN} and {c.BRIGHT_MEAN} of 255", "Overall exposure looks balanced.")
    add("contrast", s["std"] >= c.LOW_CONTRAST_STD, "Contrast within the typical range", "Low contrast", _f(s["std"]),
        f"standard deviation of at least {c.LOW_CONTRAST_STD}", "Low contrast makes edges and fine detail harder to distinguish.")
    add("tonal_range", s["tonal_range"] >= c.NARROW_RANGE, "Tonal range within the typical range", "Narrow tonal range",
        _f(s["tonal_range"]), f"1st–99th percentile spread of at least {c.NARROW_RANGE}",
        "Most pixels share a narrow band of grey levels.")
    add("near_black", s["near_black_percent"] <= c.CLIPPED_DARK_PERCENT, "Little near-black clipping", "Large near-black area",
        f"{_f(s['near_black_percent'])} %", f"at most {c.CLIPPED_DARK_PERCENT} % of pixels at or below {c.NEAR_BLACK}",
        "Dark backgrounds are common in some image types; check that detail is not lost in dark regions.")
    add("near_white", s["near_white_percent"] <= c.CLIPPED_BRIGHT_PERCENT, "Little near-white clipping", "Bright areas clipped",
        f"{_f(s['near_white_percent'])} %", f"at most {c.CLIPPED_BRIGHT_PERCENT} % of pixels at or above {c.NEAR_WHITE}",
        "Pixels at the top of the scale cannot show detail.")
    add("sharpness", s["sharpness"] >= c.LOW_SHARPNESS, "Sharpness index within the typical range",
        "Possible blur or little fine detail", _f(s["sharpness"]), f"Laplacian variance of at least {c.LOW_SHARPNESS}",
        "A low value can come from blur, from smooth content or from earlier downscaling; the index cannot tell which.")
    short = min(check.width, check.height)
    add("resolution", short >= c.LOW_RESOLUTION_SIDE_PX, "Resolution within the typical range", "Low resolution",
        f"{check.width} × {check.height} px", f"shorter side of at least {c.LOW_RESOLUTION_SIDE_PX} px",
        "Small images contain little detail.")

    bpp = check.file_size_bytes * 8 / (check.width * check.height)
    if check.format == "JPEG" and bpp < c.HIGH_COMPRESSION_BPP:
        add("compression", False, "", "High JPEG compression", f"{bpp:.2f} bits per pixel",
            f"at least {c.HIGH_COMPRESSION_BPP} bits per pixel", "Strong compression can add blocky artefacts and remove fine detail.")
    if img.colour_is_grey:
        add("colour", True, "", "Stored as colour, content is greyscale", "R ≈ G ≈ B", "channel difference ≤ 2 for 99 % of pixels",
            "Saving as greyscale would give the same picture in a smaller file.", info=True)
    if img.transparent_percent:
        add("transparency", True, "", "Image has transparent areas", f"{_f(img.transparent_percent)} %", "alpha below 255",
            "Transparent pixels are measured using their stored values.", info=True)
    if max(check.width, check.height) / short > c.EXTREME_ASPECT:
        add("aspect", True, "", "Very elongated image", f"{check.width} × {check.height} px", f"aspect ratio above {c.EXTREME_ASPECT}:1",
            "Statistics are dominated by the long direction.", info=True)
    if img.analysed_size != (check.width, check.height):
        add("reduced", True, "", "Analysed on a reduced copy", f"{img.analysed_size[0]} × {img.analysed_size[1]} px",
            f"longest side at most {c.ANALYSIS_MAX_SIDE_PX} px", "Large images are averaged down to keep memory and time bounded.", info=True)
    for i, text in enumerate(check.notes):
        add(f"file_note_{i}", True, "", "File type note", text, "contents decide the format", text, info=True)
    return notes


def _metric(key, label, value, unit=None, kind="calculated", description=None, group="Quality indicators") -> Metric:
    return Metric(key=key, label=label, value=value, unit=unit, kind=kind, description=description, group=group)


def analyse_image(data: bytes, declared_type: str | None = None) -> tuple[ResultEnvelope, dict]:
    """Return the result and the small, file-name-free summary that history stores."""
    check = validate_image(data, declared_type)
    img = load_image(data, check)
    if float(img.grey.std()) < c.BLANK_STD:
        raise InputValidationError(
            f"The image is blank: every pixel has the same brightness ({img.grey.mean():.0f} of 255), so there is nothing to measure.",
            field="file",
        )
    s = pixel_statistics(img.grey)
    notes = quality_notes(check, img, s)
    to_check = [n for n in notes if n.status == "check"]

    file_group = "File"
    metrics = [
        _metric("mean_brightness", "Mean brightness", round(s["mean"], 2), "of 255", description="Average grey level (0 = black, 255 = white)."),
        _metric("contrast", "Contrast (RMS)", round(s["std"], 2), description="Standard deviation of the grey levels."),
        _metric("tonal_range", "Tonal range (1st–99th percentile)", round(s["tonal_range"], 2), description=f"{s['p1']:.1f} to {s['p99']:.1f}."),
        _metric("near_black_percent", "Near-black pixels", round(s["near_black_percent"], 2), "%", description=f"Grey level ≤ {c.NEAR_BLACK}."),
        _metric("near_white_percent", "Near-white pixels", round(s["near_white_percent"], 2), "%", description=f"Grey level ≥ {c.NEAR_WHITE}."),
        _metric("sharpness", "Sharpness index", rounded(s["sharpness"]),
                description=f"Variance of the Laplacian, measured at {s['sharpness_size'][0]} × {s['sharpness_size'][1]} px."),
        _metric("entropy", "Histogram entropy", round(s["entropy"], 3), "bits", description="0 = a single grey level, 8 = all 256 levels used equally."),
        _metric("format", "Format", check.format, kind="measured", description="Read from the file contents.", group=file_group),
        _metric("width", "Width", check.width, "px", kind="measured", group=file_group),
        _metric("height", "Height", check.height, "px", kind="measured", group=file_group),
        _metric("megapixels", "Megapixels", round(check.width * check.height / 1e6, 3), "MP", group=file_group),
        _metric("file_size", "File size", round(check.file_size_bytes / 1024, 1), "KiB", kind="measured", group=file_group),
        _metric("bit_depth", "Bit depth", img.bit_depth, "bits per channel", kind="measured", group=file_group),
        _metric("channels", "Stored as", img.channels, kind="measured", description=f"Pillow mode {check.mode}.", group=file_group),
        _metric("bits_per_pixel", "Bits per pixel (file size)", round(check.file_size_bytes * 8 / (check.width * check.height), 3),
                description="File size × 8 ÷ number of pixels.", group=file_group),
    ]
    if img.dpi:
        metrics.append(_metric("dpi", "Resolution stored in file", f"{img.dpi[0]:g} × {img.dpi[1]:g}", "dpi", kind="measured",
                               description="As written in the file header; not checked.", group=file_group))
    if img.transparent_percent is not None:
        metrics.append(_metric("transparent_percent", "Transparent pixels", img.transparent_percent, "%"))

    summary = (f"{check.format} image, {check.width} × {check.height} pixels: "
               + (f"{len(to_check)} quality note{'s' if len(to_check) != 1 else ''} to check." if to_check
                  else "no quality notes to check."))
    result = ResultEnvelope(
        module="health",
        created_at=utc_now_iso(),
        title=f"Image quality — {check.width} × {check.height} {check.format}",
        summary=summary,
        metrics=metrics,
        warnings=[f"{n.label}: {n.value} (rule of thumb: {n.rule})." for n in to_check],
        assumptions=[
            "Brightness of colour images is the luma 0.299 R + 0.587 G + 0.114 B (ITU-R BT.601).",
            "16-bit images are scaled to the 0–255 range so all indicators use one scale.",
            f"Statistics use a copy no larger than {c.ANALYSIS_MAX_SIDE_PX} px and the sharpness index a copy no larger than "
            f"{c.SHARPNESS_MAX_SIDE_PX} px on the longest side.",
            c.PRIVACY_NOTE,
        ],
        limitations=[
            c.DISCLAIMER,
            "The indicators describe the image file as a picture, not what it shows.",
            "Results depend on how the image was exported (windowing, compression, resizing).",
        ],
        provenance=[Provenance(
            source="MEDISCAN HEALTH",
            detail="Image decoded with Pillow; pixel statistics computed with NumPy.",
            version=f"Pillow {PIL.__version__}, NumPy {np.__version__}",
            kind="calculated",
        )],
        details={
            "calculator": "image_quality",
            "file": {"format": check.format, "width": check.width, "height": check.height,
                     "file_size_bytes": check.file_size_bytes, "mode": check.mode, "bit_depth": img.bit_depth,
                     "channels": img.channels},
            "analysed_size": list(img.analysed_size),
            "histogram": s["histogram"],
            "histogram_bins": c.HISTOGRAM_BINS,
            "notes": [asdict(n) for n in notes],
            "image_stored": False,
        },
    )
    input_summary = {"format": check.format, "file_size_bytes": check.file_size_bytes, "width": check.width, "height": check.height}
    return result, input_summary

