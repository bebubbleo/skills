# agent-kit

xia 的底层能力仓库。所有可复用的脚本能力收在这里，一处维护、到处引用：
换电脑、换 Agent、换项目，clone 下来就能用，不用再一个一个翻找。

## 原则

**Skill 化不如先 program 化。** 能程序化的先落程序：确定性输入输出、
可测试、零 token 消耗。Skill 里的文字只留给需要上下文理解和智能调度的部分，
而且 Skill 只是薄封装，真正的逻辑在 `capabilities/` 的脚本里。

- 每个能力是一个独立目录：脚本 + README + 离线测试
- 优先 Python 标准库，零依赖；必须用依赖的在 README 里写清
- CLI 契约统一：默认输出 Markdown（给人/Agent 读），`--json` 输出结构化数据；
  失败时非零退出码 + stderr 说明哪条通道死了，不编造结果
- 第三方通道（公开 API、镜像服务）随时会死：脚本要明确标注数据来源，
  通道失败就诚实报错，回退链写在代码里而不是靠 Agent 临场发挥

## 能力清单

| 能力 | 目录 | 说明 | 状态 |
| --- | --- | --- | --- |
| X 信息读取 | `capabilities/x-reader` | 免登录读 X 帖子/评论/时间线/趋势（FxEmbed 通道）；`inspect` 一次拿全内容/数据/作者/资料/评论/趋势 | 可用 |
| YouTube 读取 | `capabilities/youtube-reader` | 给链接拿视频文件/频道信息/数据/评论（yt-dlp 通道） | 可用 |
| 视频渲染 | 待迁移 | HyperFrames HTML→MP4（现位于 `~/workspace/hyperframes-test`） | 规划 |
| 播客切片 | 待迁移 | AutoClip 封装（现位于 `~/workspace/tools/autoclip-test`） | 规划 |
| 社交卡片 | 待迁移 | guizang-social-card 渲染流程 | 规划 |
| 逐字稿 | 待迁移 | yt-dlp + 转写流水线 | 规划 |

待迁移资产的完整盘点见 `docs/inventory.md`，能力目录规范见 `docs/conventions.md`。

## 用法

```bash
git clone <repo> agent-kit
python3 agent-kit/capabilities/x-reader/xreader.py read https://x.com/jack/status/20
```

其他代码引用能力时，直接调 CLI 拿 `--json` 输出，或 import 脚本里的函数。
