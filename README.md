# virev

The Python client for the [api.virev.ai](https://api.virev.ai) Social Data API. It covers the `/v2` subjects of Instagram, TikTok, YouTube, Meta Ads and LinkedIn (a creator and a post on each of the first three, an advertiser and an ad on Meta Ads, and a person, a company, a post and a job on LinkedIn), plus the job routes. The `/v2/raw` reads of every other network are not in it yet.

## Install

```sh
pip install virev
```

It needs Python 3.9 or newer and depends on `httpx` only.

## Set up a client

```python
from virev import Virev

client = Virev(api_key="kb_live_...")
```

With no `api_key`, the client reads `VIREV_API_KEY`. With no `base_url`, it reads `VIREV_BASE_URL` and then uses `https://api.virev.ai`. The client sets no timeout, because a read with `ai` in `include` can take about 30 s. Pass `timeout=60` to set one in seconds.

## Read a creator and pick its parts

Each platform has its own attribute, and each subject is one method named after its path. `client.instagram.creator` calls `GET /v2/instagram/creator`.

```python
answer = client.instagram.creator("nike", include="account,posts,email")

print(answer["data"]["account"]["followers"])
print(answer["data"]["email"])
print(answer["meta"]["cost"], answer["meta"]["balance"])
```

`include` is a comma list of the parts to read, and each part answers under its own key in `data`. The bill is the sum of the parts that answered. A failed part does not raise. Its key in `data` is `None`, `answer["errors"]` names it, and it is not billed.

```python
for error in answer.get("errors", []):
    print(error["part"], error["code"], error["message"])
```

## Read a list item by item

A list part, such as `posts` or `followers`, answers `{"items", "next_cursor", "has_more"}`. It takes a count of items in `include`, such as `posts:200`, and reads its default count without one. A subject with list parts has an `_items` method that takes one list part and yields each item, calling again on that part's `next_cursor` until `has_more` is false. Stop the loop when you have enough.

```python
for post in client.instagram.creator_items("nike", "posts:200"):
    print(post["id"])
```

To read on yourself, call `client.instagram.creator("nike", include="posts", cursor=next_cursor)`.

## Read a long list as a job

A count past the most one call answers runs that list as a crawl job. Its key in `data` is `None`, and `answer["jobs"]` names the job. When every part that answered became a job, the call answers 202, and the method returns that answer as it is.

```python
answer = client.instagram.creator("nike", include="posts:5000")
for job in answer.get("jobs", []):
    status = client.jobs.get(job["id"])
    if status["data"]["status"] == "ready":
        results = client.jobs.results(job["id"])
```

The client does not wait for the job, so poll `jobs.get` at the pace you want. `client.jobs.cancel(job_id)` stops a job. A job cancelled or failed while it ran bills the distinct items results_url answered while it ran. Its results_url then returns every item the crawler stored before it stopped, and the first such read bills the items past those. When the balance cannot pay for them, that read answers 402 until you top up.

## Handle errors

A non-2xx answer raises `VirevError`, which has `status`, `code`, `message`, `request_id` and the raw `body`.

```python
from virev import VirevError

try:
    client.instagram.creator("nike")
except VirevError as error:
    if error.code == "insufficient_balance":
        print("top up at https://api.virev.ai/dashboard")
    else:
        print(error.status, error.code, error.message, error.request_id)
```

The client retries a 429, a 500, 502, 503 or 504, and a failed connection up to `max_retries` times (2 by default). It waits the `Retry-After` seconds when the answer has them, else 0.5 s, then 1 s, with some jitter. These answers are never billed, so a retry costs nothing. Pass `max_retries=0` to turn retries off.

## Call any other route

`client.request` calls any path, such as a `/v1` route, and returns the parsed JSON.

```python
profile = client.request("GET", "/v1/instagram/profile", {"q": "nike"})
found = client.request(
    "POST",
    "/v1/contacts/find/fast",
    json={"handles": [{"platform": "instagram", "handle": "everydayoc"}]},
)
```

## Types

Every answer is typed with a `TypedDict` from the OpenAPI document, so an editor completes `answer["data"]["account"]` and its fields. Import the types from `virev.types`:

```python
from virev.types import InstagramCreatorResponse, Post
```

## Regenerate the code

`src/virev/_generated.py` is generated from `openapi.json`, a trimmed copy of the API's OpenAPI document. Do not edit it by hand.

```sh
cd packages/virev-sdk-python
python3 scripts/generate.py                  # fetch VIREV_OPENAPI_URL, trim it, regenerate
python3 scripts/generate.py --from-snapshot  # regenerate from the committed openapi.json
python3 scripts/generate.py --check          # exit 1 when the code differs from the snapshot
```

`VIREV_OPENAPI_URL` defaults to `https://staging-api.virev.ai/openapi.json`.

## Run the tests

```sh
uvx --python 3.9 --with httpx pytest -q packages/virev-sdk-python
```

The tests in `tests/test_staging.py` call the real API and run only when `VIREV_API_KEY` and `VIREV_BASE_URL` are set.
