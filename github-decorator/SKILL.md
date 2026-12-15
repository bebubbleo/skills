---
name: github-decorator
description: Decorate a GitHub repository README so visitors immediately see a polished, trustworthy project page — banner/cover, badges, tagline, demo, features, quick start, multilingual switcher, license. Use when asked to beautify, polish, decorate, or rewrite a GitHub README, add badges/banner, or audit why a repo page looks plain.
---

# GitHub Decorator

把一个仓库的 README 装饰成「点进来就想用」的项目门面。装饰不是堆元素：
每一块都要回答访客的一个问题——这是什么、值不值得试、怎么开始、靠不靠谱。

## 流程

1. **审计**：先跑检查脚本，看现有 README 缺什么、有什么问题。
   ```bash
   python3 <skill>/scripts/readme_audit.py <repo>/README.md
   ```
2. **读项目**：读仓库的代码、现有文档、安装方式。README 里写的每条命令、
   每个功能都必须真实存在；不编造 star 数、许可证、支持平台。
3. **定结构**：按 `references/checklist.md` 的解剖图选块。小项目用精简版
   （封面+徽章+一句话+快速开始+功能+许可证），大项目加目录/演示/路线图/FAQ。
4. **生成封面**：用脚本生成 SVG banner（纯程序生成，不依赖图片模型）：
   ```bash
   python3 <skill>/scripts/make_banner.py --title <项目名> --tagline "<一句话>" \
     --out <repo>/assets/banner.svg
   ```
   已有品牌色/Logo 时用 `--bg/--accent` 对齐；有真实截图/GIF 时优先用真实演示图。
5. **重写 README**：套 checklist 的骨架。徽章只放真实的（版本、许可证、
   CI、star）；多语种时主 README 顶部放语言切换行，译文放 `README.<lang>.md`，
   两边互相链接。
6. **验证**：重跑审计脚本；检查所有相对链接、图片路径存在；安装命令与
   仓库实际一致。能推 GitHub 时推完打开页面确认渲染（SVG 在 GitHub 上
   只渲染静态图，动画/脚本会被过滤）。

## 规矩

- 封面和徽章是门面，不是内容：正文前三屏必须能回答「是什么+怎么装」。
- 不放假徽章：没有 CI 就不放 CI 徽章，没有许可证文件就先问用户要不要加，
  不要写一个不存在的 MIT。
- 演示图用真实运行结果（截图/GIF/终端录制），不用效果图冒充。
- 多语种只在真有目标读者时做；机翻腔的译文比没有更伤信任，宁缺毋滥。
- 保持可维护：动态数据（star、版本）用 shields.io 动态徽章，不手写数字。
