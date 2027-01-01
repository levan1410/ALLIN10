// Đồng hồ học tách hẳn đồng hồ thi. Lưu hạn kết thúc thay vì trừ từng giây.
(function () {
  'use strict';
  const S = window.SaoLuu, T = window.Hoc;
  const GIO = 'ontap.dong-ho', NGAY = 'ontap.ngay-hoc';
  const HOC = 25 * 60000, NGHI = 5 * 60000;
  const hop = document.getElementById('dongHoHoc'), nut = document.getElementById('chayHoc');
  const moi = () => ({ nghi: false, den: 0, con: HOC });
  let x, ngayVe;
  const maNgay = d => [d.getFullYear(), d.getMonth()+1, d.getDate()].map(n => String(n).padStart(2,'0')).join('-');
  function tuan() {
    const nay = T.ngay(), dau = T.congNgay(nay, -((nay.getDay()+6)%7));
    const ds = new Set();
    function them(luc) {
      const d = T.ngay(luc);
      if (+d >= dau && +d <= +nay) ds.add(maNgay(d));
    }
    for (let n=0; n<7; n++) {
      const d = new Date(T.congNgay(dau,n));
      if (Object.hasOwn(S.docBang(NGAY),maNgay(d))) them(+d);
    }
    // Tính cả mốc của phiên bản cũ khi chưa có nhật ký ngày.
    try {
      for (const t of Object.values(S.goi(localStorage).mon)) {
        Object.values(t.hoc).forEach(them);
        Object.values(t.nen.hoc).forEach(them);
        Object.values(t.sai).forEach(v => them(v.luc));
      }
    } catch { /* không đọc được bộ nhớ */ }
    return ds.size;
  }
  function veTuan() {
    ngayVe = maNgay(T.ngay());
    const chu = 'Tuần này đã học ' + tuan() + ' ngày';
    document.querySelectorAll('[data-tuan]').forEach(n => n.textContent = chu);
  }
  function ghiNgay(luc = Date.now()) {
    const id = maNgay(T.ngay(luc));
    if (!S.docBang(NGAY)[id]) S.ghiBang(NGAY,id,{ hoc: true, luc });
    S.giuLau(true); // có tiến độ đáng giữ rồi mới xin
    veTuan();
  }
  function luu() { S.ghiBang(GIO,'phien',x); }
  function ve() {
    const nay = Date.now();
    if (x.den && nay >= x.den) {
      if (!x.nghi) {
        ghiNgay(x.den);
        x = { nghi: true, den: x.den + NGHI, con: NGHI };
      }
      if (nay >= x.den) x = moi();
      luu();
    }
    const giay = Math.ceil((x.den ? x.den - nay : x.con) / 1000);
    const chu = [Math.floor(giay/60),giay%60].map(HienThi.hai).join(':');
    const o = hop.querySelector('[data-gio-hoc]');
    if (o.textContent !== chu) o.textContent = chu;
    const pha = document.getElementById('phaHoc');
    const ten = x.nghi ? 'Nghỉ 5 phút' : 'Học 25 phút';
    if (pha.textContent !== ten) pha.textContent = ten;
    hop.classList.toggle('dang-chay', !!x.den);
    hop.classList.toggle('nghi',x.nghi);
    const hanhDong = x.den ? 'Tạm dừng' : x.con === HOC ? 'Bắt đầu' : 'Tiếp tục';
    if (nut.textContent !== hanhDong) nut.textContent = hanhDong;
    const mat = document.querySelector('.phien-hoc');
    if (mat) {
      const dat = (k,v) => { const el=mat.querySelector(k); if (el.textContent!==v) el.textContent=v; };
      dat('strong',chu); dat('small',x.nghi?'Nghỉ ngắn':'Tập trung'); dat('[data-bat]',hanhDong);
      mat.style.setProperty('--con',100*giay/(x.nghi?300:1500)+'%');
      mat.classList.toggle('dang-nghi',x.nghi);
    }
    if (ngayVe !== maNgay(T.ngay())) {
      veTuan();
      const o = document.getElementById('homNay');
      if (o) T.trangChu(o);
    }
  }
  nut.onclick = () => {
    ve();
    if (x.den) { x.con = Math.max(0, x.den - Date.now()); x.den = 0; }
    else x.den = Date.now() + x.con;
    luu(); ve();
  };
  document.getElementById('datHoc').onclick = () => { x = moi(); luu(); ve(); };
  hop.ontoggle = veTuan;
  document.addEventListener('click', e => { if (!hop.contains(e.target)) hop.open = false; });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hop.open = false; });
  function nap() { x = S.docBang(GIO).phien || moi(); veTuan(); ve(); }
  window.addEventListener('storage', e => { if (!e.key || e.key === GIO || e.key === NGAY) nap(); });
  document.addEventListener('visibilitychange', ve);
  nap(); setInterval(ve, 1000);
  window.DongHoHoc = { ghiNgay, veTuan, tuan, nap, maNgay, ve };
})();
