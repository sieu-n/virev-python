from __future__ import annotations

import inspect
import json
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

import httpx
import pytest
from generate import SNAPSHOT

from virev import Virev

DOC = json.loads(SNAPSHOT.read_text())
SUBJECTS = {p: item["get"] for p, item in DOC["paths"].items() if "x-parts" in item.get("get", {})}
EMPTY = {"data": {}, "meta": {"cost": "$0", "request_id": "r", "cached": False, "parts": []}}


def recording() -> Tuple[Virev, List[httpx.Request]]:
    seen: List[httpx.Request] = []
    api = Virev(
        api_key="kb_live_test",
        base_url="https://api.test",
        http_client=httpx.Client(
            transport=httpx.MockTransport(lambda r: seen.append(r) or httpx.Response(200, json=EMPTY))
        ),
    )
    return api, seen


def method_of(api: Virev, path: str):
    _, _, platform, subject = path.split("/")
    return getattr(getattr(api, platform), subject)


def cases() -> List[Tuple[str, Dict[str, Any], str]]:
    """Every part of every subject, each way it can be set, with the include string that means the same."""
    out: List[Tuple[str, Dict[str, Any], str]] = []
    for path, op in SUBJECTS.items():
        for part in op["x-parts"]:
            key = part["key"]
            out.append((path, {key: True}, key))
            if part.get("paged"):
                out.append((path, {key: 7}, f"{key}:7"))
            for setting in part.get("settings", []):
                out.append((path, {key: setting}, f"{key}:{setting}"))
            if part.get("raw"):
                out.append((path, {key: True, "raw": [key]}, f"{key}:raw"))
            if part.get("cached"):
                out.append((path, {key: True, "cached": {key: "live"}}, f"{key}@live"))
        keys = [p["key"] for p in op["x-parts"]]
        out.append((path, {k: True for k in reversed(keys)}, ",".join(keys)))
    return out


@pytest.mark.parametrize("path,kwargs,include", cases())
def test_named_parts_send_the_include_string_they_stand_for(path: str, kwargs: Dict[str, Any], include: str):
    api, seen = recording()
    subject = SUBJECTS[path]["x-subject"]["fields"][0]["name"]
    method_of(api, path)("x", **kwargs)
    method_of(api, path)(**{subject: "x"}, include=include)
    assert dict(seen[0].url.params) == dict(seen[1].url.params) == {subject: "x", "include": include}


def test_the_owners_cell_in_both_forms_sends_one_query():
    """include="account,posts:20" as arguments."""
    api, seen = recording()
    api.instagram.creator("romeestrijd", account=True, posts=20)
    api.instagram.creator(handle="romeestrijd", include="account,posts:20")
    assert str(seen[0].url) == str(seen[1].url)
    assert dict(seen[0].url.params) == {"handle": "romeestrijd", "include": "account,posts:20"}


def test_no_part_named_reads_the_default_parts():
    api, seen = recording()
    api.instagram.creator("@nike")
    assert dict(seen[0].url.params) == {"handle": "@nike"}


def test_a_link_or_an_id_goes_by_its_own_field():
    api, seen = recording()
    api.instagram.creator(url="https://www.instagram.com/nike/")
    api.tiktok.creator(sec_uid="MS4wLjAB", posts=5)
    assert dict(seen[0].url.params) == {"url": "https://www.instagram.com/nike/"}
    assert dict(seen[1].url.params) == {"sec_uid": "MS4wLjAB", "include": "posts:5"}


def test_settings_and_flags_combine_in_one_entry():
    api, seen = recording()
    api.instagram.creator("nike", posts=50, email="thorough", raw=["posts"], cached={"email": "live"})
    assert seen[0].url.params["include"] == "posts:50:raw,email:thorough@live"
    # A raw part takes its own cached as its semantic form does.
    api.instagram.creator("nike", posts=50, raw=["posts"], cached={"posts": "live"})
    assert seen[1].url.params["include"] == "posts:50:raw@live"


def test_raw_true_reads_every_named_part_that_has_a_raw_form():
    api, seen = recording()
    api.instagram.creator("nike", account=True, email=True, raw=True)
    api.instagram.creator("nike", raw=True)
    assert seen[0].url.params["include"] == "account:raw,email"
    assert seen[1].url.params["include"] == "account:raw,posts:raw"


def test_dates_files_and_cache_take_python_values():
    api, seen = recording()
    seoul = timezone(timedelta(hours=9))
    api.instagram.creator(
        "nike",
        posts=100,
        posts_since=date(2025, 9, 1),
        posts_until=datetime(2025, 9, 30, 12, 0, tzinfo=seoul),
        files=["thumbnail", "video"],
        cached="live",
    )
    api.instagram.creator("nike", posts=True, posts_since=datetime(2025, 9, 1, 8, 30), files="thumbnail")
    assert dict(seen[0].url.params) == {
        "handle": "nike",
        "include": "posts:100",
        "posts_since": "2025-09-01",
        "posts_until": "2025-09-30T12:00:00+09:00",
        "files": "thumbnail,video",
        "cached": "live",
    }
    assert seen[1].url.params["posts_since"] == "2025-09-01T08:30:00+00:00"
    assert seen[1].url.params["files"] == "thumbnail"


@pytest.mark.parametrize(
    "kwargs,error,words",
    [
        ({"include": "account", "posts": 20}, TypeError, "not both"),
        ({"include": "account", "raw": ["posts"]}, TypeError, "not both"),
        ({"posts": 0}, ValueError, "1 or more"),
        ({"posts": "20"}, TypeError, "count"),
        ({"email": "deep"}, ValueError, "'fast' or 'thorough'"),
        ({"ai": 3}, TypeError, "takes True"),
        ({"email": True, "raw": ["email"]}, ValueError, "no raw form"),
        ({"ai": True, "cached": {"ai": "live"}}, ValueError, "own saved answer"),
        ({"cached": "fresh"}, ValueError, "live, auto, cache_only"),
        ({"posts": False}, ValueError, "every part argument is False"),
        ({"raw": "posts"}, TypeError, "list of parts"),
    ],
)
def test_arguments_the_api_would_refuse_raise_before_any_call(kwargs: Dict[str, Any], error: type, words: str):
    api, seen = recording()
    with pytest.raises(error, match=words):
        api.instagram.creator("nike", **kwargs)
    assert seen == []


def test_a_subject_needs_exactly_one_of_its_fields():
    api, seen = recording()
    with pytest.raises(TypeError, match="pass handle or url"):
        api.instagram.creator()
    with pytest.raises(TypeError, match="not handle and url"):
        api.instagram.creator("nike", url="https://www.instagram.com/nike/")
    assert seen == []


def test_every_subject_method_takes_its_parts_fields_and_options_by_name():
    api, _ = recording()
    for path, op in SUBJECTS.items():
        params = inspect.signature(method_of(api, path)).parameters
        fields = [f["name"] for f in op["x-subject"]["fields"]]
        assert list(params)[0] == fields[0], path
        assert params[fields[0]].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD, path
        wanted = set(fields) | {p["key"] for p in op["x-parts"]} | {p["name"] for p in op["parameters"]}
        if any(p.get("raw") for p in op["x-parts"]):
            wanted.add("raw")
        if "Callback-Authorization" in op.get("x-headers", []):
            wanted.add("callback_authorization")
        assert set(params) == wanted, path


def test_callback_authorization_goes_in_a_header_of_the_call_and_its_next_page_never_in_a_url():
    seen: List[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        first = len(seen) == 1
        posts = {"items": [{"id": "1"}], "next_cursor": "c1" if first else None, "has_more": first}
        return httpx.Response(200, json={**EMPTY, "data": {"posts": posts}})

    api = Virev(
        api_key="kb_live_test",
        base_url="https://api.test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    hook: Dict[str, Any] = {"posts": 1, "callback_url": "https://example.com/hook"}
    answer = api.instagram.creator("nike", **hook, callback_authorization="Bearer hook-secret")
    assert answer.posts is not None
    answer.posts.next_page()
    assert [r.headers["callback-authorization"] for r in seen] == ["Bearer hook-secret"] * 2
    assert [r.headers["authorization"] for r in seen] == ["Bearer kb_live_test"] * 2
    assert all("secret" not in str(r.url) and "authorization" not in str(r.url).lower() for r in seen)

    api.instagram.creator("nike", **hook)
    assert seen[2].url == seen[0].url
    assert set(seen[0].headers) - set(seen[2].headers) == {"callback-authorization"}
