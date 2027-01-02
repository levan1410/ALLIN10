/* =========================================================================
   TRANG-CHINH.JS: trang chủ chọn môn và hai phần của từng môn.
   Phần 1, ôn kiến thức theo lộ trình:  #toan-12  #toan-12--bai-7
   Học lại từ gốc (nếu môn có):         #toan-12--nen  #toan-12--nen-3  (engine/hoc-nen.js)
   Phần 2, làm đề theo mẫu:             #vat-li-12--de-3  #vat-li-12--meo  #vat-li-12--cau-sai  #vat-li-12--on-sai
   Lịch thi & định hướng:               #lich-thi  #lich-thi--so-tuyen  (engine/lich-thi.js)
   ========================================================================= */
(function () {
  'use strict';
  const D = window.DocDe, H = window.HienThi, K = window.Kho, L = window.LichThi, N = window.HocNen, S = window.SaoLuu;
  const { trongDong, thoat } = D;
  const $ = (id) => document.getElementById(id);
  const app = $('app'), Hoc = window.Hoc;

  let web = null;          // thông tin chung và danh sách môn
  let cacMon = [];         // [{ ma, mon, loi }]
  let C = null;            // môn đang mở: { ma, mon, ds, choDe, lt, camNang, meo, tt, tab, hinh, onSai: đề ôn câu sai đang làm, locSai: loại câu đang lọc }
  let lichMo = null;       // kì thi đang mở ở trang Lịch thi: { k, tich }
  let luotMo = 0;          // tăng mỗi lần đổi trang, để bỏ kết quả tải về muộn
  let cauDangTro = null;   // câu trắc nghiệm đang trỏ chuột, cho phím A B C D
  let dongHo = null, lucTruoc = 0, demGiay = 0;
  let choNap = null;       // file sao lưu đã đọc, chờ người dùng chọn gộp hay thay

  // -----------------------------------------------------------------------
  // LƯU TIẾN ĐỘ VÀ BÀI LÀM (localStorage của trình duyệt)
  // tt = { nen: { hoc, bai, lam: { khóa bài: { số câu: {v, g, kq, giai} } } }, hoc: { khóa bài: lúc học xong }, bai: khóa bài mở gần nhất, cheDo, deHienTai, de: { so: {tl, mo, gach, daCham, diemCuoi, diemCao, conLai} }, sai: { "so-p-c": {luc, v} } }
  // -----------------------------------------------------------------------
  const khoaTt = (ma) => S.MON + ma;
  // Dữ liệu cũ, thiếu hoặc hỏng đều được S.chuanMon đưa về đủ khung
  function docTt(ma) { let x = null; try { x = JSON.parse(localStorage.getItem(khoaTt(ma))); } catch (e) { /* chưa có hoặc hỏng thì bắt đầu mới */ } return S.chuanMon(x); }
  function luu() {
    if (!C) return;
    try {
      const chu = JSON.stringify(C.tt);
      localStorage.setItem(khoaTt(C.ma), chu);
      C.daLuu = chu;
    } catch (e) { /* trình duyệt chặn lưu */ }
  }
  function luuKhiAn() {
    if (!C) return;
    // Không ghi đè tiến độ vừa được khôi phục ở tab khác khi đóng/tải lại.
    try { if (localStorage.getItem(khoaTt(C.ma)) === C.daLuu) luu(); } catch { /* lưu bị chặn */ }
  }
  const deMoi = (diemCao) => ({ tl: {}, mo: {}, gach: {}, daCham: false, diemCuoi: null, diemCao: diemCao ?? null, conLai: null });
  const ttDe = (so) => (C.tt.de[so] = C.tt.de[so] || deMoi());
  const coDiem = (x) => !!x && x.diemCao !== null && x.diemCao !== undefined;
  const thongKe = (tt) => {
    const d = Object.values(tt.de).filter(coDiem);
    return { xong: d.length, tb: d.length ? d.reduce((s, x) => s + x.diemCao, 0) / d.length : null, sai: Object.keys(tt.sai).length };
  };

  // Bài nên học tiếp: bài đang dở, không thì bài chưa học đầu tiên, học hết rồi thì bài đầu
  const baiTiep = (lt, tt) => lt.bai.find((b) => b.khoa === tt.bai && !tt.hoc[b.khoa]) || lt.bai.find((b) => !tt.hoc[b.khoa]) || lt.bai[0];

  // -----------------------------------------------------------------------
  // ĐƯỜNG DẪN
  // -----------------------------------------------------------------------
  function docDuongDan() {
    let h;
    try { h = decodeURIComponent(location.hash.slice(1)); } catch { return {}; }
    if (h.startsWith('hoc/')) return { trang: h.slice(4) };
    const l = h.match(/^lich-thi(?:--([a-z0-9-]+))?$/);
    if (l) return { ma: null, lich: l[1] || '' };
    const m = h.match(/^([a-z0-9]+(?:-[a-z0-9]+)*?)(?:--(?:de-(\d+)|bai-(\d+)|cam-nang(?:-(\d+))?|(cau-sai)|(meo)|(lam-de)|(nen)(?:-(\d+))?|(on-sai)))?$/);
    if (!m) return { ma: null };
    const so = (x) => (x ? +x : null);
    return { ma: m[1], tab: m[2] || m[7] ? 'exam' : m[5] ? 'mistakes' : m[6] ? 'tips' : m[8] ? 'nen' : m[10] ? 'drill' : 'learn', so: so(m[2]), bai: so(m[3] || m[9]), chang: so(m[4]) };
  }
  const den = (duoi) => { const h = '#' + C.ma + (duoi || ''); if (location.hash === h) dieuHuong(); else location.hash = h; };
  // Lộ trình đang xem và tiến độ của nó: học từ gốc hoặc ôn kiến thức
  const dangHoc = () => (C.tab === 'nen' ? { lt: C.nen, tt: C.tt.nen } : { lt: C.lt, tt: C.tt });
  const laHoc = (tab) => tab === 'learn' || tab === 'nen';
  const laDe = (tab) => tab === 'exam' || tab === 'drill';
  const lenDau = () => window.scrollTo({ top: 0, behavior: 'auto' });

  async function dieuHuong() {
    GhiChu.dong();
    const d = docDuongDan();
    const luot = ++luotMo;
    lichMo = null;
    if (d.trang) {
      dungDongHo(); luu(); C = null;
      document.body.classList.remove('co-thanh-duoi');
      veDauTrang(); $('nutMon').hidden = false; lenDau();
      app.innerHTML = '<div class="trong">Đang mở…</div>';
      try { await Hoc.mo(d.trang, app, () => luotMo === luot); }
      catch (e) { if (luotMo === luot) veHong('Chưa mở được trang', [{ chu: loiMang(e) }]); }
      return;
    }
    if (!d.ma) { dungDongHo(); luu(); C = null; if (d.lich !== undefined) await veTrangLich(d.lich, luot); else await veTrangChu(luot); return; }
    if (!C || C.ma !== d.ma) {
      dungDongHo(); luu();
      const x = cacMon.find((y) => y.ma === d.ma);
      if (!x || !x.mon || x.loi.length) { C = null; veHong('Chưa mở được môn này', x ? x.loi : [{ chu: 'Không có môn "' + d.ma + '" trong danh sách.' }]); return; }
      C = { ma: d.ma, mon: x.mon, nen: x.nen, ds: new Map(), choDe: null, camNang: null, lt: null, meo: undefined, tt: docTt(d.ma), tab: d.tab, hinh: new Map(), onSai: null, locSai: '' };
      try { C.daLuu = localStorage.getItem(khoaTt(C.ma)); } catch { /* lưu bị chặn */ }
      document.title = x.mon.tenNgan + ' · ' + web.ten;
      veDauTrang();
      app.innerHTML = '<div class="editorial-card trong"><p>Đang mở...</p></div>';
      const moi = C;
      moi.san = K.layCamNang(moi.ma, moi.mon.fileCn).then((cn) => { moi.camNang = cn; moi.lt = cn && cn.loTrinh.bai.length ? cn.loTrinh : null; });
    }
    const c = C;
    try { await c.san; } catch (e) { if (C === c) { C = null; veHong('Chưa tải được dữ liệu', [{ chu: loiMang(e) }]); } return; }
    if (C !== c || luot !== luotMo) return;
    c.tab = d.tab;
    c.baiMo = null;
    if (laHoc(d.tab)) {
      const { lt, tt } = dangHoc();
      if (lt && d.bai) c.baiMo = lt.bai[Math.min(d.bai, lt.bai.length) - 1];
      if (lt && d.chang) c.baiMo = lt.chang[Math.min(d.chang, lt.chang.length) - 1].bai[0]; // đường dẫn kiểu cũ
      if (c.baiMo) { tt.bai = c.baiMo.khoa; luu(); }
    } else {
      veDauTrang();
      if (!c.choDe) app.innerHTML = '<div class="editorial-card trong"><p>Đang tải đề...</p></div>';
      try { await layPhanDe(c); } catch (e) { c.choDe = null; if (C === c && luot === luotMo) veHong('Chưa tải được đề', [{ chu: loiMang(e) }]); return; }
      if (C !== c || luot !== luotMo) return;
      if (d.so) { c.tt.deHienTai = d.so; luu(); }
      else if (d.tab === 'exam' && !c.ds.has(c.tt.deHienTai)) c.tt.deHienTai = c.ds.size ? Math.min(...c.ds.keys()) : 1;
    }
    veDauTrang();
    await veTab();
    lenDau();
  }
  // Đề và cẩm nang làm đề chỉ tải khi mở phần làm đề
  function layPhanDe(c) {
    if (!c.choDe) {
      c.choDe = Promise.all([
        K.layCacDe(c.ma, (ds) => { c.ds = ds; if (C === c && !laHoc(c.tab)) { veDauTrang(); if (c.daVe) veBangDe(); } }).then((ds) => { c.ds = ds; }),
        K.layCamNang(c.ma, 'meo-lam-de.txt').then((x) => { c.meo = x; })
      ]);
    }
    return c.choDe;
  }
  const loiMang = (e) => (e.name === 'TypeError' ? 'Không kết nối được. Kiểm tra mạng rồi tải lại trang.' : e.message);

  function veHong(ten, loi) {
    veDauTrang();
    app.innerHTML = '<div class="editorial-card"><h2>' + thoat(ten) + '</h2><div class="bao-loi" style="margin:14px 0;">' + H.veLoi(loi) + '</div><a class="btn" href="#">Về trang chọn môn</a></div>';
  }

  // -----------------------------------------------------------------------
  // THANH TRÊN CÙNG
  // -----------------------------------------------------------------------
  function veDauTrang() {
    const o = (tab) => C.tab === tab || (tab === 'mistakes' && C.tab === 'drill');
    const nut = (tab, duoi, ten, id, dem) => '<a class="nav-tab' + (o(tab) ? ' active' : '') + '" href="#' + C.ma + duoi + '"' + (C.tab === tab ? ' aria-current="page"' : '') + '><span>' + ten + '</span>' + (dem !== null ? '<span class="badge-count" id="' + id + '">' + dem + '</span>' : '') + '</a>';
    if (!C) {
      $('dauTrai').style.setProperty('--ten-ngan', JSON.stringify('ALLIN10'));
      $('dauTrai').innerHTML = '<a class="brand" href="#"><div class="brand-mark">Φ</div><div><div class="brand-title">' + trongDong(web ? web.ten : '') + '</div><div class="brand-sub">' + (web ? cacMon.length + ' môn' : '') + '</div></div></a>';
      const lich = /^#lich-thi/.test(location.hash);
      $('dauGiua').innerHTML = ''; $('dauGiua').hidden = true; $('nutIn').hidden = true; $('nutMon').hidden = !lich; $('nutMon').textContent = 'Trang chủ';
      return;
    }
    const k = thongKe(C.tt), n = C.ds.size, hoc = laHoc(C.tab), sai = hoc ? 0 : k.sai + nhanhSai().length;
    $('dauTrai').style.setProperty('--ten-ngan', JSON.stringify(C.tab === 'nen' ? C.mon.tenNen : C.mon.tenNgan));
    $('dauTrai').innerHTML = '<a class="brand" href="#' + C.ma + '"><div class="brand-mark">' + thoat(C.mon.kiHieu) + '</div><div><div class="brand-title">' + trongDong(C.mon.ten) + '</div><div class="brand-sub">' + trongDong(hoc ? C.mon.dongPhu : C.mon.dongPhuDe || C.mon.dongPhu) + '</div></div></a>';
    $('dauGiua').hidden = false; $('nutMon').hidden = false; $('nutMon').textContent = 'Đổi môn'; $('nutIn').hidden = !laDe(C.tab) || !n;
    $('dauGiua').innerHTML = (C.nen ? nut('nen', '--nen', trongDong(C.mon.tenNen), 'demNenBadge', H.demHoc(C.nen.bai, C.tt.nen.hoc) + '/' + C.nen.bai.length) : '') + nut('learn', '', 'Ôn kiến thức', 'demHocBadge', C.lt ? H.demHoc(C.lt.bai, C.tt.hoc) + '/' + C.lt.bai.length : null) + '<span class="nav-ngan" aria-hidden="true"></span>' +
      (hoc ? nut('exam', '--lam-de', 'Làm đề', '', null)
        : nut('exam', '--de-' + C.tt.deHienTai, n ? 'Luyện ' + n + ' Đề' : 'Làm đề', 'doneExamsBadge', n ? k.xong + '/' + n : null) +
          (C.meo ? nut('tips', '--meo', trongDong(C.mon.tenCamNang), '', null) : '') + (n || sai || C.tab === 'mistakes' ? nut('mistakes', '--cau-sai', 'Sổ Tay Câu Sai', 'mistakeBadge', sai) : ''));
  }
  function capNhatHuyHieu() {
    const k = thongKe(C.tt);
    if ($('doneExamsBadge')) $('doneExamsBadge').textContent = k.xong + '/' + C.ds.size;
    if ($('mistakeBadge')) $('mistakeBadge').textContent = k.sai + nhanhSai().length;
  }

  // -----------------------------------------------------------------------
  // TRANG CHỦ
  // -----------------------------------------------------------------------
  async function veTrangChu(luot) {
    document.title = web.ten;
    document.body.classList.remove('co-thanh-duoi');
    veDauTrang();
    app.innerHTML = '<div id="nhacSaoLuu" class="nhac-on lt-dai no-print" role="status" hidden></div><section id="homNay" aria-label="Hôm nay học gì"></section>' +
      '<div class="editorial-hero gioi-thieu" style="grid-template-columns:1fr;"><div>' + (web.nhan ? '<div class="eyebrow">' + trongDong(web.nhan) + '</div>' : '') +
      '<h1>' + trongDong(web.tieuDe || web.ten) + '</h1>' + (web.gioiThieu ? '<p>' + trongDong(web.gioiThieu) + '</p>' : '') + '</div></div>' +
      '<div id="daiLich"></div><div id="daiDauVao" class="no-print"></div>' +
      '<div class="mon-grid">' + cacMon.map((x) => {
        if (!x.mon || x.loi.length) return '<div class="mon-card"><h2>' + thoat(x.ma) + '</h2><div class="bao-loi">' + H.veLoi(x.loi) + '</div></div>';
        return '<a class="mon-card" href="#' + x.ma + '"><div class="mon-dau"><div class="brand-mark">' + thoat(x.mon.kiHieu) + '</div><h2>' + trongDong(x.mon.tenNgan) + '</h2></div>' +
          '<p>' + trongDong(x.mon.gioiThieu || x.mon.dongPhu) + '</p><div class="mon-hoc" data-hoc="' + x.ma + '"></div></a>' +
          (!x.nen ? '' : '<a class="mon-card" href="#' + x.ma + '--nen"><div class="mon-dau"><div class="brand-mark">' + thoat(x.mon.kiHieu) + '</div><h2>' + trongDong(x.mon.tenNen) + '</h2></div>' +
            '<p>' + trongDong(x.mon.gioiThieuNen || 'Học lại từ gốc, mỗi bài một ý, có câu luyện kèm gợi ý.') + '</p><div class="mon-hoc" data-hoc-nen="' + x.ma + '">' + veTienDoMon(x.nen, docTt(x.ma).nen) + '</div></a>');
      }).join('') + '</div>';
    lenDau();
    Hoc.trangChu($('homNay'));
    veNhacSaoLuu();
    K.layLich().then((t) => { if (t && t.ki.length && luot === luotMo && $('daiLich')) $('daiLich').innerHTML = L.veDai(t, L.homNay()); }).catch(() => { /* chưa tải được thì bỏ dòng lịch thi */ });
    if ($('daiDauVao')) {
      const dv = S.docBang('ontap.dau-vao');
      const nop = Object.values(dv).filter((x) => x.daNop).length;
      $('daiDauVao').innerHTML = '<a class="lt-dai" href="#hoc/dau-vao"><span class="lt-dai-ten">Bài đầu vào</span><span class="lt-dai-chu">' +
        (nop >= 4 ? 'Đã xong 4/4 phần · Xem lại danh sách đã vững và đang hổng' : nop ? 'Đã nộp ' + nop + '/4 phần · Làm tiếp để biết lỗ hổng' : '4 phần ngắn để biết nên bắt đầu từ đâu (bỏ qua cũng học được)') +
        '</span><span aria-hidden="true">→</span></a>';
    }
    cacMon.filter((x) => x.mon && !x.loi.length).forEach((x) => K.layCamNang(x.ma, x.mon.fileCn).catch(() => null).then((cn) => {
      const o = luot === luotMo && app.querySelector('[data-hoc="' + x.ma + '"]');
      if (!o) return;
      const lt = cn && cn.loTrinh, tt = docTt(x.ma);
      if (!lt || !lt.bai.length) { o.innerHTML = '<div class="mon-so"><span>Phần kiến thức sẽ có ở đây</span></div>'; return; }
      o.innerHTML = veTienDoMon(lt, tt);
    }));
  }
  // Số bài và bài học tiếp, trên thẻ môn ở trang chủ
  function veTienDoMon(lt, tt) {
    const xong = H.demHoc(lt.bai, tt.hoc), tiep = baiTiep(lt, tt), dem = lt.chang.filter((c) => c.chuong).length;
    return '<div class="mon-so"><span>' + (dem ? '<strong>' + dem + '</strong> chặng · ' : '') + '<strong>' + lt.bai.length + '</strong> bài</span><span>Đã học <strong>' + xong + '/' + lt.bai.length + '</strong></span></div>' + H.veThanh(xong, lt.bai.length) +
        '<div class="mon-tiep">' + (xong === lt.bai.length ? 'Đã học hết lộ trình' : (xong || tt.bai ? 'Học tiếp: ' : 'Bắt đầu: ') + H.tenBai(tiep)) + '</div>';
  }

  // -----------------------------------------------------------------------
  // LỊCH THI & ĐỊNH HƯỚNG
  // -----------------------------------------------------------------------
  async function veTrangLich(ma, luot) {
    document.body.classList.remove('co-thanh-duoi');
    document.title = 'Lịch thi · ' + web.ten;
    veDauTrang();
    app.innerHTML = '<div class="editorial-card trong"><p>Đang mở...</p></div>';
    let t;
    try { t = await K.layLich(); } catch (e) { if (luot === luotMo) veHong('Chưa tải được lịch thi', [{ chu: loiMang(e) }]); return; }
    if (luot !== luotMo) return;
    if (!t) { veHong('Chưa có lịch thi', [{ chu: 'Không thấy file du-lieu/lich-thi.txt.' }]); return; }
    const tich = L.docTich(), nay = L.homNay(), k = t.ki.find((x) => x.ma === ma);
    const loi = t.loi.length ? '<div class="bao-loi" style="margin-bottom:22px;"><strong>File lich-thi.txt có chỗ cần sửa:</strong>' + H.veLoi(t.loi) + '</div>' : '';
    if (k) { lichMo = { k, tich }; document.title = k.ten.replace(/\/\//g, '') + ' · ' + web.ten; }
    app.innerHTML = loi + (k ? '<a class="ve-lo-trinh" href="#lich-thi">← Tất cả các mốc</a>' + L.veKi(t, k, tich, nay, (m) => { const x = cacMon.find((y) => y.ma === m); return x && x.mon ? x.mon.tenNgan : null; }, (chu) => H.veNoiDung(chu, { lopBang: 'compare-table' })) : L.veTong(t, tich, nay));
    lenDau();
  }

  // -----------------------------------------------------------------------
  // CÁC TAB CỦA MỘT MÔN
  // -----------------------------------------------------------------------
  const deDangMo = () => C.ds.get(C.tt.deHienTai);
  const deHong = (x) => !x || !x.de || x.loi.length > 0;
  // Tờ đang làm: một đề, hoặc đề ôn câu sai. Đề ôn chỉ giữ trong lúc mở trang, không lẫn vào điểm của các đề.
  const onSai = () => (C.tab === 'drill' ? C.onSai : null);
  const deNay = () => { const o = onSai(); return o ? { de: o.de, loi: [] } : deDangMo(); };
  const stNay = () => { const o = onSai(); return o ? o.st : ttDe(C.tt.deHienTai); };
  const cheDoNay = () => { const o = onSai(); return o ? o.cheDo : C.tt.cheDo; };
  const daMo = (st, pi, ci) => !!(st.mo[pi] || {})[ci];
  const ctx = () => {
    const st = stNay(), cheDo = cheDoNay();
    return {
      tl: st.tl, cheDo, khoa: st.daCham, khoaKhiMo: !!onSai(), hinh: H.taoHinh(C.hinh),
      mo: (pi, ci) => st.daCham || (cheDo === 'practice' && daMo(st, pi, ci)),
      gach: (pi, ci, i) => !!(((st.gach || {})[pi] || {})[ci] || {})[i]
    };
  };
  async function veTab() {
    document.body.classList.toggle('co-thanh-duoi', laDe(C.tab) && C.ds.size > 0);
    C.daVe = false;
    const c = C;
    if (C.tab === 'exam') await veTrangDe();
    else if (laHoc(C.tab)) await veTrangHoc();
    else if (C.tab === 'tips') await veTrangMeo();
    else if (C.tab === 'drill') await veTrangOnSai();
    else await veTrangCauSai();
    if (C !== c) return;
    if (!laHoc(C.tab) && C.tab !== 'drill' && C.tt.cheDo === 'mock' && C.ds.size) chayDongHo(); else dungDongHo(); // ôn kiến thức, ôn câu sai thì đồng hồ thi thử nghỉ
  }

  // ---- Phần 1: ôn kiến thức theo lộ trình ----
  const loiCamNang = (cn, ten) => (cn.loi.length ? '<div class="bao-loi" style="margin-bottom:22px;"><strong>File ' + ten + ' có chỗ cần sửa:</strong>' + H.veLoi(cn.loi) + '</div>' : '');
  const bangCongThuc = ma => '<a class="btn btn-sm no-print" href="#hoc/cong-thuc/' + ma + '">Bảng công thức</a>';
  async function veTrangHoc() {
    const c = C, { lt, tt } = dangHoc(), bai = c.baiMo, nen = c.tab === 'nen';
    if (!lt && nen) { app.innerHTML = '<div class="editorial-card trong"><h2>Phần này chưa có bài</h2><p>Các bài học từ gốc sẽ hiện ở đây khi được đưa lên.</p><a class="btn" href="#' + c.ma + '">Ôn kiến thức</a></div>'; return; }
    if (!lt) { app.innerHTML = '<div class="editorial-card trong"><h2>Phần kiến thức sẽ có ở đây</h2><p>Khi có file ' + c.mon.fileCn[0] + ', các bài sẽ xếp thành lộ trình ở trang này.</p>' + (c.camNang ? loiCamNang(c.camNang, c.mon.fileCn.length > 1 ? 'kiến thức' : c.mon.fileCn[0]) : '') + '</div>'; return; }
    if (!bai) {
      app.innerHTML = nen ? H.veLoTrinh({ ...lt, dau: [{ ...lt.dau[0], tieuDe: c.mon.tenNen, noiDung: lt.dau[0].noiDung || c.mon.gioiThieuNen }] }, tt.hoc, baiTiep(lt, tt), c.ma, c.mon.tenNen, {})
        : loiCamNang(c.camNang, c.mon.fileCn.length > 1 ? 'kiến thức' : c.mon.fileCn[0]) + H.veLoTrinh(lt, tt.hoc, baiTiep(lt, tt), c.ma, c.mon.tenNgan, { hinh: H.taoHinh(c.hinh) });
      app.querySelector('.the-tien-do').insertAdjacentHTML('beforeend',bangCongThuc(c.ma));
      H.veTex(app);
      return;
    }
    await K.layHinh(c.ma, nen ? N.hinh(bai) : D.hinhCamNang(bai.muc), c.hinh);
    if (C !== c || !laHoc(c.tab) || c.baiMo !== bai) return;
    const nho = window.matchMedia && window.matchMedia('(max-width: 1024px)').matches;
    app.innerHTML = '<div class="exam-layout giao-trinh"><aside class="sidebar-panel no-print"><details class="editorial-card muc-luc"' + (nho ? '' : ' open') + '><summary><span class="scope-card-title" style="margin-bottom:0;">Lộ trình</span><span class="ml-dang">Bài ' + (bai.vt + 1) + '/' + lt.bai.length + '</span></summary><div id="danBai"></div></details></aside>' +
      '<div id="oBai"></div></div>';
    veBai();
  }
  // Vẽ bài đang mở; daVe = true thì chỉ cập nhật cột bên và nút cuối bài
  function veBai(daVe) {
    const c = C, { lt, tt } = dangHoc(), bai = c.baiMo;
    $('danBai').innerHTML = H.veThanh(H.demHoc(lt.bai, tt.hoc), lt.bai.length) + '<a class="ve-lo-trinh" href="' + H.linkLt(lt, c.ma) + '">← Xem cả lộ trình</a>' + H.veDanBai(lt, bai, tt.hoc, c.ma);
    const moi = H.veBaiHoc(lt, bai, tt.hoc, c.ma, { hinh: H.taoHinh(c.hinh), than: c.tab === 'nen' ? (daVe ? ' ' : N.veBai(bai, ctxNen())) : '' });
    if (daVe) { const t = document.createElement('div'); t.innerHTML = moi; app.querySelector('.cuoi-bai').replaceWith(t.querySelector('.cuoi-bai')); } else { $('oBai').innerHTML = moi; ganChe($('oBai')); }
    H.veTex(app);
    if (!daVe) Nhanh.gan($('oBai'), bai.muc, Hoc.khoa(c.ma,c.tab === 'nen',bai),H.taoHinh(c.hinh));
    if (!daVe) VideoHoc.gan($('oBai'), Hoc.khoa(c.ma, c.tab === 'nen', bai));
    if (!daVe) GhiNho.gan($('oBai'), bai, Hoc.khoa(c.ma,c.tab === 'nen',bai));
    if (!daVe) GhiChu.gan($('oBai'), bai, c.ma, Hoc.khoa(c.ma,c.tab === 'nen',bai));
    if (!daVe) $('oBai').querySelector('.thanh-bai').insertAdjacentHTML('beforeend',bangCongThuc(c.ma));
    Hoc.nhacOn($('oBai'), Hoc.khoa(c.ma, c.tab === 'nen', bai), tt.hoc[bai.khoa]);
    const huy = $(c.tab === 'nen' ? 'demNenBadge' : 'demHocBadge');
    if (huy) huy.textContent = H.demHoc(lt.bai, tt.hoc) + '/' + lt.bai.length;
    const cot = app.querySelector('.giao-trinh .sidebar-panel'), dang = cot && cot.querySelector('.bai-dong.dang');
    if (dang && cot.scrollHeight > cot.clientHeight + 4) cot.scrollTop = Math.max(0, dang.offsetTop - cot.offsetTop - cot.clientHeight / 2);
  }
  function ghiHoc(co) {
    const b = C.baiMo, { tt } = dangHoc();
    if (co) { tt.hoc[b.khoa] ||= Date.now(); DongHoHoc.ghiNgay(); }
    else {
      delete tt.hoc[b.khoa];
      S.ghiBang('ontap.on-lai', Hoc.khoa(C.ma, C.tab === 'nen', b), null);
    }
    luu();
  }

  // Học lại từ gốc: chỗ N.nghe lấy bài đang mở và nơi lưu bài làm
  function ctxNen() {
    const { lt, tt } = dangHoc(), bai = C.baiMo, hinh = H.taoHinh(C.hinh), chang = lt.chang[bai.chang];
    return {
      bai, lam: (tt.lam[bai.khoa] = tt.lam[bai.khoa] || {}), nd: (chu) => H.veNoiDung(chu, { lopBang: 'compare-table', hinh }), xong: (o) => { luu(); if (o) { H.veTex(o); if (o.querySelector('.nen-bao')) DongHoHoc.ghiNgay(); } },
      linkBai: (nhan) => { const b = chang.bai.find((x) => x.nhan === nhan && x !== bai); return b ? H.linkBai(lt, C.ma, b) : ''; }
    };
  }

  // ---- Che công thức để tự nhớ lại ----
  // Che công thức cần nhớ trong phần lý thuyết, để nguyên kí hiệu đơn (x, m), ví dụ, bài tập, gợi ý và lời giải
  const QUAN_HE = /[=<>]|\\(?:approx|leq?|geq?|leqslant|geqslant|neq?|equiv|sim|Leftrightarrow|Rightarrow|iff|perp|parallel)(?![a-zA-Z])/;
  const KI_HIEU = /^[+\-\\]*[a-zA-Z0-9]+(?:_\{?\w+\}?)?'*$/; // x, x_0, +\infty, 2
  function nenChe(n) {
    if (n.closest('.vi-du, .xem-giai, h1, h2, h3, summary, a, button, .trick-formula, .cuoi-bai, .bai-ke')) return false;
    const phan = n.closest('.nen-phan');
    if (phan ? !/^nen-(canNho|viSao)$/.test(phan.id) : n.closest('.nen-dau')) return false;
    const tex = n.dataset.tex, o = n.closest('td');
    return n.classList.contains('tex-khoi') || QUAN_HE.test(tex) || /\\(?:d?frac|sqrt|int|sum|lim)(?![a-zA-Z])/.test(tex) || (!!o && !!o.previousElementSibling && !KI_HIEU.test(tex));
  }
  const dangChe = () => { try { return localStorage.getItem(S.CHE) === '1'; } catch (e) { return false; } };
  const vungChe = () => app.querySelector('[data-che]');
  const oChe = (v) => [...v.querySelectorAll('.ct-che')];
  function ganChe(vung) {
    const ds = [...vung.querySelectorAll('.trick-formula'), ...[...vung.querySelectorAll('.tex')].filter(nenChe)];
    vung.toggleAttribute('data-che', ds.length > 1);
    if (ds.length < 2) return;
    ds.forEach((n) => n.classList.add('ct-che'));
    const thanh = document.createElement('div'), truoc = vung.querySelector('.editorial-card, .tricks-grid, .compare-table-wrap');
    thanh.className = 'thanh-che no-print'; thanh.id = 'thanhChe';
    let cho = truoc; while (cho && cho.parentElement !== vung) cho = cho.parentElement;
    vung.insertBefore(thanh, cho || vung.firstChild);
    datChe(vung, dangChe());
  }
  function datChe(vung, bat) {
    vung.classList.toggle('dang-che', bat);
    oChe(vung).forEach((n) => { n.classList.remove('da-lat'); if (bat) { n.tabIndex = 0; n.setAttribute('role', 'button'); } else { n.removeAttribute('tabindex'); n.removeAttribute('role'); n.removeAttribute('aria-label'); } });
    veChe(vung);
  }
  function veChe(vung) {
    const ds = oChe(vung), lat = ds.filter((n) => n.classList.contains('da-lat')).length, bat = vung.classList.contains('dang-che');
    if (bat) ds.forEach((n) => { if (n.classList.contains('da-lat')) n.removeAttribute('aria-label'); else n.setAttribute('aria-label', 'Công thức đang che, bấm để xem'); });
    $('thanhChe').innerHTML = '<button type="button" class="btn btn-sm' + (bat ? ' btn-primary' : '') + '" data-v="che" aria-pressed="' + bat + '">' + (bat ? 'Bỏ che' : 'Che ' + ds.length + ' công thức') + '</button>' +
      (bat ? '<span class="che-chu" role="status">Đã xem <strong>' + lat + '/' + ds.length + '</strong></span><span class="che-chu">Nhớ lại trước, rồi bấm vào ô mờ để so.</span>' + (lat ? '<button type="button" class="btn btn-sm" data-v="che-lai">Che lại từ đầu</button>' : '')
        : '<span class="che-chu">Để tự nhớ lại, rồi bấm từng ô để so. Phím tắt <kbd>H</kbd></span>');
  }
  function doiChe() {
    const v = vungChe(), bat = v && !v.classList.contains('dang-che');
    if (!v) return;
    try { localStorage.setItem(S.CHE, bat ? '1' : '0'); } catch (e) { /* trình duyệt chặn lưu */ }
    datChe(v, bat);
  }
  function latChe(n) { n.classList.toggle('da-lat'); veChe(vungChe()); }

  // ---- Cẩm nang ngắn của phần làm đề ----
  async function veTrangMeo() {
    const c = C, cn = c.meo;
    if (!cn) { app.innerHTML = '<div class="editorial-card trong"><h2>Phần này chưa có cẩm nang làm đề</h2><a class="btn" href="#' + c.ma + '">Ôn kiến thức</a></div>'; return; }
    await K.layHinh(c.ma, D.hinhCamNang(cn.muc), c.hinh);
    if (C !== c || c.tab !== 'tips') return;
    app.innerHTML = loiCamNang(cn, 'meo-lam-de.txt') + '<div id="oMeo">' + H.veCamNang(cn.muc, { hinh: H.taoHinh(c.hinh) }) + '</div>';
    ganChe($('oMeo'));
    H.veTex(app);
  }

  // ---- Phần 2: phòng luyện đề ----
  async function veTrangDe() {
    const so = C.tt.deHienTai, x = deDangMo(), c = C;
    if (!C.ds.size) {
      app.innerHTML = '<div class="editorial-card trong"><h2>Phần làm đề của môn này sẽ có sau</h2><p>Bây giờ cứ ôn kiến thức theo lộ trình trước. Khi có đề, đề sẽ tự hiện ở đây.</p><a class="btn btn-primary" href="#' + c.ma + '">Ôn kiến thức</a></div>';
      return;
    }
    if (!deHong(x)) await K.layHinh(c.ma, D.hinhTrongDe(x.de), c.hinh);
    if (C !== c || c.tab !== 'exam' || c.tt.deHienTai !== so) return;
    cauDangTro = null;
    const phut = deHong(x) ? C.mon.phut : x.de.phut || C.mon.phut;
    const nho = window.matchMedia && window.matchMedia('(max-width: 1024px)').matches;
    const mock = C.tt.cheDo === 'mock';
    app.innerHTML =
      '<div class="exam-layout"><aside class="sidebar-panel no-print">' +
        '<div class="editorial-card" style="padding:18px;"><div class="scope-card-title">Chế độ rèn luyện</div>' +
          '<div class="mode-switch"><button type="button" class="mode-btn' + (mock ? '' : ' active') + '" data-v="chedo" data-gt="practice" aria-pressed="' + !mock + '">Luyện tức thì</button><button type="button" class="mode-btn' + (mock ? ' active' : '') + '" data-v="chedo" data-gt="mock" aria-pressed="' + mock + '">Thi thử ' + phut + 'p</button></div>' +
          '<div' + (mock ? '' : ' hidden') + ' style="margin-top:14px; padding-top:12px; border-top:1px solid var(--line);"><div style="display:flex; justify-content:space-between; align-items:center;"><span style="font-size:12px; color:var(--mute);">Thời gian còn lại</span><button type="button" class="btn btn-sm" data-v="datlai">Đặt lại ' + phut + ':00</button></div><div class="timer-display" data-giay></div></div>' +
          '<div style="margin-top:14px; display:flex; gap:8px; flex-wrap:wrap;" id="oNutCham"></div>' +
          '<div style="margin-top:10px; font-size:11.5px; color:var(--mute);">Phím tắt: <kbd>A</kbd><kbd>B</kbd><kbd>C</kbd><kbd>D</kbd> chọn nhanh câu đang trỏ • <kbd>[</kbd> <kbd>]</kbd> chuyển đề. Bấm ✕ hoặc chuột phải để gạch bỏ phương án.</div></div>' +
        '<div class="editorial-card" style="padding:18px;"><div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;"><div class="scope-card-title" style="margin-bottom:0;" id="tenBangDe"></div><span style="font-family:var(--mono); font-size:11px; color:var(--mute);" id="avgScoreText"></span></div><div class="exam-grid-10" id="examGrid10"></div></div>' +
        (deHong(x) ? '' : '<details class="editorial-card" style="padding:18px;"' + (nho ? '' : ' open') + '><summary><span class="scope-card-title" style="margin-bottom:0;">Bản đồ câu hỏi (' + soCau(x.de) + ' câu)</span><span style="font-family:var(--mono); font-size:11px; color:var(--sec);" data-tien-do></span></summary><div id="banDo"></div></details>') +
      '</aside><div><div id="scoreResultMount"></div>' + (deHong(x) ? veDeHong(so, x) : H.veDe(x.de, so, C.mon, ctx())) + '</div></div>' +
      (deHong(x) ? '' : '<div class="thanh-duoi no-print"><span data-tien-do></span><span data-giay' + (mock ? '' : ' hidden') + '></span><button type="button" class="btn btn-primary btn-sm" data-v="cham">Chấm điểm</button></div>');
    C.daVe = true;
    veNutCham(); veBangDe(); veGiay();
    if (!deHong(x)) { veBanDo(); veDiem(); H.veTex(app); }
  }
  const soCau = (de) => de.phan.reduce((s, p) => s + p.cau.length, 0);

  function veDeHong(so, x) {
    if (!x) return '<div class="editorial-card trong"><h2>Không có đề số ' + so + '</h2><p>Chọn một đề khác trong bảng đề.</p></div>';
    return '<div class="editorial-card"><h2>Đề ' + H.hai(so) + ' cần sửa trước khi làm được</h2><p style="color:var(--sec); font-size:14px; margin-bottom:14px;">File ' + K.tenDe(so) + ' có chỗ chưa đúng mẫu. Các đề khác vẫn làm bình thường.</p><div class="bao-loi">' + H.veLoi(x.loi) + '</div></div>';
  }

  function veNutCham(hoi) {
    const o = $('oNutCham'), x = deNay(), da = stNay().daCham;
    if (!o) return;
    if (deHong(x)) { o.innerHTML = ''; return; }
    o.innerHTML = hoi
      ? '<div class="inline-confirm"><span>Xóa bài đang làm?</span><button type="button" class="btn btn-sm btn-primary" data-v="lamlai-co">Xóa</button><button type="button" class="btn btn-sm" data-v="lamlai-khong">Hủy</button></div>'
      : '<button type="button" class="btn btn-primary" style="flex:1; justify-content:center;" data-v="cham"' + (da ? ' disabled' : '') + '>' + (da ? 'Đã chấm đề này' : 'Chấm điểm đề này') + '</button><button type="button" class="btn" data-v="lamlai" title="Làm lại đề này từ đầu">Làm lại</button>';
    document.querySelectorAll('.thanh-duoi [data-v="cham"]').forEach((b) => { b.hidden = da; });
  }

  function veBangDe() {
    const o = $('examGrid10');
    if (!o) return;
    const so = [...C.ds.keys()].sort((a, b) => a - b);
    const ma = so.map((n) => (C.ds.get(n).de || {}).ma).filter(Boolean);
    $('tenBangDe').textContent = 'Hệ thống ' + so.length + ' đề' + (ma.length > 1 && ma.length === so.length ? ' (' + ma[0] + '–' + ma[ma.length - 1] + ')' : '');
    const k = thongKe(C.tt);
    $('avgScoreText').textContent = k.xong ? 'TB: ' + H.soVn(k.tb) + 'đ' : 'TB: --';
    o.innerHTML = so.map((n) => {
      const x = C.ds.get(n), t = C.tt.de[n], hong = deHong(x);
      let lop = 'exam-pill' + (n === C.tt.deHienTai ? ' current' : '');
      if (coDiem(t)) lop += t.diemCao / ((x.de && x.de.tongDiem) || 10) >= 0.9 ? ' done-high' : ' done-mid';
      if (hong) lop += ' hong';
      const goi = 'Đề ' + n + (hong ? ' (file cần sửa)' : coDiem(t) ? ' · Cao nhất: ' + H.soVn(t.diemCao) + 'đ' : x.de.ma ? ' (Mã ' + x.de.ma + ')' : '');
      return '<button type="button" class="' + lop + '" title="' + D.thoatThuocTinh(goi) + '" aria-label="' + D.thoatThuocTinh(goi) + '" data-v="chonde" data-so="' + n + '">' + H.hai(n) + (hong ? '!' : '') + '</button>';
    }).join('');
  }

  // Câu đã trả lời đủ chưa
  function daLam(p, c, v) {
    if (p.loai === 'tn') return v !== undefined;
    if (p.loai === 'ds') return !!v && Object.keys(v).length === c.y.length;
    if (p.loai === 'tln') return !!String(v || '').trim();
    return !!(v && String(v.chu || '').trim());
  }
  function veBanDo() {
    const x = deNay(), st = stNay(), cx = ctx();
    let xong = 0;
    const COT = { tn: 6, ds: 4, tln: 6, tl: 4 };
    const html = x.de.phan.map((p, pi) => {
      const o = p.cau.map((c, ci) => {
        const v = (st.tl[pi] || {})[ci], du = daLam(p, c, v);
        if (du) xong++;
        let lop = 'q-dot';
        if (cx.mo(pi, ci) && p.loai !== 'tl') lop += D.chamCau(p, c, v).dung ? ' right' : ' wrong';
        else if (du || (p.loai === 'ds' && v && Object.keys(v).length)) lop += ' answered';
        return '<button type="button" class="' + lop + '" data-v="toicau" data-p="' + pi + '" data-c="' + ci + '" aria-label="Tới câu ' + c.so + ' phần ' + p.so + '">' + (p.loai === 'ds' ? p.so + '.' : '') + c.so + '</button>';
      }).join('');
      const ten = { tn: 'TN', ds: 'Đúng/Sai', tln: 'Trả lời ngắn', tl: 'Tự luận' }[p.loai];
      return '<div style="font-size:11px; color:var(--mute); margin:' + (pi ? '10px 0 6px' : '0 0 6px') + ';">Phần ' + p.so + ' · ' + p.cau.length + ' câu ' + ten + ' (' + H.soVn(p.diem) + 'đ)</div><div class="q-palette" style="grid-template-columns:repeat(' + COT[p.loai] + ', 1fr);">' + o + '</div>';
    }).join('');
    $('banDo').innerHTML = html;
    document.querySelectorAll('[data-tien-do]').forEach((n) => { n.textContent = xong + '/' + soCau(x.de); });
  }

  function veDiem() {
    if (onSai()) { veKetQuaOn(); return; }
    const o = $('scoreResultMount'), st = ttDe(C.tt.deHienTai), de = deDangMo().de;
    if (!st.daCham) { o.innerHTML = ''; return; }
    const r = D.chamDe(de, st.tl);
    const chua = de.phan.some((p, pi) => p.loai === 'tl' && p.cau.some((c, ci) => !String((((st.tl[pi] || {})[ci]) || {}).diem || '').trim()));
    const ti = r.tong / (r.toiDa || 10);
    o.innerHTML = '<div class="score-banner no-print"><div><div class="eyebrow" style="margin-bottom:4px;">Kết quả chấm theo Ma trận ' + trongDong(C.mon.tenNgan) + ' (' + (de.phut || C.mon.phut) + ' phút)</div>' +
      '<div style="font-size:14.5px; font-weight:600;">' + r.phan.map((p) => 'Phần ' + p.so + ': ' + (p.loai === 'ds' ? p.soY + '/' + p.tongY + ' ý' : p.loai === 'tl' ? 'tự chấm' : p.soDung + '/' + p.soCau) + ' (' + H.soVn(p.diem) + '/' + H.soVn(p.toiDa, 1) + 'đ)').join(' · ') + '</div>' +
      r.phan.filter((p) => p.loai === 'ds').map((p) => '<div style="font-size:12px; color:var(--mute); margin-top:3px; font-family:var(--mono);">' + p.cau.map((k, i) => 'Câu ' + de.phan.find((q) => q.so === p.so).cau[i].so + ': ' + k.soDung + '/' + de.phan.find((q) => q.so === p.so).cau[i].y.length + ' (+' + H.soVn(k.diem) + 'đ)').join(' · ') + '</div>').join('') +
      (chua ? '<div style="font-size:12.8px; color:var(--amber); margin-top:5px;">Phần tự luận chưa tự chấm nên chưa cộng vào tổng. So bài với đáp án rồi ghi điểm dưới mỗi câu.</div>' : '') +
      '</div><div style="text-align:right;"><div class="score-big">' + H.soVn(r.tong) + ' <span style="font-size:18px; color:var(--mute); font-weight:400;">/ ' + H.soVn(r.toiDa) + '</span></div><div style="font-size:12px; color:var(--sec); margin-top:4px;">' +
      (ti >= 0.9 ? 'Đỉnh cao! Bạn đủ sức cân mọi đề đánh đố của cô.' : ti >= 0.75 ? 'Rất chắc tay! Xem kĩ Mẹo giải vượt trội ở các câu sai để bứt lên 9,5+.' : 'Mở ngay ' + (C.meo ? 'Cẩm Nang và ' : '') + 'Sổ Tay Câu Sai để khóa chặt công thức nhé!') + '</div></div></div>';
  }

  // Vẽ lại một câu, giữ nguyên phần còn lại của trang
  function veLaiCau(pi, ci) {
    const x = deNay(), o = app.querySelector('[data-o="' + pi + '-' + ci + '"]');
    const dang = document.activeElement, giu = dang && o.contains(dang) && dang.dataset ? { v: dang.dataset.v, i: dang.dataset.i, gt: dang.dataset.gt, nhap: dang.dataset.nhap } : null;
    o.innerHTML = H.veCau(x.de.phan[pi], pi, x.de.phan[pi].cau[ci], ci, ctx());
    if (giu) {
      const s = giu.nhap ? '[data-nhap="' + giu.nhap + '"]' : '[data-v="' + giu.v + '"]' + (giu.i ? '[data-i="' + giu.i + '"]' : '') + (giu.gt ? '[data-gt="' + giu.gt + '"]' : '');
      const n = o.querySelector(s);
      if (n) n.focus({ preventScroll: true });
    }
    H.veTex(o); veBanDo(); capNhatHuyHieu();
    if (onSai()) veKetQuaOn();
  }

  // ---- Làm bài ----
  const ghi = (st, pi, ci, v) => { (st.tl[pi] = st.tl[pi] || {})[ci] = v; };
  function ghiCauSai(so, pi, ci) {
    const x = C.ds.get(so), p = x.de.phan[pi], c = p.cau[ci], st = ttDe(so), v = (st.tl[pi] || {})[ci];
    ThongKeHoc.luyen(C.ma,[so,pi,ci].join('-'));
    if (p.loai === 'tl' || D.chamCau(p, c, v).dung) return;
    C.tt.sai[so + '-' + pi + '-' + ci] = { luc: Date.now(), v: v === undefined ? null : JSON.parse(JSON.stringify(v)) };
  }
  function moLoiGiai(pi, ci) {
    DongHoHoc.ghiNgay();
    const st = stNay(), truoc = daMo(st, pi, ci);
    (st.mo[pi] = st.mo[pi] || {})[ci] = true;
    if (!onSai()) ghiCauSai(C.tt.deHienTai, pi, ci); else if (!truoc) ghiKetQuaOn(pi, ci);
  }
  // Đề ôn câu sai: mở lời giải rồi thì câu đó khóa, để câu được gỡ khỏi sổ tay là câu tự làm đúng
  const khoaCau = (st, pi, ci) => st.daCham || (!!onSai() && cheDoNay() === 'practice' && daMo(st, pi, ci));
  function chon(pi, ci, i) {
    const st = stNay();
    if (khoaCau(st, pi, ci)) return;
    if (((st.gach || {})[pi] || {})[ci]) delete st.gach[pi][ci][i];
    ghi(st, pi, ci, i);
    if (cheDoNay() === 'practice') moLoiGiai(pi, ci);
    luu(); veLaiCau(pi, ci);
  }
  // Gạch bỏ một phương án để loại trừ; bấm lần nữa thì bỏ gạch
  function gach(pi, ci, i) {
    const st = stNay();
    if (ctx().mo(pi, ci)) return;
    st.gach = st.gach || {};
    const p = (st.gach[pi] = st.gach[pi] || {}), o = (p[ci] = p[ci] || {});
    if (o[i]) delete o[i];
    else { o[i] = true; if ((st.tl[pi] || {})[ci] === i) delete st.tl[pi][ci]; }
    luu(); veLaiCau(pi, ci);
  }
  function chonDungSai(pi, ci, i, gt) {
    const st = stNay(), c = deNay().de.phan[pi].cau[ci];
    if (khoaCau(st, pi, ci)) return;
    const y = { ...((st.tl[pi] || {})[ci] || {}) };
    y[i] = gt;
    ghi(st, pi, ci, y);
    if (cheDoNay() === 'practice' && Object.keys(y).length === c.y.length) moLoiGiai(pi, ci);
    luu(); veLaiCau(pi, ci);
  }
  function cham() {
    DongHoHoc.ghiNgay();
    const on = onSai();
    if (on) {
      if (on.st.daCham) return;
      on.de.phan.forEach((p, pi) => p.cau.forEach((c, ci) => { if (!daMo(on.st, pi, ci)) ghiKetQuaOn(pi, ci); }));
      on.st.daCham = true;
      luu(); veTab().then(lenDau); capNhatHuyHieu();
      return;
    }
    const so = C.tt.deHienTai, x = deDangMo(), st = ttDe(so);
    if (st.daCham || deHong(x)) return;
    st.daCham = true; st.conLai = null;
    x.de.phan.forEach((p, pi) => p.cau.forEach((c, ci) => ghiCauSai(so, pi, ci)));
    capNhatDiem(so);
    dungDongHo(); luu(); veTab().then(lenDau); capNhatHuyHieu();
  }
  function capNhatDiem(so) {
    const st = ttDe(so);
    st.diemCuoi = D.chamDe(C.ds.get(so).de, st.tl).tong;
    if (!coDiem(st) || st.diemCuoi > st.diemCao) st.diemCao = st.diemCuoi;
  }
  function lamLai() {
    const on = onSai();
    if (on) { on.st = deMoi(); on.daGo = new Set(); veTab().then(lenDau); return; }
    const so = C.tt.deHienTai;
    C.tt.de[so] = deMoi((C.tt.de[so] || {}).diemCao);
    luu(); veTab().then(lenDau);
  }

  // ---- Đồng hồ thi thử: chỉ chạy khi trang đang mở, tải lại trang không mất giờ ----
  const tongGiay = () => ((deDangMo() && deDangMo().de && deDangMo().de.phut) || C.mon.phut) * 60;
  function veGiay() {
    const st = ttDe(C.tt.deHienTai), g = Math.ceil(st.conLai === null || st.conLai === undefined ? tongGiay() : st.conLai);
    document.querySelectorAll('[data-giay]').forEach((n) => { n.textContent = H.hai(Math.floor(g / 60)) + ':' + H.hai(g % 60); n.style.color = g < 300 ? 'var(--err)' : 'var(--ink)'; });
  }
  function dungDongHo() { if (dongHo) { clearInterval(dongHo); dongHo = null; } }
  function chayDongHo() {
    dungDongHo();
    if (deHong(deDangMo()) || ttDe(C.tt.deHienTai).daCham) { veGiay(); return; }
    lucTruoc = Date.now();
    dongHo = setInterval(() => {
      const st = ttDe(C.tt.deHienTai), nay = Date.now();
      if (st.conLai === null || st.conLai === undefined) st.conLai = tongGiay();
      st.conLai -= Math.min(90, Math.max(0, (nay - lucTruoc) / 1000)); // máy ngủ lâu không tính hết giờ
      lucTruoc = nay;
      if (st.conLai <= 0) { st.conLai = 0; if (C.tab !== 'exam') C.tab = 'exam'; cham(); veDauTrang(); return; }
      if (++demGiay % 5 === 0) luu();
      veGiay();
    }, 1000);
  }

  // ---- Sổ tay câu sai ----
  const LOAI_SAI = { tn: 'Trắc nghiệm', ds: 'Đúng/Sai', tln: 'Trả lời ngắn' };
  // Các câu trong sổ tay còn tìm thấy trong đề, câu mới sai lên trước
  // Câu hỏi nhanh làm sai của môn đang mở, cả phần học từ gốc lẫn lộ trình chính
  const nhanhSai = () => Nhanh.dsSai([C.nen, C.lt].filter(Boolean).flatMap((lt) => lt.bai.map((b) => ({ ma: C.ma, b, id: Hoc.khoa(C.ma, lt === C.nen, b), href: H.linkBai(lt, C.ma, b) }))));
  const dsCauSai = () => Object.entries(C.tt.sai).map(([khoa, x]) => {
      const [so, pi, ci] = khoa.split('-').map(Number), de = C.ds.get(so);
      const p = de && !deHong(de) && de.de.phan[pi], cau = p && p.cau[ci];
      return cau ? { khoa, so, pi, ci, de: de.de, p, c: cau, v: x.v === null ? undefined : x.v, luc: x.luc } : null;
    }).concat(nhanhSai().map((x) => ({ khoa: 'nhanh:' + x.khoa, nhanh: x, p: Nhanh.PHAN, c: x.c, v: x.v, luc: x.luc }))).filter(Boolean).sort((a, b) => b.luc - a.luc);
  const locCauSai = () => { const ds = dsCauSai(), loc = ds.filter((x) => x.p.loai === C.locSai); return loc.length ? loc : ds; };

  async function veTrangCauSai() {
    const c = C, tatCa = dsCauSai(), dem = (loai) => tatCa.filter((x) => x.p.loai === loai).length;
    if (!dem(C.locSai)) C.locSai = '';
    const ds = locCauSai(), cacLoai = Object.keys(LOAI_SAI).filter(dem);
    await K.layHinh(c.ma, ds.flatMap((x) => [x.c.nguLieu, x.c.de, x.c.loiGiai, x.c.meo].flatMap((t) => D.timHinh(t))), c.hinh);
    if (C !== c || c.tab !== 'mistakes') return;
    const cx = { hinh: H.taoHinh(C.hinh) };
    app.innerHTML =
      '<div class="editorial-hero" style="margin-bottom:20px;"><div><div class="eyebrow">Rà soát lỗ hổng · Tiến tới 10,0</div><h1>Sổ tay <em>câu làm sai</em> cần khắc cốt ghi tâm.</h1>' +
      '<p>Mọi câu sai khi bạn luyện tập hay chấm đề đều tự lưu tại đây, kèm lời giải chi tiết và <strong>⚡ Mẹo giải vượt trội</strong> để quét sạch sai số trước giờ thi.</p></div>' +
      '<div style="display:flex; gap:8px; justify-content:flex-end; align-items:center; flex-wrap:wrap;" id="clearMistakesWrap">' + (ds.length ? '<button type="button" class="btn btn-primary" data-v="luyensai">Luyện lại ' + ds.length + ' câu này</button><button type="button" class="btn" data-v="xoahet">Xóa sạch sổ tay</button>' : '') + '</div></div>' +
      (cacLoai.length > 1 ? '<div class="loc-sai no-print" role="group" aria-label="Lọc theo loại câu">' + ['', ...cacLoai].map((l) => '<button type="button" class="btn btn-sm' + (C.locSai === l ? ' active' : '') + '" data-v="locsai" data-loai="' + l + '" aria-pressed="' + (C.locSai === l) + '">' + (LOAI_SAI[l] || 'Tất cả') + ' (' + (l ? dem(l) : tatCa.length) + ')</button>').join('') + '</div>' : '') +
      (ds.length ? ds.map((x) => veCauSai(x, cx)).join('') :
        '<div class="editorial-card trong"><h2>Sổ tay đang trống. Phong độ rất sạch!</h2><p>Câu hỏi nhanh và câu trong đề mà bạn làm sai sẽ tự gom về đây kèm lời giải.</p><a class="btn btn-primary" href="#' + C.ma + '--de-' + C.tt.deHienTai + '">Quay lại luyện đề</a></div>');
    H.veTex(app);
  }
  function veCauSai(x, cx) {
    const { p, c, v } = x;
    const sai = (s) => '<span style="color:var(--err); font-weight:600;">' + s + '</span>', dung = (s) => '<span style="color:var(--ok); font-weight:600;">' + s + '</span>';
    let ct = '';
    if (p.loai === 'tn') ct = '<div style="margin-top:8px; font-size:13.5px;">' + sai('Bạn chọn: ' + (v === undefined ? '(Bỏ trống)' : D.CHU[v] + '. ' + trongDong(c.luaChon[v] || ''))) + '<br>' + dung('Đáp án chuẩn: ' + D.CHU[c.dung] + '. ' + trongDong(c.luaChon[c.dung])) + '</div>';
    else if (p.loai === 'ds') {
      const y = v || {}, chu = (b) => (b === true ? 'Đúng' : b === false ? 'Sai' : 'Bỏ trống');
      ct = '<ul style="margin-top:10px; padding-left:18px; font-size:13.5px;">' + c.y.map((it, i) => (y[i] === it.dung ? '' : '<li style="margin-bottom:8px;"><strong>' + 'abcdef'[i] + ')</strong> ' + D.khoi(it.de, cx) + '<br>' + sai('Bạn chọn: ' + chu(y[i])) + ' · ' + dung('Chuẩn: ' + chu(it.dung)) + (it.vi ? '<br><span style="color:var(--sec);">→ ' + D.khoi(it.vi, cx) + '</span>' : '') + '</li>')).join('') + '</ul>';
    } else ct = '<div style="margin-top:8px; font-size:13.5px;">' + sai('Bạn nhập: ' + thoat(v || '(Bỏ trống)')) + ' · ' + dung('Đáp án chuẩn: ' + thoat(c.dapAnChu.replace(/\s*\|\s*/g, ' hoặc '))) + '</div>';
    const bai = x.nhanh && x.nhanh.bai;
    return '<div class="editorial-card" style="margin-bottom:16px;"><div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px;"><div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">' +
      '<span class="cluster-tag" style="margin-bottom:0;">' + (bai ? 'Câu hỏi nhanh' : 'Đề ' + H.hai(x.so) + (x.de.ma ? ' (Mã ' + thoat(x.de.ma) + ')' : '')) + '</span><strong style="font-family:var(--serif); font-size:17px;">' + (bai ? trongDong(bai.b.nhan || bai.b.tieuDe) : 'Phần ' + p.so + ({ ds: ' (Đúng/Sai)', tln: ' (Trả lời ngắn)' }[p.loai] || '')) + ' · Câu ' + c.so + '</strong>' + (c.the[0] ? '<span class="q-tag">' + trongDong(c.the[0]) + '</span>' : '') + '</div>' +
      '<div style="display:flex; gap:6px; flex-wrap:wrap;">' + (bai ? '<a class="btn btn-sm" href="' + bai.href + '">Mở bài học</a>' : '<button type="button" class="btn btn-sm" data-v="molai" data-so="' + x.so + '" data-p="' + x.pi + '" data-c="' + x.ci + '">Mở lại câu này</button>') + '<button type="button" class="btn btn-sm" data-v="xoasai" data-khoa="' + D.thoatThuocTinh(x.khoa) + '">Đã nắm vững (Xóa)</button></div></div>' +
      (c.nguLieu ? '<div class="ngu-lieu">' + D.khoi(c.nguLieu, cx) + '</div>' : '') + '<div class="q-stem">' + D.khoi(c.de, cx) + '</div>' + ct +
      (c.loiGiai ? '<div class="explain-box" style="margin-top:10px;"><strong>Lời giải:</strong> ' + D.khoi(c.loiGiai, cx) + '</div>' : '') + (c.meo ? '<div class="pro-tip-box"><strong>⚡ Mẹo giải vượt trội:</strong> ' + D.khoi(c.meo, cx) + '</div>' : '') + '</div>';
  }

  // ---- Đề ôn câu sai: gom các câu trong sổ tay thành một đề để làm lại ----
  const tron = (ds) => { const a = ds.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const GIOI_THIEU_ON = { tn: 'Chọn một phương án đúng cho mỗi câu.', ds: 'Trong mỗi ý ở mỗi câu, chọn Đúng hoặc Sai.', tln: 'Nhập đáp số cho mỗi câu.' };
  function taoDeOn(ds) {
    const phan = Object.keys(LOAI_SAI).map((loai) => ({ loai, muc: ds.filter((x) => x.p.loai === loai) })).filter((x) => x.muc.length).map(({ loai, muc }, i) => {
      const so = ['I', 'II', 'III'][i];
      const cau = muc.map((x, k) => { const nhan = (x.nhanh ? 'Câu hỏi nhanh · ' + (x.nhanh.bai.b.nhan || x.nhanh.bai.b.tieuDe) : 'Đề ' + H.hai(x.so)) + ' · Câu ' + x.c.so; return { ...x.c, so: k + 1, the: [nhan, ...x.c.the], nguon: x.khoa, nhanh: x.nhanh }; });
      return { so, loai, ten: 'PHẦN ' + so + '. ' + LOAI_SAI[loai], gioiThieu: GIOI_THIEU_ON[loai], diem: +cau.reduce((s, c) => s + c.diem, 0).toFixed(3), cau };
    });
    const n = phan.reduce((s, p) => s + p.cau.length, 0);
    return { ten: 'Đề ôn câu sai', ma: 'ÔN SAI', trongTam: 'Gom ' + n + ' câu từng làm sai trong Sổ Tay Câu Sai', phut: Math.max(5, Math.ceil(n * 1.5)), tongDiem: +phan.reduce((s, p) => s + p.diem, 0).toFixed(3), phan };
  }
  function moDeOn(ds) { C.onSai = { de: taoDeOn(ds), st: deMoi(), cheDo: (C.onSai && C.onSai.cheDo) || 'practice', tuGo: C.onSai ? C.onSai.tuGo : true, daGo: new Set() }; }
  // Làm đúng thì gỡ câu khỏi sổ tay (nếu đang bật), làm sai thì ghi lại lần sai mới
  function ghiKetQuaOn(pi, ci) {
    const on = C.onSai, p = on.de.phan[pi], c = p.cau[ci], v = (on.st.tl[pi] || {})[ci];
    if (c.nhanh) { if (Nhanh.onLai(c.nhanh, v, on.tuGo) && v === c.dung && on.tuGo) on.daGo.add(c.nguon); return; }
    ThongKeHoc.luyen(C.ma,c.nguon,D.chamCau(p,c,v).dung);
    if (!D.chamCau(p, c, v).dung) C.tt.sai[c.nguon] = { luc: Date.now(), v: v === undefined ? null : JSON.parse(JSON.stringify(v)) };
    else if (on.tuGo && C.tt.sai[c.nguon]) { delete C.tt.sai[c.nguon]; on.daGo.add(c.nguon); }
  }
  async function veTrangOnSai() {
    const c = C;
    if (!c.onSai) {
      const ds = dsCauSai();
      if (!ds.length) { app.innerHTML = '<div class="editorial-card trong"><h2>Chưa có câu sai để ôn</h2><p>Câu hỏi nhanh và câu trong đề làm sai sẽ tự gom vào Sổ Tay Câu Sai, rồi luyện lại ở đây.</p><a class="btn btn-primary" href="#' + c.ma + '--de-' + c.tt.deHienTai + '">Làm đề</a></div>'; return; }
      moDeOn(ds);
    }
    const on = c.onSai, het = on.cheDo === 'mock';
    await K.layHinh(c.ma, D.hinhTrongDe(on.de), c.hinh);
    if (C !== c || c.tab !== 'drill' || c.onSai !== on) return;
    cauDangTro = null;
    const nho = window.matchMedia && window.matchMedia('(max-width: 1024px)').matches;
    app.innerHTML =
      '<div class="exam-layout"><aside class="sidebar-panel no-print">' +
        '<div class="editorial-card" style="padding:18px;"><a class="ve-lo-trinh" href="#' + c.ma + '--cau-sai">← Sổ Tay Câu Sai</a><div class="scope-card-title">Ôn câu sai</div>' +
          '<div class="mode-switch"><button type="button" class="mode-btn' + (het ? '' : ' active') + '" data-v="on-chedo" data-gt="practice" aria-pressed="' + !het + '">Luyện tức thì</button><button type="button" class="mode-btn' + (het ? ' active' : '') + '" data-v="on-chedo" data-gt="mock" aria-pressed="' + het + '">Làm hết rồi chấm</button></div>' +
          '<label class="lt-viec on-tu-go"><input type="checkbox" data-tu-go' + (on.tuGo ? ' checked' : '') + '><span>Làm đúng thì gỡ khỏi sổ tay</span></label><div class="che-chu" id="conSai" role="status"></div>' +
          '<div style="margin-top:12px; display:flex; gap:8px; flex-wrap:wrap;" id="oNutCham"></div></div>' +
        '<details class="editorial-card" style="padding:18px;"' + (nho ? '' : ' open') + '><summary><span class="scope-card-title" style="margin-bottom:0;">Bản đồ câu hỏi (' + soCau(on.de) + ' câu)</span><span style="font-family:var(--mono); font-size:11px; color:var(--sec);" data-tien-do></span></summary><div id="banDo"></div></details>' +
      '</aside><div><div id="scoreResultMount"></div>' + H.veDe(on.de, 0, c.mon, ctx()) + '<div id="ketQuaCuoi"></div></div></div>' +
      '<div class="thanh-duoi no-print"><span data-tien-do></span><button type="button" class="btn btn-primary btn-sm" data-v="cham">Chấm điểm</button></div>';
    C.daVe = true;
    veNutCham(); veBanDo(); veKetQuaOn(); H.veTex(app);
  }
  function veKetQuaOn() {
    const on = C.onSai, go = on.daGo.size, con = dsCauSai().length, conChu = con ? 'Sổ tay còn ' + con + ' câu.' : 'Sổ tay không còn câu nào.';
    const xong = on.st.daCham || on.de.phan.every((p, pi) => p.cau.every((c, ci) => ctx().mo(pi, ci)));
    // Chấm cả đề thì trang cuộn lên đầu, làm từng câu thì người học đang ở cuối tờ đề
    const o = $(on.st.daCham ? 'scoreResultMount' : 'ketQuaCuoi');
    $('conSai').textContent = (go ? 'Đã gỡ ' + go + ' câu. ' : '') + conChu;
    $('scoreResultMount').innerHTML = $('ketQuaCuoi').innerHTML = '';
    if (!xong) return;
    const r = D.chamDe(on.de, on.st.tl), dung = r.phan.reduce((s, p) => s + p.soDung, 0);
    o.innerHTML = '<div class="score-banner no-print" role="status"><div><div class="eyebrow" style="margin-bottom:4px;">' + 'Kết quả ôn câu sai' + '</div>' +
      '<div style="font-size:14.5px; font-weight:600;">' + 'Đúng ' + dung + '/' + soCau(on.de) + ' câu' + (go ? ', gỡ ' + go + ' câu khỏi sổ tay' : '') + '</div>' +
      '<div style="font-size:13px; color:var(--sec); margin-top:3px;">' + conChu + '</div>' +
      '<div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:10px;">' + (con ? '<button type="button" class="btn btn-sm btn-primary" data-v="on-tiep">Ôn tiếp ' + con + ' câu còn lại</button>' : '') + '<a class="btn btn-sm" href="#' + C.ma + '--cau-sai">Về sổ tay</a></div></div></div>';
  }

  // -----------------------------------------------------------------------
  // SỰ KIỆN
  // -----------------------------------------------------------------------
  const toiCau = (pi, ci) => { const n = $('q-' + pi + '-' + ci); if (n) n.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
  const VIEC = {
    chon: (d) => chon(+d.p, +d.c, +d.i),
    gach: (d) => gach(+d.p, +d.c, +d.i),
    che: doiChe,
    'che-lai': () => datChe(vungChe(), true),
    dungsai: (d) => chonDungSai(+d.p, +d.c, +d.i, d.gt === '1'),
    kiemtra: (d) => { if (khoaCau(stNay(), +d.p, +d.c)) return; moLoiGiai(+d.p, +d.c); luu(); veLaiCau(+d.p, +d.c); },
    chedo: (d) => { C.tt.cheDo = d.gt; luu(); veTab(); },
    datlai: () => { ttDe(C.tt.deHienTai).conLai = null; luu(); chayDongHo(); veGiay(); },
    cham,
    lamlai: () => (Object.keys(stNay().tl).length ? veNutCham(true) : lamLai()),
    'lamlai-co': lamLai,
    'lamlai-khong': () => veNutCham(),
    chonde: (d) => den('--de-' + d.so),
    toicau: (d) => toiCau(d.p, d.c),
    bang: (d, nut) => H.doiBang(nut),
    dahoc: () => { ghiHoc(!dangHoc().tt.hoc[C.baiMo.khoa]); veBai(true); },
    sangbai: () => { ghiHoc(true); den((dangHoc().lt.duoiBai || '--bai-') + (C.baiMo.vt + 2)); },
    molai: (d) => { C.choCau = [d.p, d.c]; den('--de-' + d.so); },
    locsai: (d) => { C.locSai = d.loai; veTrangCauSai(); },
    luyensai: () => { moDeOn(locCauSai()); den('--on-sai'); },
    'on-chedo': (d) => { C.onSai.cheDo = d.gt; veTab(); },
    'on-tiep': () => { moDeOn(tron(dsCauSai())); veTab().then(lenDau); },
    xoasai: (d) => { if (d.khoa.startsWith('nhanh:')) Nhanh.boSai(d.khoa.slice(6)); else delete C.tt.sai[d.khoa]; luu(); capNhatHuyHieu(); veTrangCauSai(); },
    saoluu: () => saoLuu(),
    hoansaoluu: () => { if (S.ghiBang(S.SL, 'hoan', {})) veNhacSaoLuu(); else $('nhacSaoLuu').hidden = true; },
    xoahet: () => { $('clearMistakesWrap').innerHTML = '<div class="inline-confirm"><span>Xác nhận xóa sạch?</span><button type="button" class="btn btn-sm btn-primary" data-v="xoahet-co">Xóa</button><button type="button" class="btn btn-sm" data-v="xoahet-khong">Hủy</button></div>'; },
    'xoahet-co': () => { C.tt.sai = {}; nhanhSai().forEach((x) => Nhanh.boSai(x.khoa)); C.onSai = null; luu(); capNhatHuyHieu(); veTrangCauSai(); },
    'xoahet-khong': () => veTrangCauSai()
  };
  app.addEventListener('click', (e) => {
    const ct = e.target.closest('.dang-che .ct-che');
    if (ct) { latChe(ct); return; }
    const nut = e.target.closest('[data-v]');
    if (nut && !nut.disabled && VIEC[nut.dataset.v]) VIEC[nut.dataset.v](nut.dataset, nut);
  });
  // Chuột phải để gạch phương án. Trên điện thoại, nhấn giữ cũng sinh ra sự kiện này nên chỉ nhận từ chuột.
  let kieuTro = '';
  app.addEventListener('pointerdown', (e) => { kieuTro = e.pointerType; }, true);
  app.addEventListener('contextmenu', (e) => {
    const nut = kieuTro === 'mouse' && e.target.closest('.opt-wrap .opt-btn');
    if (!nut) return;
    e.preventDefault();
    gach(+nut.dataset.p, +nut.dataset.c, +nut.dataset.i);
  });
  app.addEventListener('change', (e) => {
    if (e.target.dataset && e.target.dataset.tuGo !== undefined && C && C.onSai) { C.onSai.tuGo = e.target.checked; return; }
    const i = e.target.dataset && e.target.dataset.viec;
    if (!lichMo || i === undefined) return;
    const khoa = L.khoaViec(lichMo.k, lichMo.k.viec[i]);
    lichMo.tich = L.docTich(); // tab khác có thể vừa tích
    if (e.target.checked) lichMo.tich[khoa] = Date.now(); else delete lichMo.tich[khoa];
    L.ghiTich(lichMo.tich);
    $('ltDem').textContent = L.demTich(lichMo.k, lichMo.tich) + '/' + lichMo.k.viec.length;
  });
  app.addEventListener('input', (e) => {
    const n = e.target, d = n.dataset;
    if (!d || !d.nhap) return;
    const so = C.tt.deHienTai, st = stNay(), cu = (st.tl[d.p] || {})[d.c];
    if (khoaCau(st, d.p, d.c) && d.nhap !== 'tucham') return;
    if (d.nhap === 'ngan') ghi(st, d.p, d.c, n.value);
    else if (d.nhap === 'viet') ghi(st, d.p, d.c, { ...(cu || {}), chu: n.value });
    else { ghi(st, d.p, d.c, { ...(cu || {}), diem: n.value }); if (st.daCham) { capNhatDiem(so); veDiem(); veBangDe(); capNhatHuyHieu(); } }
    luu(); veBanDo();
  });
  app.addEventListener('keydown', (e) => {
    const d = e.target.dataset;
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('.dang-che .ct-che')) { e.preventDefault(); latChe(e.target); return; }
    if (e.key === 'Enter' && d && d.nhap === 'ngan' && cheDoNay() === 'practice') { e.preventDefault(); VIEC.kiemtra(d); }
  });
  N.nghe(app, () => (C && C.tab === 'nen' && C.baiMo ? ctxNen() : null));
  const tro = (e) => { const q = e.target.closest && e.target.closest('.q-card'); if (q) cauDangTro = [+q.dataset.p, +q.dataset.c]; };
  app.addEventListener('mouseover', tro);
  app.addEventListener('focusin', tro);

  window.addEventListener('keydown', (e) => {
    if (!C || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^(input|textarea|select)$/i.test(e.target.tagName || '')) return;
    if (e.key.toLowerCase() === 'h' && vungChe()) { e.preventDefault(); doiChe(); return; }
    if (!laDe(C.tab)) return;
    const i = { a: 0, b: 1, c: 2, d: 3, 1: 0, 2: 1, 3: 2, 4: 3 }[e.key.toLowerCase()];
    if (i !== undefined && cauDangTro) {
      const x = deNay(), p = !deHong(x) && x.de.phan[cauDangTro[0]];
      if (p && p.loai === 'tn' && i < p.cau[cauDangTro[1]].luaChon.length) { e.preventDefault(); chon(cauDangTro[0], cauDangTro[1], i); }
    } else if (C.tab === 'exam' && (e.key === '[' || e.key === ']')) {
      const so = [...C.ds.keys()].sort((a, b) => a - b), k = so.indexOf(C.tt.deHienTai) + (e.key === ']' ? 1 : -1);
      if (so[k]) den('--de-' + so[k]);
    }
  });
  window.addEventListener('hashchange', () => dieuHuong().then(() => { if (C && C.choCau) { const [p, c] = C.choCau; C.choCau = null; toiCau(p, c); } }));
  window.addEventListener('pagehide', luuKhiAn);
  document.addEventListener('visibilitychange', () => { if (document.hidden) luuKhiAn(); });
  $('themeToggleBtn').addEventListener('click', H.doiNen);
  $('nutIn').addEventListener('click', () => window.print());

  // ---- Sao lưu và khôi phục tiến độ (cuối trang) ----
  const hopSl = $('hopSaoLuu'), nutSl = (viec, ten, chinh) => '<button type="button" class="btn btn-sm' + (chinh ? ' btn-primary' : '') + '" data-sl="' + viec + '">' + ten + '</button>';
  function baoSl(chu, nut, loai) { hopSl.className = 'hop-sao-luu' + (loai ? ' ' + loai : ''); hopSl.innerHTML = '<span>' + chu + '</span><div class="sl-nut">' + (nut || nutSl('dong', 'Đóng')) + '</div>'; hopSl.hidden = false; hopSl.scrollIntoView({ block: 'center' }); }
  const keSl = (d) => [[d.mon, 'môn'], [d.bai, 'bài đã học'], [d.cau, 'câu Học từ gốc đã làm đúng'], [d.de, 'đề đã chấm'], [d.sai, 'câu trong sổ tay'], [d.viec, 'việc Lịch thi đã tích'], [d.moi, 'mục học tập cá nhân']].filter((x) => x[0]).map((x) => x[0] + ' ' + x[1]).join(', ');
  const ngayVn = (d) => H.hai(d.getDate()) + '/' + H.hai(d.getMonth() + 1) + '/' + d.getFullYear();
  function veNhacSaoLuu() {
    const o = $('nhacSaoLuu');
    if (!o) return;
    const n = S.canSaoLuu(S.docBang('ontap.ngay-hoc'), S.docBang(S.SL));
    o.hidden = !n;
    o.innerHTML = !n ? '' : '<span>' + (n < 0 ? 'Tiến độ chỉ nằm trong trình duyệt này và em chưa sao lưu lần nào.' : 'Đã ' + n + ' ngày chưa sao lưu tiến độ.') + ' Tải một file về để không mất bài đã học.</span>' +
      '<div style="display:flex; gap:8px;"><button type="button" class="btn btn-primary" data-v="saoluu">Sao lưu ngay</button><button type="button" class="btn" data-v="hoansaoluu">Để mai</button></div>';
  }
  function saoLuu() {
    choNap = null; luu();
    let x, d;
    try { x = S.goi(localStorage); d = S.dem(x); } catch (e) { baoSl('Trình duyệt đang chặn việc đọc tiến độ, chưa sao lưu được.', '', 'loi'); return; }
    if (S.trong(d)) { baoSl('Chưa có tiến độ nào để sao lưu.'); return; }
    // Ghi trước khi gói, để file mang theo ngày sao lưu của chính nó sang máy khác.
    if (S.ghiBang(S.SL, 'file', {})) x = S.goi(localStorage);
    const nay = new Date(), ten = 'on-tap-tien-do-' + nay.getFullYear() + '-' + H.hai(nay.getMonth() + 1) + '-' + H.hai(nay.getDate()) + '.json';
    const url = URL.createObjectURL(new Blob([JSON.stringify(x)], { type: 'application/json' })), a = document.createElement('a');
    a.href = url; a.download = ten; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    veNhacSaoLuu();
    baoSl('Đã tạo file <strong>' + ten + '</strong>: ' + keSl(d) + '. Giữ file riêng vì có thể chứa đường dẫn và ghi chú cá nhân. Sang máy khác, mở trang này rồi bấm Khôi phục.', '', 'ok');
  }
  async function docFileSl(tep) {
    choNap = null;
    let r;
    try { r = S.doc(await tep.text()); } catch (e) { r = { loi: 'Không đọc được file từ máy.' }; }
    if (r.loi) { baoSl(r.loi, '', 'loi'); return; }
    choNap = r.x;
    baoSl('Bản sao lưu' + (r.ngay ? ' ngày ' + ngayVn(r.ngay) : '') + ': ' + keSl(S.dem(r.x)) + '.', nutSl('gop', 'Gộp vào tiến độ trên máy này', true) + nutSl('hoi-thay', 'Thay hẳn') + nutSl('dong', 'Hủy'));
  }
  function napSl(thay) {
    const x = choNap;
    if (!x) return;
    const nhayCam = ['ontap.lop','ontap.video'].some(k => Object.values(x.boSung?.[k] || {}).some(v => S.canNhac(v.url)));
    if (nhayCam && !confirm('File có đường dẫn chứa mã riêng tư. Vẫn khôi phục trên máy này?')) return;
    luu();
    try { S.nap(localStorage, x, thay); } catch (e) { baoSl('Trình duyệt không cho lưu, tiến độ trên máy này vẫn như cũ.', '', 'loi'); return; }
    choNap = null;
    if (C) { C.tt = docTt(C.ma); C.onSai = null; C.daLuu = localStorage.getItem(khoaTt(C.ma)); }
    H.apNen(H.docNen());
    DongHoHoc.nap(); VideoHoc.dong();
    dieuHuong().then(() => { baoSl(thay ? 'Đã thay tiến độ trên máy này bằng bản sao lưu.' : 'Đã gộp bản sao lưu vào tiến độ trên máy này.', '', 'ok'); });
  }
  const VIEC_SL = {
    dong: () => { choNap = null; hopSl.hidden = true; },
    gop: () => napSl(false),
    'hoi-thay': () => baoSl('Tiến độ đang có trên máy này sẽ bị xóa, chỉ còn tiến độ trong file.', nutSl('thay', 'Xóa và thay', true) + nutSl('gop', 'Gộp thôi') + nutSl('dong', 'Hủy')),
    thay: () => napSl(true)
  };
  $('nutSaoLuu').addEventListener('click', saoLuu);
  $('nutKhoiPhuc').addEventListener('click', () => { $('tepSaoLuu').value = ''; $('tepSaoLuu').click(); });
  $('tepSaoLuu').addEventListener('change', (e) => { if (e.target.files[0]) docFileSl(e.target.files[0]); });
  hopSl.addEventListener('click', (e) => { const n = e.target.closest('[data-sl]'); if (n) VIEC_SL[n.dataset.sl](); });

  // -----------------------------------------------------------------------
  // KHỞI ĐỘNG
  // -----------------------------------------------------------------------
  (async () => {
    H.apNen(H.docNen());
    if (K.moBangFile()) {
      app.innerHTML = '<div class="editorial-card trong"><h2>Trang này chạy khi đã đưa lên GitHub</h2><p>Mở trực tiếp trên máy thì trình duyệt chặn việc đọc file đề. Làm theo file HUONG-DAN.md để đưa cả thư mục lên GitHub rồi mở bằng địa chỉ web.</p></div>';
      return;
    }
    try {
      const r = await K.layWeb();
      web = r.web;
      cacMon = await Promise.all(web.mon.map(K.layMon));
      if (r.loi.length) cacMon.push({ ma: 'trang-web.txt', loi: r.loi });
      Hoc.khoiTao(cacMon.filter(x => x.mon && !x.loi.length), docTt, baiTiep);
      await dieuHuong();
    } catch (e) {
      app.innerHTML = '<div class="editorial-card"><h2>Chưa tải được trang</h2><div class="bao-loi" style="margin-top:14px;">' + H.veLoi([{ chu: loiMang(e) }]) + '</div></div>';
    }
  })();
})();
