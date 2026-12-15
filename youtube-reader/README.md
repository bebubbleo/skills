# youtube-reader

给一个 YouTube 链接，拿视频文件、作者频道信息、视频数据、评论。
通道是 yt-dlp（免 API key、免登录，仅公开视频）。

## 依赖

- Python 3.8+ 标准库
- yt-dlp：按 `$YT_DLP` → `~/workspace/bin/yt-dlp` → PATH 顺序查找
- 下载合并音视频需要 ffmpeg

## 命令

```bash
python3 ytreader.py inspect <链接> --comments 20   # 数据+频道+评论一次拿全
python3 ytreader.py info <链接>                    # 只要数据和频道
python3 ytreader.py comments <链接> --count 20     # 只要评论
python3 ytreader.py download <链接> --out ./downloads   # 下载视频（默认最高 1080p）
python3 ytreader.py --json inspect <链接>          # JSON 输出供程序消费
```

## 局限

- 评论按热门排序取前 N 条，不是全量；评论数是平台显示值。
- 年龄限制/会员专属视频需要登录态，本工具不处理。
- 下载的视频仅供个人研究/剪辑素材使用，注意版权。
