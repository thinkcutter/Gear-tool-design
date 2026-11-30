// 离线缓存：首次打开后全部文件存入手机，断网也能使用；联网时自动取最新版本（版本号由内容自动生成）
const CACHE = 'thread-tool-2a0f787cdd';
const FILES = ['./', './index.html', './form-tool.html', './thread-std.js', './terms.js', './manifest.webmanifest', './icons/thread-180.png', './icons/thread-192.png', './icons/thread-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(cc => cc.put(e.request, c)); return r; }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
});
