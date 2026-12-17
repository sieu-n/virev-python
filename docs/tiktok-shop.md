# TikTok Shop API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

TikTok Shop products, shops, creators and the videos that sell them, with daily units and GMV. The product, product videos and product creators calls read the product page from TikTok Shop when our last read of it is missing or older than 24 hours, and `cached` changes that. Every other call answers the TikTok Shop reads we saved and never reads TikTok Shop. `meta.source` is `live` for a read made for the call and `db` for saved data, and `meta.fetched_at` says when the data was read. A miss answers 404 and is not billed.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                      | What it reads                | Use it to                                   | Price                 |
| --------------------------------------------- | ---------------------------- | ------------------------------------------- | --------------------- |
| `GET /v2/stored/tiktok_shop/products`         | TikTok Shop product search   | Find best-selling products in your niche    | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/shops`            | TikTok Shop shop search      | Find shops in a market by name              | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/categories`       | TikTok Shop category tree    | Pick a product category to search in        | Free                  |
| `GET /v2/stored/tiktok_shop/product`          | TikTok Shop product          | Check a product's sales, ratings and videos | $1.00 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/product/videos`   | TikTok Shop product videos   | See which videos sell a product             | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/product/creators` | TikTok Shop product creators | Find creators who sell a product            | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/shop`             | TikTok Shop shop             | Size up a shop's sales and top products     | $1.00 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/shop/products`    | TikTok Shop shop products    | List everything a shop sells                | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/shop/creators`    | TikTok Shop shop creators    | Find creators who sell for a shop           | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/shop/videos`      | TikTok Shop shop videos      | See which videos drive a shop's sales       | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/creator`          | TikTok Shop creator          | Vet a creator's selling track record        | $0.50 per 1,000 calls |
| `GET /v2/stored/tiktok_shop/creator/videos`   | TikTok Shop creator videos   | Review the videos a creator sells with      | $0.50 per 1,000 calls |

```python
data = client.request("GET", "/v2/stored/tiktok_shop/products", {"q": "lip oil", "region": "US", "sort": "units_30d", "order": "desc", "items": "10"})
```
