/* 호정의 비서 보드 — 서비스 워커
 *
 * 규칙
 *  - 화면(index.html)과 data.json 은 **네트워크 우선**. 온라인일 때는 늘 GitHub Pages 의
 *    가장 최근 파일을 쓰고, 받은 김에 캐시에 덮어 둔다. 그래서 아침에 data.json 만 올려도
 *    홈 화면 앱을 열면 바로 새 내용이 뜬다.
 *  - 아이콘·매니페스트는 캐시 우선(거의 안 바뀐다).
 *  - 네트워크가 끊기면 마지막으로 받아 둔 화면과 데이터를 보여 준다.
 */
const VERSION = 'v1-2026-12-01b';
const CACHE = 'hajeong-board-' + VERSION;
const SCOPE = new URL('./', self.location).href;
const DATA_URL = SCOPE + 'data.json';
const CORE = [
  SCOPE,
  SCOPE + 'index.html',
  DATA_URL,
  SCOPE + 'manifest.json',
  SCOPE + 'icons/icon-192.png',
  SCOPE + 'icons/icon-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => Promise.allSettled(CORE.map((u) => cache.add(new Request(u, { cache: 'reload' })))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (!url.href.startsWith(SCOPE)) return;

  const isDoc = req.mode === 'navigate' || (req.headers.get('accept') || '').includes('text/html');
  const isData = url.pathname === new URL(DATA_URL).pathname;

  if (isDoc || isData) {
    event.respondWith(networkFirst(req, isData ? DATA_URL : req));
  } else {
    event.respondWith(cacheFirst(req));
  }
});

async function networkFirst(req, key) {
  const cache = await caches.open(CACHE);
  try {
    const res = await fetch(req, { cache: 'no-store' });
    if (res && res.ok) {
      cache.put(key, res.clone()).catch(() => {});
    }
    return res;
  } catch (err) {
    const hit = await cache.match(key, { ignoreSearch: true });
    if (hit) return hit;
    throw err;
  }
}

async function cacheFirst(req) {
  const cache = await caches.open(CACHE);
  const hit = await cache.match(req, { ignoreSearch: true });
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res && res.ok) cache.put(req, res.clone()).catch(() => {});
    return res;
  } catch (err) {
    throw err;
  }
}
