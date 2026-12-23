# YouTube API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

YouTube: `/v2/youtube/creator` for one creator and `/v2/youtube/post` for one post. `include` picks what comes back, and each part bills on its own.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

Each method takes the subject first and each part of the answer as a named argument, and answers typed objects.

### Channel: `client.youtube.creator()`

`GET /v2/youtube/creator`. Get a channel's videos, stats and contact email.

One YouTube channel: pick its details, videos, Shorts, email and more.

A list part takes a count, such as `posts:200`, and `email:thorough` also reads linked accounts and guessed sites, within about 30 s.

```python
answer = client.youtube.creator("@KathleenLights", account=True, posts=20)
```

| Input                        | What it takes                                                                                                                                                        |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `handle`, the first argument | The channel to read: its @handle, such as `@KathleenLights`, its link, such as `https://www.youtube.com/@KathleenLights`, or its channel id, which starts with `UC`. |
| `url`                        | A link instead of `handle`, read the same way.                                                                                                                       |
| `channel_id`                 | A channel's UC id.                                                                                                                                                   |

With no part named, the call reads `account` and `posts`. Each part bills on its own, and a part that fails is not billed.

| Part        | Argument                                             | What it reads                                                                                                                            | Price                                  | Items a call                                     |
| ----------- | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------------------------------ |
| `account`   | `account=True`                                       | Channel details. Subscribers, views, description and links.                                                                              | $0.0013                                |                                                  |
| `posts`     | `posts=100`                                          | Videos. The latest videos, newest first, with their counts.                                                                              | $0.031565 per 1,000 distinct videos    | 20 by default, up to 1,440 a call, more as a job |
| `shorts`    | `shorts=100`                                         | Shorts. The latest Shorts, newest first.                                                                                                 | $0.029602 per 1,000 distinct Shorts    |                                                  |
| `lives`     | `lives=100`                                          | Live streams. The latest live streams, newest first.                                                                                     | $0.031634 per 1,000 distinct streams   | 20 by default, up to 858 a call, more as a job   |
| `email`     | `email=True` or `email="fast"` or `email="thorough"` | Email. The best business email we find for the account, from its bio, links and sibling accounts. An answer with no email is not billed. | $0.0200                                |                                                  |
| `playlists` | `playlists=100`                                      | Playlists. The channel's playlists.                                                                                                      | $0.026392 per 1,000 distinct playlists | 20 by default, up to 1,350 a call, more as a job |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `files`                  | A comma list of files to save for the included parts: `profile_picture`, `thumbnail`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                        |
| `region`                 | Read from an address in this country. Optional. A two-letter ISO 3166-1 code such as `US`, `GB` or `KR`, in any case. The call reads through a proxy address in that country, so it answers what a visitor there sees, such as a video shown only in some countries. Left out, the read leaves from any country. The price is the same.                                                                                                                                                                                                                                                                                                                                      |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `posts_since`            | Keep `posts` to items on or after this date: `2025-09-01` or an RFC3339 time with a zone. The read ends at the count or this date, whichever it reaches first. Each item carries only an age label, such as "3 weeks ago". The read ends at the first page whose labels reach back past this date, and this list takes no until.                                                                                                                                                                                                                                                                                                                                             |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.youtube.creator_items()` yields each item of one list part, such as `posts=500`, across as many calls as it needs.

### Video: `client.youtube.post()`

`GET /v2/youtube/post`. Check a video's comments, transcript and sponsors.

One YouTube video: pick its details, comments, transcript and sponsors.

A list part takes a count, such as `comments:200`.

```python
answer = client.youtube.post("https://www.youtube.com/watch?v=6C-xmYnZ_Rc", post=True, comments=20)
```

| Input                     | What it takes                                                                                                                                                 |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `url`, the first argument | The video to read: its link, such as `https://www.youtube.com/watch?v=6C-xmYnZ_Rc` or a Shorts or youtu.be link, or its 11-character id, the part after `v=`. |
| `video_id`                | An 11-character video id. A video link still reads here, and belongs in url.                                                                                  |

With no part named, the call reads `post` and `comments`. Each part bills on its own, and a part that fails is not billed.

| Part         | Argument          | What it reads                                                                                                  | Price                                 | Items a call                                   |
| ------------ | ----------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------- | ---------------------------------------------- |
| `post`       | `post=True`       | Video details. Date, counts, description and duration.                                                         | $0.0013                               |                                                |
| `comments`   | `comments=100`    | Comments. Its top comments.                                                                                    | $0.045686 per 1,000 distinct comments | 20 by default, up to 760 a call, more as a job |
| `transcript` | `transcript=True` | Transcript. The video's caption track as text, in English or, with no English track, the video's own language. | $0.0009                               |                                                |
| `sponsors`   | `sponsors=True`   | Sponsors. The brands the video promotes, read from its description and captions.                               | $0.0010                               |                                                |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `files`                  | A comma list of files to save for the included parts: `thumbnail`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                                           |
| `region`                 | Read from an address in this country. Optional. A two-letter ISO 3166-1 code such as `US`, `GB` or `KR`, in any case. The call reads through a proxy address in that country, so it answers what a visitor there sees, such as a video shown only in some countries. Left out, the read leaves from any country. The price is the same.                                                                                                                                                                                                                                                                                                                                      |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.youtube.post_items()` yields each item of one list part, such as `comments=500`, across as many calls as it needs.

## More endpoints

One call per YouTube read at `/v2/raw/youtube/<op>`, plus stored channels, videos and comments.

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                      | What it reads                        | Use it to                                         | Price                                                                      |
| --------------------------------------------- | ------------------------------------ | ------------------------------------------------- | -------------------------------------------------------------------------- |
| `GET /v2/raw/youtube/channel`                 | Channel                              | Check a channel's size, country and links         | $1.30 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/channel_videos`          | Channel videos                       | See a channel's latest videos and their views     | $0.031565 per 1,000 results, $0.0005/item with include_extras or paid_only |
| `GET /v2/raw/youtube/channel_shorts`          | Channel Shorts                       | Review a channel's Shorts before a Shorts deal    | $0.029602 per 1,000 results, $0.0005/item with include_extras or paid_only |
| `GET /v2/raw/youtube/channel_lives`           | Channel live streams                 | See how often a channel goes live                 | $0.031634 per 1,000 results, $0.0005/item with include_extras or paid_only |
| `GET /v2/raw/youtube/channel_playlists`       | Channel playlists                    | See how a channel groups its content              | $0.026392 per 1,000 results                                                |
| `GET /v2/raw/youtube/channel_community_posts` | Channel community posts              | Read what a channel posts to its community        | $0.06735 per 1,000 results                                                 |
| `GET /v2/raw/youtube/community_post`          | Community post                       | Read one community post a channel shared          | $0.70 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/playlist`                | Playlist videos                      | List every video in a playlist                    | $0.004615 per 1,000 results                                                |
| `GET /v2/raw/youtube/search`                  | Video search                         | Find channels and videos on any topic             | $0.008641 per 1,000 results, $0.0005/item with include_extras or paid_only |
| `GET /v2/raw/youtube/search_hashtag`          | Hashtag videos                       | Find videos and creators using a hashtag          | $0.008264 per 1,000 results                                                |
| `GET /v2/raw/youtube/search_suggestions`      | Search suggestions                   | See what people search for on a topic             | $0.10 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/video`                   | Video                                | Check one video's views, likes and paid promotion | $1.30 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/video_comments`          | Video comments                       | Read what viewers say about a video               | $0.045686 per 1,000 results                                                |
| `GET /v2/raw/youtube/video_comment_replies`   | Comment replies                      | Follow the conversation under one comment         | $0.084047 per 1,000 results                                                |
| `GET /v2/raw/youtube/video_transcript`        | Video transcript                     | Read what a creator says in a video               | $0.90 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/video_sponsors`          | Video sponsors                       | See which brands sponsor a video                  | $1.00 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/video_thumbnails`        | Video thumbnails                     | Get a video's thumbnail for your reports          | $0.60 per 1,000 calls                                                      |
| `GET /v2/raw/youtube/profile_full`            | Channel with recent videos and stats | Vet a creator's engagement and posting rhythm     | $0.0005/item                                                               |
| `GET /v2/stored/youtube/profile`              | Stored channel                       | Look up a saved channel at low cost               | $0.50 per 1,000 calls                                                      |
| `GET /v2/stored/youtube/videos`               | Stored channel videos                | Browse a channel's saved video history            | $0.50 per 1,000 calls                                                      |
| `GET /v2/stored/youtube/stats`                | Stored channel stats                 | Compare channels by average views and engagement  | $1.00 per 1,000 calls                                                      |
| `GET /v2/stored/youtube/post`                 | Stored video                         | Look up a saved video and its collaborators       | $0.50 per 1,000 calls                                                      |
| `GET /v2/stored/youtube/post/comments`        | Stored video comments                | Read a video's saved comments at low cost         | $0.50 per 1,000 calls                                                      |

```python
data = client.request("GET", "/v2/raw/youtube/channel", {"handle": "@MrBeast"})
```
