#!/usr/bin/env python3
"""Audit a GitHub README against the decorator checklist.

Usage: readme_audit.py <README.md> [--json]
Exit 0 always (report only); score = present checks / total.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CHECKS = [
    ("banner", "封面图（顶部图片）", lambda t: bool(re.search(r"!\[.*\]\(.*\.(svg|png|jpg|jpeg|gif|webp)", t[:1500], re.I))),
    ("badges", "徽章行（shields.io 等）", lambda t: "shields.io" in t or "badge" in t.lower()),
    ("tagline", "一句话定位（标题附近的短句）", lambda t: any(8 <= len(s.strip()) <= 120 for s in t.splitlines()[:15] if s.strip() and not s.startswith(("#", "!", "[", "<")))),
    ("demo", "演示（截图/GIF/示例输出）", lambda t: bool(re.search(r"!\[.*\]\(.*\.(png|gif|jpg|jpeg|webp)", t, re.I)) or "```" in t),
    ("features", "功能清单", lambda t: bool(re.search(r"(features|功能|特性)", t, re.I))),
    ("quickstart", "快速开始/安装", lambda t: bool(re.search(r"(quick ?start|getting started|install|安装|快速开始)", t, re.I))),
    ("code_block", "可复制的代码块", lambda t: t.count("```") >= 2),
    ("usage", "使用说明", lambda t: bool(re.search(r"(usage|使用|用法|commands|命令)", t, re.I))),
    ("license", "许可证", lambda t: bool(re.search(r"(\bMIT\b|\bApache\b|license|许可证)", t, re.I))),
    ("multilingual", "多语种切换链接", lambda t: bool(re.search(r"README\.[a-z]{2}(-[A-Z]{2})?\.md", t))),
]


def audit(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    results = [{"id": cid, "label": label, "present": bool(fn(text))} for cid, label, fn in CHECKS]
    score = sum(r["present"] for r in results)
    # broken relative links/images
    broken = []
    for target in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", text):
        if re.match(r"^(https?://|#|mailto:)", target):
            continue
        if not (path.parent / target.split("#")[0]).exists():
            broken.append(target)
    return {"file": str(path), "score": f"{score}/{len(CHECKS)}",
            "checks": results, "broken_links": broken}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("readme")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    path = Path(args.readme)
    if not path.exists():
        print(f"error: {path} not found", file=sys.stderr)
        return 2
    report = audit(path)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"README audit: {report['file']}  score {report['score']}")
        for c in report["checks"]:
            print(f"  {'✓' if c['present'] else '✗'} {c['label']}")
        for b in report["broken_links"]:
            print(f"  ! 链接/图片不存在: {b}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
