"""MEDISCAN HEALTH routes: image limits and image-quality analysis.

The image is sent as the raw request body (Content-Type image/jpeg or image/png), read in
memory with a hard size limit, analysed and discarded. Only the result and a file-name-free
summary (format, byte size, dimensions) are saved to history.

Uploads are rate limited per client IP, and only a few analyses run at once (core/rate_limit.py).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.browser_identity import BrowserOwner
from app.core.rate_limit import UploadLimiter
from app.core.uploads import read_limited_body
from app.db.session import get_db
from app.schemas.common import ResultEnvelope
from app.services import history_service
from app.services.health.analysis import analyse_image
from app.services.health.common import limits, max_bytes

router = APIRouter(prefix="/api/health", tags=["health"])
DbSession = Annotated[Session, Depends(get_db)]

_BINARY = {"schema": {"type": "string", "format": "binary"}}


@router.get("/limits", summary="Accepted image formats and size limits")
def get_limits() -> dict:
    return limits()


@router.post(
    "/image-quality",
    response_model=ResultEnvelope,
    summary="Technical image-quality indicators for one JPEG or PNG image (not a diagnosis)",
    openapi_extra={"requestBody": {"required": True, "content": {"image/jpeg": _BINARY, "image/png": _BINARY}}},
)
async def post_image_quality(request: Request, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    limiter: UploadLimiter = request.app.state.health_upload_limiter
    limiter.check_rate(request.client.host if request.client else "unknown")  # before reading the body
    data = await read_limited_body(request, max_bytes())
    limiter.enter()
    try:
        # Decoding and statistics are CPU work: run them off the event loop.
        result, input_summary = await run_in_threadpool(analyse_image, data, request.headers.get("content-type"))
    finally:
        limiter.leave()
        del data  # the image bytes are not kept beyond this request
    return await run_in_threadpool(history_service.save_analysis, db, result, input_summary, owner=owner)
