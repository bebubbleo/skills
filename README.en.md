![skills](assets/banner.svg)

<p align="center">
  <a href="https://github.com/bebubbleo/skills/stargazers"><img src="https://img.shields.io/github/stars/bebubbleo/skills?style=flat-square&color=f97316" alt="GitHub stars"></a>
  <img src="https://img.shields.io/badge/skills-3-1f2328?style=flat-square" alt="3 skills">
  <img src="https://img.shields.io/badge/install-npx%20skills%20add-1f2328?style=flat-square" alt="npx skills add">
  <img src="https://img.shields.io/badge/python-3%20stdlib-59636e?style=flat-square" alt="Python 3 stdlib">
  <img src="https://img.shields.io/badge/dependencies-zero-59636e?style=flat-square" alt="zero dependencies">
</p>

<p align="center"><a href="README.md">简体中文</a> | <b>English</b></p>

**xia's self-contained agent skills. Each skill ships its own scripts, zero dependencies, installed on demand via the standard skills CLI — take only what you need.**

## Quick Start

```bash
npx skills add bebubbleo/skills                  # pick skills interactively
npx skills add bebubbleo/skills --skill x-reader # install just one
```

Your agent routes to the skill's scripts via its `SKILL.md`. Scripts also run standalone.

## Demo

One command returns the post, its metrics, the author profile, and comments (real output, trimmed):

```bash
$ python3 x-reader/scripts/xreader.py inspect https://x.com/elonmusk/status/2132729718835425443

### Elon Musk (@elonmusk)
likes=3210 reposts=343 replies=657 views=823479

Make and manage apps with Grok @Bot

## 作者资料
Elon Musk (@elonmusk) followers=239232218 following=1432 posts=114127

## 评论 (35)
### Sir Emprende (@DanielEmprendeX)
likes=31 reposts=2 replies=3 views=1642
@elonmusk @bot Increase the usage limit Elon, ...
```

## Features

- **Self-contained** — one directory per skill: `SKILL.md` + `scripts/` + tests
- **Program-first** — anything programmable becomes a program: deterministic, testable, zero token cost; skill text only routes and sets rules
- **Zero dependencies** — Python 3 standard library; external tools (e.g. yt-dlp) are documented per skill and self-checked
- **One contract** — Markdown by default, `--json` for structured output; failures exit non-zero and name the dead channel instead of fabricating results

## Skills

| Skill | What it does | Status |
| --- | --- | --- |
| [`x-reader`](x-reader/) | Read X without login: posts/articles in full, metrics, author profile, comments, timelines, trends | available |
| [`youtube-reader`](youtube-reader/) | YouTube link in, video file + channel info + metrics + comments out | available |
| [`github-decorator`](github-decorator/) | Decorate GitHub READMEs: style presets, banner, badges, multilingual, audit | available |
| Video rendering | HyperFrames HTML→MP4 | planned |
| Podcast clipping | AutoClip wrapper | planned |
| Social cards | guizang-social-card pipeline | planned |
| Transcripts | yt-dlp + transcription pipeline | planned |

## Usage

Each skill directory has its own `README.md` (usage) and `SKILL.md` (agent routing and boundaries).
Conventions: [`docs/conventions.md`](docs/conventions.md) · Backlog: [`docs/inventory.md`](docs/inventory.md)

## Contributing

Issues and PRs welcome. New skills follow [`docs/conventions.md`](docs/conventions.md):
self-contained directory, offline tests for scripts, verified standalone install before submitting.
