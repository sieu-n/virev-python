# Track API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Run a batch on a schedule and keep every run, so a follower count becomes a series.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                           | What it reads      | Use it to                               | Price |
| ---------------------------------- | ------------------ | --------------------------------------- | ----- |
| `GET /v2/track`                    | List tracks        | See every account watch you run         | Free  |
| `POST /v2/track`                   | Start a track      | Watch accounts on a schedule            | Free  |
| `GET /v2/track/{track_id}`         | Track and its runs | Check one watch's settings and last run | Free  |
| `DELETE /v2/track/{track_id}`      | Delete a track     | Stop watching and drop its history      | Free  |
| `GET /v2/track/{track_id}/history` | Track history      | See how an account changed over time    | Free  |
| `POST /v2/track/{track_id}/pause`  | Pause a track      | Pause a watch for a while               | Free  |
| `POST /v2/track/{track_id}/resume` | Resume a track     | Start a paused watch again              | Free  |

```python
data = client.request("POST", "/v2/track", json={"endpoint": "/v2/instagram/creator", "inputs": ["nike"], "options": {"include": "account"}, "interval": "1d"})
```
