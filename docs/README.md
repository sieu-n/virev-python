# Virev Python SDK docs

One page per platform or tool of the Virev Social Data API, generated from the API's OpenAPI document for version 0.6.0 of the SDK. `pip install virev` installs the SDK, and [the README](../README.md) shows how to set up a client.

### Networks

| Network                         | What you can read                                                                                                                                                                                                                                                         | Typed methods | Endpoints |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | --------- |
| [Instagram](instagram.md)       | Creator, Post, Profile, Posts and reels, Story highlights, Post comments, Related accounts, Stories in a highlight, Profile from embed page, Location details and 16 more                                                                                                 | 2             | 27        |
| [Instagram DM](instagram-dm.md) | Send outreach and Check conversation                                                                                                                                                                                                                                      | 0             | 2         |
| [TikTok](tiktok.md)             | Creator, Video, Profile, Video transcript, Videos, Hashtag videos, Hashtag views and video count, Videos using a sound, Video search, Account search and 11 more                                                                                                          | 2             | 22        |
| [YouTube](youtube.md)           | Channel, Video, Channel videos, Channel Shorts, Channel live streams, Channel playlists, Channel community posts, Community post, Playlist videos, Video search and 13 more                                                                                               | 2             | 25        |
| [Meta Ads](meta-ads.md)         | Advertiser, Ad, Advertiser ads, Search ads, Advertiser suggestions, Search stored ads, Advertiser profile, Stored advertiser ads, Advertiser insights, Search advertisers and 1 more                                                                                      | 2             | 12        |
| [LinkedIn](linkedin.md)         | Person, Company, Post, Job, Member profile, Company with posts and stats, Open job count, Company jobs, Company people, Job search and 13 more                                                                                                                            | 4             | 26        |
| [Xiaohongshu](xiaohongshu.md)   | Creator, Note, Explore feed, Comment replies, Search suggestions, Note comments, Stored note, Stored creator and Stored creator's notes                                                                                                                                   | 2             | 11        |
| [TikTok Shop](tiktok-shop.md)   | TikTok Shop product search, TikTok Shop shop search, TikTok Shop category tree, TikTok Shop product, TikTok Shop product videos, TikTok Shop product creators, TikTok Shop shop, TikTok Shop shop products, TikTok Shop shop creators, TikTok Shop shop videos and 2 more | 0             | 12        |
| [Facebook](facebook.md)         | Page, Page photos, Page reels, Page events, Group posts, Post, Post comments, Comment replies, Video transcript, Event and 5 more                                                                                                                                         | 0             | 15        |
| [Douyin](douyin.md)             | Profile, Posts, Video, Comments, Similar videos, Douyin stored profile, Douyin stored posts and Douyin stored comments                                                                                                                                                    | 0             | 8         |
| [X (Twitter)](x-twitter.md)     | X (Twitter) tweet                                                                                                                                                                                                                                                         | 0             | 1         |
| [Threads](threads.md)           | Threads profile                                                                                                                                                                                                                                                           | 0             | 1         |
| [Google Play](google-play.md)   | Google Play app                                                                                                                                                                                                                                                           | 0             | 1         |
| [Google News](google-news.md)   | Google News search                                                                                                                                                                                                                                                        | 0             | 1         |

### Tools

| Tool                                                | What it does                                                                                           | Typed methods | Endpoints |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ------------- | --------- |
| [Web Search, Google and Bing](web-search.md)        | Live Google and Bing organic results, in the DataForSEO response shape.                                | 0             | 4         |
| [Creator Search, Find creators](creator-search.md)  | Find creators in our index of profiles by words, niche, country, followers, engagement and brand work. | 0             | 2         |
| [Contacts, Find emails](contacts.md)                | Emails, handles, websites and phones of a creator or brand, each with the page we found it on.         | 0             | 2         |
| [Datasets](datasets.md)                             | Buy a list of creators or posts as CSV, JSON or NDJSON.                                                | 0             | 6         |
| [Batch, Batch crawl API](batch.md)                  | Run one call over a list of inputs as one job.                                                         | 0             | 10        |
| [Track](track.md)                                   | Run a batch on a schedule and keep every run, so a follower count becomes a series.                    | 0             | 7         |
| [Crawl, Scrape a URL](crawl.md)                     | Scrape any URL with `POST /v2/raw/crawl/web-scraping-api`.                                             | 0             | 1         |
| [Crawl jobs, Job status and results](crawl-jobs.md) | Check a job and download its results.                                                                  | 3             | 3         |

## Example notebooks

| Notebook                                                                                            | What it shows                                                                        |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| [examples/01_quickstart.ipynb](../examples/01_quickstart.ipynb)                                     | Get started with the Virev Python SDK                                                |
| [examples/02_instagram_posts_and_comments.ipynb](../examples/02_instagram_posts_and_comments.ipynb) | Instagram posts and comments with the Virev Python SDK                               |
| [examples/03_tiktok_creator_and_video.ipynb](../examples/03_tiktok_creator_and_video.ipynb)         | Read a TikTok creator and one of their videos                                        |
| [examples/04_youtube_channel_and_video.ipynb](../examples/04_youtube_channel_and_video.ipynb)       | Read a YouTube channel and one of its videos                                         |
| [examples/05_linkedin_company_research.ipynb](../examples/05_linkedin_company_research.ipynb)       | Research a company on LinkedIn with the Virev Python SDK                             |
| [examples/06_meta_ads_library.ipynb](../examples/06_meta_ads_library.ipynb)                         | Meta Ads: read a brand's ads from the Meta Ad Library                                |
| [examples/07_more_endpoints_with_request.ipynb](../examples/07_more_endpoints_with_request.ipynb)   | Call any endpoint with client.request: Google, TikTok Shop, Facebook and Xiaohongshu |

https://api.virev.ai/docs is the full API reference.
