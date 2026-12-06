// 离线缓存：首次打开后全部文件存入手机，断网也能使用；联网时自动取最新版本
// 本站文件取时一律向服务器核对（cache: 'no-cache'，没变时服务器只回 304，很快）：GitHub Pages 给文件设了 10 分钟浏览器缓存，
//   不核对的话，更新后 10 分钟内刷新仍会看到旧页面。
const CACHE = 'finger-cutter-v134-enc';
const FILES = ['./', './index.html', './face-gear.html', './skiving.html', './terms.html', './thread.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    (new URL(e.request.url).origin === location.origin ? fetch(e.request.url, { cache: 'no-cache', credentials: 'same-origin' }) : fetch(e.request)).then(r => { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('./index.html')))
  );
});
