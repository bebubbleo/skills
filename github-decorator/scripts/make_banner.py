#!/usr/bin/env python3
"""Generate an SVG README banner (title + tagline + accent ring).

Usage: make_banner.py --title skills --tagline "一句话定位" --out assets/banner.svg
Pure stdlib; the SVG renders natively on GitHub.
"""
import argparse
import html
import sys
from pathlib import Path

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg}"/>
      <stop offset="1" stop-color="{bg2}"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="320" fill="url(#bg)"/>
  <circle cx="1080" cy="60" r="180" fill="none" stroke="{accent}" stroke-width="3" opacity="0.35"/>
  <circle cx="1150" cy="280" r="110" fill="none" stroke="{accent}" stroke-width="3" opacity="0.25"/>
  <circle cx="120" cy="160" r="46" fill="none" stroke="{accent}" stroke-width="10"/>
  <circle cx="120" cy="160" r="14" fill="{accent}"/>
  <text x="210" y="152" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
        font-size="72" font-weight="700" fill="#ffffff">{title}</text>
  <text x="214" y="212" font-family="'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
        font-size="30" fill="#c9d1d9">{tagline}</text>
</svg>
"""


def make_banner(title: str, tagline: str, bg: str, bg2: str, accent: str) -> str:
    return TEMPLATE.format(title=html.escape(title), tagline=html.escape(tagline),
                           bg=bg, bg2=bg2, accent=accent)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--title", required=True)
    ap.add_argument("--tagline", default="")
    ap.add_argument("--bg", default="#0d1117")
    ap.add_argument("--bg2", default="#161b22")
    ap.add_argument("--accent", default="#f97316")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(make_banner(args.title, args.tagline, args.bg, args.bg2, args.accent),
                   encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
