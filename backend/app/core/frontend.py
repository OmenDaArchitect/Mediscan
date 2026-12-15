"""Serve the built React app from the API server, so one origin serves everything.

- /assets/* : Vite's hashed files, cached for a year (their names change when content changes).
- /favicon.svg and other top-level files in the build folder: served as they are.
- any other GET outside /api : index.html (not cached), so the browser app can show
  /modules/health, /history/<id> and so on, also after a refresh or from a bookmark.
- /api/... paths that do not exist keep the JSON "not found" error, never the web page.

Registered after the API routes, so API routes always win.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from app.domain.exceptions import NotFoundError

ASSET_CACHE = "public, max-age=31536000, immutable"
PAGE_CACHE = "no-cache"


class _HashedAssets(StaticFiles):
    async def get_response(self, path: str, scope: Scope):  # type: ignore[override]
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = ASSET_CACHE
        return response


def mount_frontend(app: FastAPI, dist_dir: str) -> None:
    dist = Path(dist_dir).resolve()
    index = dist / "index.html"
    top_level_files = {item.name for item in dist.iterdir() if item.is_file()}

    if (dist / "assets").is_dir():
        app.mount("/assets", _HashedAssets(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def serve_app(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise NotFoundError("Not Found")
        # Only exact top-level file names are served directly: no folders, so no path tricks.
        if path in top_level_files and path != "index.html":
            return FileResponse(dist / path, headers={"Cache-Control": PAGE_CACHE})
        return FileResponse(index, headers={"Cache-Control": PAGE_CACHE})
