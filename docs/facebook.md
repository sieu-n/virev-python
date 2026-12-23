# Facebook API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Pages, posts, reels, comments, groups and events at `/v2/raw/facebook/<op>`, plus stored reads. Ads are under Meta Ads.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                    | What it reads        | Use it to                                      | Price                       |
| ------------------------------------------- | -------------------- | ---------------------------------------------- | --------------------------- |
| `GET /v2/raw/facebook/profile`              | Page                 | Check a Facebook Page's followers and category | $1.20 per 1,000 calls       |
| `GET /v2/raw/facebook/profile_photos`       | Page photos          | Browse the photos a Page shares                | $0.264996 per 1,000 results |
| `GET /v2/raw/facebook/profile_reels`        | Page reels           | See which reels perform on a Page              | $0.555068 per 1,000 results |
| `GET /v2/raw/facebook/profile_events`       | Page events          | List the events a Page hosts                   | $0.322238 per 1,000 results |
| `GET /v2/raw/facebook/group_posts`          | Group posts          | Read the newest posts in a group               | $1.40 per 1,000 calls       |
| `GET /v2/raw/facebook/post`                 | Post                 | Check how one Facebook post performed          | $1.20 per 1,000 calls       |
| `GET /v2/raw/facebook/post_comments`        | Post comments        | Read what people say under a post              | $0.761568 per 1,000 results |
| `GET /v2/raw/facebook/post_comment_replies` | Comment replies      | Follow the conversation under one comment      | $3.02262 per 1,000 results  |
| `GET /v2/raw/facebook/post_transcript`      | Video transcript     | Read what is said in a video                   | $1.20 per 1,000 calls       |
| `GET /v2/raw/facebook/event_details`        | Event                | Check an event's date, place and host          | $1.00 per 1,000 calls       |
| `GET /v2/raw/facebook/events_search`        | Event search         | Find events on a topic or city                 | $0.477221 per 1,000 results |
| `GET /v2/stored/facebook/profile`           | Stored page          | Look up a saved Page instantly                 | $0.50 per 1,000 calls       |
| `GET /v2/stored/facebook/profile/posts`     | Stored page posts    | Browse a Page's saved posts                    | $0.50 per 1,000 calls       |
| `GET /v2/stored/facebook/post`              | Stored post          | Look up a saved post's stats instantly         | $0.50 per 1,000 calls       |
| `GET /v2/stored/facebook/post/comments`     | Stored post comments | Read a post's saved comments without waiting   | $0.50 per 1,000 calls       |

```python
data = client.request("GET", "/v2/raw/facebook/profile", {"handle": "natgeo"})
```
