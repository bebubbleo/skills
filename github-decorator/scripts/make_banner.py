#!/usr/bin/env python3
"""Generate an SVG README banner in a named style preset.

Usage:
  make_banner.py --list-styles
  make_banner.py --style dark-tech --title skills --tagline "..." --out assets/banner.svg

Each preset bundles banner layout/colors AND the matching shields.io badge
style, so cover and badges look like one set. Pure stdlib.
"""
import argparse
import html
import sys
from pathlib import Path

FONT = "'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "'JetBrains Mono', 'SF Mono', Consolas, monospace"

STYLES = {
    "minimal": {
        "label": "极简白", "badge_style": "flat-square",
        "desc": "白底黑字、细线点缀。适合库/工具/文档型项目，耐看不过时。",
        "bg": "#ffffff", "bg2": "#f6f8fa", "fg": "#1f2328", "sub": "#59636e",
        "accent": "#1f2328", "layout": "line",
    },
    "dark-tech": {
        "label": "深色科技", "badge_style": "flat-square",
        "desc": "黑底 + 高饱和强调色圆环。适合开发者工具、AI、基础设施。",
        "bg": "#0d1117", "bg2": "#161b22", "fg": "#ffffff", "sub": "#c9d1d9",
        "accent": "#f97316", "layout": "ring",
    },
    "gradient": {
        "label": "渐变潮流", "badge_style": "for-the-badge",
        "desc": "紫蓝渐变大字。适合面向大众的产品、前端、创意工具。",
        "bg": "#6366f1", "bg2": "#a855f7", "fg": "#ffffff", "sub": "#e0e7ff",
        "accent": "#ffffff", "layout": "center",
    },
    "terminal": {
        "label": "终端黑客", "badge_style": "flat-square",
        "desc": "黑底绿字等宽字体、$ 提示符。适合 CLI、系统工具、安全类项目。",
        "bg": "#0a0a0a", "bg2": "#111111", "fg": "#33ff66", "sub": "#1f9d4d",
        "accent": "#33ff66", "layout": "terminal",
    },
    "playful": {
        "label": "活泼彩色", "badge_style": "plastic",
        "desc": "明黄底 + 粉色色块。适合游戏、教育、面向新手的项目。",
        "bg": "#facc15", "bg2": "#fde047", "fg": "#1f2328", "sub": "#57534e",
        "accent": "#ec4899", "layout": "blobs",
    },
    "corporate": {
        "label": "商务稳重", "badge_style": "flat",
        "desc": "藏青 + 白、左侧色条。适合企业级、金融、To B 项目。",
        "bg": "#0f2a4a", "bg2": "#14365e", "fg": "#ffffff", "sub": "#b8c7db",
        "accent": "#38bdf8", "layout": "bar",
    },
}


def _decoration(s: dict) -> str:
    layout, accent = s["layout"], s["accent"]
    if layout == "ring":
        return (f'<circle cx="1080" cy="60" r="180" fill="none" stroke="{accent}" stroke-width="3" opacity="0.35"/>'
                f'<circle cx="1150" cy="280" r="110" fill="none" stroke="{accent}" stroke-width="3" opacity="0.25"/>'
                f'<circle cx="120" cy="160" r="46" fill="none" stroke="{accent}" stroke-width="10"/>'
                f'<circle cx="120" cy="160" r="14" fill="{accent}"/>')
    if layout == "line":
        return f'<rect x="96" y="226" width="120" height="6" fill="{accent}"/>'
    if layout == "blobs":
        return (f'<circle cx="1120" cy="40" r="130" fill="{accent}" opacity="0.55"/>'
                f'<circle cx="1010" cy="300" r="80" fill="{accent}" opacity="0.35"/>'
                f'<circle cx="120" cy="90" r="34" fill="{accent}"/>')
    if layout == "bar":
        return f'<rect x="0" y="0" width="18" height="320" fill="{accent}"/>'
    return ""


def make_banner(title: str, tagline: str, style: str = "dark-tech",
                accent: str | None = None) -> str:
    s = dict(STYLES[style])
    if accent:
        s["accent"] = accent
    title_e, tag_e = html.escape(title), html.escape(tagline)
    if s["layout"] == "center":
        text = (f'<text x="640" y="158" text-anchor="middle" font-family="{FONT}" '
                f'font-size="84" font-weight="800" fill="{s["fg"]}">{title_e}</text>'
                f'<text x="640" y="222" text-anchor="middle" font-family="{FONT}" '
                f'font-size="30" fill="{s["sub"]}">{tag_e}</text>')
    elif s["layout"] == "terminal":
        text = (f'<text x="96" y="148" font-family="{MONO}" font-size="64" '
                f'font-weight="700" fill="{s["fg"]}">$ {title_e}<tspan fill="{s["accent"]}">_</tspan></text>'
                f'<text x="100" y="212" font-family="{MONO}" font-size="28" '
                f'fill="{s["sub"]}"># {tag_e}</text>')
    else:
        x = 210 if s["layout"] == "ring" else 96
        text = (f'<text x="{x}" y="152" font-family="{FONT}" font-size="72" '
                f'font-weight="700" fill="{s["fg"]}">{title_e}</text>'
                f'<text x="{x + 4}" y="212" font-family="{FONT}" font-size="30" '
                f'fill="{s["sub"]}">{tag_e}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{s['bg']}"/>
      <stop offset="1" stop-color="{s['bg2']}"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="320" fill="url(#bg)"/>
  {_decoration(s)}
  {text}
</svg>
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list-styles", action="store_true")
    ap.add_argument("--style", default="dark-tech", choices=sorted(STYLES))
    ap.add_argument("--title")
    ap.add_argument("--tagline", default="")
    ap.add_argument("--accent", help="override accent color, e.g. #f97316")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.list_styles:
        for name, s in STYLES.items():
            print(f"{name:12} {s['label']}  badge={s['badge_style']}  {s['desc']}")
        return 0
    if not args.title or not args.out:
        ap.error("--title and --out are required unless --list-styles")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(make_banner(args.title, args.tagline, args.style, args.accent),
                   encoding="utf-8")
    print(f"wrote {out} (style={args.style}, badge style: {STYLES[args.style]['badge_style']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
