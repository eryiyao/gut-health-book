#!/usr/bin/env python3
"""
Build both:
1. Multi-file web app in ./web/ (for clean local HTTP serving)
2. Self-contained single-file offline HTML in ./dist/怎样把肠道养好-离线珍藏版.html
   (all 12 optimized illustrations base64-inlined, all 6 SVG diagrams, CSS, JS embedded)
"""

import base64
import html
import json
import os
import re
import shutil

BASE = "/Users/yaoeryi/.gemini/antigravity/scratch/gut-health-book"
CONTENT_DIR = os.path.join(BASE, "src", "content")
OPT_DIR = os.path.join(BASE, "assets", "opt")
WEB_DIR = os.path.join(BASE, "web")
DIST_DIR = os.path.join(BASE, "dist")


def load_content():
    p1 = json.load(open(os.path.join(CONTENT_DIR, "part1_front_ch1_ch2.json"), encoding="utf-8"))
    p2 = json.load(open(os.path.join(CONTENT_DIR, "part2_ch3_ch4.json"), encoding="utf-8"))
    p3 = json.load(open(os.path.join(CONTENT_DIR, "part3_ch5_epilogue_refs.json"), encoding="utf-8"))
    return {
        "meta": p1["meta"],
        "prologue": p1["prologue"],
        "chapters": p1["chapters"] + p2["chapters"] + p3["chapters"],
        "epilogue": p3["epilogue"],
        "bibliography": p3["bibliography"],
        "interactive": p3["interactive"],
    }


def inline_md(text):
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def render_visual(visual_id, caption, img_src_map, hero=False):
    cls = "book-figure book-figure-hero reveal" if hero else "book-figure reveal"
    if visual_id.startswith("svg_"):
        inner = f'<div data-svg-diagram="{html.escape(visual_id)}"></div>'
    else:
        src = img_src_map[visual_id]
        inner = (
            f'<div class="illus-frame">'
            f'<img src="{src}" alt="{html.escape(caption)}" loading="{"eager" if hero else "lazy"}" decoding="async">'
            f'</div>'
        )
    return (
        f'<figure class="{cls}">'
        f'{inner}'
        f'<figcaption>{inline_md(caption)}</figcaption>'
        f'</figure>'
    )


def render_blocks(blocks, img_src_map):
    out = []
    prose_buf = []

    def flush_prose():
        if prose_buf:
            out.append('<div class="prose-col prose">' + "\n".join(prose_buf) + '</div>')
            prose_buf.clear()

    for b in blocks:
        t = b["type"]
        if t == "p":
            cls = ' class="dropcap"' if b.get("dropcap") else ""
            prose_buf.append(f"<p{cls}>{inline_md(b['text'])}</p>")
        elif t == "h3":
            prose_buf.append(f"<h3>{inline_md(b['text'])}</h3>")
        elif t == "pullquote":
            prose_buf.append(f'<blockquote class="pullquote">{inline_md(b["text"])}</blockquote>')
        elif t == "transition":
            prose_buf.append(
                f'<div class="chapter-transition">'
                f'<span class="chapter-transition-label">下一章悬念 · 故事继续</span><br>'
                f'{inline_md(b["text"])}'
                f'</div>'
            )
        elif t == "alert":
            prose_buf.append(
                f'<div class="medical-alert">'
                f'<h4>🩺 {inline_md(b["title"])}</h4>'
                f'<p>{inline_md(b["text"])}</p>'
                f'</div>'
            )
        elif t == "figure":
            flush_prose()
            out.append(render_visual(b["visualId"], b["caption"], img_src_map, hero=False))

    flush_prose()
    return "\n".join(out)


def render_evidence(ev):
    tier_map = {
        "consensus": "tier-consensus",
        "rct": "tier-rct",
        "correlation": "tier-correlation",
        "hypothesis": "tier-hypothesis",
    }
    items_html = []
    for it in ev["items"]:
        pill_cls = tier_map.get(it["tier"], "tier-consensus")
        items_html.append(
            f'<div class="evidence-item">'
            f'  <div class="evidence-item-top">'
            f'    <span class="tier-pill {pill_cls}">{html.escape(it["tierLabel"])}</span>'
            f'    <span class="evidence-topic">{inline_md(it["topic"])}</span>'
            f'  </div>'
            f'  <p class="evidence-detail">{inline_md(it["detail"])}</p>'
            f'</div>'
        )
    return (
        f'<details class="evidence-drawer reveal">'
        f'  <summary>'
        f'    <div class="evidence-summary-left">'
        f'      <span class="evidence-summary-title">🔬 {html.escape(ev["title"])}（共 {len(ev["items"])} 项核心研究）</span>'
        f'      <span class="evidence-summary-sub">{html.escape(ev["summary"])}</span>'
        f'    </div>'
        f'    <span class="evidence-chevron" aria-hidden="true">▾</span>'
        f'  </summary>'
        f'  <div class="evidence-body">{"".join(items_html)}</div>'
        f'</details>'
    )


def render_html(book, img_src_map, inline_assets=False):
    css_code = open(os.path.join(BASE, "src", "styles.css"), encoding="utf-8").read()
    diagrams_code = open(os.path.join(BASE, "src", "diagrams.js"), encoding="utf-8").read()
    app_code = open(os.path.join(BASE, "src", "app.js"), encoding="utf-8").read()
    interactive_json = json.dumps(book["interactive"], ensure_ascii=False)

    # Build TOC items
    toc_items = [
        f'<li><a class="toc-link" href="#prologue"><span class="toc-tag">序章</span><span class="toc-title">{html.escape(book["prologue"]["title"])}</span></a></li>'
    ]
    for ch in book["chapters"]:
        toc_items.append(
            f'<li><a class="toc-link" href="#{ch["id"]}"><span class="toc-tag">{html.escape(ch["label"])}</span><span class="toc-title">{html.escape(ch["title"])}</span></a></li>'
        )
    toc_items.append(
        f'<li><a class="toc-link" href="#epilogue"><span class="toc-tag">尾声</span><span class="toc-title">{html.escape(book["epilogue"]["title"])}</span></a></li>'
    )
    toc_items.append('<li class="toc-divider">书末互动实验室</li>')
    toc_items.append('<li><a class="toc-link" href="#lab-sandbox"><span class="toc-tag">互动动画</span><span class="toc-title">大肠生态实时沙盒</span></a></li>')
    toc_items.append('<li><a class="toc-link" href="#lab-fiber"><span class="toc-tag">实用工具</span><span class="toc-title">一日膳食纤维估算器</span></a></li>')
    toc_items.append('<li><a class="toc-link" href="#lab-quiz"><span class="toc-tag">趣味自测</span><span class="toc-title">肠道健康常见误区 10 题</span></a></li>')
    toc_items.append('<li><a class="toc-link" href="#bibliography"><span class="toc-tag">参考文献</span><span class="toc-title">20 篇核心指南与循证研究</span></a></li>')

    # Chapters HTML
    chapters_html = []
    for ch in book["chapters"]:
        chapters_html.append(f"""
        <div class="section-divider" aria-hidden="true">✦</div>
        <section class="book-section" id="{ch['id']}" data-section-title="{html.escape(ch['label'])} · {html.escape(ch['title'])}">
          <header class="chapter-header reveal">
            <div class="chapter-ornament">{html.escape(ch['label'])} · CHAPTER {html.escape(ch['num'])}</div>
            <h2 class="chapter-title">{html.escape(ch['title'])}</h2>
            <p class="chapter-subtitle">{html.escape(ch['subtitle'])}</p>
            <div class="lead-question">
              <strong>本章核心追问</strong>
              {html.escape(ch['leadQuestion'])}
            </div>
          </header>
          {render_blocks(ch['blocks'], img_src_map)}
          {render_evidence(ch['evidence'])}
        </section>
        """)

    # Bibliography items
    bib_html = "\n".join(f"<li>{html.escape(r['citation'])}</li>" for r in book["bibliography"])

    if inline_assets:
        head_css = f"<style>\n{css_code}\n</style>"
        tail_scripts = (
            f"<script>window.BOOK_INTERACTIVE_DATA = {interactive_json};</script>\n"
            f"<script>\n{diagrams_code}\n</script>\n"
            f"<script>\n{app_code}\n</script>"
        )
    else:
        head_css = '<link rel="stylesheet" href="styles.css">'
        tail_scripts = (
            f"<script>window.BOOK_INTERACTIVE_DATA = {interactive_json};</script>\n"
            '<script src="diagrams.js"></script>\n'
            '<script src="app.js"></script>'
        )

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light" data-fontsize="md">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(book['meta']['title'])} — 循证图文科普小书</title>
  <meta name="description" content="{html.escape(book['meta']['subtitle'])}">
  {head_css}
</head>
<body>
  <!-- Top Reading Bar -->
  <header class="topbar">
    <div class="topbar-inner">
      <div class="topbar-left">
        <button type="button" class="icon-btn" id="tocToggle" aria-label="打开目录">☰ <span class="btn-label-hide-sm">目录</span></button>
        <a href="#top" class="topbar-brand">《{html.escape(book['meta']['title'])}》</a>
        <span class="topbar-chapter" id="currentChapterLabel">序章 · 周一早上八点半</span>
      </div>
      <div class="topbar-controls">
        <button type="button" class="icon-btn" id="fontToggle" aria-label="切换字号">Aa <span class="btn-label-hide-sm">字号·中</span></button>
        <button type="button" class="icon-btn" id="themeToggle" aria-label="切换日间夜间模式">☾ <span class="btn-label-hide-sm">护眼夜间</span></button>
      </div>
    </div>
    <div class="progress-track"><div class="progress-fill" id="readingProgress"></div></div>
  </header>

  <!-- Slide-out TOC Drawer -->
  <div class="toc-backdrop" id="tocBackdrop"></div>
  <aside class="toc-drawer" id="tocDrawer" aria-hidden="true" aria-label="全书目录">
    <div class="toc-head">
      <h2>全书目录</h2>
      <button type="button" class="icon-btn" id="tocClose" aria-label="关闭目录">✕</button>
    </div>
    <ul class="toc-list">
      {"".join(toc_items)}
    </ul>
  </aside>

  <!-- Cover Hero -->
  <section class="book-cover" id="top" data-section-title="封面 · 怎样把肠道养好？">
    <div class="cover-kicker">{html.escape(book['meta']['tagline'])} · {html.escape(book['meta']['edition'])}</div>
    <h1 class="cover-title">{html.escape(book['meta']['title'])}</h1>
    <p class="cover-subtitle">{html.escape(book['meta']['subtitle'])}</p>
    <div class="cover-meta">
      <span>📖 约 10,000 字沉浸阅读（约 20 分钟）</span>
      <span>🎨 18 幅原创绘本插画与科学图解</span>
      <span>🔬 20 篇权威指南与最新人体研究可折叠查阅</span>
    </div>
    <div class="cover-actions">
      <a href="#prologue" class="btn-primary">翻开序章 · 开始阅读 ↓</a>
      <a href="#lab-sandbox" class="btn-secondary">直达书末互动实验室</a>
    </div>
    {render_visual(book['prologue']['heroVisual'], book['prologue']['heroCaption'], img_src_map, hero=True)}
  </section>

  <!-- Main Continuous Narrative Book Body -->
  <main class="book-body">
    <!-- Prologue -->
    <section class="book-section" id="prologue" data-section-title="序章 · {html.escape(book['prologue']['title'])}">
      <header class="chapter-header reveal">
        <div class="chapter-ornament">序章 · PROLOGUE</div>
        <h2 class="chapter-title">{html.escape(book['prologue']['title'])}</h2>
        <p class="chapter-subtitle">{html.escape(book['prologue']['subtitle'])}</p>
      </header>
      {render_blocks(book['prologue']['blocks'], img_src_map)}
    </section>

    <!-- 5 Chapters -->
    {"".join(chapters_html)}

    <!-- Epilogue -->
    <div class="section-divider" aria-hidden="true">✦</div>
    <section class="book-section" id="epilogue" data-section-title="尾声 · {html.escape(book['epilogue']['title'])}">
      <header class="chapter-header reveal">
        <div class="chapter-ornament">尾声 · EPILOGUE</div>
        <h2 class="chapter-title">{html.escape(book['epilogue']['title'])}</h2>
        <p class="chapter-subtitle">{html.escape(book['epilogue']['subtitle'])}</p>
      </header>
      {render_visual(book['epilogue']['heroVisual'], book['epilogue']['heroCaption'], img_src_map, hero=True)}
      {render_blocks(book['epilogue']['blocks'], img_src_map)}
    </section>
  </main>

  <!-- End-of-Book Interactive Lab (All interactivity grouped cleanly after narrative!) -->
  <section class="lab-wrapper" id="lab" data-section-title="书末附录 · 肠道健康互动实验室">
    <div class="lab-container">
      <div class="lab-hero reveal">
        <span class="cover-kicker">附录 · 书末互动实验室</span>
        <h2>把知识搬上餐桌：动手玩转肠道科学</h2>
        <p>正文阅读已画上句号。现在你可以自由调整饮食参数、估算每日膳食纤维，再用 10 道常见误区挑战巩固今天的收获。</p>
      </div>

      <!-- Module 1: Animated Colon Sandbox -->
      <article class="lab-module reveal" id="lab-sandbox" data-section-title="互动实验室 · 大肠生态沙盒">
        <div class="lab-module-head">
          <div>
            <span class="lab-module-tag">互动实验 01 · 动态生态动画</span>
            <h3>大肠生态实时沙盒：餐盘如何改写“城墙保卫战”？</h3>
            <p class="lab-module-desc">切换预设饮食模式或拖动下方滑块，观察膳食纤维、丁酸产出与无菌黏液防火墙的动态变化。</p>
          </div>
          <button type="button" class="icon-btn" id="simPauseBtn">⏸ 暂停动画</button>
        </div>

        <div class="sim-presets">
          <button type="button" class="chip-btn" data-sim-preset="refined">🍟 精制外卖模式</button>
          <button type="button" class="chip-btn active" data-sim-preset="balanced">🥗 均衡养肠模式</button>
          <button type="button" class="chip-btn" data-sim-preset="overload">🎈 突然猛灌纤维模式</button>
        </div>

        <div class="sim-stage-wrap">
          <canvas id="gutCanvas" aria-label="大肠菌群、膳食纤维、丁酸与黏液防火墙动态动画"></canvas>
        </div>

        <div class="sim-telemetry">
          <div class="tele-card"><span class="tele-label">黏液防火墙厚度</span><span class="tele-val" id="teleMucus">—</span></div>
          <div class="tele-card"><span class="tele-label">丁酸（SCFA）活力</span><span class="tele-val" id="teleButyrate">—</span></div>
          <div class="tele-card"><span class="tele-label">菌群多样性</span><span class="tele-val" id="teleDiversity">—</span></div>
          <div class="tele-card"><span class="tele-label">肠道状态提示</span><span class="tele-val" id="teleGas">—</span></div>
        </div>

        <div class="sim-sliders">
          <div class="slider-group">
            <label for="simFiber"><span>🌾 膳食纤维供应</span><span id="simFiberVal">80%</span></label>
            <input type="range" id="simFiber" min="0" max="100" value="80">
          </div>
          <div class="slider-group">
            <label for="simFerm"><span>🥛 天然发酵食品</span><span id="simFermVal">75%</span></label>
            <input type="range" id="simFerm" min="0" max="100" value="75">
          </div>
          <div class="slider-group">
            <label for="simUltra"><span>🥤 超加工 / 精制糖油</span><span id="simUltraVal">18%</span></label>
            <input type="range" id="simUltra" min="0" max="100" value="18">
          </div>
        </div>
        <div class="sim-caption" id="simCaption"></div>
      </article>

      <!-- Module 2: Dietary Fiber Estimator -->
      <article class="lab-module reveal" id="lab-fiber" data-section-title="互动实验室 · 膳食纤维估算器">
        <div class="lab-module-head">
          <div>
            <span class="lab-module-tag">互动实验 02 · 日常实用工具</span>
            <h3>一日膳食纤维估算器 &amp; 植物多样性打卡</h3>
            <p class="lab-module-desc">基于常见中式家常食材近似纤维值（参考中国食物成分表与 USDA 数据），估算你离每日 25–30 克目标的距离。</p>
          </div>
          <button type="button" class="icon-btn" id="fiberResetBtn">↺ 清空重置</button>
        </div>

        <div class="fiber-dashboard">
          <div>
            <div class="fiber-meter-top">
              <span class="fiber-big-num" id="fiberTotalNum">0.0<small>克 / 目标 25–30g</small></span>
            </div>
            <div class="fiber-bar-bg"><div class="fiber-bar-fill" id="fiberBarFill"></div></div>
            <div class="fiber-bar-marks">
              <span>0g</span>
              <span>国人均值 ~10g</span>
              <span>WHO 推荐 ≥25g</span>
              <span>30g+</span>
            </div>
          </div>
          <div class="fiber-kpis">
            <div class="kpi-box">
              <span>今日已集植物种类</span>
              <strong id="plantCountNum">0 种</strong>
            </div>
            <div class="kpi-box">
              <span>天然发酵食品</span>
              <strong id="fermCountNum">0 份</strong>
            </div>
          </div>
          <div class="fiber-advice" id="fiberAdviceBox"></div>
        </div>

        <div class="fiber-controls-bar">
          <div class="sim-presets" id="fiberPresetRow" style="margin-bottom:0;"></div>
          <div class="cat-tabs">
            <button type="button" class="cat-tab active" data-food-cat="all">全部食材</button>
            <button type="button" class="cat-tab" data-food-cat="grains">主食谷豆</button>
            <button type="button" class="cat-tab" data-food-cat="veggies">蔬菜菌藻</button>
            <button type="button" class="cat-tab" data-food-cat="fruits">鲜果</button>
            <button type="button" class="cat-tab" data-food-cat="nuts">坚果豆制品</button>
            <button type="button" class="cat-tab" data-food-cat="fermented">发酵与饮品</button>
          </div>
        </div>

        <div class="food-grid" id="foodGrid"></div>
      </article>

      <!-- Module 3: Common Myths Quiz -->
      <article class="lab-module reveal" id="lab-quiz" data-section-title="互动实验室 · 常见误区问答">
        <div class="lab-module-head">
          <div>
            <span class="lab-module-tag">互动实验 03 · 循证辟谣挑战</span>
            <h3>肠道健康常见误区 10 题大挑战</h3>
            <p class="lab-module-desc">每一道都来自现实生活里最常被转发的“养肠金句”。判断真假，看看你能不能避开全部陷阱！</p>
          </div>
          <span id="quizProgressText" style="font-size:13.5px;font-weight:700;color:var(--accent-sage);">已完成 0 / 10 题</span>
        </div>

        <div class="quiz-list" id="quizList"></div>

        <div class="quiz-summary" id="quizSummary">
          <h4></h4>
          <p style="margin:0 0 16px;font-size:14.5px;color:var(--ink-muted);"></p>
          <button type="button" class="btn-primary" id="quizRetryBtn">再玩一次</button>
        </div>
      </article>

      <!-- Collapsible Full Bibliography -->
      <div class="bib-section" id="bibliography" data-section-title="参考文献总表">
        <details class="evidence-drawer" style="max-width:none;">
          <summary>
            <div class="evidence-summary-left">
              <span class="evidence-summary-title">📚 全书参考文献与权威指南总表（共 {len(book['bibliography'])} 篇）</span>
              <span class="evidence-summary-sub">涵盖 ISAPP 2026、Lancet Gastroenterol 2025、Cell Reports Medicine 2024、WHO 2023、中国居民膳食指南 2022 等</span>
            </div>
            <span class="evidence-chevron" aria-hidden="true">▾</span>
          </summary>
          <div class="evidence-body">
            <ol class="bib-list">
              {bib_html}
            </ol>
          </div>
        </details>
      </div>
    </div>
  </section>

  <!-- Colophon / Footer -->
  <footer class="book-footer">
    <p><strong>《{html.escape(book['meta']['title'])}》</strong> · 原创图文循证科普读物</p>
    <p>免责声明：本书内容基于公开同行评审研究与权威医学/营养指南撰写，旨在面向大众普及肠道健康知识，不能替代执业医师的个体化诊断、处方或临床治疗建议。如有持续消化道症状或“红旗信号”，请及时就医。</p>
  </footer>

  {tail_scripts}
</body>
</html>
"""


def main():
    book = load_content()

    # Prepare web/ directory
    web_assets = os.path.join(WEB_DIR, "assets")
    os.makedirs(web_assets, exist_ok=True)
    os.makedirs(DIST_DIR, exist_ok=True)

    web_img_map = {}
    b64_img_map = {}

    for fname in sorted(os.listdir(OPT_DIR)):
        if not fname.endswith(".jpg"):
            continue
        key = os.path.splitext(fname)[0]
        src_path = os.path.join(OPT_DIR, fname)
        dst_path = os.path.join(web_assets, fname)
        shutil.copy2(src_path, dst_path)
        web_img_map[key] = f"assets/{fname}"
        with open(src_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        b64_img_map[key] = f"data:image/jpeg;base64,{b64}"

    # Copy CSS & JS to web/
    for asset_file in ("styles.css", "diagrams.js", "app.js"):
        shutil.copy2(os.path.join(BASE, "src", asset_file), os.path.join(WEB_DIR, asset_file))

    # Build multi-file web/index.html
    web_html = render_html(book, web_img_map, inline_assets=False)
    web_index = os.path.join(WEB_DIR, "index.html")
    with open(web_index, "w", encoding="utf-8") as f:
        f.write(web_html)

    # Build standalone offline HTML
    standalone_html = render_html(book, b64_img_map, inline_assets=True)
    standalone_path = os.path.join(DIST_DIR, "怎样把肠道养好-离线珍藏版.html")
    with open(standalone_path, "w", encoding="utf-8") as f:
        f.write(standalone_html)

    web_kb = os.path.getsize(web_index) / 1024
    dist_mb = os.path.getsize(standalone_path) / (1024 * 1024)
    print(f"Built multi-file web app: {web_index} ({web_kb:.1f} KB + {len(web_img_map)} images)")
    print(f"Built standalone offline HTML: {standalone_path} ({dist_mb:.2f} MB, 100% self-contained)")


if __name__ == "__main__":
    main()
