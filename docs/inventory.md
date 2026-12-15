# 现有资产盘点（待迁移）

2026-12-15 盘点。以下能力已经在用但散落在各处，按价值逐个迁入本仓库，
迁移时补齐 README + 离线测试，旧位置保留到新位置验证可用为止。

| 资产 | 现在的位置 | 形态 | 迁移优先级 |
| --- | --- | --- | --- |
| HyperFrames 视频渲染 | `~/workspace/hyperframes-test/zhihui-promo` | HTML 组合 + CLI 渲染（47s 出 1080p 10s 片） | 高：商品短片/无露脸视频都要用 |
| 播客切片 | `~/workspace/tools/autoclip-test` + `~/workspace/business-sprint/podcast-clipping-skill` | AutoClip CLI 1.7.4 + 内部 Skill | 高：接单交付工具 |
| 社交卡片渲染 | `~/workspace/custom-skills/guizang-social-card-skill` | 第三方 Skill（归藏） | 中：封装调用方式即可，不复制其代码 |
| 卡片转盘视频 | `~/workspace/custom-skills/guanmo-studio` | 第三方 Skill（观默） | 低：已被 HyperFrames 部分替代 |
| 逐字稿流水线 | `~/workspace/bin/yt-dlp` + `~/workspace/yt-transcript` | yt-dlp + 转写脚本 | 中 |
| 店铺货源核查 | 竑予后台人工核查流程 | 流程规范在 memory，未程序化 | 中：等采购 API 有固定 IP 后再说 |
| 品牌命名 | `~/workspace/custom-skills/brand-*` 三个 | 第三方 Skill | 低 |

## 通道型能力的备忘

- X 读取走 FxEmbed 公开 API（见 `capabilities/x-reader`）。
  搜索通道时好时坏（2026-12-15 实测 503）；要更强的搜索，
  参考 muse-xkit 的多腿方案（Nitter + 搜索引擎 site:x.com 索引），
  按需再加，不预先堆复杂度。
