#!/usr/bin/env python3
import base64
import html as htmllib
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ARTICLE_DIR = Path(__file__).resolve().parent
IMG_DIR = ARTICLE_DIR / "images"
CONTENT_PATH = ARTICLE_DIR / "content.json"
WEB_OUT_HTML = ROOT_DIR / "docs" / "lenny-simon-willison" / "index.html"
OFFLINE_OUT_HTML = ROOT_DIR / "dist" / "编码已被解决-SimonWillison双语播客.html"

CHAPTER_ZH = {
    "Teaser": "精彩抢先看",
    "Welcome back: the 50x productivity claim": "欢迎回归：「50 倍生产力」究竟意味着什么",
    "Will we still need engineers?": "我们还需要软件工程师吗？",
    "AI mania": "「AI 狂热」（AI Mania）",
    "What Claude Fable 5.2 unlocked": "Claude Fable 5.2 解锁了什么",
    "Anthropic vs. OpenAI, and AI-built games that are fun": "Anthropic 与 OpenAI 之争，以及真正好玩的 AI 制作游戏",
    "3D modeling, robotics, and world models": "3D 建模、机器人与世界模型",
    "The games inflection point": "游戏开发的拐点",
    "The beep-in-a-box project": "「盒中哔哔器」（beep-in-a-box）实验",
    "The harder the problem, the better": "问题越难，AI 越显威力",
    "How to vibe code your first game": "如何用「氛围编程」做出你的第一款游戏",
    "Retention, competition, and the lost moat": "留存、竞争与正在消失的软件护城河",
    "“Deep blue” and intellectual exhaustion": "「深蓝焦虑」（Deep Blue）与脑力透支",
    "Managing agents like a team lead": "像技术主管一样管理编程智能体",
    "Deep blue beyond software: careers and math": "超越软件行业的「深蓝焦虑」：职业与数学",
    "The cybersecurity avalanche": "网络安全雪崩",
    "Prompt injection may be solved": "提示词注入或许终于迎来了转机",
    "Predictions for 2027": "2027 年趋势预测",
    "Recursive self-improvement": "递归自我改进",
    "Will things be OK?": "一切最终会好起来吗？",
    "Grading last year’s predictions": "复盘去年的预测成绩单",
    "A plug for Python": "最后，再为 Python 打一次广告",
}


def img_to_data_uri(filename: str) -> str:
    src = IMG_DIR / filename
    raw = src.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    ext = src.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    return f"data:image/{mime};base64,{b64}"


def esc_text(s: str) -> str:
    return htmllib.escape(s).replace("\n\n", "<br><br>").replace("\n", "<br>")


def render_html(embed_images: bool = False, include_home_link: bool = True) -> tuple[str, int]:
    data = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    meta = data["meta"]
    chapters = data["chapters"]
    turns = data["turns"]

    def img_src(fname: str) -> str:
        return img_to_data_uri(fname) if embed_images else f"images/{fname}"

    cover_uri = img_src("cover.png")
    podcast_uri = img_src("podcast.webp")
    home_link_html = (
        '<a class="icon-btn" href="../" title="返回 Readings 书架首页" style="text-decoration:none;">← 书架</a>'
        if include_home_link
        else ""
    )

    # Map each chapter to the first turn whose ts_sec >= chapter["at"]
    chapter_before_turn = {}
    used_ch = set()
    for ci, ch in enumerate(chapters):
        target_t = None
        for t in turns:
            if t["ts_sec"] >= ch["at"]:
                target_t = t["id"]
                break
        if target_t is not None and target_t not in chapter_before_turn:
            chapter_before_turn[target_t] = (ci, ch)
            used_ch.add(ci)

    # Build TOC HTML
    toc_parts = []
    for ci, ch in enumerate(chapters):
        ch_zh = CHAPTER_ZH.get(ch["title"], ch["title"])
        toc_parts.append(
            f'''<a class="toc-link" href="#ch-{ci}" data-chapter="ch-{ci}">
              <span class="toc-time">{ch["t"]}</span>
              <span class="toc-text">
                <span class="toc-zh">{ch_zh}</span>
                <span class="toc-en">{htmllib.escape(ch["title"])}</span>
              </span>
            </a>'''
        )

    # Build Transcript HTML
    body_parts = []
    for t in turns:
        tid = t["id"]
        if tid in chapter_before_turn:
            ci, ch = chapter_before_turn[tid]
            ch_zh = CHAPTER_ZH.get(ch["title"], ch["title"])
            body_parts.append(
                f'''<section id="ch-{ci}" class="chapter-divider" data-chapter-anchor="ch-{ci}">
                  <div class="chapter-meta-row">
                    <span class="chapter-num">CH {ci + 1:02d}</span>
                    <button type="button" class="ts-pill chapter-ts" data-seek="{ch['at']}" title="从 {ch['t']} 开始播放原声">▶ {ch['t']}</button>
                  </div>
                  <h2 class="chapter-title-zh">{ch_zh}</h2>
                  <p class="chapter-title-en">{htmllib.escape(ch['title'])}</p>
                </section>'''
            )

        sp = t["speaker"] or "Speaker"
        sp_key = "simon" if "Simon" in sp else ("lenny" if "Lenny" in sp else "other")
        sp_short = "Simon Willison" if sp_key == "simon" else ("Lenny Rachitsky" if sp_key == "lenny" else sp)
        is_cont = t.get("is_cont", False) and (tid not in chapter_before_turn)
        cont_cls = " is-cont" if is_cont else ""
        speaker_html = (
            ""
            if is_cont
            else f'<span class="speaker-badge speaker-{sp_key}">{htmllib.escape(sp_short)}</span>'
        )

        body_parts.append(
            f'''<div class="turn-card{cont_cls}" id="turn-{tid}" data-ts="{t['ts_sec']}" data-speaker="{sp_key}">
              <div class="turn-head">
                {speaker_html}
                <button type="button" class="ts-pill" data-seek="{t['ts_sec']}" title="点击跳转到 {t['ts_str']} 播放原声">▶ {t['ts_str']}</button>
              </div>
              <div class="bilingual-block">
                <p class="lang-en" lang="en">{esc_text(t['en'])}</p>
                <p class="lang-zh" lang="zh-CN">{esc_text(t['zh'])}</p>
              </div>
            </div>'''
        )

    html = f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="paper" data-mode="stacked" data-order="en-zh" data-font="sans" data-size="18">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>编码已被解决，接下来我们该做什么？— Simon Willison | Lenny's Podcast 双语精读</title>
  <meta name="description" content="Lenny's Podcast 深度访谈 Simon Willison 完整中英双语逐字稿（74 分钟 / 22 章节），支持时间戳同步音频播放、逐段与双栏对照阅读。" />
  <style>
    :root {{
      --font-en: "Charter", "Iowan Old Style", "Georgia", "Cambria", serif;
      --font-zh-sans: "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", -apple-system, sans-serif;
      --font-zh-serif: "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", Georgia, serif;
      --font-ui: -apple-system, BlinkMacSystemFont, "PingFang SC", "SF Pro Text", "Helvetica Neue", sans-serif;
      --font-mono: ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;
      --measure: 760px;
      --measure-wide: 1140px;
      --transition: 200ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    html[data-theme="paper"] {{
      --bg: #FAF7F2;
      --bg-elev: rgba(250, 247, 242, 0.94);
      --surface: #F2EDE4;
      --surface-hover: #E9E2D6;
      --card: #FFFFFF;
      --ink: #1F1D1A;
      --ink-en: #4F4A42;
      --muted: #766F65;
      --border: rgba(31, 29, 26, 0.1);
      --border-strong: rgba(31, 29, 26, 0.18);
      --accent: #9C2B2B;
      --accent-soft: rgba(156, 43, 43, 0.09);
      --highlight: rgba(156, 43, 43, 0.04);
      --simon-bg: rgba(156, 43, 43, 0.1);
      --simon-fg: #9C2B2B;
      --lenny-bg: rgba(38, 102, 88, 0.11);
      --lenny-fg: #1F5E50;
      --shadow: 0 10px 30px rgba(31, 29, 26, 0.08);
    }}

    html[data-theme="light"] {{
      --bg: #FFFFFF;
      --bg-elev: rgba(255, 255, 255, 0.94);
      --surface: #F5F5F7;
      --surface-hover: #EAEAEF;
      --card: #FFFFFF;
      --ink: #18181B;
      --ink-en: #4B4B55;
      --muted: #71717A;
      --border: rgba(24, 24, 27, 0.1);
      --border-strong: rgba(24, 24, 27, 0.18);
      --accent: #9B2C2C;
      --accent-soft: rgba(155, 44, 44, 0.08);
      --highlight: rgba(155, 44, 44, 0.035);
      --simon-bg: rgba(155, 44, 44, 0.1);
      --simon-fg: #9B2C2C;
      --lenny-bg: rgba(22, 101, 84, 0.1);
      --lenny-fg: #166554;
      --shadow: 0 10px 30px rgba(0, 0, 0, 0.07);
    }}

    html[data-theme="dark"] {{
      --bg: #151517;
      --bg-elev: rgba(21, 21, 23, 0.94);
      --surface: #1F1F23;
      --surface-hover: #2A2A31;
      --card: #1B1B1F;
      --ink: #ECE8E0;
      --ink-en: #ADA69A;
      --muted: #847D73;
      --border: rgba(236, 232, 224, 0.11);
      --border-strong: rgba(236, 232, 224, 0.2);
      --accent: #E27D6A;
      --accent-soft: rgba(226, 125, 106, 0.14);
      --highlight: rgba(226, 125, 106, 0.06);
      --simon-bg: rgba(226, 125, 106, 0.16);
      --simon-fg: #F09B8A;
      --lenny-bg: rgba(94, 196, 165, 0.15);
      --lenny-fg: #76D3B7;
      --shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
    }}

    :root {{ --fs-zh: 18px; --fs-en: 17px; }}
    html[data-size="14"] {{ --fs-zh: 14px; --fs-en: 13.5px; }}
    html[data-size="16"] {{ --fs-zh: 16px; --fs-en: 15px; }}
    html[data-size="18"] {{ --fs-zh: 18px; --fs-en: 17px; }}
    html[data-size="20"] {{ --fs-zh: 20px; --fs-en: 18.5px; }}
    html[data-size="22"] {{ --fs-zh: 22px; --fs-en: 20.5px; }}
    html[data-size="24"] {{ --fs-zh: 24px; --fs-en: 22px; }}
    html[data-size="26"] {{ --fs-zh: 26px; --fs-en: 24px; }}

    html[data-font="sans"] {{ --font-zh: var(--font-zh-sans); }}
    html[data-font="serif"] {{ --font-zh: var(--font-zh-serif); }}

    * {{ box-sizing: border-box; }}
    html {{
      scroll-behavior: smooth;
      background: var(--bg);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }}
    body {{
      margin: 0;
      padding: 0 0 88px;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-zh);
      transition: background var(--transition), color var(--transition);
    }}

    /* Progress Bar */
    .progress-track {{
      position: fixed;
      top: 0; left: 0; right: 0;
      height: 3px;
      z-index: 1000;
      pointer-events: none;
    }}
    .progress-fill {{
      height: 100%;
      width: 0%;
      background: var(--accent);
      transition: width 80ms linear;
    }}

    /* Sticky Topbar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 900;
      background: var(--bg-elev);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: var(--measure-wide);
      margin: 0 auto;
      padding: 10px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .topbar-left {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}
    .topbar-title {{
      font-family: var(--font-ui);
      font-size: 13.5px;
      font-weight: 500;
      color: var(--muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 220px;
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
      padding: 5px 9px;
      border-radius: 6px;
      cursor: pointer;
      transition: all 150ms ease;
      white-space: nowrap;
      line-height: 1.2;
    }}
    .ctrl-btn:hover {{ color: var(--ink); background: var(--surface-hover); }}
    .ctrl-btn.active {{
      background: var(--bg);
      color: var(--accent);
      font-weight: 600;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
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
      white-space: nowrap;
    }}
    .icon-btn:hover {{ background: var(--surface-hover); border-color: var(--border-strong); }}
    .icon-btn.active {{ border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }}

    /* Collapsible Search Row */
    .search-bar-wrap {{
      display: none;
      border-top: 1px solid var(--border);
      background: var(--bg-elev);
    }}
    .search-bar-wrap.open {{ display: block; }}
    .search-bar-inner {{
      max-width: var(--measure);
      margin: 0 auto;
      padding: 8px 20px;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .search-input {{
      flex: 1;
      border: 1px solid var(--border-strong);
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-ui);
      font-size: 14px;
      padding: 7px 12px;
      border-radius: 8px;
      outline: none;
    }}
    .search-input:focus {{ border-color: var(--accent); }}
    .search-count {{
      font-family: var(--font-ui);
      font-size: 12.5px;
      color: var(--muted);
      white-space: nowrap;
    }}

    /* TOC Drawer */
    .toc-backdrop {{
      position: fixed; inset: 0;
      background: rgba(0,0,0,0.35);
      backdrop-filter: blur(2px);
      z-index: 950;
      opacity: 0;
      pointer-events: none;
      transition: opacity 200ms ease;
    }}
    .toc-backdrop.open {{ opacity: 1; pointer-events: auto; }}
    .toc-drawer {{
      position: fixed;
      top: 0; left: 0; bottom: 0;
      width: min(390px, 90vw);
      background: var(--bg);
      border-right: 1px solid var(--border);
      z-index: 960;
      padding: 20px 18px 28px;
      transform: translateX(-100%);
      transition: transform 250ms cubic-bezier(0.22, 1, 0.36, 1);
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow);
      overflow-y: auto;
    }}
    .toc-drawer.open {{ transform: translateX(0); }}
    .toc-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 12px;
      margin-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }}
    .toc-header h3 {{
      margin: 0;
      font-family: var(--font-ui);
      font-size: 13.5px;
      font-weight: 700;
      letter-spacing: 0.05em;
      color: var(--muted);
    }}
    .toc-close {{
      appearance: none; border: none;
      background: var(--surface); color: var(--ink);
      width: 30px; height: 30px; border-radius: 50%;
      cursor: pointer; font-size: 16px;
      display: grid; place-items: center;
    }}
    .toc-link {{
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 9px 10px;
      border-radius: 9px;
      text-decoration: none;
      color: var(--ink);
      margin-bottom: 2px;
      transition: background 140ms ease;
    }}
    .toc-link:hover, .toc-link.current {{ background: var(--surface); }}
    .toc-link.current .toc-time {{ background: var(--accent); color: #fff; }}
    .toc-time {{
      flex: 0 0 auto;
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 600;
      padding: 3px 7px;
      border-radius: 6px;
      background: var(--accent-soft);
      color: var(--accent);
      margin-top: 2px;
      min-width: 54px;
      text-align: center;
    }}
    .toc-text {{ display: flex; flex-direction: column; gap: 2px; min-width: 0; }}
    .toc-zh {{ font-size: 13.5px; font-weight: 600; line-height: 1.38; }}
    .toc-en {{ font-family: var(--font-en); font-size: 12px; color: var(--muted); line-height: 1.3; }}

    /* Page Wrap */
    .page-wrap {{
      max-width: var(--measure);
      margin: 0 auto;
      padding: 40px 24px 72px;
      transition: max-width 240ms ease;
    }}
    html[data-mode="side-by-side"] .page-wrap {{
      max-width: var(--measure-wide);
    }}

    /* Header */
    .ep-header {{
      max-width: var(--measure);
      margin: 0 auto 32px;
    }}
    .show-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 18px;
      font-family: var(--font-ui);
      font-size: 13px;
      font-weight: 600;
      color: var(--accent);
    }}
    .show-icon {{
      width: 30px;
      height: 30px;
      border-radius: 8px;
      object-fit: cover;
      border: 1px solid var(--border);
    }}
    .ep-title-zh {{
      font-family: var(--font-zh-serif);
      font-size: clamp(1.75rem, 4vw, 2.55rem);
      font-weight: 700;
      line-height: 1.24;
      margin: 0 0 10px;
      color: var(--ink);
    }}
    .ep-title-en {{
      font-family: var(--font-en);
      font-size: clamp(1.2rem, 2.5vw, 1.55rem);
      font-weight: 600;
      line-height: 1.32;
      margin: 0 0 18px;
      color: var(--ink-en);
    }}
    .ep-summary {{
      background: var(--surface);
      border-left: 3px solid var(--accent);
      border-radius: 0 12px 12px 0;
      padding: 16px 20px;
      margin: 0 0 22px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .ep-summary p {{ margin: 0; font-size: calc(var(--fs-zh) * 0.88); line-height: 1.75; }}
    .ep-summary .lang-en {{ font-family: var(--font-en); color: var(--ink-en); font-size: calc(var(--fs-en) * 0.88); }}
    .byline-bar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px 16px;
      padding: 13px 0;
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      font-family: var(--font-ui);
      font-size: 13px;
      color: var(--muted);
    }}
    .byline-bar strong {{ color: var(--ink); }}
    .byline-bar a {{ color: var(--accent); text-decoration: none; }}
    .byline-bar a:hover {{ text-decoration: underline; }}

    .cover-wrap {{
      max-width: var(--measure);
      margin: 26px auto 40px;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid var(--border);
      box-shadow: var(--shadow);
      background: var(--surface);
    }}
    .cover-wrap img {{
      display: block;
      width: 100%;
      height: auto;
    }}

    /* Chapter Divider */
    .chapter-divider {{
      margin: 48px 0 20px;
      padding: 20px 0 14px;
      border-top: 2px solid var(--border-strong);
      scroll-margin-top: 84px;
    }}
    .chapter-meta-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
    }}
    .chapter-num {{
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: var(--accent);
      background: var(--accent-soft);
      padding: 3px 8px;
      border-radius: 6px;
    }}
    .chapter-title-zh {{
      font-family: var(--font-zh-serif);
      font-size: calc(var(--fs-zh) * 1.28);
      font-weight: 700;
      margin: 0 0 4px;
      line-height: 1.35;
      color: var(--ink);
    }}
    .chapter-title-en {{
      font-family: var(--font-en);
      font-size: calc(var(--fs-en) * 0.96);
      margin: 0;
      color: var(--muted);
    }}

    /* Dialogue Turn Card */
    .turn-card {{
      margin: 0 0 20px;
      padding: 12px 16px;
      margin-left: -16px;
      margin-right: -16px;
      border-radius: 12px;
      border-left: 3px solid transparent;
      transition: background 180ms ease, border-color 180ms ease;
    }}
    .turn-card.is-cont {{
      margin-top: -10px;
      padding-top: 6px;
    }}
    .turn-card:hover {{
      background: var(--highlight);
      border-left-color: var(--border-strong);
    }}
    .turn-card.is-playing {{
      background: var(--accent-soft);
      border-left-color: var(--accent);
    }}
    .turn-card.search-hidden {{
      display: none;
    }}
    .turn-head {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
    }}
    .speaker-badge {{
      font-family: var(--font-ui);
      font-size: 12.5px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
      letter-spacing: 0.01em;
    }}
    .speaker-simon {{ background: var(--simon-bg); color: var(--simon-fg); }}
    .speaker-lenny {{ background: var(--lenny-bg); color: var(--lenny-fg); }}
    .speaker-other {{ background: var(--surface); color: var(--muted); }}

    .ts-pill {{
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--muted);
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 999px;
      cursor: pointer;
      transition: all 140ms ease;
    }}
    .ts-pill:hover {{
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }}

    /* Bilingual Text */
    .bilingual-block {{
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .bilingual-block p {{ margin: 0; }}
    .bilingual-block .lang-en {{
      font-family: var(--font-en);
      font-size: var(--fs-en);
      line-height: 1.7;
      color: var(--ink-en);
    }}
    .bilingual-block .lang-zh {{
      font-family: var(--font-zh);
      font-size: var(--fs-zh);
      line-height: 1.88;
      color: var(--ink);
      letter-spacing: 0.012em;
    }}

    /* Order & Layout Modes */
    html[data-mode="stacked"][data-order="zh-en"] .bilingual-block {{
      flex-direction: column-reverse;
    }}
    html[data-mode="stacked"][data-order="zh-en"] .bilingual-block .lang-en {{
      font-size: calc(var(--fs-en) * 0.94);
      opacity: 0.88;
    }}

    @media (min-width: 620px) {{
      html[data-mode="side-by-side"] .bilingual-block {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 24px;
        align-items: start;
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
      }}
    }}

    html[data-mode="zh-only"] .lang-en {{ display: none !important; }}
    html[data-mode="en-only"] .lang-zh {{ display: none !important; }}
    html[data-mode="en-only"] .bilingual-block .lang-en {{
      color: var(--ink);
      font-size: calc(var(--fs-en) * 1.04);
      line-height: 1.76;
    }}

    /* Bottom Audio Dock */
    .audio-dock {{
      position: fixed;
      left: 0; right: 0; bottom: 0;
      z-index: 880;
      background: var(--bg-elev);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-top: 1px solid var(--border-strong);
      box-shadow: 0 -6px 24px rgba(0,0,0,0.08);
    }}
    .audio-inner {{
      max-width: var(--measure-wide);
      margin: 0 auto;
      padding: 10px 20px;
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: nowrap;
    }}
    .audio-play-btn {{
      flex: 0 0 auto;
      width: 38px; height: 38px;
      border-radius: 50%;
      border: none;
      background: var(--accent);
      color: #fff;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      display: grid;
      place-items: center;
      transition: transform 140ms ease;
    }}
    .audio-play-btn:hover {{ transform: scale(1.06); }}
    .audio-skip {{
      flex: 0 0 auto;
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 11.5px;
      padding: 5px 8px;
      border-radius: 7px;
      cursor: pointer;
    }}
    .audio-skip:hover {{ background: var(--surface-hover); }}
    .audio-mid {{
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .audio-label-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-family: var(--font-ui);
      font-size: 12px;
      color: var(--muted);
    }}
    .audio-now {{
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      color: var(--ink);
      font-weight: 500;
    }}
    .audio-time {{
      font-family: var(--font-mono);
      font-size: 11.5px;
      white-space: nowrap;
    }}
    .audio-seek {{
      width: 100%;
      accent-color: var(--accent);
      height: 4px;
      cursor: pointer;
    }}
    .audio-rate {{
      flex: 0 0 auto;
      appearance: none;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      padding: 5px 9px;
      border-radius: 7px;
      cursor: pointer;
    }}

    /* Footer */
    .ep-footer {{
      max-width: var(--measure);
      margin: 56px auto 0;
      padding-top: 24px;
      border-top: 1px solid var(--border-strong);
      font-family: var(--font-ui);
      font-size: 13px;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 10px;
    }}
    .ep-footer a {{ color: var(--accent); text-decoration: none; }}
    .ep-footer a:hover {{ text-decoration: underline; }}

    @media (max-width: 619px) {{
      .topbar-title, .hide-mobile {{ display: none !important; }}
      .topbar-inner {{ padding: 8px 12px; gap: 6px; }}
      .page-wrap {{ padding: 24px 16px 72px; }}
      .turn-card {{ margin-left: -8px; margin-right: -8px; padding: 10px 10px; }}
      .ctrl-btn {{ padding: 5px 7px; font-size: 12px; }}
      .audio-skip {{ display: none; }}
    }}

    @media print {{
      .topbar, .toc-drawer, .toc-backdrop, .audio-dock, .progress-track {{ display: none !important; }}
      body {{ background: #fff; color: #000; padding-bottom: 0; }}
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
        <button type="button" class="icon-btn" id="tocToggle" aria-label="打开 22 章节目录">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="15" y2="12"/><line x1="3" y1="18" x2="19" y2="18"/></svg>
          <span>目录</span>
        </button>
        <button type="button" class="icon-btn" id="searchToggle" aria-label="搜索播客全文" title="搜索中英文关键词 (/)">🔍</button>
        <span class="topbar-title">Simon Willison · 编码已被解决</span>
      </div>

      <div class="controls">
        <div class="seg-group" role="group" aria-label="阅读模式">
          <button type="button" class="ctrl-btn active" data-set-mode="stacked">逐段对照</button>
          <button type="button" class="ctrl-btn hide-mobile" data-set-mode="side-by-side">双栏</button>
          <button type="button" class="ctrl-btn" data-set-mode="zh-only">仅中文</button>
          <button type="button" class="ctrl-btn" data-set-mode="en-only">仅英文</button>
        </div>

        <button type="button" class="icon-btn" id="orderBtn" title="切换中英文顺序">英 / 中</button>
        <button type="button" class="icon-btn" id="fontBtn" title="切换中文字体">宋体</button>

        <div class="seg-group" role="group" aria-label="字号">
          <button type="button" class="ctrl-btn" id="sizeDec" title="缩小字号">A-</button>
          <span class="size-readout" id="sizeReadout" title="当前正文字号">18px</span>
          <button type="button" class="ctrl-btn" id="sizeInc" title="放大字号">A+</button>
        </div>

        <div class="seg-group" role="group" aria-label="主题">
          <button type="button" class="ctrl-btn active" data-set-theme="paper">暖纸</button>
          <button type="button" class="ctrl-btn" data-set-theme="light">亮白</button>
          <button type="button" class="ctrl-btn" data-set-theme="dark">深色</button>
        </div>
      </div>
    </div>

    <div class="search-bar-wrap" id="searchWrap">
      <div class="search-bar-inner">
        <input type="search" class="search-input" id="searchInput" placeholder="输入中文或英文关键词，即时筛选对话段落（按 Esc 清空）…" />
        <span class="search-count" id="searchCount"></span>
        <button type="button" class="icon-btn" id="searchClear">清空</button>
      </div>
    </div>
  </header>

  <!-- TOC Drawer -->
  <div class="toc-backdrop" id="tocBackdrop"></div>
  <nav class="toc-drawer" id="tocDrawer" aria-label="播客 22 章节目录">
    <div class="toc-header">
      <h3>22 个章节 · CHAPTERS</h3>
      <button type="button" class="toc-close" id="tocClose" aria-label="关闭目录">×</button>
    </div>
    {"".join(toc_parts)}
  </nav>

  <!-- Main Content -->
  <main class="page-wrap">
    <header class="ep-header">
      <div class="show-row">
        <img class="show-icon" src="{podcast_uri}" alt="Lenny's Podcast" />
        <span>Lenny's Podcast · 播客完整中英双语精读</span>
      </div>

      <h1 class="ep-title-zh">编码已被解决——接下来我们该做什么？</h1>
      <div class="ep-title-en" lang="en">Coding is solved—now what do we do? | Simon Willison</div>

      <div class="ep-summary">
        <p class="lang-zh">拥有 27 年职业生涯的资深软件工程师、Django 联合创始人 Simon Willison 重返 Lenny's Podcast。他坦言过去六个月里自己 98% 的代码都已由 AI 编写，并深度探讨了「AI 狂热」（AI mania）、工程师面对技能被自动化时的「深蓝焦虑」（deep blue）、用编程智能体制作游戏与 3D 建模的拐点、软件护城河的消逝、网络安全雪崩与提示词注入，以及对 2027 年的预测。</p>
        <p class="lang-en" lang="en">Simon Willison returns to Lenny's Podcast to discuss how AI has transformed software engineering over the past year, claiming 98% of his code is now AI-written. He explores 'AI mania', 'deep blue' existential angst, breakthroughs in game development, 3D modeling, cybersecurity, prompt injection, and predictions for 2027.</p>
      </div>

      <div class="byline-bar">
        <span>嘉宾：<strong>Simon Willison</strong></span>
        <span>主持：<strong>Lenny Rachitsky</strong></span>
        <span>发布：{meta["date_zh"]}</span>
        <span>时长：74 分钟 · 22 章节 · {len(turns)} 段对话</span>
        <a href="{meta['source_url']}" target="_blank" rel="noopener">查看 BringNoise 原页 ↗</a>
      </div>

      <div class="cover-wrap">
        <img src="{cover_uri}" alt="Coding is solved—now what do we do? | Simon Willison" />
      </div>
    </header>

    <article class="transcript-body" id="transcriptBody">
      {"".join(body_parts)}
    </article>

    <footer class="ep-footer">
      <span>原播客：<a href="{meta['source_url']}" target="_blank" rel="noopener">Lenny's Podcast on BringNoise</a>（{meta["date_zh"]}）</span>
      <span>点击任意时间戳按钮即可从该处播放原声 · 完整中英对照（已过滤广告插播）</span>
    </footer>
  </main>

  <!-- Bottom Audio Player Dock -->
  <div class="audio-dock" role="region" aria-label="播客原声播放器">
    <audio id="podcastAudio" preload="none" src="{meta['audio_url']}"></audio>
    <div class="audio-inner">
      <button type="button" class="audio-play-btn" id="audioPlayBtn" aria-label="播放或暂停原声">▶</button>
      <button type="button" class="audio-skip" id="skipBack" title="后退 15 秒">-15s</button>
      <button type="button" class="audio-skip" id="skipFwd" title="前进 15 秒">+15s</button>
      <div class="audio-mid">
        <div class="audio-label-row">
          <span class="audio-now" id="audioNow">点击播放原声，或点击文中任意时间戳跳转</span>
          <span class="audio-time" id="audioTime">00:00 / 73:53</span>
        </div>
        <input type="range" class="audio-seek" id="audioSeek" min="0" max="{meta['duration_sec']}" value="0" aria-label="播放进度" />
      </div>
      <button type="button" class="audio-rate" id="audioRate" title="切换倍速">1.0×</button>
    </div>
  </div>

  <script>
    (function() {{
      const root = document.documentElement;
      const STORAGE_KEY = 'lenny_simon_bilingual_prefs_v1';
      const sizes = [14, 16, 18, 20, 22, 24, 26];
      const legacySizeMap = {{ sm: 16, md: 18, lg: 20, xl: 22 }};

      function loadPrefs() {{
        const defaults = {{ theme: 'paper', mode: 'stacked', order: 'en-zh', font: 'sans', size: 18 }};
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
        try {{ window.localStorage && window.localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs)); }} catch (e) {{}}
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

      document.querySelectorAll('[data-set-mode]').forEach(btn => {{
        btn.addEventListener('click', () => {{ prefs.mode = btn.dataset.setMode; applyPrefs(); savePrefs(); }});
      }});
      document.querySelectorAll('[data-set-theme]').forEach(btn => {{
        btn.addEventListener('click', () => {{ prefs.theme = btn.dataset.setTheme; applyPrefs(); savePrefs(); }});
      }});
      document.getElementById('orderBtn').addEventListener('click', () => {{
        prefs.order = prefs.order === 'en-zh' ? 'zh-en' : 'en-zh'; applyPrefs(); savePrefs();
      }});
      document.getElementById('fontBtn').addEventListener('click', () => {{
        prefs.font = prefs.font === 'sans' ? 'serif' : 'sans'; applyPrefs(); savePrefs();
      }});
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
      function openToc() {{ tocDrawer.classList.add('open'); tocBackdrop.classList.add('open'); }}
      function closeToc() {{ tocDrawer.classList.remove('open'); tocBackdrop.classList.remove('open'); }}
      document.getElementById('tocToggle').addEventListener('click', openToc);
      document.getElementById('tocClose').addEventListener('click', closeToc);
      tocBackdrop.addEventListener('click', closeToc);
      document.querySelectorAll('.toc-link').forEach(a => a.addEventListener('click', closeToc));

      // Search
      const searchWrap = document.getElementById('searchWrap');
      const searchToggle = document.getElementById('searchToggle');
      const searchInput = document.getElementById('searchInput');
      const searchCount = document.getElementById('searchCount');
      const searchClear = document.getElementById('searchClear');
      const turnCards = Array.from(document.querySelectorAll('.turn-card'));
      const chapterDividers = Array.from(document.querySelectorAll('.chapter-divider'));

      function runSearch() {{
        const q = searchInput.value.trim().toLowerCase();
        if (!q) {{
          turnCards.forEach(c => c.classList.remove('search-hidden'));
          chapterDividers.forEach(d => d.style.display = '');
          searchCount.textContent = '';
          return;
        }}
        let hits = 0;
        turnCards.forEach(c => {{
          const match = c.textContent.toLowerCase().includes(q);
          c.classList.toggle('search-hidden', !match);
          if (match) hits++;
        }});
        chapterDividers.forEach(d => d.style.display = 'none');
        searchCount.textContent = '找到 ' + hits + ' 段';
      }}
      searchToggle.addEventListener('click', () => {{
        const open = searchWrap.classList.toggle('open');
        searchToggle.classList.toggle('active', open);
        if (open) searchInput.focus();
      }});
      searchInput.addEventListener('input', runSearch);
      searchClear.addEventListener('click', () => {{ searchInput.value = ''; runSearch(); searchInput.focus(); }});

      // Scroll progress & active TOC chapter
      const progressFill = document.getElementById('progressFill');
      const anchors = Array.from(document.querySelectorAll('[data-chapter-anchor]'));
      const tocLinks = Array.from(document.querySelectorAll('.toc-link'));
      function onScroll() {{
        const st = window.scrollY || document.documentElement.scrollTop;
        const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        progressFill.style.width = Math.min(100, Math.max(0, (st / max) * 100)).toFixed(2) + '%';
        let cur = anchors.length ? anchors[0].dataset.chapterAnchor : '';
        for (const el of anchors) {{
          if (el.getBoundingClientRect().top <= 150) cur = el.dataset.chapterAnchor;
        }}
        tocLinks.forEach(a => a.classList.toggle('current', a.dataset.chapter === cur));
      }}
      window.addEventListener('scroll', onScroll, {{ passive: true }});
      onScroll();

      // Audio Player with Timestamp Sync
      const audio = document.getElementById('podcastAudio');
      const playBtn = document.getElementById('audioPlayBtn');
      const seekEl = document.getElementById('audioSeek');
      const timeEl = document.getElementById('audioTime');
      const nowEl = document.getElementById('audioNow');
      const rateBtn = document.getElementById('audioRate');
      const rates = [1, 1.25, 1.5, 1.75, 2];
      let rateIdx = 0;

      function fmtTime(sec) {{
        sec = Math.max(0, Math.floor(sec || 0));
        const h = Math.floor(sec / 3600);
        const m = Math.floor((sec % 3600) / 60);
        const s = sec % 60;
        const pad = n => String(n).padStart(2, '0');
        return h > 0 ? h + ':' + pad(m) + ':' + pad(s) : pad(m) + ':' + pad(s);
      }}

      function seekAndPlay(sec) {{
        const target = Math.max(0, Number(sec) || 0);
        const doPlay = () => {{
          try {{ audio.currentTime = target; }} catch (e) {{}}
          audio.play().catch(() => {{}});
        }};
        if (audio.readyState >= 1) {{
          doPlay();
        }} else {{
          audio.load();
          audio.addEventListener('loadedmetadata', doPlay, {{ once: true }});
          audio.play().catch(() => {{}});
        }}
      }}

      playBtn.addEventListener('click', () => {{
        if (audio.paused) audio.play().catch(() => {{}});
        else audio.pause();
      }});
      audio.addEventListener('play', () => {{ playBtn.textContent = '❚❚'; }});
      audio.addEventListener('pause', () => {{ playBtn.textContent = '▶'; }});
      audio.addEventListener('loadedmetadata', () => {{
        if (isFinite(audio.duration)) seekEl.max = Math.floor(audio.duration);
      }});

      let activeTurnEl = null;
      audio.addEventListener('timeupdate', () => {{
        const cur = audio.currentTime || 0;
        const dur = isFinite(audio.duration) ? audio.duration : Number(seekEl.max);
        seekEl.value = Math.floor(cur);
        timeEl.textContent = fmtTime(cur) + ' / ' + fmtTime(dur);

        let matched = null;
        for (const card of turnCards) {{
          if (Number(card.dataset.ts) <= cur + 0.5) matched = card;
          else break;
        }}
        if (matched && matched !== activeTurnEl) {{
          if (activeTurnEl) activeTurnEl.classList.remove('is-playing');
          matched.classList.add('is-playing');
          activeTurnEl = matched;
          const sp = matched.dataset.speaker === 'simon' ? 'Simon Willison' : 'Lenny Rachitsky';
          const zh = matched.querySelector('.lang-zh');
          nowEl.textContent = sp + '：' + (zh ? zh.textContent.slice(0, 48) : '');
        }}
      }});

      seekEl.addEventListener('input', () => {{
        try {{ audio.currentTime = Number(seekEl.value); }} catch (e) {{}}
      }});
      document.getElementById('skipBack').addEventListener('click', () => {{
        try {{ audio.currentTime = Math.max(0, (audio.currentTime || 0) - 15); }} catch (e) {{}}
      }});
      document.getElementById('skipFwd').addEventListener('click', () => {{
        try {{ audio.currentTime = (audio.currentTime || 0) + 15; }} catch (e) {{}}
      }});
      rateBtn.addEventListener('click', () => {{
        rateIdx = (rateIdx + 1) % rates.length;
        audio.playbackRate = rates[rateIdx];
        rateBtn.textContent = rates[rateIdx].toFixed(rates[rateIdx] % 1 === 0 ? 1 : 2).replace(/0$/, '') + '×';
      }});

      document.querySelectorAll('[data-seek]').forEach(btn => {{
        btn.addEventListener('click', () => seekAndPlay(btn.dataset.seek));
      }});

      // Keyboard shortcuts
      window.addEventListener('keydown', e => {{
        if (e.key === 'Escape') {{
          closeToc();
          if (searchWrap.classList.contains('open')) {{
            searchInput.value = '';
            runSearch();
            searchWrap.classList.remove('open');
            searchToggle.classList.remove('active');
          }}
          return;
        }}
        if (e.metaKey || e.ctrlKey || e.altKey || ['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) return;
        if (e.key === '/') {{
          e.preventDefault();
          searchWrap.classList.add('open');
          searchToggle.classList.add('active');
          searchInput.focus();
        }} else if (e.key === '1') {{ prefs.mode = 'stacked'; applyPrefs(); savePrefs(); }}
        else if (e.key === '2' && window.innerWidth >= 620) {{ prefs.mode = 'side-by-side'; applyPrefs(); savePrefs(); }}
        else if (e.key === '3') {{ prefs.mode = 'zh-only'; applyPrefs(); savePrefs(); }}
        else if (e.key === '4') {{ prefs.mode = 'en-only'; applyPrefs(); savePrefs(); }}
        else if (e.key.toLowerCase() === 'd') {{ prefs.theme = prefs.theme === 'dark' ? 'paper' : 'dark'; applyPrefs(); savePrefs(); }}
        else if (e.key.toLowerCase() === 's') {{ prefs.order = prefs.order === 'en-zh' ? 'zh-en' : 'en-zh'; applyPrefs(); savePrefs(); }}
      }});
    }})();
  </script>
</body>
</html>
'''
    return html, len(turns)


def build():
    WEB_OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OFFLINE_OUT_HTML.parent.mkdir(parents=True, exist_ok=True)

    web_img_dir = WEB_OUT_HTML.parent / "images"
    web_img_dir.mkdir(parents=True, exist_ok=True)
    for fname in ["cover.png", "podcast.webp"]:
        src = IMG_DIR / fname
        if src.exists():
            (web_img_dir / fname).write_bytes(src.read_bytes())

    web_html, count = render_html(embed_images=False, include_home_link=True)
    WEB_OUT_HTML.write_text(web_html, encoding="utf-8")
    print(f"Generated web:     {WEB_OUT_HTML} ({WEB_OUT_HTML.stat().st_size / 1024:.1f} KB), {count} turns")

    offline_html, _ = render_html(embed_images=True, include_home_link=False)
    OFFLINE_OUT_HTML.write_text(offline_html, encoding="utf-8")
    print(f"Generated offline: {OFFLINE_OUT_HTML} ({OFFLINE_OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build()
