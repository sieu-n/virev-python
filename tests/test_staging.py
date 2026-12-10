from __future__ import annotations

import json
import os
from itertools import islice
from pathlib import Path

import pytest

from virev import Virev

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


def test_instagram_creator_account(api: Virev):
    answer = api.instagram.creator(example("/v2/instagram/creator")["handle"], include="account")
    assert answer["data"]["account"]
    assert answer["meta"]["cost"].startswith("$")


def test_youtube_creator_account(api: Virev):
    answer = api.youtube.creator(example("/v2/youtube/creator")["handle"], include="account")
    assert answer["data"]["account"]
    assert answer["meta"]["cost"].startswith("$")


def test_instagram_creator_posts_across_two_calls(api: Virev):
    # 12 posts a call, one Instagram read, so the 13th post comes from the second call.
    posts = list(islice(api.instagram.creator_items(example("/v2/instagram/creator")["handle"], "posts:12"), 13))
    assert len({post["id"] for post in posts}) == 13
