# github-decorator

装饰 GitHub 仓库 README：封面、徽章、一句话定位、演示、快速开始、
多语种切换——让访客点进来就看到一份赏心悦目、值得信任的项目门面。

## 用法

```bash
# 审计现有 README 缺什么
python3 scripts/readme_audit.py <repo>/README.md

# 生成 SVG 封面
python3 scripts/make_banner.py --title <项目名> --tagline "<一句话>" \
  --out <repo>/assets/banner.svg
```

完整解剖图（每块放什么、为什么、常见翻车）见 `references/checklist.md`，
Agent 触发与流程见 `SKILL.md`。零依赖，Python 3 标准库。
