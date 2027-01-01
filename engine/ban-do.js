/* =========================================================================
   BAN-DO.JS: đọc du-lieu/ban-do.txt và du-lieu/dau-vao.txt, tính toán
   trạng thái kĩ năng (UMD, phần tính toán thuần không đụng tới màn hình,
   nhận nay từ ngoài vào).
   Khóa lưu: ontap.ki-nang (trạng thái từng kĩ năng), ontap.dau-vao (bài đầu vào).
   ========================================================================= */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(require('./doc-de.js'));
  } else {
    root.BanDo = factory(root.DocDe);
  }
})(typeof self !== 'undefined' ? self : this, function (D) {
  'use strict';

  const KHOA = 'ontap.ki-nang';
  const KHOA_DV = 'ontap.dau-vao';
  const MOC_ON = [2, 7, 21];
  const RE_MA = /^[A-Z][A-Z0-9]*-\d{2}$/;
  const KI_THI_HOP_LE = new Set(['TN', 'QDA', 'VACT']);

  const dauNgay = (luc) => {
    const d = new Date(luc);
    return +new Date(d.getFullYear(), d.getMonth(), d.getDate());
  };
  const congNgay = (luc, n) => {
    const d = new Date(dauNgay(luc));
    d.setDate(d.getDate() + n);
    return +d;
  };

  // Đọc du-lieu/ban-do.txt: mã | tên | bài học | cần trước | kì thi | ưu tiên
  function doc(raw) {
    const ds = [], byMa = new Map(), loi = [], canhBao = [];
    const dongList = D.chuanHoa(raw).split('\n');
    dongList.forEach((goc, i) => {
      const dong = i + 1;
      const l = goc.trim();
      if (!l || l.startsWith('#')) return;
      // Dùng dấu " | " (có khoảng trắng hai bên) để giữ nguyên dấu | bên trong khóa bài như "Chương I|Bài 1.1"
      const cot = l.split(/\s+\|\s+/).map((x) => x.trim());
      if (cot.length !== 6) {
        loi.push({ dong, chu: 'Dòng bản đồ phải có đúng 6 cột ngăn bằng | (mã | tên | bài học | cần trước | kì thi | ưu tiên).' });
        return;
      }
      const [ma, ten, baiHoc, canTruocChu, kiThiChu, uuTienChu] = cot;
      if (!RE_MA.test(ma)) {
        loi.push({ dong, chu: 'Mã kĩ năng "' + ma + '" chưa đúng dạng (ví dụ T-01, L-05).' });
        return;
      }
      if (byMa.has(ma)) {
        loi.push({ dong, chu: 'Trùng mã kĩ năng "' + ma + '".' });
        return;
      }
      if (!ten || !baiHoc || !baiHoc.includes('/')) {
        loi.push({ dong, chu: 'Kĩ năng ' + ma + ': thiếu tên hoặc mã bài học chưa đúng dạng <môn>/bai/<khóa> hoặc <môn>/nen/<khóa>.' });
        return;
      }
      const canTruoc = canTruocChu === '-' || !canTruocChu
        ? []
        : canTruocChu.split(',').map((x) => x.trim()).filter(Boolean);
      const kiThi = kiThiChu.split(',').map((x) => x.trim()).filter(Boolean);
      if (!kiThi.length || kiThi.some((k) => !KI_THI_HOP_LE.has(k))) {
        loi.push({ dong, chu: 'Kĩ năng ' + ma + ': cột kì thi chỉ nhận TN, QDA, VACT.' });
        return;
      }
      const uuTien = Number(uuTienChu);
      if (![1, 2, 3].includes(uuTien)) {
        loi.push({ dong, chu: 'Kĩ năng ' + ma + ': ưu tiên phải là 1, 2 hoặc 3.' });
        return;
      }
      const item = {
        ma,
        mon: baiHoc.split('/')[0],
        ten,
        baiHoc,
        canTruoc,
        kiThi,
        uuTien,
        thuTu: ds.length,
        dong
      };
      ds.push(item);
      byMa.set(ma, item);
    });

    // Kiểm tra cần trước tồn tại
    for (const k of ds) {
      for (const p of k.canTruoc) {
        if (!byMa.has(p)) {
          loi.push({ dong: k.dong, chu: 'Kĩ năng ' + k.ma + ' cần trước "' + p + '" nhưng mã này không tồn tại.' });
        }
      }
    }

    // Phát hiện vòng lặp bằng DFS 3 màu (0: chưa thăm, 1: đang thăm, 2: xong)
    const mau = new Map();
    const daBaoVong = new Set();
    function dfs(ma, duong) {
      mau.set(ma, 1);
      const k = byMa.get(ma);
      if (k) {
        for (const p of k.canTruoc) {
          if (!byMa.has(p)) continue;
          if (mau.get(p) === 1) {
            const key = [ma, p].sort().join('->');
            if (!daBaoVong.has(key)) {
              daBaoVong.add(key);
              loi.push({ dong: k.dong, chu: 'Vòng lặp phụ thuộc phát hiện qua ' + duong.concat(p).join(' -> ') + '.' });
            }
          } else if (!mau.get(p)) {
            dfs(p, duong.concat(p));
          }
        }
      }
      mau.set(ma, 2);
    }
    for (const k of ds) {
      if (!mau.get(k.ma)) dfs(k.ma, [k.ma]);
    }

    return { ds, byMa, loi, canhBao };
  }

  // Đọc du-lieu/dau-vao.txt thành 4 phần, tái dùng bộ đọc DocDe.docDe cho từng câu
  function docDauVao(raw) {
    const loi = [], canhBao = [], phan = [];
    const dongList = D.chuanHoa(raw).split('\n');
    const khoiPhan = [];
    let hien = null;
    dongList.forEach((l, i) => {
      if (/^\s*#(\s|$)/.test(l)) return;
      const m = l.match(/^\s*PHẦN\s+([IVX]+|\d+)\s*[.:\-–]?\s*(.*)$/u);
      if (m) {
        const pm = m[2].match(/\((\d+)\s*phút\)/iu);
        hien = {
          so: m[1],
          tieuDe: m[2].replace(/\(\s*\d+\s*phút\s*\)/iu, '').trim(),
          phut: pm ? Number(pm[1]) : 15,
          dong: i + 1,
          lines: []
        };
        khoiPhan.push(hien);
        return;
      }
      if (hien) hien.lines.push(l);
    });

    khoiPhan.forEach((kp) => {
      const kq = D.docDe('PHẦN I. Trắc nghiệm (3 điểm)\n' + kp.lines.join('\n'));
      kq.loi.forEach((x) => loi.push({ dong: kp.dong + Math.max(0, x.dong - 1), chu: 'Phần ' + kp.so + ': ' + x.chu }));
      const cau = (kq.de.phan[0]?.cau || []).map((c) => {
        const ma = c.the.find((t) => RE_MA.test(t)) || '';
        const muc = c.the.find((t) => !RE_MA.test(t)) || '';
        return { ...c, ma, muc, dong: kp.dong + Math.max(0, c.dong - 1) };
      });
      phan.push({ so: kp.so, tieuDe: kp.tieuDe, phut: kp.phut, cau });
    });

    if (phan.length !== 4) {
      loi.push({ dong: 1, chu: 'Bài đầu vào cần đủ 4 phần (hiện có ' + phan.length + ').' });
    }
    phan.forEach((p) => {
      if (p.cau.length !== 12) loi.push({ dong: 1, chu: 'Phần ' + p.so + ' (' + p.tieuDe + ') cần đủ 12 câu (hiện có ' + p.cau.length + ').' });
      p.cau.forEach((c) => {
        if (!c.ma) loi.push({ dong: c.dong, chu: 'Phần ' + p.so + ' Câu ' + c.so + ' thiếu thẻ mã kĩ năng (ví dụ [T-01 | Dễ]).' });
        if (c.luaChon.length !== 4 || new Set(c.luaChon).size !== 4) loi.push({ dong: c.dong, chu: 'Phần ' + p.so + ' Câu ' + c.so + ' cần 4 lựa chọn khác nhau.' });
        if (!c.loiGiai) loi.push({ dong: c.dong, chu: 'Phần ' + p.so + ' Câu ' + c.so + ' thiếu Lời giải.' });
      });
    });

    return { phan, loi, canhBao };
  }

  // Trả về danh sách tất cả kĩ năng cần trước (bắc cầu) của một mã
  function layTatCaCanTruoc(byMa, ma) {
    const out = new Set();
    const stack = [...(byMa.get(ma)?.canTruoc || [])];
    while (stack.length) {
      const p = stack.pop();
      if (out.has(p) || !byMa.has(p)) continue;
      out.add(p);
      for (const q of byMa.get(p).canTruoc) {
        if (!out.has(q)) stack.push(q);
      }
    }
    return [...out];
  }

  // Chấm bài đầu vào:
  // - Đúng một kĩ năng => các kĩ năng cần trước được coi là tạm vững (trừ khi đã sai/chưa học tường minh).
  // - Sai hoặc "chua-hoc" => đánh dấu hổng, các kĩ năng cần trước KHÔNG tự coi là vững (vẫn phải kiểm).
  // Trả về: { vung, hong, tamVung, chuaKiem, batDau }
  function chamDauVao(skills, ketQuaCau) {
    const byMa = new Map(skills.map((k) => [k.ma, k]));
    const hongSet = new Set();
    const dungSet = new Set();
    const tamVungSet = new Set();

    const danhSach = Array.isArray(ketQuaCau)
      ? ketQuaCau
      : Object.entries(ketQuaCau || {}).map(([ma, kq]) => ({ ma, kq }));

    for (const item of danhSach) {
      if (!item || !byMa.has(item.ma)) continue;
      if (item.kq === 'sai' || item.kq === 'chua-hoc') {
        hongSet.add(item.ma);
        dungSet.delete(item.ma);
      } else if (item.kq === 'dung' && !hongSet.has(item.ma)) {
        dungSet.add(item.ma);
      }
    }

    // Lan truyền tạm vững ngược về cần trước cho mọi kĩ năng làm đúng
    for (const ma of dungSet) {
      for (const p of layTatCaCanTruoc(byMa, ma)) {
        if (!hongSet.has(p) && !dungSet.has(p)) {
          tamVungSet.add(p);
        }
      }
    }

    const vungSet = new Set([...dungSet, ...tamVungSet]);
    const chuaKiemSet = new Set();
    // Với các kĩ năng hổng, những kĩ năng cần trước chưa vững cần được kiểm lại
    for (const ma of hongSet) {
      for (const p of layTatCaCanTruoc(byMa, ma)) {
        if (!vungSet.has(p) && !hongSet.has(p)) {
          chuaKiemSet.add(p);
        }
      }
    }

    // Kĩ năng nên bắt đầu: chưa vững (ưu tiên hổng hoặc cần trước chưa vững của kĩ năng hổng)
    // và mọi kĩ năng cần trước của nó đều đã vững (hoặc không có cần trước).
    const ungVien = skills.filter((k) => !vungSet.has(k.ma));
    const sanSang = ungVien.filter((k) => k.canTruoc.every((p) => vungSet.has(p)));
    const uuTienBatDau = sanSang.filter((k) => hongSet.has(k.ma) || chuaKiemSet.has(k.ma));
    const danhSachBatDau = (uuTienBatDau.length ? uuTienBatDau : sanSang)
      .slice()
      .sort((a, b) => a.uuTien - b.uuTien || (hongSet.has(b.ma) ? 1 : 0) - (hongSet.has(a.ma) ? 1 : 0) || a.thuTu - b.thuTu);

    const theoThuTu = (s) => skills.filter((k) => s.has(k.ma)).map((k) => k.ma);
    const vung = theoThuTu(vungSet);
    const hong = theoThuTu(hongSet);
    const tamVung = theoThuTu(tamVungSet);
    const chuaKiem = theoThuTu(chuaKiemSet);
    const batDau = danhSachBatDau.map((k) => k.ma);

    return {
      vung,
      hong,
      tamVung,
      chuaKiem,
      batDau: batDau.length ? batDau : (skills[0] ? [skills[0].ma] : [])
    };
  }

  // Cập nhật trạng thái một kĩ năng sau một câu luyện / hỏi nhanh / ôn tập.
  // Luật 2 (Gói 3 dùng chung): đạt khi đúng ít nhất 4 trong 5 câu khác nhau gần nhất.
  // Trượt 2 lần liền khi chưa đạt (hoặc ôn sai 2 lần) sẽ báo về cần trước.
  // Nhận nay từ ngoài vào để hàm thuần và kiểm thử được qua nửa đêm.
  function capNhatTrangThai(cu, dung, nay, cheDo = 'hoc', cauId = '') {
    const rec = {
      dat: !!cu?.dat,
      lichSu: Array.isArray(cu?.lichSu) ? cu.lichSu.slice(-5) : [],
      onMoc: Number.isInteger(cu?.onMoc) ? cu.onMoc : 0,
      hanOn: typeof cu?.hanOn === 'number' ? cu.hanOn : 0,
      truotLien: Number.isInteger(cu?.truotLien) ? cu.truotLien : 0,
      tamVung: !!cu?.tamVung,
      hong: !!cu?.hong,
      nguon: cheDo === 'on' ? 'on' : 'hoc',
      luc: nay
    };
    const ls = rec.lichSu.slice();
    ls.push(dung ? 1 : 0);
    rec.lichSu = ls.slice(-5);

    if (cheDo === 'on') {
      if (dung) {
        rec.truotLien = 0;
        rec.hong = false;
        rec.tamVung = false;
        rec.dat = true;
        rec.onMoc = Math.min(3, rec.onMoc + 1);
        rec.hanOn = rec.onMoc < MOC_ON.length ? congNgay(nay, MOC_ON[rec.onMoc]) : 0;
      } else {
        // Ôn sai quay lại mốc 2 ngày tính theo ngày máy
        rec.truotLien += 1;
        rec.onMoc = 0;
        rec.hanOn = congNgay(nay, MOC_ON[0]);
      }
      return rec;
    }

    const tong = rec.lichSu.length;
    const soDung = rec.lichSu.filter((v) => v === 1).length;
    if (dung) {
      rec.truotLien = 0;
      if (tong >= 5 && soDung >= 4) {
        rec.dat = true;
        rec.hong = false;
        rec.tamVung = false;
        rec.onMoc = 0;
        rec.hanOn = congNgay(nay, MOC_ON[0]);
      }
    } else {
      rec.truotLien += 1;
      if (tong >= 5 && soDung < 4) {
        rec.dat = false;
        rec.hong = true;
      }
    }
    void cauId;
    return rec;
  }

  // Nhóm môn theo 5 tỉ lệ ở mục 1
  function nhomMon(skill) {
    if (skill.mon === 'toan-12') return 'toan';
    if (skill.mon === 'vat-li-12') return 'li';
    if (skill.mon === 'hoa-hoc-12') return 'hoa';
    if (skill.mon === 'ngu-van-12') return 'van';
    if (skill.mon === 'v-act') return 'anh-lg';
    return 'khac';
  }

  // Giao diện #hoc/dau-vao (chỉ gắn khi chạy trong trình duyệt)
  function ganTrang() {
    if (typeof window === 'undefined' || !window.Hoc || !window.SaoLuu || !window.Kho) return;
    const S = window.SaoLuu, H = window.HienThi, K = window.Kho;
    let nhoBanDo = null, nhoDauVao = null;
    let timerDv = null;

    const dungTimer = () => { if (timerDv) { clearInterval(timerDv); timerDv = null; } };
    const formatGio = (g) => {
      const s = Math.max(0, Math.ceil(g));
      return H.hai(Math.floor(s / 60)) + ':' + H.hai(s % 60);
    };

    async function taiDuLieu() {
      if (!nhoBanDo) {
        const chu = await K.layChu('du-lieu/ban-do.txt');
        nhoBanDo = chu ? doc(chu) : { ds: [], byMa: new Map(), loi: [] };
      }
      if (!nhoDauVao) {
        const chu = await K.layChu('du-lieu/dau-vao.txt');
        nhoDauVao = chu ? docDauVao(chu) : { phan: [], loi: [] };
      }
      return { banDo: nhoBanDo, dauVao: nhoDauVao };
    }

    function luuKetQuaVaoKiNang(skills, allDv, dvData) {
      const kqCau = [];
      dvData.phan.forEach((p, pi) => {
        const st = allDv['phan-' + pi];
        if (!st || !st.daNop) return;
        p.cau.forEach((c, ci) => {
          const chon = st.chon[ci];
          if (chon === undefined) return;
          if (chon === 'chua-hoc') kqCau.push({ ma: c.ma, kq: 'chua-hoc' });
          else kqCau.push({ ma: c.ma, kq: chon === c.dung ? 'dung' : 'sai' });
        });
      });
      if (!kqCau.length) return null;
      const r = chamDauVao(skills, kqCau);
      const nay = Date.now();
      const hienTai = S.docBang(KHOA);
      for (const ma of r.vung) {
        const cu = hienTai[ma];
        if (cu?.dat && !cu.tamVung) continue; // không ghi đè kĩ năng đã học đạt thật
        const laTam = r.tamVung.includes(ma);
        S.ghiBang(KHOA, ma, {
          dat: !laTam ? true : !!cu?.dat,
          lichSu: cu?.lichSu || [],
          onMoc: cu?.onMoc || 0,
          hanOn: cu?.hanOn || 0,
          truotLien: 0,
          tamVung: laTam,
          hong: false,
          nguon: 'dau-vao',
          luc: nay
        });
      }
      for (const ma of r.hong) {
        const cu = hienTai[ma];
        if (cu?.dat && !cu.tamVung && cu.nguon === 'hoc') continue;
        S.ghiBang(KHOA, ma, {
          dat: false,
          lichSu: cu?.lichSu || [],
          onMoc: 0,
          hanOn: 0,
          truotLien: cu?.truotLien || 0,
          tamVung: false,
          hong: true,
          nguon: 'dau-vao',
          luc: nay
        });
      }
      return r;
    }

    function veKetQuaPanel(skills, baiMap, r) {
      if (!r) return '';
      const byMa = new Map(skills.map((k) => [k.ma, k]));
      const dong = (ma) => {
        const k = byMa.get(ma);
        if (!k) return '';
        const b = baiMap.get(k.baiHoc);
        const nhanTam = r.tamVung.includes(ma) ? ' <span class="nen-muc">Tạm vững</span>' : '';
        return '<li>' + (b ? '<a href="' + b.href + '">' + D.thoat(k.ma + ' · ' + k.ten) + '</a>' : D.thoat(k.ma + ' · ' + k.ten)) + nhanTam + '</li>';
      };
      return '<section class="editorial-card dv-ket-qua">' +
        '<h2>Kết quả đầu vào</h2>' +
        '<div class="dv-3cot">' +
        '<div><h3>Đã vững (' + r.vung.length + ')</h3><ul>' + (r.vung.map(dong).join('') || '<li class="nen-nho">Chưa có kĩ năng nào.</li>') + '</ul></div>' +
        '<div><h3>Đang hổng (' + r.hong.length + ')</h3><ul>' + (r.hong.map(dong).join('') || '<li class="nen-nho">Không phát hiện lỗ hổng.</li>') + '</ul></div>' +
        '<div><h3>Nên bắt đầu từ đâu (' + r.batDau.length + ')</h3><ul>' + r.batDau.slice(0, 6).map(dong).join('') + '</ul></div>' +
        '</div></section>';
    }

    window.Hoc.trang.set('dau-vao', async (o) => {
      dungTimer();
      const [{ banDo, dauVao }, dm] = await Promise.all([taiDuLieu(), window.Hoc.danhMuc()]);
      const baiMap = new Map(dm.flatMap((x) => x.ds).map((b) => [b.id, b]));
      const baiDau = baiMap.get(banDo.ds[0]?.baiHoc)?.href || '#toan-12--nen-1';

      if (banDo.loi.length || dauVao.loi.length) {
        o.innerHTML = '<div class="editorial-card bao-loi"><h2>Chưa đọc được bài đầu vào</h2>' + H.veLoi([...banDo.loi, ...dauVao.loi]) + '</div>';
        return;
      }

      let dangMo = -1;
      function tongKet() {
        const allDv = S.docBang(KHOA_DV);
        const kqCau = [];
        dauVao.phan.forEach((p, pi) => {
          const st = allDv['phan-' + pi];
          if (!st?.daNop) return;
          p.cau.forEach((c, ci) => {
            const v = st.chon[ci];
            if (v === 'chua-hoc') kqCau.push({ ma: c.ma, kq: 'chua-hoc' });
            else if (v !== undefined) kqCau.push({ ma: c.ma, kq: v === c.dung ? 'dung' : 'sai' });
          });
        });
        return kqCau.length ? chamDauVao(banDo.ds, kqCau) : null;
      }

      function veTong() {
        dungTimer();
        const allDv = S.docBang(KHOA_DV);
        const kq = tongKet();
        o.innerHTML = '<div class="dau-vao">' +
          '<div class="hom-dau"><h1>Bài kiểm tra đầu vào</h1><a class="btn" data-dv-bo-qua href="' + baiDau + '">Bỏ qua, học từ đầu</a></div>' +
          '<p class="nen-nho">Gồm 4 phần, mỗi phần 12 câu (15 phút). Em làm rải nhiều ngày được, đóng trang mở lại vẫn còn. Câu nào chưa từng học thì bấm <strong>Chưa học</strong>, đừng đoán bừa.</p>' +
          '<div class="mon-grid dv-grid">' + dauVao.phan.map((p, pi) => {
            const st = allDv['phan-' + pi];
            const daLam = st ? Object.keys(st.chon).length : 0;
            const conLai = st ? st.conLai : p.phut * 60;
            const nhanTt = st?.daNop ? 'Đã nộp' : daLam ? 'Đang làm dở' : 'Chưa bắt đầu';
            return '<article class="editorial-card dv-phan">' +
              '<div class="cluster-tag">Phần ' + D.thoat(p.so) + ' · ' + p.phut + ' phút</div>' +
              '<h2>' + D.thoat(p.tieuDe) + '</h2>' +
              '<p class="nen-nho">' + nhanTt + ' · ' + daLam + '/' + p.cau.length + ' câu · còn ' + formatGio(conLai) + '</p>' +
              '<button type="button" class="btn btn-primary" data-dv-mo="' + pi + '">' +
              (st?.daNop ? 'Xem / làm lại' : daLam ? 'Làm tiếp' : 'Bắt đầu phần này') + '</button>' +
              '</article>';
          }).join('') + '</div>' +
          veKetQuaPanel(banDo.ds, baiMap, kq) +
          '</div>';
      }

      function vePhan(pi) {
        dungTimer();
        const p = dauVao.phan[pi];
        const key = 'phan-' + pi;
        const allDv = S.docBang(KHOA_DV);
        const st = allDv[key] || { chon: {}, conLai: p.phut * 60, daNop: false };
        const luuSt = () => S.ghiBang(KHOA_DV, key, st);
        if (!allDv[key]) luuSt();

        o.innerHTML = '<div class="dau-vao">' +
          '<div class="hom-dau"><div><span class="eyebrow">Bài đầu vào · Phần ' + D.thoat(p.so) + '</span><h1>' + D.thoat(p.tieuDe) + '</h1></div>' +
          '<div class="hang"><span class="timer-display dv-gio" data-dv-gio>' + formatGio(st.conLai) + '</span>' +
          '<button type="button" class="btn btn-sm" data-dv-ve>Lưu và quay lại</button></div></div>' +
          '<p class="nen-nho" role="status" data-dv-trang-thai>Đã trả lời ' + Object.keys(st.chon).length + '/' + p.cau.length + ' câu.</p>' +
          '<div class="dv-cac-cau">' + p.cau.map((c, ci) => {
            const v = st.chon[ci];
            const chua = v === 'chua-hoc';
            const mo = !!st.daNop;
            return '<article class="editorial-card q-card dv-cau" data-dv-ci="' + ci + '"' + (chua ? ' data-chua-hoc="1"' : '') + '>' +
              '<div class="q-meta"><span class="q-num">Câu ' + c.so + '</span>' +
              '<div class="q-tags"><span class="q-tag">' + D.thoat(c.ma) + '</span>' +
              (c.muc ? '<span class="q-tag">' + D.thoat(c.muc) + '</span>' : '') + '</div></div>' +
              (c.nguLieu ? '<div class="ngu-lieu">' + D.khoi(c.nguLieu, {}) + '</div>' : '') +
              '<div class="q-stem">' + D.khoi(c.de, {}) + '</div>' +
              '<div class="options-list' + (c.luaChon.some((x) => x.length > 48) ? ' single-col' : '') + '">' +
              c.luaChon.map((lc, k) => {
                let lop = 'opt-btn';
                if (mo) { if (k === c.dung) lop += ' is-correct'; else if (v === k) lop += ' is-wrong'; }
                else if (v === k) lop += ' selected';
                return '<button type="button" class="' + lop + '" data-dv-chon="' + k + '"' + (mo ? ' disabled' : '') +
                  '><span class="opt-letter">' + D.CHU[k] + '</span><span>' + D.trongDong(lc) + '</span></button>';
              }).join('') + '</div>' +
              '<div class="hang dv-chan-cau">' +
              '<button type="button" class="btn btn-sm' + (chua ? ' btn-primary' : '') + '" data-dv-chua-hoc aria-pressed="' + chua + '"' + (mo ? ' disabled' : '') + '>Chưa học</button>' +
              '</div>' +
              (mo ? '<div class="explain-box' + (v === c.dung ? '' : ' wrong-exp') + '"><strong>' +
                (v === c.dung ? 'Đúng.' : chua ? 'Chưa học (tính là hổng).' : 'Chưa đúng — đáp án ' + D.CHU[c.dung] + '.') + '</strong> ' + D.khoi(c.loiGiai, {}) + '</div>' : '') +
              '</article>';
          }).join('') + '</div>' +
          '<div class="hang dv-actions">' +
          (!st.daNop
            ? '<button type="button" class="btn btn-primary" data-dv-nop>Nộp phần này</button>'
            : '<button type="button" class="btn" data-dv-lam-lai>Làm lại phần này</button>') +
          '<button type="button" class="btn" data-dv-ve>Quay lại danh sách 4 phần</button>' +
          '</div>' +
          (st.daNop ? veKetQuaPanel(banDo.ds, baiMap, tongKet()) : '') +
          '</div>';
        H.veTex(o);

        if (!st.daNop && st.conLai > 0) {
          let truoc = Date.now(), dem = 0;
          timerDv = setInterval(() => {
            if (!o.isConnected || !o.querySelector('[data-dv-gio]')) { dungTimer(); return; }
            const nay = Date.now();
            st.conLai = Math.max(0, st.conLai - Math.min(30, (nay - truoc) / 1000));
            truoc = nay;
            const gioEl = o.querySelector('[data-dv-gio]');
            if (gioEl) gioEl.textContent = formatGio(st.conLai);
            if (++dem % 5 === 0) luuSt();
            if (st.conLai <= 0) {
              dungTimer();
              st.daNop = true;
              luuSt();
              luuKetQuaVaoKiNang(banDo.ds, S.docBang(KHOA_DV), dauVao);
              vePhan(pi);
            }
          }, 1000);
        }

        o.onclick = (e) => {
          const bChon = e.target.closest('[data-dv-chon]');
          const bChua = e.target.closest('[data-dv-chua-hoc]');
          const bNop = e.target.closest('[data-dv-nop]');
          const bVe = e.target.closest('[data-dv-ve]');
          const bLai = e.target.closest('[data-dv-lam-lai]');

          if (bVe) { dungTimer(); luuSt(); dangMo = -1; veTong(); o.onclick = onTongClick; return; }
          if (bLai) {
            if (!confirm('Làm lại phần này từ đầu?')) return;
            st.chon = {}; st.conLai = p.phut * 60; st.daNop = false;
            luuSt(); vePhan(pi); return;
          }
          if (bNop) {
            dungTimer();
            st.daNop = true;
            luuSt();
            luuKetQuaVaoKiNang(banDo.ds, S.docBang(KHOA_DV), dauVao);
            if (window.DongHoHoc) window.DongHoHoc.ghiNgay();
            vePhan(pi);
            o.querySelector('.dv-ket-qua')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
            return;
          }
          if (st.daNop) return;
          if (bChon) {
            const art = bChon.closest('.dv-cau'), ci = +art.dataset.dvCi, k = +bChon.dataset.dvChon;
            st.chon[ci] = k;
            luuSt();
            art.removeAttribute('data-chua-hoc');
            art.querySelectorAll('.opt-btn').forEach((n, idx) => n.classList.toggle('selected', idx === k));
            const chuaBtn = art.querySelector('[data-dv-chua-hoc]');
            chuaBtn.classList.remove('btn-primary');
            chuaBtn.setAttribute('aria-pressed', 'false');
            o.querySelector('[data-dv-trang-thai]').textContent = 'Đã trả lời ' + Object.keys(st.chon).length + '/' + p.cau.length + ' câu.';
          } else if (bChua) {
            const art = bChua.closest('.dv-cau'), ci = +art.dataset.dvCi;
            st.chon[ci] = 'chua-hoc';
            luuSt();
            art.setAttribute('data-chua-hoc', '1');
            art.querySelectorAll('.opt-btn').forEach((n) => n.classList.remove('selected'));
            bChua.classList.add('btn-primary');
            bChua.setAttribute('aria-pressed', 'true');
            o.querySelector('[data-dv-trang-thai]').textContent = 'Đã trả lời ' + Object.keys(st.chon).length + '/' + p.cau.length + ' câu.';
          }
        };
      }

      const onTongClick = (e) => {
        const moBtn = e.target.closest('[data-dv-mo]');
        if (moBtn) { dangMo = +moBtn.dataset.dvMo; vePhan(dangMo); }
      };

      o.onclick = onTongClick;
      veTong();
    });
  }

  const api = {
    KHOA, KHOA_DV, MOC_ON, RE_MA,
    doc, docDauVao, layTatCaCanTruoc, chamDauVao, capNhatTrangThai, nhomMon, ganTrang
  };
  if (typeof window !== 'undefined' && window.Hoc) {
    ganTrang();
  }
  return api;
});
