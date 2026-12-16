#!/usr/bin/env python3
# 第06課重跑測試：需要 Python 3 同 Node.js。喺解壓後嘅練習資料夾執行：
#   python3 verify_local.py
# 用 Node 模擬瀏覽器儲存同畫面元素，行 finished/starter 嘅原始 app.js，
# 檢查儲存、匯出、清空只清本課、匯入還原、錯格式匯入保留原資料。
# 唔需要 playwright、Chromium 或網絡。
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
function load(file, store) {
  const els = {};
  const mk = id => els[id] || (els[id] = { id, textContent: '', value: '', files: [], onclick: null,
    click() { this.clicked = true; }, remove() {} });
  const downloads = [];
  const ctx = {
    console, setTimeout, clearTimeout, Blob,
    localStorage: {
      getItem: k => (k in store ? store[k] : null),
      setItem: (k, v) => { store[k] = String(v); },
      removeItem: k => { delete store[k]; },
      clear: () => { for (const k of Object.keys(store)) delete store[k]; },
    },
    document: {
      getElementById: mk,
      createElement: () => { const a = { click() { downloads.push(a.download); }, remove() {} }; return a; },
      body: { appendChild() {} },
    },
    URL: { createObjectURL: () => 'blob:test', revokeObjectURL: () => {} },
    confirm: () => true,
  };
  ['note','save','export','clear','file','import','display','status'].forEach(mk);
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(file, 'utf8'), ctx);
  return { els, downloads };
}
const assert = (cond, msg) => { if (!cond) throw new Error(msg); };
(async () => {
  // finished：儲存、匯出、清空只清本課、匯入、錯格式保留
  const store = { 'other-tool': 'keep-me' };
  let { els, downloads } = load(process.argv[1], store);
  els.note.value = '試煲湯';
  els.save.onclick();
  assert(JSON.parse(store['trio-lesson06-note-v1']).note === '試煲湯', '儲存失敗');
  console.log('PASS finished: 儲存');
  els.export.onclick();
  assert(downloads.includes('soup-backup.json'), '匯出檔名唔啱');
  console.log('PASS finished: 匯出 soup-backup.json');
  const backup = store['trio-lesson06-note-v1'];
  els.clear.onclick();
  assert(!('trio-lesson06-note-v1' in store), '清空後本課資料仲喺度');
  assert(store['other-tool'] === 'keep-me', '清空唔應該刪其他工具資料');
  console.log('PASS finished: 清空只清本課，其他資料保留');
  els.file.files = [{ size: backup.length, text: async () => backup }];
  await els.import.onclick();
  assert(JSON.parse(store['trio-lesson06-note-v1']).note === '試煲湯', '匯入還原失敗');
  console.log('PASS finished: 匯入還原');
  const bad = JSON.stringify({ version: 2, note: '錯版本' });
  els.file.files = [{ size: bad.length, text: async () => bad }];
  await els.import.onclick();
  assert(JSON.parse(store['trio-lesson06-note-v1']).note === '試煲湯', '錯格式匯入唔應該破壞原資料');
  console.log('PASS finished: 錯格式匯入被拒絕，原資料保留');
  // starter：兩個 TODO 如預期報錯，唔刪資料
  const store2 = { 'trio-lesson06-note-v1': backup, 'other-tool': 'keep-me' };
  ({ els } = load(process.argv[2], store2));
  els.export.onclick();
  assert(els.status.textContent.includes('TODO 1'), 'starter 匯出應該提示 TODO 1');
  els.clear.onclick();
  assert(els.status.textContent.includes('TODO 2'), 'starter 清空應該提示 TODO 2');
  assert(store2['trio-lesson06-note-v1'] === backup && store2['other-tool'] === 'keep-me',
         'starter 唔應該刪資料');
  console.log('PASS starter: 兩個 TODO 如預期報錯，資料保留');
  console.log('全部通過。');
})().catch(e => { console.error('FAIL:', e.message); process.exit(1); });
"""


def main() -> int:
    node = shutil.which("node")
    if not node:
        print("搵唔到 Node.js。基本練習只需要瀏覽器；想重跑呢個測試，請先安裝 Node.js。")
        return 2
    finished = BASE / "finished" / "app.js"
    starter = BASE / "starter" / "app.js"
    for f in (finished, starter):
        if not f.exists():
            print(f"搵唔到 {f}，請喺解壓後嘅練習資料夾執行。")
            return 2
    # 備份範例格式檢查（純 Python）
    sample = json.loads((BASE / "finished" / "sample-backup.json").read_text(encoding="utf-8"))
    assert sample.get("version") == 1 and isinstance(sample.get("note"), str), "sample-backup.json 格式唔啱"
    print("PASS sample-backup.json 格式")
    result = subprocess.run(
        [node, "-e", HARNESS, str(finished), str(starter)],
        text=True, encoding="utf-8",
    )
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
