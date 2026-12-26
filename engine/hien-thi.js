/* =========================================================================
   HIEN-THI.JS: vẽ tờ đề, câu hỏi và cẩm nang từ dữ liệu của doc-de.js.
   Không lưu gì, không gọi mạng. Trang chính và trang nạp đề dùng chung.
   ========================================================================= */
(function (root) {
  'use strict';
  const D = root.DocDe;
  const { CHU, thoat, thoatThuocTinh: tt, trongDong } = D;

  const soVn = (x, le = 2) => Number(x).toFixed(le).replace('.', ',');
  const gon = (x) => String(+Number(x).toFixed(3)).replace('.', ',');
  const hai = (n) => String(n).padStart(2, '0');

  // Hình SVG được chèn thẳng vào trang để đổi màu theo nền sáng / tối, nên phải lọc mã chạy được
  function locSvg(chu) {
    const doc = new DOMParser().parseFromString(chu, 'image/svg+xml');
    const svg = doc.documentElement;
    if (!svg || svg.nodeName.toLowerCase() !== 'svg' || doc.querySelector('parsererror')) return null;
    svg.querySelectorAll('script, foreignObject, iframe, object, embed, animate, set, handler').forEach((n) => n.remove());
    [svg, ...svg.querySelectorAll('*')].forEach((n) => [...n.attributes].forEach((a) => {
      if (/^on/i.test(a.name) || (/(^|:)href$/i.test(a.name) && !/^(#|data:image\/(png|jpe?g|gif|webp))/i.test(a.value))) n.removeAttribute(a.name);
    }));
    svg.setAttribute('role', 'img');
    return svg.outerHTML;
  }

  // kho: Map tên hình -> HTML. Hình chưa có thì hiện lời nhắc đúng tên file.
  const taoHinh = (kho) => (ten, moTa) => {
    const h = kho.get(ten);
    if (h) return moTa ? '<figure>' + h + '<figcaption class="sr">' + trongDong(moTa) + '</figcaption></figure>' : h;
    return '<span class="thieu-hinh">Thiếu hình ' + thoat(ten) + ' trong thư mục hinh</span>';
  };

  // Công thức LaTeX ($...$) chỉ tải KaTeX khi trang có dùng
  let choTex = null;
  function taiTex(goc) {
    if (root.katex) return Promise.resolve();
    if (!choTex) {
      const them = (the, thuoc) => new Promise((ok, hong) => { const n = Object.assign(document.createElement(the), thuoc); n.onload = ok; n.onerror = hong; document.head.appendChild(n); });
      // Trong lúc tải, ẩn chữ LaTeX thô để không nhấp nháy
      document.documentElement.classList.add('dang-tai-tex');
      choTex = Promise.all([them('link', { rel: 'stylesheet', href: goc + 'katex.min.css' }), them('script', { src: goc + 'katex.min.js' })])
        .then(() => them('script', { src: goc + 'mhchem.min.js' })).catch(() => { choTex = null; })
        .then(() => document.documentElement.classList.remove('dang-tai-tex'));
    }
    return choTex;
  }
  // Dấu phẩy thập phân kiểu Việt: 2,5 trong công thức không bị giãn thành "2, 5"
  const suaTex = (x) => x.replace(/(\d),(?=\d)/g, '$1{,}');
  async function veTex(noi) {
    const ds = [...noi.querySelectorAll('.tex:not([data-xong])')];
    if (!ds.length) return;
    await taiTex('engine/katex/');
    if (!root.katex) return;
    ds.forEach((n) => { n.dataset.xong = '1'; root.katex.render(suaTex(n.dataset.tex), n, { throwOnError: false, displayMode: n.classList.contains('tex-khoi') }); });
  }

  // Thử từng công thức, trả về các công thức viết sai: [{ nut, tex, loi }]
  async function soatTex(noi) {
    const ds = [...noi.querySelectorAll('.tex')];
    if (!ds.length) return [];
    await taiTex('engine/katex/');
    if (!root.katex) return [];
    return ds.flatMap((n) => {
      try { root.katex.renderToString(suaTex(n.dataset.tex), { throwOnError: true, strict: false }); return []; } catch (e) { return [{ nut: n, tex: n.dataset.tex, loi: e.message.replace(/^KaTeX parse error:\s*/, '') }]; }
    });
  }

  // -----------------------------------------------------------------------
  // CÂU HỎI
  // ctx = { tl: câu trả lời, mo(pi,ci): đã mở lời giải chưa, khoa: khóa sửa, khoaKhiMo: mở lời giải rồi thì khóa câu đó, gach(pi,ci,i): phương án đã gạch, cheDo, hinh }
  // -----------------------------------------------------------------------
  const layTl = (ctx, pi, ci) => ((ctx.tl || {})[pi] || {})[ci];
  const hopGiai = (dau, giai, ok, ctx) => '<div class="explain-box ' + (ok ? '' : 'wrong-exp') + ' no-print"><strong>' + dau + (giai ? ':' : '') + '</strong> ' + (giai ? D.khoi(giai, ctx) : '') + '</div>';
  const hopMeo = (c, ctx) => (c.meo ? '<div class="pro-tip-box no-print"><strong>⚡ Mẹo giải vượt trội:</strong> ' + D.khoi(c.meo, ctx) + '</div>' : '');

  function veCau(p, pi, c, ci, ctx) {
    const v = layTl(ctx, pi, ci), mo = ctx.mo(pi, ci), khoaCau = ctx.khoa || (ctx.khoaKhiMo && mo), khoa = khoaCau ? ' disabled' : '';
    const ma = ' data-p="' + pi + '" data-c="' + ci + '"';
    let than = '', cuoi = '', the = c.the.slice();

    if (p.loai === 'tn') {
      const cac = c.luaChon.map((x) => trongDong(x));
      const dai = cac.some((x, i) => (/class="tex/.test(x) ? c.luaChon[i].length > 60 : x.length > 48));
      than = '<div class="options-list ' + (dai ? 'single-col' : '') + '">' + cac.map((x, i) => {
        let lop = 'opt-btn';
        if (mo) { if (i === c.dung) lop += ' is-correct'; else if (v === i) lop += ' is-wrong'; } else if (v === i) lop += ' selected';
        const gach = !mo && !!ctx.gach && ctx.gach(pi, ci, i), chu = (gach ? 'Bỏ gạch' : 'Gạch bỏ') + ' phương án ' + CHU[i];
        const nut = '<button type="button" class="' + lop + (gach ? ' is-struck' : '') + '" data-v="chon"' + ma + ' data-i="' + i + '" aria-pressed="' + (v === i) + '"' + khoa + '><span class="opt-letter">' + CHU[i] + '</span><span>' + x + '</span></button>';
        return !ctx.gach || mo || khoaCau ? nut : '<div class="opt-wrap">' + nut + '<button type="button" class="opt-gach no-print" data-v="gach"' + ma + ' data-i="' + i + '" title="' + chu + '" aria-label="' + chu + '" aria-pressed="' + gach + '"><span aria-hidden="true">✕</span></button></div>';
      }).join('') + '</div>';
      if (mo) {
        const ok = v === c.dung;
        cuoi = hopGiai(ok ? '✓ Chính xác (+' + gon(c.diem) + 'đ)' : '✕ Đáp án đúng là ' + CHU[c.dung], c.loiGiai, ok, ctx) + hopMeo(c, ctx);
      }
    } else if (p.loai === 'ds') {
      the.push('Tối đa ' + soVn(c.diem) + 'đ');
      const y = v || {};
      than = '<div class="tf-list">' + c.y.map((it, i) => {
        const lop = mo ? (y[i] === it.dung ? ' tf-correct' : ' tf-wrong') : '';
        const nut = (gt, chu, act) => '<button type="button" class="tf-btn ' + (y[i] === gt ? act : '') + '" data-v="dungsai"' + ma + ' data-i="' + i + '" data-gt="' + (gt ? 1 : 0) + '" aria-pressed="' + (y[i] === gt) + '"' + khoa + '>' + chu + '</button>';
        return '<div class="tf-row' + lop + '"><div><strong>' + 'abcdef'[i] + ')</strong> ' + D.khoi(it.de, ctx) +
          (mo ? '<div class="no-print" style="margin-top:5px; font-size:12.8px; color:var(--sec);">→ ' + (it.vi ? D.khoi(it.vi, ctx) : (it.dung ? 'Đúng.' : 'Sai.')) + '</div>' : '') +
          '</div><div class="tf-choices">' + nut(true, 'Đúng', 'active-true') + nut(false, 'Sai', 'active-false') + '</div></div>';
      }).join('') + '</div>';
      if (mo) {
        const k = D.chamCau(p, c, v);
        cuoi = hopGiai('Kết quả Câu ' + c.so + ': Đúng ' + k.soDung + '/' + c.y.length + ' ý → Ghi được +' + soVn(k.diem) + ' / ' + soVn(c.diem) + ' điểm.', '', k.dung, ctx) +
          (c.loiGiai ? hopGiai('Lời giải', c.loiGiai, k.dung, ctx) : '') + hopMeo(c, ctx);
      } else if (ctx.cheDo === 'practice') {
        cuoi = '<div class="no-print" style="margin-top:10px; text-align:right;"><button type="button" class="btn btn-sm" data-v="kiemtra"' + ma + '>Kiểm tra Câu ' + c.so + ' (Barem ' + soVn(c.diem, 1) + 'đ)</button></div>';
      }
    } else if (p.loai === 'tln') {
      const ok = mo && D.dungTraLoiNgan(c, v);
      than = '<div class="sa-row"><input type="text" ' + (c.dapAn !== null ? 'inputmode="text" ' : '') + 'autocomplete="off" class="sa-input' + (mo ? (ok ? ' sa-right' : ' sa-wrong') : '') + '" placeholder="Nhập đáp số..." aria-label="Đáp số Câu ' + c.so + ' phần ' + p.so + '" value="' + tt(v || '') + '" data-nhap="ngan"' + ma + khoa + '>' +
        (c.donVi ? '<span>' + trongDong(c.donVi) + '</span>' : '') +
        (ctx.cheDo === 'practice' && !khoaCau ? '<button type="button" class="btn btn-sm no-print" data-v="kiemtra"' + ma + '>Kiểm tra</button>' : '') + '</div>';
      if (mo) cuoi = hopGiai(ok ? '✓ Chính xác (+' + gon(c.diem) + 'đ)' : '✕ Đáp án chuẩn là ' + thoat(c.dapAnChu.replace(/\s*\|\s*/g, ' hoặc ')), c.loiGiai, ok, ctx) + hopMeo(c, ctx);
    } else {
      const x = v || {};
      the.push('Tối đa ' + soVn(c.diem) + 'đ');
      than = '<textarea class="tl-o" placeholder="Viết bài làm..." aria-label="Bài làm Câu ' + c.so + ' phần ' + p.so + '" data-nhap="viet"' + ma + khoa + '>' + thoat(x.chu || '') + '</textarea>';
      if (mo) {
        cuoi = '<div class="explain-box no-print"><strong>Đáp án tham khảo:</strong> ' + D.khoi(c.loiGiai || 'Đề chưa có đáp án cho câu này.', ctx) + '</div>' + hopMeo(c, ctx) +
          '<div class="sa-row no-print"><span>Tự chấm:</span><input type="text" inputmode="decimal" class="sa-input ngan" aria-label="Điểm tự chấm Câu ' + c.so + '" value="' + tt(x.diem || '') + '" data-nhap="tucham"' + ma + '><span>/ ' + gon(c.diem) + ' điểm</span></div>';
      } else if (ctx.cheDo === 'practice') cuoi = '<div class="no-print" style="margin-top:10px; text-align:right;"><button type="button" class="btn btn-sm" data-v="kiemtra"' + ma + '>Xem đáp án</button></div>';
    }

    const ten = 'Câu ' + c.so + (pi ? ' (Phần ' + p.so + ')' : '') + (c.tieuDe ? ' · ' + trongDong(c.tieuDe) : '.');
    return (c.nguLieu ? '<div class="ngu-lieu">' + D.khoi(c.nguLieu, ctx) + '</div>' : '') +
      '<div class="q-card" id="q-' + pi + '-' + ci + '"' + ma + '><div class="q-meta"><span class="q-num">' + ten + '</span>' +
      '<div class="q-tags no-print">' + the.map((x) => '<span class="q-tag">' + trongDong(x) + '</span>').join('') + '</div></div>' +
      '<div class="q-stem">' + D.khoi(c.de, ctx) + '</div>' + than + cuoi + '</div>';
  }

  // Tờ đề: đầu đề, các phần, dòng cuối
  function veDe(de, so, mon, ctx) {
    const soCau = de.phan.reduce((s, p) => s + p.cau.length, 0), phut = de.phut || mon.phut;
    return '<article class="exam-paper"><div class="paper-header"><div>' +
      (mon.donVi ? '<div class="paper-ministry">' + trongDong(mon.donVi) + '</div>' : '') +
      '<h2 class="paper-title">' + trongDong(de.ten || mon.tenDe + ' — Số ' + hai(so)) + '</h2>' +
      (de.trongTam ? '<div style="font-size:13px; color:var(--sec); margin-top:4px;">' + trongDong(de.trongTam) + '</div>' : '') +
      (de.ghiChu ? '<div style="font-size:13px; color:var(--sec); margin-top:4px;">' + trongDong(de.ghiChu) + '</div>' : '') +
      (mon.luuY ? '<div style="font-size:12px; color:var(--mute); margin-top:4px; font-style:italic;">' + trongDong(mon.luuY) + '</div>' : '') +
      '</div><div class="paper-meta-box"><div class="exam-code-badge">Mã đề: ' + thoat(de.ma || hai(so)) + '</div>' +
      '<div style="color:var(--mute);">Thời gian: ' + phut + ' phút · ' + soCau + ' câu</div>' +
      '<div style="color:var(--terracotta); font-weight:600;">Thang điểm chuẩn: ' + soVn(de.tongDiem) + '</div></div></div>' +
      '<div class="cac-cau">' + de.phan.map((p, pi) =>
        '<div class="part-heading"' + (pi ? '' : ' style="margin-top:0;"') + '><h3>' + trongDong(p.ten) + '</h3>' + (p.gioiThieu ? '<p>' + p.gioiThieu.split('\n').map((l) => trongDong(l)).join('<br>') + '</p>' : '') + '</div>' +
        p.cau.map((c, ci) => '<div class="o-cau" data-o="' + pi + '-' + ci + '">' + veCau(p, pi, c, ci, ctx) + '</div>').join('')).join('') + '</div>' +
      '<div style="margin-top:32px; padding-top:16px; border-top:1.5px solid var(--ink); text-align:center; font-family:var(--mono); font-size:12px; letter-spacing:0.15em; color:var(--mute);">— ' + trongDong(mon.dongCuoi) + ' —</div></article>';
  }

  // -----------------------------------------------------------------------
  // CẨM NANG
  // -----------------------------------------------------------------------
  // Các dòng "- ..." thành danh sách, "1. ..." thành các bước, phần còn lại là đoạn văn, bảng, hình
  function veNoiDung(chu, ctx) {
    const out = [];
    let ds = [], khac = [], so = null, trongMa = false;
    const xa = () => {
      if (ds.length) out.push('<' + (so ? 'ol class="guide-list co-so" start="' + so + '" style="counter-reset:buoc ' + (so - 1) + ';"' : 'ul class="guide-list"') + '>' + ds.map((x) => '<li>' + trongDong(x) + '</li>').join('') + (so ? '</ol>' : '</ul>'));
      if (khac.join('').trim()) out.push('<div class="guide-text">' + D.khoi(khac.join('\n').trim(), ctx) + '</div>');
      ds = []; khac = []; so = null;
    };
    chu.split('\n').forEach((l) => {
      const rao = /^\s*```/.test(l);
      if (rao || trongMa) { if (ds.length) xa(); khac.push(l); if (rao) trongMa = !trongMa; return; }
      const m = l.match(/^\s*(?:[-•]|(\d{1,2})[.)])\s+(.*)$/);
      if (m) {
        if (khac.join('').trim() || (ds.length && !so !== !m[1])) xa();
        khac = [];
        if (!ds.length) so = m[1] ? +m[1] : null;
        ds.push(m[2]);
      }
      else { if (ds.length && l.trim()) xa(); khac.push(l); }
    });
    xa();
    return out.join('');
  }

  function veCamNang(muc, ctx) {
    const out = [], ctxBang = { ...ctx, lopBang: 'compare-table' };
    const nhan = (m) => (m.nhan ? '<span class="cluster-tag">' + trongDong(m.nhan) + '</span>' : '');
    const h2 = (m) => (m.tieuDe ? '<h2>' + trongDong(m.tieuDe) + '</h2>' : '');
    const moc = {
      nhanh: (m, i) => '<div data-nhanh="' + i + '"></div>',
      baiHoc: (m, i) => '<div class="editorial-card guide-khoi" id="muc-' + i + '">' + nhan(m) + h2(m) + veNoiDung(m.noiDung, ctxBang) + '</div>',
      viDu: (m, i) => '<div class="editorial-card guide-khoi vi-du" id="muc-' + i + '">' + nhan(m) + h2(m) + veNoiDung(m.noiDung, ctxBang) +
        (m.loiGiai ? '<details class="xem-giai"><summary>Xem lời giải</summary>' + veNoiDung(m.loiGiai, ctxBang) + '</details>' : '') + '</div>',
      chuong: (m) => '<div class="dau-chuong">' + (m.nhan ? '<div class="eyebrow">' + trongDong(m.nhan) + '</div>' : '') + '<h1>' + trongDong(m.tieuDe) + '</h1>' + (m.noiDung ? '<div class="guide-text">' + D.khoi(m.noiDung, ctx) + '</div>' : '') + '</div>',
      canhBao: (m) => '<div class="pareto-alert">' + (m.nhan ? '<div class="pareto-icon">' + trongDong(m.nhan) + '</div>' : '') + '<div>' +
        (m.tieuDe ? '<div style="font-weight:700; font-size:15px; color:var(--ink); margin-bottom:3px;">' + trongDong(m.tieuDe) + '</div>' : '') +
        '<div style="font-size:13.8px; color:var(--sec);">' + D.khoi(m.noiDung, ctx) + '</div></div></div>'
    };
    for (let i = 0; i < muc.length; i++) {
      const m = muc[i];
      const gom = (loai) => { const r = []; while (muc[i + 1] && muc[i + 1].loai === loai) r.push(muc[++i]); return r; };
      if (m.loai === 'moDau') {
        const mt = muc[i + 1] && muc[i + 1].loai === 'maTran' ? muc[++i] : null;
        out.push('<div class="editorial-hero"' + (mt ? '' : ' style="grid-template-columns:1fr;"') + '><div>' + (m.nhan ? '<div class="eyebrow">' + trongDong(m.nhan) + '</div>' : '') +
          '<h1>' + trongDong(m.tieuDe) + '</h1><p>' + D.khoi(m.noiDung, ctx) + '</p></div>' + (mt ? veMaTran(mt) : '') + '</div>');
      } else if (m.loai === 'maTran') out.push('<div class="guide-khoi">' + veMaTran(m) + '</div>');
      else if (m.loai === 'the' && ctx.tungBai) out.push(moc.baiHoc(m, i));
      else if (m.loai === 'the') {
        out.push('<div class="cluster-grid">' + [m, ...gom('the')].map((x) => '<div class="editorial-card">' + nhan(x) + h2(x) + veNoiDung(x.noiDung, ctx) + '</div>').join('') + '</div>');
      } else if (m.loai === 'dsMeo' || m.loai === 'meo') {
        const cac = m.loai === 'meo' ? [m, ...gom('meo')] : gom('meo');
        if (m.loai === 'dsMeo') out.push('<div style="margin-bottom: 14px;">' + (m.nhan ? '<div class="eyebrow">' + trongDong(m.nhan) + '</div>' : '') + '<h2 style="font-family:var(--serif); font-size:26px; font-weight:500;">' + trongDong(m.tieuDe) + '</h2></div>');
        out.push('<div class="tricks-grid">' + cac.map((x, k) => '<div class="trick-card"><div class="trick-head"><span class="trick-num">' + (x.nhan ? trongDong(x.nhan) : 'CHIÊU ' + hai(k + 1)) + '</span><div class="trick-title">' + trongDong(x.tieuDe) + '</div></div>' +
          (x.congThuc ? '<div class="trick-formula">' + x.congThuc.split('\n').map((l) => trongDong(l)).join('<br>') + '</div>' : '') + '<div class="trick-ex">' + D.khoi(x.noiDung, ctx) + '</div></div>').join('') + '</div>');
      } else if (m.loai === 'dsBay' || m.loai === 'dsBang' || m.loai === 'bang') {
        const bay = m.loai === 'dsBay' ? m : null;
        let bang = '';
        if (!bay || (muc[i + 1] && muc[i + 1].loai === 'dsBang')) {
          const dau = bay ? muc[++i] : m;
          const cac = dau.loai === 'bang' ? [dau, ...gom('bang')] : gom('bang');
          bang = veBangSoSanh(dau.loai === 'bang' ? null : dau, cac, ctx, nhan, h2);
        }
        const the = bay ? '<div class="editorial-card">' + nhan(bay) + h2(bay) + '<div style="display:flex; flex-direction:column; gap:8px; margin-top:12px;">' +
          bay.noiDung.split('\n').filter((l) => l.trim()).map((l) => '<div class="trap-item">' + trongDong(l.replace(/^\s*[-•]\s+/, '')) + '</div>').join('') + '</div></div>' : '';
        out.push(the && bang ? '<div class="split-panel">' + the + bang + '</div>' : '<div class="guide-khoi">' + the + bang + '</div>');
      } else out.push(moc[m.loai](m, i));
    }
    return out.join('');
  }
  // Mục lục bên trái: mọi chương, và các bài của chương đang mở
  // ---- Lộ trình học ----
  const phanTram = (a, b) => (b ? Math.round((a / b) * 100) : 0);
  const veThanh = (a, b) => '<div class="tien-do" role="progressbar" aria-valuemin="0" aria-valuemax="' + b + '" aria-valuenow="' + a + '" aria-label="Số bài đã học"><span style="width:' + phanTram(a, b) + '%;"></span></div>';
  const tenBai = (b) => (b.nhan ? '<span class="bai-nhan">' + trongDong(b.nhan) + '</span> ' : '') + '<span class="bai-ten">' + trongDong(b.tieuDe) + '</span>';
  // Đường dẫn tới một bài, và tới trang lộ trình. Lộ trình học từ gốc có đuôi riêng (--nen, --nen-3).
  const linkBai = (lt, goc, b) => '#' + goc + (lt.duoiBai || '--bai-') + (b.vt + 1);
  const linkLt = (lt, goc) => '#' + goc + (lt.duoi || '');
  function veDongBai(lt, b, da, dang, goc) {
    return '<li><a class="bai-dong' + (da ? ' da-hoc' : '') + (dang ? ' dang' : '') + '" href="' + linkBai(lt, goc, b) + '"' + (dang ? ' aria-current="page"' : '') + '><span class="bai-moc" aria-hidden="true">' + (da ? '✓' : b.vt + 1) + '</span><span class="bai-chu">' + tenBai(b) + '</span>' + (da ? '<span class="sr">đã học</span>' : '') + '</a></li>';
  }
  const demHoc = (bai, hoc) => bai.filter((b) => hoc[b.khoa]).length;

  // Trang lộ trình: giới thiệu, tiến độ, rồi từng chặng với các bài theo thứ tự. tiep = bài nên học tiếp.
  function veLoTrinh(lt, hoc, tiep, goc, tenMon, ctx) {
    const xong = demHoc(lt.bai, hoc), het = xong === lt.bai.length;
    const lay = (loai) => lt.dau.filter((m) => m.loai === loai);
    const md = lay('moDau')[0];
    return '<div class="editorial-hero"><div>' + '<div class="eyebrow">' + (md && md.nhan ? trongDong(md.nhan) : 'Lộ trình ôn kiến thức') + '</div><h1>' + (md ? trongDong(md.tieuDe) : 'Lộ trình ' + trongDong(tenMon)) + '</h1>' + (md ? '<p>' + D.khoi(md.noiDung, ctx) + '</p>' : '') + '</div>' +
      '<div class="editorial-card the-tien-do"><div class="scope-card-title">Tiến độ của bạn</div><div class="so-lon">' + xong + '<span>/' + lt.bai.length + ' bài đã học</span></div>' + veThanh(xong, lt.bai.length) +
      '<a class="btn btn-primary nut-tiep" href="' + linkBai(lt, goc, tiep) + '">' + (het ? 'Ôn lại từ đầu' : xong || tiep.vt ? 'Học tiếp' : 'Bắt đầu học') + '</a><div class="tiep-ten">' + tenBai(tiep) + '</div></div></div>' +
      veCamNang(lay('canhBao'), ctx) +
      '<div class="lo-trinh">' + lt.chang.map((c, i) => {
        const a = demHoc(c.bai, hoc);
        return '<section class="editorial-card chang" id="chang-' + (i + 1) + '"><div class="chang-dau"><div>' + (c.chuong && c.chuong.nhan ? '<div class="eyebrow">' + trongDong(c.chuong.nhan) + '</div>' : '') + '<h2>' + (c.chuong ? trongDong(c.chuong.tieuDe) : 'Các bài học') + '</h2></div><span class="chang-dem">' + a + '/' + c.bai.length + '</span></div>' +
          '<ol class="bai-list">' + c.bai.map((b) => veDongBai(lt, b, !!hoc[b.khoa], b === tiep, goc)).join('') + '</ol></section>';
      }).join('') + '</div>' + (lay('maTran').length ? '<div class="ma-tran-cuoi">' + lay('maTran').map((m) => veMaTran(m)).join('') + '</div>' : '');
  }
  // Cột bên khi đang học: mọi chặng, chỉ mở chặng đang học
  function veDanBai(lt, bai, hoc, goc) {
    return '<nav aria-label="Lộ trình">' + lt.chang.map((c, i) => '<details class="dan-chang"' + (i === bai.chang ? ' open' : '') + '><summary><span>' + (c.chuong && c.chuong.nhan ? '<small>' + trongDong(c.chuong.nhan) + '</small>' : '') + (c.chuong ? trongDong(c.chuong.tieuDe) : 'Các bài học') + '</span><span class="chang-dem">' + demHoc(c.bai, hoc) + '/' + c.bai.length + '</span></summary>' +
      '<ol class="bai-list">' + c.bai.map((b) => veDongBai(lt, b, !!hoc[b.khoa], b === bai, goc)).join('') + '</ol></details>').join('') + '</nav>';
  }
  function veBaiHoc(lt, bai, hoc, goc, ctx) {
    const c = lt.chang[bai.chang], da = !!hoc[bai.khoa], truoc = lt.bai[bai.vt - 1], sau = lt.bai[bai.vt + 1];
    const link = (b) => linkBai(lt, goc, b);
    const dau = !c.chuong ? '' : c.bai[0] === bai
      ? '<div class="dau-chuong">' + (c.chuong.nhan ? '<div class="eyebrow">' + trongDong(c.chuong.nhan) + '</div>' : '') + '<h1>' + trongDong(c.chuong.tieuDe) + '</h1>' + (c.chuong.noiDung ? '<div class="guide-text">' + D.khoi(c.chuong.noiDung, ctx) + '</div>' : '') + '</div>'
      : '<div class="eyebrow bai-tren">' + [c.chuong.nhan, c.chuong.tieuDe].filter(Boolean).map((x) => trongDong(x)).join(' · ') + '</div>';
    return dau + (ctx.than || veCamNang(bai.muc, { ...ctx, tungBai: true })) +
      '<div class="cuoi-bai no-print">' + (truoc ? '<a class="btn" href="' + link(truoc) + '">← Bài trước</a>' : '<a class="btn" href="' + linkLt(lt, goc) + '">← Lộ trình</a>') +
      '<button type="button" class="btn nut-da-hoc' + (da ? ' da' : '') + '" data-v="dahoc" aria-pressed="' + da + '">' + (da ? '✓ Đã học' : 'Đánh dấu đã học') + '</button>' +
      (sau ? '<button type="button" class="btn btn-primary" data-v="sangbai">' + (da ? 'Bài sau →' : 'Đã học, sang bài sau →') + '</button>' : '<a class="btn btn-primary" href="' + linkLt(lt, goc) + '">Xem lại lộ trình</a>') + '</div>' +
      (sau ? '<div class="bai-ke no-print">Bài sau: ' + tenBai(sau) + '</div>' : '');
  }
  function veMaTran(m) {
    return '<div class="scope-card"><div class="scope-card-title">' + trongDong(m.tieuDe) + '</div>' + m.noiDung.split('\n').filter((l) => l.trim()).map((l) => {
      const [a, ...b] = l.replace(/^\s*[-•]\s+/, '').split('|');
      return '<div class="scope-row"><span>' + trongDong(a.trim()) + '</span><strong>' + trongDong(b.join('|').trim()) + '</strong></div>';
    }).join('') + '</div>';
  }
  function veBangSoSanh(dau, cac, ctx, nhan, h2) {
    return '<div class="editorial-card" data-nhom-bang>' + (dau ? nhan(dau) + h2(dau) + (dau.noiDung ? '<p style="font-size:12.8px; color:var(--mute); margin-bottom:12px;">' + D.khoi(dau.noiDung, ctx) + '</p>' : '') : '') +
      '<div class="compare-tabs">' + cac.map((x, k) => '<button type="button" class="compare-btn' + (k ? '' : ' active') + '" data-v="bang" data-i="' + k + '" aria-pressed="' + !k + '">' + trongDong(x.tieuDe) + '</button>').join('') + '</div>' +
      cac.map((x, k) => '<div class="compare-table-wrap" data-bang="' + k + '"' + (k ? ' hidden' : '') + '>' + D.khoi(x.noiDung, { ...ctx, lopBang: 'compare-table' }) + '</div>').join('') + '</div>';
  }
  function doiBang(nut) {
    const nhom = nut.closest('[data-nhom-bang]');
    nhom.querySelectorAll('[data-v="bang"]').forEach((b) => { b.classList.toggle('active', b === nut); b.setAttribute('aria-pressed', b === nut); });
    nhom.querySelectorAll('[data-bang]').forEach((b) => { b.hidden = b.dataset.bang !== nut.dataset.i; });
  }

  // Danh sách lỗi có số dòng
  function veLoi(ds, nutDong) {
    return '<ul>' + ds.map((x) => '<li>' + (x.dong ? (nutDong ? '<button type="button" class="dong-so" data-v="toi-dong" data-dong="' + x.dong + '">Dòng ' + x.dong + '</button>' : 'Dòng ' + x.dong) + ': ' : '') + thoat(x.chu) + '</li>').join('') + '</ul>';
  }

  // Nền sáng / tối, dùng chung cho mọi trang
  const KHOA_NEN = 'ontap.nen';
  function docNen() { try { return localStorage.getItem(KHOA_NEN) === 'dark'; } catch (e) { return false; } }
  function apNen(toi) {
    document.body.classList.toggle('dark', toi);
    const n = document.getElementById('themeIcon'), l = document.getElementById('themeLabel');
    if (n) { n.textContent = toi ? '☀' : '☾'; l.textContent = toi ? 'Warm Parchment' : 'Dark Umber'; }
  }
  function doiNen() {
    const toi = !document.body.classList.contains('dark');
    try { localStorage.setItem(KHOA_NEN, toi ? 'dark' : 'light'); } catch (e) { /* trình duyệt chặn lưu */ }
    apNen(toi);
  }

  root.HienThi = { soVn, gon, hai, locSvg, taoHinh, taiTex, veTex, soatTex, veCau, veDe, veCamNang, veLoTrinh, veDanBai, veBaiHoc, veThanh, tenBai, linkBai, linkLt, demHoc, veNoiDung, veLoi, doiBang, docNen, apNen, doiNen };
})(typeof window !== 'undefined' ? window : globalThis);
