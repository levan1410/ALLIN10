/* =========================================================================
   SAO-LUU.JS: soát dữ liệu tiến độ, gói thành một file, đọc lại và gộp.
   Không vẽ gì. Mọi khóa "ontap.*" lưu lâu trên trình duyệt đều phải có ở đây;
   thêm khóa mới thì thêm vào goi() và nap(), không thì bản sao lưu sẽ thiếu.
   ========================================================================= */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SaoLuu = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const MON = 'ontap.mon.', LICH = 'ontap.lich-thi', NEN = 'ontap.nen', CHE = 'ontap.che-cong-thuc';
  const RE_MA = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
  const LON_NHAT = 8e6; // cỡ file nhận vào, tính theo kí tự
  const la = (x) => !!x && typeof x === 'object' && !Array.isArray(x);
  const CAM = new Set(['__proto__', 'constructor', 'prototype']);
  const cap = (x) => (la(x) ? Object.entries(x).filter(([k]) => !CAM.has(k)) : []);
  const so = (x) => (typeof x === 'number' && isFinite(x) ? x : null);
  const luc = (x) => so(x) || (x ? 1 : 0); // lúc học xong; dữ liệu cũ có thể chỉ ghi true
  const chuNgan = (x) => String(x).slice(0, 50000);

  // -----------------------------------------------------------------------
  // SOÁT TIẾN ĐỘ MỘT MÔN: dữ liệu cũ, thiếu hoặc hỏng đều trả về đủ khung
  // -----------------------------------------------------------------------
  // Câu trả lời: số (trắc nghiệm), chữ (trả lời ngắn), { ý: đúng/sai }, { chu, diem } (tự luận)
  function traLoi(v) {
    if (Number.isInteger(v) && v >= 0 && v < 10) return v;
    if (typeof v === 'string') return chuNgan(v);
    if (!la(v)) return undefined;
    const r = {};
    cap(v).forEach(([k, x]) => { if (/^\d$/.test(k) && typeof x === 'boolean') r[k] = x; else if ((k === 'chu' || k === 'diem') && typeof x === 'string') r[k] = chuNgan(x); });
    return r;
  }
  // { phần: { câu: giá trị } }
  const luoi = (x, lay) => {
    const r = {};
    cap(x).forEach(([p, cau]) => {
      if (!/^\d{1,3}$/.test(p) || !la(cau)) return;
      const o = {};
      cap(cau).forEach(([c, v]) => { const y = /^\d{1,3}$/.test(c) ? lay(v) : undefined; if (y !== undefined) o[c] = y; });
      if (Object.keys(o).length) r[p] = o;
    });
    return r;
  };
  const dsLuc = (x) => { const r = {}; cap(x).forEach(([k, v]) => { if (v) r[k] = luc(v); }); return r; };

  function chuanLam(x) { // bài làm Học từ gốc: { khóa bài: { số câu: { v, g, kq, giai } } }
    const r = {};
    cap(x).forEach(([bai, cac]) => {
      const o = {};
      cap(cac).forEach(([c, s]) => {
        if (!/^\d{1,3}$/.test(c) || !la(s)) return;
        const t = { v: {}, g: Number.isInteger(s.g) && s.g > 0 ? Math.min(s.g, 20) : 0 };
        cap(s.v).forEach(([k, v]) => { if (/^\d{1,2}$/.test(k) && (typeof v === 'string' || so(v) !== null)) t.v[k] = typeof v === 'string' ? chuNgan(v) : v; });
        if (['dung', 'sai', 'thieu', 'la', 'de'].includes(s.kq)) t.kq = s.kq;
        if (s.giai) t.giai = 1;
        o[c] = t;
      });
      r[bai] = o;
    });
    return r;
  }
  function chuanMon(x) {
    const y = la(x) ? x : {}, nen = la(y.nen) ? y.nen : {};
    const t = {
      nen: { hoc: dsLuc(nen.hoc), bai: typeof nen.bai === 'string' ? nen.bai : '', lam: chuanLam(nen.lam) },
      hoc: dsLuc(y.hoc), bai: typeof y.bai === 'string' ? y.bai : '', cheDo: y.cheDo === 'mock' ? 'mock' : 'practice',
      deHienTai: Number.isInteger(y.deHienTai) && y.deHienTai >= 1 ? y.deHienTai : 1, de: {}, sai: {}
    };
    cap(y.de).forEach(([k, d]) => {
      if (!/^\d{1,4}$/.test(k) || !la(d)) return;
      t.de[k] = {
        tl: luoi(d.tl, traLoi), mo: luoi(d.mo, (v) => (v ? true : undefined)),
        gach: luoi(d.gach, (v) => { const o = {}; cap(v).forEach(([i, g]) => { if (/^\d$/.test(i) && g) o[i] = true; }); return Object.keys(o).length ? o : undefined; }),
        daCham: !!d.daCham, diemCuoi: so(d.diemCuoi), diemCao: so(d.diemCao), conLai: so(d.conLai)
      };
    });
    cap(y.sai).forEach(([k, s]) => { if (/^\d{1,4}-\d{1,3}-\d{1,3}$/.test(k) && la(s)) { const v = traLoi(s.v); t.sai[k] = { luc: luc(s.luc), v: v === undefined ? null : v }; } });
    return t;
  }

  // -----------------------------------------------------------------------
  // GỘP HAI BẢN: a là bản trên máy này, b là bản trong file. Không bỏ bài làm nào của bản nhiều hơn.
  // -----------------------------------------------------------------------
  const gopLuc = (a, b) => { const r = { ...a }; Object.entries(b).forEach(([k, v]) => { r[k] = Math.max(r[k] || 0, v); }); return r; };
  const moiNhat = (t) => Math.max(0, ...Object.values(t.hoc), ...Object.values(t.sai || {}).map((x) => x.luc));
  const demTl = (d) => Object.values(d.tl).reduce((s, p) => s + Object.keys(p).length, 0);
  const lamDuoc = (s) => (!s ? 0 : s.kq === 'dung' ? 3 : Object.keys(s.v).length ? 2 : 1);
  function gopMon(x, y) {
    const a = chuanMon(x), b = chuanMon(y), sau = moiNhat(b) > moiNhat(a), sauNen = moiNhat(b.nen) > moiNhat(a.nen);
    const r = { ...a, hoc: gopLuc(a.hoc, b.hoc), bai: (sau && b.bai) || a.bai || b.bai, deHienTai: Object.keys(a.de).length ? a.deHienTai : b.deHienTai, de: { ...a.de }, sai: { ...a.sai } };
    r.nen = { hoc: gopLuc(a.nen.hoc, b.nen.hoc), bai: (sauNen && b.nen.bai) || a.nen.bai || b.nen.bai, lam: { ...a.nen.lam } };
    Object.entries(b.nen.lam).forEach(([bai, cac]) => {
      const o = (r.nen.lam[bai] = { ...(r.nen.lam[bai] || {}) });
      Object.entries(cac).forEach(([c, s]) => { if (lamDuoc(s) > lamDuoc(o[c])) o[c] = s; });
    });
    Object.entries(b.de).forEach(([k, d]) => {
      const cu = r.de[k];
      if (!cu) { r.de[k] = d; return; }
      const n = demTl(d) - demTl(cu), cao = [cu.diemCao, d.diemCao].filter((v) => v !== null);
      r.de[k] = { ...(n > 0 || (!n && d.daCham && !cu.daCham) ? d : cu), diemCao: cao.length ? Math.max(...cao) : null };
    });
    Object.entries(b.sai).forEach(([k, s]) => { if (!r.sai[k] || s.luc > r.sai[k].luc) r.sai[k] = s; });
    return r;
  }

  // -----------------------------------------------------------------------
  // GÓI, ĐỌC, NẠP. kho là localStorage của trình duyệt.
  // -----------------------------------------------------------------------
  const docKhoa = (kho, k) => { try { return JSON.parse(kho.getItem(k)); } catch (e) { return null; } };
  const khoaMon = (kho) => { const r = []; for (let i = 0; i < kho.length; i++) { const k = kho.key(i); if (k && k.startsWith(MON) && RE_MA.test(k.slice(MON.length))) r.push(k); } return r.sort(); };
  const viecLich = (kho) => { const x = docKhoa(kho, LICH); return dsLuc(la(x) ? x.viec : null); };

  // Phiên bản 3: mỗi kho mới là một bảng mã -> bản ghi có thời điểm sửa.
  // Chỉ đọc các trường đã đăng ký, kể cả khi dữ liệu đến từ tệp bên ngoài.
  function https(chu) {
    if (typeof chu !== 'string' || chu.length > 4096 || !/^https:\/\/[^/]/i.test(chu) || /[\s\x00-\x1f\x7f<>"\\]/.test(chu)) return null;
    try {
      const u = new URL(chu);
      return u.protocol === 'https:' && !u.username && !u.password ? u : null;
    } catch { return null; }
  }
  function canNhac(chu) {
    // Gồm cả fragment, tham số mã hóa và tên viết hoa. Không in mã riêng ra thông báo.
    const t = chu.replace(/%([0-9a-f]{2})/gi, (_,h) => String.fromCharCode(parseInt(h,16)));
    return /(?:pwd|password|token)\s*=/i.test(t);
  }
  function xacNhan(chu) {
    return !canNhac(chu) || confirm('Đường dẫn có thể chứa mật khẩu hoặc mã truy cập. Người có file sao lưu cũng có thể đọc mã này. Em nên xóa mã trước. Vẫn lưu trên máy?');
  }
  function video(chu) {
    const u = https(chu);
    if (!u || u.port) return null;
    const h = u.hostname, p = u.pathname.split('/');
    if (h === 'drive.google.com') {
      const id = p[1] === 'file' && p[2] === 'd' ? p[3] : u.searchParams.get('id');
      if (!id || !/^[\w-]+$/.test(id)) return null;
      const url = new URL('https://drive.google.com/file/d/' + id + '/preview');
      const khoa = u.searchParams.get('resourcekey');
      if (khoa) url.searchParams.set('resourcekey',khoa);
      return { loai: 'Drive', url };
    }
    if (!/^(?:(?:www\.|m\.)?youtube(?:-nocookie)?\.com|youtu\.be)$/.test(h)) return null;
    const id = h === 'youtu.be' ? p[1] : p[1] === 'watch' ? u.searchParams.get('v') :
      ['embed','shorts','live'].includes(p[1]) ? p[2] : '';
    if (!id || !/^[\w-]{11}$/.test(id)) return null;
    return { loai: 'YouTube', url: new URL('https://www.youtube-nocookie.com/embed/' + id) };
  }
  const tenHopLe = x => typeof x === 'string' && x.trim() && x.length <= 120;
  const giay = n => Number.isInteger(n) && n >= 0 && n <= 604800;
  function locVideo(x) {
    if (typeof x.bai !== 'string' || !tenHopLe(x.ten) || !video(x.url)) return null;
    const tu = giay(x.tu) ? x.tu : 0, den = giay(x.den) && x.den > tu ? x.den : 0;
    const ghi = (Array.isArray(x.ghi) ? x.ghi : []).filter(g => la(g) && giay(g.t) && typeof g.chu === 'string' && g.chu.length <= 1000)
      .map(g => ({ t:g.t, chu:g.chu }));
    return { bai:x.bai, ten:x.ten, url:x.url, tu, den, ghi };
  }
  const boa = {
    'ontap.viec': x => typeof x.ten === 'string' && x.ten.trim() && x.ten.length<=160 &&
      typeof x.ngay==='string' && /^\d{4}-\d\d-\d\d$/.test(x.ngay) ?
      {ten:x.ten,ngay:x.ngay,xong:!!x.xong,uuTien:!!x.uuTien} : null,
    'ontap.diem': x => so(x.diem) !== null && x.diem >= 0 && x.diem <= 10 &&
      typeof x.ma === 'string' && RE_MA.test(x.ma) && typeof x.ngay === 'string' &&
      (x.ngay === 'moc' || (/^\d{4}-\d\d-\d\d$/.test(x.ngay) && Number.isFinite(Date.parse(x.ngay)) &&
        new Date(x.ngay).toISOString().slice(0,10) === x.ngay)) ? {ma:x.ma,ngay:x.ngay,diem:x.diem} : null,
    'ontap.luyen-lai': x => typeof x.dung === 'boolean' ? {dung:x.dung} : null,
    'ontap.ghi-chu': x => typeof x.bai === 'string' && typeof x.chu === 'string' && x.chu.length <= 4000 &&
      typeof x.trich === 'string' && x.trich.length <= 2000 && (x.chu || x.trich) && Number.isInteger(x.tu) &&
      typeof x.ten === 'string' && typeof x.ma === 'string' && RE_MA.test(x.ma)
      ? { bai:x.bai, chu:x.chu, trich:x.trich, tu:x.tu, ten:x.ten, ma:x.ma } : null,
    'ontap.the': x => typeof x.thuoc === 'boolean' ? {thuoc:x.thuoc} : null,
    'ontap.nhanh': x => Array.isArray(x.chon) && x.chon.length <= 5 && typeof x.de === 'string' &&
      x.chon.every(i => Number.isInteger(i) && i >= -1 && i <= 3) ? { chon:x.chon, de:x.de } : null,
    'ontap.sai-nhanh': x => Number.isInteger(x.v) && x.v >= -1 && x.v <= 3 && typeof x.de === 'string' &&
      x.de.length <= 20000 ? { v:x.v, de:x.de } : null,
    'ontap.video': locVideo,
    'ontap.lop': x => tenHopLe(x.ten) && https(x.url) && so(x.thuTu) !== null
      ? { ten:x.ten, url:x.url, thuTu:x.thuTu } : null,
    'ontap.ngay-hoc': x => ({ hoc: true }),
    'ontap.sao-luu': x => ({}), // file: lần tạo file gần nhất, hoan: lần bấm Để mai
    'ontap.dong-ho': x => so(x.con) !== null && x.con >= 0 && x.con <= 1500000 && so(x.den) !== null
      ? { nghi: !!x.nghi, den: x.den, con: x.con } : null,
    'ontap.ke-hoach': x => typeof x.mon === 'string' && RE_MA.test(x.mon) &&
      [30,60,90].includes(x.phut) && Array.isArray(x.nghi) && x.nghi.every(n => Number.isInteger(n) && n >= 0 && n <= 6)
      ? { mon: x.mon, phut: x.phut, nghi: [...new Set(x.nghi)], thi: typeof x.thi === 'string' ? x.thi : '' } : null,
    'ontap.on-lai': x => Number.isInteger(x.bac) && x.bac >= 0 && x.bac <= 3 && so(x.goc) && so(x.hoc)
      ? { bac: x.bac, goc: x.goc, hoc: x.hoc } : null,
    'ontap.ki-nang': x => ({
      dat: !!x.dat,
      lichSu: Array.isArray(x.lichSu) ? x.lichSu.slice(-20).filter(v => v === 0 || v === 1) : [],
      onMoc: Number.isInteger(x.onMoc) && x.onMoc >= 0 && x.onMoc <= 3 ? x.onMoc : 0,
      hanOn: so(x.hanOn) || 0,
      truotLien: Number.isInteger(x.truotLien) && x.truotLien >= 0 ? Math.min(x.truotLien, 10) : 0,
      tamVung: !!x.tamVung,
      hong: !!x.hong,
      nguon: ['hoc', 'dau-vao', 'on'].includes(x.nguon) ? x.nguon : 'hoc'
    }),
    'ontap.dau-vao': x => la(x.chon) && so(x.conLai) !== null && x.conLai >= 0 && x.conLai <= 3600
      ? {
          chon: Object.fromEntries(cap(x.chon).filter(([k, v]) => /^\d{1,2}$/.test(k) && (v === 'chua-hoc' || (Number.isInteger(v) && v >= 0 && v <= 3)))),
          conLai: x.conLai,
          daNop: !!x.daNop
        } : null
  };
  function loc(k, ds) {
    const r = {};
    if (!Object.hasOwn(boa, k)) return r;
    for (const [id, x] of cap(ds)) {
      if (!id || !la(x) || !so(x.luc)) continue;
      const y = boa[k](x);
      if (y) r[id] = { ...y, luc: x.luc };
    }
    return r;
  }
  // Trình duyệt chặn lưu thì chỉ đọc tới localStorage cũng ném lỗi: coi như bảng trống, trang vẫn chạy.
  const khoMay = () => { try { return localStorage; } catch { return null; } };
  function docBang(k, kho = khoMay()) {
    return kho ? loc(k, docKhoa(kho, k)) : {};
  }
  function ghiBang(k, id, x) {
    try {
      const ds = docBang(k);
      if (x === null) delete ds[id];
      else {
        const y = loc(k, { [id]: { ...x, luc: Date.now() } })[id];
        if (!y) return false;
        ds[id] = y;
      }
      localStorage.setItem(k, JSON.stringify(ds));
      return true;
    } catch { return false; }
  }
  function sapXep(k, ids) {
    const ds = docBang(k);
    if (ids.length !== Object.keys(ds).length || !ids.every(id => Object.hasOwn(ds,id))) return false;
    ids.forEach((id,i) => { ds[id].thuTu = i; ds[id].luc = Date.now(); });
    try { localStorage.setItem(k,JSON.stringify(loc(k,ds))); return true; }
    catch { return false; }
  }
  function boSung(nguon) {
    return Object.fromEntries(Object.keys(boa).filter(k => nguon(k) != null).map(k => [k, loc(k, nguon(k))]));
  }

  // Nhắc sao lưu. Trả về 0: chưa cần, -1: chưa sao lưu lần nào, n: đã n ngày kể từ lần gần nhất.
  const SL = 'ontap.sao-luu', HAN_SL = 7;
  const ngayMay = (n) => { const d = new Date(n); return [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((x) => String(x).padStart(2, '0')).join('-'); };
  function canSaoLuu(ngayHoc, moc, nay = Date.now()) {
    if (moc.hoan && ngayMay(moc.hoan.luc) === ngayMay(nay)) return 0;
    const ngay = Object.keys(ngayHoc);
    if (!moc.file) return ngay.length > 1 ? -1 : 0;
    const qua = Math.floor((nay - moc.file.luc) / 864e5);
    return qua >= HAN_SL && ngay.some((n) => n > ngayMay(moc.file.luc)) ? qua : 0;
  }
  // Xin trình duyệt đừng tự xóa dữ liệu khi máy đầy. Trả về true nếu đã được nhận, null nếu không hỏi được.
  let daXin = false;
  async function giuLau(xin) {
    try {
      if (await navigator.storage.persisted()) return true;
      if (!xin || daXin) return false;
      daXin = true;
      return await navigator.storage.persist();
    } catch { return null; }
  }

  function goi(kho) {
    const mon = {};
    khoaMon(kho).forEach((k) => { mon[k.slice(MON.length)] = chuanMon(docKhoa(kho, k)); });
    return { ungDung: 'allin10', phienBan: 3, boSung: boSung(k => docKhoa(kho,k)), xuatLuc: new Date().toISOString(), nen: kho.getItem(NEN) === 'dark' ? 'dark' : 'light', cheCongThuc: kho.getItem(CHE) === '1', lichThi: { viec: viecLich(kho) }, mon };
  }
  // Số bài đã học, câu Học từ gốc đã làm đúng, đề đã chấm, câu sai, việc Lịch thi đã tích
  function dem(x) {
    const r = { moi: Object.entries(x.boSung || {}).reduce((n,[k,d]) => n + (k === SL ? 0 : Object.keys(d).length), 0), mon: 0, bai: 0, cau: 0, de: 0, sai: 0, viec: Object.keys((x.lichThi && x.lichThi.viec) || {}).length };
    Object.values(x.mon).forEach((t) => {
      const truoc = r.bai + r.cau + r.de + r.sai;
      r.bai += Object.keys(t.hoc).length + Object.keys(t.nen.hoc).length;
      r.cau += Object.values(t.nen.lam).reduce((s, b) => s + Object.values(b).filter((c) => c.kq === 'dung').length, 0);
      r.de += Object.values(t.de).filter((d) => d.diemCao !== null).length;
      r.sai += Object.keys(t.sai).length;
      if (r.bai + r.cau + r.de + r.sai > truoc || Object.values(t.de).some(demTl)) r.mon++;
    });
    return r;
  }
  const trong = (d) => !Object.values(d).some(Boolean);

  // Trả về { x } đã soát kĩ, hoặc { loi }
  function doc(chu) {
    if (chu.length > LON_NHAT) return { loi: 'File quá lớn, không phải file sao lưu của trang này.' };
    let x;
    try { x = JSON.parse(chu.replace(/^\uFEFF/, '')); } catch (e) { return { loi: 'Không đọc được file. File có thể bị cắt hoặc bị sửa.' }; }
    if (!la(x) || x.ungDung !== 'allin10' || !la(x.mon)) return { loi: 'Đây không phải file sao lưu của trang này.' };
    if (Number(x.phienBan) > 3) return { loi: 'File được tạo từ bản mới hơn của trang. Tải lại trang rồi thử lại.' };
    const mon = {};
    cap(x.mon).forEach(([ma, t]) => { if (RE_MA.test(ma) && la(t)) mon[ma] = chuanMon(t); });
    const r = { mon, nen: x.nen === 'dark' || x.nen === 'light' ? x.nen : null, cheCongThuc: typeof x.cheCongThuc === 'boolean' ? x.cheCongThuc : null, lichThi: la(x.lichThi) ? { viec: dsLuc(x.lichThi.viec) } : null };
    r.boSung = la(x.boSung) ? boSung(k => x.boSung[k]) : null;
    const ngay = new Date(typeof x.xuatLuc === 'string' ? x.xuatLuc : NaN);
    if (trong(dem(r))) return { loi: 'File sao lưu này chưa có tiến độ nào.' };
    return { x: r, ngay: isNaN(ngay) ? null : ngay };
  }
  // ghiDe = false: gộp với bản trên máy, giữ nguyên nền sáng tối đang dùng. Ghi hỏng giữa chừng thì trả lại như cũ và báo lỗi.
  function nap(kho, x, ghiDe) {
    const moi = new Map();
    if (ghiDe) khoaMon(kho).forEach((k) => moi.set(k, null));
    Object.entries(x.mon).forEach(([ma, t]) => moi.set(MON + ma, JSON.stringify(ghiDe ? t : gopMon(docKhoa(kho, MON + ma), t))));
    if (x.lichThi) moi.set(LICH, JSON.stringify({ viec: ghiDe ? x.lichThi.viec : gopLuc(viecLich(kho), x.lichThi.viec) }));
    if (ghiDe && x.nen) moi.set(NEN, x.nen);
    if (ghiDe && x.cheCongThuc !== null) moi.set(CHE, x.cheCongThuc ? '1' : '0');
    if (x.boSung) {
      if (ghiDe) Object.keys(boa).forEach(k => moi.set(k, null));
      for (const [k, ds] of Object.entries(x.boSung)) {
        if (!Object.hasOwn(boa, k)) continue;
        const bang = ghiDe ? {} : docBang(k, kho);
        for (const [id, y] of cap(loc(k, ds))) {
          if (!Object.hasOwn(bang, id) || y.luc > bang[id].luc) bang[id] = y;
        }
        moi.set(k, JSON.stringify(bang));
      }
    }
    const cu = [...moi.keys()].map((k) => [k, kho.getItem(k)]);
    const dat = (k, v) => { if (v === null) kho.removeItem(k); else kho.setItem(k, v); };
    try { moi.forEach((v, k) => dat(k, v)); } catch (e) { cu.forEach(([k]) => kho.removeItem(k)); cu.forEach(([k, v]) => dat(k, v)); throw e; }
  }

  return { MON, LICH, NEN, CHE, SL, canSaoLuu, giuLau, docBang, ghiBang, sapXep, https, video, canNhac, xacNhan, chuanMon, gopMon, goi, dem, trong, doc, nap };
});
