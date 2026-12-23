# TikTok API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

TikTok: `/v2/tiktok/creator` for one creator and `/v2/tiktok/post` for one post. `include` picks what comes back, and each part bills on its own.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

Each method takes the subject first and each part of the answer as a named argument, and answers typed objects.

### Creator: `client.tiktok.creator()`

`GET /v2/tiktok/creator`. Vet a creator's reach, videos and email.

One TikTok account: pick its details, videos, followers, email and more.

A list part takes a count, such as `posts:200`, and `email:thorough` also reads linked accounts and guessed sites, within about 30 s.

```python
answer = client.tiktok.creator("haileybieber", account=True, posts=20)
```

| Input                        | What it takes                                                                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `handle`, the first argument | The account's username, the name in its profile link. Type `haileybieber`, `@haileybieber` or paste `https://www.tiktok.com/@haileybieber`. |
| `url`                        | A link instead of `handle`, read the same way.                                                                                              |
| `sec_uid`                    | A TikTok secUid, read from our store: 404 not_stored for an account we never read.                                                          |
| `user_id`                    | A TikTok account's numeric user id, an answer's data.id, read from our store: 404 not_stored for an account we never read.                  |

With no part named, the call reads `account` and `posts`. Each part bills on its own, and a part that fails is not billed.

| Part        | Argument                                             | What it reads                                                                                                                            | Price                                  | Items a call                                     |
| ----------- | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------------------------------ |
| `account`   | `account=True`                                       | Account details. Followers, likes, videos count, bio, links and flags.                                                                   | $0.0005                                |                                                  |
| `posts`     | `posts=100`                                          | Videos. The latest videos, newest first, with their counts.                                                                              | $0.016692 per 1,000 distinct videos    | 20 by default, up to 1,190 a call, more as a job |
| `followers` | `followers=100`                                      | Followers. The accounts that follow it.                                                                                                  | $0.02916 per 10,000 distinct followers | 50 by default, up to 4,020 a call, more as a job |
| `following` | `following=100`                                      | Following. The accounts it follows.                                                                                                      | $0.03888 per 10,000 distinct accounts  | 50 by default, up to 840 a call, more as a job   |
| `email`     | `email=True` or `email="fast"` or `email="thorough"` | Email. The best business email we find for the account, from its bio, links and sibling accounts. An answer with no email is not billed. | $0.0200                                |                                                  |
| `playlists` | `playlists=True`                                     | Playlists. The account's playlists, with each one's video count.                                                                         | $0.0001                                |                                                  |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `files`                  | A comma list of files to save for the included parts: `profile_picture`, `thumbnail`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                        |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `posts_since`            | Keep `posts` to items on or after this date: `2025-09-01` or an RFC3339 time with a zone. The read ends at the count or this date, whichever it reaches first.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `posts_until`            | Keep `posts` to items on or before this date; `2025-09-30` covers that whole day in UTC.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.tiktok.creator_items()` yields each item of one list part, such as `posts=500`, across as many calls as it needs.

### Video: `client.tiktok.post()`

`GET /v2/tiktok/post`. Check how one video performed and why.

One TikTok video: pick its details, comments, transcript and related videos.

A list part takes a count, such as `comments:200`.

```python
answer = client.tiktok.post("https://www.tiktok.com/@mrbeast/video/7707741942771191054", post=True, comments=20)
```

| Input                     | What it takes                                                                                                                                                                                                              |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `url`, the first argument | The video's full link, such as `https://www.tiktok.com/@mrbeast/video/7707741942771191054`. The link names the author the read needs, so open a `vm.tiktok.com` share link in a browser and paste the address it lands on. |
| `video_id`                | A TikTok video id; a live read finds its author in our store or on the video's page.                                                                                                                                       |

With no part named, the call reads `post` and `comments`. Each part bills on its own, and a part that fails is not billed.

| Part         | Argument          | What it reads                                                       | Price                                 | Items a call                                     |
| ------------ | ----------------- | ------------------------------------------------------------------- | ------------------------------------- | ------------------------------------------------ |
| `post`       | `post=True`       | Video details. Caption, counts, sound and author.                   | $0.0007                               |                                                  |
| `comments`   | `comments=100`    | Comments. Its comments.                                             | $0.05637 per 10,000 distinct comments | 20 by default, up to 1,248 a call, more as a job |
| `transcript` | `transcript=True` | Transcript. The video's caption track as text, when TikTok has one. | $0.0006                               |                                                  |
| `related`    | `related=True`    | Related videos. The videos TikTok shows next to this one.           | $0.0003                               |                                                  |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `files`                  | A comma list of files to save for the included parts: `thumbnail`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                                           |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.tiktok.post_items()` yields each item of one list part, such as `comments=500`, across as many calls as it needs.

## More endpoints

One call per TikTok read at `/v2/raw/tiktok/<op>`, plus stored profiles, videos and comments.

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                 | What it reads                 | Use it to                                       | Price                        |
| ---------------------------------------- | ----------------------------- | ----------------------------------------------- | ---------------------------- |
| `GET /v2/raw/tiktok/user_detail`         | Profile                       | Check a creator's live followers, likes and bio | $0.50 per 1,000 calls        |
| `GET /v2/raw/tiktok/item_detail`         | Video                         | Track one video's views, likes and sound        | $0.70 per 1,000 calls        |
| `GET /v2/raw/tiktok/item_transcript`     | Video transcript              | Read what a creator says in a video             | $0.60 per 1,000 calls        |
| `GET /v2/raw/tiktok/item_list`           | Videos                        | Review a creator's latest videos and views      | $0.016692 per 1,000 videos   |
| `GET /v2/raw/tiktok/challenge_item_list` | Hashtag videos                | Find creators posting under a hashtag           | $0.03381 per 1,000 videos    |
| `GET /v2/raw/tiktok/challenge_detail`    | Hashtag views and video count | Size up a hashtag before a campaign             | $0.10 per 1,000 calls        |
| `GET /v2/raw/tiktok/music_item_list`     | Videos using a sound          | Find creators using a trending sound            | $0.017582 per 1,000 videos   |
| `GET /v2/raw/tiktok/search_item_full`    | Video search                  | Find videos on any topic or product             | $0.018228 per 1,000 videos   |
| `GET /v2/raw/tiktok/search_user_full`    | Account search                | Find creators and brand accounts by keyword     | $0.006509 per 1,000 accounts |
| `GET /v2/raw/tiktok/comment_list`        | Comments                      | Read what viewers say under a video             | $0.005637 per 1,000 comments |
| `GET /v2/raw/tiktok/related_item_list`   | Similar videos                | Find videos like one that went viral            | $0.30 per 1,000 calls        |
| `GET /v2/raw/tiktok/followers`           | Followers                     | Check who follows a creator                     | $0.002916 per 1,000 accounts |
| `GET /v2/raw/tiktok/following`           | Following                     | See which brands a creator follows              | $0.003888 per 1,000 accounts |
| `GET /v2/raw/tiktok/user_playlist`       | Playlists                     | See which series a creator runs                 | $0.10 per 1,000 calls        |
| `GET /v2/stored/tiktok/profile`          | Stored profile                | Look up a saved creator profile instantly       | $0.50 per 1,000 calls        |
| `GET /v2/stored/tiktok/videos`           | Stored videos                 | Browse a creator's saved video history          | $0.50 per 1,000 calls        |
| `GET /v2/stored/tiktok/stats`            | Engagement analytics          | Compare creators by views and engagement rate   | $1.00 per 1,000 calls        |
| `GET /v2/stored/tiktok/mentioned-in`     | Videos mentioning an account  | Find creators who mention a brand               | $0.50 per 1,000 calls        |
| `GET /v2/stored/tiktok/post`             | Stored video                  | Look up a saved video's stats instantly         | $0.50 per 1,000 calls        |
| `GET /v2/stored/tiktok/post/comments`    | Stored video comments         | Read a video's saved comments without waiting   | $0.50 per 1,000 calls        |

```python
data = client.request("GET", "/v2/raw/tiktok/user_detail", {"handle": "nike"})
```
