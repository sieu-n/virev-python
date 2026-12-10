from __future__ import annotations

import os
import random
import time
from typing import Any, Dict, Iterator, Mapping, Optional

import httpx

from ._generated import Resources
from ._version import __version__

DEFAULT_BASE_URL = "https://api.virev.ai"
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})


class VirevError(Exception):
    """A non-2xx answer from the API."""

    def __init__(self, status: int, code: Optional[str], message: str, request_id: Optional[str], body: Any) -> None:
        super().__init__(f"{status} {code}: {message}" if code else f"{status}: {message}")
        self.status = status
        self.code = code
        self.message = message
        self.request_id = request_id
        self.body = body


class Virev(Resources):
    """Client for the api.virev.ai Social Data API."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_retries: int = 2,  # measured: Stripe's and OpenAI's Python SDKs both default to 2 retries
        timeout: Optional[float] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        api_key = api_key or os.environ.get("VIREV_API_KEY")
        if not api_key:
            raise ValueError("pass api_key or set VIREV_API_KEY")
        self.base_url = (base_url or os.environ.get("VIREV_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.max_retries = max_retries
        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": f"virev-python/{__version__}",
        }
        self._http = http_client or httpx.Client(timeout=timeout)
        super().__init__()

    def __enter__(self) -> Virev:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def request(self, method: str, path: str, params: Optional[Mapping[str, Any]] = None, json: Any = None) -> Any:
        """Call any API path, such as a /v1 route, and return the parsed JSON answer."""
        return self._call(method, path, dict(params or {}), json)

    def _call(self, method: str, path: str, params: Dict[str, Any], json: Any = None) -> Any:
        query = {k: _wire(v) for k, v in params.items() if v is not None}
        response = self._send(method, self.base_url + path, query, json)
        if response.is_success:
            return response.json()
        raise _error(response)

    def _items(self, path: str, params: Dict[str, Any]) -> Iterator[Dict[str, Any]]:
        params = dict(params)
        part = str(params["include"]).split(":")[0]
        while True:
            answer = self._call("GET", path, params)
            job = next((j for j in answer.get("jobs") or [] if j.get("part") == part), None)
            if job:
                raise ValueError(
                    f"{part} became crawl job {job['id']}, because its count is past what one call answers;"
                    " read it with jobs.results or ask for fewer."
                )
            read = (answer.get("data") or {}).get(part) or {}
            yield from read.get("items") or []
            if not read.get("has_more") or not read.get("next_cursor"):
                return
            params["cursor"] = read["next_cursor"]

    def _send(self, method: str, url: str, query: Dict[str, str], json: Any) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = self._http.request(method, url, params=query, json=json, headers=self._headers)
            except (httpx.ConnectError, httpx.ConnectTimeout):
                if attempt >= self.max_retries:
                    raise
                time.sleep(_backoff(attempt))
            else:
                if response.status_code not in RETRY_STATUSES or attempt >= self.max_retries:
                    return response
                wait = _retry_after(response.headers.get("retry-after"))
                time.sleep(_backoff(attempt) if wait is None else wait)
            attempt += 1


def _wire(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _backoff(attempt: int) -> float:
    return 0.5 * 2**attempt * (1 - 0.25 * random.random())


def _retry_after(header: Optional[str]) -> Optional[float]:
    try:
        return max(float(header), 0.0) if header else None
    except ValueError:
        return None


def _error(response: httpx.Response) -> VirevError:
    try:
        body: Any = response.json()
    except ValueError:
        body = response.text
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        return VirevError(
            response.status_code,
            error.get("code"),
            error.get("message") or response.reason_phrase,
            error.get("request_id") or response.headers.get("x-request-id"),
            body,
        )
    message = body if isinstance(body, str) and body else response.reason_phrase
    return VirevError(response.status_code, None, message, response.headers.get("x-request-id"), body)
