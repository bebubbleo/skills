![skills](assets/banner.png)

<p align="center">
  <a href="https://github.com/bebubbleo/skills/stargazers"><img src="https://img.shields.io/github/stars/bebubbleo/skills?style=flat-square&color=f97316" alt="GitHub stars"></a>
  <img src="https://img.shields.io/badge/skills-3-1f2328?style=flat-square" alt="3 skills">
  <img src="https://img.shields.io/badge/install-npx%20skills%20add-1f2328?style=flat-square" alt="npx skills add">
  <img src="https://img.shields.io/badge/python-3%20stdlib-59636e?style=flat-square" alt="Python 3 stdlib">
  <img src="https://img.shields.io/badge/dependencies-zero-59636e?style=flat-square" alt="zero dependencies">
</p>

<p align="center"><b>简体中文</b> | <a href="README.en.md">English</a></p>

**xia 的自包含 Agent 技能仓库。每个技能脚本自带、零依赖，用标准 skills CLI 按需安装——装哪个取哪个，不用拉整个仓库。**

## 快速开始

```bash
npx skills add bebubbleo/skills                  # 交互选择要装的技能
npx skills add bebubbleo/skills --skill x-reader # 只装一个
```

装好后 Agent 会按 `SKILL.md` 的路由自动调用技能里的脚本。也可以脱离 Agent 直接跑。

## 演示

一条命令，拿到帖子全文、数据、作者资料和评论（真实输出，节选）：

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

## 功能

- **自包含**：每个技能一个目录，`SKILL.md` + `scripts/` + 测试，单独安装、单独运行
- **程序优先**：能程序化的先落程序——确定性输入输出、可测试、零 token 消耗；技能文字只管路由和规矩
- **零依赖**：Python 3 标准库实现，外部工具（如 yt-dlp）在各自 README 列明、脚本自检
- **统一契约**：默认 Markdown 输出，`--json` 结构化；失败非零退出并说明哪条通道死了，不编造结果

## 技能清单

| 技能 | 说明 | 状态 |
| --- | --- | --- |
| [`x-reader`](x-reader/) | 免登录读 X：帖子/文章全文、数据、作者资料、评论、时间线、趋势 | 可用 |
| [`youtube-reader`](youtube-reader/) | 给链接拿 YouTube 视频文件、频道信息、数据、评论 | 可用 |
| [`github-decorator`](github-decorator/) | 装饰 GitHub README：风格预设、封面、徽章、多语种、审计 | 可用 |
| 视频渲染 | HyperFrames HTML→MP4 | 规划 |
| 播客切片 | AutoClip 封装 | 规划 |
| 社交卡片 | guizang-social-card 渲染流程 | 规划 |
| 逐字稿 | yt-dlp + 转写流水线 | 规划 |

## 使用说明

每个技能目录里有自己的 `README.md`（用法）和 `SKILL.md`（Agent 路由与边界）。
新技能规范见 [`docs/conventions.md`](docs/conventions.md)，待迁移资产盘点见
[`docs/inventory.md`](docs/inventory.md)。

## 原理

**Skill 化不如先 program 化。** 第三方通道随时会死，所以每个脚本都标注
数据来源、失败诚实报错、回退链写在代码里；技能层只回答三个问题：
什么时候触发、调哪条命令、守什么边界。

## 贡献

欢迎提 Issue 和 PR。新技能请按 [`docs/conventions.md`](docs/conventions.md)
的规范：自包含目录、脚本带离线测试、`npx skills add ./skills --skill <name>`
验证能单独装上再提交。
