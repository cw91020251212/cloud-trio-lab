(() => {
  'use strict';
  const by = (id) => document.getElementById(id), key = 'cloud-trio-studio.1';
  let data = { done: [], last: '' };
  try { const s = JSON.parse(localStorage.getItem(key) || '{}'); if (Array.isArray(s.done)) data.done = [...new Set(s.done.filter(n => /^(0[1-9]|10)$/.test(n)))]; if (/^(0[1-9]|10)$/.test(s.last)) data.last = s.last; } catch (_) { /* Private/offline environments may disallow storage. */ }
  const store = () => { try {localStorage.setItem(key, JSON.stringify(data));return true;} catch (_) {return false;} };
  const complete = document.querySelector('[data-complete]');
  const noteSave = (ok) => { if (by('offlineNote')) by('offlineNote').hidden = ok; };
  const setup = () => { if (!complete) return;const n=complete.dataset.complete, yes=data.done.includes(n); complete.textContent=yes?'已完成本課 ✓（撤銷）':'標記本課已完成';complete.setAttribute('aria-pressed', String(yes)); };
  if(complete){ data.last=complete.dataset.complete;noteSave(store());setup();complete.addEventListener('click', () => {const n=complete.dataset.complete;data.done=data.done.includes(n)?data.done.filter(x=>x!==n):[...data.done,n];const ok=store();setup();noteSave(ok);by('saveNote').textContent=ok?'已更新呢個瀏覽器嘅進度。':'今頁已標記。瀏覽器未能記住，記低課號就得。';}); }
  if(by('resume') && data.last){const next=Array.from({length:10},(_,i)=>String(i+1).padStart(2,'0')).find(t=>!data.done.includes(t));const target=next||data.last;by('resume').href='lessons/'+target+'.html';by('resume').querySelector('span').textContent=(next?'繼續學習 · 第':'重溫 · 第')+target+'課';}
  if(by('tally')&&data.done.length) by('tally').textContent='呢個瀏覽器已完成 '+data.done.length+' / 10 課。有「已完成」嘅就係做過嘅課。右邊時間只係影片長度，練習通常要耐啲，可以分開幾次做。';
  document.querySelectorAll('.row[data-num]').forEach(a=>{if(data.done.includes(a.dataset.num)){a.classList.add('finished');const label=a.getAttribute('aria-label')||a.textContent.trim();const s=document.createElement('span');s.textContent='已完成';a.appendChild(s);a.setAttribute('aria-label',label+'（已完成）');}});
  by('people')?.addEventListener('input',()=>{by('soupResult').textContent='改咗人數，撳「計算」睇新結果。';});by('soupForm')?.addEventListener('submit',e=>{e.preventDefault();const n=by('people').valueAsNumber;if(!Number.isInteger(n)||n<1||n>10000){by('soupResult').textContent='請輸入 1 至 10000 嘅整數。';return;}by('soupResult').textContent=n+' 人 × 250 毫升 ＝ '+(n*250).toLocaleString('en-US')+' 毫升';});
  let timer=null;by('timerStart')?.addEventListener('click',()=>{clearTimeout(timer);by('timerStart').disabled=true;by('timerOut').textContent='計時中，等 5 秒。';timer=setTimeout(()=>{by('timerOut').textContent='時間到！呢個係頁內提示。';by('timerStart').disabled=false;by('timerStart').focus();},5000);});by('timerReset')?.addEventListener('click',()=>{clearTimeout(timer);timer=null;by('timerStart').disabled=false;by('timerOut').textContent='未開始。';});
  const now = by('nowtext'), chips = [...document.querySelectorAll('.lesson-path a')];
  if (now && chips.length >= 5) {
    const nextDone = chips[4].textContent.includes('完成') ? '你去工具手冊，整理做過嘅嘢。' : '你去下一課。';
    const beats = [['prep-download', 0, '練習包解壓咗，見到「由呢度開始.txt」。'], ['watch', 1, '你知道今課要你做咩。'], ['steps', 2, '你部電腦嘅結果同課文寫嘅一樣。'], ['check', 3, '你唔使睇住條片，自己都做到。'], ['next', 4, nextDone]];
    let lastPick = -1;
    const paint = () => {
      let pick = beats[0];
      for (const beat of beats) { const el = by(beat[0]); if (el && el.getBoundingClientRect().top <= 140) pick = beat; }
      if (pick[1] === lastPick) return; lastPick = pick[1];
      now.textContent = '先做 ' + chips[pick[1]].textContent.trim() + '。做完：' + pick[2];
      chips.forEach((chip, i) => { if (i === pick[1]) chip.setAttribute('aria-current', 'step'); else chip.removeAttribute('aria-current'); });
    };
    paint();
    window.addEventListener('scroll', paint, { passive: true });
    window.addEventListener('resize', paint);
  }
  const sf=by('shareForm'); if(sf){const input=by('shareUrl'), can=document.querySelector('link[rel="canonical"]'); if(location.protocol==='https:' && can && new URL(can.href).origin===location.origin){input.value=new URL('.',can.href).href;}
    sf.addEventListener('submit',e=>{e.preventDefault();let u;try{u=new URL(input.value.trim());}catch(_){by('shareMsg').textContent='請貼上完整公開 HTTPS 網址。';return;}if(u.protocol!=='https:'||u.username||u.password||/^(localhost|127\.|0\.0\.0\.0|\[::1\]|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(u.hostname)||u.hostname.endsWith('.manus.computer')||u.hostname.endsWith('.local')||u.hostname.endsWith('.internal')){by('shareMsg').textContent='請用毋須登入嘅公開 HTTPS 網址，唔好用本機或預覽網址。';return;}const url='https://wa.me/?text='+encodeURIComponent('雲端搭檔｜由零開始整工具\n'+u.href);const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.click();by('shareMsg').textContent='喺 WhatsApp 檢查草稿，再決定傳唔傳。';});}
})();
