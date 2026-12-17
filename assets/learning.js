(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const app = document.querySelector('main[data-homepage], main[data-lesson]');
  const shareForm = byId('shareForm');
  if (shareForm) {
    const input = byId('shareUrl');
    shareForm.addEventListener('submit', event => {
      event.preventDefault();
      let url;
      try { url = new URL(input.value.trim()); }
      catch (_) { byId('shareMsg').textContent = '請貼上完整公開 HTTPS 網址。'; return; }
      const privateHost = /^(localhost|127\.|0\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|\[::1\]|\[(?:fc|fd|fe[89ab])[^\]]*\])/.test(url.hostname)
        || url.hostname.endsWith('.local') || url.hostname.endsWith('.internal')
        || url.hostname === 'workers.dev' || url.hostname.endsWith('.workers.dev')
        || url.hostname === 'pages.dev' || url.hostname.endsWith('.pages.dev');
      if (url.protocol !== 'https:' || url.username || url.password || privateHost) {
        byId('shareMsg').textContent = '請用毋須登入嘅公開 HTTPS 網址，唔好用本機或預覽網址。';
        return;
      }
      const message = `雲端搭檔｜由零開始整工具\n${url.href}`;
      const link = document.createElement('a');
      link.href = `https://wa.me/?text=${encodeURIComponent(message)}`;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.click();
      byId('shareMsg').textContent = '喺 WhatsApp 檢查草稿，再決定傳唔傳。';
    });
  }
  if (!app) return;

  const progressKey = 'cloud-trio-studio.1';
  const modeKey = 'cloud-trio-learning-mode.1';
  const validLesson = value => /^(0[1-9]|10)$/.test(value || '');
  let progress = { done: [], last: '' };
  let storageWorks = true;
  try {
    const saved = JSON.parse(localStorage.getItem(progressKey) || '{}');
    if (Array.isArray(saved.done)) progress.done = [...new Set(saved.done.filter(validLesson))];
    if (validLesson(saved.last)) progress.last = saved.last;
  } catch (_) { storageWorks = false; }
  const save = () => {
    try { localStorage.setItem(progressKey, JSON.stringify(progress)); storageWorks = true; return true; }
    catch (_) { storageWorks = false; return false; }
  };

  const paintMode = mode => {
    const teach = mode === 'teach';
    document.body.classList.toggle('teacher-focus', teach && app.hasAttribute('data-lesson'));
    document.body.classList.toggle('home-teacher', teach && app.hasAttribute('data-homepage'));
    document.querySelectorAll('[data-mode]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.mode === (teach ? 'teach' : 'self')));
    });
    try { localStorage.setItem(modeKey, teach ? 'teach' : 'self'); } catch (_) { /* Display mode still works for this visit. */ }
  };
  let chosenMode = 'self';
  try { chosenMode = localStorage.getItem(modeKey) === 'teach' ? 'teach' : 'self'; } catch (_) { /* Use the default mode. */ }
  paintMode(chosenMode);
  document.querySelectorAll('[data-mode]').forEach(button => button.addEventListener('click', () => paintMode(button.dataset.mode)));

  const lesson = app.dataset.lesson;
  if (validLesson(lesson)) {
    progress.last = lesson;
    save();
    const complete = document.querySelector('[data-mark-complete]');
    const note = byId('saveNote');
    const updateComplete = () => {
      if (!complete) return;
      const isDone = progress.done.includes(lesson);
      complete.setAttribute('aria-pressed', String(isDone));
      complete.textContent = isDone ? '已完成本課 ✓（按此撤銷）' : '標記本課已完成';
    };
    updateComplete();
    complete?.addEventListener('click', () => {
      progress.done = progress.done.includes(lesson)
        ? progress.done.filter(item => item !== lesson)
        : [...progress.done, lesson];
      const stored = save();
      updateComplete();
      if (note) note.textContent = stored
        ? '已更新呢個瀏覽器嘅學習進度。'
        : '今次已標記；瀏覽器未能記住，記低課號就得。';
    });
  }

  const resume = byId('resume');
  if (resume) {
    const next = Array.from({ length: 10 }, (_, index) => String(index + 1).padStart(2, '0'))
      .find(code => !progress.done.includes(code));
    if (progress.last) {
      const target = next || progress.last;
      resume.href = `lessons/${target}.html`;
      const label = resume.querySelector('[data-resume-label]') || resume.querySelector('span');
      if (label) label.textContent = `${next ? '繼續學習 · 第' : '重溫 · 第'}${target}課`;
    }
  }

  const cards = [...document.querySelectorAll('.lesson-card[data-num]')];
  cards.forEach(card => {
    if (progress.done.includes(card.dataset.num)) card.classList.add('is-done');
    else card.classList.remove('is-done');
    if (card.dataset.num === progress.last) card.setAttribute('aria-current', 'step');
  });
  const tally = byId('tally');
  if (tally && progress.done.length) tally.textContent = `呢個瀏覽器已完成 ${progress.done.length} / 10 課。進度只儲存在呢部裝置；完成一課後，可由上面按鈕接住做。`;

  const video = document.querySelector('video[data-course-video]');
  const videoError = document.querySelector('[data-video-error]');
  if (video && videoError) {
    const showVideoError = () => { videoError.hidden = false; };
    video.addEventListener('error', showVideoError);
    video.querySelectorAll('source').forEach(source => source.addEventListener('error', showVideoError));
    video.addEventListener('loadedmetadata', () => { videoError.hidden = true; });
    // With preload=metadata, the source can fail before deferred handlers attach.
    if (video.networkState === HTMLMediaElement.NETWORK_NO_SOURCE) showVideoError();
    document.querySelectorAll('[data-seek]').forEach(link => link.addEventListener('click', event => {
      event.preventDefault();
      const time = Number(link.dataset.seek);
      if (!Number.isFinite(time) || time < 0) return;
      video.currentTime = time;
      video.play().catch(() => {});
      video.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }));
  }

  const people = byId('people');
  people?.addEventListener('input', () => {
    const output = byId('soupResult');
    if (output) output.textContent = '改咗人數，撳「計算」睇新結果。';
  });
  byId('soupForm')?.addEventListener('submit', event => {
    event.preventDefault();
    const count = people?.valueAsNumber;
    const output = byId('soupResult');
    if (!output) return;
    if (!Number.isInteger(count) || count < 1 || count > 10000) {
      output.textContent = '請輸入 1 至 10000 嘅整數。';
      return;
    }
    output.textContent = `${count} 人 × 250 毫升 ＝ ${(count * 250).toLocaleString('en-US')} 毫升`;
  });

  let timer = null;
  const timerStart = byId('timerStart');
  timerStart?.addEventListener('click', () => {
    clearTimeout(timer);
    timerStart.disabled = true;
    const output = byId('timerOut');
    if (output) output.textContent = '計時中，等 5 秒。';
    timer = setTimeout(() => {
      if (output) output.textContent = '時間到！呢個係頁內提示。';
      timerStart.disabled = false;
      timerStart.focus();
    }, 5000);
  });
  byId('timerReset')?.addEventListener('click', () => {
    clearTimeout(timer);
    timer = null;
    if (timerStart) timerStart.disabled = false;
    const output = byId('timerOut');
    if (output) output.textContent = '未開始。';
  });

  const stepLinks = [...document.querySelectorAll('[data-step-link]')];
  const nowText = byId('nowtext');
  const markStep = section => {
    if (!section) return;
    stepLinks.forEach(link => {
      if (link.hash === `#${section.id}`) link.setAttribute('aria-current', 'step');
      else link.removeAttribute('aria-current');
    });
    if (nowText) {
      const label = document.createElement('span');
      label.textContent = section.dataset.stepTitle || '繼續跟住今課步驟。';
      nowText.replaceChildren(document.createElement('strong'), label);
      nowText.firstElementChild.textContent = '而家';
    }
  };
  stepLinks.forEach(link => link.addEventListener('click', () => markStep(byId(link.hash.slice(1)))));
  const stepSections = [...document.querySelectorAll('[data-current-step]')];
  if (window.IntersectionObserver && stepSections.length) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting)
        .sort((a, b) => Math.abs(a.boundingClientRect.top - 110) - Math.abs(b.boundingClientRect.top - 110));
      if (visible.length) markStep(visible[0].target);
    }, { rootMargin: '-100px 0px -68% 0px', threshold: 0 });
    stepSections.forEach(section => observer.observe(section));
    markStep(byId('prepare'));
  }
})();
