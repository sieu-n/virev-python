# Meta Ads API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Meta Ads: `/v2/meta_ads/advertiser` for one advertiser and `/v2/meta_ads/ad` for one ad. `include` picks what comes back, and each part bills on its own.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

Each method takes the subject first and each part of the answer as a named argument, and answers typed objects.

### Advertiser: `client.meta_ads.advertiser()`

`GET /v2/meta_ads/advertiser`. See every ad a brand runs on Meta.

One advertiser in the Meta Ad Library: pick its details and its ads.

A name finds its Page first and a numeric Page id skips that lookup, which bills only when `include` names `advertiser`.

```python
answer = client.meta_ads.advertiser("Huda Beauty", advertiser=True, ads=20)
```

| Input                      | What it takes                                                                                                                                                 |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`, the first argument | The advertiser's brand name, such as `Nike`, its Facebook Page id `15087023444`, or its Ad Library link. A name reads the Page the Ad Library suggests first. |
| `url`                      | A link instead of `name`, read the same way.                                                                                                                  |
| `handle`                   | The advertiser's Page vanity name, as in facebook.com/nike; one read of the Page on facebook.com finds its Page id.                                           |
| `page_id`                  | The advertiser's numeric Facebook Page id, as search_companies answers it in page_id.                                                                         |

With no part named, the call reads `advertiser` and `ads`. Each part bills on its own, and a part that fails is not billed.

| Part         | Argument          | What it reads                                                                                     | Price                            | Items a call                                   |
| ------------ | ----------------- | ------------------------------------------------------------------------------------------------- | -------------------------------- | ---------------------------------------------- |
| `advertiser` | `advertiser=True` | Advertiser details. The Page the Ad Library matches best: name, category, Page likes and Page id. | $0.0009                          |                                                |
| `ads`        | `ads=100`         | Their ads. The advertiser's ads, in the Ad Library's order.                                       | $0.156062 per 1,000 distinct ads | 20 by default, up to 380 a call, more as a job |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.meta_ads.advertiser_items()` yields each item of one list part, such as `ads=500`, across as many calls as it needs.

### Ad: `client.meta_ads.ad()`

`GET /v2/meta_ads/ad`. Study one ad's copy, creative and countries.

One ad: copy, creatives, run dates, call to action, platforms and, for a political ad, its spend.

```python
answer = client.meta_ads.ad("https://www.facebook.com/ads/library/?id=1016451784037642", ad=True)
```

| Input                    | What it takes                                                                                                                                                                         |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`, the first argument | The ad's Ad Library link, such as `https://www.facebook.com/ads/library/?id=1016451784037642`, or the number at its end. Every ad in a Meta Ads answer carries it as `ad_archive_id`. |
| `url`                    | A link instead of `id`, read the same way.                                                                                                                                            |
| `ad_archive_id`          | The ad's numeric Ad Library id.                                                                                                                                                       |

With no part named, the call reads `ad`. Each part bills on its own, and a part that fails is not billed.

| Part | Argument  | What it reads                                                                                                        | Price   | Items a call |
| ---- | --------- | -------------------------------------------------------------------------------------------------------------------- | ------- | ------------ |
| `ad` | `ad=True` | Ad details. Copy, creatives, run dates, call to action, platforms and, for a political ad, its spend and disclaimer. | $0.0022 |              |

| Argument | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached` | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |

## More endpoints

Meta Ad Library reads at `/v2/raw/meta_ads/<op>`, plus stored ad search, advertisers and their ads.

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                      | What it reads          | Use it to                                   | Price                   |
| --------------------------------------------- | ---------------------- | ------------------------------------------- | ----------------------- |
| `GET /v2/raw/meta_ads/company_ads`            | Advertiser ads         | Pull a competitor's full ad history         | $0.156062 per 1,000 ads |
| `GET /v2/raw/meta_ads/search_ads`             | Search ads             | Find ads that use a keyword or offer        | $0.317159 per 1,000 ads |
| `GET /v2/raw/meta_ads/search_companies`       | Advertiser suggestions | Find a brand's Facebook Page to track       | $0.90 per 1,000 calls   |
| `GET /v2/raw/meta_ads/ad`                     | Ad                     | Check one live ad's copy and run dates      | $2.20 per 1,000 calls   |
| `POST /v2/stored/meta_ads/search`             | Search stored ads      | Search saved ads by keyword and filters     | $1.00 per 1,000 calls   |
| `GET /v2/stored/meta_ads/advertiser`          | Advertiser profile     | Look up a saved advertiser's Page instantly | $0.20 per 1,000 calls   |
| `GET /v2/stored/meta_ads/advertiser/ads`      | Stored advertiser ads  | Review a brand's saved ads, newest first    | $0.50 per 1,000 calls   |
| `GET /v2/stored/meta_ads/insights`            | Advertiser insights    | See how long a brand's ads run              | $1.00 per 1,000 calls   |
| `GET /v2/stored/meta_ads/advertisers`         | Search advertisers     | Find saved advertisers by name              | $1.00 per 1,000 calls   |
| `POST /v2/stored/meta_ads/advertisers/lookup` | Look up advertisers    | Check many saved advertisers at once        | $0.0002/item            |

```python
data = client.request("GET", "/v2/raw/meta_ads/company_ads", {"url": "https://www.facebook.com/ads/library/?view_all_page_id=15087023444", "country": "US", "status": "ACTIVE", "max_pages": "1"})
```
