"""HEALTH upload limits: 20 per minute per client IP and two analyses at once, answered with 429."""

import threading
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core import rate_limit
from app.core.config import get_settings
from app.core.rate_limit import UploadLimiter
from app.domain.exceptions import RateLimitedError
from app.main import create_app
from tests.health_images import checkerboard, encode


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def test_twenty_uploads_per_minute_then_429_until_the_window_moves() -> None:
    clock = FakeClock()
    limiter = UploadLimiter(per_minute=20, max_concurrent=2, clock=clock)
    for _ in range(20):
        limiter.check_rate("203.0.113.7")
        clock.now += 1
    with pytest.raises(RateLimitedError) as info:
        limiter.check_rate("203.0.113.7")
    assert info.value.status_code == 429 and info.value.retry_after_seconds == 40
    limiter.check_rate("198.51.100.4")  # another client is not affected
    clock.now += 40  # the first upload has left the 60-second window
    limiter.check_rate("203.0.113.7")


def test_at_most_two_analyses_at_once() -> None:
    limiter = UploadLimiter(per_minute=20, max_concurrent=2)
    limiter.enter()
    limiter.enter()
    with pytest.raises(RateLimitedError) as info:
        limiter.enter()
    assert "busy" in info.value.message
    limiter.leave()
    limiter.enter()  # a slot is free again


def test_quiet_clients_are_forgotten(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rate_limit, "_SWEEP_EVERY", 3)
    clock = FakeClock()
    limiter = UploadLimiter(per_minute=20, max_concurrent=2, clock=clock)
    limiter.check_rate("a")
    limiter.check_rate("b")
    clock.now += 61
    limiter.check_rate("c")  # third call sweeps
    assert set(limiter._hits) == {"c"}


@pytest.fixture
def limited_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE", "3")
    get_settings.cache_clear()
    try:
        yield TestClient(create_app())
    finally:
        get_settings.cache_clear()


def _upload(client: TestClient, body: bytes) -> object:
    return client.post("/api/health/image-quality", content=body, headers={"Content-Type": "image/png"})


def test_the_fourth_upload_gets_the_shared_429_error(limited_client: TestClient, db: object) -> None:
    image = encode(checkerboard())
    for _ in range(3):
        assert _upload(limited_client, image).status_code == 200
    response = _upload(limited_client, image)
    assert response.status_code == 429
    assert response.json()["status"] == "error"
    assert response.json()["error"]["code"] == "RATE_LIMITED"
    assert int(response.headers["retry-after"]) >= 1
    # Other modules are not limited.
    assert limited_client.get("/api/health/limits").status_code == 200
    assert limited_client.post("/api/laboratory/dilution", json={"c1": 1, "v1": 10, "c2": 0.1, "v2": None}).status_code == 200


def test_a_busy_server_answers_429_without_saving(limited_client: TestClient, db: object) -> None:
    limiter: UploadLimiter = limited_client.app.state.health_upload_limiter  # type: ignore[attr-defined]
    limiter.enter()
    limiter.enter()
    try:
        response = _upload(limited_client, encode(checkerboard()))
    finally:
        limiter.leave()
        limiter.leave()
    assert response.status_code == 429
    assert response.json()["error"]["code"] == "RATE_LIMITED"
    assert limited_client.get("/api/history").json()["total"] == 0
    assert limiter._running == 0


def test_slots_are_released_after_failures(limited_client: TestClient, db: object) -> None:
    limiter: UploadLimiter = limited_client.app.state.health_upload_limiter  # type: ignore[attr-defined]
    response = _upload(limited_client, b"\x89PNG\r\n\x1a\n" + b"broken")
    assert response.status_code in (400, 415)
    assert limiter._running == 0


def test_concurrent_uploads_never_exceed_two_running(limited_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    limiter: UploadLimiter = limited_client.app.state.health_upload_limiter  # type: ignore[attr-defined]
    limiter.per_minute = 100
    peak, lock, release = [0], threading.Lock(), threading.Event()
    original_enter = limiter.enter

    def tracking_enter() -> None:
        original_enter()
        with lock:
            peak[0] = max(peak[0], limiter._running)

    monkeypatch.setattr(limiter, "enter", tracking_enter)
    from app.api.routes import health as health_routes

    real_analyse = health_routes.analyse_image

    def slow_analyse(*args: object, **kwargs: object):  # type: ignore[no-untyped-def]
        release.wait(timeout=5)
        return real_analyse(*args, **kwargs)

    monkeypatch.setattr(health_routes, "analyse_image", slow_analyse)
    image = encode(checkerboard())
    statuses: list[int] = []

    def worker() -> None:
        statuses.append(_upload(limited_client, image).status_code)

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for thread in threads:
        thread.start()
    threading.Timer(1.0, release.set).start()
    for thread in threads:
        thread.join(timeout=15)
    assert peak[0] <= 2
    assert sorted(statuses).count(200) == 2 and statuses.count(429) == 2
