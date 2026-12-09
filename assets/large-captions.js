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

  // Binary search the latest start, then stop scanning once no older cue can overlap.
  const maxEnds = [];
  cues.forEach((cue, index) => { maxEnds[index] = Math.max(cue.end, index ? maxEnds[index - 1] : 0); });
  const textAt = time => {
    let low = 0, high = cues.length;
    while (low < high) {
      const middle = (low + high) >>> 1;
      if (cues[middle].start <= time) low = middle + 1;
      else high = middle;
    }
    const active = [];
    for (let index = low - 1; index >= 0 && maxEnds[index] > time; index--) {
      if (cues[index].end > time) active.push(cues[index].text);
    }
    if (active.length) return active.reverse().join('\n');
    if (time === 0) return '撳播放掣，就會見到大字字幕。';
    if (time >= cues[cues.length - 1].end) return '字幕已完。想重溫，可以拉返時間條，或者撳「由頭睇」。';
    return '（呢一刻冇字幕）';
  };
  const sync = () => {
    const text = textAt(video.currentTime || 0);
    if (output.textContent !== text) output.textContent = text;
  };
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
