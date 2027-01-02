// 离线缓存：首次打开后全部文件存入手机，断网也能使用；联网时自动取最新版本
// 本站文件取时一律向服务器核对（cache: 'no-cache'，没变时服务器只回 304，很快）：GitHub Pages 给文件设了 10 分钟浏览器缓存，
//   不核对的话，更新后 10 分钟内刷新仍会看到旧页面。
const CACHE = 'finger-cutter-v294-enc';
const FILES = ['./', './index.html', './helix.html', './face-gear.html', './skiving.html', './gear-contact.html', './gear-params.html', './internal-external.html', './power-skiving.html', './power-skiving-inspection.html', './formulas.html', './worm.html', './terms.html', './thread.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
// 预存时必须绕过浏览器的 10 分钟缓存（cache: 'reload'）：否则刚看过旧页面的用户，新版缓存里存进去的还是旧页面，断网时打开的就是旧版
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('finger-cutter-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  if (/\/sw\.js$/.test(new URL(e.request.url).pathname)) return;   // 页面核对版本用，不能从缓存回答
  e.respondWith((async () => {
    try {
      const r = await fetch(e.request, { cache: 'no-cache' });
      // 404 / 500 等错误响应不能覆盖手机里已有的正常页面。
      if (r.ok) { try { const c = await caches.open(CACHE); await c.put(e.request, r.clone()); } catch (err) {} }
      return r;
    } catch (err) {
      const c = await caches.open(CACHE);
      // 本站是多页面程序，缺失页面或资源不能用另一个计算器的 HTML 代替。
      return await c.match(e.request, { ignoreSearch: true }) || Response.error();
    }
  })());
});
