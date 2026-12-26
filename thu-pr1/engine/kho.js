/* =========================================================================
   KHO.JS: tìm và tải dữ liệu trong thư mục du-lieu.
   GitHub Pages không cho xem danh sách file, nên trang tự dò theo tên:
   de-01.txt, de-02.txt... Có file là hiện, không cần khai báo ở đâu cả.
   ========================================================================= */
(function (root) {
  'use strict';
  const D = root.DocDe, H = root.HienThi;
  const NHOM = 5; // mỗi lượt dò 5 số; dừng khi cả lượt không có file nào
  const goc = (ma) => 'du-lieu/' + ma + '/';
  const tenDe = (so) => 'de-' + String(so).padStart(2, '0') + '.txt';

  // Trả về chữ trong file, null nếu không có file. Lỗi mạng thì ném lỗi.
  // Khi không có Service Worker vẫn dò được trên máy chủ tĩnh như trước.
  const sanSang = (async () => {
    if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;
    const sw = navigator.serviceWorker;
    await sw.register('./sw.js', { updateViaCache: 'none' });
    if (!sw.controller) await new Promise(ok => {
      sw.addEventListener('controllerchange', ok, { once: true });
      setTimeout(ok, 3000);
    });
  })().catch(() => {});
  async function layChu(url, doFile = false) {
    const r = await fetch(url, { cache: 'no-cache', headers: doFile ? { 'X-Do-File': '1' } : {} });
    if (r.status === 204) return null;
    if (r.status >= 400 && r.status < 500) return null;
    if (!r.ok) throw new Error('Máy chủ trả lỗi ' + r.status + ' khi tải ' + url);
    const chu = D.giaiMa(await r.arrayBuffer());
    return /^\s*<(!doctype|html)/i.test(chu) ? null : chu;
  }

  async function layWeb() {
    await sanSang;
    const chu = await layChu('du-lieu/trang-web.txt');
    if (chu === null) throw new Error('Không thấy file du-lieu/trang-web.txt.');
    return D.docTrangWeb(chu);
  }
  async function layMon(ma) {
    try {
      const chu = await layChu(goc(ma) + 'mon.txt');
      if (chu === null) return { ma, loi: [{ chu: 'Không thấy file ' + goc(ma) + 'mon.txt.' }] };
      const x = { ma, ...D.docMon(chu) };
      x.nen = root.HocNen ? await layNen(ma, x.mon.fileNen).catch(() => null) : null;
      return x;
    } catch (e) { return { ma, loi: [{ chu: e.message }] }; }
  }
  // Lộ trình học từ gốc: các file ghi ở dòng "File phần nền" trong mon.txt. Trả về lộ trình, hoặc null nếu chưa có bài nào.
  async function layNen(ma, ten) {
    if (!ten.length) return null;
    const chu = (await Promise.all(ten.map((t) => layChu(goc(ma) + t)))).filter((x) => x !== null);
    const lt = chu.length ? root.HocNen.doc(chu).lt : null;
    return lt && lt.bai.length ? lt : null;
  }
  // Phần kiến thức: cam-nang.txt, hoặc nhiều file rời (mỗi chương một file) ghi ở dòng "File kiến thức" trong mon.txt.
  // File nào chưa có thì bỏ qua, nên có thêm một chương là chỉ việc tải thêm một file.
  // meo-lam-de.txt (có thể không có) là cẩm nang ngắn nằm trong phần làm đề. Tải một lần rồi nhớ trong lúc trang còn mở.
  const nhoCn = new Map();
  function layCamNang(ma, ten) {
    const ds = [].concat(ten || 'cam-nang.txt'), url = goc(ma) + ds.join(',');
    if (!nhoCn.has(url)) {
      const lay = (t) => layChu(goc(ma) + t, true).catch(async (e) => { if (e.sai || !(await layChu(goc(ma) + 'mon.txt'))) throw e; return null; });
      nhoCn.set(url, Promise.all(ds.map(lay)).then((chu) => {
        const co = chu.map((x, i) => x !== null && { ten: ds[i], ...D.docCamNang(x) }).filter(Boolean);
        if (!co.length) return null;
        const cn = { muc: co.flatMap((x) => x.muc), loi: co.flatMap((x) => x.loi.map((l) => ({ ...l, chu: (co.length > 1 ? x.ten + ': ' : '') + l.chu }))), canhBao: co.flatMap((x) => x.canhBao) };
        cn.loTrinh = D.chiaLoTrinh(cn.muc);
        return cn;
      }));
      nhoCn.get(url).catch(() => nhoCn.delete(url));
    }
    return nhoCn.get(url);
  }

  // Tải mọi đề của một môn. khiCo(map) được gọi sau mỗi lượt để trang hiện dần.
  async function layCacDe(ma, khiCo) {
    const ds = new Map();
    for (let tu = 1; ; tu += NHOM) {
      const so = Array.from({ length: NHOM }, (_, k) => tu + k);
      let hongMang = null;
      const kq = await Promise.all(so.map(async (n) => {
        try {
          const chu = await layChu(goc(ma) + 'de/' + tenDe(n), true);
          return chu === null ? null : { so: n, ...D.docDe(chu) };
        } catch (e) {
          if (e.sai === 'ma-hoa') return { so: n, de: null, loi: [{ chu: e.message }], canhBao: [] };
          hongMang = e;
          return null;
        }
      }));
      const co = kq.filter(Boolean);
      // Có nơi chặn hẳn file không tồn tại thay vì báo 404. Tải lại được mon.txt thì mạng vẫn tốt, môn chỉ là chưa có đề.
      if (hongMang && !co.length && !ds.size && !(await layChu(goc(ma) + 'mon.txt'))) throw hongMang;
      co.forEach((x) => ds.set(x.so, x));
      if (co.length && khiCo) khiCo(ds);
      if (!co.length) break;
    }
    return ds;
  }

  // Đếm số đề đang có, cho trang nạp nội dung gợi ý số tiếp theo
  async function demDe(ma) {
    let n = 0;
    for (let tu = 1; ; tu += NHOM) {
      const kq = await Promise.all(Array.from({ length: NHOM }, (_, k) => fetch(goc(ma) + 'de/' + tenDe(tu + k), { method: 'HEAD', headers: { 'X-Do-File': '1' }, cache: 'no-cache' }).then((r) => r.ok && r.status !== 204 && !/html/.test(r.headers.get('content-type') || ''), () => false)));
      const co = kq.filter(Boolean).length;
      if (!co) return n;
      n += co;
    }
  }

  // Lịch thi: du-lieu/lich-thi.txt, có thể không có
  let nhoLich = null;
  function layLich() {
    nhoLich = nhoLich || layChu('du-lieu/lich-thi.txt').then((chu) => (chu === null ? null : root.LichThi.doc(chu)));
    nhoLich.catch(() => { nhoLich = null; });
    return nhoLich;
  }

  // Hình: SVG chèn thẳng, ảnh khác dùng thẻ img
  async function layHinh(ma, ten, kho) {
    await Promise.all(ten.filter((t) => !kho.has(t)).map(async (t) => {
      if (/\.\.|^\/|:/.test(t)) return;
      const url = goc(ma) + 'hinh/' + t.split('/').map(encodeURIComponent).join('/');
      if (/\.svg$/i.test(t)) {
        const chu = await layChu(url).catch(() => null);
        const svg = chu && H.locSvg(chu);
        if (svg) kho.set(t, svg);
      } else kho.set(t, '<img src="' + D.thoatThuocTinh(url) + '" alt="Hình minh họa" loading="lazy" data-ten="' + D.thoatThuocTinh(t) + '">');
    }));
    return kho;
  }

  // Ảnh tải hỏng thì hiện tên file bị thiếu
  if (root.document) root.document.addEventListener('error', (e) => {
    const n = e.target;
    if (n.tagName === 'IMG' && n.dataset.ten) { const s = document.createElement('span'); s.className = 'thieu-hinh'; s.textContent = 'Thiếu hình ' + n.dataset.ten + ' trong thư mục hinh'; n.replaceWith(s); }
  }, true);

  const moBangFile = () => root.location.protocol === 'file:';
  root.Kho = { goc, tenDe, layChu, layWeb, layMon, layCamNang, layCacDe, demDe, layLich, layHinh, moBangFile };
})(typeof window !== 'undefined' ? window : globalThis);
