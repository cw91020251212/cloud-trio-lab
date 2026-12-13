(() => {
  'use strict';
  const by = (id) => document.getElementById(id), key = 'cloud-trio-studio.1';
  let data = { done: [], last: '' };
  try { const s = JSON.parse(localStorage.getItem(key) || '{}'); if (Array.isArray(s.done)) data.done = [...new Set(s.done.filter(n => /^(0[1-9]|10)$/.test(n)))]; if (/^(0[1-9]|10)$/.test(s.last)) data.last = s.last; } catch (_) { /* Private/offline environments may disallow storage. */ }
  const store = () => { try {localStorage.setItem(key, JSON.stringify(data));return true;} catch (_) {return false;} };
  const complete = document.querySelector('[data-complete]');
  const noteSave = (ok) => { if (!ok && by('offlineNote')) by('offlineNote').hidden = false; };
  const setup = () => { if (!complete) return;const n=complete.dataset.complete, yes=data.done.includes(n); complete.textContent=yes?'已完成本課 ✓（撤銷）':'標記本課已完成';complete.setAttribute('aria-pressed', String(yes)); };
  if(complete){ data.last=complete.dataset.complete;noteSave(store());setup();complete.addEventListener('click', () => {const n=complete.dataset.complete;data.done=data.done.includes(n)?data.done.filter(x=>x!==n):[...data.done,n];const ok=store();setup();noteSave(ok);by('saveNote').textContent=ok?'已更新呢個瀏覽器嘅進度。':'今頁已標記。瀏覽器未能記住，記低課號就得。';}); }
  if(by('resume') && data.last){const next=data.done.includes(data.last)?Array.from({length:10},(_,i)=>String(i+1).padStart(2,'0')).find(t=>!data.done.includes(t)):data.last;const target=next||data.last;by('resume').href='lessons/'+target+'.html';by('resume').querySelector('span').textContent=(next?'繼續學習 · 第':'重溫 · 第')+target+'課';}
  if(by('tally')&&data.done.length) by('tally').textContent='呢個瀏覽器已完成 '+data.done.length+' / 10 課。有「已完成」嘅就係做過嘅課。';
  document.querySelectorAll('.row[data-num]').forEach(a=>{if(data.done.includes(a.dataset.num))a.classList.add('finished');});
  by('soupForm')?.addEventListener('submit',e=>{e.preventDefault();const n=by('people').valueAsNumber;if(!Number.isInteger(n)||n<1||n>10000)return;by('soupResult').textContent=n+' 人 × 250 毫升 ＝ '+(n*250)+' 毫升';});
  let timer=null;by('timerStart')?.addEventListener('click',()=>{clearTimeout(timer);by('timerStart').disabled=true;by('timerOut').textContent='計時中，等 5 秒。';timer=setTimeout(()=>{by('timerOut').textContent='時間到！';by('timerStart').disabled=false;},5000);});by('timerReset')?.addEventListener('click',()=>{clearTimeout(timer);timer=null;by('timerStart').disabled=false;by('timerOut').textContent='已重設，舊提示已取消。';});
  const sf=by('shareForm'); if(sf){const input=by('shareUrl'), can=document.querySelector('link[rel="canonical"]'); if(location.protocol==='https:' && can && new URL(can.href).origin===location.origin){input.value=new URL('.',can.href).href;}
    sf.addEventListener('submit',e=>{e.preventDefault();let u;try{u=new URL(input.value.trim());}catch(_){by('shareMsg').textContent='請貼上完整公開 HTTPS 網址。';return;}if(u.protocol!=='https:'||u.username||u.password||/^(localhost|127\.|0\.0\.0\.0|\[::1\])/.test(u.hostname)||u.hostname.endsWith('.manus.computer')){by('shareMsg').textContent='請用毋須登入嘅公開 HTTPS 網址，唔好用本機或預覽網址。';return;}const url='https://wa.me/?text='+encodeURIComponent('雲端搭檔｜由零開始整工具\n'+u.href);const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.click();by('shareMsg').textContent='喺 WhatsApp 檢查草稿，再決定傳唔傳。';});}
})();
