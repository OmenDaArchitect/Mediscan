"""The shared in-memory upload reader, tested through a tiny throw-away app."""

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.core.errors import register_error_handlers
from app.core.uploads import read_limited_body

LIMIT = 100
app = FastAPI()
register_error_handlers(app)


@app.post("/echo")
async def echo(request: Request) -> dict:
    data = await read_limited_body(request, LIMIT)
    return {"size": len(data)}


client = TestClient(app)


def test_reads_body_up_to_the_limit():
    assert client.post("/echo", content=b"x" * LIMIT).json() == {"size": LIMIT}


def test_rejects_body_over_the_limit():
    response = client.post("/echo", content=b"x" * (LIMIT + 1))
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_rejects_streamed_body_over_the_limit_without_content_length():
    def chunks():
        for _ in range(5):
            yield b"x" * 30

    response = client.post("/echo", content=chunks())
    assert response.status_code == 413


def test_rejects_empty_body():
    response = client.post("/echo", content=b"")
    assert response.status_code == 400
    assert response.json()["error"]["field"] == "file"
