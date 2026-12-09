# 《雲端搭檔》點樣教到一個新手親手做出軟件？

建議保留你個站嘅「煲湯」例子，但將第一課改成：**唔使開戶口，自己整一個識計數嘅掣。** 學員先整一個可以用嘅小工具，改一行，親眼見到答案跟住變；再將佢放上網，畀朋友喺另一部手機試。行到呢度，即使佢完全唔需要資料庫同推播，都已經學識由一個想法做到一件可以分享嘅作品。

想即刻試：打開[第一課廣東話示範片](./lesson01-cantonese.mp4)，再下載[配套練習包](./starter-kit.zip)。解壓後先睇 `由呢度開始.txt`。影片用實際文字編輯器同瀏覽器示範；練習包附 Windows、Mac 存檔方法、可複製嘅程式，同一個五秒計時器。現有網站未有改動。

## 原站邊度值得留，邊度會令人停低？

[你而家個教學站](https://cw91020251212.github.io/cloud-trio-lab/)有七課。用「煲湯 45 分鐘後提醒」講 Worker 做事、D1 記錄、FCM 送通知，係值得留嘅部分。尤其好嘅係第四課個工具選擇器：我實際揀「關掉網頁後，仍要在手機收到提醒」，佢會列出網頁、Worker 與排程、D1、FCM，亦提醒要有權限同背景接收設定。唔使將呢部分由頭寫過。[1] [2]

真正嘅斷位喺第五課。「先做好一張簡單網頁」對識寫程式嘅人係一步，對第一次做嘅人卻有幾個未答嘅問題：我要開邊個程式？檔案叫咩名？點解我雙擊之後見到嘅係一堆字？同樣，「取得網址」同「已送出通知」都需要畀學員睇到證據。原站有概念、有提醒、有官方連結，但公開頁未提供一套由空白檔做到上線、再教人救返錯版嘅練習。[1]

**首頁先改兩個入口。** 第一個寫「我未寫過程式：整第一個掣」，直接去影片、起步檔同第一題。第二個寫「我已經有網頁：想放上網／同步／收通知」，沿用原有選擇器。選完除了列工具，亦顯示下一課及驗收條件，例如「用另一部手機開到你自己個網址」。本機工具成為一條可以畢業嘅路，唔好逼所有人開齊三個服務。

## 第一堂點教：由一個空白檔，到一個自己改得識嘅工具

題目係「每人預 250 毫升，兩個人要預幾多水？」呢個數係練習假設，唔係食譜。教學時先打開完成畫面，撳掣見到 **500 毫升**，跟住由空白檔重做。

1. 用電腦建立 `soup-lab` 資料夾。Windows 開「記事本」；Mac 開「文字編輯」，去「格式」揀純文字。將練習包 `01-source.txt` 內容貼入新文件，以 UTF-8 另存為 `index.html`。Windows 留意唔好存成 `index.html.txt`；Mac 如問用邊個副檔名，揀 `.html`。[3] [4]
2. 用瀏覽器打開嗰個檔案。輸入 2，應見 500；輸入 4，應見 1000。望一望網址列：`file:` 代表瀏覽器讀緊你部機個檔案。朋友部手機上冇呢個檔，複製呢條地址畀佢係冇用嘅。[3]
3. 返回編輯器，搵 `Number(people) * 250`。改成 `* 300`，儲存，再去瀏覽器重新整理，用 2 人試，應見 600。到呢一刻先指住程式解釋：HTML 放輸入格同按鈕；CSS 改外觀；JavaScript 讀人數、計算、顯示答案。學員啱啱親手改嘅就係第三樣。
4. 關片做一題：**唔改人數嘅意思，令 3 人計出 900 毫升。** 再將標題改成「聚會果汁計算機」，另揀兩組數預計答案。咁先驗到佢識改一個新工具，而唔係淨係識複製。

呢堂只要電腦、純文字編輯器同瀏覽器；冇雲端服務費。手機用嚟睇片同稍後測公開網址。想試計時，就開練習包 `02-timer/index.html`：先試五秒，再試開始後按「重設」。保持頁面開住見到「時間到」，只證明頁內提示行得通，未證明關頁後會有手機通知。[5]

## 「推送」係推程式，定係推通知？用你自己個網址教一次

喺軟件教學入面，呢兩樣英文都有 *push*，但收件人完全唔同。**Git push** 係開發者將程式版本送去遠端儲存庫，例如 GitHub；**手機推播**係服務將一則訊息送向已登記、已同意接收嘅裝置。學員撳完 `Push origin`，唔會令手機彈通知。[6] [7]

「寄存」亦可以用你個站解釋：[GitHub 專案頁](https://github.com/cw91020251212/cloud-trio-lab)畀人睇檔案同版本；[GitHub Pages 網址](https://cw91020251212.github.io/cloud-trio-lab/)先係畀學員打開嘅網站。寄存服務保存並提供網站檔案；部署係將某個版本發佈到嗰度。網址中 `cw91020251212.github.io` 係主機名稱，`/cloud-trio-lab/` 係呢個專案嘅路徑。想用自己個 `.com`，先至需要另外註冊域名，再透過 DNS 指向寄存服務。買名字唔會幫你放好程式，練習亦唔使買名字。[1] [2] [8] [9]

**可以直接變成教材嘅發佈實習：**

1. 安裝 GitHub Desktop 並登入自己嘅 GitHub 帳戶。用 `File → New repository` 建立獨立練習專案，例如 `my-soup-lab`，勾選建立 README。`Repository → Show in Explorer／Finder` 開啟實際資料夾，將第一課 `index.html` 複製入去。唔好喺原本個教學站度練。[6]
2. 在編輯器將標題加上 `v1`，按 **Save／儲存**。GitHub Desktop 嘅 `Changes` 應見到檔案改動。填一句「加入份量計算機」，按 **Commit to main／記錄版本**。去 `History` 睇到條記錄；而家版本仲喺自己部機。[6]
3. 第一次按 **Publish repository**，其後更新先按 **Push origin**。跟 GitHub Free 呢條路，要用公開 repository；發佈前檢查冇真名單、密碼、服務帳戶私鑰或 `.env`。喺 GitHub 專案頁見到 `index.html` 同啱啱嗰條提交記錄，就證明版本已送到，但未證明網站可用。[6] [8]
4. 喺 GitHub 專案開 `Settings → Pages → Build and deployment`，揀 `Deploy from a branch`。選實際有 `index.html` 嘅分支，例如 `main`，再揀 `/(root)` 並儲存。等 `Actions` 嘅 Pages 部署成功，再用 `Settings → Pages → Visit site` 取得網址。用另一部手機開到 `v1`，先叫上線。[8] [10]
5. 將 `v1` 改成 `v2`。依次做 Save、Commit、Push、等部署。每步停一停，睇下邊度見到 `v2`：本機檔案、本機歷史、GitHub 專案、最後先係公開網站。若朋友仲見到舊版，先核對部署記錄同網址，唔好盲目再推。[6] [8]

**救援練習：** 故意推一個改壞標題嘅測試版本。GitHub Desktop 開 `History`，右擊**引入錯誤嗰筆提交**，揀 `Revert Changes in Commit`，再 Push，等新部署完成。去原本同一條網址見返正確標題。舊記錄會保留；如果外洩嘅係密鑰，唔可以只靠還原，要撤銷或輪換密鑰。[11] [12]

**如果暫時淨係想畀朋友試：** 另一條路係 Cloudflare Pages 的 Direct Upload。準備只包含公開成品嘅資料夾，確保 `index.html` 喺頂層；在 Workers & Pages 建立 Pages 專案，選拖放檔案，部署後用 `pages.dev` 網址測試。下一次要喺同一專案重新上載 production 版本。呢條路唔使先學 Git，但少咗上述自動跟隨版本嘅流程；Direct Upload 專案日後要轉 Git 整合需另建專案。建議作選修，唔好叫新手同一堂開兩套戶口。[13]

## 點解人哋個軟件做到，我嗰個做唔到？

**「我再開都仲見到，點解手機冇？」** 資料可以留喺瀏覽器，冇必然上雲。用固定嘅 `http://localhost` 測試網址或已部署 HTTPS 網址，用 `localStorage` 保存一項假資料。重開同一瀏覽器有、另一部機冇，正係預期結果。`localhost` 指當前部機，唔等於公開寄存。唔好靠 `file:` 測試長期保存，因為瀏覽器對本機檔案儲存嘅行為冇統一保證。[14] [15]

**「點先兩部機都見到同一項提醒？」** 畫面按「儲存」→ 向後台 API 送資料 → Worker 驗證請求 → 經綁定寫入雲端 D1。API 係兩邊約定點樣提出要求同回覆；綁定係設定邊個資料庫畀呢個 Worker 用。驗收要分兩半：電腦上傳「試煲湯」，手機按「從雲端讀取」見到同一筆；手機改成已完成，電腦再讀亦見到。另試斷網，畫面應顯示「未同步」，保留本機副本。查唔到資料時先分清瀏覽器儲存、本機測試 D1 同遠端 D1；部署程式唔會自動將本機測試資料搬過去。[14] [16] [17] [18]

**「分享同一個網址，係咪大家都可以睇晒啲資料？」** 分享前台唔代表應該共用私人記錄。認證回答「你係邊個」，授權回答「你有權讀邊筆」。單人實習用虛構資料同受保護嘅測試入口；公開多人版每次讀寫都要喺後台檢查擁有人。用帳戶 B 試讀帳戶 A 嘅測試記錄，應該被拒。服務帳戶私鑰放後台 Secret；Firebase 網頁配置、公開用嘅推播公鑰同伺服器私鑰，切勿當成同一樣嘢。[7] [12] [16]

**「見到『已設定』，點解鎖屏冇通知？」** 教材要提供三個分開嘅測試掣或步驟：① 保存一筆提醒並讀返；② 手機已授權後，即時派一條測試通知；③ 即時測試通過，先設兩分鐘後由雲端排程派送。每次要指出邊一段成功。FCM 接受一則訊息，唔係證明部手機已顯示，更唔係證明用戶睇咗。[7] [19] [20]

網頁推播要處理 HTTPS、裝置登記同權限，仲要有 service worker，即瀏覽器可喺背景收到事件時執行嘅程式。iPhone／iPad 要教到實際按邊度：以 iOS／iPadOS 16.4 起支援嘅主畫面網頁 App 做基線，加到主畫面、從圖示開啟、由用戶親手按「啟用通知」。唔好以為喺普通 Safari 分頁開到個站就已完成。拒絕授權就保留頁內提示，唔好不停彈窗。影片應分別拍前景、背景、拒絕三個結果。[7] [19] [21]

**「點解等 45 分鐘唔可以寫成每隔 45 分鐘巡一次？」** 每個人撳掣嘅時間唔同。應先記下該筆提醒嘅「到期時刻」，再由排程搵出已到期、未送出嘅記錄。Cloudflare Cron 用 UTC；`*/45 * * * *` 係每小時第 0 同第 45 分鐘，唔係每一筆提醒建立後 45 分鐘。測試記低到期、服務接受、手機顯示三個時刻，並試取消、重複巡查同過期唔補送。真係煲緊湯，要用手機系統或廚房計時器做主要提醒，唔靠教學推播熄火。[5] [19] [20] [22]

## 邊啲要畀錢？每課在「開通」之前顯示答案

以下係 **2026 年 12 月 9 日** 核對嘅方案；美元價格未計稅。建議收費卡直接顯示「呢一課用咩方案、邊個動作會收費、去邊度睇用量」。學員唔應該為完成核心課而買域名、開 AI 服務或升級付費。

- **只喺自己部機做第一課：** 唔用任何雲端服務，亦毋須輸入付款資料。用 GitHub Free 公開儲存庫發佈靜態教材，可以用平台提供嘅 `github.io` 網址。Pages 有每月 100 GB 頻寬軟限；呢個係使用限制，唔係每超過一 GB 就自動開一張 Pages 賬單。公開教材唔好夾帶私人資料。[8] [23]
- **Cloudflare Pages：** 純靜態檔案請求免費；呢句唔適用於背後執行程式嘅 Functions。免費方案用 Git 整合建置，每月 500 次建置，唔係只准 500 人睇網站。單一靜態檔案上限 25 MiB，製作長片時唔好假設可以直接塞入教材站。[24] [25]
- **Cloudflare Workers：** Free 每日 100,000 次請求，亦有 CPU 限制；Pages Functions 與其他 Workers 共用相應額度。冇升級時，超出免費配額可能會請求失敗，唔代表已自動轉付費。主動選 Workers Paid 則有每帳戶每月最低 US$5，即使課堂用量好少都要計。[24] [26]
- **Cloudflare D1：** 免費帳戶每日可讀 500 萬行、寫 10 萬行，總儲存 5 GB。讀係計「掃過幾多行」，唔係只計「最後畫面顯示幾行」。免費讀寫額度用盡會令查詢失敗；用量去 D1 的 `Metrics → Row Metrics` 睇。付費方案先按包含用量及超額費另計。[27]
- **Firebase FCM：** 推播服務本身喺 Spark 同 Blaze 都免費。純 FCM 練習唔使為咗「發一則通知」而開 Blaze。若綁定 Cloud Billing、使用其他收費產品或模型 API，就要另計。一般預算電郵係提醒，唔係整個專案嘅支出上限。[28] [29]
- **想用自訂域名或 AI：** 域名按註冊期及續期收費，要睇實際名稱嘅首年價同續期價；用平台網址可全程跳過。外部 AI API 係另一間供應商或另一個產品嘅賬，唔會因為網頁寄存免費就變免費。今次兩個練習都唔需要 AI。[9] [29] [30]

**畀學員自己計一次：** 假設 30 個人，每人每日建立兩個提醒，即每日 60 筆。如果每筆只新增一次、成功後更新一次，基本資料寫入係每日 120 行，未計索引、裝置登記、重試和刪除。排程就唔同：每分鐘巡一次，全日已經巡 1,440 次，即使當日冇人新增提醒。呢啲係估算，唔係實測賬單。作業係喺試用前記低假設，試完打開後台，比對真正掃描行數；最後停用測試排程同清走假資料。[20] [27]

## 幾多條廣東話片先夠？建議十條，頭五條先上

分界唔係片長，而係**每條片完結時，學員多做到一件咩事**。第一條係今次已製作嘅實機示範；其餘九條係建議拍攝清單，唔係已錄成嘅影片。操作較多嘅課預留約 4–8 分鐘；如果同一段要學員同時處理兩種錯誤，寧願拆章節，唔好加快把聲。

1. **整第一個識計數嘅掣。** 由空白檔貼程式、儲存、用瀏覽器開、改公式。作品係自己嘅份量計算機；驗收係 3 人得 900 毫升。今次示範片可即刻睇。
2. **撳掣開始，五秒後發生咩事？** 用計時器起步檔學事件、變數同毫秒；試重設，再試關頁。驗收係自行改為三秒，撳重設後唔會再彈舊提示。
3. **儲存咗，點解 GitHub 冇變？** 實拍 GitHub Desktop 的 Changes、History 同遠端專案頁。學員交一條新 commit 訊息，指出邊一步之前檔案仲未上網。[6]
4. **畀朋友一條真係開到嘅網址。** 由 Pages 設定行到 `Visit site`，用另一部機開。驗收係朋友見到 `v2`，而唔係見到一頁 GitHub 原始碼。[8] [10]
5. **推錯版，點救返？** 刻意改錯標題，示範 `Revert` 同重新部署；再示範圖片路徑 404 點檢查。學員用同一個網址還原到好版本，先完成核心課。[11]
6. **點解我部電腦記得，手機唔記得？** 用已發佈頁面示範本機保存，重新整理後再讀，換瀏覽器對照。加匯出／匯入練習，令學員真係有一份自己控制嘅備份。[14]
7. **個掣點樣搵後台幫手？** 前台向 Worker 測試 API 取一個回覆；分清畫面顯示、網絡回應同伺服器日誌。驗收係改錯路徑見到 404、修正後讀到預期內容，而唔係見到任何回覆都當成功。[16] [18]
8. **手機同電腦讀同一份資料。** 示範 Worker 綁定 D1，用假記錄做兩部機讀寫；要有登入或受限測試入口。學員要同時交成功讀回及未授權被拒兩種結果。[12] [16] [17]
9. **關頁後收一條自己同意嘅通知。** 先做即時測試，唔加排程。拍自己支援嘅手機真機畫面，再交代另一平台操作差異。驗收係前景／背景分別觀察；拒絕通知亦有可用畫面。[7] [19] [21]
10. **由「即時送」變成「到鐘先送」。** 接上到期時間與雲端排程，先兩分鐘驗證，再設 45 分鐘。學員交出時間記錄，查一次用量，停用測試排程。到此先完成原本煲湯提醒個例子。[20] [22] [27]

**而家已經有得睇嘅廣東話補充片：** 下列作者喺課程名稱或說明明列廣東話／粵語，唔係單憑繁體標題估語言。建議嵌入原作者播放器或連去原片，旁邊寫明本課要睇咩；唔好要求學員先睇完整套。

- 想知「撳個掣點樣改畫面」：梁浩賢 [JavaScript 第 24 課：事件與圖片放大縮小](https://www.youtube.com/watch?v=CvBxedxSYXQ)。先睇佢點將按鈕連去一個動作，再返練習將動作改成「計算」。未識點加入 JavaScript，可以由[同一廣東話課程](https://www.youtube.com/playlist?list=PL91gvBcdjUtbNTq-wxaMDLmx6-REWwKGc)第 3、4 課開始。[31] [32]
- 想知「推咗上 GitHub，下一步點樣變網站」：梁浩賢 [Git + GitHub 第 12 課：GitHub Pages 免費靜態網站](https://www.youtube.com/watch?v=qc2G4H-1u2U)。同一[廣東話 Git 課程](https://www.youtube.com/playlist?list=PL91gvBcdjUtY7KkkUxtZgAWx-q-QhDrWu)可補 commit 同 push。影片介面較舊；而家撳邊度，以本報告嘅 Pages 路徑同官方文件為準。對完全新手，指令版作選修，唔好同 Desktop 版一齊教。[10] [33] [34]

新製影片統一用**香港廣東話旁白、繁體中文字幕**。英文按鈕名跟實際畫面，例如畫面寫 `Push origin` 就保留英文，再用廣東話解釋。每段只開示範所需視窗，放大游標附近內容；將「暫停，自己試」放喺顯示答案之前。手機可全螢幕，鍵盤亦要操作到播放器。片下保留文字步驟、程式、預期結果；唔方便開聲嘅人一樣學得到。

## 邊三項改動先做，點知改完有效？

**第一輪：先做好「由零到分享」五課。** 首頁加兩個入口，沿用現有角色介紹作「想知點解」連結。每課固定有「要準備咩」「跟住做」「做啱會見到乜」「見唔到點查」；另附起步檔同完成樣本。喺分享按鈕旁分開「分享教材」同「打開我嘅作品」，避免學員交錯網址。

**第二輪：喺最易卡住嘅位加救援。** 例如網站首頁 404：先撳 `Visit site` 核對網址，再查發佈分支、目錄同頂層 `index.html`；如果只係圖片唔見，查相對路徑同大小寫。見到頁面正常但手機冇資料，就去同步課，唔好叫學員重部署網站。每張救援卡以「你見到乜」做標題，附一個成功畫面與一項檢查，並連返對應官方步驟。[3] [8] [10] [17]

**第三輪：先真機跑通，後公開進階片。** 同步要兩機讀返同一筆假資料；推播要錄低實際機型、系統、瀏覽器、測試日期及前景／背景結果。每張收費卡加「最後核對日期」同官方連結。平台改畫面時，可以只換嗰段影片同對應步驟，唔使重錄整套。

**試教驗收建議：** 搵五位未寫過程式嘅人，一人一部電腦；唔示範答案，畀佢哋用教材整另一個小工具，例如「聚會飲品份量計算機」。交出自己嘅本機檔案、兩組自訂測試數字，以及一條另一部手機開得到嘅作品網址。最後請佢用一句自己嘅說話分清「推程式」同「推通知」。建議首輪目標係至少四人毋須導師接手就完成核心作品；記低其他人第一次卡住嘅畫面，先修嗰一課，再決定要唔要加片。呢個係建議驗收門檻，唔係已做過嘅學員測試。

## References

[1]: https://cw91020251212.github.io/cloud-trio-lab/ "雲端搭檔原站：三件套入門"
[2]: https://github.com/cw91020251212/cloud-trio-lab "Cloud Trio Lab 公開專案與 README"
[3]: https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Environment_setup/Dealing_with_files "MDN：建立網頁資料夾及檔案"
[4]: https://support.apple.com/guide/textedit/work-with-html-documents-txted0b6cd61/mac "Apple：在文字編輯中處理 HTML 檔案"
[5]: https://developer.mozilla.org/en-US/docs/Web/API/Window/setTimeout "MDN：網頁計時、延遲及背景限制"
[6]: https://docs.github.com/en/desktop/overview/creating-your-first-repository-using-github-desktop "GitHub Desktop：建立及發佈第一個儲存庫"
[7]: https://firebase.google.com/docs/cloud-messaging/web/get-started "Firebase：網頁版 Cloud Messaging 入門"
[8]: https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site "GitHub：建立 GitHub Pages 網站"
[9]: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_domain_name "MDN：域名、DNS 與註冊期"
[10]: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site "GitHub：設定 Pages 發佈分支與來源"
[11]: https://docs.github.com/en/desktop/managing-commits/reverting-a-commit-in-github-desktop "GitHub Desktop：還原一筆提交"
[12]: https://developers.cloudflare.com/workers/configuration/secrets/ "Cloudflare Workers：保管伺服器端秘密"
[13]: https://developers.cloudflare.com/pages/get-started/direct-upload/ "Cloudflare Pages：拖放上載、更新及限制"
[14]: https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage "MDN：localStorage 的保存範圍與限制"
[15]: https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Tools_and_setup/set_up_a_local_testing_server "MDN：本機測試伺服器"
[16]: https://developers.cloudflare.com/d1/get-started/ "Cloudflare D1：資料庫與 Worker 綁定入門"
[17]: https://developers.cloudflare.com/d1/best-practices/local-development/ "Cloudflare D1：本機及遠端開發"
[18]: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch "MDN：Fetch 請求、回應及錯誤"
[19]: https://firebase.google.com/docs/cloud-messaging/js/receive "Firebase：前景及背景接收網頁推播"
[20]: https://developers.cloudflare.com/workers/configuration/cron-triggers/ "Cloudflare Workers：UTC 與排程觸發器"
[21]: https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/ "WebKit：iOS 及 iPadOS 主畫面網頁推播"
[22]: https://firebase.google.com/docs/cloud-messaging/error-codes "Firebase：FCM 錯誤及處理方式"
[23]: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits "GitHub：Pages 流量及使用限制"
[24]: https://developers.cloudflare.com/pages/functions/pricing/ "Cloudflare Pages：靜態請求與 Functions 收費"
[25]: https://developers.cloudflare.com/pages/platform/limits/ "Cloudflare Pages：建置及檔案限制"
[26]: https://developers.cloudflare.com/workers/platform/pricing/ "Cloudflare Workers：免費及付費方案"
[27]: https://developers.cloudflare.com/d1/platform/pricing/ "Cloudflare D1：讀行、寫行及儲存計費"
[28]: https://firebase.google.com/docs/projects/billing/firebase-pricing-plans "Firebase：Spark、Blaze 與預算通知"
[29]: https://firebase.google.com/docs/ai-logic/pricing "Firebase：AI Logic 與模型 API 費用"
[30]: https://www.cloudflare.com/products/registrar/ "Cloudflare Registrar：註冊與續期收費"
[31]: https://www.youtube.com/watch?v=CvBxedxSYXQ "梁浩賢：JavaScript 第 24 課，事件與圖片縮放"
[32]: https://www.youtube.com/playlist?list=PL91gvBcdjUtbNTq-wxaMDLmx6-REWwKGc "梁浩賢：廣東話 JavaScript 入門課程"
[33]: https://www.youtube.com/watch?v=qc2G4H-1u2U "梁浩賢：Git 與 GitHub 第 12 課，靜態網站寄存"
[34]: https://www.youtube.com/playlist?list=PL91gvBcdjUtY7KkkUxtZgAWx-q-QhDrWu "梁浩賢：廣東話 Git 與 GitHub 版本控制課程"
