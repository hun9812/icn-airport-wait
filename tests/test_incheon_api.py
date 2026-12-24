from pathlib import Path

import httpx
import pytest

# src/airport_wait/incheon_api.py에서 테스트할 대상 (IncheonApiSource),
# 예외 클래스 (ApiError) 가져옴
from airport_wait.incheon_api import ApiError, IncheonApiSource

# path of the file which has mock response
# __file__: current path, __
FIXTURES = Path(__file__).parent / "fixtures"

# make mock response
def make_source(status_code: int, body: bytes) -> IncheonApiSource:
    def handler(request: httpx.Request) -> httpx.Response:
         return httpx.Response(status_code, content=body)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    return IncheonApiSource(url="https://example.test/t1", service_key='test-key', client=client)


def test_fetch_returns_raw_response():
    body = (FIXTURES / "congestion_t1.json").read_bytes()
    source = make_source(200, body)

    assert source.fetch() == body

def test_fetch_raises_when_status_is_403():
    body = (FIXTURES / "error_key_not_registered.json").read_bytes()
    source = make_source(403, body)

    with pytest.raises(ApiError):
        source.fetch()

def test_fetch_raises_when_status_is_200_but_body_is_error():
    body = (FIXTURES / "error_key_not_registered.json").read_bytes()
    source = make_source(200, body)

    with pytest.raises(ApiError):
        source.fetch()

def test_fetch_calls_given_url():
    body = (FIXTURES / "congestion_t1.json").read_bytes()
    called_paths = []

    def handler(request: httpx.Request) -> httpx.Response:
        called_paths.append(request.url.path)
        return httpx.Response(200, content=body)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    source = IncheonApiSource(url="https://example.test/t2", service_key="test-key", client=client)

    source.fetch()

    assert called_paths == ["/t2"]
