from __future__ import annotations

import os
import random
import time
from http import HTTPStatus
from typing import Any, Dict, Iterator, Mapping, Optional, Type, TypeVar

import httpx

from ._generated import Resources
from ._models import Answer, Model, Page
from ._query import Subject, build_query
from ._version import __version__

A = TypeVar("A", bound=Answer)
M = TypeVar("M", bound=Model)

DEFAULT_BASE_URL = "https://api.virev.ai"
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})


class VirevError(Exception):
    """A non-2xx answer from the API, with its HTTP `status`, the API's error `code`, `message` and `request_id`."""

    def __init__(self, status: int, code: Optional[str], message: str, request_id: Optional[str], body: Any) -> None:
        super().__init__(f"{status} {code}: {message}" if code else f"{status}: {message}")
        self.status = status
        self.code = code
        self.message = message
        self.request_id = request_id
        self.body = body


class BadRequestError(VirevError):
    """400: the call's arguments are wrong; `message` says which."""


class AuthenticationError(VirevError):
    """401: the API key is missing, unknown or revoked."""


class InsufficientBalanceError(VirevError):
    """402: the workspace's balance does not cover the call. Top up at https://api.virev.ai/dashboard."""


class PermissionDeniedError(VirevError):
    """403: the key may not make this call, or the account is private or hidden."""


class NotFoundError(VirevError):
    """404: no such account, post or job."""


class RateLimitError(VirevError):
    """429: too many calls a minute, after the client's own retries."""


class ServerError(VirevError):
    """5xx: the API or a platform failed, after the client's own retries. A failed call is never billed."""


ERRORS: Dict[int, Type[VirevError]] = {
    HTTPStatus.BAD_REQUEST: BadRequestError,
    HTTPStatus.UNAUTHORIZED: AuthenticationError,
    HTTPStatus.PAYMENT_REQUIRED: InsufficientBalanceError,
    HTTPStatus.FORBIDDEN: PermissionDeniedError,
    HTTPStatus.NOT_FOUND: NotFoundError,
    HTTPStatus.TOO_MANY_REQUESTS: RateLimitError,
}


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

    def _call(
        self,
        method: str,
        path: str,
        params: Dict[str, Any],
        json: Any = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        query = {k: _wire(v) for k, v in params.items() if v is not None}
        response = self._send(method, self.base_url + path, query, json, headers or {})
        if response.is_success:
            return response.json()
        raise _error(response)

    def _model(self, cls: Type[M], method: str, path: str, params: Dict[str, Any]) -> M:
        return cls(self._call(method, path, params))

    def _subject(
        self,
        subject: Subject[A],
        ids: Mapping[str, Optional[str]],
        parts: Mapping[str, Any],
        options: Mapping[str, Any],
        headers: Optional[Mapping[str, Optional[str]]] = None,
    ) -> A:
        """One subject call. `headers` holds the arguments sent as a request header, never in the URL."""
        query = build_query(subject, ids, parts, options)
        return self._answer(subject, query, {k: v for k, v in (headers or {}).items() if v is not None})

    def _answer(self, subject: Subject[A], query: Dict[str, str], headers: Mapping[str, str]) -> A:
        def fetch(part: str, cursor: str) -> Optional[Page[Any]]:
            entries = [e for e in query.get("include", "").split(",") if e.split(":")[0].split("@")[0] == part]
            # The API refuses another part's own option, such as posts_since or posts_speed, when include leaves that
            # part out. A subject field can start with a part's name too, as note_id does on a note, and it stays.
            others = tuple(f"{p.key}_" for p in subject.parts if p.key != part)
            kept = {k: v for k, v in query.items() if k in subject.fields or not k.startswith(others)}
            again = {**kept, "include": entries[0] if entries else part, "cursor": cursor}
            answer = self._answer(subject, again, headers)
            _raise_if_job(answer, part)
            return getattr(answer, _attr(subject, part))

        cls = subject.answer_class(query.get("include", ""))
        return cls(self._call("GET", subject.path, query, headers=headers), fetch)  # type: ignore[return-value]

    def _subject_items(
        self,
        subject: Subject[Any],
        ids: Mapping[str, Optional[str]],
        parts: Mapping[str, Any],
        options: Mapping[str, Any],
    ) -> Iterator[Any]:
        query = build_query(subject, ids, parts, options)
        entries = [e for e in query.get("include", "").split(",") if e]
        lists = [e for e in entries if subject.part(e.split(":")[0].split("@")[0]).paged]
        if len(entries) != 1 or len(lists) != 1:
            names = ", ".join(p.key for p in subject.parts if p.paged)
            raise TypeError(f"name exactly one list part to read item by item: {names}")
        part = lists[0].split(":")[0].split("@")[0]
        answer = self._answer(subject, query, {})
        _raise_if_job(answer, part)
        page = getattr(answer, _attr(subject, part))
        if page is not None:
            yield from page.auto_paging_iter()

    def _send(
        self, method: str, url: str, query: Dict[str, str], json: Any, headers: Mapping[str, str]
    ) -> httpx.Response:
        attempt = 0
        while True:
            try:
                response = self._http.request(
                    method, url, params=query, json=json, headers={**headers, **self._headers}
                )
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


def _attr(subject: Subject[Any], part: str) -> str:
    for attr, spec in subject.answer._parts.items():
        if spec[0] == part:
            return attr
    raise KeyError(part)


def _raise_if_job(answer: Answer, part: str) -> None:
    job = next((j for j in answer.get("jobs") or [] if j.get("part") == part), None)
    if job:
        raise ValueError(
            f"{part} became crawl job {job['id']}, because its count is past what one call answers;"
            " read it with jobs.results or ask for fewer."
        )


def _error(response: httpx.Response) -> VirevError:
    try:
        body: Any = response.json()
    except ValueError:
        body = response.text
    status = response.status_code
    cls = ERRORS.get(status) or (ServerError if status >= 500 else VirevError)
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        return cls(
            status,
            error.get("code"),
            error.get("message") or response.reason_phrase,
            error.get("request_id") or response.headers.get("x-request-id"),
            body,
        )
    message = body if isinstance(body, str) and body else response.reason_phrase
    return cls(status, None, message, response.headers.get("x-request-id"), body)
