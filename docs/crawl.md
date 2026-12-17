# Crawl API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Scrape any URL with `POST /v2/raw/crawl/web-scraping-api`. From $0.10 per 1,000 calls.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                              | What it reads         | Use it to                                      | Price                 |
| ------------------------------------- | --------------------- | ---------------------------------------------- | --------------------- |
| `POST /v2/raw/crawl/web-scraping-api` | Scrape any public URL | Pull prices, contacts or text from any website | $0.50 per 1,000 calls |

```python
data = client.request("POST", "/v2/raw/crawl/web-scraping-api", json={"url": "https://www.apple.com/", "extract": {"title": "title"}})
```
