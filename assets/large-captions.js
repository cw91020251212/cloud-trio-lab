(() => {
  'use strict';
  const video = document.getElementById('lesson-video');
  const output = document.getElementById('large-caption-text');
  const data = document.getElementById('lesson-caption-cues');
  const readingControls = document.getElementById('caption-reading-controls');
  const reset = document.getElementById('caption-reset');
  if (!video || !output || !data || !reset) return;
  let cues;
  try {
    cues = JSON.parse(data.textContent);
    if (!Array.isArray(cues) || !cues.length || cues.some(cue =>
      !Number.isFinite(cue.start) || !Number.isFinite(cue.end) ||
      cue.start < 0 || cue.end <= cue.start || typeof cue.text !== 'string'
    )) return;
    cues.sort((a, b) => a.start - b.start);
  } catch (_) { return; }
  if (readingControls) readingControls.hidden = false;
  reset.disabled = false;

  // Waits are already part of the MP4: never pause, play, or change its rate
  // to manufacture a timer. Invalid/missing mappings keep the old player.
  let windows = [];
  try {
    const actionData = document.getElementById('lesson-action-windows');
    const parsed = actionData ? JSON.parse(actionData.textContent) : [];
    if (Array.isArray(parsed) && parsed.every(item =>
      Number.isFinite(item.start) && Number.isFinite(item.end) &&
      item.start >= 0 && item.end > item.start &&
      typeof item.label === 'string' && item.label.trim()
    )) {
      parsed.sort((a, b) => a.start - b.start);
      if (parsed.every((item, index) => !index || item.start >= parsed[index - 1].end)) {
        windows = parsed.flatMap(item => {
          const steps = item.steps;
          if (!Array.isArray(steps) || steps.length < 2 || !steps.every((s, i) => s &&
            Number.isFinite(s.start) && Number.isFinite(s.end) && s.end > s.start &&
            typeof s.label === 'string' && s.label.trim() &&
            s.start === (i ? steps[i - 1].end : item.start)) || steps[steps.length - 1].end !== item.end) return [item];
          return steps.map((s, i) => ({ ...s, after: item.after, part: i + 1, total: steps.length }));
        });
      }
    }
  } catch (_) { /* Caption and native controls still work offline. */ }
  const actionAt = time => windows.find(item => item.start <= time && time < item.end);
  let reviewOnly = false;
  const preferenceKey = 'cloud-trio-lesson-review-only';
  try { reviewOnly = localStorage.getItem(preferenceKey) === 'true'; } catch (_) { /* file:// or blocked storage */ }

  // Enhance native controls only after the embedded caption cues validate.
  const panel = document.createElement('div');
  panel.className = 'lesson-pace';
  panel.setAttribute('role', 'group');
  panel.setAttribute('aria-label', '粵語播放節奏');
  const speedLabel = document.createElement('label');
  speedLabel.htmlFor = 'lesson-pace-speed';
  speedLabel.textContent = '播放速度';
  const speed = document.createElement('select');
  speed.id = 'lesson-pace-speed';
  speed.setAttribute('aria-controls', video.id);
  [['1', '適中（1.0 倍）'], ['0.95', '慢少少（0.95 倍）']].forEach(([value, text]) => {
    const option = document.createElement('option');
    option.value = value;
    option.textContent = text;
    speed.appendChild(option);
  });
  const repeat = document.createElement('button');
  repeat.type = 'button';
  repeat.textContent = '重聽呢句';
  repeat.setAttribute('aria-controls', video.id);
  repeat.setAttribute('aria-describedby', 'lesson-pace-help');
  const help = document.createElement('p');
  help.id = 'lesson-pace-help';
  help.textContent = '用「適中」播放，重點之後會停一停再講。想再聽就撳「重聽呢句」；原本暫停嘅話，會保持暫停。';
  panel.append(speedLabel, speed, repeat, help);
  const paceDetails = document.createElement('details');
  paceDetails.className = 'lesson-pace-details';
  const paceSummary = document.createElement('summary');
  paceSummary.textContent = '更多播放選項';
  paceDetails.append(paceSummary, panel);
  if (reviewOnly) paceDetails.open = true;
  const extras = document.getElementById('watch-extras');
  if (extras) {
    extras.append(paceDetails);
    if (reviewOnly) extras.open = true;
  } else video.insertAdjacentElement('afterend', paceDetails);

  let task, countdown, progress, done, hold, overlay, overlayText, overlaySeconds;
  let heldForCompletion = false;
  if (windows.length) {
    const modes = document.createElement('fieldset');
    modes.className = 'lesson-wait-modes';
    const legend = document.createElement('legend');
    legend.textContent = '點樣睇';
    modes.appendChild(legend);
    [['practice', '跟住做'], ['review', '只想重溫']].forEach(([value, text]) => {
      const label = document.createElement('label');
      const input = document.createElement('input');
      input.type = 'radio';
      input.name = 'lesson-wait-mode';
      input.id = `lesson-wait-${value}`;
      input.value = value;
      input.checked = (value === 'review') === reviewOnly;
      input.setAttribute('aria-describedby', help.id);
      input.addEventListener('change', () => {
        reviewOnly = input.value === 'review';
        heldForCompletion = false;
        try { localStorage.setItem(preferenceKey, String(reviewOnly)); } catch (_) { /* Optional preference only. */ }
        sync();
      });
      label.append(input, document.createTextNode(text));
      modes.appendChild(label);
    });
    panel.insertBefore(modes, speedLabel);
    help.textContent = '「跟住做」會留時間畀你操作；播緊嘅話，倒數完會自動繼續講。唔夠時間就撳「等我做完」，影片同倒數會暫停，做完再撳「做完，繼續」。如果係你自己用播放掣暫停，跳過後仍會保持暫停。「只想重溫」會跳過等待，唔會加速。';
    const actionPanel = document.createElement('div');
    actionPanel.className = 'lesson-action';
    task = document.createElement('p');
    task.id = 'lesson-action-task';
    task.className = 'lesson-action-task';
    task.setAttribute('aria-live', 'polite');
    task.setAttribute('aria-atomic', 'true');
    countdown = document.createElement('span');
    countdown.id = 'lesson-action-countdown';
    countdown.className = 'lesson-action-countdown';
    // Seconds are readable on demand, not announced on every tick.
    progress = document.createElement('progress');
    progress.id = 'lesson-action-progress';
    progress.setAttribute('aria-hidden', 'true');
    hold = document.createElement('button');
    hold.id = 'lesson-action-hold';
    hold.type = 'button';
    hold.textContent = '等我做完';
    hold.setAttribute('aria-controls', video.id);
    hold.addEventListener('click', () => {
      if (!actionAt(video.currentTime || 0) || video.paused) return;
      heldForCompletion = true;
      video.pause();
      sync();
    });
    done = document.createElement('button');
    done.id = 'lesson-action-done';
    done.type = 'button';
    done.textContent = '做完，繼續';
    done.setAttribute('aria-controls', video.id);
    done.addEventListener('click', () => {
      const active = actionAt(video.currentTime || 0);
      if (active && video.readyState >= 1) {
        const resume = heldForCompletion && video.paused;
        heldForCompletion = false;
        video.currentTime = Math.min(active.end, Number.isFinite(video.duration) ? video.duration : active.end);
        sync();
        // This is an explicit user request, not an automatic timer resume.
        if (resume && video.currentTime < video.duration) {
          const playing = video.play();
          if (playing && typeof playing.catch === 'function') playing.catch(() => sync());
        }
      }
    });
    actionPanel.append(task, countdown, progress, hold, done);
    panel.insertBefore(actionPanel, help);

    // Only the video is wrapped, so the caption's position cannot drift into
    // the pace panel. Top inset avoids native controls and burnt-in subtitles.
    const region = document.createElement('div');
    region.className = 'lesson-video-region';
    video.before(region);
    region.appendChild(video);
    overlay = document.createElement('div');
    overlay.id = 'lesson-action-overlay';
    overlay.className = 'lesson-action-overlay';
    overlay.hidden = true;
    overlay.setAttribute('aria-hidden', 'true');
    overlayText = document.createElement('span');
    overlaySeconds = document.createElement('span');
    overlay.append(overlayText, overlaySeconds);
    region.appendChild(overlay);
  }

  // Mirror native speed changes, including rates not offered by this panel.
  let nativeSpeed = null;
  const syncSpeed = () => {
    const rate = video.playbackRate;
    if (nativeSpeed) { nativeSpeed.remove(); nativeSpeed = null; }
    if (rate !== 1 && rate !== 0.95) {
      nativeSpeed = document.createElement('option');
      nativeSpeed.value = String(rate);
      nativeSpeed.textContent = `自訂（${rate} 倍）`;
      speed.appendChild(nativeSpeed);
    }
    speed.value = String(rate);
  };
  speed.addEventListener('change', () => {
    const rate = Number(speed.value);
    if (Number.isFinite(rate) && rate > 0) video.playbackRate = rate;
  });
  video.addEventListener('ratechange', syncSpeed);
  video.addEventListener('loadedmetadata', syncSpeed);
  syncSpeed();

  // Binary search the latest start, then stop scanning once no older cue can overlap.
  const maxEnds = [];
  cues.forEach((cue, index) => { maxEnds[index] = Math.max(cue.end, index ? maxEnds[index - 1] : 0); });
  const cueIndexAt = time => {
    let low = 0, high = cues.length;
    while (low < high) {
      const middle = (low + high) >>> 1;
      if (cues[middle].start <= time) low = middle + 1;
      else high = middle;
    }
    return low - 1;
  };
  const textAt = time => {
    const active = [];
    for (let index = cueIndexAt(time); index >= 0 && maxEnds[index] > time; index--) {
      if (cues[index].end > time) active.push(cues[index].text);
    }
    if (active.length) return active.reverse().join('\n');
    // Leave the previous line readable through short breathing gaps. A new
    // active cue always wins, and long gaps still use the existing fallback.
    const previous = cues[cueIndexAt(time)];
    if (previous && time - previous.end <= 1.7) return previous.text;
    if (time === 0) return '撳播放掣，就會見到大字字幕。';
    if (time >= cues[cues.length - 1].end) return '字幕已完。想重溫，可以拉返時間條，或者撳「由頭睇」。';
    return '（呢一刻冇字幕）';
  };
  let skipping = false;
  const sync = () => {
    let active = actionAt(video.currentTime || 0);
    // Exact end, no extra offset: the next spoken word remains intact. Defer
    // during native seeks; seeked handles both forward and backward landings.
    if (active && reviewOnly && video.readyState >= 1 && !video.seeking &&
        video.playbackRate > 0 && !skipping) {
      skipping = true;
      let end = active.end;
      // Consecutive silent windows can share a boundary.
      let next;
      while ((next = actionAt(end))) end = next.end;
      const target = Math.min(end, Number.isFinite(video.duration) ? video.duration : end);
      if (target > video.currentTime) video.currentTime = target;
      skipping = false;
      active = actionAt(video.currentTime || 0);
    }
    const text = active && typeof active.caption === 'string' && active.caption ? active.caption : textAt(video.currentTime || 0);
    if (output.textContent !== text) output.textContent = text;
    repeat.disabled = cueIndexAt(video.currentTime || 0) < 0 || video.readyState < 1;
    if (task) {
      const waiting = !!active && !video.ended;
      const label = waiting ? `而家跟住做：${active.label}` : (reviewOnly ? '只想重溫：會跳過實作等待。' : '跟住做：到實作時間會顯示今步要做嘅事。');
      if (task.textContent !== label) task.textContent = label;
      const seconds = waiting ? Math.max(0, Math.ceil(active.end - video.currentTime)) : 0;
      countdown.textContent = waiting ? `${active.total ? `第 ${active.part}/${active.total} 步 · ` : ''}${heldForCompletion ? '等你做完 · ' : video.paused ? '已暫停 · ' : ''}仲有 ${seconds} 秒` : '';
      progress.hidden = !waiting;
      if (waiting) {
        progress.max = active.end - active.start;
        progress.value = Math.max(0, video.currentTime - active.start);
      }
      const unavailable = !waiting || video.readyState < 1;
      if (unavailable && document.activeElement === done) repeat.focus({ preventScroll: true });
      if ((unavailable || video.paused) && document.activeElement === hold) {
        (unavailable ? repeat : done).focus({ preventScroll: true });
      }
      done.disabled = unavailable;
      hold.disabled = unavailable || video.paused;
      hold.textContent = heldForCompletion ? '等緊你做完' : '等我做完';
      overlay.hidden = !waiting;
      if (waiting) {
        if (overlayText.textContent !== active.label) overlayText.textContent = active.label;
        overlaySeconds.textContent = `${video.paused ? '暫停 · ' : ''}${seconds} 秒`;
      }
    }
  };
  repeat.addEventListener('click', () => {
    // Resolve from the playhead, not cached caption text: repeated clicks stay
    // on this cue, while a new cue or a manual seek updates the target.
    const active = actionAt(video.currentTime || 0);
    const index = active && Number.isInteger(active.after) && active.after >= 1 && active.after <= cues.length && cues[active.after - 1].start < active.start
      ? active.after - 1 : cueIndexAt(active ? Math.max(0, active.start - 0.0001) : (video.currentTime || 0));
    if (index < 0 || video.readyState < 1) return;
    heldForCompletion = false;
    video.currentTime = Math.min(cues[index].end, cues[index].start + 0.0001);
    sync(); // Seeking never calls play() or changes the user's playback rate.
  });
  let frame = null;
  const stop = () => {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
  };
  const tick = () => {
    frame = null;
    sync();
    if (!video.paused && !video.ended) frame = requestAnimationFrame(tick);
  };
  const start = () => { stop(); tick(); };
  ['timeupdate', 'seeking', 'seeked', 'loadedmetadata', 'emptied', 'ratechange'].forEach(event => video.addEventListener(event, sync));
  video.addEventListener('seeking', () => { heldForCompletion = false; sync(); });
  video.addEventListener('play', () => { heldForCompletion = false; });
  video.addEventListener('play', start);
  ['pause', 'ended'].forEach(event => video.addEventListener(event, () => { stop(); sync(); }));
  reset.addEventListener('click', () => {
    heldForCompletion = false;
    video.pause();
    stop();
    video.currentTime = 0;
    sync();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stop();
    else { sync(); if (!video.paused && !video.ended) start(); }
  });
  window.addEventListener('pagehide', stop);
  sync();
})();
