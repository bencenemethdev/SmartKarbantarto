import pytest
from starlette.requests import Request

from app.main import unexpected_error_handler


@pytest.mark.asyncio
async def test_unexpected_error_response_does_not_expose_internal_details():
    request = Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/internal",
            "raw_path": b"/internal",
            "query_string": b"",
            "headers": [],
            "client": ("test", 123),
            "server": ("test", 80),
            "state": {"request_id": "test-request"},
        }
    )
    error = RuntimeError("database password must never leak")

    response = await unexpected_error_handler(request, error)

    assert response.status_code == 500
    assert b"database password" not in response.body
    assert b"V\xc3\xa1ratlan szerverhiba t\xc3\xb6rt\xc3\xa9nt." in response.body
