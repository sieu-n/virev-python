# Douyin API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Douyin profiles, posts, comments and related posts at `/v2/raw/douyin/<op>`, plus stored profiles and posts.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                              | What it reads          | Use it to                                           | Price                        |
| ------------------------------------- | ---------------------- | --------------------------------------------------- | ---------------------------- |
| `GET /v2/raw/douyin/user_profile`     | Profile                | Check a creator's reach before you reach out        | $0.10 per 1,000 calls        |
| `GET /v2/raw/douyin/aweme_post`       | Posts                  | See what a creator posted lately                    | $0.527434 per 1,000 posts    |
| `GET /v2/raw/douyin/aweme_detail`     | Video                  | Check how one video performed                       | $0.10 per 1,000 calls        |
| `GET /v2/raw/douyin/comment_list`     | Comments               | See what viewers say and where they live            | $0.018447 per 1,000 comments |
| `GET /v2/raw/douyin/aweme_related`    | Similar videos         | Find similar videos and the creators behind them    | $0.60 per 1,000 calls        |
| `GET /v2/stored/douyin/profile`       | Douyin stored profile  | Get a creator's saved profile instantly and cheaply | $0.50 per 1,000 calls        |
| `GET /v2/stored/douyin/profile/posts` | Douyin stored posts    | Review a creator's past posts without waiting       | $0.50 per 1,000 calls        |
| `GET /v2/stored/douyin/post/comments` | Douyin stored comments | Read saved comments on a video instantly            | $0.50 per 1,000 calls        |

```python
data = client.request("GET", "/v2/raw/douyin/user_profile", {"sec_uid": "https://www.douyin.com/user/MS4wLjABAAAAsO7ytzQSxOjL9tqK5sqrA7E8-VjwYj_2TbObDS_ZOb4"})
```
