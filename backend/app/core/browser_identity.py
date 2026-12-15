"""Per-browser history isolation.

Each browser receives a random identifier in an HttpOnly cookie. The server creates it with
`secrets.token_urlsafe(32)` (256 random bits), so it cannot be guessed. History records store
only a SHA-256 hash of it, never the cookie value itself.

Beginner note: this keeps one browser's history separate from another's. It is NOT a login:
anyone using the same browser profile sees the same history, and clearing cookies loses access
to it. It is not a secure environment for medical or other sensitive data.
"""

import hashlib
import re
import secrets
from typing import Annotated

from fastapi import Depends, Request, Response

from app.core.config import get_settings

COOKIE_NAME = "mediscan_browser"
COOKIE_PATH = "/api"  # only API requests need it
COOKIE_MAX_AGE = 365 * 24 * 60 * 60  # one year
_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{43}")  # exactly what token_urlsafe(32) produces


def new_token() -> str:
    return secrets.token_urlsafe(32)


def owner_hash(token: str) -> str:
    """The value stored with history records."""
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def get_browser_owner(request: Request, response: Response) -> str:
    """FastAPI dependency: the current browser's owner hash, issuing a cookie on first use."""
    token = request.cookies.get(COOKIE_NAME)
    if token is None or not _TOKEN_PATTERN.fullmatch(token):
        token = new_token()
        response.set_cookie(
            COOKIE_NAME,
            token,
            max_age=COOKIE_MAX_AGE,
            path=COOKIE_PATH,
            httponly=True,  # page scripts cannot read it
            samesite="lax",  # not sent with cross-site requests
            secure=get_settings().secure_cookies,
        )
    return owner_hash(token)


BrowserOwner = Annotated[str, Depends(get_browser_owner)]
