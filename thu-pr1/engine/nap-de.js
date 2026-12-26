/* =========================================================================
   NAP-DE.JS: kiểm tra file trước khi tải lên GitHub, xem trước, tạo môn mới.
   Trang này không tự gửi file đi đâu. Người dùng tải file về rồi đưa lên kho.
   ========================================================================= */
(function () {
  'use strict';
  const D = window.DocDe, H = window.HienThi, K = window.Kho, N = window.HocNen;
  const $ = (id) => document.getElementById(id);
  const o = $('oNhap');
  let web = null, cacMon = [], loai = 'de', luot = 0, tenFile = 'de-01.txt', xemNen = null, soChuong = 1, tenChuong = '';
  const LOAI = {
    de: { ten: 'Đề thi', mau: 'mau/de-mau.txt', goiY: 'Dán đề vào đây, hoặc kéo file .txt thả vào khung này.' },
    camnang: { ten: 'Kiến thức', mau: 'mau/cam-nang-mau.txt', goiY: 'Dán nội dung cam-nang.txt vào đây.' },
    nen: { ten: 'Học từ gốc', mau: 'mau/nen-mau.txt', goiY: 'Dán các bài học từ gốc vào đây, mỗi lần một chương hoặc vài bài.' },
    mon: { ten: 'Thông tin môn', mau: 'mau/mon-mau.txt', goiY: 'Dán nội dung mon.txt vào đây.' }
  };

  // ---- Đường dẫn trên GitHub ----
  function kho() {
    if (web && web.kho) return web.kho;
    const m = location.hostname.match(/^([\w-]+)\.github\.io$/i);
    return m ? m[1] + '/' + (location.pathname.split('/').filter((x) => x && !/\.html$/.test(x))[0] || m[1] + '.github.io') : '';
  }
  const lienKet = (duoi, chu, lop) => (kho() ? '<a class="btn ' + (lop || '') + '" target="_blank" rel="noopener" href="https://github.com/' + kho() + duoi + '">' + chu + '</a>' : '');
  const duongDan = (s) => '<span class="duong-dan">' + D.thoat(s) + '</span>';

  // -----------------------------------------------------------------------
  // DÁN TỪ WORD: giữ chỉ số trên / dưới, bảng, chữ gạch chân. Chữ cái đáp án
  // được gạch chân hoặc tô đỏ thì thành dấu *.
  // -----------------------------------------------------------------------
  function tuWord(html) {
    const mat = (html.match(/<m:oMath[\s>]/g) || []).length;
    const doc = new DOMParser().parseFromString(html, 'text/html');
    let hinh = 0;
    const KHOI = /^(P|DIV|LI|H[1-6]|TR|UL|OL|TABLE|SECTION|ARTICLE|BLOCKQUOTE)$/;
    const doRoi = (n) => { const s = (n.getAttribute('style') || '') + ';color:' + (n.getAttribute('color') || ''); return /color\s*:\s*(red|#f00\b|#ff0000|rgb\(\s*255\s*,\s*0\s*,\s*0)/i.test(s); };
    const gach = (n) => n.tagName === 'U' || /text-decoration[^;]*underline/i.test(n.getAttribute('style') || '');
    function di(n) {
      if (n.nodeType === 3) return n.data.replace(/[\s\u00A0]+/g, ' ');
      if (n.nodeType !== 1 || /^(STYLE|SCRIPT|META|LINK|TITLE|HEAD)$/.test(n.tagName)) return '';
      if (n.tagName === 'IMG') { hinh++; return ' [HÌNH] '; }
      if (n.tagName === 'BR') return '\n';
      if (n.tagName === 'TABLE') {
        const hang = [...n.querySelectorAll('tr')].map((r) => [...r.children].map((c) => di(c).replace(/\s*\n\s*/g, ' ').trim()));
        const luaChon = hang.flat().filter(Boolean).every((x) => /^\*?[A-F]\s*[.)]/.test(x));
        return '\n' + hang.map((h) => (luaChon ? h.join('\t') : '| ' + h.map((x) => x.replace(/\|/g, '\\|')).join(' | ') + ' |')).join('\n') + '\n';
      }
      let s = [...n.childNodes].map(di).join('');
      if (!s.trim()) return KHOI.test(n.tagName) ? '\n' : s;
      if (n.tagName === 'SUB' || /vertical-align\s*:\s*sub/i.test(n.getAttribute('style') || '')) s = '_{' + s.trim() + '}';
      else if (n.tagName === 'SUP' || /vertical-align\s*:\s*super/i.test(n.getAttribute('style') || '')) s = '^{' + s.trim() + '}';
      else if (/^\s*[A-F]\s*[.)]?\s*$/.test(s) && (gach(n) || doRoi(n))) s = s.replace(/^(\s*)([A-F])/, '$1*$2');
      else if (doRoi(n) && /^\s*[A-F]\s*[.)]/.test(s)) s = s.replace(/^(\s*)([A-F])/, '$1*$2');
      else if (gach(n) && !/[*\n]/.test(s)) s = '<u>' + s + '</u>';
      return KHOI.test(n.tagName) ? '\n' + s + '\n' : s;
    }
    const chu = di(doc.body).replace(/\*\*(?=[A-F]\s*[.)])/g, '*').replace(/[ ]+\n/g, '\n').replace(/\n[ ]+/g, '\n').replace(/\n{3,}/g, '\n\n').replace(/\n\n(?=\*?[A-Fa-f][.)])/g, '\n').trim();
    return { chu, matHinh: hinh, matCongThuc: mat };
  }

  // -----------------------------------------------------------------------
  // KIỂM TRA VÀ XEM TRƯỚC
  // -----------------------------------------------------------------------
  const monChon = () => $('chonMon').value;
  function layTen() {
    if (loai === 'camnang') return tenChuong || ((cacMon.find((x) => x.ma === monChon()) || {}).mon || { fileCn: ['cam-nang.txt'] }).fileCn[0];
    if (loai === 'mon') return 'mon.txt';
    if (loai === 'nen') return 'nen-' + soChuong + '.txt';
    return K.tenDe(Math.max(1, parseInt($('soDe').value, 10) || 1));
  }

  async function kiemTra() {
    const l = ++luot, chu = o.value, nen = loai === 'nen' && chu.trim() ? N.doc(chu) : null;
    if (nen) soChuong = (nen.lt.chang[0] || {}).so || 1;
    tenFile = layTen();
    $('tenFile').textContent = tenFile;
    try { sessionStorage.setItem('ontap.nap', JSON.stringify({ loai, chu })); } catch (e) { /* bỏ qua */ }
    if (!chu.trim()) { $('ketQua').innerHTML = '<div class="bao-nhac"><strong>Chưa có gì để kiểm tra.</strong><p style="font-size:13.6px; margin-top:6px;">Dán đề vào khung bên cạnh, hoặc bấm "Xem file mẫu" để thấy cách viết.</p></div>'; $('xemTruoc').innerHTML = ''; return; }

    const kq = loai === 'de' ? D.docDe(chu) : loai === 'camnang' ? D.docCamNang(chu) : nen || D.docMon(chu);
    const loi = kq.loi.slice(), nhac = kq.canhBao.slice();
    const mon = (cacMon.find((x) => x.ma === monChon()) || {}).mon || D.docMon('Tên môn: Xem trước').mon;
    const nhap = $('xemTruoc');
    const hinhKho = new Map();
    const ten = [...new Set(loai === 'de' ? D.hinhTrongDe(kq.de) : loai === 'camnang' ? D.hinhCamNang(kq.muc) : nen ? nen.lt.bai.flatMap(N.hinh) : [])];
    if (ten.length && monChon()) {
      await K.layHinh(monChon(), ten, hinhKho);
      const thieu = (await Promise.all(ten.map(async (t) => (/\.svg$/i.test(t) ? hinhKho.has(t) : await fetch(K.goc(monChon()) + 'hinh/' + encodeURIComponent(t), { method: 'HEAD' }).then((r) => r.ok, () => false)) ? null : t))).filter(Boolean);
      if (thieu.length) nhac.push({ chu: 'Chưa có hình trên web: ' + thieu.join(', ') + '. Nhớ tải các hình này lên thư mục hinh của môn.' });
    }
    if (l !== luot) return;
    const hinh = H.taoHinh(hinhKho);

    if (loai === 'de' && kq.de.phan.some((p) => p.cau.length)) {
      const hien = $('hienDapAn').checked, tl = {};
      kq.de.phan.forEach((p, pi) => { tl[pi] = {}; p.cau.forEach((c, ci) => { tl[pi][ci] = !hien ? undefined : p.loai === 'tn' ? c.dung : p.loai === 'ds' ? Object.fromEntries(c.y.map((y, i) => [i, y.dung])) : p.loai === 'tln' ? c.dapAnChu.split('|')[0].trim() : {}; }); });
      nhap.innerHTML = H.veDe(kq.de, Math.max(1, parseInt($('soDe').value, 10) || 1), mon, { tl, mo: () => hien, khoa: true, cheDo: 'xem', hinh });
    } else if (loai === 'camnang' && kq.muc.length) {
      nhap.innerHTML = H.veCamNang(kq.muc, { hinh });
      Nhanh.gan(nhap, kq.muc, null, hinh);
    }
    else if (nen && nen.lt.bai.length) {
      const k = Math.min(xemNen ? xemNen.vt : 0, nen.lt.bai.length - 1);
      xemNen = { lt: nen.lt, vt: k, bai: nen.lt.bai[k], lam: {}, nd: (x) => H.veNoiDung(x, { lopBang: 'compare-table', hinh }), xong: (n) => { if (n) H.veTex(n); } };
      veXemNen();
    } else if (loai === 'mon' && kq.mon.ten) nhap.innerHTML = '<div class="mon-grid"><div class="mon-card"><div class="mon-dau"><div class="brand-mark">' + D.thoat(kq.mon.kiHieu) + '</div><h2>' + D.trongDong(kq.mon.tenNgan) + '</h2></div><p>' + D.trongDong(kq.mon.gioiThieu || kq.mon.dongPhu) + '</p></div></div>';
    else nhap.innerHTML = '';

    (await H.soatTex(nhap)).forEach((x) => {
      const n = x.nut.closest('[data-o]'), [pi, ci] = n ? n.dataset.o.split('-') : [];
      const c = n && kq.de.phan[pi].cau[ci];
      const m = { dong: c ? c.dong : 0, chu: (c ? 'Câu ' + c.so + ' phần ' + kq.de.phan[pi].so + ': ' : '') + 'công thức $' + x.tex + '$ viết sai (' + x.loi + ').' };
      if (!loi.some((y) => y.chu === m.chu)) loi.push(m);
    });
    if (l !== luot) return;
    H.veTex(nhap);
    veKetQua(kq, loi, nhac);
  }

  // Xem trước từng bài học từ gốc, bấm và gõ thử được như trên web
  function veXemNen() {
    $('xemTruoc').innerHTML = '<div class="lt-chon" style="margin-bottom:16px;">' + xemNen.lt.bai.map((b, i) => '<button type="button" class="btn btn-sm' + (i === xemNen.vt ? ' active' : '') + '" data-v="xem-bai" data-i="' + i + '">' + D.thoat(b.nhan) + '</button>').join('') + '</div><div class="giao-trinh">' + N.veBai(xemNen.bai, xemNen) + '</div>';
  }
  function veKetQua(kq, loi, nhac) {
    let tom = '';
    if (loai === 'de') tom = kq.de.phan.map((p) => 'Phần ' + p.so + ': ' + p.cau.length + ' câu ' + D.TEN_LOAI[p.loai]).join(' · ') + (kq.de.tongDiem ? ' · tổng ' + H.gon(kq.de.tongDiem) + ' điểm' : '');
    if (loai === 'camnang') tom = kq.muc.length + ' mục';
    if (loai === 'nen') tom = kq.lt.bai.length + ' bài, ' + kq.lt.bai.reduce((s, b) => s + b.cau.length, 0) + ' câu luyện';
    const nh = nhac.length ? '<div class="bao-nhac" style="margin-top:12px;"><strong>Nên xem lại (không bắt buộc)</strong>' + H.veLoi(nhac, true) + '</div>' : '';
    if (loi.length) {
      $('ketQua').innerHTML = '<div class="bao-loi"><strong>Cần sửa ' + loi.length + ' chỗ trước khi tải lên</strong>' + (tom ? '<p style="font-size:13px; margin-top:4px;">' + tom + '</p>' : '') + H.veLoi(loi, true) + '</div>' + nh;
      return;
    }
    const thuMuc = 'du-lieu/' + (monChon() || 'ten-mon') + (loai === 'de' ? '/de' : '');
    $('ketQua').innerHTML = '<div class="bao-tot"><strong>File đúng mẫu, tải lên được.</strong>' + (tom ? '<p style="font-size:13px; margin-top:4px;">' + tom + '</p>' : '') + '</div>' + nh +
      '<ol class="buoc"><li>Bấm <strong>Tải file về máy</strong>. File đã có đúng tên ' + duongDan(tenFile) + '<div class="hang" style="margin-top:7px;"><button type="button" class="btn btn-primary" data-v="tai">Tải file về máy</button><button type="button" class="btn" data-v="chep">Chép nội dung</button></div></li>' +
      '<li>Mở thư mục ' + duongDan(thuMuc) + ' trên GitHub<div class="hang" style="margin-top:7px;">' + (lienKet('/upload/main/' + thuMuc, 'Mở chỗ tải lên') || 'rồi bấm Add file, Upload files.') + '</div></li>' +
      '<li>Kéo file vừa tải vào trang đó, bấm <strong>Commit changes</strong>.</li>' + (loai === 'nen' ? '<li>Lần đầu nạp chương này: ghi tên file vào dòng ' + duongDan('File phần nền:') + ' trong ' + duongDan('mon.txt') + ' của môn.</li>' : '') + '<li>GitHub cần vài phút, có lúc tới 10 phút, để cập nhật. Sau đó tải lại trang web là thấy.</li></ol>';
  }

  function toiDong(so) {
    const dong = o.value.split('\n'), dau = dong.slice(0, so - 1).join('\n').length + (so > 1 ? 1 : 0);
    o.focus(); o.setSelectionRange(dau, dau + (dong[so - 1] || '').length);
    o.scrollTop = Math.max(0, (so - 5) * parseFloat(getComputedStyle(o).lineHeight || 20));
  }
  async function chep(chu, nut) {
    const cu = nut.textContent;
    try { await navigator.clipboard.writeText(chu); nut.textContent = 'Đã chép'; } catch (e) { nut.textContent = 'Trình duyệt chặn chép'; }
    setTimeout(() => { nut.textContent = cu; }, 1800);
  }
  function taiVe(ten, chu) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([chu.replace(/\r\n?/g, '\n')], { type: 'text/plain;charset=utf-8' }));
    a.download = ten; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  async function nhanFile(f) {
    try {
      const m = f.name.match(/^de-(\d+)\.txt$/i);
      if (/\.(docx?|pdf)$/i.test(f.name)) { $('ketQua').innerHTML = '<div class="bao-nhac"><strong>Khung này nhận file .txt.</strong><p style="font-size:13.6px; margin-top:6px;">Với Word hoặc PDF: mở file, chọn hết nội dung, chép rồi dán vào khung. Đề nhiều công thức thì dùng nút "Chép câu lệnh nhờ Claude chuyển đề".</p></div>'; return; }
      o.value = D.chuanHoa(D.giaiMa(await f.arrayBuffer()));
      if (m && loai === 'de') $('soDe').value = +m[1];
      const cuaMon = cacMon.find((x) => x.mon && x.mon.fileCn.length > 1 && x.mon.fileCn.includes(f.name));
      tenChuong = cuaMon || /^(?:chuong|phan)-\d+\.txt$/i.test(f.name) ? f.name.toLowerCase() : '';
      if (cuaMon && !(cacMon.find((x) => x.ma === monChon() && x.mon && x.mon.fileCn.includes(f.name)))) $('chonMon').value = cuaMon.ma;
      if (tenChuong || /^cam-nang/i.test(f.name)) doiLoai('camnang'); else if (/^nen\b/i.test(f.name)) doiLoai('nen'); else if (/^mon\.txt$/i.test(f.name)) doiLoai('mon'); else kiemTra();
    } catch (e) { $('ketQua').innerHTML = '<div class="bao-loi">' + H.veLoi([{ chu: e.message }]) + '</div>'; }
  }
  function doiLoai(x) {
    loai = x;
    document.querySelectorAll('[data-loai]').forEach((b) => { b.classList.toggle('active', b.dataset.loai === x); b.setAttribute('aria-pressed', b.dataset.loai === x); });
    o.placeholder = LOAI[x].goiY;
    $('oSoDe').hidden = x !== 'de'; $('oDapAn').hidden = x !== 'de'; $('nutCauLenh').hidden = x !== 'de';
    kiemTra();
  }
  async function deTiepTheo() {
    if (!monChon()) return;
    const n = await K.demDe(monChon()).catch(() => 0);
    $('soDe').value = n + 1; kiemTra();
  }

  // -----------------------------------------------------------------------
  // THÊM MÔN MỚI
  // -----------------------------------------------------------------------
  const khongDau = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  function monMoi() {
    const ten = $('mTen').value.trim(), ma = khongDau(ten);
    const kq = $('monKetQua');
    if (!ma) { kq.innerHTML = '<p style="font-size:13.6px; color:var(--mute); margin-top:12px;">Gõ tên môn để trang viết sẵn file cho bạn.</p>'; return; }
    const co = cacMon.some((x) => x.ma === ma);
    const chu = ['Tên môn: ' + ten, 'Kí hiệu: ' + ($('mKiHieu').value.trim() || ten[0].toUpperCase()), 'Giới thiệu: ' + $('mGioiThieu').value.trim(), 'Tên đề: Đề ôn tập', 'Thời gian: ' + (parseInt($('mPhut').value, 10) || 50), 'Tên cẩm nang: Cẩm nang', 'Dòng cuối đề: HẾT'].join('\n') + '\n';
    kq.innerHTML = (co ? '<div class="bao-nhac" style="margin-top:12px;">Đã có môn với thư mục ' + duongDan(ma) + '. Đặt tên khác, hoặc nạp đề thẳng vào môn đó.</div>' : '') +
      '<ol class="buoc"><li>Tạo file ' + duongDan('du-lieu/' + ma + '/mon.txt') + ' với nội dung này rồi bấm <strong>Commit changes</strong>.<pre class="khung-ma" id="monChu">' + D.thoat(chu) + '</pre><div class="hang">' +
      lienKet('/new/main?filename=' + encodeURIComponent('du-lieu/' + ma + '/mon.txt') + '&value=' + encodeURIComponent(chu), 'Tạo file này trên GitHub', 'btn-primary') + '<button type="button" class="btn" data-v="chepmon">Chép nội dung</button></div></li>' +
      '<li>Mở file ' + duongDan('du-lieu/trang-web.txt') + ', thêm một dòng ở cuối: ' + duongDan(ma) + ' rồi <strong>Commit changes</strong>.<div class="hang" style="margin-top:7px;">' + lienKet('/edit/main/du-lieu/trang-web.txt', 'Mở file trang-web.txt') + '</div></li>' +
      '<li>Nạp đề đầu tiên: đặt file ' + duongDan('de-01.txt') + ' vào thư mục ' + duongDan('du-lieu/' + ma + '/de') + '.<div class="hang" style="margin-top:7px;">' + lienKet('/upload/main/du-lieu/' + ma + '/de', 'Mở chỗ tải đề lên') + '</div></li></ol>';
  }

  // -----------------------------------------------------------------------
  // SỰ KIỆN
  // -----------------------------------------------------------------------
  let cho = null;
  o.addEventListener('input', () => { clearTimeout(cho); cho = setTimeout(kiemTra, 350); });
  o.addEventListener('paste', (e) => {
    const html = e.clipboardData && e.clipboardData.getData('text/html');
    if (!html || !/<(p|div|table|span)\b/i.test(html)) return;
    e.preventDefault();
    const r = tuWord(html), a = o.selectionStart, b = o.selectionEnd;
    o.value = o.value.slice(0, a) + r.chu + o.value.slice(b);
    o.setSelectionRange(a + r.chu.length, a + r.chu.length);
    $('nhacDan').hidden = !(r.matHinh || r.matCongThuc);
    $('nhacDan').textContent = 'Đoạn vừa dán có ' + [r.matHinh && r.matHinh + ' hình', r.matCongThuc && r.matCongThuc + ' công thức của Word'].filter(Boolean).join(' và ') + ' mà trang không lấy được. Kiểm tra lại các chỗ đó, nhất là chỗ ghi [HÌNH].';
    kiemTra();
  });
  ['dragenter', 'dragover'].forEach((t) => o.addEventListener(t, (e) => { e.preventDefault(); o.classList.add('keo'); }));
  ['dragleave', 'drop'].forEach((t) => o.addEventListener(t, () => o.classList.remove('keo')));
  o.addEventListener('drop', (e) => { const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) { e.preventDefault(); nhanFile(f); } });
  $('chonFile').addEventListener('change', (e) => { if (e.target.files[0]) nhanFile(e.target.files[0]); e.target.value = ''; });
  $('chonMon').addEventListener('change', deTiepTheo);
  $('soDe').addEventListener('input', kiemTra);
  $('hienDapAn').addEventListener('change', kiemTra);
  ['mTen', 'mKiHieu', 'mPhut', 'mGioiThieu'].forEach((x) => $(x).addEventListener('input', monMoi));
  document.addEventListener('click', async (e) => {
    const n = e.target.closest('[data-v]');
    if (!n) return;
    const v = n.dataset.v;
    if (v === 'loai') doiLoai(n.dataset.loai);
    else if (v === 'xem-bai') { xemNen.vt = +n.dataset.i; xemNen.bai = xemNen.lt.bai[xemNen.vt]; xemNen.lam = {}; veXemNen(); H.veTex($('xemTruoc')); }
    else if (v === 'toi-dong') toiDong(+n.dataset.dong);
    else if (v === 'tai') taiVe(tenFile, o.value);
    else if (v === 'chep') chep(o.value, n);
    else if (v === 'chepmon') chep($('monChu').textContent, n);
    else if (v === 'bang') H.doiBang(n);
    else if (v === 'xoa') { o.value = ''; $('nhacDan').hidden = true; kiemTra(); }
    else if (v === 'mau') { o.value = (await K.layChu(LOAI[loai].mau)) || ''; kiemTra(); }
    else if (v === 'caulenh') chep((await K.layChu('mau/cau-lenh-chuyen-de.txt')) || '', n);
  });
  $('themeToggleBtn').addEventListener('click', H.doiNen);
  N.nghe($('xemTruoc'), () => (loai === 'nen' ? xemNen : null));

  (async () => {
    H.apNen(H.docNen());
    if (K.moBangFile()) { $('ketQua').innerHTML = '<div class="bao-loi">Trang này chạy khi đã đưa lên GitHub.</div>'; return; }
    try {
      web = (await K.layWeb()).web;
      cacMon = (await Promise.all(web.mon.map(K.layMon))).filter((x) => x.mon);
    } catch (e) { cacMon = []; }
    $('chonMon').innerHTML = cacMon.map((x) => '<option value="' + x.ma + '">' + D.thoat(x.mon.tenNgan) + '</option>').join('');
    try { const cu = JSON.parse(sessionStorage.getItem('ontap.nap')); if (cu && cu.chu) { o.value = cu.chu; if (LOAI[cu.loai]) loai = cu.loai; } } catch (e) { /* bỏ qua */ }
    monMoi();
    await deTiepTheo();
    doiLoai(loai);
  })();
  window.NapDe = { tuWord };
})();
