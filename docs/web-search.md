# Web Search API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Live Google and Bing organic results, in the DataForSEO response shape. From $0.10 per 1,000 calls. A blocked engine answers 502 and is not billed.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                       | What it reads               | Use it to                                       | Price                     |
| ------------------------------ | --------------------------- | ----------------------------------------------- | ------------------------- |
| `GET /v2/search/google`        | Google web search           | See who ranks on Google for a keyword           | $2.10 per 1,000 calls     |
| `GET /v2/search/bing`          | Bing web search             | See who ranks on Bing for a keyword             | $1.50 per 1,000 calls     |
| `POST /v2/search/google/links` | Resolve Google result links | Get the real pages behind chosen Google results | $0.070629 per 1,000 links |
| `GET /v2/search/duckduckgo`    | DuckDuckGo web search       | See who ranks on DuckDuckGo for a keyword       | $0.10 per 1,000 calls     |

```python
data = client.request("GET", "/v2/search/google", {"q": "best korean skincare creators instagram", "country": "US", "language": "en"})
```
