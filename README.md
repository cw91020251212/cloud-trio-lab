# 雲端搭檔｜三件套入門（Cloud Trio Lab）

十課香港廣東話實作課程，為零基礎學員提供由本機小工具、版本管理到雲端服務的循序練習。第 1–5 課是核心路線；第 6–10 課為按需要選修。30 秒上手及學習效率提升十倍是設計目標，尚未經學員研究或成效測量，不能當作實證結果。

原站：<https://cw91020251212.github.io/cloud-trio-lab/>

## 學員使用

1. 建議用電腦開首頁，按「由第一課開始」，沿核心路線逐課前進。手機可閱讀、看影片及檢視頁面，但第 1 課建立和修改程式檔的練習明確要求使用電腦；響應式介面不代表手機適合做該編碼練習。
2. 每課先按「下載本課練習」，解壓後按課頁步驟操作。不要直接在 ZIP 預覽內修改；練習包說明與課頁有出入時，以課頁為準。影片長度不是整課所需時間，可分段完成。
3. 第 5 課後可停在核心成果。第 6–10 課按興趣選修；需要 GitHub、Cloudflare 或 Firebase 的步驟會在課頁說明前置條件。公開練習庫前檢查並移除私人資料、密碼及私鑰；只用假資料做資料保存練習。
4. 首頁和課頁可切換自學／教學視圖；課頁另提供步驟導覽、練習驗收、進度標記及依該課實際支援情況提供的影片、字幕或講稿控制。完成標記只記在目前瀏覽器，不代表已部署作品或完成雲端驗收。

## 專案結構

- `index.html`：課程首頁與十課路線。
- `lessons/01.html` 至 `lessons/10.html`：保留原有 `.html` 課頁路徑。
- `practice/01.zip` 至 `practice/10.zip`：各課練習包；另有 `practice/all-lessons.zip`。
- `resources.html`、`share.html`：工具手冊與分享／下載頁。
- `assets/`、`media/`、`data/`：介面資產、影片／字幕與課程資料。
- `classic/`：保留的舊版概念教室，不是十課主線。
- `preview/`：隔離預覽 Worker、Wrangler 設定與最小預覽建置腳本。
- `tests/`、`tools/`、`evidence/`：自動測試、瀏覽器驗收工具及驗收記錄。

本專案是靜態課程教材。發布預覽只提供教材本身，不會替學員建立、部署或開通課程介紹的 GitHub、Cloudflare、Firebase 或其他雲端服務。

## 本機預覽與測試

網站不需安裝前端套件。需要 Python 3；Worker 單元測試使用 Node.js 內建測試執行器。以專案根目錄執行：

```bash
python3 -m http.server 18765 --bind 127.0.0.1
```

再於另一個終端機開啟本機 Chromium 瀏覽器驗收（需已安裝 Python Playwright 套件及 `/usr/bin/chromium`）：

```bash
python3 tools/browser_acceptance.py
```

驗收腳本會更新 `evidence/browser-acceptance.json` 和首頁／第 1 課截圖；不要把其本機伺服器狀態誤當託管預覽 HTTP 結果。已記錄 13 個改版頁面 × 4 個視窗寬度（320、375、768、1440 px），共 52 筆本機 Chromium 結果；116 次圖片檢查全數保留原比例，沒有橫向溢出或頁面錯誤。首頁與第 1 課在 320、375、768 px 均為單欄，1440 px 保持桌面雙欄。`evidence/` 內四張首頁／第 1 課手機（375×920）及桌面（1440×920）截圖可直接檢視。

執行單元測試：

```bash
python3 -m unittest discover -s tests -v
node --test preview/worker.test.mjs
```

目前兩組測試分別有 9 項 Python 測試和 5 項 Worker 測試通過。瀏覽器驗收 JSON 是以 loopback 本機 HTTP 伺服器進行；另有獨立的線上 HTTP 驗收記錄，詳見四項驗收報告。

## 隔離預覽建置與部署

預覽以專用目錄 `preview/` 的 `wrangler.jsonc` 和 `worker.mjs` 設定，不直接發布整個開發專案。建置腳本只複製執行所需的站台檔案至 `public/`，檢查 Cloudflare 暫存靜態資產限制，並拒絕覆寫非空目標目錄。以下使用專案旁的空目錄：

```bash
python3 preview/build_preview.py ../cloud-trio-preview
cd ../cloud-trio-preview
wrangler deploy --temporary
```

需要本機 Python 3 和 Wrangler CLI。使用臨時預覽部署，不部署至生產 GitHub Pages；部署前確認 Wrangler 顯示的是臨時部署流程。部署輸出中的 claim 資訊是敏感資料，不可寫入程式碼、提交記錄或驗收報告；只由獲授權的預覽擁有人安全保管並在有效時限內完成認領。不要在此 README 或其他公開文件記錄該資訊。

預覽路由設為 `html_handling: "none"`，保留 `/lessons/01.html` 等既有 `.html` 路徑；Worker 明確將首頁及目錄路徑映射至 `index.html`。影片路由交由 Worker 先處理：四段隨預覽封裝的小型影片由 Worker 提供 Range 支援；大型檔案則只允許下列固定白名單路徑代理至原站，不接受任意上游 URL：

- `media/03.mp4`
- `media/05.mp4`
- `media/07.mp4`
- `media/08.mp4`
- `media/09.mp4`
- `media/10.mp4`
- `downloads/cloud-trio-course.zip`

因此預覽使用者播放這六段影片或下載完整課程包時，仍依賴原站可連線且保留相應公開檔案。這是刻意維持的七項原站來源依賴；建置時它們不會被複製進預覽靜態目錄。其餘頁面、字幕、課別練習 ZIP 等由隔離預覽目錄提供。

## 驗收範圍與限制

`evidence/browser-acceptance.json` 記錄本機 Chromium 模擬的 52 筆頁面／寬度結果、116 次圖片比例檢查及互動驗收，並非實體手機測試。四張截圖分別是 `homepage-mobile.png`、`homepage-desktop.png`、`lesson01-mobile.png`、`lesson01-desktop.png`。影片播放、章節跳轉、0.95 倍速、全螢幕 API、字幕及斷線提示的瀏覽器測試聚焦第 1 課。`evidence/online-curl-acceptance.json` 另記錄線上 13 頁、十段影片的首 16 bytes Range、十份字幕及十個練習包的 HTTP 檢查；另一輪 Python HTTP 與無頭 Chromium 則遇上 Cloudflare 安全驗證／403，並未逐段完成線上瀏覽器播放測試。30 秒上手及十倍效率只屬設計目標，未做學員研究。
