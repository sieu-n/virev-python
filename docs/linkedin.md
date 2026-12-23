# LinkedIn API for Python

[All docs](README.md) · [API reference](https://api.virev.ai/docs) · [README](../README.md)

LinkedIn: `/v2/linkedin/person` for one person and `/v2/linkedin/company` for one company and `/v2/linkedin/post` for one post and `/v2/linkedin/job` for one job. `include` picks what comes back, and each part bills on its own.

Install it with `pip install virev` and set `VIREV_API_KEY` to your key from https://api.virev.ai/dashboard/keys.

```python
from virev import Virev

client = Virev()  # reads VIREV_API_KEY
```

## Typed methods

Each method takes the subject first and each part of the answer as a named argument, and answers typed objects.

### Person: `client.linkedin.person()`

`GET /v2/linkedin/person`. Research a decision maker before you pitch.

One LinkedIn member's public profile.

```python
answer = client.linkedin.person("williamhgates", profile=True)
```

| Input                        | What it takes                                                                                                                      |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `handle`, the first argument | The person's LinkedIn name from their profile link, such as `williamhgates` from linkedin.com/in/williamhgates, or the whole link. |
| `url`                        | A link instead of `handle`, read the same way.                                                                                     |

With no part named, the call reads `profile`. Each part bills on its own, and a part that fails is not billed.

| Part      | Argument       | What it reads                                                                         | Price   | Items a call |
| --------- | -------------- | ------------------------------------------------------------------------------------- | ------- | ------------ |
| `profile` | `profile=True` | Profile. Name, headline, location, about, followers, connections and current company. | $0.0005 |              |

| Argument | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached` | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |

### Company: `client.linkedin.company()`

`GET /v2/linkedin/company`. Research a company's posts, hiring and ads.

One LinkedIn company: pick its details, posts, jobs, ads and people.

A list part takes a count, such as `jobs:200`.

```python
answer = client.linkedin.company("microsoft", account=True, posts=True)
```

| Input                        | What it takes                                                                                                               |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `handle`, the first argument | The company's LinkedIn name from its page link, such as `microsoft` from linkedin.com/company/microsoft, or the whole link. |
| `url`                        | A link instead of `handle`, read the same way.                                                                              |

With no part named, the call reads `account` and `posts`. Each part bills on its own, and a part that fails is not billed.

| Part        | Argument         | What it reads                                                                                                                                                                                                                                                  | Price                               | Items a call                                   |
| ----------- | ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- | ---------------------------------------------- |
| `account`   | `account=True`   | Company details. Name, about, industry, headquarters, website, followers, size, type and specialties.                                                                                                                                                          | $0.0003                             |                                                |
| `posts`     | `posts=True`     | Posts and stats. Every post the public page shows, newest first, with posting cadence, engagement and format figures.                                                                                                                                          | $0.0003                             |                                                |
| `jobs`      | `jobs=100`       | Open jobs. The jobs the company has open, newest search first.                                                                                                                                                                                                 | $0.016359 per 1,000 distinct jobs   | 20 by default, up to 390 a call, more as a job |
| `job_count` | `job_count=True` | Open job count. How many jobs the company has open worldwide; `count_at_least` is true when LinkedIn shows only a floor, such as 1,000+.                                                                                                                       | $0.0003                             |                                                |
| `ads`       | `ads=100`        | Ads. The company's ads in the LinkedIn Ad Library.                                                                                                                                                                                                             | $0.103573 per 1,000 distinct ads    | 20 by default, up to 216 a call, more as a job |
| `people`    | `people=100`     | People. People who work at the company, with no LinkedIn login. The first page is the people the company page names, and later pages come from web search, so `match` says how sure each row is and `total` is LinkedIn's stated count, not the rows returned. | $0.448748 per 1,000 distinct people | 30 by default, up to 90 a call, more as a job  |

| Argument                 | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached`                 | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |
| `cursor`                 | The `next_cursor` of an earlier answer, with `include` naming that one list.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `callback_url`           | An HTTPS URL that gets one POST when a crawl job this call started ends, with the job and its cost. It applies to each list whose rest runs as a job; a call that starts none ignores it. Send the POST’s Authorization in the `Callback-Authorization` header.                                                                                                                                                                                                                                                                                                                                                                                                              |
| `callback_authorization` | The `Authorization` header of the POST to `callback_url`, such as `Bearer <your secret>`. The client sends it in the `Callback-Authorization` header, never in the URL.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

`client.linkedin.company_items()` yields each item of one list part, such as `jobs=500`, across as many calls as it needs.

### Post: `client.linkedin.post()`

`GET /v2/linkedin/post`. See who reacted to one post.

One LinkedIn post with its author, counts and first comments.

```python
answer = client.linkedin.post("https://www.linkedin.com/posts/openai_openai-bio-bug-bounty-activity-7481413628601229312-Lbc7", post=True)
```

| Input                     | What it takes                                                                                                                                                                                                           |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `url`, the first argument | The post's link from its Copy link to post menu or the address bar, such as https://www.linkedin.com/posts/openai_openai-bio-bug-bounty-activity-7481413628601229312-Lbc7. The long number in the link works alone too. |
| `id`                      | The post's activity ID.                                                                                                                                                                                                 |

With no part named, the call reads `post`. Each part bills on its own, and a part that fails is not billed.

| Part     | Argument      | What it reads                                                                      | Price   | Items a call |
| -------- | ------------- | ---------------------------------------------------------------------------------- | ------- | ------------ |
| `post`   | `post=True`   | Post details. Text, date, author, reactions, comment count and the first comments. | $0.0006 |              |
| `author` | `author=True` | Author profile. The company or member profile that published the post.             | $0.0003 |              |

| Argument | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached` | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |

### Job: `client.linkedin.job()`

`GET /v2/linkedin/job`. Read one opening to spot buying signals.

One LinkedIn job posting.

```python
answer = client.linkedin.job("4426792692", job=True)
```

| Input                    | What it takes                                                                                                   |
| ------------------------ | --------------------------------------------------------------------------------------------------------------- |
| `id`, the first argument | The job's link, such as https://www.linkedin.com/jobs/view/4426792692/, or the number at its end, `4426792692`. |
| `url`                    | A link instead of `id`, read the same way.                                                                      |

With no part named, the call reads `job`. Each part bills on its own, and a part that fails is not billed.

| Part  | Argument   | What it reads                                                                                               | Price   | Items a call |
| ----- | ---------- | ----------------------------------------------------------------------------------------------------------- | ------- | ------------ |
| `job` | `job=True` | Job details. Title, description, criteria, applicants and company. A closed job answers with `closed` true. | $0.0003 |              |

| Argument | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cached` | How old a saved read may be. `live` always reads live, `auto` (default) answers a read saved in the last 24 hours and reads live past that, `cache_only` answers saved reads only. Under `auto`, when the account part’s live read cannot finish, it answers the newest record we stored of any age, with that record’s `fetched_at`, the failure in `live_error` and our last store time in `stored_at`. It applies to every part, the AI profile too. A raw part answers the saved copy of what the network sent, under the same rule, and the email part keeps a find for 21 days under `auto`. `<part>@<cached>` in `include` sets one part apart, such as `posts@live`. |

## More endpoints

Company pages, members, posts, jobs and the LinkedIn Ad Library at `/v2/raw/linkedin/<op>`, plus stored reads.

`client.request` calls each of these with the same key, retries and errors, and returns the JSON answer.

| Endpoint                                 | What it reads                | Use it to                                       | Price                       |
| ---------------------------------------- | ---------------------------- | ----------------------------------------------- | --------------------------- |
| `GET /v2/raw/linkedin/profile`           | Member profile               | Check a person's role, company and reach        | $0.50 per 1,000 calls       |
| `GET /v2/raw/linkedin/company`           | Company                      | Check a company's size, industry and site       | $0.30 per 1,000 calls       |
| `GET /v2/raw/linkedin/company_full`      | Company with posts and stats | Gauge a company's posting rhythm and engagement | $0.30 per 1,000 calls       |
| `GET /v2/raw/linkedin/company_job_count` | Open job count               | Spot companies that are hiring fast             | $0.30 per 1,000 calls       |
| `GET /v2/raw/linkedin/company_jobs`      | Company jobs                 | List a company's open roles                     | $0.016359 per 1,000 results |
| `GET /v2/raw/linkedin/company_people`    | Company people               | List the people who work at a company           | $0.448748 per 1,000 results |
| `GET /v2/raw/linkedin/search_jobs`       | Job search                   | Find companies hiring for a role                | $0.015588 per 1,000 results |
| `GET /v2/raw/linkedin/job`               | Job                          | Read a job's details and applicant count        | $0.30 per 1,000 calls       |
| `GET /v2/raw/linkedin/post`              | Post                         | Read a post's reactions and first comments      | $0.60 per 1,000 calls       |
| `GET /v2/raw/linkedin/ad`                | Ad                           | Study one LinkedIn ad's copy and targeting      | $0.10 per 1,000 calls       |
| `GET /v2/raw/linkedin/ads_search`        | Ad search                    | Find LinkedIn ads that use a keyword            | $0.109216 per 1,000 results |
| `GET /v2/raw/linkedin/company_ads`       | Company ads                  | Pull a competitor's LinkedIn ad history         | $0.103573 per 1,000 results |
| `GET /v2/stored/linkedin/company`        | Stored company               | Look up a saved company instantly               | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/company/posts`  | Stored company posts         | Browse a company's saved posts                  | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/company/jobs`   | Stored company jobs          | Track a company's hiring over time              | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/company/ads`    | Stored company ads           | Review a company's saved LinkedIn ads           | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/member`         | Stored member                | Look up a saved person's profile instantly      | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/member/posts`   | Stored member posts          | Browse a person's saved posts                   | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/post`           | Stored post                  | Look up a saved post's stats instantly          | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/post/comments`  | Stored post comments         | Read a post's saved comments without waiting    | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/job`            | Stored job                   | Look up a saved job opening                     | $0.50 per 1,000 calls       |
| `GET /v2/stored/linkedin/ad`             | Stored ad                    | Look up a saved LinkedIn ad                     | $0.50 per 1,000 calls       |

```python
data = client.request("GET", "/v2/raw/linkedin/profile", {"handle": "williamhgates"})
```
