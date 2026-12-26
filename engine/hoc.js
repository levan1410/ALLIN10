// Danh mục dùng chung. Khóa lưu dựa trên nhãn bài, đường dẫn dựa trên thứ tự hiện tại.
(function () {
  'use strict';
  const D = window.DocDe, H = window.HienThi, K = window.Kho;
  const { thoat, trongDong } = D;
  const trang = new Map();
  let cacMon, docTt, baiTiep;
  function khoiTao(mon, doc, tiep) {
    cacMon = mon; docTt = doc; baiTiep = tiep;
  }

  const khoa = (ma, nen, b) => ma + (nen ? '/nen/' : '/bai/') + b.khoa;
  async function danhMuc() {
    return (await Promise.all(cacMon.map(async ({ ma, mon, nen }) => {
      const cn = await K.layCamNang(ma, mon.fileCn).catch(() => null);
      const tt = docTt(ma);
      return [nen, cn?.loTrinh].filter(lt => lt?.bai.length).map(lt => {
        const goc = lt === nen;
        const x = { ma, lt, ten: goc ? mon.tenNen : mon.tenNgan, tt: goc ? tt.nen : tt };
        x.ds = lt.bai.map(b => ({
          ma, goc, b, ten: x.ten, id: khoa(ma, goc, b), href: H.linkBai(lt, ma, b),
          chuong: lt.chang[b.chang].chuong, luc: x.tt.hoc[b.khoa]
        }));
        return x;
      });
    }))).flat();
  }
  const ngay = (luc = Date.now()) => {
    const d = new Date(luc);
    return new Date(d.getFullYear(), d.getMonth(), d.getDate());
  };
  function congNgay(luc, n) {
    const d = ngay(luc);
    d.setDate(d.getDate() + n);
    return +d;
  }
  function chonMoi(ds) {
    // Tiếp tục lộ trình đang dở. Lần đầu ưu tiên bài học từ gốc.
    const cac = ds.filter(x => x.ds.some(b => !b.luc));
    const moi = x => Math.max(0, ...x.ds.map(b => b.luc || 0));
    const diem = x => x.ds.some(b => !b.luc && b.b.khoa === x.tt.bai) ? 2 : moi(x) ? 1 : 0;
    cac.sort((a,b) => diem(b) - diem(a) || moi(b) - moi(a) || Number(!!b.lt.duoi) - Number(!!a.lt.duoi));
    const x = cac[0];
    return x && x.ds[baiTiep(x.lt, x.tt).vt];
  }
  const ON = 'ontap.on-lai', MOC = [2,7,21], S = window.SaoLuu;
  function lich(hoc, cu) {
    const { bac, goc } = cu?.hoc === hoc ? cu : { bac: 0, goc: hoc };
    return { hoc, bac, goc, han: bac < MOC.length ? congNgay(goc, MOC[bac]) : Infinity };
  }
  function chonOn(ds) {
    const da = S.docBang(ON);
    return ds.flatMap(x => x.ds).filter(b => b.luc)
      .map(b => ({ ...b, han: lich(b.luc, da[b.id]).han }))
      .filter(b => b.han <= +ngay()).sort((a,b) => a.han - b.han)[0];
  }
  function nhacOn(vung, id, hoc) {
    vung.querySelector('.nhac-on')?.remove();
    if (!hoc) return;
    const o = document.createElement('section');
    o.className = 'nhac-on lt-dai no-print';
    o.setAttribute('aria-live','polite');
    vung.prepend(o);
    const x = lich(hoc, S.docBang(ON)[id]);
    const den = x.han <= +ngay();
    o.innerHTML = x.bac === 3 ? 'Đã ôn đủ ba mốc.' : !den
      ? 'Lần ôn tiếp theo vào ' + new Date(x.han).toLocaleDateString('vi-VN') + ' · Mốc ' + MOC[x.bac] + ' ngày'
      : '<strong>Đến mốc ' + MOC[x.bac] + ' ngày</strong><span>Em còn nhớ bài này không?</span>' +
        '<button class="btn btn-primary" data-nho="1">Còn nhớ</button>';
    if (den || x.bac === 3) o.insertAdjacentHTML('beforeend','<button class="btn" data-nho="0">Quên rồi</button>');
    o.onclick = e => {
      const nut = e.target.closest('[data-nho]');
      if (!nut) return;
      const bac = nut.dataset.nho === '1' ? x.bac + 1 : 0;
      // Nếu ôn muộn, dời cả lịch theo số ngày trễ để không dồn hai mốc cùng ngày.
      const goc = congNgay(ngay(), bac ? -MOC[x.bac] : 0);
      if (S.ghiBang(ON, id, { hoc, bac, goc })) nhacOn(vung,id,hoc);
      else o.textContent = 'Chưa lưu được. Hãy kiểm tra quyền lưu của trình duyệt.';
    };
  }

  // Chỉ tải các đề thực sự có câu sai. Bỏ qua tham chiếu cũ tới câu đã rút.
  async function namCau() {
    const nguon = cacMon.flatMap(({ ma, mon }) => Object.entries(docTt(ma).sai)
      .map(([key, s]) => ({ ma, ten: mon.tenNgan, key, luc: s.luc }))).sort((a,b) => b.luc - a.luc);
    const ds = [], de = new Map();
    for (const x of nguon) {
      const [so, pi, ci] = x.key.split('-').map(Number), id = x.ma + '/' + so;
      if (!de.has(id)) {
        const raw = await K.layChu(K.goc(x.ma) + 'de/' + K.tenDe(so), true).catch(() => null);
        const r = raw && D.docDe(raw);
        de.set(id, r && !r.loi.length ? r.de : null);
      }
      const p = de.get(id)?.phan[pi], c = p?.cau[ci];
      if (c && p.loai !== 'tl') ds.push({ ...x, so, p, c });
      if (ds.length === 5) break;
    }
    return ds;
  }

  const viec = (href, loai, ten, chu) => '<a class="viec" href="' + href + '"><span><small>' +
    thoat(loai) + '</small><strong>' + trongDong(ten) + '</strong><span>' + trongDong(chu) +
    '</span></span><span aria-hidden="true">→</span></a>';
  async function trangChu(o) {
    const [ds, sai] = await Promise.all([danhMuc(), namCau()]);
    if (!o.isConnected) return;
    const moi = chonMoi(ds), on = chonOn(ds);
    const nut = [
      moi && viec(moi.href, 'Bài mới · ' + moi.ten, moi.b.tieuDe, moi.b.nhan),
      on && viec(on.href, 'Đến lúc ôn · ' + on.ten, on.b.tieuDe, on.b.nhan),
      sai.length && viec('#hoc/on-sai', 'Sổ câu sai', 'Luyện lại ' + sai.length + ' câu', 'Chấm ngay từng câu')
    ].filter(Boolean);
    o.innerHTML = '<div class="hom-dau"><h1>Hôm nay học gì?</h1><span class="eyebrow">' +
      ngay().toLocaleDateString('vi-VN', {weekday:'long',day:'numeric',month:'long'}) + '</span></div>' +
      '<div class="viec-hoc">' + (nut.join('') || 'Hôm nay đã xong. Em có thể chọn bài bên dưới để đọc lại.') + '</div>';
    H.veTex(o);
  }

  async function mo(duoi, app, con) {
    const [ten, ma] = duoi.split('/');
    const ve = trang.get(ten);
    if (!ve) { location.hash = ''; return; }
    const o = document.createElement('section');
    o.className = 'trang-hoc';
    await ve(o, ma);
    if (!con()) return;
    document.title = (o.querySelector('h1')?.textContent || 'Ôn tập') + ' · ALLIN10';
    app.replaceChildren(o);
    H.veTex(o);
  }

  trang.set('on-sai', async o => {
    const ds = await namCau();
    o.innerHTML = '<div class="hom-dau"><h1>Ôn câu sai hôm nay</h1><a href="#">Về trang chủ</a></div>' +
      '<p class="nen-nho" role="status">' + (ds.length ? 'Làm đúng để gỡ câu khỏi sổ tay.' : 'Chưa có câu cần ôn.') + '</p>';
    let xong = 0, dung = 0;
    await Promise.all(ds.map(async (x,i) => {
      const { p, c, ma, key } = x;
      const vung = document.createElement('article');
      vung.className = 'editorial-card cau-ngay';
      o.append(vung);
      const hinh = await K.layHinh(ma, D.hinhTrongDe({ phan: [{ cau: [c] }] }), new Map());
      const tl = { 0: {} };
      let da = false;
      function ve() {
        vung.innerHTML = '<a class="bai-nhan" href="#' + ma + '--cau-sai">' + thoat(x.ten) + ' · Đề ' +
          H.hai(x.so) + ' · Phần ' + p.so + '</a>' +
          H.veCau(p, 0, c, i, { tl, mo: () => da, khoa: da, hinh: H.taoHinh(hinh), cheDo: 'practice' });
        if (vung.isConnected) H.veTex(vung);
      }
      function cham() {
        if (da) return;
        const v = tl[0][i];
        if (v == null || (typeof v === 'string' && !v.trim()) || (p.loai === 'ds' && Object.keys(v).length < c.y.length)) {
          o.querySelector('[role=status]').textContent = 'Em chọn đủ các ý hoặc nhập đáp số trước nhé.';
          return;
        }
        const tt = docTt(ma);
        da = true; xong++;
        if (D.chamCau(p,c,v).dung) { dung++; delete tt.sai[key]; }
        else tt.sai[key] = { luc: Date.now(), v };
        const kq = o.querySelector('[role=status]');
        kq.textContent = 'Đã làm ' + xong + '/' + ds.length + ' · Đúng ' + dung + ' câu.';
        try { localStorage.setItem(window.SaoLuu.MON + ma, JSON.stringify(tt)); }
        catch { kq.textContent += ' Trình duyệt chưa lưu được.'; }
        ve();
      }
      vung.addEventListener('input', e => { e.stopPropagation(); tl[0][i] = e.target.value; });
      vung.addEventListener('keydown', e => {
        if (e.key === 'Enter' && e.target.matches('input')) { e.stopPropagation(); cham(); }
      });
      vung.addEventListener('click', e => {
        const d = e.target.closest('button')?.dataset;
        if (!d || da) return;
        e.stopPropagation();
        if (d.v === 'chon') tl[0][i] = +d.i;
        if (d.v === 'dungsai') {
          (tl[0][i] ||= {})[d.i] = d.gt === '1';
          if (Object.keys(tl[0][i]).length < c.y.length) { ve(); return; }
        }
        cham();
      });
      ve();
    }));
  });
  window.Hoc = { khoiTao, nhacOn, danhMuc, khoa, ngay, congNgay, trangChu, trang, mo };
})();
