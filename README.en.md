![skills](assets/banner.svg)

<p align="center">
  <a href="https://github.com/bebubbleo/skills/stargazers"><img src="https://img.shields.io/github/stars/bebubbleo/skills?style=flat-square&color=f97316" alt="GitHub stars"></a>
  <img src="https://img.shields.io/badge/install-npx%20skills%20add-black?style=flat-square" alt="npx skills add">
  <img src="https://img.shields.io/badge/python-3%20stdlib-3776ab?style=flat-square" alt="Python 3 stdlib">
  <img src="https://img.shields.io/badge/dependencies-zero-brightgreen?style=flat-square" alt="zero dependencies">
</p>

<p align="center"><a href="README.md">简体中文</a> | <b>English</b></p>

**xia's self-contained agent skills. Each skill ships its own scripts, zero dependencies, installed on demand via the standard skills CLI — take only what you need.**

## Quick Start

```bash
npx skills add bebubbleo/skills                  # pick skills interactively
npx skills add bebubbleo/skills --skill x-reader # install just one
```

Your agent routes to the skill's scripts via its `SKILL.md`. Scripts also run standalone:

```bash
python3 x-reader/scripts/xreader.py inspect https://x.com/<user>/status/<id>
```

## Features

- 🧩 **Self-contained** — one directory per skill: `SKILL.md` + `scripts/` + tests
- ⚙️ **Program-first** — anything programmable becomes a program: deterministic, testable, zero token cost; skill text only routes and sets rules
- 🪶 **Zero dependencies** — Python 3 standard library; external tools (e.g. yt-dlp) are documented per skill and self-checked
- 🔌 **One contract** — Markdown by default, `--json` for structured output; failures exit non-zero and name the dead channel instead of fabricating results

## Skills

| Skill | What it does | Status |
| --- | --- | --- |
| [`x-reader`](x-reader/) | Read X without login: posts/articles in full, metrics, author profile, comments, timelines, trends | ✅ |
| [`youtube-reader`](youtube-reader/) | YouTube link in, video file + channel info + metrics + comments out | ✅ |
| [`github-decorator`](github-decorator/) | Decorate GitHub READMEs: banner, badges, multilingual, audit checklist | ✅ |
| Video rendering | HyperFrames HTML→MP4 | 🗓 planned |
| Podcast clipping | AutoClip wrapper | 🗓 planned |
| Social cards | guizang-social-card pipeline | 🗓 planned |
| Transcripts | yt-dlp + transcription pipeline | 🗓 planned |

## Usage

Each skill directory has its own `README.md` (usage) and `SKILL.md` (agent routing and boundaries).
Conventions: [`docs/conventions.md`](docs/conventions.md) · Backlog: [`docs/inventory.md`](docs/inventory.md)
