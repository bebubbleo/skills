#!/usr/bin/env python3
"""Render a code snippet as a polished image (Carbon / ray.so style).

Usage:
  code_image.py --list-themes
  code_image.py --theme dracula --bg sunset --title xreader.py \
      --code-file snippet.py --out assets/code.png
  echo 'print("hi")' | code_image.py --out assets/code.png

Renders HTML (syntax highlight + window chrome + gradient backdrop + shadow)
and screenshots it with headless Chromium (found via $CHROME, PATH, or the
Playwright cache). Pure stdlib otherwise.
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

THEMES = {
    "dracula": {"bg": "#282a36", "fg": "#f8f8f2", "keyword": "#ff79c6",
                "string": "#f1fa8c", "comment": "#6272a4", "number": "#bd93f9",
                "func": "#50fa7b", "plain": "#f8f8f2"},
    "monokai": {"bg": "#272822", "fg": "#f8f8f2", "keyword": "#f92672",
                "string": "#e6db74", "comment": "#75715e", "number": "#ae81ff",
                "func": "#a6e22e", "plain": "#f8f8f2"},
    "github-dark": {"bg": "#0d1117", "fg": "#e6edf3", "keyword": "#ff7b72",
                    "string": "#a5d6ff", "comment": "#8b949e", "number": "#79c0ff",
                    "func": "#d2a8ff", "plain": "#e6edf3"},
    "nord": {"bg": "#2e3440", "fg": "#d8dee9", "keyword": "#81a1c1",
             "string": "#a3be8c", "comment": "#616e88", "number": "#b48ead",
             "func": "#88c0d0", "plain": "#d8dee9"},
    "one-dark": {"bg": "#282c34", "fg": "#abb2bf", "keyword": "#c678dd",
                 "string": "#98c379", "comment": "#5c6370", "number": "#d19a66",
                 "func": "#61afef", "plain": "#abb2bf"},
    "github-light": {"bg": "#ffffff", "fg": "#1f2328", "keyword": "#cf222e",
                     "string": "#0a3069", "comment": "#59636e", "number": "#0550ae",
                     "func": "#8250df", "plain": "#1f2328"},
}

BACKGROUNDS = {
    "sunset": "linear-gradient(135deg,#f97316,#ec4899)",
    "ocean": "linear-gradient(135deg,#0ea5e9,#6366f1)",
    "mint": "linear-gradient(135deg,#34d399,#0ea5e9)",
    "grape": "linear-gradient(135deg,#a855f7,#6366f1)",
    "peach": "linear-gradient(135deg,#fde68a,#fca5a5)",
    "mono": "linear-gradient(135deg,#e5e7eb,#f9fafb)",
    "none": "transparent",
}

KEYWORDS = {
    "def", "return", "import", "from", "class", "if", "else", "elif", "for",
    "while", "try", "except", "with", "as", "lambda", "None", "True", "False",
    "function", "const", "let", "var", "await", "async", "new", "echo",
    "npx", "python3", "pip", "npm", "git", "cd",
}

TOKEN_RE = re.compile(
    r"(?P<comment>\#.*$|//.*$)"
    r"|(?P<string>'[^']*'|\"[^\"]*\")"
    r"|(?P<number>\b\d[\d_]*\.?\d*\b)"
    r"|(?P<word>[A-Za-z_][\w-]*)"
    r"|(?P<other>.)",
    re.M,
)


def highlight(code: str, theme: dict) -> str:
    out = []
    for line in code.splitlines():
        parts, pos = [], 0
        for m in TOKEN_RE.finditer(line):
            kind = m.lastgroup
            text = html.escape(m.group())
            if kind == "word" and m.group() in KEYWORDS:
                kind = "keyword"
            elif kind == "word" and line[m.end():m.end() + 1] == "(":
                kind = "func"
            elif kind in ("other", "word"):
                kind = "plain"
            parts.append(f'<span style="color:{theme[kind]}">{text}</span>')
        out.append("".join(parts) or "&nbsp;")
    return "\n".join(out)


def render_html(code: str, theme_name: str, bg_name: str, title: str,
                width: int, padding: int) -> str:
    t = THEMES[theme_name]
    dots = "".join(f'<span style="width:13px;height:13px;border-radius:50%;background:{c};display:inline-block"></span>'
                   for c in ("#ff5f57", "#febc2e", "#28c840"))
    title_html = (f'<span style="margin-left:14px;color:{t["comment"]};'
                  f'font:500 14px ui-monospace,Menlo,Consolas,monospace">{html.escape(title)}</span>'
                  if title else "")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}
body{{width:{width}px;background:{BACKGROUNDS[bg_name]};padding:{padding}px;
font-family:ui-monospace,'JetBrains Mono',Menlo,Consolas,monospace}}
.window{{background:{t['bg']};border-radius:14px;padding:20px 26px 26px;
box-shadow:0 24px 60px rgba(0,0,0,.35)}}
.bar{{display:flex;align-items:center;gap:8px;margin-bottom:18px}}
pre{{font-size:17px;line-height:1.65;color:{t['fg']};white-space:pre-wrap;word-break:break-all}}
</style></head><body>
<div class="window"><div class="bar">{dots}{title_html}</div>
<pre>{highlight(code, t)}</pre></div>
</body></html>"""


def find_chrome() -> str | None:
    for cand in (os.environ.get("CHROME"), shutil.which("chromium"),
                 shutil.which("chromium-browser"), shutil.which("google-chrome")):
        if cand:
            return cand
    cache = Path.home() / ".cache/ms-playwright"
    hits = sorted(cache.glob("chromium-*/chrome-linux64/chrome"), reverse=True)
    return str(hits[0]) if hits else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list-themes", action="store_true")
    ap.add_argument("--theme", default="dracula", choices=sorted(THEMES))
    ap.add_argument("--bg", default="sunset", choices=sorted(BACKGROUNDS))
    ap.add_argument("--title", default="")
    ap.add_argument("--code-file")
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--padding", type=int, default=56)
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.list_themes:
        print("themes:", ", ".join(sorted(THEMES)))
        print("backgrounds:", ", ".join(sorted(BACKGROUNDS)))
        return 0
    if not args.out:
        ap.error("--out is required")
    code = Path(args.code_file).read_text(encoding="utf-8") if args.code_file else sys.stdin.read()
    code = code.rstrip("\n")
    chrome = find_chrome()
    if not chrome:
        print("error: no Chromium found (set $CHROME)", file=sys.stderr)
        return 2
    page = render_html(code, args.theme, args.bg, args.title, args.width, args.padding)
    lines = code.count("\n") + 1
    height = args.padding * 2 + 20 + 31 + 26 + int(lines * 17 * 1.65) + 8
    with tempfile.TemporaryDirectory() as d:
        html_path = Path(d) / "code.html"
        html_path.write_text(page, encoding="utf-8")
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(
            [chrome, "--headless", "--disable-gpu", "--no-sandbox",
             "--hide-scrollbars", f"--window-size={args.width},{height}",
             f"--screenshot={out.resolve()}", html_path.as_uri()],
            capture_output=True, text=True, timeout=60)
        if r.returncode != 0 or not out.exists():
            print(f"error: screenshot failed: {r.stderr[-400:]}", file=sys.stderr)
            return 2
    print(f"wrote {out} (theme={args.theme}, bg={args.bg})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
