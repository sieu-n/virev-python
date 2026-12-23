from __future__ import annotations

import json
from typing import Callable, List

import httpx
import pytest

import virev
from virev import Virev, VirevError

Handler = Callable[[httpx.Request], httpx.Response]


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> List[float]:
    waited: List[float] = []
    monkeypatch.setattr(virev._client.time, "sleep", waited.append)
    return waited


def client(handler: Handler, **kwargs) -> Virev:
    return Virev(
        api_key="kb_live_test",
        base_url="https://api.test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
        **kwargs,
    )


def answer(data: dict, status: int = 200, headers: dict | None = None) -> httpx.Response:
    return httpx.Response(status, json=data, headers=headers)


OK = {"data": {"account": {"username": "instagram"}}, "meta": {"cost": "$0.0005", "request_id": "req_1", "parts": []}}


def test_query_carries_the_subject_and_set_options_only():
    seen: List[httpx.Request] = []
    api = client(lambda r: seen.append(r) or answer(OK))
    api.instagram.creator("instagram", include="account,email,ai")
    request = seen[0]
    assert request.url.path == "/v2/instagram/creator"
    assert dict(request.url.params) == {"handle": "instagram", "include": "account,email,ai"}


def test_headers_carry_the_key_and_sdk_version():
    seen: List[httpx.Request] = []
    client(lambda r: seen.append(r) or answer(OK)).youtube.creator(handle="@mkbhd")
    assert seen[0].headers["authorization"] == "Bearer kb_live_test"
    assert seen[0].headers["user-agent"] == f"virev-python/{virev.__version__}"


def test_key_and_base_url_come_from_the_environment(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("VIREV_API_KEY", "kb_live_env")
    monkeypatch.setenv("VIREV_BASE_URL", "https://staging.test/")
    seen: List[httpx.Request] = []
    Virev(
        http_client=httpx.Client(transport=httpx.MockTransport(lambda r: seen.append(r) or answer(OK)))
    ).tiktok.creator("nike")
    assert str(seen[0].url) == "https://staging.test/v2/tiktok/creator?handle=nike"
    assert seen[0].headers["authorization"] == "Bearer kb_live_env"


def test_missing_key_is_refused(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("VIREV_API_KEY", raising=False)
    with pytest.raises(ValueError):
        Virev()


def test_error_envelope_maps_to_virev_error():
    body = {"error": {"code": "insufficient_balance", "message": "Top up", "request_id": "req_9"}}
    with pytest.raises(VirevError) as caught:
        client(lambda r: answer(body, 402)).instagram.creator("instagram")
    error = caught.value
    assert (error.status, error.code, error.message, error.request_id, error.body) == (
        402,
        "insufficient_balance",
        "Top up",
        "req_9",
        body,
    )


@pytest.mark.parametrize("code", ["invalid_api_key", "key_expired", "key_deactivated"])
def test_refused_key_without_a_message_is_an_authentication_error(code: str):
    body = {"error": {"code": code, "request_id": "req_401"}}
    with pytest.raises(virev.AuthenticationError) as caught:
        client(lambda r: answer(body, 401)).instagram.creator("instagram")
    error = caught.value
    assert (error.status, error.code, error.message, error.request_id, error.body) == (
        401,
        code,
        "Unauthorized",
        "req_401",
        body,
    )


def test_error_without_an_envelope_keeps_the_text():
    api = client(
        lambda r: httpx.Response(502, text="<html>bad gateway</html>", headers={"x-request-id": "req_h"}), max_retries=0
    )
    with pytest.raises(VirevError) as caught:
        api.instagram.creator("instagram")
    assert (caught.value.status, caught.value.code, caught.value.request_id) == (502, None, "req_h")
    assert caught.value.body == "<html>bad gateway</html>"


def test_429_waits_retry_after_then_succeeds(sleeps: List[float]):
    answers = iter(
        [answer({"error": {"code": "rate_limit_exceeded", "message": "slow"}}, 429, {"Retry-After": "7"}), answer(OK)]
    )
    assert client(lambda r: next(answers)).instagram.creator("instagram") == OK
    assert sleeps == [7.0]


def test_503_backs_off_and_gives_up_after_max_retries(sleeps: List[float]):
    calls: List[int] = []
    api = client(lambda r: calls.append(1) or answer({"error": {"code": "billing_unavailable", "message": "x"}}, 503))
    with pytest.raises(VirevError) as caught:
        api.instagram.creator("instagram")
    assert caught.value.status == 503
    assert len(calls) == 3
    assert len(sleeps) == 2 and 0.375 <= sleeps[0] <= 0.5 and 0.75 <= sleeps[1] <= 1.0


def test_400_is_not_retried(sleeps: List[float]):
    calls: List[int] = []
    api = client(lambda r: calls.append(1) or answer({"error": {"code": "invalid_request", "message": "bad"}}, 400))
    with pytest.raises(VirevError):
        api.instagram.creator("instagram")
    assert len(calls) == 1 and sleeps == []


def test_connection_error_is_retried(sleeps: List[float]):
    calls: List[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        if len(calls) == 1:
            raise httpx.ConnectError("refused", request=request)
        return answer(OK)

    assert client(handler).instagram.creator("instagram") == OK
    assert len(sleeps) == 1


def test_failed_part_is_a_plain_answer(sleeps: List[float]):
    body = {
        "data": {"account": {"username": "instagram"}, "ai": None},
        "meta": {"cost": "$0.0005", "request_id": "req_1", "parts": []},
        "errors": [{"part": "ai", "status": 502, "code": "upstream_error", "message": "x"}],
    }
    assert client(lambda r: answer(body)).instagram.creator("instagram", include="account,ai") == body
    assert sleeps == []


def test_items_follow_next_cursor_until_has_more_is_false():
    reads = {
        None: {"items": [1, 2], "next_cursor": "c2", "has_more": True},
        "c2": {"items": [3], "next_cursor": "c3", "has_more": True},
        "c3": {"items": [], "next_cursor": None, "has_more": False},
    }
    seen: List[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return answer({"data": {"followers": reads[request.url.params.get("cursor")]}, "meta": {}})

    got = list(client(handler).instagram.creator_items("instagram", "followers:500"))
    assert got == [1, 2, 3]
    assert [r.url.params.get("cursor") for r in seen] == [None, "c2", "c3"]
    assert all(r.url.params["include"] == "followers:500" for r in seen)
    assert all("max_pages" not in r.url.params for r in seen)


def test_items_stop_when_more_is_claimed_without_a_cursor():
    calls: List[int] = []
    body = {"data": {"ads": {"items": [1], "next_cursor": None, "has_more": True}}, "meta": {}}
    api = client(lambda r: calls.append(1) or answer(body))
    assert list(api.meta_ads.advertiser_items("15087023444", "ads")) == [1]
    assert len(calls) == 1


def test_items_raise_when_the_list_became_a_crawl_job():
    body = {"data": {"posts": None}, "meta": {}, "jobs": [{"part": "posts", "id": "job_1"}]}
    with pytest.raises(ValueError, match="posts became crawl job job_1"):
        next(client(lambda r: answer(body, 202)).instagram.creator_items("instagram", "posts:5000"))


def test_answer_whose_lists_became_jobs_is_returned_as_is():
    job = {"id": "job_1", "status": "queued", "status_url": "/v1/jobs/job_1", "results_url": "/v1/jobs/job_1/results"}
    body = {"data": {"posts": None}, "meta": {"cost": "$0.0000", "request_id": "r"}, "jobs": [{"part": "posts", **job}]}
    seen: List[httpx.Request] = []
    api = client(lambda r: seen.append(r) or answer(body, 202))
    assert api.instagram.creator("instagram", include="posts:5000") == body
    assert seen[0].url.params["include"] == "posts:5000"


def test_jobs_routes_quote_the_job_id():
    seen: List[httpx.Request] = []
    api = client(lambda r: seen.append(r) or answer({"data": {}, "meta": {}}))
    api.jobs.get("job_1/x")
    api.jobs.results("job_1", cursor="d2")
    api.jobs.cancel("job_1")
    assert [(r.method, r.url.raw_path.decode()) for r in seen] == [
        ("GET", "/v1/jobs/job_1%2Fx"),
        ("GET", "/v1/jobs/job_1/results?cursor=d2"),
        ("POST", "/v1/jobs/job_1/cancel"),
    ]


def test_request_reaches_any_path_with_params_and_body():
    seen: List[httpx.Request] = []
    api = client(lambda r: seen.append(r) or answer({"data": {"ok": True}}))
    assert api.request("POST", "/v1/contacts/find/fast", {"fast": True}, json={"handle": "nike"}) == {
        "data": {"ok": True}
    }
    assert seen[0].url.path == "/v1/contacts/find/fast" and seen[0].url.params["fast"] == "true"
    assert json.loads(seen[0].content) == {"handle": "nike"}
