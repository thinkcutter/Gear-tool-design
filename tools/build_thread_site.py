#!/usr/bin/env python3
"""由本仓库的螺纹页生成独立的螺纹网站（thinkcutter/thread-tool）。

用法：python3 tools/build_thread_site.py <thread-tool 仓库目录> [--check]
  不带 --check：把生成结果写入目标目录（只覆盖下面列出的文件）。
  带 --check：只比较，目标目录与生成结果不一致时退出码为 1（用于确认两边已同步）。

来源文件（改这些文件后要重新生成并推送 thread-tool）：
  thread.html     → index.html（去掉“返回铣刀计算”，成形刀标签改用 form-tool.html，注册离线缓存）
  index.html      → form-tool.html（指型铣刀计算器，只在成形刀标签里以嵌入模式使用；顶部链接改为指向齿轮刀具网站）
  thread-std.js、terms.js 原样复制；icons/thread-*.png 复制
"""
import hashlib, os, re, shutil, sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEAR_SITE = 'https://thinkcutter.github.io/Gear-tool-design/'


def rep(s, a, b, n=1):
    if s.count(a) != n:
        raise SystemExit('生成失败：在来源文件中找到 %d 处（应为 %d 处）：%s' % (s.count(a), n, a[:80]))
    return s.replace(a, b)


def build():
    out = {}
    rd = lambda p: open(os.path.join(SRC, p), encoding='utf-8').read()
    # 1) 螺纹页 → index.html
    t = rd('thread.html')
    t = rep(t, '  <a class="back" href="index.html">← 返回铣刀计算</a>\n', '')
    t = rep(t, '<a id="fopen" class="lnk2" href="index.html" target="_blank">', '<a id="fopen" class="lnk2" href="form-tool.html" target="_blank">')
    t = rep(t, '`index.html?embed=thread&', '`form-tool.html?embed=thread&')
    t = rep(t, '<link rel="manifest" href="icons/thread.webmanifest">', '<link rel="manifest" href="manifest.webmanifest">')
    if re.search(r'["\'`](index|face-gear|skiving|terms|worm|formulas|gear-[a-z-]+|internal-external|power-skiving[a-z-]*)\.html', t):
        raise SystemExit('生成失败：螺纹页里还有指向齿轮网站其他页面的相对链接，请先在本脚本里处理')
    t = rep(t, '</body>', "<script>if ('serviceWorker' in navigator) { window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); }); }</script>\n</body>")
    out['index.html'] = t
    # 2) 指型铣刀计算器 → form-tool.html（成形刀标签的嵌入页）
    f = rd('index.html')
    f = rep(f, '<link rel="manifest" href="manifest.webmanifest">', '<link rel="manifest" href="manifest.webmanifest">')
    f = rep(f, '<link rel="apple-touch-icon" href="apple-touch-icon.png">', '<link rel="apple-touch-icon" href="icons/thread-180.png">')
    f = rep(f, '<link rel="icon" href="icon-192.png">', '<link rel="icon" type="image/png" href="icons/thread-192.png">')
    for page in ['face-gear.html', 'skiving.html', 'terms.html']:
        f = f.replace('href="%s"' % page, 'href="%s%s" target="_blank"' % (GEAR_SITE, page))
    f = rep(f, 'href="thread.html"', 'href="index.html"')
    if re.search(r'href="(?!https?:|#|index\.html|icons/|manifest)[^"]+\.html', f):
        raise SystemExit('生成失败：form-tool.html 里还有未处理的相对页面链接')
    out['form-tool.html'] = f
    # 3) 原样复制的脚本
    for p in ['thread-std.js', 'terms.js']:
        out[p] = rd(p)
    # 4) 主屏图标与清单
    out['manifest.webmanifest'] = '''{
 "name": "螺纹参数图解",
 "short_name": "螺纹参数",
 "start_url": "./",
 "scope": "./",
 "display": "standalone",
 "background_color": "#0F1012",
 "theme_color": "#0F1012",
 "icons": [
  {"src": "icons/thread-192.png", "sizes": "192x192", "type": "image/png"},
  {"src": "icons/thread-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
 ]
}
'''
    bins = {'icons/thread-180.png': None, 'icons/thread-192.png': None, 'icons/thread-512.png': None}
    for p in bins:
        bins[p] = open(os.path.join(SRC, p), 'rb').read()
    # 5) 离线缓存：版本号取全部文件内容的哈希，内容一变缓存就更新
    files = ['./', './index.html', './form-tool.html', './thread-std.js', './terms.js', './manifest.webmanifest'] + ['./' + p for p in bins]
    h = hashlib.sha256()
    for k in sorted(out):
        h.update(out[k].encode('utf-8'))
    for k in sorted(bins):
        h.update(bins[k])
    ver = h.hexdigest()[:10]
    out['sw.js'] = '''// 离线缓存：首次打开后全部文件存入手机，断网也能使用；联网时自动取最新版本（版本号由内容自动生成）
const CACHE = 'thread-tool-%s';
const FILES = %s;
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(cc => cc.put(e.request, c)); return r; }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
});
''' % (ver, '[' + ', '.join("'%s'" % x for x in files) + ']')
    out['README.md'] = '''# 螺纹参数图解

内外螺纹参数与极限尺寸、螺纹成形刀、螺纹铣刀、丝锥、原理图解。网页版：https://thinkcutter.github.io/Gear-tool-design/thread-tool/

本仓库由 [Gear-tool-design](https://github.com/thinkcutter/Gear-tool-design) 的 `tools/build_thread_site.py` 自动生成，与齿轮刀具网站里的螺纹页（thread.html）内容相同、同步更新。请不要直接修改本仓库的文件。
'''
    out['.nojekyll'] = ''
    return out, bins, ver


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    dst, check = sys.argv[1], '--check' in sys.argv
    out, bins, ver = build()
    diff = []
    for k, v in out.items():
        p = os.path.join(dst, k)
        cur = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if cur != v:
            diff.append(k)
            if not check:
                os.makedirs(os.path.dirname(p) or dst, exist_ok=True)
                open(p, 'w', encoding='utf-8').write(v)
    for k, v in bins.items():
        p = os.path.join(dst, k)
        cur = open(p, 'rb').read() if os.path.exists(p) else None
        if cur != v:
            diff.append(k)
            if not check:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'wb').write(v)
    if check:
        print('螺纹独立网站' + ('已同步' if not diff else '未同步，不同的文件：' + '、'.join(diff)))
        sys.exit(1 if diff else 0)
    print('已生成到 %s，更新 %d 个文件%s，缓存版本 %s' % (dst, len(diff), '（' + '、'.join(diff) + '）' if diff else '', ver))


if __name__ == '__main__':
    main()
