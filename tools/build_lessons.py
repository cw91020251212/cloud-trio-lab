#!/usr/bin/env python3
"""Build the ten redesigned Cantonese lesson pages from verified course data."""
from __future__ import annotations
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
LESSONS = json.loads((DATA / "course-inventory.json").read_text(encoding="utf-8"))

# Notes surfaced before the learner starts each course. These are drawn from the
# original course instructions and keep prerequisites and safety distinctions visible.
START_NOTES = {
    "01": ("要用電腦實作", "第一課改的是電腦內的 HTML 檔；手機可以睇片複習，但唔適合完成改檔練習。先解壓練習包，唔好喺 ZIP 預覽入面改。"),
    "02": ("今課只做頁內提示", "呢個練習唔會發手機推播。將 5 秒改成 3 秒，取消計時要用 clearTimeout；等足超過原定時間，先確認舊提示無再出現。"),
    "03": ("先分清三個動作", "Save 只係儲存電腦檔案；Commit 係留一筆版本記錄；Push 先係送上網。冇 GitHub 戶口可先完成本機練習。"),
    "04": ("沿用第三課的公開練習庫", "要用第 3 課的同一個儲存庫；公開作品任何人都可能睇到，唔好放密碼、私鑰或個人資料。"),
    "05": ("今課開一個獨立新庫", "唔好用第 4 課已發佈的練習庫。Revert 會新增一筆反向記錄，保留原本歷史；圖片檔名大小寫要完全相同。"),
    "06": ("備份只喺自己手動搬", "資料儲存在瀏覽器 localStorage；JSON 備份係未加密的普通文字檔，須自己匯出、保管及還原，唔會自動同步。"),
    "07": ("先核對版本和網址", "本機 Worker／API 練習需 Node.js 22 或以上。成功路徑應回 200；錯誤路徑應回 404。localhost 只喺目前呢部電腦用到。"),
    "08": ("由第七課的後台接續", "兩部機讀寫同一份資料要用兩個不同瀏覽器設定檔驗證；授權口令只放本機，不可公開或貼入教材。"),
    "09": ("頁內提示唔等於真推播", "先做頁面開住的基本演示。真正關頁後收通知屬進階選修，需要 HTTPS、真機及 Firebase Cloud Messaging 設定。"),
    "10": ("巡查要手動觸發", "本課 tick 係手動模擬，唔會自己排程；時間用 UTC（比香港慢八小時）。等待兩分鐘；逾期七分鐘不補送，accepted 亦不代表手機已顯示。"),
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def js_json(path: Path) -> str:
    return json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def find_path(paths: list[str], suffix: str) -> str:
    for value in paths:
        match = re.match(r"([^\s（]+)", value)
        if match and urlparse(match.group(1)).path.endswith(suffix):
            return match.group(1)
    return ""


def seconds_label(seconds: float) -> str:
    whole = max(0, int(seconds))
    return f"{whole // 60:02d}:{whole % 60:02d}"


def chapter_items(windows: list[dict]) -> str:
    rows = []
    for item in windows:
        sub = item.get("steps")
        if isinstance(sub, list) and len(sub) > 1:
            items = sub
        else:
            items = [item]
        for entry in items:
            label = entry.get("label", item.get("label", "影片重點"))
            start = entry.get("start", item.get("start", 0))
            rows.append(f'<li><button type="button" data-seek="{float(start):.3f}"><time>{seconds_label(start)}</time><span>{esc(label)}</span></button></li>')
    return "\n".join(rows)


def build(lesson: dict) -> str:
    n = lesson["lesson"]
    title = lesson["title"]
    elective = int(n) >= 6
    route = "選修" if elective else "核心"
    paths = lesson["media_caption_download_paths"]
    video = find_path(paths, f"/{n}.mp4")
    vtt = find_path(paths, f"/{n}.vtt")
    poster = find_path(paths, f"/{n}.jpg")
    practice = find_path(paths, f"/{n}.zip")
    cues = js_json(DATA / "caption-cues" / f"{n}.json")
    windows = json.loads((DATA / "action-windows" / f"{n}.json").read_text(encoding="utf-8"))
    transcript_path = DATA / "transcripts" / f"{n}.txt"
    transcript = transcript_path.read_text(encoding="utf-8").strip() if transcript_path.exists() else "此課程沒有另外提供大字講稿；可用影片字幕軌繼續學習。"
    prereq_title, prereq_text = START_NOTES[n]

    steps = []
    for index, step in enumerate(lesson["steps"], 1):
        steps.append(f'<li id="step-{index:02d}"><span>{esc(step)}</span></li>')
    terms = "\n".join(f"<li>{esc(term)}</li>" for term in lesson["terms_plain_language"])
    keep = "\n".join(f"<li>{esc(note)}</li>" for note in lesson["must_preserve"])
    logic = "\n".join(f"<li>{esc(item)}</li>" for item in lesson["interactions_and_logic"])
    ext_links = []
    seen = set()
    for item in paths:
        match = re.match(r"(https?://[^\s（]+)", item)
        if not match or match.group(1) in seen:
            continue
        url = match.group(1)
        seen.add(url)
        host = urlparse(url).netloc
        ext_links.append(f'<li><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">官方參考資料（{esc(host)}）↗</a></li>')

    prior = f'<a href="{int(n)-1:02d}.html"><small>上一課</small>第 {int(n)-1:02d} 課</a>' if int(n) > 1 else '<a href="../index.html#curriculum"><small>課程目錄</small>返回十課路線</a>'
    next_num = int(n) + 1
    if next_num <= 10:
        next_label = f'第 {next_num:02d} 課'
        next_note = "下一步 · 按次序繼續" if next_num != 6 else "核心五課完成 · 以下為選修"
        following = f'<a href="{next_num:02d}.html"><small>{next_note}</small>{next_label} →</a>'
    elif int(n) == 10:
        following = '<a href="../index.html#curriculum"><small>已到最後一課</small>重溫十課路線 →</a>'
    else:
        following = '<a href="../index.html#curriculum"><small>核心路線完成</small>可停喺度，或按需要選修 →</a>'

    demo = ""
    if n == "01":
        demo = '''
        <section class="demo-box" aria-labelledby="try-title">
          <h3 id="try-title">頁面內試一試：計人數份量</h3>
          <p>呢個示範固定用每人 250 毫升；你另存並改成 300 毫升後，兩個結果會唔同，正正用嚟互相比對。</p>
          <form id="soupForm">
            <label for="people">人數（1 至 10,000）</label>
            <input id="people" name="people" type="number" min="1" max="10000" step="1" value="2" required>
            <button type="submit">計算</button>
          </form>
          <p class="demo-output" id="soupResult" role="status" aria-live="polite">準備好後撳「計算」。</p>
        </section>'''
    elif n == "02":
        demo = '''
        <section class="demo-box" aria-labelledby="try-title">
          <h3 id="try-title">頁面內試一試：先五秒，後取消</h3>
          <p>呢個示範維持五秒，唔會隨你改的三秒練習檔變動。</p>
          <div class="button-row"><button id="timerStart" type="button">開始測試</button><button id="timerReset" type="button">重設</button></div>
          <p class="demo-output" id="timerOut" role="status" aria-live="polite">未開始。</p>
        </section>'''

    media_caption = f"第 {n} 課影片 · 片長只計睇片時間，跟做可分段完成。"
    return f'''<!doctype html>
<html lang="zh-HK">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f8f6ee">
  <meta name="description" content="{esc(title)}：{esc(lesson['one_line_summary'])}">
  <title>第 {n} 課：{esc(title)}｜雲端搭檔</title>
  <link rel="icon" href="../assets/favicon.png">
  <link rel="stylesheet" href="../assets/reader-v2.css">
  <link rel="stylesheet" href="../assets/learning.css">
  <link rel="stylesheet" href="../assets/large-captions.css">
  <script defer src="../assets/reader-v2.js"></script>
  <script defer src="../assets/learning.js"></script>
  <script defer src="../assets/large-captions.js"></script>
</head>
<body data-page="lessons/{n}.html">
  <a class="skip-link" href="#main">跳去主要內容</a>
  <header class="site-header">
    <div class="wrap header-row">
      <a class="brand" href="../index.html" aria-label="雲端搭檔首頁"><img src="../assets/cloud-trio-icon.png" width="42" height="42" alt=""><span>雲端搭檔<small>CLOUD TRIO LAB</small></span></a>
      <div class="header-tools">
        <nav class="site-nav" aria-label="主選單"><a href="../index.html#curriculum">十課路線</a><a href="../resources.html">工具手冊</a><a href="../share.html">分享教材</a></nav>
        <div class="mode-picker" role="group" aria-label="選擇學習顯示模式"><button type="button" data-mode="self" aria-pressed="true">自學</button><button type="button" data-mode="teach" aria-pressed="false">導師示範</button></div>
      </div>
    </div>
    <div class="readbar" id="reading-controls" data-reader-toolbar hidden><div class="readbar-inner"><strong>文字大小</strong><div class="readchoices" role="group" aria-label="文字大小"><button type="button" data-reader-size="small" aria-pressed="false">細字</button><button type="button" data-reader-size="medium" aria-pressed="true">中字</button><button type="button" data-reader-size="large" aria-pressed="false">大字</button></div></div></div>
  </header>
  <main id="main" data-lesson="{n}" data-lesson-shell>
    <div class="wrap lesson-top">
      <div class="breadcrumb"><a href="../index.html">首頁</a><span aria-hidden="true">/</span><a href="../index.html#curriculum">十課路線</a><span aria-hidden="true">/</span><span>第 {n} 課</span></div>
      <span class="lesson-route-label{' elective' if elective else ''}">{route}路線 · 第 {n} 課</span>
      <div class="lesson-title-row"><div><div class="lesson-label">{route.upper()} ROUTE / {n} — {len(lesson['steps'])} 個小步驟</div><h1>{esc(title)}</h1><p>{esc(lesson['one_line_summary'])}</p></div><aside class="lesson-outcome"><small>今課做到呢度就算完成</small>{esc(lesson['beginner_goal'])}</aside></div>
      <div class="lesson-progress" role="progressbar" aria-label="十課路線位置" aria-valuemin="1" aria-valuemax="10" aria-valuenow="{n}"><span style="--progress:{int(n)*10}%"></span></div>
    </div>
    <div class="wrap">
      <nav class="task-path" aria-label="今課學習流程">
        <a href="#prepare" data-step-link aria-current="step"><b>01</b>先準備</a><a href="#watch" data-step-link><b>02</b>睇片</a><a href="#steps" data-step-link><b>03</b>跟住做</a><a href="#check" data-step-link><b>04</b>自我核對</a><a href="#next" data-step-link><b>05</b>完成／下一步</a>
      </nav>
      <p class="nowstep" id="nowtext" aria-live="polite"><strong>而家</strong><span>先睇準備提示，再按次序完成今課。</span></p>
    </div>
    <div class="wrap lesson-workspace">
      <section class="panel video-panel" id="watch" data-current-step data-step-title="睇片：可以開字幕或先睇講稿" aria-labelledby="video-title">
        <div class="panel-head"><strong id="video-title">睇片 · 第 {n} 課</strong><span>MP4 · 原生播放控制</span></div>
        <div class="video-wrap"><video id="lesson-video" data-course-video controls playsinline preload="metadata" poster="{esc(poster)}" aria-label="第 {n} 課：{esc(title)} 粵語教學影片"><source src="{esc(video)}" type="video/mp4"><track kind="captions" src="{esc(vtt)}" srclang="zh-Hant" label="繁體中文字幕" default>你的瀏覽器未能播放 HTML5 影片。</video></div>
        <p class="video-error" data-video-error role="status" aria-live="polite" hidden>影片暫時播唔到。可先重新整理；仍未得，可展開同步大字字幕／完整講稿，或者下載影片後再看。</p>
        <p class="video-caption">{esc(media_caption)} 可以用影片下方控制播放、暫停、調音量、字幕及全螢幕。</p>
        <div class="player-links"><a href="{esc(video)}" download>下載本課影片 ↓</a><a href="{esc(vtt)}" download>下載繁體字幕 ↓</a></div>
        <div class="video-interactions">
          <details class="large-captions" id="watch-extras">
            <summary>同步大字字幕、播放輔助及完整講稿</summary>
            <div id="caption-reading-controls" hidden>
              <p id="large-caption-text" class="large-caption-text" aria-live="polite" aria-atomic="true">撳播放掣，就會見到大字字幕。</p>
              <button id="caption-reset" type="button" aria-controls="lesson-video" disabled>由頭睇（暫停）</button>
              <p class="caption-help">影片播到邊，呢度就顯示相應字幕。可揀 1.0 或 0.95 倍速、重聽一句，或切換跟做／只想重溫。</p>
            </div>
            <details class="transcript"><summary>展開完整大字講稿</summary><div class="transcript-body">{esc(transcript)}</div></details>
            <details class="chapter-list"><summary>影片操作位置（{len(windows)} 段，可按時間跳播）</summary><ol>{chapter_items(windows)}</ol></details>
          </details>
        </div>
        <script type="application/json" id="lesson-caption-cues">{cues}</script>
        <script type="application/json" id="lesson-action-windows">{json.dumps(windows,ensure_ascii=False,separators=(',', ':')).replace('</','<\\/')}</script>
      </section>
      <aside class="guide-column" aria-label="課堂快捷工具">
        <div class="guide-card"><span class="small-label">本課成果</span><h2>做到目標先撳完成</h2><p>{esc(lesson['beginner_goal'])}</p>
          <a class="button practice-download" href="{esc(practice)}" download>下載第 {n} 課練習包 ↓</a>
          <p class="fineprint">先下載並解壓；唔好喺 ZIP 預覽內改。片長唔等於完成時間，跟做可以分段。</p>
          <nav class="guide-nav" aria-label="今課快速跳轉"><a href="#prepare" data-step-link aria-current="step">01 · 先準備</a><a href="#watch" data-step-link>02 · 睇片</a><a href="#steps" data-step-link>03 · 跟住做</a><a href="#check" data-step-link>04 · 核對</a></nav>
        </div>
      </aside>
      <section class="lesson-section" id="prepare" data-current-step data-step-title="先準備：睇清楚設備和課前條件" aria-labelledby="prepare-title">
        <span class="small-label">開工前 10 秒</span><h2 id="prepare-title">先準備好</h2><div class="risk-card"><strong>{esc(prereq_title)}</strong><p>{esc(prereq_text)}</p></div>
        <p class="step-help">本課練習包：<a href="{esc(practice)}" download>下載第 {n} 課 ZIP ↓</a>。ZIP 係壓縮包，要先解壓縮，先可以操作入面檔案。</p>
      </section>
      <section class="lesson-section" id="steps" data-current-step data-step-title="跟住做：逐項完成並核對結果" aria-labelledby="steps-title">
        <span class="small-label">STEP BY STEP</span><h2 id="steps-title">跟住做 · {len(lesson['steps'])} 個小步驟</h2><ol class="step-list">{' '.join(steps)}</ol>{demo}
      </section>
      <section class="lesson-section lesson-check" id="check" data-current-step data-step-title="自我核對：確認學到的結果" aria-labelledby="check-title">
        <span class="small-label">自己試一次</span><h2 id="check-title">自我核對</h2><p>{esc(lesson['beginner_goal'])}</p><p class="tip"><strong>卡住時：</strong>返到上面對照今課步驟，先核對你有冇喺正確檔案操作、儲存後有冇重新整理，以及畫面上實際答案。</p>
        <button class="button" type="button" data-mark-complete aria-pressed="false">標記本課已完成</button><p id="saveNote" role="status" aria-live="polite">完成進度只存喺呢個瀏覽器；如果無法儲存，記低課號就得。</p>
      </section>
      <section class="lesson-section course-details" id="details" aria-labelledby="details-title">
        <span class="small-label">按需要展開</span><h2 id="details-title">名詞白話解釋、細節與原始參考</h2>
        <details class="explain"><summary>本課 {len(lesson['terms_plain_language'])} 個名詞白話解釋</summary><ul>{terms}</ul></details>
        <details class="explain"><summary>進階限制與驗收細節</summary><ul>{keep}</ul></details>
        <details class="explain"><summary>影片和頁內互動說明</summary><ul>{logic}</ul></details>
        <details class="explain"><summary>本課官方延伸資料（可略過）</summary><ul>{' '.join(ext_links) if ext_links else '<li>本課沒有額外外部參考連結。</li>'}</ul></details>
      </section>
      <section class="lesson-section" id="next" data-current-step data-step-title="課程完成：決定繼續還是稍後再做" aria-labelledby="next-title">
        <span class="small-label">完成後</span><h2 id="next-title">停喺度，或者接住學</h2><p>完成目標後，可以先標記本課；進度只會留在目前瀏覽器。也可以分幾次學，唔使一次做完。</p><nav class="lesson-nav">{prior}{following}</nav>
      </section>
    </div>
  </main>
  <footer class="site-footer"><div class="wrap footer-row"><a class="brand" href="../index.html"><img src="../assets/favicon.png" width="36" height="36" alt=""><span>雲端搭檔<small>CLOUD TRIO LAB</small></span></a><span>香港廣東話 · 十課實作課</span><a href="../downloads/cloud-trio-course.zip">下載完整課程包</a></div></footer>
</body>
</html>
'''


def main() -> None:
    for lesson in LESSONS:
        page = ROOT / "lessons" / f"{lesson['lesson']}.html"
        page.write_text(build(lesson), encoding="utf-8")
        print(f"built {page.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
