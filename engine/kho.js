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
  async function layChu(url) {
    const r = await fetch(url, { cache: 'no-cache' });
    if (r.status >= 400 && r.status < 500) return null;
    if (!r.ok) throw new Error('Máy chủ trả lỗi ' + r.status + ' khi tải ' + url);
    const chu = D.giaiMa(await r.arrayBuffer());
    return /^\s*<(!doctype|html)/i.test(chu) ? null : chu;
  }

  async function layWeb() {
    const chu = await layChu('du-lieu/trang-web.txt');
    if (chu === null) throw new Error('Không thấy file du-lieu/trang-web.txt.');
    return D.docTrangWeb(chu);
  }
  async function layMon(ma) {
    try {
      const chu = await layChu(goc(ma) + 'mon.txt');
      return chu === null ? { ma, loi: [{ chu: 'Không thấy file ' + goc(ma) + 'mon.txt.' }] } : { ma, ...D.docMon(chu) };
    } catch (e) { return { ma, loi: [{ chu: e.message }] }; }
  }
  async function layCamNang(ma) {
    const chu = await layChu(goc(ma) + 'cam-nang.txt').catch(async (e) => { if (e.sai || !(await layChu(goc(ma) + 'mon.txt'))) throw e; return null; });
    return chu === null ? null : D.docCamNang(chu);
  }

  // Tải mọi đề của một môn. khiCo(map) được gọi sau mỗi lượt để trang hiện dần.
  async function layCacDe(ma, khiCo) {
    const ds = new Map();
    for (let tu = 1; ; tu += NHOM) {
      const so = Array.from({ length: NHOM }, (_, k) => tu + k);
      let hongMang = null;
      const kq = await Promise.all(so.map(async (n) => {
        try {
          const chu = await layChu(goc(ma) + 'de/' + tenDe(n));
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
    nhoSoDe(ma, ds.size);
    return ds;
  }

  // Đếm số đề cho trang chủ, nhớ 10 phút
  const khoaDem = (ma) => 'ontap.dem.' + ma;
  function nhoSoDe(ma, n) { try { sessionStorage.setItem(khoaDem(ma), JSON.stringify({ n, luc: Date.now() })); } catch (e) { /* bỏ qua */ } }
  async function demDe(ma) {
    try {
      const x = JSON.parse(sessionStorage.getItem(khoaDem(ma)));
      if (x && Date.now() - x.luc < 600000) return x.n;
    } catch (e) { /* bỏ qua */ }
    let n = 0;
    for (let tu = 1; ; tu += NHOM) {
      const kq = await Promise.all(Array.from({ length: NHOM }, (_, k) => fetch(goc(ma) + 'de/' + tenDe(tu + k), { method: 'HEAD', cache: 'no-cache' }).then((r) => r.ok && !/html/.test(r.headers.get('content-type') || ''), () => false)));
      const co = kq.filter(Boolean).length;
      if (!co) break;
      n += co;
    }
    nhoSoDe(ma, n);
    return n;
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
  root.Kho = { goc, tenDe, layChu, layWeb, layMon, layCamNang, layCacDe, demDe, layHinh, moBangFile };
})(typeof window !== 'undefined' ? window : globalThis);
