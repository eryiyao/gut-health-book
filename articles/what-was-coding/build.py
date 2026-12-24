#!/usr/bin/env python3
import base64
import json
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ARTICLE_DIR = Path(__file__).resolve().parent
IMG_DIR = ARTICLE_DIR / "images"
CONTENT_PATH = ARTICLE_DIR / "content.json"
WEB_OUT_HTML = ROOT_DIR / "docs" / "what-was-coding" / "index.html"
OFFLINE_OUT_HTML = ROOT_DIR / "dist" / "写代码曾意味着什么-离线双语版.html"


def img_to_data_uri(filename: str) -> str:
    src = IMG_DIR / filename
    raw = src.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    ext = src.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    return f"data:image/{mime};base64,{b64}"


def render_html(embed_images: bool = False, include_home_link: bool = True) -> tuple[str, int]:
    data = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    meta = data["meta"]
    sections = {s["id"]: s for s in data["sections"]}

    def img_src(fname: str) -> str:
        return img_to_data_uri(fname) if embed_images else f"images/{fname}"

    hero_uri = img_src(meta["hero_image"])
    img_uris = {
        "eniac.jpg": img_src("eniac.jpg"),
        "altair.jpg": img_src("altair.jpg"),
        "startrek_yt.jpg": img_src("startrek_yt.jpg"),
    }
    home_link_html = '<a class="icon-btn" href="../" title="返回 Readings 书架首页" style="text-decoration:none;">← 书架</a>' if include_home_link else ""

    # Build TOC HTML
    toc_items_html = []
    for s in data["sections"]:
        toc_items_html.append(
            f'''<a class="toc-link" href="#{s['id']}" data-section="{s['id']}">
              <span class="toc-num">{s['num']}</span>
              <span class="toc-text">
                <span class="toc-zh">{s['label_zh']}</span>
                <span class="toc-en">{s['label_en']}</span>
              </span>
            </a>'''
        )

    # Build article body HTML
    body_parts = []
    para_idx = 0
    for item in data["items"]:
        t = item["type"]
        if t == "section_start":
            s = sections[item["section_id"]]
            is_first = s["id"] == "sec-1"
            if is_first:
                body_parts.append(f'<div id="{s["id"]}" class="section-anchor" data-section-anchor="{s["id"]}"></div>')
            else:
                body_parts.append(
                    f'''<div id="{s['id']}" class="section-divider" data-section-anchor="{s['id']}">
                      <span class="divider-line"></span>
                      <span class="divider-badge" title="{s['label_en']}">{s['num']} · {s['label_zh']}</span>
                      <span class="divider-line"></span>
                    </div>'''
                )
        elif t == "paragraph":
            para_idx += 1
            dc_cls = " has-dropcap" if item.get("dropcap") else ""
            body_parts.append(
                f'''<div class="bilingual-block{dc_cls}" data-para="{para_idx}">
                  <p class="lang-en" lang="en">{item["en"]}</p>
                  <p class="lang-zh" lang="zh-CN">{item["zh"]}</p>
                </div>'''
            )
        elif t == "blockquote":
            body_parts.append(
                f'''<blockquote class="bilingual-quote">
                  <div class="bilingual-block">
                    <p class="lang-en" lang="en">{item["en"]}</p>
                    <p class="lang-zh" lang="zh-CN">{item["zh"]}</p>
                  </div>
                </blockquote>'''
            )
        elif t == "pullquote":
            body_parts.append(
                f'''<aside class="pullquote" aria-label="Pull quote">
                  <div class="pullquote-mark" aria-hidden="true">“</div>
                  <p class="pq-en lang-en" lang="en">{item["en"]}</p>
                  <p class="pq-zh lang-zh" lang="zh-CN">{item["zh"]}</p>
                </aside>'''
            )
        elif t == "figure":
            uri = img_uris[item["image"]]
            alt = item["alt"].replace('"', "&quot;")
            body_parts.append(
                f'''<figure class="essay-figure">
                  <div class="figure-frame" role="button" tabindex="0" aria-label="点击放大查看插图" data-lightbox-trigger="1">
                    <img src="{uri}" alt="{alt}" loading="lazy" />
                    <span class="zoom-hint">点击查看大图</span>
                  </div>
                  <figcaption>
                    <span class="cap-zh lang-zh">{item["caption_zh"]}</span>
                    <span class="cap-en lang-en">{item["caption_en"]}</span>
                  </figcaption>
                </figure>'''
            )
        elif t == "video":
            vid = item["youtube_id"]
            thumb_uri = img_uris[item["thumb"]]
            body_parts.append(
                f'''<figure class="essay-video" data-youtube-id="{vid}">
                  <div class="video-shell" id="video-shell-{vid}">
                    <img class="video-thumb" src="{thumb_uri}" alt="{item['title_en']}" loading="lazy" />
                    <div class="video-overlay">
                      <button type="button" class="video-play-btn" onclick="loadYouTube('{vid}')" aria-label="播放 YouTube 视频">
                        <svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
                        <span>播放原视频片段</span>
                      </button>
                      <a class="video-ext-link" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">在 YouTube 打开 ↗</a>
                    </div>
                  </div>
                  <figcaption>
                    <span class="cap-zh lang-zh">{item["title_zh"]}</span>
                    <span class="cap-en lang-en">{item["title_en"]} — {item["author"]}</span>
                  </figcaption>
                </figure>'''
            )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="paper" data-mode="stacked" data-order="en-zh" data-font="sans" data-size="18">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{meta["title_zh"]} — {meta["title_en"]} | Aeon 双语精读</title>
  <style>
    :root {{
      --font-en: "Charter", "Iowan Old Style", "Georgia", "Cambria", "Times New Roman", serif;
      --font-zh-sans: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, sans-serif;
      --font-zh-serif: "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", "SimSun", Georgia, serif;
      --font-ui: -apple-system, BlinkMacSystemFont, "PingFang SC", "SF Pro Text", "Helvetica Neue", sans-serif;
      --font-mono: ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;
      --radius: 12px;
      --measure: 740px;
      --measure-wide: 1120px;
      --transition: 200ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    /* Themes */
    html[data-theme="paper"] {{
      --bg: #FAF7F2;
      --bg-elev: rgba(250, 247, 242, 0.92);
      --surface: #F2EDE4;
      --surface-hover: #EAE3D7;
      --ink: #1F1D1A;
      --ink-en: #4F4A42;
      --muted: #766F65;
      --border: rgba(31, 29, 26, 0.11);
      --border-strong: rgba(31, 29, 26, 0.2);
      --accent: #9C2B2B;
      --accent-soft: rgba(156, 43, 43, 0.08);
      --highlight: rgba(156, 43, 43, 0.035);
      --shadow: 0 10px 30px rgba(31, 29, 26, 0.08);
    }}

    html[data-theme="light"] {{
      --bg: #FFFFFF;
      --bg-elev: rgba(255, 255, 255, 0.92);
      --surface: #F6F6F7;
      --surface-hover: #ECECEE;
      --ink: #18181B;
      --ink-en: #4B4B55;
      --muted: #71717A;
      --border: rgba(24, 24, 27, 0.1);
      --border-strong: rgba(24, 24, 27, 0.18);
      --accent: #9B2C2C;
      --accent-soft: rgba(155, 44, 44, 0.08);
      --highlight: rgba(155, 44, 44, 0.03);
      --shadow: 0 10px 30px rgba(0, 0, 0, 0.07);
    }}

    html[data-theme="dark"] {{
      --bg: #151517;
      --bg-elev: rgba(21, 21, 23, 0.92);
      --surface: #1F1F23;
      --surface-hover: #2A2A30;
      --ink: #ECE8E0;
      --ink-en: #ACA599;
      --muted: #827C72;
      --border: rgba(236, 232, 224, 0.11);
      --border-strong: rgba(236, 232, 224, 0.2);
      --accent: #E27D6A;
      --accent-soft: rgba(226, 125, 106, 0.13);
      --highlight: rgba(226, 125, 106, 0.06);
      --shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
    }}

    /* Font size scale (7 levels: 14px .. 26px, default 18px) */
    :root {{ --fs-zh: 18px; --fs-en: 17px; }}
    html[data-size="14"] {{ --fs-zh: 14px; --fs-en: 13.5px; }}
    html[data-size="16"] {{ --fs-zh: 16px; --fs-en: 15px; }}
    html[data-size="18"] {{ --fs-zh: 18px; --fs-en: 17px; }}
    html[data-size="20"] {{ --fs-zh: 20px; --fs-en: 18.5px; }}
    html[data-size="22"] {{ --fs-zh: 22px; --fs-en: 20.5px; }}
    html[data-size="24"] {{ --fs-zh: 24px; --fs-en: 22px; }}
    html[data-size="26"] {{ --fs-zh: 26px; --fs-en: 24px; }}

    /* Font family for Chinese */
    html[data-font="sans"] {{ --font-zh: var(--font-zh-sans); }}
    html[data-font="serif"] {{ --font-zh: var(--font-zh-serif); }}

    * {{ box-sizing: border-box; }}

    html {{
      scroll-behavior: smooth;
      background: var(--bg);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
    }}

    body {{
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-zh);
      transition: background var(--transition), color var(--transition);
    }}

    /* Progress Bar */
    .progress-track {{
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
      z-index: 1000;
      background: transparent;
      pointer-events: none;
    }}
    .progress-fill {{
      height: 100%;
      width: 0%;
      background: var(--accent);
      transition: width 80ms linear;
    }}

    /* Sticky Top Reader Bar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 900;
      background: var(--bg-elev);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
      transition: background var(--transition), border-color var(--transition);
    }}
    .topbar-inner {{
      max-width: var(--measure-wide);
      margin: 0 auto;
      padding: 10px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .topbar-left {{
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}
    .brand-pill {{
      font-family: var(--font-en);
      font-weight: 700;
      font-size: 13px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      text-decoration: none;
      padding: 4px 9px;
      border-radius: 6px;
      background: var(--accent-soft);
      white-space: nowrap;
    }}
    .topbar-title {{
      font-family: var(--font-ui);
      font-size: 13.5px;
      font-weight: 500;
      color: var(--muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 240px;
    }}
    .controls {{
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }}
    .seg-group {{
      display: inline-flex;
      background: var(--surface);
      padding: 3px;
      border-radius: 9px;
      border: 1px solid var(--border);
      gap: 2px;
    }}
    .ctrl-btn {{
      appearance: none;
      border: none;
      background: transparent;
      color: var(--muted);
      font-family: var(--font-ui);
      font-size: 12.5px;
      font-weight: 500;
      padding: 5px 10px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 150ms ease;
      white-space: nowrap;
      line-height: 1.2;
    }}
    .ctrl-btn:hover {{
      color: var(--ink);
      background: var(--surface-hover);
    }}
    .ctrl-btn.active {{
      background: var(--bg);
      color: var(--accent);
      font-weight: 600;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    }}
    .ctrl-btn:disabled {{
      opacity: 0.35;
      cursor: not-allowed;
      pointer-events: none;
    }}
    .size-readout {{
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--muted);
      padding: 0 5px;
      display: inline-flex;
      align-items: center;
      user-select: none;
      min-width: 34px;
      justify-content: center;
    }}
    .icon-btn {{
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-ui);
      font-size: 12.5px;
      font-weight: 500;
      padding: 6px 10px;
      border-radius: 8px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 150ms ease;
      line-height: 1.2;
    }}
    .icon-btn:hover {{
      background: var(--surface-hover);
      border-color: var(--border-strong);
    }}
    .icon-btn.active {{
      border-color: var(--accent);
      color: var(--accent);
      background: var(--accent-soft);
    }}

    /* TOC Drawer */
    .toc-backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.35);
      backdrop-filter: blur(2px);
      z-index: 950;
      opacity: 0;
      pointer-events: none;
      transition: opacity 200ms ease;
    }}
    .toc-backdrop.open {{
      opacity: 1;
      pointer-events: auto;
    }}
    .toc-drawer {{
      position: fixed;
      top: 0;
      left: 0;
      bottom: 0;
      width: min(360px, 88vw);
      background: var(--bg);
      border-right: 1px solid var(--border);
      z-index: 960;
      padding: 24px 20px;
      transform: translateX(-100%);
      transition: transform 260ms cubic-bezier(0.22, 1, 0.36, 1);
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow);
      overflow-y: auto;
    }}
    .toc-drawer.open {{
      transform: translateX(0);
    }}
    .toc-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 14px;
      margin-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }}
    .toc-header h3 {{
      margin: 0;
      font-family: var(--font-ui);
      font-size: 14px;
      font-weight: 600;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .toc-close {{
      appearance: none;
      border: none;
      background: var(--surface);
      color: var(--ink);
      width: 30px;
      height: 30px;
      border-radius: 50%;
      cursor: pointer;
      font-size: 16px;
      display: grid;
      place-items: center;
    }}
    .toc-link {{
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 12px 12px;
      border-radius: 10px;
      text-decoration: none;
      color: var(--ink);
      margin-bottom: 4px;
      transition: background 150ms ease;
    }}
    .toc-link:hover, .toc-link.current {{
      background: var(--surface);
    }}
    .toc-link.current .toc-num {{
      background: var(--accent);
      color: #fff;
    }}
    .toc-num {{
      flex: 0 0 auto;
      font-family: var(--font-en);
      font-size: 12px;
      font-weight: 700;
      width: 26px;
      height: 26px;
      border-radius: 6px;
      background: var(--accent-soft);
      color: var(--accent);
      display: grid;
      place-items: center;
      margin-top: 2px;
    }}
    .toc-text {{
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .toc-zh {{
      font-size: 14.5px;
      font-weight: 600;
      line-height: 1.4;
    }}
    .toc-en {{
      font-family: var(--font-en);
      font-size: 12.5px;
      color: var(--muted);
    }}
    .toc-footer {{
      margin-top: auto;
      padding-top: 18px;
      border-top: 1px solid var(--border);
      font-family: var(--font-ui);
      font-size: 12.5px;
      color: var(--muted);
      line-height: 1.6;
    }}

    /* Main Container */
    .page-wrap {{
      max-width: var(--measure);
      margin: 0 auto;
      padding: 44px 24px 96px;
      transition: max-width 250ms ease;
    }}
    html[data-mode="side-by-side"] .page-wrap {{
      max-width: var(--measure-wide);
    }}

    /* Essay Header */
    .essay-header {{
      max-width: var(--measure);
      margin: 0 auto 38px;
    }}
    .category-line {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-family: var(--font-ui);
      font-size: 12.5px;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 600;
      margin-bottom: 18px;
    }}
    .category-dot {{
      width: 4px;
      height: 4px;
      border-radius: 50%;
      background: var(--accent);
      opacity: 0.5;
    }}
    .essay-title-en {{
      font-family: var(--font-en);
      font-size: clamp(2.2rem, 5vw, 3.35rem);
      font-weight: 700;
      line-height: 1.08;
      letter-spacing: -0.02em;
      margin: 0 0 12px;
      color: var(--ink);
    }}
    .essay-title-zh {{
      font-family: var(--font-zh-serif);
      font-size: clamp(1.65rem, 3.6vw, 2.35rem);
      font-weight: 700;
      line-height: 1.28;
      margin: 0 0 12px;
      color: var(--ink);
    }}
    .essay-headline-note {{
      font-family: var(--font-ui);
      font-size: 13.5px;
      color: var(--muted);
      margin: 0 0 22px;
      padding-left: 12px;
      border-left: 2.5px solid var(--accent);
      line-height: 1.55;
    }}
    .essay-standfirst {{
      margin: 0 0 26px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .standfirst-en {{
      font-family: var(--font-en);
      font-size: calc(var(--fs-en) * 1.12);
      line-height: 1.55;
      color: var(--ink-en);
      margin: 0;
    }}
    .standfirst-zh {{
      font-size: calc(var(--fs-zh) * 1.06);
      line-height: 1.72;
      color: var(--ink);
      margin: 0;
      font-weight: 500;
    }}
    .byline-bar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 18px;
      padding: 14px 0;
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      font-family: var(--font-ui);
      font-size: 13.5px;
      color: var(--muted);
    }}
    .byline-author {{
      color: var(--ink);
      font-weight: 600;
    }}
    .byline-bar a {{
      color: var(--accent);
      text-decoration: none;
    }}
    .byline-bar a:hover {{
      text-decoration: underline;
    }}

    /* Hero Image */
    .hero-figure {{
      margin: 0 auto 48px;
      max-width: 920px;
    }}
    .hero-figure .figure-frame {{
      border-radius: 14px;
      overflow: hidden;
      background: var(--surface);
      box-shadow: var(--shadow);
      position: relative;
      cursor: zoom-in;
    }}
    .hero-figure img {{
      display: block;
      width: 100%;
      height: auto;
      max-height: 560px;
      object-fit: cover;
    }}
    .hero-figure figcaption {{
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;
      font-family: var(--font-ui);
      font-size: 12.5px;
      color: var(--muted);
    }}

    /* Section Divider */
    .section-anchor {{
      scroll-margin-top: 84px;
    }}
    .section-divider {{
      display: flex;
      align-items: center;
      gap: 16px;
      margin: 54px auto 34px;
      max-width: var(--measure);
      scroll-margin-top: 88px;
    }}
    html[data-mode="side-by-side"] .section-divider {{
      max-width: var(--measure-wide);
    }}
    .divider-line {{
      flex: 1;
      height: 1px;
      background: var(--border);
    }}
    .divider-badge {{
      font-family: var(--font-ui);
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.03em;
      color: var(--accent);
      background: var(--accent-soft);
      padding: 5px 14px;
      border-radius: 999px;
      white-space: nowrap;
    }}

    /* Bilingual Paragraph Block */
    .bilingual-block {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin: 0 0 28px;
      padding: 10px 14px;
      margin-left: -14px;
      margin-right: -14px;
      border-radius: 10px;
      border-left: 2.5px solid transparent;
      transition: background 180ms ease, border-color 180ms ease;
    }}
    .bilingual-block:hover {{
      background: var(--highlight);
      border-left-color: var(--accent);
    }}
    .bilingual-block p {{
      margin: 0;
    }}
    .bilingual-block .lang-en {{
      font-family: var(--font-en);
      font-size: var(--fs-en);
      line-height: 1.72;
      color: var(--ink-en);
      letter-spacing: 0.005em;
    }}
    .bilingual-block .lang-zh {{
      font-family: var(--font-zh);
      font-size: var(--fs-zh);
      line-height: 1.9;
      color: var(--ink);
      letter-spacing: 0.015em;
      text-align: justify;
    }}

    /* Dropcap for section openings */
    .bilingual-block.has-dropcap .lang-en::first-letter {{
      font-family: var(--font-en);
      float: left;
      font-size: 3.3em;
      line-height: 0.86;
      padding-right: 9px;
      padding-top: 4px;
      font-weight: 700;
      color: var(--accent);
    }}

    /* Order Toggle: Chinese First vs English First (Stacked) */
    html[data-mode="stacked"][data-order="zh-en"] .bilingual-block {{
      flex-direction: column-reverse;
    }}
    html[data-mode="stacked"][data-order="zh-en"] .bilingual-block .lang-en {{
      font-size: calc(var(--fs-en) * 0.94);
      opacity: 0.88;
    }}

    /* Side-by-side Mode */
    @media (min-width: 620px) {{
      html[data-mode="side-by-side"] .bilingual-block {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 24px;
        align-items: start;
        padding: 14px 16px;
        margin-left: -16px;
        margin-right: -16px;
        margin-bottom: 22px;
      }}
      html[data-mode="side-by-side"][data-order="zh-en"] .bilingual-block .lang-zh {{
        order: -1;
      }}
      html[data-mode="side-by-side"] .bilingual-block .lang-en {{
        color: var(--ink);
        opacity: 0.88;
      }}
    }}
    @media (min-width: 960px) {{
      html[data-mode="side-by-side"] .bilingual-block {{
        gap: 36px;
        padding: 14px 18px;
        margin-left: -18px;
        margin-right: -18px;
      }}
    }}

    /* Monolingual Modes */
    html[data-mode="zh-only"] .lang-en {{
      display: none !important;
    }}
    html[data-mode="zh-only"] .bilingual-block {{
      margin-bottom: 20px;
    }}
    html[data-mode="zh-only"] .bilingual-block:hover {{
      background: transparent;
      border-left-color: transparent;
    }}
    html[data-mode="en-only"] .lang-zh {{
      display: none !important;
    }}
    html[data-mode="en-only"] .bilingual-block .lang-en {{
      color: var(--ink);
      font-size: calc(var(--fs-en) * 1.04);
      line-height: 1.78;
    }}
    html[data-mode="en-only"] .bilingual-block {{
      margin-bottom: 20px;
    }}
    html[data-mode="en-only"] .bilingual-block:hover {{
      background: transparent;
      border-left-color: transparent;
    }}

    /* Links inside essay */
    .essay-body a {{
      color: var(--accent);
      text-decoration: underline;
      text-decoration-thickness: 1px;
      text-underline-offset: 3px;
      text-decoration-color: color-mix(in srgb, var(--accent) 45%, transparent);
      transition: text-decoration-color 150ms ease, opacity 150ms ease;
    }}
    .essay-body a:hover {{
      text-decoration-color: var(--accent);
      opacity: 0.85;
    }}

    /* Blockquote */
    .bilingual-quote {{
      margin: 34px 0 34px 0;
      padding: 20px 24px;
      background: var(--surface);
      border-left: 3.5px solid var(--accent);
      border-radius: 0 12px 12px 0;
    }}
    .bilingual-quote .bilingual-block {{
      margin: 0;
      padding: 0;
      border-left: none;
    }}
    .bilingual-quote .bilingual-block:hover {{
      background: transparent;
    }}
    .bilingual-quote .lang-en {{
      font-style: italic;
    }}

    /* Pull Quote */
    .pullquote {{
      margin: 44px auto;
      padding: 28px 26px;
      max-width: 680px;
      border-top: 1.5px solid var(--border-strong);
      border-bottom: 1.5px solid var(--border-strong);
      text-align: center;
      position: relative;
    }}
    .pullquote-mark {{
      font-family: var(--font-en);
      font-size: 46px;
      line-height: 0.6;
      color: var(--accent);
      opacity: 0.45;
      margin-bottom: 10px;
    }}
    .pullquote .pq-en {{
      font-family: var(--font-en);
      font-size: calc(var(--fs-en) * 1.2);
      line-height: 1.45;
      color: var(--accent);
      margin: 0 0 10px;
      font-weight: 600;
    }}
    .pullquote .pq-zh {{
      font-family: var(--font-zh-serif);
      font-size: calc(var(--fs-zh) * 1.12);
      line-height: 1.65;
      color: var(--ink);
      margin: 0;
      font-weight: 600;
    }}

    /* Inline Figures */
    .essay-figure {{
      margin: 42px auto;
      max-width: 780px;
    }}
    .figure-frame {{
      position: relative;
      border-radius: 12px;
      overflow: hidden;
      background: var(--surface);
      border: 1px solid var(--border);
      cursor: zoom-in;
      transition: transform 220ms ease, box-shadow 220ms ease;
    }}
    .figure-frame:hover {{
      box-shadow: var(--shadow);
    }}
    .figure-frame img {{
      display: block;
      width: 100%;
      height: auto;
      max-height: 680px;
      object-fit: contain;
      background: var(--surface);
    }}
    .zoom-hint {{
      position: absolute;
      right: 12px;
      bottom: 12px;
      background: rgba(20, 20, 22, 0.72);
      color: #fff;
      font-family: var(--font-ui);
      font-size: 12px;
      padding: 5px 10px;
      border-radius: 999px;
      opacity: 0;
      transform: translateY(4px);
      transition: all 180ms ease;
      pointer-events: none;
    }}
    .figure-frame:hover .zoom-hint {{
      opacity: 1;
      transform: translateY(0);
    }}
    .essay-figure figcaption,
    .essay-video figcaption {{
      margin-top: 12px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      padding-left: 12px;
      border-left: 2px solid var(--border-strong);
      font-size: 13.5px;
      line-height: 1.6;
    }}
    .cap-zh {{
      color: var(--ink);
      font-family: var(--font-ui);
    }}
    .cap-en {{
      color: var(--muted);
      font-family: var(--font-en);
      font-size: 13px;
    }}

    /* Video Embed Card */
    .essay-video {{
      margin: 42px auto;
      max-width: 740px;
    }}
    .video-shell {{
      position: relative;
      aspect-ratio: 16 / 9;
      border-radius: 12px;
      overflow: hidden;
      background: #0f0f12;
      border: 1px solid var(--border);
      box-shadow: var(--shadow);
    }}
    .video-thumb {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      opacity: 0.78;
      display: block;
      transition: transform 300ms ease, opacity 200ms ease;
    }}
    .video-shell:hover .video-thumb {{
      transform: scale(1.02);
      opacity: 0.88;
    }}
    .video-overlay {{
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 12px;
      background: radial-gradient(circle, rgba(0,0,0,0.22) 0%, rgba(0,0,0,0.58) 100%);
    }}
    .video-play-btn {{
      appearance: none;
      border: none;
      background: var(--accent);
      color: #fff;
      font-family: var(--font-ui);
      font-size: 14.5px;
      font-weight: 600;
      padding: 12px 22px;
      border-radius: 999px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
      transition: transform 160ms ease, filter 160ms ease;
    }}
    .video-play-btn:hover {{
      transform: scale(1.04);
      filter: brightness(1.08);
    }}
    .video-ext-link {{
      color: rgba(255, 255, 255, 0.9) !important;
      font-family: var(--font-ui);
      font-size: 12.5px;
      text-decoration: none !important;
      background: rgba(0, 0, 0, 0.45);
      padding: 5px 12px;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, 0.22);
    }}
    .video-ext-link:hover {{
      background: rgba(0, 0, 0, 0.72);
    }}
    .video-shell iframe {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      border: 0;
    }}

    /* Footer & Author Bio */
    .essay-footer {{
      max-width: var(--measure);
      margin: 64px auto 0;
      padding-top: 32px;
      border-top: 1.5px solid var(--border-strong);
    }}
    .bio-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 24px 26px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .bio-label {{
      font-family: var(--font-ui);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
    }}
    .bio-card p {{
      margin: 0;
      font-size: 14.5px;
      line-height: 1.75;
    }}
    .bio-card .lang-en {{
      font-family: var(--font-en);
      color: var(--ink-en);
    }}
    .colophon {{
      margin-top: 24px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      font-family: var(--font-ui);
      font-size: 13px;
      color: var(--muted);
    }}
    .colophon a {{
      color: var(--accent);
      text-decoration: none;
    }}
    .colophon a:hover {{
      text-decoration: underline;
    }}

    /* Back to Top */
    .back-top {{
      position: fixed;
      right: 22px;
      bottom: 24px;
      width: 42px;
      height: 42px;
      border-radius: 50%;
      border: 1px solid var(--border-strong);
      background: var(--bg-elev);
      color: var(--ink);
      cursor: pointer;
      display: grid;
      place-items: center;
      box-shadow: var(--shadow);
      opacity: 0;
      pointer-events: none;
      transform: translateY(10px);
      transition: all 200ms ease;
      z-index: 800;
    }}
    .back-top.show {{
      opacity: 1;
      pointer-events: auto;
      transform: translateY(0);
    }}
    .back-top:hover {{
      color: var(--accent);
      border-color: var(--accent);
    }}

    /* Lightbox */
    .lightbox {{
      position: fixed;
      inset: 0;
      z-index: 1200;
      background: rgba(12, 12, 14, 0.92);
      backdrop-filter: blur(8px);
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 28px 20px;
      cursor: zoom-out;
    }}
    .lightbox.open {{
      display: flex;
    }}
    .lightbox img {{
      max-width: min(94vw, 1280px);
      max-height: 78vh;
      object-fit: contain;
      border-radius: 8px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6);
      cursor: default;
    }}
    .lightbox-cap {{
      max-width: 760px;
      margin-top: 16px;
      text-align: center;
      color: #EAE7DF;
      font-family: var(--font-ui);
      font-size: 14px;
      line-height: 1.6;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .lightbox-cap .cap-zh {{ color: #F5F2EB; }}
    .lightbox-cap .cap-en,
    .lightbox-cap .lb-en {{
      display: block;
      font-family: var(--font-en);
      font-size: 13px;
      color: #A8A298;
    }}
    .lightbox-cap a {{ color: #F09C8C; }}
    .lightbox-close {{
      position: fixed;
      top: 18px;
      right: 22px;
      width: 40px;
      height: 40px;
      border-radius: 50%;
      border: 1px solid rgba(255, 255, 255, 0.22);
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
      font-size: 20px;
      cursor: pointer;
      display: grid;
      place-items: center;
    }}

    /* Mobile tweaks */
    @media (max-width: 619px) {{
      .topbar-title {{ display: none; }}
      .topbar-inner {{ padding: 8px 12px; gap: 8px; }}
      .page-wrap {{ padding: 28px 16px 80px; }}
      .bilingual-block {{ margin-left: -8px; margin-right: -8px; padding: 8px 10px; }}
      .ctrl-btn {{ padding: 5px 8px; font-size: 12px; }}
      .hide-mobile {{ display: none !important; }}
      .divider-badge {{ font-size: 12px; padding: 4px 11px; white-space: normal; text-align: center; }}
    }}

    @media print {{
      .topbar, .toc-drawer, .toc-backdrop, .back-top, .progress-track, .zoom-hint {{ display: none !important; }}
      body {{ background: #fff; color: #000; }}
      .page-wrap {{ max-width: 100%; padding: 0; }}
    }}
  </style>
</head>
<body>
  <div class="progress-track" aria-hidden="true"><div class="progress-fill" id="progressFill"></div></div>

  <!-- Sticky Topbar -->
  <header class="topbar">
    <div class="topbar-inner">
      <div class="topbar-left">
        {home_link_html}
        <button type="button" class="icon-btn" id="tocToggle" aria-label="打开目录">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="15" y2="12"/><line x1="3" y1="18" x2="19" y2="18"/></svg>
          <span>目录</span>
        </button>
        <a class="brand-pill" href="{meta['url']}" target="_blank" rel="noopener">Aeon</a>
        <span class="topbar-title">{meta["title_zh"]}</span>
      </div>

      <div class="controls">
        <!-- Reading Mode -->
        <div class="seg-group" role="group" aria-label="阅读模式">
          <button type="button" class="ctrl-btn active" data-set-mode="stacked">逐段对照</button>
          <button type="button" class="ctrl-btn hide-mobile" data-set-mode="side-by-side">双栏</button>
          <button type="button" class="ctrl-btn" data-set-mode="zh-only">仅中文</button>
          <button type="button" class="ctrl-btn" data-set-mode="en-only">仅英文</button>
        </div>

        <!-- Order Toggle -->
        <button type="button" class="icon-btn" id="orderBtn" title="切换中英文上下/左右顺序">英 / 中</button>

        <!-- Font Style -->
        <button type="button" class="icon-btn" id="fontBtn" title="切换中文字体（无衬线/宋体）">宋体</button>

        <!-- Font Size -->
        <div class="seg-group" role="group" aria-label="字号调节">
          <button type="button" class="ctrl-btn" id="sizeDec" title="缩小字号">A-</button>
          <span class="size-readout" id="sizeReadout" title="当前正文字号">18</span>
          <button type="button" class="ctrl-btn" id="sizeInc" title="放大字号">A+</button>
        </div>

        <!-- Theme -->
        <div class="seg-group" role="group" aria-label="阅读主题">
          <button type="button" class="ctrl-btn active" data-set-theme="paper" title="暖纸模式">暖纸</button>
          <button type="button" class="ctrl-btn" data-set-theme="light" title="浅色模式">亮白</button>
          <button type="button" class="ctrl-btn" data-set-theme="dark" title="深色模式">深色</button>
        </div>
      </div>
    </div>
  </header>

  <!-- TOC Drawer -->
  <div class="toc-backdrop" id="tocBackdrop"></div>
  <nav class="toc-drawer" id="tocDrawer" aria-label="文章章节目录">
    <div class="toc-header">
      <h3>章节导航 · CONTENTS</h3>
      <button type="button" class="toc-close" id="tocClose" aria-label="关闭目录">×</button>
    </div>
    {"".join(toc_items_html)}
    <div class="toc-footer">
      <div>快捷键提示：</div>
      <div><code>1</code> 逐段 · <code>2</code> 双栏 · <code>3</code> 仅中文 · <code>4</code> 仅英文</div>
      <div><code>D</code> 切换深色 · <code>S</code> 切换英/中顺序</div>
    </div>
  </nav>

  <!-- Main Article -->
  <main class="page-wrap">
    <header class="essay-header">
      <div class="category-line">
        <span>{meta["source"]}</span>
        <span class="category-dot"></span>
        <span>{meta["category_zh"]}</span>
        <span class="category-dot"></span>
        <span>{meta["date_zh"]}</span>
      </div>

      <h1 class="essay-title-en" lang="en">{meta["title_en"]}</h1>
      <div class="essay-title-zh" lang="zh-CN">{meta["title_zh"]}</div>

      <p class="essay-headline-note">
        <strong>{meta["headline_zh"]}</strong><br/>
        <span style="font-family: var(--font-en);">{meta["headline_en"]}</span>
      </p>

      <div class="essay-standfirst">
        <p class="standfirst-en lang-en" lang="en">{meta["subtitle_en"]}</p>
        <p class="standfirst-zh lang-zh" lang="zh-CN">{meta["subtitle_zh"]}</p>
      </div>

      <div class="byline-bar">
        <span class="byline-author">文 / {meta["author_zh"]}</span>
        <span>{meta["editor_zh"]}</span>
        <span>{meta["read_time_zh"]}</span>
        <a href="{meta['url']}" target="_blank" rel="noopener">查看 Aeon 原文 ↗</a>
      </div>
    </header>

    <figure class="hero-figure">
      <div class="figure-frame" role="button" tabindex="0" aria-label="点击放大查看题图" data-lightbox-trigger="1">
        <img src="{hero_uri}" alt="{meta['hero_alt']}" />
        <span class="zoom-hint">点击查看大图</span>
      </div>
      <figcaption>
        <span>{meta["hero_credit_zh"]}</span>
        <span style="font-family: var(--font-en);">{meta["hero_credit_en"]}</span>
      </figcaption>
    </figure>

    <article class="essay-body">
      {"".join(body_parts)}
    </article>

    <footer class="essay-footer">
      <div class="bio-card">
        <span class="bio-label">关于作者 · About the Author</span>
        <p class="lang-zh" lang="zh-CN">{meta["author_bio_zh"]}</p>
        <p class="lang-en" lang="en">{meta["author_bio_en"]}</p>
      </div>
      <div class="colophon">
        <span>原文发表于 <a href="{meta['url']}" target="_blank" rel="noopener">Aeon Essays</a>（{meta["date_zh"]}）</span>
        <span>中英双语排版 · 完整保留原文插图与参考链接</span>
      </div>
    </footer>
  </main>

  <!-- Back to top -->
  <button type="button" class="back-top" id="backTop" aria-label="回到顶部" title="回到顶部">
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="18 15 12 9 6 15"/></svg>
  </button>

  <!-- Lightbox -->
  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="插图大图预览">
    <button type="button" class="lightbox-close" id="lightboxClose" aria-label="关闭大图">×</button>
    <img id="lightboxImg" src="" alt="" />
    <div class="lightbox-cap" id="lightboxCap"></div>
  </div>

  <script>
    (function() {{
      const root = document.documentElement;
      const STORAGE_KEY = 'aeon_bilingual_prefs_v1';
      const sizes = [14, 16, 18, 20, 22, 24, 26];
      const legacySizeMap = {{ sm: 16, md: 18, lg: 20, xl: 22 }};

      function loadPrefs() {{
        const defaults = {{
          theme: 'paper',
          mode: 'stacked',
          order: 'en-zh',
          font: 'sans',
          size: 18
        }};
        try {{
          const raw = window.localStorage && window.localStorage.getItem(STORAGE_KEY);
          if (raw) {{
            const parsed = Object.assign(defaults, JSON.parse(raw));
            if (typeof parsed.size === 'string' && legacySizeMap[parsed.size]) {{
              parsed.size = legacySizeMap[parsed.size];
            }}
            parsed.size = Number(parsed.size);
            if (!sizes.includes(parsed.size)) parsed.size = 18;
            return parsed;
          }}
        }} catch (e) {{}}
        return defaults;
      }}

      const prefs = loadPrefs();

      function savePrefs() {{
        try {{
          if (window.localStorage) {{
            window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs));
          }}
        }} catch (e) {{}}
      }}

      function applyPrefs() {{
        const sz = sizes.includes(Number(prefs.size)) ? Number(prefs.size) : 18;
        prefs.size = sz;
        const enSz = Math.round(sz * 0.93 * 2) / 2;

        root.setAttribute('data-theme', prefs.theme);
        root.setAttribute('data-mode', prefs.mode);
        root.setAttribute('data-order', prefs.order);
        root.setAttribute('data-font', prefs.font);
        root.setAttribute('data-size', String(sz));
        root.style.setProperty('--fs-zh', sz + 'px');
        root.style.setProperty('--fs-en', enSz + 'px');

        document.querySelectorAll('[data-set-mode]').forEach(btn => {{
          btn.classList.toggle('active', btn.dataset.setMode === prefs.mode);
        }});
        document.querySelectorAll('[data-set-theme]').forEach(btn => {{
          btn.classList.toggle('active', btn.dataset.setTheme === prefs.theme);
        }});

        const orderBtn = document.getElementById('orderBtn');
        orderBtn.textContent = prefs.order === 'en-zh' ? '英 / 中' : '中 / 英';
        orderBtn.style.display = (prefs.mode === 'zh-only' || prefs.mode === 'en-only') ? 'none' : '';

        const fontBtn = document.getElementById('fontBtn');
        fontBtn.textContent = prefs.font === 'sans' ? '宋体' : '黑体';
        fontBtn.classList.toggle('active', prefs.font === 'serif');

        const sizeIdx = sizes.indexOf(sz);
        const sizeReadout = document.getElementById('sizeReadout');
        if (sizeReadout) sizeReadout.textContent = sz + 'px';
        const decBtn = document.getElementById('sizeDec');
        const incBtn = document.getElementById('sizeInc');
        if (decBtn) decBtn.disabled = sizeIdx <= 0;
        if (incBtn) incBtn.disabled = sizeIdx >= sizes.length - 1;
      }}

      applyPrefs();

      // Mode buttons
      document.querySelectorAll('[data-set-mode]').forEach(btn => {{
        btn.addEventListener('click', () => {{
          prefs.mode = btn.dataset.setMode;
          applyPrefs();
          savePrefs();
        }});
      }});

      // Theme buttons
      document.querySelectorAll('[data-set-theme]').forEach(btn => {{
        btn.addEventListener('click', () => {{
          prefs.theme = btn.dataset.setTheme;
          applyPrefs();
          savePrefs();
        }});
      }});

      // Order toggle
      document.getElementById('orderBtn').addEventListener('click', () => {{
        prefs.order = prefs.order === 'en-zh' ? 'zh-en' : 'en-zh';
        applyPrefs();
        savePrefs();
      }});

      // Font toggle
      document.getElementById('fontBtn').addEventListener('click', () => {{
        prefs.font = prefs.font === 'sans' ? 'serif' : 'sans';
        applyPrefs();
        savePrefs();
      }});

      // Size buttons
      document.getElementById('sizeDec').addEventListener('click', () => {{
        const i = sizes.indexOf(prefs.size);
        if (i > 0) {{ prefs.size = sizes[i - 1]; applyPrefs(); savePrefs(); }}
      }});
      document.getElementById('sizeInc').addEventListener('click', () => {{
        const i = sizes.indexOf(prefs.size);
        if (i < sizes.length - 1) {{ prefs.size = sizes[i + 1]; applyPrefs(); savePrefs(); }}
      }});

      // TOC Drawer
      const tocDrawer = document.getElementById('tocDrawer');
      const tocBackdrop = document.getElementById('tocBackdrop');
      function openToc() {{
        tocDrawer.classList.add('open');
        tocBackdrop.classList.add('open');
      }}
      function closeToc() {{
        tocDrawer.classList.remove('open');
        tocBackdrop.classList.remove('open');
      }}
      document.getElementById('tocToggle').addEventListener('click', openToc);
      document.getElementById('tocClose').addEventListener('click', closeToc);
      tocBackdrop.addEventListener('click', closeToc);
      document.querySelectorAll('.toc-link').forEach(link => {{
        link.addEventListener('click', closeToc);
      }});

      // Progress bar & Back to top & active TOC section
      const progressFill = document.getElementById('progressFill');
      const backTop = document.getElementById('backTop');
      const anchors = Array.from(document.querySelectorAll('[data-section-anchor]'));
      const tocLinks = Array.from(document.querySelectorAll('.toc-link'));

      function onScroll() {{
        const scrollTop = window.scrollY || document.documentElement.scrollTop;
        const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        const pct = Math.min(100, Math.max(0, (scrollTop / maxScroll) * 100));
        progressFill.style.width = pct.toFixed(2) + '%';
        backTop.classList.toggle('show', scrollTop > 480);

        let currentId = anchors.length ? anchors[0].dataset.sectionAnchor : '';
        for (const el of anchors) {{
          if (el.getBoundingClientRect().top <= 140) {{
            currentId = el.dataset.sectionAnchor;
          }}
        }}
        tocLinks.forEach(a => a.classList.toggle('current', a.dataset.section === currentId));
      }}
      window.addEventListener('scroll', onScroll, {{ passive: true }});
      onScroll();

      backTop.addEventListener('click', () => window.scrollTo({{ top: 0, behavior: 'smooth' }}));

      // Lightbox
      const lightbox = document.getElementById('lightbox');
      const lightboxImg = document.getElementById('lightboxImg');
      const lightboxCap = document.getElementById('lightboxCap');
      function openLightbox(src, capHtml) {{
        lightboxImg.src = src;
        lightboxCap.innerHTML = capHtml || '';
        lightbox.classList.add('open');
      }}
      function closeLightbox() {{
        lightbox.classList.remove('open');
      }}
      document.querySelectorAll('[data-lightbox-trigger]').forEach(el => {{
        const handler = () => {{
          const img = el.querySelector('img');
          const fig = el.closest('figure');
          const cap = fig ? fig.querySelector('figcaption') : null;
          if (img) openLightbox(img.src, cap ? cap.innerHTML : '');
        }};
        el.addEventListener('click', handler);
        el.addEventListener('keydown', e => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); handler(); }} }});
      }});
      lightbox.addEventListener('click', e => {{ if (e.target === lightbox || e.target.id === 'lightboxClose') closeLightbox(); }});
      lightboxImg.addEventListener('click', e => e.stopPropagation());

      // Keyboard shortcuts
      window.addEventListener('keydown', e => {{
        if (e.key === 'Escape') {{ closeLightbox(); closeToc(); return; }}
        if (e.metaKey || e.ctrlKey || e.altKey || ['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
        if (e.key === '1') {{ prefs.mode = 'stacked'; applyPrefs(); savePrefs(); }}
        else if (e.key === '2' && window.innerWidth >= 620) {{ prefs.mode = 'side-by-side'; applyPrefs(); savePrefs(); }}
        else if (e.key === '3') {{ prefs.mode = 'zh-only'; applyPrefs(); savePrefs(); }}
        else if (e.key === '4') {{ prefs.mode = 'en-only'; applyPrefs(); savePrefs(); }}
        else if (e.key.toLowerCase() === 'd') {{ prefs.theme = prefs.theme === 'dark' ? 'paper' : 'dark'; applyPrefs(); savePrefs(); }}
        else if (e.key.toLowerCase() === 's') {{ prefs.order = prefs.order === 'en-zh' ? 'zh-en' : 'en-zh'; applyPrefs(); savePrefs(); }}
      }});
    }})();

    // Load YouTube iframe on demand
    window.loadYouTube = function(vid) {{
      const shell = document.getElementById('video-shell-' + vid);
      if (!shell) return;
      shell.innerHTML = '<iframe src="https://www.youtube.com/embed/' + vid + '?autoplay=1&rel=0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen title="YouTube video"></iframe>';
    }};
  </script>
</body>
</html>
'''
    return html, para_idx


def build():
    WEB_OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OFFLINE_OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

    web_img_dir = WEB_OUT_HTML.parent / "images"
    web_img_dir.mkdir(parents=True, exist_ok=True)
    for fname in ["hero.jpg", "eniac.jpg", "altair.jpg", "startrek_yt.jpg"]:
        src = IMG_DIR / fname
        if src.exists():
            (web_img_dir / fname).write_bytes(src.read_bytes())

    web_html, para_idx = render_html(embed_images=False, include_home_link=True)
    WEB_OUT_HTML.write_text(web_html, encoding="utf-8")
    print(f"Generated web:     {WEB_OUT_HTML} ({WEB_OUT_HTML.stat().st_size / 1024:.1f} KB), {para_idx} paragraphs")

    offline_html, _ = render_html(embed_images=True, include_home_link=False)
    OFFLINE_OUT_HTML.write_text(offline_html, encoding="utf-8")
    print(f"Generated offline: {OFFLINE_OUT_HTML} ({OFFLINE_OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build()
