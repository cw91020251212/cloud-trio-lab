# Cloud Trio 實機練習記錄

呢份練習會喺新資料夾入面做 Git 推送、還原、圖片請求同 SQLite 保存。全部都係本機操作，唔需要 GitHub 或 Cloudflare 帳戶。只用假筆記同假提醒。

## 開一個全新練習目錄

以下指令適用於 Linux Bash。Windows 可以用 WSL。需要已安裝 Git、Python 3 同 curl；SQLite 用 Python 內置模組，唔使另裝 sqlite3 指令。每段按順序貼入同一個終端機，唔好貼入網站編輯器。

```bash
git --version
python3 --version
curl --version
LAB=$(mktemp -d /tmp/cloud-trio-practice-XXXXXX)
export LAB
printf '今次練習目錄：%s\n' "$LAB"
```

`mktemp` 每次都會開新目錄。記低畫面顯示嘅路徑，方便之後搵返檔案。唔好喺原本網站目錄執行。

## 第03課：儲存、提交，再送去本機接收庫

`printf` 會寫入檔案，相當於編輯完再 Save。先記錄 v1，再改成 v2，睇下提交前有咩分別。

```bash
mkdir "$LAB/git-lab"
cd "$LAB/git-lab"
git init -b main
git config user.name 'Cloud Trio Local Learner'
git config user.email 'learner@example.invalid'
printf '版本：v1\n' > note.txt
git add note.txt
git commit -m '加入練習筆記'
printf '版本：v2\n' > note.txt
git status --short
git log -1 --format=%s
```

最後兩條指令預期顯示：

```text
 M note.txt
加入練習筆記
```

`M` 表示檔案改咗，但未提交。歷史仲未有 v2。上面嘅姓名同電郵只設喺呢個練習庫，唔係登入帳戶。

```bash
git add note.txt
git commit -m '更新筆記到 v2'
git init --bare -b main "$LAB/remote.git"
git remote add origin "$LAB/remote.git"
git push -u origin main
git --git-dir="$LAB/remote.git" show main:note.txt
git --git-dir="$LAB/remote.git" log -1 --format='%h %s'
git status --porcelain
```

Push 輸出會有 `main -> main`。接收庫讀返會見 `版本：v2`，log 會見 `更新筆記到 v2`。提交編號因人同執行時間而異。最後一條指令冇輸出，表示冇未提交改動。

`remote.git` 係同一部機上嘅 bare 接收庫，只有 Git 記錄，冇一般工作檔案。呢度係練習 Push 嘅流程。第03課嘅 Publish repository／GitHub 驗收，要登入自己帳戶再另外做；今次冇上傳 GitHub。

## 第05課：還原錯版，保留歷史

接住喺同一個練習庫執行。今次只改筆記文字，方便直接睇到還原結果。

```bash
cd "$LAB/git-lab"
printf '錯版：唔好用\n' > note.txt
git add note.txt
git commit -m '故意改壞筆記'
git revert --no-edit HEAD
cat note.txt
git log -3 --format='%h %s'
```

`cat` 預期顯示 `版本：v2`。log 由新到舊，會見到以下三條訊息，前面另有各自嘅提交編號：

```text
Revert "故意改壞筆記"
故意改壞筆記
更新筆記到 v2
```

Revert 新增咗一筆還原提交，錯版記錄仍然留喺歷史。呢段冇再 Push，所以接收庫仲停喺第03課嘅提交。正式網站要推送還原提交、等部署完成，再開返同一條公開網址驗收。

## 第05課：圖片檔名大小寫，404 同 200

呢段會建立 `assets/Soup.svg`，再用 curl 請求兩種大小寫。Python 會自選一個可用連接埠，測完即刻關閉伺服器。

```bash
mkdir -p "$LAB/http-lab/assets"
printf '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="30"><text x="1" y="20">Soup</text></svg>\n' > "$LAB/http-lab/assets/Soup.svg"
python3 - <<'PY'
import functools
import os
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

folder = os.path.join(os.environ['LAB'], 'http-lab')
handler = functools.partial(QuietHandler, directory=folder)
server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
thread = threading.Thread(target=server.serve_forever)
thread.start()
try:
    for path in ['assets/soup.svg', 'assets/Soup.svg']:
        url = f'http://127.0.0.1:{server.server_port}/{path}'
        code = subprocess.check_output(
            ['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', url],
            text=True,
        )
        print(f'{path} → HTTP {code}')
finally:
    server.shutdown()
    server.server_close()
    thread.join()
    print('本機 HTTP 伺服器已停止')
PY
```

喺大小寫敏感嘅 Linux 檔案系統，預期顯示：

```text
assets/soup.svg → HTTP 404
assets/Soup.svg → HTTP 200
本機 HTTP 伺服器已停止
```

404 係搵唔到指定檔案，200 係成功取得檔案。macOS 或 Windows 嘅部分檔案系統唔分大小寫，可能兩次都回 200；想重做呢個差別，可以用 Linux 或 WSL 嘅 `/tmp`。

`127.0.0.1`／localhost 只係目前部機。手機開自己嘅 localhost，唔會連到電腦嘅網站。呢段冇做 Pages 部署，亦冇公開網址。

## 第08課：SQLite 新增、更新，同關閉後讀返

Python 用同一個 `.db` 檔案保存資料。`commit()` 係將資料庫交易寫實，唔係 Git 提交。

```bash
mkdir "$LAB/sqlite-lab"
python3 - <<'PY'
import os
import sqlite3

path = os.path.join(os.environ['LAB'], 'sqlite-lab', 'reminders.db')
con = sqlite3.connect(path)
con.execute('CREATE TABLE reminders (id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)')
con.execute('INSERT INTO reminders (title) VALUES (?)', ('試煲湯',))
con.commit()

def show(label, connection):
    row = connection.execute('SELECT id,title,done FROM reminders').fetchone()
    print(label + '：' + ' | '.join(map(str, row)))

show('新增後', con)
con.execute('UPDATE reminders SET done=1 WHERE id=1')
con.commit()
show('更新後', con)
con.close()
con = sqlite3.connect(path)
show('關閉再開', con)
con.close()
print('資料庫檔案：' + path)
PY
```

預期顯示以下三行，之後係實際資料庫路徑：

```text
新增後：1 | 試煲湯 | 0
更新後：1 | 試煲湯 | 1
關閉再開：1 | 試煲湯 | 1
```

`done=0` 係未完成，`done=1` 係已完成。重新開連線仍讀到 1，證明呢次更新已保存喺同一個本機檔案。重做時由第一節開新目錄，避免再建同一張表而出錯。

呢段只係 SQLite 資料操作對照，冇啟動 Worker、冇 D1 binding，亦冇測口令或 401。第08課嘅 D1 雲端資料庫要另外建立同部署。兩部裝置讀寫同一條 HTTPS 網址，先係課程要求嘅雲端同步驗收。

## 今次實際執行嘅證據

2026-12-09 喺 Linux 沙盒實際執行，隔離目錄係 `/tmp/cloud-trio-evidence-6b34kola`。HTTP 伺服器測完已停止；本機 Git 同 SQLite 檔案保留喺該目錄。暫存目錄可能由系統清理，課程保存嘅係以下文字記錄。

補充畫面資料放喺 `/home/ubuntu/trio_lab/course/production/evidence/03.json`、`05.json` 同 `08.json`。每份最多五行，內容都來自今次結果。

原始記錄同樣放喺 evidence 目錄：`03-git-transcript.txt` 記錄提交同本機 Push；`05-revert-transcript.txt` 記錄還原後內容及歷史；`05-http-transcript.txt` 記錄實際 curl 請求；`08-sqlite-transcript.txt` 記錄 SQLite 操作同三次讀取。

今次只完成本機對照。GitHub 發佈、Cloudflare 部署同兩機驗收都冇執行，課程章節檔案亦冇更改。
