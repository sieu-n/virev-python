# Batch API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Run one call over a list of inputs as one job. Each input bills as one call, and a failed input is free. Poll the job or pass `callback_url`.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                  | What it reads                | Use it to                               | Price |
| ----------------------------------------- | ---------------------------- | --------------------------------------- | ----- |
| `GET /v2/batch`                           | List batches                 | See every batch you ran                 | Free  |
| `POST /v2/batch`                          | Start a batch                | Look up thousands of accounts in one go | Free  |
| `GET /v2/batch/{batch_id}`                | Batch status                 | Check how far a batch got               | Free  |
| `DELETE /v2/batch/{batch_id}`             | Cancel or delete a batch     | Stop a batch you no longer need         | Free  |
| `GET /v2/batch/{batch_id}/results`        | Batch results                | Download what a batch found             | Free  |
| `POST /v1/batch/trigger`                  | Submit a batch job           | Look up many accounts in one older job  |       |
| `GET /v1/batch/progress/{snapshot_id}`    | Poll a batch job             | Check how far an older batch got        |       |
| `GET /v1/batch/snapshot/{snapshot_id}`    | Download batch results       | Download what an older batch found      |       |
| `DELETE /v1/batch/snapshot/{snapshot_id}` | Cancel or delete a batch job | Stop an older batch                     |       |
| `GET /v1/batch/snapshots`                 | List batch jobs              | See every older batch you ran           |       |

```python
data = client.request("POST", "/v2/batch", json={"endpoint": "/v2/instagram/creator", "inputs": ["nike"], "options": {"include": "account"}})
```
