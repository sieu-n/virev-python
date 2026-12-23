# Changelog

## 0.6.0

What changed in the calls' inputs and typed answers since 0.5.0, by endpoint.

### Client

- Reading the next page of one list no longer sends another list's options, such as `posts_since`, which the API answered with 400.

### Every /v2 call

- `meta.parts.items` can now be `null`.
- `meta.parts.stopped` can now be `null`.

### /v2/instagram/creator

- The `posts_speed` input is new.
- The `callback_authorization` input is new.
- `posts.views_read_at` is new.
- `posts.counts_read_at` is new.
- `email.run.skipped.count` is new.
- `tagged.views_read_at` is new.
- `tagged.counts_read_at` is new.
- `email.run.skipped.reason` can now be `addresses_not_checked`.
- `email.emails.kind` is no longer `personal`.
- `email.candidates.kind` is no longer `personal`.

### /v2/instagram/post

- The `callback_authorization` input is new.
- `post.views_read_at` is new.
- `post.counts_read_at` is new.
- `views` is new.

### /v2/linkedin/company

- The `callback_authorization` input is new.
- `ads.video_url` is new.
- `ads.image_urls` is new.

### /v2/meta_ads/ad

- `ad.body_template` is new.
- `ad.link_description_template` is new.

### /v2/meta_ads/advertiser

- The `callback_authorization` input is new.
- `ads.body_template` is new.
- `ads.link_description_template` is new.

### /v2/tiktok/creator

- The `callback_authorization` input is new.
- `email.run.skipped.count` is new.
- `email.run.skipped.reason` can now be `addresses_not_checked`.
- `email.emails.kind` is no longer `personal`.
- `email.candidates.kind` is no longer `personal`.

### /v2/tiktok/post

- The `callback_authorization` input is new.

### /v2/xiaohongshu/creator

- `account.is_verified` is new.

### /v2/xiaohongshu/note

- The `callback_authorization` input is new.

### /v2/youtube/creator

- The `callback_authorization` input is new.
- `posts.live.is_upcoming` is new.
- `shorts.live.is_upcoming` is new.
- `lives.live.is_upcoming` is new.
- `email.run.skipped.count` is new.
- `email.run.skipped.reason` can now be `addresses_not_checked`.
- `email.emails.kind` is no longer `personal`.
- `email.candidates.kind` is no longer `personal`.

### /v2/youtube/post

- The `callback_authorization` input is new.
- `post.live.is_upcoming` is new.

## 0.5.0

List items no longer carry `key`, because api.virev.ai stopped sending it, so the list item classes such as InstagramPostItem are gone and each Page holds the network's model, such as InstagramPost. `youtube.creator()` takes `posts_since` and `region`, and `youtube.post()` takes `region`, an ISO country code. LinkedIn company posts gain `author` (LinkedInCompanyPagePostAuthor), `reposted_at` and `shown_as`, and their stats gain `own_posts` and `reposts`. Xiaohongshu creators gain `floor_counts`, and YouTube transcripts gain `captions`. `node scripts/repo/sdk-changelog.mjs 0.4.0` writes the list below from a diff of the 0.4.0 types and these.

A field listed as moved holds the same value in both versions' recorded answers. A field listed as gone has no field with the same value under the same parent, which also happens when the two recordings share no item to compare.

### /v2/instagram/creator

- `posts.key` is gone.
- `followers.key` is gone.
- `following.key` is gone.
- `tagged.key` is gone.
- `email.run.skipped.place` is new.

### /v2/instagram/post

- `comments.key` is gone.

### /v2/linkedin/company

- `jobs.key` is gone.
- `ads.key` is gone.
- `people.key` is gone.
- `posts.posts.shown_as` is new.
- `posts.posts.author` is new.
- `posts.posts.reposted_at` is new.
- `posts.stats.own_posts` is new.
- `posts.stats.reposts` is new.

### /v2/meta_ads/advertiser

- `ads.key` is gone.

### /v2/tiktok/creator

- `posts.key` is gone.
- `followers.key` is gone.
- `following.key` is gone.
- `email.run.skipped.place` is new.

### /v2/tiktok/post

- `comments.key` is gone.

### /v2/xiaohongshu/creator

- `account.floor_counts` is new.

### /v2/xiaohongshu/note

- `comments.key` is gone.

### /v2/youtube/creator

- `posts.key` is gone.
- `shorts.key` is gone.
- `lives.key` is gone.
- `playlists.key` is gone.
- `email.run.skipped.place` is new.

### /v2/youtube/post

- `comments.key` is gone.
- `transcript.captions` is new.

## 0.4.0

Each /v2 subject answer is typed with its network's own object models, such as InstagramProfile, TikTokVideo and YouTubeChannel, the shapes api.virev.ai answers with since its network-shape release. 0.3.0 typed these answers with the older shared models, so most typed fields read None. `node scripts/repo/sdk-changelog.mjs 0.3.0` writes the list below from a diff of the 0.3.0 types and these.

A field listed as moved holds the same value in both versions' recorded answers. A field listed as gone has no field with the same value under the same parent, which also happens when the two recordings share no item to compare.

### /v2/instagram/creator

- `about.country` is now `about.based_in`.
- `account.external_url` is gone.
- `account.business_category` is gone.
- `account.is_business` is gone.
- `account.is_professional` is gone.
- `account.business_email` is gone.
- `account.business_phone` is gone.
- `account.business_address` is gone.
- `account.highlight_reel_count` is gone.
- `account.has_clips` is gone.
- `account.is_recently_joined` is gone.
- `account.extra` is gone.
- `posts.taken_at` is gone.
- `posts.accessibility_caption` is gone.
- `posts.counts_hidden` is gone.
- `posts.owner.extra` is gone.
- `posts.owner.key` is gone.
- `posts.coauthors.extra` is gone.
- `posts.coauthors.key` is gone.
- `posts.sponsors` is gone.
- `posts.tagged.id` is gone.
- `posts.tagged.username` is gone.
- `posts.tagged.full_name` is gone.
- `posts.tagged.is_verified` is gone.
- `posts.tagged.is_private` is gone.
- `posts.tagged.avatar_url` is gone.
- `posts.tagged.latest_story_at` is gone.
- `posts.tagged.extra` is gone.
- `posts.tagged.key` is gone.
- `posts.location.slug` is gone.
- `posts.location.address` is gone.
- `posts.location.city` is gone.
- `posts.location.phone` is gone.
- `posts.location.website` is gone.
- `posts.location.posts_count` is gone.
- `posts.media_urls` is gone.
- `posts.extra` is gone.
- `followers.extra` is gone.
- `following.extra` is gone.
- `similar.extra` is gone.
- `similar.key` is gone.
- `tagged.taken_at` is gone.
- `tagged.accessibility_caption` is gone.
- `tagged.counts_hidden` is gone.
- `tagged.owner.extra` is gone.
- `tagged.owner.key` is gone.
- `tagged.coauthors.extra` is gone.
- `tagged.coauthors.key` is gone.
- `tagged.sponsors` is gone.
- `tagged.tagged.id` is gone.
- `tagged.tagged.username` is gone.
- `tagged.tagged.full_name` is gone.
- `tagged.tagged.is_verified` is gone.
- `tagged.tagged.is_private` is gone.
- `tagged.tagged.avatar_url` is gone.
- `tagged.tagged.latest_story_at` is gone.
- `tagged.tagged.extra` is gone.
- `tagged.tagged.key` is gone.
- `tagged.location.slug` is gone.
- `tagged.location.address` is gone.
- `tagged.location.city` is gone.
- `tagged.location.phone` is gone.
- `tagged.location.website` is gone.
- `tagged.location.posts_count` is gone.
- `tagged.media_urls` is gone.
- `tagged.extra` is gone.
- `highlights.items_` is gone.
- `highlights.created_at` is gone.
- `highlights.owner.extra` is gone.
- `highlights.owner.key` is gone.
- `highlights.stories.taken_at` is gone.
- `highlights.stories.mentions.id` is gone.
- `highlights.stories.mentions.is_verified` is gone.
- `highlights.stories.mentions.is_private` is gone.
- `highlights.stories.mentions.avatar_url` is gone.
- `highlights.stories.mentions.latest_story_at` is gone.
- `highlights.stories.mentions.extra` is gone.
- `highlights.stories.mentions.key` is gone.
- `about.date_joined` is gone.
- `about.former_username_count` is gone.
- `about.runs_ads` is gone.
- `account.bio_mentions` is new.
- `account.bio_hashtags` is new.
- `account.posts_read_at` is new.
- `account.approximate_counts` is new.
- `account.account_type` is new.
- `account.has_reels` is new.
- `account.threads_username` is new.
- `account.facebook_page` is new.
- `account.embeds_disabled` is new.
- `account.restriction` is new.
- `posts.url` is new.
- `posts.posted_at` is new.
- `posts.caption_edited` is new.
- `posts.alt_text` is new.
- `posts.likes_hidden` is new.
- `posts.shares` is new.
- `posts.reposts` is new.
- `posts.facebook_likes` is new.
- `posts.facebook_comments` is new.
- `posts.paid_partners` is new.
- `posts.ai_label` is new.
- `posts.liked_by` is new.
- `posts.topics` is new.
- `posts.owner.followers_count` is new.
- `posts.tagged.account` is new.
- `posts.tagged.x` is new.
- `posts.tagged.y` is new.
- `posts.largest_video` is new.
- `posts.preview_comments` is new.
- `email.candidates.pattern_source` is new.
- `ai.columns` is new.
- `tagged.url` is new.
- `tagged.posted_at` is new.
- `tagged.caption_edited` is new.
- `tagged.alt_text` is new.
- `tagged.likes_hidden` is new.
- `tagged.shares` is new.
- `tagged.reposts` is new.
- `tagged.facebook_likes` is new.
- `tagged.facebook_comments` is new.
- `tagged.paid_partners` is new.
- `tagged.ai_label` is new.
- `tagged.liked_by` is new.
- `tagged.topics` is new.
- `tagged.owner.followers_count` is new.
- `tagged.tagged.account` is new.
- `tagged.tagged.x` is new.
- `tagged.tagged.y` is new.
- `tagged.largest_video` is new.
- `tagged.preview_comments` is new.
- `highlights.story_count` is new.
- `highlights.stories.shortcode` is new.
- `highlights.stories.posted_at` is new.
- `highlights.stories.hashtags` is new.
- `highlights.stories.location` is new.
- `highlights.stories.shared_post` is new.
- `highlights.stories.music` is new.
- `highlights.stories.is_paid_partnership` is new.
- `highlights.stories.paid_partners` is new.
- `highlights.stories.alt_text` is new.
- `highlights.stories.thumbnail_url` is new.
- `highlights.stories.owner` is new.
- `highlights.stories.reshared_from` is new.
- `about.joined_on` is new.
- `about.is_verified` is new.
- `about.verified_on` is new.
- `about.shared_follower_profiles` is new.
- `about.has_active_ads` is new.

### /v2/instagram/post

- `post.taken_at` is now `post.posted_at`.
- `post.accessibility_caption` is now `post.alt_text`.
- `post.counts_hidden` is gone.
- `post.owner.extra` is gone.
- `post.owner.key` is gone.
- `post.coauthors.extra` is gone.
- `post.coauthors.key` is gone.
- `post.sponsors` is gone.
- `post.tagged.id` is gone.
- `post.tagged.username` is gone.
- `post.tagged.full_name` is gone.
- `post.tagged.is_verified` is gone.
- `post.tagged.is_private` is gone.
- `post.tagged.avatar_url` is gone.
- `post.tagged.latest_story_at` is gone.
- `post.tagged.extra` is gone.
- `post.tagged.key` is gone.
- `post.location.slug` is gone.
- `post.location.address` is gone.
- `post.location.city` is gone.
- `post.location.phone` is gone.
- `post.location.website` is gone.
- `post.location.posts_count` is gone.
- `post.media_urls` is gone.
- `post.extra` is gone.
- `post.key` is gone.
- `comments.created_at` is gone.
- `comments.replies` is gone.
- `comments.liked_by_owner` is gone.
- `comments.owner` is gone.
- `comments.extra` is gone.
- `likers.extra` is gone.
- `likers.key` is gone.
- `post.url` is new.
- `post.caption_edited` is new.
- `post.likes_hidden` is new.
- `post.shares` is new.
- `post.reposts` is new.
- `post.facebook_likes` is new.
- `post.facebook_comments` is new.
- `post.paid_partners` is new.
- `post.ai_label` is new.
- `post.liked_by` is new.
- `post.topics` is new.
- `post.owner.followers_count` is new.
- `post.tagged.account` is new.
- `post.tagged.x` is new.
- `post.tagged.y` is new.
- `post.largest_video` is new.
- `post.preview_comments` is new.
- `comments.posted_at` is new.
- `comments.author` is new.
- `comments.gif_url` is new.

### /v2/linkedin/company

- `jobs.key` is new.
- `ads.key` is new.
- `people` is new.

### /v2/meta_ads/ad

- `ad.id` is gone.
- `ad.shortcode` is gone.
- `ad.taken_at` is gone.
- `ad.kind` is gone.
- `ad.product_type` is gone.
- `ad.caption` is gone.
- `ad.hashtags` is gone.
- `ad.mentions` is gone.
- `ad.accessibility_caption` is gone.
- `ad.likes` is gone.
- `ad.comments_count` is gone.
- `ad.views` is gone.
- `ad.counts_hidden` is gone.
- `ad.comments_disabled` is gone.
- `ad.is_pinned` is gone.
- `ad.is_paid_partnership` is gone.
- `ad.owner` is gone.
- `ad.coauthors` is gone.
- `ad.sponsors` is gone.
- `ad.tagged` is gone.
- `ad.location` is gone.
- `ad.audio` is gone.
- `ad.thumbnail_url` is gone.
- `ad.video_duration` is gone.
- `ad.media` is gone.
- `ad.media_urls` is gone.
- `ad.extra` is gone.
- `ad.key` is gone.
- `ad.ad_archive_id` is new.
- `ad.url` is new.
- `ad.advertiser` is new.
- `ad.posted_as` is new.
- `ad.partner` is new.
- `ad.is_active` is new.
- `ad.started_at` is new.
- `ad.ended_at` is new.
- `ad.days_active` is new.
- `ad.display_format` is new.
- `ad.body` is new.
- `ad.title` is new.
- `ad.link_url` is new.
- `ad.link_domain` is new.
- `ad.link_caption` is new.
- `ad.link_description` is new.
- `ad.call_to_action` is new.
- `ad.call_to_action_type` is new.
- `ad.platforms` is new.
- `ad.categories` is new.
- `ad.countries` is new.
- `ad.collation_id` is new.
- `ad.collation_count` is new.
- `ad.paid_for_by` is new.
- `ad.disclaimer` is new.
- `ad.spend` is new.
- `ad.currency` is new.
- `ad.impressions` is new.
- `ad.reach` is new.
- `ad.gated_type` is new.
- `ad.digitally_created` is new.
- `ad.creatives` is new.

### /v2/meta_ads/advertiser

- `advertiser.id` is now `advertiser.page_id`.
- `advertiser.full_name` is now `advertiser.name`.
- `ads.id` is now `ads.ad_archive_id`.
- `ads.taken_at` is now `ads.started_at`.
- `ads.product_type` is now `ads.display_format`.
- `ads.caption` is now `ads.body`.
- `advertiser.is_private` is gone.
- `advertiser.latest_story_at` is gone.
- `advertiser.extra` is gone.
- `advertiser.key` is gone.
- `ads.shortcode` is gone.
- `ads.kind` is gone.
- `ads.hashtags` is gone.
- `ads.mentions` is gone.
- `ads.accessibility_caption` is gone.
- `ads.likes` is gone.
- `ads.comments_count` is gone.
- `ads.views` is gone.
- `ads.counts_hidden` is gone.
- `ads.comments_disabled` is gone.
- `ads.is_pinned` is gone.
- `ads.is_paid_partnership` is gone.
- `ads.owner` is gone.
- `ads.coauthors` is gone.
- `ads.sponsors` is gone.
- `ads.tagged` is gone.
- `ads.location` is gone.
- `ads.audio` is gone.
- `ads.thumbnail_url` is gone.
- `ads.video_duration` is gone.
- `ads.media` is gone.
- `ads.media_urls` is gone.
- `ads.extra` is gone.
- `advertiser.url` is new.
- `advertiser.category` is new.
- `advertiser.likes` is new.
- `advertiser.instagram` is new.
- `advertiser.is_deleted` is new.
- `advertiser.ads_tallied` is new.
- `advertiser.active_ads_tallied` is new.
- `advertiser.ads_counted` is new.
- `advertiser.active_ads_counted` is new.
- `advertiser.ads_counted_at` is new.
- `advertiser.last_crawled_at` is new.
- `ads.url` is new.
- `ads.advertiser` is new.
- `ads.posted_as` is new.
- `ads.partner` is new.
- `ads.is_active` is new.
- `ads.ended_at` is new.
- `ads.days_active` is new.
- `ads.title` is new.
- `ads.link_url` is new.
- `ads.link_domain` is new.
- `ads.link_caption` is new.
- `ads.link_description` is new.
- `ads.call_to_action` is new.
- `ads.call_to_action_type` is new.
- `ads.platforms` is new.
- `ads.categories` is new.
- `ads.countries` is new.
- `ads.collation_id` is new.
- `ads.collation_count` is new.
- `ads.paid_for_by` is new.
- `ads.disclaimer` is new.
- `ads.spend` is new.
- `ads.currency` is new.
- `ads.impressions` is new.
- `ads.reach` is new.
- `ads.gated_type` is new.
- `ads.digitally_created` is new.
- `ads.creatives` is new.

### /v2/tiktok/creator

- `account.full_name` is now `account.name`.
- `account.posts_count` is now `account.videos`.
- `account.external_url` is now `account.bio_link`.
- `posts.taken_at` is now `posts.posted_at`.
- `posts.views` is now `posts.plays`.
- `posts.thumbnail_url` is now `posts.cover_url`.
- `posts.video_duration` is now `posts.duration`.
- `posts.media_urls` is now `posts.play_url`.
- `following.full_name` is now `following.name`.
- `account.biography` is gone.
- `account.links` is gone.
- `account.business_category` is gone.
- `account.is_professional` is gone.
- `account.business_email` is gone.
- `account.business_phone` is gone.
- `account.business_address` is gone.
- `account.pronouns` is gone.
- `account.highlight_reel_count` is gone.
- `account.has_clips` is gone.
- `account.is_recently_joined` is gone.
- `account.fbid` is gone.
- `account.extra` is gone.
- `posts.shortcode` is gone.
- `posts.product_type` is gone.
- `posts.accessibility_caption` is gone.
- `posts.counts_hidden` is gone.
- `posts.comments_disabled` is gone.
- `posts.is_paid_partnership` is gone.
- `posts.owner` is gone.
- `posts.coauthors` is gone.
- `posts.sponsors` is gone.
- `posts.tagged` is gone.
- `posts.location` is gone.
- `posts.audio` is gone.
- `posts.media` is gone.
- `posts.extra` is gone.
- `followers.full_name` is gone.
- `followers.latest_story_at` is gone.
- `followers.extra` is gone.
- `following.latest_story_at` is gone.
- `following.extra` is gone.
- `account.sec_uid` is new.
- `account.url` is new.
- `account.bio` is new.
- `account.is_shop_seller` is new.
- `account.is_organization` is new.
- `account.language` is new.
- `account.created_at` is new.
- `account.friends` is new.
- `account.likes` is new.
- `account.has_playlists` is new.
- `posts.url` is new.
- `posts.title` is new.
- `posts.language` is new.
- `posts.mentions.username` is new.
- `posts.mentions.user_id` is new.
- `posts.shares` is new.
- `posts.saves` is new.
- `posts.rounded_counts` is new.
- `posts.width` is new.
- `posts.height` is new.
- `posts.quality` is new.
- `posts.cover_alt_text` is new.
- `posts.photos` is new.
- `posts.caption_languages` is new.
- `posts.sound` is new.
- `posts.place` is new.
- `posts.series_id` is new.
- `posts.labels` is new.
- `posts.effects` is new.
- `posts.is_ad` is new.
- `posts.is_shop_video` is new.
- `posts.ai_label` is new.
- `posts.duet_allowed` is new.
- `posts.stitch_allowed` is new.
- `posts.author` is new.
- `followers.sec_uid` is new.
- `followers.name` is new.
- `followers.bio` is new.
- `followers.is_shop_seller` is new.
- `followers.followers_count` is new.
- `followers.following_count` is new.
- `followers.likes` is new.
- `followers.videos` is new.
- `following.sec_uid` is new.
- `following.bio` is new.
- `following.is_shop_seller` is new.
- `following.followers_count` is new.
- `following.following_count` is new.
- `following.likes` is new.
- `following.videos` is new.
- `email.candidates.pattern_source` is new.
- `playlists.creator_username` is new.

### /v2/tiktok/post

- `post.taken_at` is now `post.posted_at`.
- `post.thumbnail_url` is now `post.cover_url`.
- `post.video_duration` is now `post.duration`.
- `post.media_urls` is now `post.play_url`.
- `comments.created_at` is now `comments.posted_at`.
- `related.taken_at` is now `related.posted_at`.
- `related.thumbnail_url` is now `related.cover_url`.
- `related.video_duration` is now `related.duration`.
- `related.media_urls` is now `related.play_url`.
- `post.shortcode` is gone.
- `post.product_type` is gone.
- `post.accessibility_caption` is gone.
- `post.views` is gone.
- `post.counts_hidden` is gone.
- `post.comments_disabled` is gone.
- `post.is_paid_partnership` is gone.
- `post.owner` is gone.
- `post.coauthors` is gone.
- `post.sponsors` is gone.
- `post.tagged` is gone.
- `post.location` is gone.
- `post.audio` is gone.
- `post.media` is gone.
- `post.extra` is gone.
- `post.key` is gone.
- `comments.liked_by_owner` is gone.
- `comments.owner` is gone.
- `comments.extra` is gone.
- `transcript.source_url` is gone.
- `related.shortcode` is gone.
- `related.product_type` is gone.
- `related.accessibility_caption` is gone.
- `related.views` is gone.
- `related.counts_hidden` is gone.
- `related.comments_disabled` is gone.
- `related.is_paid_partnership` is gone.
- `related.owner` is gone.
- `related.coauthors` is gone.
- `related.sponsors` is gone.
- `related.tagged` is gone.
- `related.location` is gone.
- `related.audio` is gone.
- `related.media` is gone.
- `related.extra` is gone.
- `related.key` is gone.
- `post.url` is new.
- `post.title` is new.
- `post.language` is new.
- `post.mentions.username` is new.
- `post.mentions.user_id` is new.
- `post.plays` is new.
- `post.shares` is new.
- `post.saves` is new.
- `post.rounded_counts` is new.
- `post.width` is new.
- `post.height` is new.
- `post.quality` is new.
- `post.cover_alt_text` is new.
- `post.photos` is new.
- `post.caption_languages` is new.
- `post.sound` is new.
- `post.place` is new.
- `post.series_id` is new.
- `post.labels` is new.
- `post.effects` is new.
- `post.is_ad` is new.
- `post.is_shop_video` is new.
- `post.ai_label` is new.
- `post.duet_allowed` is new.
- `post.stitch_allowed` is new.
- `post.author` is new.
- `comments.video_id` is new.
- `comments.liked_by_creator` is new.
- `comments.pinned_by_creator` is new.
- `comments.language` is new.
- `comments.image_url` is new.
- `comments.author` is new.
- `transcript.caption_url` is new.
- `related.url` is new.
- `related.title` is new.
- `related.language` is new.
- `related.mentions.username` is new.
- `related.mentions.user_id` is new.
- `related.plays` is new.
- `related.shares` is new.
- `related.saves` is new.
- `related.rounded_counts` is new.
- `related.width` is new.
- `related.height` is new.
- `related.quality` is new.
- `related.cover_alt_text` is new.
- `related.photos` is new.
- `related.caption_languages` is new.
- `related.sound` is new.
- `related.place` is new.
- `related.series_id` is new.
- `related.labels` is new.
- `related.effects` is new.
- `related.is_ad` is new.
- `related.is_shop_video` is new.
- `related.ai_label` is new.
- `related.duet_allowed` is new.
- `related.stitch_allowed` is new.
- `related.author` is new.

### /v2/xiaohongshu/creator

- `account.id` is now `account.user_id`.
- `account.username` is now `account.red_id`.
- `account.full_name` is now `account.nickname`.
- `account.biography` is now `account.bio`.
- `account.posts_count` is gone.
- `account.is_verified` is gone.
- `account.is_private` is gone.
- `account.external_url` is gone.
- `account.links` is gone.
- `account.category` is gone.
- `account.business_category` is gone.
- `account.is_business` is gone.
- `account.is_professional` is gone.
- `account.business_email` is gone.
- `account.business_phone` is gone.
- `account.business_address` is gone.
- `account.pronouns` is gone.
- `account.highlight_reel_count` is gone.
- `account.has_clips` is gone.
- `account.is_recently_joined` is gone.
- `account.fbid` is gone.
- `account.extra` is gone.
- `account.url` is new.
- `account.gender` is new.
- `account.ip_location` is new.
- `account.location` is new.
- `account.professions` is new.
- `account.info_tags` is new.
- `account.official_verify_type` is new.
- `account.rounded_counts` is new.
- `account.likes_received` is new.
- `account.collects_received` is new.
- `account.notes_posted` is new.
- `account.collections_public` is new.
- `account.recent_notes` is new.
- `account.from_creator_page` is new.
- `account.first_seen_at` is new.
- `account.last_seen_at` is new.

### /v2/xiaohongshu/note

- `note.shortcode` is gone.
- `note.taken_at` is gone.
- `note.kind` is gone.
- `note.product_type` is gone.
- `note.caption` is gone.
- `note.hashtags` is gone.
- `note.accessibility_caption` is gone.
- `note.views` is gone.
- `note.counts_hidden` is gone.
- `note.comments_disabled` is gone.
- `note.is_pinned` is gone.
- `note.is_paid_partnership` is gone.
- `note.owner` is gone.
- `note.coauthors` is gone.
- `note.sponsors` is gone.
- `note.tagged` is gone.
- `note.location` is gone.
- `note.audio` is gone.
- `note.thumbnail_url` is gone.
- `note.video_duration` is gone.
- `note.media` is gone.
- `note.media_urls` is gone.
- `note.extra` is gone.
- `note.key` is gone.
- `note.url` is new.
- `note.type` is new.
- `note.title` is new.
- `note.text` is new.
- `note.posted_at` is new.
- `note.updated_at` is new.
- `note.ip_location` is new.
- `note.collects` is new.
- `note.shares` is new.
- `note.rounded_counts` is new.
- `note.topics` is new.
- `note.mentions.user_id` is new.
- `note.mentions.nickname` is new.
- `note.cover_url` is new.
- `note.images` is new.
- `note.video` is new.
- `note.translation` is new.
- `note.author` is new.
- `note.is_partial` is new.
- `note.first_seen_at` is new.
- `note.last_seen_at` is new.
- `comments` is new.

### /v2/youtube/creator

- `account.id` is now `account.channel_id`.
- `account.biography` is now `account.description`.
- `account.followers_count` is now `account.subscribers`.
- `account.posts_count` is now `account.videos`.
- `posts.kind` is now `posts.format`.
- `shorts.id` is now `shorts.video_id`.
- `shorts.product_type` is now `shorts.format`.
- `playlists.id` is now `playlists.playlist_id`.
- `account.username` is gone.
- `account.full_name` is gone.
- `account.following_count` is gone.
- `account.is_private` is gone.
- `account.external_url` is gone.
- `account.category` is gone.
- `account.business_category` is gone.
- `account.is_business` is gone.
- `account.is_professional` is gone.
- `account.business_email` is gone.
- `account.business_phone` is gone.
- `account.business_address` is gone.
- `account.pronouns` is gone.
- `account.highlight_reel_count` is gone.
- `account.has_clips` is gone.
- `account.is_recently_joined` is gone.
- `account.fbid` is gone.
- `account.extra` is gone.
- `posts.id` is gone.
- `posts.shortcode` is gone.
- `posts.taken_at` is gone.
- `posts.product_type` is gone.
- `posts.caption` is gone.
- `posts.accessibility_caption` is gone.
- `posts.counts_hidden` is gone.
- `posts.is_pinned` is gone.
- `posts.is_paid_partnership` is gone.
- `posts.owner` is gone.
- `posts.coauthors` is gone.
- `posts.sponsors` is gone.
- `posts.tagged` is gone.
- `posts.location` is gone.
- `posts.audio` is gone.
- `posts.video_duration` is gone.
- `posts.media` is gone.
- `posts.media_urls` is gone.
- `posts.extra` is gone.
- `shorts.shortcode` is gone.
- `shorts.taken_at` is gone.
- `shorts.kind` is gone.
- `shorts.caption` is gone.
- `shorts.accessibility_caption` is gone.
- `shorts.counts_hidden` is gone.
- `shorts.is_pinned` is gone.
- `shorts.is_paid_partnership` is gone.
- `shorts.owner` is gone.
- `shorts.coauthors` is gone.
- `shorts.sponsors` is gone.
- `shorts.tagged` is gone.
- `shorts.location` is gone.
- `shorts.audio` is gone.
- `shorts.video_duration` is gone.
- `shorts.media` is gone.
- `shorts.media_urls` is gone.
- `shorts.extra` is gone.
- `lives.id` is gone.
- `lives.shortcode` is gone.
- `lives.taken_at` is gone.
- `lives.kind` is gone.
- `lives.product_type` is gone.
- `lives.caption` is gone.
- `lives.accessibility_caption` is gone.
- `lives.counts_hidden` is gone.
- `lives.is_pinned` is gone.
- `lives.is_paid_partnership` is gone.
- `lives.owner` is gone.
- `lives.coauthors` is gone.
- `lives.sponsors` is gone.
- `lives.tagged` is gone.
- `lives.location` is gone.
- `lives.audio` is gone.
- `lives.video_duration` is gone.
- `lives.media` is gone.
- `lives.media_urls` is gone.
- `lives.extra` is gone.
- `playlists.description` is gone.
- `account.handle` is new.
- `account.name` is new.
- `account.url` is new.
- `account.subscribers_rounded` is new.
- `account.views` is new.
- `account.joined_on` is new.
- `account.country` is new.
- `account.banner_url` is new.
- `account.has_business_email` is new.
- `posts.video_id` is new.
- `posts.url` is new.
- `posts.title` is new.
- `posts.description` is new.
- `posts.published_at` is new.
- `posts.published_text` is new.
- `posts.published_by` is new.
- `posts.duration_seconds` is new.
- `posts.views_rounded` is new.
- `posts.comments_rounded` is new.
- `posts.paid_promotion` is new.
- `posts.category` is new.
- `posts.tags` is new.
- `posts.channel` is new.
- `posts.collaborators` is new.
- `posts.captions` is new.
- `posts.live` is new.
- `shorts.url` is new.
- `shorts.title` is new.
- `shorts.description` is new.
- `shorts.published_at` is new.
- `shorts.published_text` is new.
- `shorts.published_by` is new.
- `shorts.duration_seconds` is new.
- `shorts.views_rounded` is new.
- `shorts.comments_rounded` is new.
- `shorts.paid_promotion` is new.
- `shorts.category` is new.
- `shorts.tags` is new.
- `shorts.channel` is new.
- `shorts.collaborators` is new.
- `shorts.captions` is new.
- `shorts.live` is new.
- `lives.video_id` is new.
- `lives.url` is new.
- `lives.title` is new.
- `lives.description` is new.
- `lives.format` is new.
- `lives.published_at` is new.
- `lives.published_text` is new.
- `lives.published_by` is new.
- `lives.duration_seconds` is new.
- `lives.views_rounded` is new.
- `lives.comments_rounded` is new.
- `lives.paid_promotion` is new.
- `lives.category` is new.
- `lives.tags` is new.
- `lives.channel` is new.
- `lives.collaborators` is new.
- `lives.captions` is new.
- `lives.live` is new.
- `email.candidates.pattern_source` is new.
- `playlists.channel` is new.

### /v2/youtube/post

- `post.id` is now `post.video_id`.
- `post.taken_at` is now `post.published_at`.
- `post.kind` is now `post.format`.
- `post.caption` is now `post.description`.
- `post.video_duration` is now `post.duration_seconds`.
- `comments.id` is now `comments.comment_id`.
- `post.shortcode` is gone.
- `post.product_type` is gone.
- `post.accessibility_caption` is gone.
- `post.counts_hidden` is gone.
- `post.is_pinned` is gone.
- `post.is_paid_partnership` is gone.
- `post.owner` is gone.
- `post.coauthors` is gone.
- `post.sponsors` is gone.
- `post.tagged` is gone.
- `post.location` is gone.
- `post.audio` is gone.
- `post.media` is gone.
- `post.media_urls` is gone.
- `post.extra` is gone.
- `post.key` is gone.
- `comments.created_at` is gone.
- `comments.liked_by_owner` is gone.
- `comments.owner` is gone.
- `comments.extra` is gone.
- `sponsors.is_paid_partnership` is gone.
- `post.url` is new.
- `post.title` is new.
- `post.published_text` is new.
- `post.published_by` is new.
- `post.views_rounded` is new.
- `post.comments_rounded` is new.
- `post.paid_promotion` is new.
- `post.category` is new.
- `post.tags` is new.
- `post.channel` is new.
- `post.collaborators` is new.
- `post.captions` is new.
- `post.live` is new.
- `comments.published_text` is new.
- `comments.published_by` is new.
- `comments.likes_rounded` is new.
- `comments.author` is new.
- `comments.is_pinned` is new.
- `comments.replies_token` is new.
- `transcript.is_auto_generated` is new.
- `transcript.word_count` is new.
- `sponsors.paid_promotion` is new.
