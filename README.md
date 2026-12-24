# Readings · 个人网页阅读馆

> 收录精选外刊中英双语翻译长文、原创图文科普互动小书与精排版网页合集，通过 GitHub Pages 统一托管在线阅读。

## 在线书架（GitHub Pages）

- **书架总首页**：https://eryiyao.github.io/readings/

### 已收录作品

1. **《编码已被解决——接下来我们该做什么？》（*Coding is solved—now what do we do?*）** — 双语播客精读（Lenny's Podcast · Simon Willison）
   - 在线阅读：https://eryiyao.github.io/readings/lenny-simon-willison/
   - 离线单文件版：[`dist/编码已被解决-SimonWillison双语播客.html`](dist/编码已被解决-SimonWillison双语播客.html)
   - 特色：完整 74 分钟、22 个章节、224 段对话中英逐段/双栏对照（已过滤广告插播），底部内置原声音频播放器，点击文中任意时间戳即可精准跳转播放原声，支持中英文全文即时搜索。

2. **《写代码，曾意味着什么？》（*What was coding?*）** — 中英双语精读（Aeon Essays · Samuel Arbesman）
   - 在线阅读：https://eryiyao.github.io/readings/what-was-coding/
   - 离线单文件版：[`dist/写代码曾意味着什么-离线双语版.html`](dist/写代码曾意味着什么-离线双语版.html)
   - 特色：完整逐段中英对照，支持逐段 / 双栏 / 仅中文 / 仅英文四种模式、英中顺序切换、宋体/黑体切换、暖纸/亮白/深色主题，完整保留 ENIAC 照片、1975 年 Altair 8800 杂志广告插图（支持灯箱放大）及《星际迷航》视频片段。

3. **《怎样把肠道养好？》** — 原创中文图文循证科普互动小书
   - 在线阅读：https://eryiyao.github.io/readings/gut-health/
   - 离线单文件版：[`dist/怎样把肠道养好-离线珍藏版.html`](dist/怎样把肠道养好-离线珍藏版.html)
   - 特色：从周一早晨的一杯冰美式与煎饼果子出发，五章连贯科普 + 20 篇权威文献可折叠研究档案 + 18 幅原创插画与医学图解 + 书末互动实验室（大肠生态沙盒、膳食纤维估算器、误区 10 题自测）。

## 目录结构

- `docs/`：GitHub Pages 静态发布根目录
  - `docs/index.html`：书架总首页
  - `docs/lenny-simon-willison/`：Lenny's Podcast 专访 Simon Willison 双语播客精读页
  - `docs/what-was-coding/`：《写代码，曾意味着什么？》网页版及插图
  - `docs/gut-health/`：《怎样把肠道养好？》网页版及插画
- `articles/lenny-simon-willison/`、`articles/what-was-coding/`：双语文章与播客的结构化内容（`content.json`）及构建脚本（`build.py`）
- `src/`、`web/`、`assets/`：《怎样把肠道养好？》的源文件与构建脚本
- `dist/`：内嵌全部图片与脚本的离线单文件珍藏版 HTML
