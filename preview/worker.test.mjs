import test from 'node:test';
import assert from 'node:assert/strict';
import worker from './worker.mjs';

function assetEnv(payload = new Uint8Array([0, 1, 2, 3, 4, 5])) {
  const requestedPaths = [];
  return {
    requestedPaths,
    ASSETS: {
      async fetch(request) {
        requestedPaths.push(new URL(request.url).pathname);
        return new Response(payload, {
          status: 200,
          headers: { 'content-type': 'video/mp4', 'content-length': String(payload.byteLength) },
        });
      },
    },
  };
}

test('only the fixed allowlist is sent to the fixed public origin, with limited forwarded headers', async () => {
  const originalFetch = globalThis.fetch;
  let seen;
  globalThis.fetch = async request => {
    seen = request;
    return new Response('partial upstream');
  };
  try {
    const request = new Request('https://preview.invalid/media/03.mp4?pace=1', {
      headers: { range: 'bytes=2-8', accept: 'video/mp4', cookie: 'must-not-forward' },
    });
    const response = await worker.fetch(request, assetEnv());
    assert.equal(response.status, 200);
    assert.equal(seen.url, 'https://cw91020251212.github.io/cloud-trio-lab/media/03.mp4?pace=1');
    assert.equal(seen.headers.get('range'), 'bytes=2-8');
    assert.equal(seen.headers.get('accept'), 'video/mp4');
    assert.equal(seen.headers.has('cookie'), false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('unlisted paths stay on static assets instead of reaching the public source', async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error('unlisted path reached the upstream'); };
  const env = assetEnv();
  try {
    const response = await worker.fetch(new Request('https://preview.invalid/media/11.mp4'), env);
    assert.equal(response.status, 200);
    assert.deepEqual(env.requestedPaths, ['/media/11.mp4']);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('root and directory paths resolve to explicit index.html assets', async () => {
  const env = assetEnv();
  await worker.fetch(new Request('https://preview.invalid/'), env);
  await worker.fetch(new Request('https://preview.invalid/lessons/'), env);
  assert.deepEqual(env.requestedPaths, ['/index.html', '/lessons/index.html']);
});

test('a local video byte range returns only requested bytes with correct 206 headers', async () => {
  const response = await worker.fetch(new Request('https://preview.invalid/media/01.mp4', {
    headers: { range: 'bytes=2-4' },
  }), assetEnv());
  assert.equal(response.status, 206);
  assert.equal(response.headers.get('accept-ranges'), 'bytes');
  assert.equal(response.headers.get('content-range'), 'bytes 2-4/6');
  assert.equal(response.headers.get('content-length'), '3');
  assert.deepEqual([...new Uint8Array(await response.arrayBuffer())], [2, 3, 4]);
});

test('unsatisfiable local video ranges return 416', async () => {
  const response = await worker.fetch(new Request('https://preview.invalid/media/01.mp4', {
    headers: { range: 'bytes=99-100' },
  }), assetEnv());
  assert.equal(response.status, 416);
  assert.equal(response.headers.get('content-range'), 'bytes */6');
});
