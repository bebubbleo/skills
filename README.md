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

## 结构

```
agent-kit/
├── capabilities/     # 底层能力：确定性脚本，逻辑都在这里
│   ├── x-reader/
│   └── youtube-reader/
├── skills/           # Skill 层：薄封装，只写路由和规矩，指向 capabilities
│   ├── x-reader/SKILL.md
│   └── youtube-reader/SKILL.md
├── sync_skills.py    # 把 skills/ 软链到 Agent 的技能目录
└── docs/             # 规范与待迁移盘点
```

Skill 层不复制逻辑：SKILL.md 只声明什么时候用、调哪条命令、守什么规矩，
真正的执行永远落到 `capabilities/` 的脚本。这就是 program 化的分工——
模型负责调度和判断，程序负责确定性执行。

## 安装（新机器 / 新 Agent）

skill 依赖仓库里的脚本，所以**装的是整个仓库，不是单个 skill 文件夹**：

```bash
git clone <repo> agent-kit          # 1. 拿仓库（capabilities + skills 都在里面）
cd agent-kit
python3 sync_skills.py              # 2. 把 skills/ 软链进 Agent 技能目录
                                    #    默认 ~/workspace/custom-skills，可传 --target
python3 sync_skills.py x-reader     #    只装指定的 skill，不装全部
python3 sync_skills.py --list       #    看有哪些 skill、装了哪些
```

原理：Agent 从自己的技能目录发现 SKILL.md，skill 目录是软链，
解析真实路径往上两级就是仓库根，脚本在 `<仓库根>/capabilities/`。
只拷 SKILL.md 不拷仓库，skill 会明确报找不到脚本——这是故意的，
避免 Agent 凭记忆重写一份走样的脚本。

外部依赖（yt-dlp、ffmpeg 等）在各 capability 的 README 里列明，
脚本启动时自检，缺了会报错说明装什么。

其他代码引用能力时，直接调 CLI 拿 `--json` 输出，或 import 脚本里的函数。
