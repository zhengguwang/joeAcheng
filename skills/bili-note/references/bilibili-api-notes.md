# Bilibili API Notes

## Key endpoints referenced by Bili Note scripts

### Video view API
- `GET https://api.bilibili.com/x/web-interface/view?bvid={bvid}`
- Returns title, owner, pages, duration, stat, pubdate, etc.
- Used for metadata extraction.

### Player / subtitle probe
- `GET https://api.bilibili.com/x/player/v2?bvid={bvid}&cid={cid}`
- Returns subtitle list per page. Some videos only return `ai-zh` with empty `subtitle_url`.
- Used for public subtitle detection.

### Player WBI v2 (logged-in)
- `GET https://api.bilibili.com/x/player/wbi/v2?bvid={bvid}&cid={cid}&aid={aid}`
- Requires WBI signature (`w_rid`, `wts`) from `wbi_img` in `/x/web-interface/nav`.
- Can return real AI subtitle URLs when public `/v2` returns only metadata.
- Used by `fetch_browser_ai_subtitles.py` via browser page context (gets signature from page's own fetch with credentials).

### Comment APIs
- `GET https://api.bilibili.com/x/v2/reply/wbi/main` - Top-level comments, WBI signed.
- `GET https://api.bilibili.com/x/v2/reply/reply` - Child replies.
- Target type: 1 = video (aid as oid), 17 = opus (comment_id_str as oid).

### WBI signing
- Fetch `wbi_img` from `/x/web-interface/nav`.
- Extract img_key and sub_key from URL stems.
- Mix and truncate to 32 chars using MIXIN_KEY_ENC_TAB.
- Sign req params with `md5(query_string + mixin_key)`.

## Known pitfalls

1. AI subtitles often misrecognize technical terms: RAG→RG/ROG/rap, LangChain→non chain/long chain, reranker→瑞 rank.
2. Opus comment type/oid differs from video — page's `__INITIAL_STATE__` contains `comment_type` and `comment_id_str`.
3. Public subtitle API may return empty `subtitle_url` for `ai-zh` language — this is not "no subtitles", it means "AI subtitles exist but need logged-in fetch".
4. Bilibili public API access may return HTTP 412 without proper Referer and User-Agent headers.
5. Audio download via Bilibili API may fail for some videos; yt-dlp fallback may require browser cookies.
