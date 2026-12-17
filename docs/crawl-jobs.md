# Crawl jobs API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

Check a job and download its results. Checking and repeat downloads are free.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

A list part past what one call answers runs as a crawl job. These three methods read and stop it.

| Method                        | Endpoint                        | What it does                        |
| ----------------------------- | ------------------------------- | ----------------------------------- |
| `client.jobs.get(job_id)`     | `GET /v1/jobs/{job_id}`         | Reads the job status.               |
| `client.jobs.results(job_id)` | `GET /v1/jobs/{job_id}/results` | Reads the job results page by page. |
| `client.jobs.cancel(job_id)`  | `POST /v1/jobs/{job_id}/cancel` | Stops the job.                      |
