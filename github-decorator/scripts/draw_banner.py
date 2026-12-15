#!/usr/bin/env python3
"""Draw a README banner with code (SVG illustration, not a screenshot).

Two independent dimensions, mix freely:
  --layout   iso | orbit | glass | waves | bauhaus | aurora | topo | pixels
  --palette  orange | ink | forest | sunset | grape | mono | candy | night

Usage:
  draw_banner.py --list
  draw_banner.py --layout iso --palette orange --title skills \
      --tagline "自包含的 Agent 技能 · 能程序化的，先落程序" \
      --items "x-reader,youtube-reader,github-decorator" \
      --out assets/banner.svg [--png assets/banner.png]

SVG is the source of truth (GitHub renders it natively); --png additionally
screenshots it with headless Chromium at 2x.
"""
import argparse
import html
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

W, H = 1280, 320
FONT = "'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif"
MONO = "'JetBrains Mono','SF Mono',Consolas,monospace"

PALETTES = {
    #          bg        bg2       fg        sub       accent    accent2   soft
    "orange": ("#ffffff", "#fff7ed", "#1f2328", "#59636e", "#f97316", "#1f2937", "#fed7aa"),
    "ink":    ("#ffffff", "#eff6ff", "#0f172a", "#64748b", "#2563eb", "#0ea5e9", "#bfdbfe"),
    "forest": ("#ffffff", "#f0fdf4", "#14532d", "#5b7a66", "#16a34a", "#84cc16", "#bbf7d0"),
    "sunset": ("#fff7ed", "#fdf2f8", "#431407", "#9a6a5a", "#ea580c", "#ec4899", "#fbcfe8"),
    "grape":  ("#ffffff", "#f5f3ff", "#2e1065", "#6d6390", "#7c3aed", "#db2777", "#ddd6fe"),
    "mono":   ("#ffffff", "#f9fafb", "#111827", "#6b7280", "#111827", "#9ca3af", "#e5e7eb"),
    "candy":  ("#fffbeb", "#fdf2f8", "#831843", "#9d6b7f", "#ec4899", "#f59e0b", "#fde68a"),
    "night":  ("#0d1117", "#161b22", "#f0f6fc", "#8b949e", "#f97316", "#38bdf8", "#30363d"),
}


class P:
    def __init__(self, name):
        (self.bg, self.bg2, self.fg, self.sub,
         self.accent, self.accent2, self.soft) = PALETTES[name]


def title_block(p: P, title: str, tagline: str) -> str:
    parts = [s.strip() for s in tagline.split("·") if s.strip()]
    lines = "".join(
        f'<text x="76" y="{202 + i * 40}" font-family="{FONT}" font-size="28" '
        f'fill="{p.sub}">{html.escape(s)}</text>' for i, s in enumerate(parts[:2]))
    return (f'<text x="72" y="150" font-family="{FONT}" font-size="76" '
            f'font-weight="700" fill="{p.fg}">{html.escape(title)}</text>'
            + lines
            + f'<rect x="76" y="268" width="120" height="6" fill="{p.accent}"/>')


def shade(hex_color: str, f: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(min(255, int(c * f)) for c in (r, g, b))


def iso_cube(cx, cy, s, base):
    h = s * 0.58
    top = f"{cx},{cy-h} {cx+s},{cy-h/2} {cx},{cy} {cx-s},{cy-h/2}"
    left = f"{cx-s},{cy-h/2} {cx},{cy} {cx},{cy+h} {cx-s},{cy+h/2}"
    right = f"{cx},{cy} {cx+s},{cy-h/2} {cx+s},{cy+h/2} {cx},{cy+h}"
    return (f'<polygon points="{left}" fill="{shade(base, .82)}"/>'
            f'<polygon points="{right}" fill="{shade(base, .66)}"/>'
            f'<polygon points="{top}" fill="{shade(base, 1.28)}"/>')


def layout_iso(p, items, rng):
    pos = [(880, 210, 64), (1010, 180, 52), (1120, 220, 72), (950, 120, 40),
           (1080, 110, 36), (820, 140, 34), (1180, 140, 44), (1010, 250, 46),
           (900, 270, 38)]
    bases = [p.accent, p.accent2, p.soft, "#ffffff" if p.bg == "#ffffff" else p.soft]
    cubes = "".join(iso_cube(x, y, s, bases[i % len(bases)])
                    for i, (x, y, s) in enumerate(pos))
    rings = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" '
                    f'stroke="{p.accent}" stroke-width="3" opacity=".65"/>'
                    for x, y, r in [(790, 70, 18), (1210, 60, 26), (760, 260, 14)])
    return cubes + rings


def layout_orbit(p, items, rng):
    cx, cy = 980, 160
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2" fill="{p.soft}"/>'
                   for x in range(660, 1280, 30) for y in range(20, 320, 30))
    orbits = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r*0.62:.0f}" '
                     f'fill="none" stroke="{p.soft}" stroke-width="1.5" '
                     f'stroke-dasharray="4 6"/>' for r in (120, 185))
    nodes = []
    labels = [it.split("-")[0][:2] for it in items[:3]] or ["a", "b", "c"]
    specs = [(120, -40), (120, 60), (120, 160), (185, -110), (185, 10), (185, 120)]
    for i, (r, ang) in enumerate(specs):
        x = cx + r * math.cos(math.radians(ang))
        y = cy + r * 0.62 * math.sin(math.radians(ang))
        main = i < 3
        nodes.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" '
                     f'stroke="{p.soft}" stroke-width="1.5"/>')
        nodes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{26 if main else 10}" '
                     f'fill="{p.accent if main else p.accent2}"/>')
        if main:
            nodes.append(f'<text x="{x:.0f}" y="{y+6:.0f}" text-anchor="middle" '
                         f'font-family="{MONO}" font-size="16" font-weight="700" '
                         f'fill="#ffffff">{html.escape(labels[i])}</text>')
    center = (f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{p.accent}" stroke-width="10"/>'
              f'<circle cx="{cx}" cy="{cy}" r="13" fill="{p.accent}"/>')
    return dots + orbits + "".join(nodes) + center


def layout_glass(p, items, rng):
    glow = (f'<circle cx="1150" cy="40" r="150" fill="{p.accent}" opacity="0.16"/>'
            f'<circle cx="820" cy="300" r="120" fill="{p.accent}" opacity="0.12"/>'
            f'<circle cx="1020" cy="160" r="90" fill="{p.accent2}" opacity="0.10"/>')
    cards = []
    spots = [(740, 56, -6), (905, 132, 4), (1050, 44, -3)]
    for i, (x, y, rot) in enumerate(spots):
        label = items[i] if i < len(items) else f"skill-{i+1}"
        cards.append(f'''<g transform="rotate({rot} {x+110} {y+55})">
<rect x="{x}" y="{y}" width="224" height="110" rx="16" fill="#ffffff" opacity="0.9"/>
<circle cx="{x+34}" cy="{y+36}" r="14" fill="none" stroke="{p.accent}" stroke-width="5"/>
<text x="{x+24}" y="{y+80}" font-family="{MONO}" font-size="18" font-weight="700" fill="#1f2328">{html.escape(label)}</text>
<rect x="{x+24}" y="{y+92}" width="90" height="7" rx="3.5" fill="{p.soft}"/></g>''')
    return glow + "".join(cards)


def layout_waves(p, items, rng):
    paths = []
    for i, (amp, y0, color, op) in enumerate([
            (46, 210, p.accent, .9), (38, 240, p.accent2, .55), (30, 268, p.soft, .8)]):
        pts = []
        for x in range(620, 1281, 20):
            y = y0 + amp * math.sin((x - 620) / 130 + i * 1.3)
            pts.append(f"{x},{y:.0f}")
        paths.append(f'<polyline points="{" ".join(pts)}" fill="none" '
                     f'stroke="{color}" stroke-width="5" stroke-linecap="round" opacity="{op}"/>')
    bubbles = "".join(
        f'<circle cx="{rng.randint(680,1240)}" cy="{rng.randint(30,170)}" '
        f'r="{rng.randint(4,16)}" fill="none" stroke="{p.accent}" '
        f'stroke-width="2.5" opacity="{rng.uniform(.3,.8):.2f}"/>'
        for _ in range(14))
    return bubbles + "".join(paths)


def layout_bauhaus(p, items, rng):
    shapes = [
        f'<circle cx="860" cy="110" r="72" fill="{p.accent}"/>',
        f'<path d="M 1010 182 A 72 72 0 0 1 1154 182 Z" fill="{p.accent2}"/>',
        f'<rect x="1080" y="196" width="110" height="110" fill="{p.soft}"/>',
        f'<polygon points="760,300 830,190 900,300" fill="{p.accent2}" opacity=".85"/>',
        f'<circle cx="1180" cy="80" r="34" fill="none" stroke="{p.fg}" stroke-width="8"/>',
        f'<rect x="700" y="60" width="16" height="120" fill="{p.fg}"/>',
        f'<circle cx="980" cy="262" r="26" fill="{p.accent}"/>',
    ]
    return "".join(shapes)


def layout_aurora(p, items, rng):
    bands = []
    for i, (color, op, y0) in enumerate([(p.accent, .5, 90), (p.accent2, .45, 150),
                                         (p.soft, .6, 210)]):
        pts_top, pts_bot = [], []
        for x in range(600, 1281, 24):
            y = y0 + 42 * math.sin(x / 170 + i * 1.7)
            pts_top.append(f"{x},{y:.0f}")
            pts_bot.append(f"{x},{y+64:.0f}")
        bands.append(f'<polygon points="{" ".join(pts_top + pts_bot[::-1])}" '
                     f'fill="{color}" opacity="{op}"/>')
    stars = "".join(f'<circle cx="{rng.randint(640,1260)}" cy="{rng.randint(16,300)}" '
                    f'r="{rng.uniform(1,2.6):.1f}" fill="{p.fg}" opacity="{rng.uniform(.25,.7):.2f}"/>'
                    for _ in range(46))
    return "".join(bands) + stars


def layout_topo(p, items, rng):
    rings = []
    for cx, cy in [(1010, 150), (1180, 270)]:
        for r in range(24, 200, 26):
            rings.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
                         f'stroke="{p.accent if r % 52 == 24 else p.soft}" '
                         f'stroke-width="2" opacity=".75"/>')
    return "".join(rings)


def layout_pixels(p, items, rng):
    cells = []
    colors = [p.accent, p.accent2, p.soft, p.fg]
    for gx in range(700, 1260, 34):
        for gy in range(26, 300, 34):
            if rng.random() < 0.42:
                c = colors[rng.randrange(len(colors))]
                op = rng.uniform(.25, 1)
                cells.append(f'<rect x="{gx}" y="{gy}" width="26" height="26" rx="6" '
                             f'fill="{c}" opacity="{op:.2f}"/>')
    return "".join(cells)



# Pixel mascot: sprite as code. Each char = one pixel, palette-mapped.
SPRITE = [
    "......KKKK......",
    ".....KAAAAK.....",
    "....KAAAAAAK....",
    "...KAAKAAKAAK...",
    "...KAAAAAAAAK...",
    "...KAABBBBAK....",
    "....KAAAAAAK....",
    "..KKKAAAAAAKKK..",
    ".KAAKAAAAAAKAAK.",
    ".KAAKABBBBAKAAK.",
    "..KKKAAAAAAKKK..",
    "....KAAKKAAK....",
    "....KAAK.KAAK...",
    "...KKK...KKK....",
]


def layout_pixel(p, items, rng):
    cell = 17
    ox, oy = 900, 40
    colors = {"K": p.fg, "A": p.accent, "B": "#ffffff"}
    px = []
    for row_i, row in enumerate(SPRITE):
        for col_i, ch in enumerate(row):
            if ch in colors:
                px.append(f'<rect x="{ox + col_i * cell}" y="{oy + row_i * cell}" '
                          f'width="{cell}" height="{cell}" fill="{colors[ch]}"/>')
    stars = "".join(
        f'<rect x="{rng.randint(680,1240)}" y="{rng.randint(20,290)}" '
        f'width="{rng.choice([6,9,12])}" height="{rng.choice([6,9,12])}" '
        f'fill="{p.accent if rng.random() < .4 else p.soft}"/>'
        for _ in range(26))
    ground = "".join(
        f'<rect x="{700 + i * 34}" y="292" width="26" height="8" '
        f'fill="{p.soft if i % 2 else p.accent}" opacity=".8"/>'
        for i in range(16))
    bubble = ""
    if items:
        bubble = (f'<rect x="706" y="52" width="{26 + len(items[0]) * 11}" height="42" rx="12" '
                  f'fill="{p.fg}"/>'
                  f'<polygon points="760,94 776,94 766,112" fill="{p.fg}"/>'
                  f'<text x="720" y="80" font-family="{MONO}" font-size="17" '
                  f'fill="{p.bg}">{html.escape(items[0])}</text>')
    return stars + "".join(px) + ground + bubble


LAYOUTS = {"iso": layout_iso, "orbit": layout_orbit, "glass": layout_glass,
           "waves": layout_waves, "bauhaus": layout_bauhaus,
           "aurora": layout_aurora, "topo": layout_topo, "pixels": layout_pixels,
           "pixel-mascot": layout_pixel}


def draw(title, tagline, layout, palette, items, seed=7):
    p = P(palette)
    rng = random.Random(seed)
    art = LAYOUTS[layout](p, items, rng)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{p.bg}"/><stop offset="1" stop-color="{p.bg2}"/>
</linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{art}
{title_block(p, title, tagline)}
</svg>'''


def find_chrome():
    for cand in (os.environ.get("CHROME"), shutil.which("chromium"),
                 shutil.which("google-chrome")):
        if cand:
            return cand
    hits = sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome"),
                  reverse=True)
    return str(hits[0]) if hits else None


def to_png(svg: str, out: Path):
    chrome = find_chrome()
    if not chrome:
        raise SystemExit("error: no Chromium found for --png (set $CHROME)")
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<style>*{margin:0}svg{width:1280px;height:320px;display:block}</style>'
            f'</head><body>{svg}</body></html>')
    with tempfile.TemporaryDirectory() as d:
        hp = Path(d) / "b.html"
        hp.write_text(page, encoding="utf-8")
        r = subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox",
                            "--hide-scrollbars", "--force-device-scale-factor=2",
                            "--window-size=1280,320",
                            f"--screenshot={out.resolve()}", hp.as_uri()],
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0 or not out.exists():
            raise SystemExit(f"error: screenshot failed: {r.stderr[-300:]}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--layout", default="iso", choices=sorted(LAYOUTS))
    ap.add_argument("--palette", default="orange", choices=sorted(PALETTES))
    ap.add_argument("--title", default="skills")
    ap.add_argument("--tagline", default="")
    ap.add_argument("--items", default="", help="comma-separated labels (orbit/glass)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out")
    ap.add_argument("--png")
    args = ap.parse_args()
    if args.list:
        print("layouts:", ", ".join(sorted(LAYOUTS)))
        print("palettes:", ", ".join(sorted(PALETTES)))
        return 0
    items = [s.strip() for s in args.items.split(",") if s.strip()]
    svg = draw(args.title, args.tagline, args.layout, args.palette, items, args.seed)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(svg, encoding="utf-8")
        print(f"wrote {out}")
    if args.png:
        png = Path(args.png)
        png.parent.mkdir(parents=True, exist_ok=True)
        to_png(svg, png)
        print(f"wrote {png}")
    if not args.out and not args.png:
        print(svg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
