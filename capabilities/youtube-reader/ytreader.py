#!/usr/bin/env python3
"""youtube-reader: fetch YouTube video, channel, metrics and comments.

Channel: yt-dlp (no API key, no login for public videos). yt-dlp is
located via $YT_DLP, ~/workspace/bin/yt-dlp, then PATH.

Commands:
  inspect <url> [--comments N]   metadata + channel + metrics + comments
  info <url>                     metadata + channel + metrics only
  comments <url> [--count N]     top comments
  download <url> [--out DIR] [--format FMT]   download the video file

Default output Markdown; --json for structured data. Public content only.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys


class ChannelError(Exception):
    pass


def find_ytdlp():
    candidates = [
        os.environ.get("YT_DLP"),
        os.path.expanduser("~/workspace/bin/yt-dlp"),
        shutil.which("yt-dlp"),
    ]
    for c in candidates:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    raise ChannelError("yt-dlp not found (set $YT_DLP or install yt-dlp)")


def run_ytdlp(args, timeout=300):
    cmd = [find_ytdlp(), "--no-warnings"] + args
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise ChannelError(f"yt-dlp timed out after {timeout}s")
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout).strip().splitlines()
        raise ChannelError("yt-dlp failed: " + (tail[-1] if tail else "unknown error"))
    return proc.stdout


def fetch_metadata(url, comments=0):
    args = ["--dump-json"]
    if comments > 0:
        args += [
            "--write-comments",
            "--extractor-args",
            f"youtube:max_comments={comments},{comments},0,0",
        ]
    args.append(url)
    out = run_ytdlp(args)
    try:
        data = json.loads(out)
    except ValueError:
        raise ChannelError("yt-dlp returned non-JSON metadata")
    if comments > 0:
        # With --write-comments, yt-dlp overwrites comment_count with the
        # fetched count; one plain fetch restores the platform total.
        plain = json.loads(run_ytdlp(["--dump-json", url]))
        data["comment_count"] = plain.get("comment_count")
    return data


def normalize(d, comments=0):
    result = {
        "video": {
            "id": d.get("id"),
            "title": d.get("title"),
            "url": d.get("webpage_url"),
            "duration_seconds": d.get("duration"),
            "upload_date": d.get("upload_date"),
            "description": d.get("description", ""),
            "thumbnail": d.get("thumbnail"),
        },
        "metrics": {
            "views": d.get("view_count"),
            "likes": d.get("like_count"),
            "comments": d.get("comment_count"),
        },
        "channel": {
            "name": d.get("channel") or d.get("uploader"),
            "id": d.get("channel_id"),
            "url": d.get("channel_url") or d.get("uploader_url"),
            "followers": d.get("channel_follower_count"),
        },
    }
    if comments > 0:
        result["comments"] = [
            {
                "author": c.get("author"),
                "text": c.get("text", ""),
                "likes": c.get("like_count"),
                "is_pinned": c.get("is_pinned", False),
            }
            for c in (d.get("comments") or [])
        ]
    return result


def format_result(r):
    v, m, ch = r["video"], r["metrics"], r["channel"]
    lines = [
        f"### {v['title']}",
        f"URL: {v['url']}",
        f"duration={v['duration_seconds']}s upload_date={v['upload_date']}",
        f"views={m['views']} likes={m['likes']} comments={m['comments']}",
        "",
        "## 作者频道",
        f"{ch['name']} followers={ch['followers']}",
        f"{ch['url']}",
        "",
        "## 简介",
        v["description"] or "(无)",
    ]
    if "comments" in r:
        lines += ["", f"## 评论 ({len(r['comments'])})"]
        for c in r["comments"]:
            pin = " [置顶]" if c["is_pinned"] else ""
            text = " ".join(c["text"].split())
            lines.append(f"- {c['author']}{pin} (likes={c['likes']}): {text}")
    return "\n".join(lines)


def cmd_inspect(args):
    d = fetch_metadata(args.url, comments=args.comments)
    r = normalize(d, comments=args.comments)
    return r, format_result(r)


def cmd_info(args):
    d = fetch_metadata(args.url, comments=0)
    r = normalize(d, comments=0)
    return r, format_result(r)


def cmd_comments(args):
    d = fetch_metadata(args.url, comments=args.count)
    r = normalize(d, comments=args.count)
    only = {"video": r["video"], "comments": r["comments"]}
    md = "\n".join(
        f"- {c['author']} (likes={c['likes']}): {' '.join(c['text'].split())}"
        for c in r["comments"]
    )
    return only, md or "(无评论)"


def cmd_download(args):
    os.makedirs(args.out, exist_ok=True)
    template = os.path.join(args.out, "%(id)s.%(ext)s")
    out = run_ytdlp(
        [
            "-f",
            args.format,
            "--merge-output-format",
            "mp4",
            "-o",
            template,
            "--print",
            "after_move:filepath",
            args.url,
        ],
        timeout=1800,
    )
    path = out.strip().splitlines()[-1] if out.strip() else None
    if not path or not os.path.isfile(path):
        raise ChannelError("download finished but file not found")
    size = os.path.getsize(path)
    result = {"file": os.path.abspath(path), "bytes": size}
    return result, f"已下载：{result['file']}（{size / 1e6:.1f} MB）"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ytreader", description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="output JSON instead of Markdown")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("inspect", help="metadata + channel + metrics + comments")
    p.add_argument("url")
    p.add_argument("--comments", type=int, default=20)
    p.set_defaults(func=cmd_inspect)

    p = sub.add_parser("info", help="metadata + channel + metrics")
    p.add_argument("url")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("comments", help="top comments")
    p.add_argument("url")
    p.add_argument("--count", type=int, default=20)
    p.set_defaults(func=cmd_comments)

    p = sub.add_parser("download", help="download the video file")
    p.add_argument("url")
    p.add_argument("--out", default=".", help="output directory")
    p.add_argument(
        "--format",
        default="bv*[height<=1080]+ba/b[height<=1080]",
        help="yt-dlp format selector (default: up to 1080p)",
    )
    p.set_defaults(func=cmd_download)

    args = parser.parse_args(argv)
    try:
        result, markdown = args.func(args)
    except ChannelError as e:
        print(f"[youtube-reader] channel=yt-dlp error: {e}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(markdown)
        print("\n[youtube-reader] channel=yt-dlp (public content, snapshot at fetch time)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
