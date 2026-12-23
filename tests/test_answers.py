from __future__ import annotations

import json
import pickle
import sys
from typing import Any, Dict, List

import httpx
import pytest
from generate import ANSWERS

import virev
from virev import Model, Page, Virev, types

FIXTURES = json.loads(ANSWERS.read_text())


def replay(*answers: Dict[str, Any], status: int = 200):
    seen: List[httpx.Request] = []
    queue = list(answers)

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(status, json=queue.pop(0) if len(queue) > 1 else queue[0])

    api = Virev(
        api_key="kb_live_test",
        base_url="https://api.test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    return api, seen


def call(api: Virev, path: str, query: Dict[str, str]):
    _, _, platform, subject = path.split(":")[-1].split("/")
    return getattr(getattr(api, platform), subject)(**query)


@pytest.mark.parametrize("name", sorted(FIXTURES))
def test_a_recorded_answer_of_every_subject_reads_as_typed_objects(name: str):
    fixture = FIXTURES[name]
    api, _ = replay(fixture["answer"])
    answer = call(api, name, fixture["query"])
    assert answer == fixture["answer"]
    assert answer.cost == fixture["answer"]["meta"]["cost"]
    assert answer.request_id == fixture["answer"]["meta"]["request_id"]
    for attr, (key, _, cls, paged) in type(answer)._parts.items():
        value = getattr(answer, attr)
        raw = fixture["answer"]["data"].get(key)
        if raw is None:
            assert value is None
        elif paged:
            assert isinstance(value, Page) and len(value) == len(raw["items"]), attr
            assert all(isinstance(item, cls) for item in value), attr
            assert value.has_more == raw["has_more"] and value.next_cursor == raw["next_cursor"]
        elif cls is not None and isinstance(raw, dict):
            assert isinstance(value, cls) and value.to_dict() == raw, attr
    assert type(answer).__name__ in repr(answer) and len(repr(answer).splitlines()) < 20


def test_the_owners_answer_names_the_post_count_apart_from_the_posts():
    """'posts': None in the printed account was the count, and the 20 posts sat in data.posts."""
    body = json.loads(json.dumps(FIXTURES["prod:/v2/instagram/creator"]["answer"]))
    # A stored profile read logged out holds no post count, so the case sets one.
    saved = {**body["data"]["account"], "posts": 2819}
    body["data"]["account"] = saved
    api, _ = replay(body)
    answer = api.instagram.creator("romeestrijd", account=True, posts=20)
    assert answer.account.followers_count == saved["followers"] > 0
    assert answer.account.posts_count == 2819
    assert answer.posts[0].caption == body["data"]["posts"]["items"][0]["caption"]
    assert answer.posts.has_more is True
    with pytest.raises(AttributeError, match="posts_count; the list itself is the answer's posts part"):
        _ = answer.account.posts
    shown = repr(answer)
    assert f"followers_count={saved['followers']}" in shown
    assert "posts=Page(2 InstagramPosts" in shown and "None" not in shown


def test_reads_by_json_key_still_work():
    fixture = FIXTURES["prod:/v2/instagram/creator"]
    api, _ = replay(fixture["answer"])
    answer = api.instagram.creator("romeestrijd", include="account,posts:20")
    assert answer["data"]["account"]["followers"] == fixture["answer"]["data"]["account"]["followers"]
    assert answer["meta"]["cost"] == fixture["answer"]["meta"]["cost"]
    assert answer.get("errors", []) == []
    assert dict(answer) == fixture["answer"]


def test_a_field_added_after_generation_is_kept_and_readable():
    body = json.loads(json.dumps(FIXTURES["prod:/v2/instagram/creator"]["answer"]))
    body["data"]["account"]["threads_followers"] = 12
    api, _ = replay(body)
    account = api.instagram.creator("romeestrijd").account
    assert account.threads_followers == 12 and account["threads_followers"] == 12
    assert "threads_followers" in dir(account)
    with pytest.raises(AttributeError):
        _ = account.no_such_field


def test_a_part_read_raw_stays_the_platforms_own_json():
    body = {
        "data": {"account": {"pk": "1", "follower_count": 5}},
        "meta": {"cost": "$0.0005", "request_id": "r", "cached": False, "parts": [{"part": "account", "raw": True}]},
    }
    api, _ = replay(body)
    answer = api.instagram.creator("nike", account=True, raw=True)
    assert answer.account == {"pk": "1", "follower_count": 5} and not isinstance(answer.account, Model)


def _ad_page(*ids: str) -> Dict[str, Any]:
    """One page of Meta's Ad Library search as the network sends it, trimmed to the fields these tests read."""
    edges = [
        {
            "node": {
                "collated_results": [
                    {"ad_archive_id": i, "page_id": "15087023444", "targeted_or_reached_countries": []}
                ]
            }
        }
        for i in ids
    ]
    return {"data": {"ad_library_main": {"search_results_connection": {"edges": edges}}}}


def _ad_ids(native: Dict[str, Any]) -> List[str]:
    edges = native["data"]["ad_library_main"]["search_results_connection"]["edges"]
    return [e["node"]["collated_results"][0]["ad_archive_id"] for e in edges]


def _raw_ads(pages: List[Dict[str, Any]], cursor: Any) -> Dict[str, Any]:
    return {
        "data": {"ads": {"pages": pages, "next_cursor": cursor, "has_more": cursor is not None}},
        "meta": {"cost": "$0.0016", "request_id": "r", "cached": False, "parts": [{"part": "ads", "raw": True}]},
    }


def test_a_list_part_read_raw_is_a_page_of_the_networks_own_pages_that_reads_on():
    """Meta Ads ads read raw was typed Page[Post] and held a plain dict."""
    sent = _raw_ads([_ad_page("161966936869658", "1143404374711391"), _ad_page("3422506447952881")], "c1")
    api, seen = replay(sent, _raw_ads([_ad_page("1786898169218144")], None))
    answer = api.meta_ads.advertiser("15087023444", ads=30, raw=True)
    assert isinstance(answer, types.MetaAdsAdvertiserRawResponse)
    assert isinstance(answer.ads, Page) and not isinstance(answer.ads[0], Model)
    assert [_ad_ids(p) for p in answer.ads] == [["161966936869658", "1143404374711391"], ["3422506447952881"]]
    assert answer.ads.to_dict() == sent["data"]["ads"]
    after = answer.ads.next_page()
    assert after is not None and [_ad_ids(p) for p in after] == [["1786898169218144"]] and not after.has_more
    assert [(r.url.params.get("include"), r.url.params.get("cursor")) for r in seen] == [
        ("ads:30:raw", None),
        ("ads:30:raw", "c1"),
    ]


def test_the_items_of_a_list_read_raw_are_the_networks_own_pages():
    api, _ = replay(_raw_ads([_ad_page("161966936869658"), _ad_page("3422506447952881")], "c1"), _raw_ads([], None))
    pages = list(api.meta_ads.advertiser_items("15087023444", ads=30, raw=True))
    assert [_ad_ids(p) for p in pages] == [["161966936869658"], ["3422506447952881"]]


def test_an_answer_with_include_is_the_mixed_answer_and_without_raw_the_plain_one():
    api, _ = replay(_raw_ads([_ad_page("161966936869658")], None))
    assert isinstance(api.meta_ads.advertiser("15087023444", include="ads:raw"), types.MetaAdsAdvertiserRawResponse)
    body = {
        "data": {"ads": {"items": [], "next_cursor": None, "has_more": False}},
        "meta": {"cost": "$0", "request_id": "r"},
    }
    api, _ = replay(body)
    plain = api.meta_ads.advertiser("15087023444", include="ads:10")
    assert type(plain) is types.MetaAdsAdvertiserResponse
    assert isinstance(plain, types.MetaAdsAdvertiserMixedResponse)


def test_a_failed_part_is_none_and_named_in_errors():
    body = {
        "data": {"account": {"username": "nike"}, "ai": None},
        "meta": {"cost": "$0.0005", "request_id": "r", "cached": False, "parts": []},
        "errors": [{"part": "ai", "status": 502, "code": "upstream_error", "message": "x"}],
    }
    api, _ = replay(body)
    answer = api.instagram.creator("nike", account=True, ai=True)
    assert answer.ai is None and answer.account.username == "nike"
    assert [(e.part, e.code) for e in answer.errors] == [("ai", "upstream_error")]


def test_a_reels_stored_views_read_as_a_typed_count_and_a_post_with_none_names_the_miss():
    meta = {"cost": "$0.0005", "request_id": "r", "cached": True, "parts": [{"part": "views", "cost": "$0.0005"}]}
    miss = {"part": "views", "status": 404, "code": "not_cached", "message": "x"}
    api, seen = replay(
        {"data": {"views": {"count": 1234567}}, "meta": meta},
        {"data": {"views": None}, "meta": {**meta, "cost": "$0", "parts": []}, "errors": [miss]},
    )
    reel = "https://www.instagram.com/reel/DWl4ib2DhCY/"
    answer = api.instagram.post(reel, views=True)
    assert isinstance(answer.views, types.InstagramPostViews) and answer.views.count == 1234567
    assert seen[0].url.params["include"] == "views"
    none = api.instagram.post(reel, views=True)
    assert none.views is None and [(e.part, e.code) for e in none.errors] == [("views", "not_cached")]


def page(items: List[int], cursor: Any, more: bool) -> Dict[str, Any]:
    return {
        "data": {"posts": {"items": [{"id": str(i)} for i in items], "next_cursor": cursor, "has_more": more}},
        "meta": {"cost": "$0.0001", "request_id": f"r{items[0] if items else 0}", "cached": False, "parts": []},
    }


def test_a_page_reads_on_with_its_own_call_and_cursor():
    api, seen = replay(page([1, 2], "c2", True), page([3, 4], "c3", True), page([5], None, False))
    first = api.instagram.creator("nike", posts=2, posts_since="2025-09-01").posts
    assert [p.id for p in first.auto_paging_iter()] == ["1", "2", "3", "4", "5"]
    assert [r.url.params.get("cursor") for r in seen] == [None, "c2", "c3"]
    last = first.next_page()  # the replay answers its last page to every later call
    assert [p.id for p in last] == ["5"] and last.next_page() is None
    assert all(r.url.params["include"] == "posts:2" and r.url.params["posts_since"] == "2025-09-01" for r in seen)


def test_a_lists_next_page_leaves_out_another_parts_options_and_keeps_its_own_and_the_subject():
    def lists(**keys: Any) -> Dict[str, Any]:
        body = {k: {"items": [{"id": "1"}], "next_cursor": c, "has_more": c is not None} for k, c in keys.items()}
        return {"data": body, "meta": {"cost": "$0", "request_id": "r", "cached": False, "parts": []}}

    api, seen = replay(lists(posts="p1", followers="f1"), lists(followers=None), lists(posts=None))
    own = {"posts_since": "2025-01-01", "posts_speed": "fast"}
    answer = api.instagram.creator("nike", posts=20, followers=50, files="thumbnail", **own)
    answer.followers.next_page()
    answer.posts.next_page()
    every = {"handle": "nike", "files": "thumbnail"}
    assert dict(seen[0].url.params) == {**every, **own, "include": "posts:20,followers:50"}
    assert dict(seen[1].url.params) == {**every, "include": "followers:50", "cursor": "f1"}
    assert dict(seen[2].url.params) == {**every, **own, "include": "posts:20", "cursor": "p1"}

    api, seen = replay(lists(comments="c1"), lists(comments=None))
    api.xiaohongshu.note(note_id="n1", note=True, comments=20).comments.next_page()
    assert dict(seen[1].url.params) == {"note_id": "n1", "include": "comments:20", "cursor": "c1"}


def test_items_yield_typed_items_across_calls_in_both_forms():
    api, seen = replay(
        page([1, 2], "c2", True), page([3], None, False), page([1, 2], "c2", True), page([3], None, False)
    )
    named = [p.id for p in api.instagram.creator_items("nike", posts=2)]
    packed = [p.id for p in api.instagram.creator_items("nike", "posts:2")]
    assert named == packed == ["1", "2", "3"]
    assert [r.url.params["include"] for r in seen] == ["posts:2"] * 4
    with pytest.raises(TypeError, match="exactly one list part"):
        next(api.instagram.creator_items("nike", posts=2, followers=2))


def test_to_pandas_flattens_items_into_columns():
    pandas = pytest.importorskip("pandas")
    fixture = FIXTURES["prod:/v2/instagram/creator"]
    api, _ = replay(fixture["answer"])
    frame = api.instagram.creator("romeestrijd", posts=20).posts.to_pandas()
    assert isinstance(frame, pandas.DataFrame) and len(frame) == 2
    assert {"caption", "likes", "owner.username"} <= set(frame.columns)


def test_to_pandas_without_pandas_says_how_to_get_it(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setitem(sys.modules, "pandas", None)
    with pytest.raises(ImportError, match="pip install pandas"):
        virev.to_pandas([])


def test_a_model_pickles_and_compares_by_its_json():
    fixture = FIXTURES["prod:/v2/instagram/creator"]
    api, _ = replay(fixture["answer"])
    account = api.instagram.creator("romeestrijd").account
    again = pickle.loads(pickle.dumps(account))
    assert again == account and again.followers_count == account.followers_count
