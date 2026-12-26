'use strict';
// Kho tách theo thư mục trên GitHub Pages. Không lưu link video, lớp học hay tham số riêng.
const goc = self.registration.scope;
const ten = 'allin10:' + goc;
self.addEventListener('install', e => e.waitUntil(self.skipWaiting()));
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (!['GET','HEAD'].includes(r.method) || !r.url.startsWith(goc)) return;
  const url = new URL(r.url);
  url.search = '';
  const tep = url.href.slice(goc.length) || 'index.html';
  if (!/^(?:index\.html|nap-de\.html|manifest\.webmanifest|(?:engine|du-lieu|mau)\/.+\.(?:js|css|woff2|png|svg|jpg|webp|txt))$/.test(tep)) return;
  const key = goc + tep, doFile = r.headers.has('X-Do-File');
  e.respondWith((async () => {
    const kho = await caches.open(ten).catch(()=>null);
    let res;
    try { res = await fetch(r,{cache:'no-cache'}); }
    catch { /* đã lưu thì có thể tiếp tục */ }
    if (!res || res.status >= 500) {
      const cu = await kho?.match(key);
      if (cu) return r.method==='HEAD' ? new Response(null,{headers:cu.headers}) : cu;
      return res || new Response(null,{status:doFile ? 204 : 503});
    }
    if (res.status === 404) {
      await kho?.delete(key);
      if (doFile) return new Response(null,{status:204});
    }
    if (kho && r.method==='GET' && res.status === 200 && !res.redirected &&
        (tep.endsWith('.html') || !res.headers.get('content-type')?.includes('text/html'))) {
      try { await kho.put(key,res.clone()); } catch { /* vẫn dùng bản mạng khi máy đầy */ }
    }
    return res;
  })());
});
// bản thử số 2
