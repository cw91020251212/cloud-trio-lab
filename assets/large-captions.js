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
  video.insertAdjacentElement('afterend', panel);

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
  const sync = () => {
    const text = textAt(video.currentTime || 0);
    if (output.textContent !== text) output.textContent = text;
    repeat.disabled = cueIndexAt(video.currentTime || 0) < 0 || video.readyState < 1;
  };
  repeat.addEventListener('click', () => {
    // Resolve from the playhead, not cached caption text: repeated clicks stay
    // on this cue, while a new cue or a manual seek updates the target.
    const index = cueIndexAt(video.currentTime || 0);
    if (index < 0 || video.readyState < 1) return;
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
  video.addEventListener('play', start);
  ['pause', 'ended'].forEach(event => video.addEventListener(event, () => { stop(); sync(); }));
  reset.addEventListener('click', () => {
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
