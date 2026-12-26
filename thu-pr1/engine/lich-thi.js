/* =========================================================================
   LICH-THI.JS: đọc du-lieu/lich-thi.txt và vẽ trang Lịch thi & định hướng.
   Đường dẫn:  #lich-thi  (dòng thời gian)   #lich-thi--so-tuyen  (từng kì thi)
   Nguyên tắc: chỉ mốc có ngày trong file mới được đếm ngược.
   ========================================================================= */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./doc-de.js'));
  else root.LichThi = factory(root.DocDe);
})(typeof self !== 'undefined' ? self : this, function (D) {
  'use strict';
  const { trongDong, thoat } = D;
  const KHOA_LUU = 'ontap.lich-thi';
  const TT = { 'chính thức': 'ct', 'dự kiến': 'dk', 'chưa công bố': 'cc' };
  const TRANG = { 'nhãn': 'nhan', 'tiêu đề': 'tieuDe', 'giới thiệu': 'gioiThieu', 'cập nhật': 'capNhat' };
  const KI = { 'mã': 'ma', 'kí hiệu': 'kiHieu', 'tên': 'ten', 'tóm tắt': 'tomTat' };

  const docNgay = (s) => {
    const m = String(s).trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (!m) return null;
    const d = new Date(+m[3], +m[2] - 1, +m[1]);
    return d.getMonth() === +m[2] - 1 && d.getDate() === +m[1] ? d : null;
  };

  function doc(raw) {
    const t = { trang: { nhan: '', tieuDe: '', gioiThieu: '', capNhat: '' }, ki: [], loi: [], canhBao: [] };
    let o = null, k = null, p = null;
    String(raw).replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n').split('\n').forEach((l, i) => {
      const dong = i + 1, sai = (chu) => t.loi.push({ dong, chu });
      if (/^\s*#/.test(l)) return;
      const h = l.match(/^\s*\[(.+)\]\s*$/);
      if (h) {
        const ten = h[1].trim().toUpperCase();
        if (ten === 'TRANG') { o = 'trang'; k = p = null; } else if (ten === 'KÌ THI') { o = 'ki'; p = null; k = { ma: '', kiHieu: '', ten: '', tomTat: '', moc: [], viec: [], mon: [], thieu: [], nguon: [], phan: [], dong }; t.ki.push(k); } else if (ten === 'PHẦN' && k) { o = 'phan'; p = { tieuDe: '', chu: [] }; k.phan.push(p); } else { sai('Không hiểu mục [' + h[1] + '].'); o = null; }
        return;
      }
      if (o === 'phan') {
        const m = !p.tieuDe && l.match(/^\s*Tiêu đề\s*:\s*(.*)$/iu);
        if (m) p.tieuDe = m[1].trim(); else p.chu.push(l);
        return;
      }
      if (!l.trim()) return;
      const m = l.match(/^\s*([^:]{2,20}?)\s*:\s*(.*)$/u);
      if (!m || !o) { sai('Không hiểu dòng "' + l.trim().slice(0, 50) + '".'); return; }
      const ten = m[1].toLowerCase(), v = m[2].trim(), cot = v.split('|').map((x) => x.trim());
      if (o === 'trang') { if (TRANG[ten]) t.trang[TRANG[ten]] = v; else sai('Không hiểu dòng "' + m[1] + '".'); return; }
      if (KI[ten]) { k[KI[ten]] = v; return; }
      if (ten === 'mốc') {
        if (cot.length !== 3 || !TT[cot[2].toLowerCase()]) { sai('Dòng "Mốc" cần ba phần: ngày | nội dung | chính thức, dự kiến hoặc chưa công bố.'); return; }
        const tt = TT[cot[2].toLowerCase()], khong = /^chưa có$/i.test(cot[0]);
        const ng = khong ? [] : cot[0].split(/\s+-\s+/).map(docNgay);
        if (!khong && (ng.length > 2 || ng.some((x) => !x) || (ng[1] && ng[1] < ng[0]))) { sai('Ngày "' + cot[0] + '" không đúng, cần dạng 15/01/2027 hoặc 11/06/2027 - 12/06/2027.'); return; }
        if (khong !== (tt === 'cc')) { sai('Mốc chưa công bố thì ghi "chưa có" ở phần ngày, mốc có ngày thì ghi chính thức hoặc dự kiến.'); return; }
        k.moc.push({ tu: ng[0] || null, den: ng[1] || ng[0] || null, chu: cot[1], tt, ttChu: cot[2].toLowerCase() });
      } else if (ten === 'việc') k.viec.push(v);
      else if (ten === 'môn') k.mon.push({ ma: cot[0], chu: cot.slice(1).join(' | ') });
      else if (ten === 'thiếu') k.thieu.push({ ten: cot[0], chu: cot.slice(1).join(' | ') });
      else if (ten === 'nguồn') {
        if (cot.length !== 3 || !/^https:\/\/[^\s"<>]+$/.test(cot[1]) || !docNgay(cot[2])) sai('Dòng "Nguồn" cần ba phần: tên | địa chỉ https | ngày kiểm tra.');
        else k.nguon.push({ ten: cot[0], url: cot[1], ngay: cot[2] });
      } else sai('Không hiểu dòng "' + m[1] + '".');
    });
    const da = new Set();
    t.ki.forEach((x) => {
      if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(x.ma) || da.has(x.ma)) t.loi.push({ dong: x.dong, chu: 'Mỗi kì thi cần một "Mã" riêng, chữ thường không dấu, ví dụ so-tuyen.' });
      da.add(x.ma);
      if (!x.ten) t.loi.push({ dong: x.dong, chu: 'Kì thi thiếu dòng "Tên".' });
      if (!x.moc.length) t.loi.push({ dong: x.dong, chu: 'Kì thi "' + x.ten + '" chưa có dòng "Mốc" nào.' });
      if (!x.nguon.length) t.loi.push({ dong: x.dong, chu: 'Kì thi "' + x.ten + '" chưa có dòng "Nguồn" nào.' });
    });
    if (!t.ki.length) t.loi.push({ dong: 1, chu: 'Chưa có mục [KÌ THI] nào.' });
    return t;
  }

  // ---- Ngày và đếm ngược ----
  const homNay = () => { const d = new Date(); return new Date(d.getFullYear(), d.getMonth(), d.getDate()); };
  const cach = (d, nay) => Math.round((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(nay.getFullYear(), nay.getMonth(), nay.getDate())) / 864e5);
  const hai = (n) => String(n).padStart(2, '0');
  const ngayDu = (d) => hai(d.getDate()) + '/' + hai(d.getMonth() + 1) + '/' + d.getFullYear();
  const chuNgay = (m) => (!m.tu ? 'Chưa có ngày' : +m.tu === +m.den ? ngayDu(m.tu) : hai(m.tu.getDate()) + '/' + hai(m.tu.getMonth() + 1) + ' đến ' + ngayDu(m.den));
  // { loai: 'cho' | 'dang' | 'qua' | 'trong', so, chu }
  function dem(m, nay) {
    if (!m.tu) return { loai: 'trong', chu: 'chờ thông báo' };
    const a = cach(m.tu, nay), b = cach(m.den, nay);
    if (a > 0) return { loai: 'cho', so: a, chu: 'còn ' + a + ' ngày' };
    if (b < 0) return { loai: 'qua', chu: 'đã qua' };
    return a === 0 && b === 0 ? { loai: 'dang', so: 0, chu: 'hôm nay' } : { loai: 'dang', so: b, chu: b ? 'đang diễn ra, còn ' + b + ' ngày' : 'ngày cuối' };
  }
  const moiMoc = (t) => t.ki.flatMap((k) => k.moc.map((m) => ({ ...m, k }))).sort((a, b) => (a.tu ? +a.tu : Infinity) - (b.tu ? +b.tu : Infinity) || 0);
  const gan = (ds, nay) => ds.find((m) => { const x = dem(m, nay).loai; return x === 'dang' || x === 'cho'; }) || null;

  // ---- Việc đã tích, lưu trên trình duyệt ----
  function docTich() { try { const x = JSON.parse(localStorage.getItem(KHOA_LUU)); return x && typeof x.viec === 'object' && x.viec ? x.viec : {}; } catch (e) { return {}; } }
  function ghiTich(viec) { try { localStorage.setItem(KHOA_LUU, JSON.stringify({ viec })); } catch (e) { /* trình duyệt chặn lưu */ } }
  const khoaViec = (k, v) => k.ma + '|' + v;

  // ---- Vẽ ----
  const nhanTt = (m) => '<span class="lt-tt lt-' + m.tt + '">' + thoat(m.ttChu) + '</span>';
  const veMoc = (m, nay, coKi) => {
    const d = dem(m, nay);
    return '<li class="lt-moc lt-' + d.loai + '"><div class="lt-ngay">' + chuNgay(m) + '</div><div class="lt-chu">' + trongDong(m.chu) + (coKi ? '<a class="lt-ki" href="#lich-thi--' + m.k.ma + '">' + trongDong(m.k.ten) + '</a>' : '') + '</div><div class="lt-phai">' + nhanTt(m) + '<span class="lt-dem">' + d.chu + '</span></div></li>';
  };
  const demTich = (k, tich) => k.viec.filter((v) => tich[khoaViec(k, v)]).length;

  function veTong(t, tich, nay) {
    const ds = moiMoc(t);
    return '<div class="editorial-hero" style="grid-template-columns:1fr;"><div>' + (t.trang.nhan ? '<div class="eyebrow">' + trongDong(t.trang.nhan) + '</div>' : '') + '<h1>' + trongDong(t.trang.tieuDe || 'Lịch thi') + '</h1>' +
      (t.trang.gioiThieu ? '<p>' + trongDong(t.trang.gioiThieu) + '</p>' : '') + '<p class="lt-cap-nhat">Kiểm tra nguồn lần cuối: ' + thoat(t.trang.capNhat) + '. Trước khi nộp hồ sơ, nhớ đối chiếu lại thông báo mới nhất.</p></div></div>' +
      '<div class="mon-grid">' + t.ki.map((k) => {
        const m = gan(k.moc, nay), cho = k.moc.find((x) => x.tt === 'cc'), d = m && dem(m, nay), xong = demTich(k, tich);
        return '<a class="mon-card" href="#lich-thi--' + k.ma + '"><div class="mon-dau"><div class="brand-mark">' + thoat(k.kiHieu) + '</div><h2>' + trongDong(k.ten) + '</h2></div><p>' + trongDong(k.tomTat) + '</p>' +
          '<div class="lt-gan">' + (m ? '<strong>' + d.chu + '</strong> <span>' + trongDong(m.chu) + ', ' + chuNgay(m) + '</span> ' + nhanTt(m) : cho ? '<strong>Chờ thông báo</strong> <span>' + trongDong(cho.chu) + '</span> ' + nhanTt(cho) : '<strong>Đã qua</strong>') + '</div>' +
          '<div class="mon-so"><span>Việc cần làm</span><span>Xong <strong>' + xong + '/' + k.viec.length + '</strong></span></div></a>';
      }).join('') + '</div>' +
      '<div class="editorial-card lt-dong"><div class="scope-card-title">Tất cả các mốc, theo thứ tự ngày</div><ul class="lt-ds">' + ds.map((m) => veMoc(m, nay, true)).join('') + '</ul></div>';
  }

  // tenMon(ma) trả về tên môn nếu môn đó có trên web, không thì null; veNoiDung(chữ) vẽ đoạn văn, danh sách, bảng như trong bài học
  function veKi(t, k, tich, nay, tenMon, veNoiDung) {
    const viec = k.viec.map((v, i) => '<li><label class="lt-viec"><input type="checkbox" data-viec="' + i + '"' + (tich[khoaViec(k, v)] ? ' checked' : '') + '><span>' + trongDong(v) + '</span></label></li>').join('');
    const mon = k.mon.map((m) => { const ten = tenMon(m.ma); return '<li>' + (ten ? '<a href="#' + m.ma + '">' + thoat(ten) + '</a>' : '<strong>' + thoat(m.ma) + '</strong>') + '<span>' + trongDong(m.chu) + '</span></li>'; }).join('');
    const thieu = k.thieu.map((m) => '<li><strong>' + trongDong(m.ten) + '</strong><span>' + trongDong(m.chu) + '</span></li>').join('');
    return '<div class="lt-trang"><nav class="lt-chon" aria-label="Các kì thi">' + t.ki.map((x) => '<a class="btn btn-sm' + (x === k ? ' active' : '') + '"' + (x === k ? ' aria-current="page"' : '') + ' href="#lich-thi--' + x.ma + '">' + trongDong(x.ten) + '</a>').join('') + '</nav>' +
      '<div class="editorial-card"><h2>' + trongDong(k.ten) + '</h2><p class="lt-tom">' + trongDong(k.tomTat) + '</p><ul class="lt-ds">' + k.moc.map((m) => veMoc(m, nay, false)).join('') + '</ul></div>' +
      (viec ? '<div class="editorial-card"><div class="chang-dau"><h2>Việc cần làm</h2><span class="chang-dem" id="ltDem">' + demTich(k, tich) + '/' + k.viec.length + '</span></div><ul class="lt-viecs">' + viec + '</ul><p class="lt-nho">Dấu tích chỉ lưu trên trình duyệt này.</p></div>' : '') +
      (mon || thieu ? '<div class="editorial-card"><h2>Ôn gì cho kì thi này</h2><div class="lt-mon">' + (mon ? '<div><div class="scope-card-title">Đã có trên web</div><ul>' + mon + '</ul></div>' : '') + (thieu ? '<div><div class="scope-card-title">Chưa có trên web</div><ul>' + thieu + '</ul></div>' : '') + '</div></div>' : '') +
      k.phan.map((p) => '<div class="editorial-card guide-khoi">' + (p.tieuDe ? '<h2>' + trongDong(p.tieuDe) + '</h2>' : '') + veNoiDung(p.chu.join('\n').trim()) + '</div>').join('') +
      '<div class="editorial-card lt-nguon"><h2>Nguồn</h2><ul>' + k.nguon.map((n) => '<li><a href="' + thoat(n.url) + '" target="_blank" rel="noopener noreferrer">' + trongDong(n.ten) + '</a><span>kiểm tra ngày ' + thoat(n.ngay) + '</span></li>').join('') + '</ul></div></div>';
  }

  // Một dòng ở trang chủ: mốc gần nhất
  function veDai(t, nay) {
    const m = gan(moiMoc(t), nay);
    return '<a class="lt-dai" href="#lich-thi"><span class="lt-dai-ten">Lịch thi &amp; định hướng</span><span class="lt-dai-chu">' + (m ? trongDong(m.chu) + ': <strong>' + dem(m, nay).chu + '</strong> (' + chuNgay(m) + ', ' + thoat(m.ttChu) + ')' : 'Xem các mốc và việc cần làm') + '</span><span aria-hidden="true">→</span></a>';
  }

  return { doc, dem, gan, moiMoc, homNay, docTich, ghiTich, khoaViec, demTich, veTong, veKi, veDai };
});
