# x-reader

免登录、免 API key 读取 X 公开内容。Python 标准库，零依赖。

## 原理

不直连 x.com（登录墙 + JS 空壳），走 FxEmbed 公开 API
（api.fxtwitter.com）：它用 X 网页端未公开 GraphQL 接口 + 访客 token +
自维护账号池拿到公开帖数据，再以 JSON 公开。成本由它扛，所以免费；
代价是通道随时可能因 X 改接口而断，脚本会诚实报错并标注通道。

只读、仅公开内容。不发帖、不点赞、不抓私密内容。

## 命令

```bash
python3 xreader.py inspect <链接> --count 20              # 一次拿全：内容/数据/作者/资料/评论/趋势
python3 xreader.py read https://x.com/jack/status/20     # 读一条帖
python3 xreader.py replies <链接或id> --count 20          # 帖 + 评论
python3 xreader.py timeline elonmusk --count 10           # 账号时间线
python3 xreader.py user jack                              # 账号资料
python3 xreader.py trending --count 20                    # 趋势榜
python3 xreader.py search "AI agents" --count 10          # 关键词搜索
python3 xreader.py --json read <链接>                     # JSON 输出供程序消费
```

## 局限（2026-12-15 实测）

- 搜索是浅索引且经常上游 503，别当完整搜索用；找具体内容用读链接最稳。
  要强搜索需加多腿方案（Nitter + 搜索引擎 site:x.com 索引），按需再加。
- v2 资料接口 `/2/profile/{handle}` 不稳定（实测 404），资料走 v1 接口。
- 互动数据是抓取时刻快照；限流约 1000 次/分钟/IP，顺序请求守速率。
- X Article 长文：给分享它的 status 链接，正文（标题/小节/列表结构保留）
  一并取回（2026-12-15 用 @minara 一篇实测，正文 6256 字、6 个小节标题）。
  裸 `x.com/i/article/<id>` 链接反查不到分享帖（上游 404），脚本会明确
  提示改给 status 链接。
