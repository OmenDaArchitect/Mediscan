"""Read an uploaded file from the request body, in memory only, with a hard size limit.

Beginner note: files are sent as the raw request body (not multipart form data), so
nothing is spooled to a temporary file on disk. Reading stops as soon as the limit is
passed, so an oversized upload never fills memory.
"""

from fastapi import Request

from app.domain.exceptions import InputValidationError, PayloadTooLargeError


def _too_large(max_bytes: int) -> PayloadTooLargeError:
    return PayloadTooLargeError(
        f"The file is larger than the {max_bytes // (1024 * 1024)} MB limit.", field="file"
    )


async def read_limited_body(request: Request, max_bytes: int) -> bytes:
    """Return the request body as bytes; raise 413 above `max_bytes` and 400 when empty."""
    declared = request.headers.get("content-length")
    if declared is not None and declared.isdigit() and int(declared) > max_bytes:
        raise _too_large(max_bytes)  # refuse before reading anything

    body = bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body) > max_bytes:
            raise _too_large(max_bytes)
    if not body:
        raise InputValidationError("No file was received. Choose an image and try again.", field="file")
    return bytes(body)
