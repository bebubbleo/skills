# agent-kit

xia 的底层能力仓库。每个能力是一个**自包含 skill**：脚本就放在 skill
目录里，用标准 skills CLI 按需安装，装哪个取哪个，不用拉整个仓库。

## 原则

**Skill 化不如先 program 化。** 能程序化的先落程序：确定性输入输出、
可测试、零 token 消耗。SKILL.md 里的文字只留给路由和规矩——
什么时候触发、调哪条命令、守什么边界；执行永远落到 `scripts/` 的脚本。

- 每个 skill 自包含：`SKILL.md` + `scripts/`（脚本+离线测试）+ `README.md`
- 优先 Python 标准库，零依赖；外部依赖（yt-dlp 等）在 README 列明、脚本自检
- CLI 契约统一：默认 Markdown，`--json` 结构化输出；失败非零退出 +
  stderr 说明哪条通道死了，不编造结果
- 第三方通道随时会死：标注数据来源，失败诚实报错，回退链写在代码里

## 安装

```bash
npx skills add <owner>/agent-kit            # 交互选择要装的 skill
npx skills add <owner>/agent-kit --skill x-reader   # 只装一个
```

本地开发时也可以从本地路径装：`npx skills add ./agent-kit --skill x-reader`。

## Skill 清单

| Skill | 说明 | 状态 |
| --- | --- | --- |
| `x-reader` | 免登录读 X：帖子/文章全文、数据、作者资料、评论、时间线、趋势（FxEmbed 通道） | 可用 |
| `youtube-reader` | 给链接拿 YouTube 视频文件、频道信息、数据、评论（yt-dlp 通道） | 可用 |
| 视频渲染 | HyperFrames HTML→MP4 | 规划 |
| 播客切片 | AutoClip 封装 | 规划 |
| 社交卡片 | guizang-social-card 渲染流程 | 规划 |
| 逐字稿 | yt-dlp + 转写流水线 | 规划 |

待迁移资产盘点见 `docs/inventory.md`，新 skill 规范见 `docs/conventions.md`。
