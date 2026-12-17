from __future__ import annotations

import json
import os
from itertools import islice
from pathlib import Path

import pytest

from virev import BadRequestError, Model, Page, Virev

pytestmark = pytest.mark.skipif(
    not (os.environ.get("VIREV_API_KEY") and os.environ.get("VIREV_BASE_URL")),
    reason="set VIREV_API_KEY and VIREV_BASE_URL to call the API",
)

DOC = json.loads((Path(__file__).resolve().parent.parent / "openapi.json").read_text())


def example(path: str) -> dict:
    return DOC["paths"][path]["get"]["x-example-query"]


@pytest.fixture(scope="module")
def api():
    with Virev(timeout=120) as client:
        yield client


def test_instagram_creator_account_and_posts_as_objects(api: Virev):
    answer = api.instagram.creator(example("/v2/instagram/creator")["handle"], account=True, posts=3)
    assert isinstance(answer.account, Model) and answer.account.username
    assert isinstance(answer.posts, Page) and len(answer.posts) == 3 and answer.posts[0].id
    assert answer.cost.startswith("$") and answer.request_id.startswith("req_")


def test_youtube_creator_account(api: Virev):
    answer = api.youtube.creator(example("/v2/youtube/creator")["handle"], include="account")
    assert answer["data"]["account"] and answer.account is not None
    assert answer.cost.startswith("$")


def test_instagram_creator_posts_across_two_calls(api: Virev):
    # 12 posts a call, one Instagram read, so the 13th post comes from the second call.
    posts = list(islice(api.instagram.creator_items(example("/v2/instagram/creator")["handle"], posts=12), 13))
    assert len({post.id for post in posts}) == 13


def test_a_bad_post_link_raises_its_typed_error(api: Virev):
    with pytest.raises(BadRequestError) as caught:
        api.instagram.post("https://www.instagram.com/p/AAAAAAAAAAA0/", post=True)
    assert caught.value.status == 400 and caught.value.code == "invalid_request"
