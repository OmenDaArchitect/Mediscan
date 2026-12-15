from app.schemas.common import Metric, ResultEnvelope
from app.utils.reporting import REPORT_DISCLAIMER, build_json_report, report_filename


def _envelope(title: str = "Aspirin") -> ResultEnvelope:
    return ResultEnvelope(
        module="chemistry",
        created_at="2026-12-15T10:00:00+00:00",
        title=title,
        summary="Test",
        metrics=[Metric(key="mw", label="Molecular weight", value=180.16, unit="g/mol")],
    )


def test_json_report_contains_metadata_and_result() -> None:
    report = build_json_report(_envelope())
    assert report["report"]["disclaimer"] == REPORT_DISCLAIMER
    assert report["report"]["format_version"] == "1.0"
    assert report["result"]["metrics"][0]["unit"] == "g/mol"


def test_report_filename_is_safe() -> None:
    assert report_filename(_envelope()) == "mediscan-chemistry-aspirin-2026-12-15.json"
    nasty = report_filename(_envelope('../../etc/passwd"\r\nX: y'))
    assert "/" not in nasty and '"' not in nasty and "\n" not in nasty and ".." not in nasty
    assert report_filename(_envelope("!!!")) == "mediscan-chemistry-analysis-2026-12-15.json"
