'use strict';

// File đề và chương chưa xuất bản là kết quả dò rỗng. File bắt buộc vẫn báo lỗi bình thường.
self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
self.addEventListener('fetch', event => {
  const r = event.request;
  if (!r.url.startsWith(self.registration.scope + 'du-lieu/') || !r.headers.has('X-Do-File')) return;
  event.respondWith(fetch(r).then(res => res.status === 404 ? new Response(null, { status: 204 }) : res));
});
