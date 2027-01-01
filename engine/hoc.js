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
    // Tiếp tục lộ trình đã học xong bài gần nhất, rồi mới tới môn chỉ mở xem. Lần đầu ưu tiên bài học từ gốc.
    const cac = ds.filter(x => x.ds.some(b => !b.luc));
    const moi = x => Math.max(0, ...x.ds.map(b => b.luc || 0));
    const diem = x => moi(x) ? 2 : x.ds.some(b => b.b.khoa === x.tt.bai) ? 1 : 0;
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
      if (S.ghiBang(ON, id, { hoc, bac, goc })) { DongHoHoc.ghiNgay(); nhacOn(vung,id,hoc); }
      else o.textContent = 'Chưa lưu được. Hãy kiểm tra quyền lưu của trình duyệt.';
    };
  }

  // Năm câu mới sai nhất, gồm câu trong đề và câu hỏi nhanh.
  // Chỉ tải các đề thực sự có câu sai. Bỏ qua tham chiếu cũ tới câu đã rút.
  async function namCau(choBai = danhMuc()) {
    const nhanh = Nhanh.dsSai((await choBai).flatMap(x => x.ds))
      .map(x => ({ ma: x.bai.ma, ten: x.bai.ten, luc: x.luc, nhanh: x, p: Nhanh.PHAN, c: x.c }));
    const nguon = cacMon.flatMap(({ ma, mon }) => Object.entries(docTt(ma).sai)
      .map(([key, s]) => ({ ma, ten: mon.tenNgan, key, luc: s.luc }))).concat(nhanh).sort((a,b) => b.luc - a.luc);
    const ds = [], de = new Map();
    for (const x of nguon) {
      if (ds.length === 5) break;
      if (x.nhanh) { ds.push(x); continue; }
      const [so, pi, ci] = x.key.split('-').map(Number), id = x.ma + '/' + so;
      if (!de.has(id)) {
        const raw = await K.layChu(K.goc(x.ma) + 'de/' + K.tenDe(so), true).catch(() => null);
        const r = raw && D.docDe(raw);
        de.set(id, r && !r.loi.length ? r.de : null);
      }
      const p = de.get(id)?.phan[pi], c = p?.cau[ci];
      if (c && p.loai !== 'tl') ds.push({ ...x, so, p, c });
    }
    return ds;
  }

  const viec = (href, loai, ten, chu) => '<a class="viec" href="' + href + '"><span><small>' +
    thoat(loai) + '</small><strong>' + trongDong(ten) + '</strong><span>' + trongDong(chu) +
    '</span></span><span aria-hidden="true">→</span></a>';
  async function trangChu(o) {
    const choBai = danhMuc();
    const [ds, sai] = await Promise.all([choBai, namCau(choBai)]);
    if (!o.isConnected) return;
    const kh = keHoach();
    const uuTien = ds.filter(x => x.ma === kh?.mon);
    const moi = chonMoi(uuTien) || chonMoi(ds), on = chonOn(ds);
    const nut = [
      moi && viec(moi.href, 'Bài mới · ' + moi.ten, moi.b.tieuDe, moi.b.nhan),
      on && viec(on.href, 'Đến lúc ôn · ' + on.ten, on.b.tieuDe, on.b.nhan),
      sai.length && viec('#hoc/on-sai', 'Sổ câu sai', 'Luyện lại ' + sai.length + ' câu', 'Chấm ngay từng câu')
    ].filter(Boolean);
    o.innerHTML = '<div class="hom-dau"><h1>Hôm nay học gì?</h1><span class="eyebrow">' +
      ngay().toLocaleDateString('vi-VN', {weekday:'long',day:'numeric',month:'long'}) + '</span></div>' +
      '<div class="viec-hoc">' + (nut.join('') || 'Hôm nay đã xong. Em có thể chọn bài bên dưới để đọc lại.') + '</div>';
    const congCu = [
      ['tim','Tìm bài học','M17 17l5 5 M18 10a8 8 0 1 1-16 0a8 8 0 1 1 16 0'],
      ['ke-hoach','Kế hoạch của em','M3 5h18v16H3z M3 10h18 M8 3v4 M16 3v4 M8 15l3 3 5-5'],
      ['lop','Lớp học online','M2 4h20v13H2z M12 17v4 M7 21h10 M10 8l5 3-5 3z'],
      ['ghi','Ghi chú','M4 3h16v13l-5 5H4z M15 21v-5h5 M8 8h8 M8 12h6'],
      ['thong-ke','Thống kê','M3 21V3 M3 21h18 M8 17v-5 M13 17V6 M18 17V9'],
      ['diem','Sổ điểm thi thử','M3 3v18h18 M6 15l5-6 4 3 6-8 M16 4h5v5'],
      ['tuan','Báo cáo tuần','M5 2h10l4 4v16H5z M14 2v5h5 M9 11h6 M9 15h6'],
      ['cai','Học ngoại tuyến','M12 2v13 M6 9l6 6 6-6 M3 15v6h18v-6']
    ];
    o.insertAdjacentHTML('beforeend','<nav class="cong-cu-hoc" aria-label="Công cụ học tập"><span class="tuan" data-tuan></span>' +
      congCu.map(([duong,ten,hinh])=>'<a class="btn" href="#hoc/'+duong+'"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+hinh+'"/></svg>'+ten+'</a>').join('')+'</nav>');
    BanHoc.gan(o);
    DongHoHoc.veTuan();
    if (kh && uuTien.length) {
      const lich = await ngayThi();
      const chia = chiaBai(uuTien, kh, lich);
      o.querySelector('.cong-cu-hoc').insertAdjacentHTML('beforeend','<span class="che-chu">' + thoat(chia.tom) + '</span>');
    }
    H.veTex(o);
  }

  const KH = 'ontap.ke-hoach';
  const keHoach = () => S.docBang(KH).em;
  async function ngayThi() {
    const lich = await K.layLich().catch(() => null);
    if (!lich) return [];
    return LichThi.moiMoc(lich).filter(m => m.tu > ngay() && /^(?:ngày )?thi\s/i.test(m.chu))
      .map(m => ({ id: m.k.ma + '/' + m.chu, chu: m.chu, ngay: m.tu, tt: m.ttChu }));
  }
  function chiaBai(ds, kh, lich) {
    const thi = lich.find(x => x.id === kh.thi) || lich.find(x => x.id.startsWith('tot-nghiep/')) || lich[0];
    const con = ds.filter(x => x.ma === kh.mon).flatMap(x => x.ds).filter(x => !x.luc);
    const buoi = [];
    const nay = ngay();
    const den = thi?.ngay || congNgay(nay, 7);
    for (let d = nay; d < den; d = new Date(congNgay(d,1))) {
      if (!kh.nghi.includes(d.getDay())) buoi.push(d);
    }
    const nghi = kh.nghi.includes(nay.getDay());
    const moiBuoi = buoi.length ? Math.ceil(con.length / buoi.length) : 0;
    const tom = !con.length ? 'Đã học hết môn ưu tiên.' : !buoi.length ? 'Em có thể chọn thêm ngày học.' :
      (nghi ? 'Hôm nay nghỉ. Buổi tới' : 'Hôm nay') + ' dành ' + kh.phut + ' phút cho ' + moiBuoi + ' bài.';
    // Chia đều theo số ngày học thực tế, không để bài nào rơi sau kì thi.
    const dsBuoi = buoi.map((d, i) => {
      const a = Math.ceil(i * con.length / buoi.length), b = Math.ceil((i+1) * con.length / buoi.length);
      return { d, bai: con.slice(a,b) };
    });
    return { thi, tom, dsBuoi, so: con.length };
  }
  trang.set('ke-hoach', async o => {
    const [ds, lich] = await Promise.all([danhMuc(), ngayThi()]);
    const kh = keHoach() || { mon: 'toan-12', phut: 30, nghi: [] };
    const mac = chiaBai(ds,kh,lich);
    const lua = (v,t,ch) => '<option value="' + D.thoatThuocTinh(v) + '"' + (ch ? ' selected' : '') + '>' + thoat(t) + '</option>';
    o.innerHTML = '<div class="hom-dau"><h1>Kế hoạch của em</h1><a href="#lich-thi">Xem lịch thi</a></div>' +
      '<form class="editorial-card ke-hoach"><div class="hang"><label class="truong">Môn ưu tiên<select name="mon">' +
      cacMon.map(x => lua(x.ma,x.mon.tenNgan,kh.mon === x.ma)).join('') +
      '</select></label><label class="truong">Thời gian mỗi ngày<select name="phut">' +
      [30,60,90].map(n => lua(n,n+' phút',n === kh.phut)).join('') +
      '</select></label><label class="truong">Học tới trước ngày<select name="thi">' +
      (lich.map(x => lua(x.id,x.chu+' · '+x.ngay.toLocaleDateString('vi-VN')+' ('+x.tt+')',x===mac.thi)).join('') || lua('','Chưa có ngày thi · chia tuần tới',true)) +
      '</select></label></div><fieldset><legend>Ngày nghỉ mỗi tuần</legend><div class="hang">' +
      [1,2,3,4,5,6,0].map(n => '<label class="lt-viec"><input type="checkbox" name="nghi" value="' + n +
        '"' + (kh.nghi.includes(n) ? ' checked' : '') + '><span>' + (n ? 'Thứ '+(n+1) : 'Chủ nhật') + '</span></label>').join('') +
      '</div></fieldset><div class="hang"><button class="btn btn-primary">Lưu kế hoạch</button><span role="status"></span></div></form>' +
      '<section id="lichHoc"></section>';
    const f = o.querySelector('form');
    function xem(luu) {
      const d = new FormData(f);
      const x = { mon: d.get('mon'), phut: +d.get('phut'), thi: d.get('thi'), nghi: d.getAll('nghi').map(Number) };
      f.querySelector('[role=status]').textContent = luu ? (S.ghiBang(KH,'em',x) ? 'Đã lưu trên máy.' : 'Chưa lưu được.') : 'Xem trước';
      const { tom, so, dsBuoi } = chiaBai(ds, x, lich);
      o.querySelector('#lichHoc').innerHTML = '<h2>' + tom + '</h2><p class="che-chu">Còn ' + so + ' bài · ' +
        dsBuoi.length + ' ngày học. Lịch tự chia lại theo những bài còn lại mỗi lần em mở. Buổi trống dành để ôn.</p>' +
        dsBuoi.map(({ d, bai }) => '<details class="buoi"' + (+d === +dsBuoi[0].d ? ' open' : '') + '><summary>' +
          d.toLocaleDateString('vi-VN',{weekday:'long',day:'numeric',month:'numeric'}) +
          (bai.length ? ' · ' + bai.length + ' bài · khoảng ' + Math.max(1,Math.floor(x.phut/bai.length)) + ' phút/bài' : ' · Ôn lại') +
          '</summary>' + (bai.map(b => '<a href="' + b.href + '">' + thoat(b.ten) + ' · ' + H.tenBai(b.b) + '</a>').join('') ||
          '<a href="#">Về trang chủ chọn bài ôn</a>') + '</details>').join('');
      H.veTex(o);
    }
    f.onchange = () => xem(false);
    f.onsubmit = e => { e.preventDefault(); xem(true); };
    xem(false);
  });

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

  // Kết quả ôn lại một câu trong đề
  function ghiDe(ma, key, v, dat) {
    const tt = docTt(ma);
    ThongKeHoc.luyen(ma,key,dat);
    if (dat) delete tt.sai[key];
    else tt.sai[key] = { luc: Date.now(), v };
    try { localStorage.setItem(window.SaoLuu.MON + ma, JSON.stringify(tt)); return true; }
    catch { return false; }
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
        vung.innerHTML = '<a class="bai-nhan" href="#' + ma + '--cau-sai">' + thoat(x.ten) + (x.nhanh
          ? ' · Câu hỏi nhanh' + (x.nhanh.bai.b.nhan ? ' · ' + trongDong(x.nhanh.bai.b.nhan) : '')
          : ' · Đề ' + H.hai(x.so) + ' · Phần ' + p.so) + '</a>' +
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
        const dat = D.chamCau(p,c,v).dung;
        da = true; xong++; if (dat) dung++;
        DongHoHoc.ghiNgay();
        const kq = o.querySelector('[role=status]');
        kq.textContent = 'Đã làm ' + xong + '/' + ds.length + ' · Đúng ' + dung + ' câu.';
        if (!(x.nhanh ? Nhanh.onLai(x.nhanh,v) : ghiDe(ma,key,v,dat))) kq.textContent += ' Trình duyệt chưa lưu được.';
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
