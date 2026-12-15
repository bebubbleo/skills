#!/usr/bin/env python3
"""x-reader: read public X/Twitter content without login or API key.

Channel: FxEmbed public API (api.fxtwitter.com), which proxies X's web
GraphQL endpoints (guest token + its own account pool) and republishes
public posts as JSON. Read-only, public content only. The channel is a
third-party service and can break when X changes its endpoints; failures
are reported honestly with the channel name, never fabricated.

Python 3.8+ standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.fxtwitter.com"
USER_AGENT = "agent-kit/x-reader 0.1"
TIMEOUT = 20

STATUS_URL_RE = re.compile(
    r"(?:x\.com|twitter\.com|fxtwitter\.com|fixupx\.com)/[^/]+/status/(\d+)"
)
ARTICLE_URL_RE = re.compile(
    r"(?:x\.com|twitter\.com)/(?:i|[^/]+)/article/(\d+)"
)
HANDLE_RE = re.compile(r"^@?([A-Za-z0-9_]{1,15})$")


class ChannelError(Exception):
    """The upstream channel failed; message says how."""


def parse_status_id(value):
    """Accept a status URL or a bare numeric id, return the id string."""
    value = value.strip()
    if value.isdigit():
        return value
    m = STATUS_URL_RE.search(value)
    if m:
        return m.group(1)
    m = ARTICLE_URL_RE.search(value)
    if m:
        # Verified 2026-12-15: FxEmbed cannot resolve a bare article id
        # (/2/status/<article_id> 404s); the article body rides on the
        # status that shares it, so ask for that link instead of failing
        # with a bare parse error.
        raise ValueError(
            f"这是 X Article 链接（article id {m.group(1)}），裸 article id "
            "无法反查到分享它的帖子；请给分享这篇文章的 status 链接"
            "（x.com/<作者>/status/<id>），正文会一并取回"
        )
    raise ValueError(f"cannot parse status id from: {value!r}")


def parse_handle(value):
    value = value.strip()
    m = HANDLE_RE.match(value)
    if m:
        return m.group(1)
    m = re.search(r"(?:x\.com|twitter\.com)/([A-Za-z0-9_]{1,15})(?:[/?#]|$)", value)
    if m:
        return m.group(1)
    raise ValueError(f"cannot parse handle from: {value!r}")


def fetch(path, params=None):
    """GET JSON from the FxEmbed API; raise ChannelError on any failure."""
    url = API_BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = json.loads(e.read().decode("utf-8", "replace")).get("message", "")
        except Exception:
            pass
        raise ChannelError(f"fxembed HTTP {e.code} on {path}" + (f": {detail}" if detail else ""))
    except urllib.error.URLError as e:
        raise ChannelError(f"fxembed unreachable on {path}: {e.reason}")
    try:
        data = json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ChannelError(f"fxembed returned non-JSON on {path}")
    code = data.get("code")
    if code is not None and code != 200:
        raise ChannelError(f"fxembed code {code} on {path}: {data.get('message', '')}".strip())
    return data


_BLOCK_PREFIX = {
    "header-one": "# ",
    "header-two": "## ",
    "header-three": "### ",
    "unordered-list-item": "- ",
    "ordered-list-item": "1. ",
    "blockquote": "> ",
}


def extract_article(s):
    """X Article long-form content, when the status carries one.

    Blocks are Draft.js typed; keep headings/lists/quotes as Markdown
    prefixes so the structure survives. Atomic blocks are embedded
    media (no text) and are skipped; their URLs ride in media_entities.
    """
    article = s.get("article")
    if not isinstance(article, dict):
        return None
    blocks = []
    content = article.get("content") or {}
    for block in content.get("blocks", []) if isinstance(content, dict) else []:
        if not isinstance(block, dict):
            continue
        text = (block.get("text") or "").strip()
        if not text:
            continue
        blocks.append(_BLOCK_PREFIX.get(block.get("type"), "") + text)
    media = []
    entities = list(article.get("media_entities") or [])
    if isinstance(article.get("cover_media"), dict):
        entities.append(article["cover_media"])
    for entity in entities:
        if not isinstance(entity, dict):
            continue
        info = entity.get("media_info") or {}
        url = (
            info.get("original_img_url")
            or entity.get("media_url_https")
            or entity.get("url")
        )
        if url and url not in media:
            media.append(url)
    return {
        "id": article.get("id"),
        "title": article.get("title"),
        "preview": article.get("preview_text"),
        "text": "\n\n".join(blocks) or None,
        "created_at": article.get("created_at"),
        "modified_at": article.get("modified_at"),
        "media": media,
    }


def normalize_status(s):
    author = s.get("author") or {}
    media = s.get("media") or {}
    return {
        "id": s.get("id"),
        "url": s.get("url"),
        "author": author.get("screen_name"),
        "author_name": author.get("name"),
        "created_at": s.get("created_at"),
        "text": s.get("text", ""),
        "article": extract_article(s),
        "likes": s.get("likes"),
        "reposts": s.get("retweets", s.get("reposts")),
        "replies": s.get("replies"),
        "quotes": s.get("quotes"),
        "bookmarks": s.get("bookmarks"),
        "views": s.get("views"),
        "photos": [p.get("url") for p in media.get("photos", []) if p.get("url")],
        "videos": [v.get("url") for v in media.get("videos", []) if v.get("url")],
    }


def format_status(s):
    lines = [
        f"### {s['author_name']} (@{s['author']})",
        f"URL: {s['url']}",
        f"likes={s['likes']} reposts={s['reposts']} replies={s['replies']} views={s['views']}",
        "",
        s["text"],
    ]
    for url in s["photos"] + s["videos"]:
        lines.append(f"[media] {url}")
    return "\n".join(lines)


def cmd_read(args):
    sid = parse_status_id(args.target)
    data = fetch(f"/2/status/{sid}")
    status = normalize_status(data["status"])
    return status, format_status(status)


def cmd_replies(args):
    sid = parse_status_id(args.target)
    data = fetch(f"/2/conversation/{sid}", {"count": args.count})
    root = normalize_status(data["status"])
    replies = [normalize_status(r) for r in data.get("replies", [])]
    md = [format_status(root), "", f"--- replies ({len(replies)}) ---"]
    md += ["", *[format_status(r) for r in replies]]
    return {"status": root, "replies": replies}, "\n".join(md)


def cmd_timeline(args):
    handle = parse_handle(args.target)
    data = fetch(
        f"/2/profile/{handle}/statuses",
        {"count": args.count, "with_replies": 1},
    )
    posts = [normalize_status(p) for p in data.get("results", [])]
    md = [f"@{handle}: {len(posts)} posts", ""]
    md += ["\n\n".join(format_status(p) for p in posts)]
    return {"handle": handle, "posts": posts}, "\n".join(md)


def cmd_user(args):
    handle = parse_handle(args.target)
    data = fetch(f"/{handle}")  # v1 profile; v2 /2/profile/{handle} is flaky
    u = data["user"]
    profile = {
        "handle": u.get("screen_name"),
        "name": u.get("name"),
        "description": u.get("description", ""),
        "followers": u.get("followers"),
        "following": u.get("following"),
        "posts": u.get("tweets"),
        "url": u.get("url"),
    }
    md = (
        f"### {profile['name']} (@{profile['handle']})\n"
        f"followers={profile['followers']} following={profile['following']} posts={profile['posts']}\n\n"
        f"{profile['description']}"
    )
    return profile, md


def cmd_trending(args):
    data = fetch("/2/trends")
    trends = [
        {"name": t.get("name"), "context": t.get("context")}
        for t in data.get("trends", [])
    ][: args.count]
    md = "\n".join(f"- {t['name']} ({t['context']})" for t in trends)
    return {"trends": trends}, md


def cmd_inspect(args):
    """One link -> content, metrics, author, author profile, comments, trending."""
    sid = parse_status_id(args.target)
    conv = fetch(f"/2/conversation/{sid}", {"count": args.count})
    status = normalize_status(conv["status"])
    comments = [normalize_status(r) for r in conv.get("replies", [])]

    profile = None
    profile_error = None
    try:
        u = fetch(f"/{status['author']}")["user"]
        profile = {
            "handle": u.get("screen_name"),
            "name": u.get("name"),
            "description": u.get("description", ""),
            "followers": u.get("followers"),
            "following": u.get("following"),
            "posts": u.get("tweets"),
            "url": u.get("url"),
        }
    except ChannelError as e:
        profile_error = str(e)

    trends = []
    trends_error = None
    try:
        data = fetch("/2/trends")
        trends = [
            {"name": t.get("name"), "context": t.get("context")}
            for t in data.get("trends", [])
        ][:10]
    except ChannelError as e:
        trends_error = str(e)

    result = {
        "content": {
            "text": status["text"],
            "article": status["article"],
            "photos": status["photos"],
            "videos": status["videos"],
            "url": status["url"],
            "created_at": status["created_at"],
        },
        "metrics": {
            k: status[k]
            for k in ("likes", "reposts", "replies", "quotes", "bookmarks", "views")
        },
        "author": {"handle": status["author"], "name": status["author_name"]},
        "author_profile": profile,
        "author_profile_error": profile_error,
        "comments": comments,
        "trending": trends,
        "trending_error": trends_error,
    }

    md = [format_status(status)]
    if status["article"]:
        md += ["", f"## 文章：{status['article']['title'] or ''}"]
        md.append(status["article"]["text"] or status["article"]["preview"] or "(正文未取到)")
    md += ["", "## 作者资料"]
    if profile:
        md.append(
            f"{profile['name']} (@{profile['handle']}) "
            f"followers={profile['followers']} following={profile['following']} posts={profile['posts']}\n"
            f"{profile['description']}"
        )
    else:
        md.append(f"(资料通道失败：{profile_error})")
    md += ["", f"## 评论 ({len(comments)})"]
    md += ["\n\n".join(format_status(c) for c in comments) or "(无)"]
    md += ["", "## 当前趋势"]
    if trends:
        md += ["\n".join(f"- {t['name']} ({t['context']})" for t in trends)]
    else:
        md.append(f"(趋势通道失败：{trends_error})")
    return result, "\n".join(md)


def cmd_search(args):
    # FxEmbed search is a shallow index and frequently 503s upstream;
    # surface that honestly instead of pretending to be a full search.
    data = fetch("/2/search", {"q": args.query, "count": args.count})
    posts = [normalize_status(p) for p in data.get("results", [])]
    md = "\n\n".join(format_status(p) for p in posts) or "(no results)"
    return {"query": args.query, "posts": posts}, md


def main(argv=None):
    parser = argparse.ArgumentParser(prog="xreader", description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="output JSON instead of Markdown")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("read", help="read one post by URL or id")
    p.add_argument("target")
    p.set_defaults(func=cmd_read)

    p = sub.add_parser("replies", help="read a post and its replies")
    p.add_argument("target")
    p.add_argument("--count", type=int, default=20)
    p.set_defaults(func=cmd_replies)

    p = sub.add_parser("timeline", help="a user's recent posts")
    p.add_argument("target", help="handle or profile URL")
    p.add_argument("--count", type=int, default=20)
    p.set_defaults(func=cmd_timeline)

    p = sub.add_parser("user", help="a user's profile")
    p.add_argument("target", help="handle or profile URL")
    p.set_defaults(func=cmd_user)

    p = sub.add_parser("trending", help="current trending topics")
    p.add_argument("--count", type=int, default=20)
    p.set_defaults(func=cmd_trending)

    p = sub.add_parser(
        "inspect",
        help="one link -> content, metrics, author, profile, comments, trending",
    )
    p.add_argument("target")
    p.add_argument("--count", type=int, default=20, help="comments to fetch")
    p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("search", help="keyword search (shallow index, may 503)")
    p.add_argument("query")
    p.add_argument("--count", type=int, default=10)
    p.set_defaults(func=cmd_search)

    args = parser.parse_args(argv)
    try:
        result, markdown = args.func(args)
    except (ChannelError, ValueError) as e:
        print(f"[x-reader] channel=fxembed error: {e}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(markdown)
        print("\n[x-reader] channel=fxembed (public content, snapshot at fetch time)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
