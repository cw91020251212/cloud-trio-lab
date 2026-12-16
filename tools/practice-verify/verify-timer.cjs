// 第02課重跑測試：需要 Node.js。喺解壓後嘅練習資料夾執行：node verify-timer.cjs
// 讀 starter/finished 嘅原始 JavaScript，只模擬開始掣、重設掣、狀態文字；
// 計時同取消用真實 setTimeout / clearTimeout，冇加速時間。
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const sleep = ms => new Promise(r => setTimeout(r, ms));

function loadPage(file) {
  const html = fs.readFileSync(path.join(__dirname, file), 'utf8');
  const match = html.match(/<script>([\s\S]*?)<\/script>/);
  if (!match) throw new Error(file + ' 搵唔到 script');
  const els = {
    '#start': { disabled: false, onclick: null },
    '#reset': { disabled: false, onclick: null },
    '#status': { textContent: '未開始' },
  };
  const ctx = { document: { querySelector: s => els[s] }, setTimeout, clearTimeout, console };
  vm.createContext(ctx);
  vm.runInContext(match[1], ctx);
  const seconds = Number((match[1].match(/const seconds = (\d+);/) || [])[1]);
  return { els, seconds };
}

async function check(name, file) {
  const { els, seconds } = loadPage(file);
  if (!seconds) throw new Error(name + ' 讀唔到 seconds');
  // 完成
  let t0 = Date.now();
  els['#start'].onclick();
  if (!els['#start'].disabled) throw new Error(name + ' 計時中開始掣應該 disabled');
  await sleep(seconds * 1000 + 200);
  if (!els['#status'].textContent.includes('時間到')) throw new Error(name + ' 冇出時間到提示');
  if (els['#start'].disabled) throw new Error(name + ' 完成後開始掣應該恢復');
  console.log(`PASS ${name}: completed; observation after ${Date.now() - t0} ms`);
  // 重設取消
  els['#start'].onclick();
  await sleep(300);
  els['#reset'].onclick();
  if (els['#start'].disabled) throw new Error(name + ' 取消後開始掣應該恢復');
  await sleep(seconds * 1000 + 200);
  if (els['#status'].textContent.includes('時間到')) throw new Error(name + ' 重設後舊提示唔應該再彈出');
  console.log(`PASS ${name}: reset; no old message after ${seconds + 1} seconds`);
  // 重設後再開始
  els['#start'].onclick();
  await sleep(seconds * 1000 + 200);
  if (!els['#status'].textContent.includes('時間到')) throw new Error(name + ' 重設後再開始冇出提示');
  console.log(`PASS ${name}: restart after reset`);
}

(async () => {
  await check('starter', 'starter/index.html');
  await check('finished', 'finished/index.html');
  console.log('全部通過。');
})().catch(e => { console.error('FAIL:', e.message); process.exit(1); });
