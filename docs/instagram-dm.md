# Instagram DM API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Send DMs to creators and read their replies. A sent DM costs $0.05 and cannot be undone. We send from an Instagram account we run for you, so you never log in.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Endpoints

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                               | What it reads      | Use it to                                 | Price                  |
| ------------------------------------------------------ | ------------------ | ----------------------------------------- | ---------------------- |
| `POST /v2/instagram/dm/outreach`                       | Send outreach      | Pitch a creator by Instagram message      | $50.00 per 1,000 calls |
| `GET /v2/instagram/dm/conversations/{conversation_id}` | Check conversation | Read a creator's replies to your outreach | $0.50 per 1,000 calls  |

```python
data = client.request("POST", "/v2/instagram/dm/outreach", json={"to": "rhino.29941499", "text": "Hi! We're Glow Lab, a clean skincare brand. We love your morning routine videos and would like to send you our new Vitamin C serum, with no strings attached. Can we ship it to you?", "client_token": "<client_token>"})
```
