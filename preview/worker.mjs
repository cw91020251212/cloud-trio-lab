const LARGE_PUBLIC_FILES = new Set([
  '/media/03.mp4',
  '/media/05.mp4',
  '/media/07.mp4',
  '/media/08.mp4',
  '/media/09.mp4',
  '/media/10.mp4',
  '/downloads/cloud-trio-course.zip',
]);
const LOCAL_RANGE_FILES = new Set([
  '/media/01.mp4',
  '/media/02.mp4',
  '/media/04.mp4',
  '/media/06.mp4',
]);
const SOURCE_ROOT = 'https://cw91020251212.github.io/cloud-trio-lab';
const FORWARDED_HEADERS = ['range', 'if-range', 'accept'];

function byteRange(value, size) {
  const match = /^bytes=(\d*)-(\d*)$/.exec(value || '');
  if (!match || (!match[1] && !match[2]) || size <= 0) return null;
  let start;
  let end;
  if (!match[1]) {
    const suffix = Number(match[2]);
    if (!Number.isSafeInteger(suffix) || suffix <= 0) return null;
    start = Math.max(0, size - suffix);
    end = size - 1;
  } else {
    start = Number(match[1]);
    end = match[2] ? Number(match[2]) : size - 1;
    if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start >= size || end < start) return null;
    end = Math.min(end, size - 1);
  }
  return [start, end];
}

async function serveLocalVideoRange(request, assets) {
  const response = await assets.fetch(request);
  if (response.status !== 200) return response;
  const ifRange = request.headers.get('if-range');
  if (ifRange) {
    const matches = ifRange === response.headers.get('etag') || ifRange === response.headers.get('last-modified');
    if (!matches || ifRange.startsWith('W/')) return response;
  }
  let content = null;
  let size = Number(response.headers.get('content-length'));
  if (request.method === 'GET') {
    content = new Uint8Array(await response.arrayBuffer());
    size = content.byteLength;
  }
  if (!Number.isSafeInteger(size) || size < 0) return response;
  const range = byteRange(request.headers.get('range'), size);
  const headers = new Headers(response.headers);
  headers.set('accept-ranges', 'bytes');
  if (!range) {
    headers.set('content-range', `bytes */${size}`);
    headers.set('content-length', '0');
    return new Response(null, { status: 416, headers });
  }
  const [start, end] = range;
  headers.set('content-range', `bytes ${start}-${end}/${size}`);
  headers.set('content-length', String(end - start + 1));
  return new Response(request.method === 'HEAD' ? null : content.slice(start, end + 1), { status: 206, headers });
}

export default {
  async fetch(request, env) {
    const incoming = new URL(request.url);
    if (LARGE_PUBLIC_FILES.has(incoming.pathname) && (request.method === 'GET' || request.method === 'HEAD')) {
      const headers = new Headers();
      for (const name of FORWARDED_HEADERS) {
        const value = request.headers.get(name);
        if (value) headers.set(name, value);
      }
      const target = `${SOURCE_ROOT}${incoming.pathname}${incoming.search}`;
      const upstream = await fetch(new Request(target, { method: request.method, headers, redirect: 'manual' }));
      if (upstream.status >= 300 && upstream.status < 400 && upstream.status !== 304) {
        return new Response('Public source temporarily unavailable.', {
          status: 502,
          headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
        });
      }
      return new Response(upstream.body, { status: upstream.status, statusText: upstream.statusText, headers: upstream.headers });
    }
    if (LOCAL_RANGE_FILES.has(incoming.pathname) && request.headers.has('range') && (request.method === 'GET' || request.method === 'HEAD')) {
      return serveLocalVideoRange(request, env.ASSETS);
    }
    let assetRequest = request;
    if ((request.method === 'GET' || request.method === 'HEAD') && (incoming.pathname === '/' || incoming.pathname.endsWith('/'))) {
      const indexUrl = new URL(`${incoming.pathname}index.html${incoming.search}`, incoming.origin);
      assetRequest = new Request(indexUrl, request);
    }
    return env.ASSETS.fetch(assetRequest);
  },
};
