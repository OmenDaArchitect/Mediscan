"""Small in-memory limits for HEALTH image uploads.

Two protections:
- a per-client-IP limit (default 20 uploads in any 60 seconds), and
- a cap on analyses running at the same time (default 2), which bounds memory use.

Beginner note: the counters live in this process's memory. That is correct because MEDISCAN
runs exactly one server process (see the README "Deployment" section). With several
processes each would count separately. The client IP comes from the connection, or from the
hosting platform's proxy headers when uvicorn runs with --proxy-headers.
"""

import math
import threading
import time
from collections import deque
from collections.abc import Callable

from app.domain.exceptions import RateLimitedError

WINDOW_SECONDS = 60.0
BUSY_RETRY_SECONDS = 2
_SWEEP_EVERY = 500  # requests between clean-ups of clients that have gone quiet


class UploadLimiter:
    def __init__(
        self, per_minute: int, max_concurrent: int, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.per_minute = per_minute
        self.max_concurrent = max_concurrent
        self._clock = clock
        self._hits: dict[str, deque[float]] = {}
        self._running = 0
        self._calls = 0
        self._lock = threading.Lock()

    def check_rate(self, client: str) -> None:
        """Record one upload for `client`, or raise RateLimitedError if it is over the limit."""
        now = self._clock()
        with self._lock:
            self._calls += 1
            if self._calls % _SWEEP_EVERY == 0:
                self._sweep(now)
            hits = self._hits.setdefault(client, deque())
            while hits and now - hits[0] >= WINDOW_SECONDS:
                hits.popleft()
            if len(hits) >= self.per_minute:
                wait = max(1, math.ceil(WINDOW_SECONDS - (now - hits[0])))
                raise RateLimitedError(
                    f"You have reached the limit of {self.per_minute} image analyses per minute. "
                    f"Please wait {wait} seconds and try again.",
                    retry_after_seconds=wait,
                )
            hits.append(now)

    def enter(self) -> None:
        """Take one of the analysis slots, or raise RateLimitedError if all are in use."""
        with self._lock:
            if self._running >= self.max_concurrent:
                raise RateLimitedError(
                    "The server is busy analysing other images. Please try again in a few seconds.",
                    retry_after_seconds=BUSY_RETRY_SECONDS,
                )
            self._running += 1

    def leave(self) -> None:
        with self._lock:
            self._running = max(0, self._running - 1)

    def _sweep(self, now: float) -> None:
        stale = [key for key, hits in self._hits.items() if not hits or now - hits[-1] >= WINDOW_SECONDS]
        for key in stale:
            del self._hits[key]
