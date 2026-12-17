# Datasets API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Buy a list of creators or posts as CSV, JSON or NDJSON. A free quote includes a row count, 5 sample rows and a price. The price covers a fresh read of each row plus a dataset fee: $2.50 per 1,000 rows under 500,000 rows, $2.00 from 500,000, $1.50 from 1,400,000, $1.00 from 5,000,000 and $0.50 from 20,000,000. We charge the full quote up front. When each network finishes or stops, we refund failed or unread rows, including their share of the fee. We also refund missing add-ons. Files expire 14 days after purchase, at `expires_at`.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                        | What it reads           | Use it to                           | Price |
| ----------------------------------------------- | ----------------------- | ----------------------------------- | ----- |
| `POST /v2/datasets/quote`                       | Quote a dataset         | Price a creator list before you buy | Free  |
| `GET /v2/datasets`                              | List your datasets      | See every list you bought           | Free  |
| `POST /v2/datasets`                             | Buy a dataset           | Buy a creator or post list          | Free  |
| `GET /v2/datasets/{dataset_id}`                 | Get a dataset           | Check a list's progress and files   | Free  |
| `POST /v2/datasets/{dataset_id}/stop`           | Stop a dataset          | Stop a list that is still filling   | Free  |
| `GET /v2/datasets/{dataset_id}/files/{network}` | Download a dataset file | Download a bought list as a file    | Free  |

```python
data = client.request("POST", "/v2/datasets/quote", json={"platform": "instagram", "countries": ["Korea"], "niches": ["beauty"], "followers_min": 500000})
```
