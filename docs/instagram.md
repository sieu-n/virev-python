# Instagram API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Instagram: `/v2/instagram/creator` for one creator and `/v2/instagram/post` for one post. `include` picks what comes back, and each part bills on its own.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

Each method takes the subject first and each part of the answer as a named argument, and answers typed objects.

### Creator: `client.instagram.creator()`

`GET /v2/instagram/creator`. Vet a creator's stats, posts and email.

One Instagram account: pick its details, posts, followers, email, AI profile and more.

A list part takes a count, such as `posts:200`, and `email:thorough` also reads linked accounts and guessed sites, within about 30 s. `account` answers `posts` null, and `account:post_count` reads the post count too, at its own price. `ai:columns` adds `columns` to the AI profile, one value per creator column such as account kind, is_creator, country, professions and content formats, at the same price.

```python
answer = client.instagram.creator("romeestrijd", account=True, posts=20)
```

| Input                        | What it takes                                                                                                                |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `handle`, the first argument | The account's username, the name in its profile link. Type `natgeo`, `@natgeo` or paste `https://www.instagram.com/natgeo/`. |
| `url`                        | A link instead of `handle`, read the same way.                                                                               |
| `user_id`                    | The account's numeric id                                                                                                     |

With no part named, the call reads `account` and `posts`. Each part bills on its own, and a part that fails is not billed.

| Part         | Argument                                             | What it reads                                                                                                                            | Price                              | Items a call                                     |
| ------------ | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- | ------------------------------------------------ |
| `account`    | `account=True` or `account="post_count"`             | Account details. Name, bio, followers, following, links, category and flags.                                                             | $0.0005                            |                                                  |
| `posts`      | `posts=100`                                          | Posts. The latest posts and reels, newest first, with their counts.                                                                      | $0.166666 per 1,000 distinct posts | 20 by default, up to 297 a call, more as a job   |
| `followers`  | `followers=100`                                      | Followers. The accounts that follow it. Instagram lists about 50 followers of a large account and all of a smaller one.                  | $0.50 per 1,000 distinct followers | 50 by default, up to 483 a call, more as a job   |
| `following`  | `following=100`                                      | Following. The accounts it follows.                                                                                                      | $0.25 per 1,000 distinct accounts  | 50 by default, up to 1,081 a call, more as a job |
| `email`      | `email=True` or `email="fast"` or `email="thorough"` | Email. The best business email we find for the account, from its bio, links and sibling accounts. An answer with no email is not billed. | $0.0200                            |                                                  |
| `ai`         | `ai=True`                                            | AI profile. Niche, audience, brand fit and a summary, read from cache or made fresh.                                                     | $0.0500                            |                                                  |
| `similar`    | `similar=True`                                       | Similar accounts. The accounts Instagram suggests next to this one.                                                                      | $0.0001                            |                                                  |
| `tagged`     | `tagged=100`                                         | Tagged posts. The posts other accounts tagged it in.                                                                                     | $0.071428 per 1,000 distinct posts | 20 by default, up to 693 a call, more as a job   |
| `highlights` | `highlights=True`                                    | Story highlights. The account's story highlights.                                                                                        | $0.0001                            |                                                  |
| `about`      | `about=True`                                         | About this account. Join date, country and former usernames.                                                                             | $0.0100                            |                                                  |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`.                |
| `files`                  | A comma list of files to save for the included parts: `profile_picture`, `thumbnail`, `image`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                              |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `posts_since`            | Keep `posts` to items on or after this date: `2025-09-01` or an RFC3339 time with a zone. The read ends at the count or this date, whichever it reaches first.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `posts_until`            | Keep `posts` to items on or before this date; `2025-09-30` covers that whole day in UTC.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `posts_speed`            | How `posts` reads. `fast` reads page 1 logged out, in about 2 s. On that page `likes` and `comments` count Instagram alone, without Facebook crosspost counts, and these fields answer null: `facebook_likes`, `facebook_comments`, `shares`, `reposts`, `location`, `audio`, `alt_text`, `caption_edited`, `ai_label`, `video_duration`, `largest_video` and `paid_partners`. `views` and `is_pinned` stay. On pages after the first, `comments` is null and `posted_at` comes from the post’s media id. An account Instagram hides from logged-out visitors fails with 403. Left out, every field is read, and page 1 can wait longer when many calls run at once. The price is the same. |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |

`client.instagram.creator_items()` yields each item of one list part, such as `posts=500`, across as many calls as it needs.

### Post: `client.instagram.post()`

`GET /v2/instagram/post`. Check how one post performed and who engaged.

One post or reel: pick its details, comments, likers and stored views. In its details `views` is null, because the post's page shows no view count. The `views` part answers a reel's view count as we stored it and the time we read it. The first page of the creator's posts and reels (`/v2/raw/instagram/user_feed`) and the stored post (`/v2/stored/instagram/post`) also hold it. `is_pinned` is null, because the post's page does not say whether the post is pinned to the profile. `is_paid_partnership` is null, because the post's page carries no paid partnership label.

A list part takes a count, such as `comments:200`.

```python
answer = client.instagram.post("https://www.instagram.com/reel/DWl4ib2DhCY/", post=True, comments=20)
```

| Input                     | What it takes                                                                                                                                                       |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `url`, the first argument | The post or reel to read. Paste its link, such as `https://www.instagram.com/reel/DWl4ib2DhCY/`, or type its shortcode `DWl4ib2DhCY`, the code after /p/ or /reel/. |
| `shortcode`               | Post shortcode, the X in instagram.com/p/X/                                                                                                                         |
| `media_id`                | The post's numeric media id                                                                                                                                         |

With no part named, the call reads `post` and `comments`. Each part bills on its own, and a part that fails is not billed.

| Part       | Argument       | What it reads                                                                                                                                                                                                        | Price                                 | Items a call                                     |
| ---------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- | ------------------------------------------------ |
| `post`     | `post=True`    | Post details. Caption, counts, media and author.                                                                                                                                                                     | $0.0009                               |                                                  |
| `comments` | `comments=100` | Comments. Its comments.                                                                                                                                                                                              | $0.03718 per 10,000 distinct comments | 20 by default, up to 1,577 a call, more as a job |
| `likers`   | `likers=True`  | Likers. The accounts that liked the post.                                                                                                                                                                            | $0.0100                               |                                                  |
| `views`    | `views=True`   | Stored views. A reel's view count as we last stored it, under `count`, with the time we read it as the part's `fetched_at` in `meta.parts`. A post we hold no view count for answers `not_cached` and is not billed. | $0.0005                               |                                                  |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `files`                  | A comma list of files to save for the included parts: `thumbnail`, `image`, `video`. Each item links its saved files under `files`. Each saved file’s link stops working at the Unix time in its `e` parameter, so download the files you keep. Leave this parameter out to use the platform links instead.                                                                                                                                                                                                                                                                                                                                                                  |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `comments_since`         | Keep `comments` to items on or after this date: `2025-09-01` or an RFC3339 time with a zone. The read ends at the count or this date, whichever it reaches first.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `comments_until`         | Keep `comments` to items on or before this date; `2025-09-30` covers that whole day in UTC.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.instagram.post_items()` yields each item of one list part, such as `comments=500`, across as many calls as it needs.

## More endpoints

One call per Instagram read at `/v2/raw/instagram/<op>`. `usertags_feed`, `followers`, `following`, `story`, `likers`, `about` and `highlight` need a signed-in account and have their own prices.

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                     | What it reads           | Use it to                                          | Price                        |
| -------------------------------------------- | ----------------------- | -------------------------------------------------- | ---------------------------- |
| `GET /v2/raw/instagram/web_profile_info`     | Profile                 | Check a creator's live followers, bio and links    | $0.50 per 1,000 calls        |
| `GET /v2/raw/instagram/user_feed`            | Posts and reels         | Review a creator's recent posts and engagement     | $0.166666 per 1,000 posts    |
| `GET /v2/raw/instagram/highlights_tray`      | Story highlights        | See which topics a creator pins as highlights      | $0.10 per 1,000 calls        |
| `GET /v2/raw/instagram/post_comments`        | Post comments           | Read what people say under a post                  | $0.003718 per 1,000 comments |
| `GET /v2/raw/instagram/related_accounts`     | Related accounts        | Find creators similar to one you like              | $0.10 per 1,000 calls        |
| `GET /v2/raw/instagram/post`                 | Post                    | Track a post's likes, views and comments now       | $0.90 per 1,000 calls        |
| `GET /v2/raw/instagram/highlight`            | Stories in a highlight  | Watch the stories kept in one highlight            | $10.00 per 1,000 calls       |
| `GET /v2/raw/instagram/embed`                | Profile from embed page | Check a profile's follower and post counts         | $0.50 per 1,000 calls        |
| `GET /v2/raw/instagram/location_info`        | Location details        | Find a venue's address, phone and post volume      | $1.50 per 1,000 calls        |
| `GET /v2/raw/instagram/location_nearby`      | Nearby locations        | Find places near a venue to target locally         | $0.10 per 1,000 calls        |
| `GET /v2/raw/instagram/popular_search`       | Keyword search          | Explore a keyword's top posts and related terms    | $0.30 per 1,000 calls        |
| `GET /v2/raw/instagram/popular_search_media` | Keyword search posts    | Find top posts for a keyword or niche              | $0.011619 per 1,000 posts    |
| `GET /v2/raw/instagram/loggedout_profile`    | Public profile          | See a profile the way a stranger does              | $0.50 per 1,000 calls        |
| `GET /v2/raw/instagram/loggedout_timeline`   | Public posts            | Browse a creator's latest posts without logging in | $0.008145 per 1,000 posts    |
| `GET /v2/raw/instagram/usertags_feed`        | Tagged posts            | See which brands and creators tag an account       | $0.071428 per 1,000 results  |
| `GET /v2/raw/instagram/followers`            | Followers               | Check who really follows a creator                 | $0.5000 per 1,000 results    |
| `GET /v2/raw/instagram/following`            | Following               | See which brands a creator follows                 | $0.2500 per 1,000 results    |
| `GET /v2/raw/instagram/story`                | Current stories         | Catch a creator's stories before they expire       | $10.00 per 1,000 calls       |
| `GET /v2/raw/instagram/likers`               | Post likers             | Find who liked a post to build leads               | $10.00 per 1,000 calls       |
| `GET /v2/raw/instagram/about`                | About this account      | Check an account's join date and past names        | $10.00 per 1,000 calls       |
| `GET /v2/stored/instagram/profile`           | Stored profile          | Look up a saved creator profile instantly          | $0.50 per 1,000 calls        |
| `GET /v2/stored/instagram/profile/media`     | Stored profile media    | Download a creator's saved photos and videos       | $0.0005 per 12 posts         |
| `GET /v2/stored/instagram/post`              | Stored post             | Look up a saved post's past stats instantly        | $0.50 per 1,000 calls        |
| `GET /v2/stored/instagram/post/comments`     | Stored post comments    | Read a post's saved comments without waiting       | $0.50 per 1,000 calls        |
| `GET /v2/stored/instagram/post/media`        | Stored post media       | Download all saved media of one post               | $0.50 per 1,000 calls        |

```python
data = client.request("GET", "/v2/raw/instagram/web_profile_info", {"handle": "natgeo"})
```
