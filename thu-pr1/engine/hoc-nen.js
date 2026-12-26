/* =========================================================================
   HOC-NEN.JS: lộ trình "học lại từ gốc" của một môn, mỗi chương một file (nen-1.txt, nen-2.txt...).
   Đọc bài viết kiểu Markdown, vẽ bài học, chấm câu luyện, mở gợi ý từng bước.
   Tên file ghi ở dòng "File phần nền" trong mon.txt; chưa có dòng đó thì phần này không hiện.

   ## Chương I. Tên chương
   ### Bài 1.1. Tên bài
   **Cần nhớ** **Vì sao** **Ví dụ mẫu** **Tự làm lại** **Luyện tập** **Từ khóa tìm video**
   Câu 1. [Rất dễ] nội dung / Gợi ý 1: / Gợi ý 2: / Đáp án: / Lời giải: / Nếu sai:
   ========================================================================= */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./doc-de.js'));
  else root.HocNen = factory(root.DocDe);
})(typeof self !== 'undefined' ? self : this, function (D) {
  'use strict';
  const { trongDong, thoat, thoatThuocTinh } = D;

  // -----------------------------------------------------------------------
  // MARKDOWN VỀ KÍ HIỆU CỦA TRANG
  // -----------------------------------------------------------------------
  // Áp ham lên phần chữ, congThuc lên phần $...$ của một dòng
  function tachTex(l, ham, congThuc) {
    return l.split(/(\$\$.*?\$\$|\$(?:\\.|[^$\\])+\$)/).map((x, i) => (i % 2 ? congThuc(x) : ham(x))).join('');
  }
  function chuanMd(raw) {
    const s = D.chuanHoa(raw).replace(/\u00A0/g, ' ')
      .replace(/\\\[([\s\S]*?)\\\]/g, (_, x) => '$$' + x.replace(/\s*\n\s*/g, ' ').trim() + '$$')
      .replace(/\\\(([\s\S]*?)\\\)/g, (_, x) => '$' + x.replace(/\s*\n\s*/g, ' ').trim() + '$')
      .replace(/\$\$([\s\S]*?)\$\$/g, (_, x) => '$$' + x.replace(/\s*\n\s*/g, ' ').trim() + '$$');
    return s.split('\n').map((goc) => {
      let l = goc.replace(/\s+$/, '').replace(/^\s*(?:>\s?)+/, '');
      if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(l)) return '';
      l = l.replace(/^(\s*)[*+•]\s+(?!\*)/, '$1- ').replace(/^(\s*)\*\s+(?=\*\*)/, '$1- ');
      return tachTex(l,
        (x) => x.replace(/\\([[\]().+\-=<>#!~{}_&%])/g, '$1').replace(/(^|[^*\\])\*(?![\s*])([^*\n]*[^\s*])\*(?!\*)/g, '$1//$2//'),
        (x) => { const d = x.startsWith('$$') ? '$$' : '$'; return d + x.slice(d.length, -d.length).trim() + d; });
    });
  }

  // -----------------------------------------------------------------------
  // ĐỌC FILE nen.txt
  // -----------------------------------------------------------------------
  const PHAN = [
    ['canNho', 'Cần nhớ', /^(?:kiến thức )?cần nhớ$/],
    ['viSao', 'Vì sao', /^vì sao(?: lại)?(?: như)?(?: vậy| thế)?$/],
    ['viDu', 'Ví dụ mẫu', /^ví dụ mẫu$/],
    ['tuLam', 'Tự làm lại', /^tự làm lại$/],
    ['luyenTap', 'Luyện tập', /^(?:bài tập )?luyện tập$/],
    ['video', 'Từ khóa tìm video', /^từ kh(?:óa|oá) tìm video$/]
  ];
  const TEN_PHAN = Object.fromEntries(PHAN.map((p) => [p[0], p[1]]));
  const RE_BAI = /^[^\p{L}\d]*Bài\s+(\d+(?:\.\d+)*)\s*[.:)\-–—]*\s*(.*?)\s*$/iu;
  const RE_CHANG = /^[^\p{L}\d]*(Phần|Chương)\s+(\d+|[IVX]+)\s*[.:)\-–—]*\s*(.*?)\s*$/iu;
  const RE_CAU = /^\s*(?:-\s+)?(?:#{2,6}\s*)?[*/]*\s*Câu\s+(\d+)\s*[.:)]*\s*[*/]*\s*(?:[[(]\s*(rất dễ|dễ|vừa|trung bình|khó)\s*[\])])?\s*[*/]*\s*[.:]?\s*[*/]*\s*(.*)$/iu;
  const RE_O = /^\s*(?:-\s+)?(?:#{2,6}\s*)?[*/]*\s*(Gợi ý(?:\s*\d+)?|Đáp án|Đáp số|Lời giải(?: chi tiết)?|Nếu sai)\s*[*/]*\s*(?::\s*[*/]*\s*(.*)|)$/iu;
  const RE_BUOC = /^\s*(?:-\s+)?[*/]*\s*Bước\s+\d+/iu;

  // Bỏ dấu ** thừa do đã cắt phần mở của nó
  const canDam = (s) => { let x = s.trim(); if (((x.match(/\*\*/g) || []).length) % 2) x = x.replace(/\*\*(?![\s\S]*\*\*)/, ''); return x.trim(); };
  const boDam = (s) => s.replace(/\*\*/g, '').trim();

  // Dòng này có phải tên một phần của bài không: { ma, con } hoặc null
  function docTenPhan(l, daCo, dang) {
    const s = l.trim(), rao = /^#{2,6}\s/.test(s), t = s.replace(/^#+\s*/, '');
    const m = t.match(/^\*\*(.+?)\*\*\s*:?\s*(.*)$/);
    const ten = (m ? m[1] : t).replace(/^[^\p{L}\d]+/u, '').replace(/^(?:\d+|[IVX]+|[a-f])\s*[.)]\s*/u, '').replace(/\s*\([^)]*\)\s*$/, '').replace(/[\s:.?!]+$/, '').toLowerCase();
    const k = PHAN.findIndex((p) => p[2].test(ten));
    if (k < 0 || daCo.has(PHAN[k][0])) return null;
    const con = m ? m[2] : '';
    if (con && (rao ? false : PHAN.findIndex((p) => p[0] === dang) > k)) return null;
    return { ma: PHAN[k][0], con };
  }

  function docLuyenTap(dongs, bao) {
    const cau = [], dau = [];
    let c = null, o = null;
    const them = (s) => { if (o) o.ds[o.i] += (o.ds[o.i] ? '\n' : '') + s; else dau.push(s); };
    dongs.forEach(({ l, dong }) => {
      let m = l.match(RE_CAU);
      if (m) {
        c = { so: +m[1], mucDo: m[2] ? m[2][0].toUpperCase() + m[2].slice(1).toLowerCase() : '', dong, de: [''], goiY: [], dapAn: [''], loiGiai: [''], neuSai: [''] };
        cau.push(c); o = { ds: c.de, i: 0 };
        if (m[3]) them(canDam(m[3]));
        return;
      }
      if (c && (m = l.match(RE_O))) {
        const t = m[1].toLowerCase(), con = canDam(m[2] || '');
        if (t.startsWith('gợi ý')) { c.goiY.push(''); o = { ds: c.goiY, i: c.goiY.length - 1 }; }
        else o = { ds: t.startsWith('đáp') ? c.dapAn : t.startsWith('lời') ? c.loiGiai : c.neuSai, i: 0 };
        if (con) them(con);
        return;
      }
      if (l.trim() || (o ? o.ds[o.i] : dau.length)) them(l);
    });
    cau.forEach((x) => {
      ['de', 'dapAn', 'loiGiai', 'neuSai'].forEach((k) => { x[k] = x[k][0].trim(); });
      x.goiY = x.goiY.map((g) => g.trim()).filter(Boolean);
      Object.assign(x, tachLuaChon(x.de));
      x.o = docDapAn(x.dapAn, x.luaChon);
    });
    const co = new Set();
    cau.forEach((x) => { if (co.has(x.so)) bao(x.dong, 'Câu ' + x.so + ' bị lặp số thứ tự.', true); co.add(x.so); });
    return { dau: dau.join('\n').trim(), cau };
  }
  // Tách các lựa chọn A. B. C. D. ra khỏi đề, mỗi lựa chọn một dòng hoặc chung một dòng
  function tachLuaChon(de) {
    const s = de.replace(/\*\*([A-D][.)])\*\*/g, '$1').replace(/\*\*([A-D][.)])/g, '$1');
    const moc = [];
    let tu = 0;
    for (const chu of 'ABCD') {
      const m = s.slice(tu).match(new RegExp('(^|\\n|\\s)\\s*(?:-\\s+)?' + chu + '[.)]\\s+'));
      if (!m) break;
      moc.push([tu + m.index, tu + m.index + m[0].length]); tu += m.index + m[0].length;
    }
    if (moc.length < 3) return { de, luaChon: [] };
    return { de: s.slice(0, moc[0][0]).trim(), luaChon: moc.map((x, i) => s.slice(x[1], i + 1 < moc.length ? moc[i + 1][0] : undefined).trim()) };
  }
  // Các ví dụ mẫu "Ví dụ 1", "Ví dụ 2"... mỗi ví dụ một khối
  function chiaViDu(chu) {
    const out = [[]];
    chu.split('\n').forEach((l) => { if (/^\s*(?:-\s+)?[*/]*\s*Ví dụ\s+\d+/iu.test(l) && out[out.length - 1].some((x) => x.trim())) out.push([]); out[out.length - 1].push(l); });
    return out.map((x) => x.join('\n').trim()).filter(Boolean);
  }
  // Phần tự làm lại: đề và khung các bước hiện sẵn, lời giải mở từng bước
  function docTuLam(chu) {
    const dongs = chu.split('\n'), i = dongs.findIndex((l) => { const m = l.match(RE_O); return m && /^lời/i.test(m[1]); });
    if (i < 0) return { de: chu.trim(), buoc: [] };
    const giai = [canDam(dongs[i].match(RE_O)[2] || ''), ...dongs.slice(i + 1)];
    const buoc = [];
    giai.forEach((l) => { if (!buoc.length || (RE_BUOC.test(l) && buoc[buoc.length - 1].some((x) => x.trim() && (buoc.length > 1 || RE_BUOC.test(x))))) buoc.push([l]); else buoc[buoc.length - 1].push(l); });
    return { de: dongs.slice(0, i).join('\n').trim(), buoc: buoc.map((b) => b.join('\n').trim()).filter(Boolean) };
  }

  const LA_MA = { I: 1, V: 5, X: 10 };
  const soChang = (s) => (/^\d+$/.test(s) ? +s : [...s.toUpperCase()].reduce((t, c, i, a) => t + (LA_MA[c] < (LA_MA[a[i + 1]] || 0) ? -LA_MA[c] : LA_MA[c]), 0));
  const xepSo = (a, b) => { for (let i = 0; i < Math.max(a.length, b.length); i++) { const d = (a[i] || 0) - (b[i] || 0); if (d) return d; } return 0; };

  // raw: chữ của một file, hoặc mảng nhiều file. Các chương, các bài được xếp lại theo số, gửi rời hay lẫn thứ tự đều được.
  // Trả về lộ trình cùng dạng với DocDe.chiaLoTrinh, mỗi bài thêm { phan: [{ma, chu}], cau, tuLam }
  function doc(raw) {
    const loi = [], canhBao = [];
    const lt = { dau: [], chang: [], bai: [], duoi: '--nen', duoiBai: '--nen-' };
    const bao = (dong, chu, nang) => (nang ? loi : canhBao).push({ dong, chu });
    const gioi = [], p0 = (t) => /^\**\s*(?:ví dụ|bước|câu|dạng|lời giải|bài toán|lưu ý|chú ý|ghi nhớ|gợi ý|đáp án)/iu.test(t);
    let ten = '', chang = null, bai = null, phan = null;
    const moChang = (nhan, tieuDe, so) => {
      chang = lt.chang.find((c) => c.chuong && nhan && c.chuong.nhan === nhan) || null;
      if (!chang) { chang = { chuong: nhan ? { nhan, tieuDe, noiDung: '' } : null, bai: [], so: so || 0 }; lt.chang.push(chang); }
    };
    chuanMd([].concat(raw).join('\n\n')).forEach((l, i) => {
      const dong = i + 1, rao = (l.match(/^\s*(#{1,6})\s/) || [])[1], t = l.replace(/^\s*#+\s*/, '').trim(), dam = /^\*\*[^*]+\*\*$/.test(t);
      let m;
      if ((rao || dam) && (m = boDam(t).match(RE_CHANG)) && !(phan && !rao)) { moChang(m[1][0].toUpperCase() + m[1].slice(1).toLowerCase() + ' ' + m[2], m[3].replace(/\s*\(tiếp(?: theo)?\)\s*$/i, ''), soChang(m[2])); bai = null; phan = null; return; }
      if ((rao || (dam && (!phan || phan.ma !== 'luyenTap'))) && (m = boDam(t).match(RE_BAI))) {
        if (!chang) moChang('', '');
        bai = { nhan: 'Bài ' + m[1], tieuDe: m[2], so: m[1].split('.').map(Number), muc: [], phan: [], dong };
        chang.bai.push(bai); phan = null;
        return;
      }
      if (rao === '#' && !bai && !chang) { ten = ten || boDam(t); return; }
      if (!bai) { if (!/^\s*(?:-\s+)?(?:\d+[.)]\s+)?\**\s*Bài\s+\d/iu.test(l) && !rao) (chang && chang.chuong ? chang.gioi = chang.gioi || [] : gioi).push(l); return; }
      const p = docTenPhan(l, new Set(bai.phan.map((x) => x.ma)), phan && phan.ma);
      if (p) { phan = { ma: p.ma, dongs: p.con ? [{ l: p.con, dong }] : [] }; bai.phan.push(phan); return; }
      // Tên mục lớn chen giữa hai bài (ví dụ "Phần nâng dần"): khép bài đang mở, không trộn vào nội dung
      if (rao && !p0(t) && (rao.length <= 2 || (rao.length === 3 && (!phan || phan.ma === 'video')))) { bao(dong, 'mục "' + boDam(t).slice(0, 60) + '" không thuộc bài nào nên không hiện.'); bai = null; phan = null; return; }
      const y = rao && !RE_CAU.test(l) && !RE_O.test(l) ? '**' + boDam(t) + '**' : l;
      if (!phan) { if (!y.trim()) return; phan = { ma: 'dau', dongs: [] }; bai.phan.push(phan); }
      phan.dongs.push({ l: y, dong });
    });

    // Bài chỉ có tên (ví dụ danh sách bài ở đầu file) thì bỏ
    lt.chang.forEach((c) => {
      c.bai = c.bai.filter((b) => { const co = b.phan.some((p) => p.dongs.some((x) => x.l.trim())); if (!co) bao(b.dong, b.nhan + ' chưa có nội dung nên không hiện.'); return co; });
      if (c.chuong && c.gioi) c.chuong.noiDung = c.gioi.join('\n').trim();
    });
    lt.chang = lt.chang.filter((c) => c.bai.length);
    lt.chang.sort((a, b) => a.so - b.so);
    lt.chang.forEach((c) => c.bai.sort((a, b) => xepSo(a.so, b.so)));
    const co = new Set();
    lt.chang.forEach((c, i) => c.bai.forEach((b) => {
      let k = (c.chuong ? c.chuong.nhan + '|' : '') + b.nhan;
      if (co.has(k)) bao(b.dong, b.nhan + ' xuất hiện hai lần trong cùng một chương.', true);
      while (co.has(k)) k += '+';
      co.add(k); b.khoa = k; b.chang = i; b.vt = lt.bai.length; lt.bai.push(b);
    }));

    lt.bai.forEach((b) => {
      const ten = b.nhan;
      if (!b.tieuDe) bao(b.dong, ten + ' chưa có tên bài.', true);
      b.cau = []; b.tuLam = null;
      b.phan.forEach((p) => {
        p.chu = p.dongs.map((x) => x.l).join('\n').trim();
        if (p.ma === 'luyenTap') { const r = docLuyenTap(p.dongs, (d, c, n) => bao(d, ten + ', ' + c, n)); p.dau = r.dau; b.cau = r.cau; }
        if (p.ma === 'tuLam') b.tuLam = docTuLam(p.chu);
        if (p.ma === 'viDu') p.vd = chiaViDu(p.chu);
        delete p.dongs;
      });
      PHAN.forEach((p) => { if (!b.phan.some((x) => x.ma === p[0])) bao(b.dong, ten + ' thiếu phần "' + p[1] + '".'); });
      if (b.phan.some((x) => x.ma === 'luyenTap') && !b.cau.length) bao(b.dong, ten + ': phần Luyện tập chưa có câu nào bắt đầu bằng "Câu 1."', true);
      const vd = b.phan.find((x) => x.ma === 'video');
      if (vd && vd.chu.split('\n').filter((l) => l.trim()).length > 3) bao(b.dong, ten + ': phần Từ khóa tìm video nhiều hơn 3 dòng, có thể lẫn lời nhắn thừa.');
      if (b.tuLam && !b.tuLam.buoc.length) bao(b.dong, ten + ': phần Tự làm lại chưa có dòng "Lời giải:".');
      b.cau.forEach((c) => {
        const t = ten + ', Câu ' + c.so;
        if (!c.de) bao(c.dong, t + ' chưa có nội dung.', true);
        if (!c.dapAn) bao(c.dong, t + ' chưa có dòng "Đáp án:".', true);
        else if (c.o[0].kieu === 'tu') bao(c.dong, t + ': đáp án "' + c.dapAn.slice(0, 60) + '" không chấm tự động được, người học sẽ tự so.');
        if (!c.loiGiai) bao(c.dong, t + ' chưa có dòng "Lời giải:".', true);
        if (!c.goiY.length) bao(c.dong, t + ' chưa có gợi ý.');
        if (!c.neuSai) bao(c.dong, t + ' chưa có dòng "Nếu sai:".');
        if (c.luaChon.length && c.o[0].kieu !== 'chon') bao(c.dong, t + ' có lựa chọn A, B, C, D nhưng đáp án không phải một chữ cái.', true);
      });
      const soat = (chu, noi) => {
        D.khoi(chu, { bao: (m) => bao(b.dong, ten + ', ' + noi + ': ' + m + '.', true) });
        if (/cần kiểm tra lại/i.test(chu)) bao(b.dong, ten + ', ' + noi + ': còn ghi "cần kiểm tra lại".', true);
        if (/https?:\/\//.test(chu)) bao(b.dong, ten + ', ' + noi + ': có đường link.', true);
      };
      b.phan.forEach((p) => soat(p.chu, TEN_PHAN[p.ma] || 'đầu bài'));
    });
    if (!lt.bai.length) bao(1, 'Chưa thấy bài nào. Mỗi bài bắt đầu bằng "### Bài 1. Tên bài".', true);
    lt.ten = ten;
    lt.dau.push({ loai: 'moDau', nhan: 'Học lại từ gốc', tieuDe: ten, noiDung: gioi.join('\n').trim() });
    return { lt, loi, canhBao };
  }
  const hinh = (b) => b.phan.flatMap((p) => D.timHinh(p.chu));

  // -----------------------------------------------------------------------
  // ĐỌC ĐÁP ÁN VÀ CHẤM
  // Đáp án và chữ người học gõ đi qua cùng một bộ đọc, nên 1/2, 0,5 và \frac{1}{2} là một.
  // -----------------------------------------------------------------------
  const LENH = { cdot: '*', times: '*', div: '/', pi: 'π', infty: '∞', le: '≤', leq: '≤', leqslant: '≤', ge: '≥', geq: '≥', geqslant: '≥', lt: '<', gt: '>', ne: '≠', neq: '≠', cup: '∪', in: '∈', pm: '±', approx: '≈', Delta: 'Δ', setminus: '\u2216', backslash: '\u2216', emptyset: '∅', varnothing: '∅', circ: '°', degree: '°', mid: '|', vert: '|' };
  // LaTeX hoặc chữ gõ tay về một dòng phẳng: \frac{a}{b} thành ((a)/(b)), x² thành x^2
  function phang(chu) {
    let s = D.chuanHoa(chu).replace(/([Rℝ]\s*\}?\s*)\\\s*(?=\{)/g, '$1\u2216').replace(/\*\*|\/\/(?=\S)|\$/g, ' ').replace(/\{,\}/g, ',').replace(/\\([{}])/g, (_, x) => (x === '{' ? '\uE000' : '\uE001'))
      .replace(/\\(?:left|right|displaystyle|big|Big|bigl|bigr|limits|quad|qquad)(?![a-zA-Z])/g, ' ').replace(/\\[,;:!> ]|~/g, ' ').replace(/\\%/g, '%')
      .replace(/\\[dtc]frac/g, '\\frac').replace(/\\frac\s*(\d)\s*(\d)/g, '\\frac{$1}{$2}').replace(/\\sqrt\s*(\d|[a-z])/g, '\\sqrt{$1}').replace(/\\mathbb\s*\{?R\}?/g, 'ℝ');
    for (let truoc = ''; truoc !== s;) {
      truoc = s;
      s = s.replace(/\\(?:text|mathrm|operatorname|mathbf|textbf|vec|overrightarrow|overline)\s*\{([^{}]*)\}/g, ' $1 ')
        .replace(/\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, '(($1)/($2))').replace(/\\sqrt\s*\[([^\]]*)\]\s*\{([^{}]*)\}/g, 'mũ(($2);($1))')
        .replace(/\\sqrt\s*\{([^{}]*)\}/g, 'sqrt($1)').replace(/\^\s*\{([^{}]*)\}/g, '^($1)').replace(/_\s*\{([^{}]*)\}/g, '_$1');
    }
    return s.replace(/\\([a-zA-Z]+)/g, (g, x) => (LENH[x] !== undefined ? LENH[x] : /^(sin|cos|tan|cot|log|ln|lg)$/.test(x) ? ' ' + x + ' ' : g))
      .replace(/\uE000/g, '{').replace(/\uE001/g, '}').replace(/\^\(\s*°\s*\)|\^\s*°/g, '°')
      .replace(/[\u2212\u2013\u2014]/g, '-').replace(/[×·•∙]/g, '*').replace(/÷/g, '/').replace(/²/g, '^2').replace(/³/g, '^3')
      .replace(/≤|<=|=</g, '≤').replace(/≥|>=/g, '≥').replace(/!=|<>/g, '≠').replace(/vô cực|vô cùng|\boo\b|\bvc\b/gi, '∞').replace(/\s+/g, ' ').trim();
  }
  const boDau = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();

  // Biểu thức toán nhỏ: + - * / ^, ngoặc, |x|, căn, sin cos tan cot log ln, π, e, nhân ngầm 2x.
  // Trả về { tinh(giá trị các biến), bien } hoặc null nếu không đọc được.
  const HAM = { sqrt: Math.sqrt, căn: Math.sqrt, '√': Math.sqrt, sin: Math.sin, cos: Math.cos, tan: Math.tan, cot: (x) => 1 / Math.tan(x), ln: Math.log, lg: Math.log10, log: Math.log10 };
  function bieuThuc(chu, nghin) {
    const t = [], bien = new Set();
    let s = chu.trim();
    while (s) {
      let m;
      if ((m = s.match(/^\s+/))) { /* bỏ */ }
      else if (nghin && (m = s.match(/^[1-9]\d{0,2}(?:\.\d{3})+(?![\d.,])/))) t.push(['so', +m[0].replace(/\./g, '')]);
      else if ((m = s.match(/^(?:\d+(?:[.,]\d+)?|[.,]\d+)/))) t.push(['so', +m[0].replace(',', '.')]);
      else if ((m = s.match(/^(?:sqrt|căn|√|sin|cos|tan|cot|log|ln|lg|mũ)/i))) t.push(['ham', m[0].toLowerCase()]);
      else if ((m = s.match(/^(?:pi|π)/i))) t.push(['so', Math.PI]);
      else if ((m = s.match(/^∞/))) t.push(['so', Infinity]);
      else if ((m = s.match(/^e(?![a-z])/))) t.push(['so', Math.E]);
      else if ((m = s.match(/^([a-zA-ZΔα-ω])(?:_(\w+))?(?!')/))) { const b = m[1] + (m[2] || ''); bien.add(b); t.push(['bien', b]); }
      else if ((m = s.match(/^[-+*/^()|;_[\]]/))) t.push([m[0] === '[' ? '(' : m[0] === ']' ? ')' : m[0]]);
      else return null;
      s = s.slice(m[0].length);
    }
    let i = 0, trongTri = 0;
    const la = (x) => !!t[i] && t[i][0] === x;
    const can = (x) => { if (!la(x)) throw 0; i++; };
    const moDau = () => la('so') || la('bien') || la('ham') || la('(') || (la('|') && !trongTri);
    const cong = () => { let a = nhan(); while (la('+') || la('-')) { const tru = la('-'); i++; const x = a, b = nhan(); a = tru ? (v) => x(v) - b(v) : (v) => x(v) + b(v); } return a; };
    const nhan = () => {
      let a = dau();
      for (;;) {
        const x = a;
        if (la('*')) { i++; const b = dau(); a = (v) => x(v) * b(v); }
        else if (la('/')) { i++; const b = dau(); a = (v) => x(v) / b(v); }
        else if (moDau()) { const b = mu(); a = (v) => x(v) * b(v); }
        else return a;
      }
    };
    const dau = () => { if (la('-')) { i++; const a = dau(); return (v) => -a(v); } if (la('+')) { i++; return dau(); } return mu(); };
    const mu = () => { const a = nguyen(); if (!la('^')) return a; i++; const b = la('-') || la('+') ? dau() : mu(); return (v) => Math.pow(a(v), b(v)); };
    const nguyen = () => {
      const x = t[i];
      if (!x) throw 0;
      i++;
      if (x[0] === 'so') return () => x[1];
      if (x[0] === 'bien') return (v) => v[x[1]];
      if (x[0] === '(') { const cu = trongTri; trongTri = 0; const a = cong(); trongTri = cu; can(')'); return a; }
      if (x[0] === '|') { trongTri++; const a = cong(); trongTri--; can('|'); return (v) => Math.abs(a(v)); }
      if (x[0] === 'ham') {
        if (x[1] === 'mũ') { can('('); const a = cong(); can(';'); const n = cong(); can(')'); return (v) => { const k = n(v), y = a(v); return y < 0 && k % 2 ? -Math.pow(-y, 1 / k) : Math.pow(y, 1 / k); }; }
        const f = HAM[x[1]];
        let co = null, so = null;
        if (x[1] === 'log' && la('_')) { i++; co = nguyen(); }
        if (la('^')) { i++; so = nguyen(); }
        let a;
        if (la('(')) a = nguyen(); else { a = la('-') ? dau() : mu(); while (!/^(?:sqrt|căn|√)$/.test(x[1]) && moDau() && !la('ham')) { const y = a, b = mu(); a = (v) => y(v) * b(v); } }
        const g = co ? (v) => Math.log(a(v)) / Math.log(co(v)) : (v) => f(a(v));
        return so ? (v) => Math.pow(g(v), so(v)) : g;
      }
      throw 0;
    };
    try { const f = cong(); return i === t.length ? { tinh: f, bien } : null; } catch (e) { return null; }
  }
  const MAU = [0.37, 1.73, 2.91, -0.83, -2.27, 5.3, 0.052, 11.4];
  const thu = (bt, k, bien) => bt.tinh(Object.fromEntries([...bien].map((b, i) => [b, MAU[(k + i * 3) % MAU.length] + i * 0.0137])));
  const ganBang = (a, b, sai) => a === b || (Number.isFinite(a) && Number.isFinite(b) && Math.abs(a - b) <= Math.max(sai || 0, 1e-9 * Math.max(1, Math.abs(a), Math.abs(b))));
  // Hai biểu thức bằng nhau khi cho cùng kết quả ở nhiều điểm thử
  function bang(a, b, sai) {
    const bien = new Set([...a.bien, ...b.bien]);
    if (!bien.size) return ganBang(a.tinh({}), b.tinh({}), sai);
    let co = 0;
    for (let k = 0; k < MAU.length; k++) {
      const x = thu(a, k, bien), y = thu(b, k, bien);
      if (Number.isNaN(x) && Number.isNaN(y)) continue;
      if (!ganBang(x, y, sai)) return false;
      co++;
    }
    return co > 1;
  }
  // Hai phương trình là một nếu (vế trái trừ vế phải) tỉ lệ với nhau
  function cungPhuongTrinh(a, b) {
    const bien = new Set([...a.bien, ...b.bien]);
    let ti = null, co = 0;
    for (let k = 0; k < MAU.length; k++) {
      const x = thu(a, k, bien), y = thu(b, k, bien);
      if (!Number.isFinite(x) || !Number.isFinite(y) || Math.abs(y) < 1e-9) continue;
      if (ti === null) ti = x / y; else if (!ganBang(x / y, ti, 1e-7 * Math.abs(ti))) return false;
      co++;
    }
    return co > 1 && Math.abs(ti) > 1e-9;
  }

  // Cắt chuỗi tại các dấu ngăn nằm ngoài mọi ngoặc
  function catNgoai(s, re) {
    const out = [''];
    let sau = 0;
    for (let i = 0; i < s.length;) {
      if (/[([{]/.test(s[i])) sau++; else if (/[)\]}]/.test(s[i])) sau--;
      const m = !sau && s.slice(i).match(re);
      if (m && m.index === 0 && m[0]) { out.push(''); i += m[0].length; } else { out[out.length - 1] += s[i]; i++; }
    }
    return out.map((x) => x.trim()).filter(Boolean);
  }
  const RE_TEN = /^(?:[a-zA-ZΔα-ω]|[A-Z]{2,4}|(?:max|min|lim)[^=]{0,18})(?:_?\w{1,4})?\s*'{0,2}\s*(?:\([^()]*\))?$/;
  const RE_DONVI = /\s*(%|°|(?:mét|giây|phút|giờ|đồng|nghìn đồng|triệu đồng|tỉ đồng|ngày|người|cách|số|điểm|đơn vị(?: diện tích| thể tích)?|đvdt|đvtt|km|cm|dm|mm|m|kg|g|s|h)(?:\^[23])?(?:\/(?:s|h|giây|giờ))?)$/iu;

  // Đọc một kết quả: { kieu: 'so' | 'bt' | 'bo' | 'pt' | 'chu', ... } hoặc null
  function docKq(chu, nghin) {
    let s = phang(chu).replace(/[.;,\s]+$/, '');
    if (!s) return null;
    const kd = boDau(s).replace(/\s+/g, '');
    if (/^(?:phuongtrinh|batphuongtrinh)?(?:dacho)?vonghiem$|^(?:[sd]=)?(?:∅|\{\})$/.test(kd)) return { kieu: 'chu', khoa: 'vô nghiệm' };
    if (/^(?:[sd]=|x∈)?(?:ℝ|r)$|^(?:dungvoi)?moi(?:sothuc|x|xthuocr|x∈r)$|^vosonghiem$/.test(kd)) return { kieu: 'chu', khoa: 'ℝ' };
    if (/\u2216|\\/.test(s) && /^(?:[sd]=|x∈)?[ℝr][\u2216\\]\{/.test(kd)) return { kieu: 'chu', khoa: kd.replace(/^[^=∈]*[=∈]/, '').replace(/^r/, 'ℝ').replace(/\\/g, '\u2216') };
    if (/[<>≤≥]/.test(s)) return docBatDangThuc(s);
    if (/\\/.test(s)) return null;

    // Khoảng, đoạn, tọa độ: (1; 3), (-∞; 2) ∪ [5; +∞), M(1; -2)
    const bo = [];
    let thua = '', i = 0;
    while (i < s.length) {
      if (/[([]/.test(s[i])) {
        let sau = 0, j = i;
        for (; j < s.length; j++) { if (/[([]/.test(s[j])) sau++; else if (/[)\]]/.test(s[j]) && --sau === 0) break; }
        const o = catNgoai(s.slice(i + 1, j), /^;/);
        if (j < s.length && o.length > 1 && !/mũ$/.test(thua)) { const pt = o.map((x) => bieuThuc(x, nghin)); if (pt.some((x) => !x)) return null; bo.push({ mo: s[i], dong: s[j], pt }); i = j + 1; continue; }
      }
      thua += s[i++];
    }
    if (bo.length) {
      const con = thua.replace(/khoảng|đoạn|các|mỗi|hoặc|và|trên|điểm|∪|∈|[;,=\s]/gi, '');
      if (con.length > 3 || /\d/.test(con.replace(/^[A-Z]\d?/, ''))) return null;
      if (bo.length === 1 && bo[0].pt.length === 2 && bo[0].pt[0].tinh({}) === -Infinity && bo[0].pt[1].tinh({}) === Infinity) return { kieu: 'chu', khoa: 'ℝ' };
      return { kieu: 'bo', bo };
    }

    // Một hay nhiều số, một biểu thức, một phương trình
    if ((i = s.match(/^(?:[A-Za-z]\s*=\s*)?\{(.*)\}$/))) s = i[1];
    let gan = false, donVi = '';
    const gt = [];
    for (let x of catNgoai(s, /^(?:;|,(?=\s)|\s(?:và|hoặc|hay)(?=\s))/)) {
      if (/≈/.test(x)) { gan = true; x = x.replace(/≈/g, '='); }
      const ve = x.replace(/^\s*=/, '').split('=').map((y) => y.trim());
      x = ve[ve.length - 1];
      if (ve.length > 1) {
        if (ve.slice(0, -1).some((y, k) => !RE_TEN.test(y) && !(k && bieuThuc(y, nghin)))) {
          if (ve.length !== 2) return null;
          const a = bieuThuc(ve[0], nghin), b = bieuThuc(ve[1], nghin);
          return a && b && (a.bien.size || b.bien.size) ? { kieu: 'pt', pt: { bien: new Set([...a.bien, ...b.bien]), tinh: (v) => a.tinh(v) - b.tinh(v) } } : null;
        }
      }
      const dv = x.match(RE_DONVI);
      if (dv && dv.index > 0) { const b = bieuThuc(x.slice(0, dv.index), nghin); if (b && !b.bien.size) { donVi = dv[1]; x = x.slice(0, dv.index); } }
      const hai = /±/.test(x) ? [x.replace(/±/g, '+'), x.replace(/±/g, '-')] : [x];
      for (const y of hai) {
        const b = bieuThuc(y, nghin);
        if (!b) return null;
        const le = gan && (y.match(/[.,](\d+)\s*$/) || [])[1];
        gt.push(Object.assign(b, { sai: gan ? 0.5 * Math.pow(10, -(le ? le.length : 0)) + 1e-9 : 0 }));
      }
    }
    if (!gt.length) return null;
    if (gt.every((x) => !x.bien.size)) return gt.some((x) => Number.isNaN(x.tinh({}))) ? null : { kieu: 'so', gt, donVi };
    return gt.length === 1 ? { kieu: 'bt', gt } : null;
  }
  // x > 2, 1 < x ≤ 3, x < 1 hoặc x > 3 đổi thành khoảng
  function docBatDangThuc(s) {
    const VO = (x) => ({ tinh: () => x, bien: new Set() }), bo = [];
    for (const p of catNgoai(s, /^(?:;|,(?=\s)|∪|\s(?:hoặc|hay)(?=\s))/)) {
      const x = p.split(/([<>≤≥])/).map((y) => y.trim());
      const la = (y) => /^[a-zA-Z]$/.test(y);
      const so = (y) => { const b = bieuThuc(y); if (!b || b.bien.size) throw 0; return b; };
      try {
        if (x.length === 3 && (la(x[0]) || la(x[2]))) {
          const nguoc = la(x[2]), k = nguoc ? { '<': '>', '>': '<', '≤': '≥', '≥': '≤' }[x[1]] : x[1], a = so(nguoc ? x[0] : x[2]);
          bo.push(/[<≤]/.test(k) ? { mo: '(', dong: k === '≤' ? ']' : ')', pt: [VO(-Infinity), a] } : { mo: k === '≥' ? '[' : '(', dong: ')', pt: [a, VO(Infinity)] });
        } else if (x.length === 5 && la(x[2]) && /[<≤]/.test(x[1]) && /[<≤]/.test(x[3])) bo.push({ mo: x[1] === '≤' ? '[' : '(', dong: x[3] === '≤' ? ']' : ')', pt: [so(x[0]), so(x[4])] });
        else return null;
      } catch (e) { return null; }
    }
    return bo.length ? { kieu: 'bo', bo, bdt: true } : null;
  }

  // Đáp án của một câu thành các ô trả lời: [{ nhan, kieu, kq }]. Kiểu 'tu' là người học tự so.
  function docDapAn(chu, luaChon) {
    const s = boDam(chu).replace(/\s+$/, ''), TU = [{ nhan: '', kieu: 'tu' }];
    if (luaChon.length) { const m = s.match(/^([A-D])(?![\p{L}\d])/u); return m && 'ABCD'.indexOf(m[1]) < luaChon.length ? [{ nhan: '', kieu: 'chon', dung: 'ABCD'.indexOf(m[1]) }] : TU; }
    const mot = (x, nhan) => {
      const ds = x.trim().match(/^(đúng|sai)(?![\p{L}])/iu);
      if (ds) return { nhan, kieu: 'ds', dung: /^đ/i.test(ds[1]) };
      const kq = docKq(x, true);
      return kq && { nhan, kieu: 'go', kq };
    };
    // a) ... b) ...
    if (/^a\)/.test(s)) {
      const p = s.split(/(?:^|[\s;,.])([a-e])\)\s*/).slice(1), o = [];
      for (let i = 0; i < p.length; i += 2) o.push('abcde'[i / 2] === p[i] ? mot(p[i + 1].replace(/[;,.\s]+$/, ''), p[i] + ')') : null);
      return o.length && o.every(Boolean) ? o : TU;
    }
    const x = mot(s, '');
    if (x) return [x];
    // "Đồng biến trên (0; 2); nghịch biến trên (2; +∞)": mỗi cụm chữ là một ô
    const o = catNgoai(s.replace(/\$/g, ' ').replace(/\n+/g, ' ; '), /^(?:;|[.,](?=\s)|\s(?:và|còn)(?=\s+\p{L}{2,}\s))/u).map((p) => {
      const m = p.match(/^((?:\p{L}{2,}\s+){1,9}?)(?=[^\p{L}]|[a-zA-Z]\s*[=(<>≤≥]|\\)(.*)$/u);
      return m ? mot(m[2].replace(/^[:=]\s*/, ''), m[1].trim().replace(/^\p{L}/u, (c) => c.toUpperCase())) : null;
    });
    return o.length && o.every(Boolean) ? o : TU;
  }

  // So chữ người học gõ với một ô: true, false, hoặc null nếu không đọc được
  function soGo(kq, chu, de) {
    const doc = (nghin, s) => docKq(s, nghin);
    let s = String(chu || '').trim();
    if (!s) return null;
    const co = kq.kieu === 'bt' ? new Set(kq.gt[0].bien) : null;
    // Bàn phím điện thoại hay viết hoa chữ đầu: X^2 khi đáp án dùng x
    if (co) s = s.replace(/[A-Z]/g, (c) => (!co.has(c) && co.has(c.toLowerCase()) ? c.toLowerCase() : c));
    else if (/^[A-Z]\s*[=<>≤≥]/.test(s)) s = s[0].toLowerCase() + s.slice(1);
    const cac = [doc(false, s), doc(true, s)].filter(Boolean);
    // "2,5" khi cần hai số cũng có thể là 2 và 5
    if (kq.kieu === 'so' && kq.gt.length > 1 && /^-?\d+(?:,-?\d+)+$/.test(s.replace(/\s/g, ''))) cac.push(doc(false, s.replace(/,/g, ';')));
    if (!cac.length) return null;
    if (cac.some((n) => khop(kq, n))) return kq.kieu === 'bt' && chepDe(kq, s, de) ? 'de' : true;
    return false;
  }
  function khop(kq, n) {
    const cungBo = (a, b, sai) => a.length === b.length && (() => { const con = b.slice(); return a.every((x) => { const k = con.findIndex((y) => sai(x, y)); if (k < 0) return false; con.splice(k, 1); return true; }); })();
    if (kq.kieu === 'chu') return n.kieu === 'chu' && n.khoa === kq.khoa;
    if (kq.kieu === 'so') return n.kieu === 'so' && cungBo(kq.gt, n.gt, (a, b) => bang(a, b, Math.max(a.sai, b.sai)));
    if (kq.kieu === 'bt') return (n.kieu === 'bt' || (n.kieu === 'so' && n.gt.length === 1)) && bang(kq.gt[0], n.gt[0]);
    if (kq.kieu === 'pt') return n.kieu === 'pt' ? cungPhuongTrinh(kq.pt, n.pt) : false;
    return n.kieu === 'bo' && cungBo(kq.bo, n.bo, (a, b) => a.mo === b.mo && a.dong === b.dong && a.pt.length === b.pt.length && a.pt.every((x, i) => bang(x, b.pt[i])));
  }
  // Gõ lại y nguyên biểu thức của đề thì chưa phải là làm bài (rút gọn, phân tích, khai triển)
  function chepDe(kq, s, de) {
    const gon = (x) => phang(x).replace(/^[^=]*=/, '').replace(/[\s*()]/g, '');
    const n = gon(s);
    return n !== gon(kq.goc || '') && [...String(de || '').matchAll(/\$+([^$]+)\$+/g)].some((m) => m[1].split('=').some((x) => gon(x) === n));
  }

  // Chấm cả câu. v = { số ô: giá trị }. Trả về 'dung' | 'sai' | 'thieu' | 'la' (không đọc được) | 'de'
  function cham(c, v) {
    const kq = c.o.map((o, i) => {
      const x = (v || {})[i];
      if (x === undefined || x === null || x === '') return 'thieu';
      if (o.kieu !== 'go') return +x === +o.dung ? 'dung' : 'sai';
      const r = soGo(Object.assign(o.kq, { goc: c.dapAn }), x, c.de);
      return r === null ? 'la' : r === 'de' ? 'de' : r ? 'dung' : 'sai';
    });
    return { o: kq, chung: ['thieu', 'la', 'de', 'sai'].find((k) => kq.includes(k)) || 'dung' };
  }

  // -----------------------------------------------------------------------
  // VẼ
  // ctx = { nd(chu): HTML của một khối chữ, lam: { số câu: {v, g, kq, giai} } }
  // -----------------------------------------------------------------------
  // "xem lại Bài 1.2" thành đường dẫn tới bài đó, nếu trong chương có bài này
  const noiBai = (html, ctx) => html.replace(/(<[^>]*>)|bài\s+(\d+(?:\.\d+)+)/giu, (g, the, so) => { const l = !the && ctx.linkBai && ctx.linkBai('Bài ' + so); return l ? '<a href="' + l + '">' + g + '</a>' : g; });
  const demDung = (b, lam) => b.cau.filter((c) => ((lam || {})[c.so] || {}).kq === 'dung').length;
  const PHIM = [['√', '√('], ['x²', '^2'], ['xⁿ', '^'], ['∞', '∞'], ['(', '('], [';', '; '], [')', ')'], ['/', '/']];

  function veCau(c, s, ctx) {
    const st = s || {}, v = st.v || {}, kq = st.kq, xong = kq === 'dung', tu = c.o[0].kieu === 'tu';
    const d = ' data-cau="' + c.so + '"';
    const r = kq && kq !== 'dung' && !tu ? cham(c, v).o : [];
    const lopO = (i) => (xong ? ' dung' : r[i] === 'sai' || r[i] === 'la' || r[i] === 'de' ? ' sai' : r[i] === 'dung' ? ' dung' : '');
    const g = Math.min(st.g || 0, c.goiY.length), hetGoiY = g >= c.goiY.length;
    let than = '';
    if (c.o[0].kieu === 'chon') than = '<div class="options-list' + (c.luaChon.some((x) => x.length > 40) ? ' single-col' : '') + '">' + c.luaChon.map((x, i) => {
      const chon = +v[0] === i && v[0] !== undefined;
      return '<button type="button" class="opt-btn' + (chon ? (xong ? ' is-correct' : kq === 'sai' ? ' is-wrong' : ' selected') : '') + '" data-v="nen-chon"' + d + ' data-o="0" data-gt="' + i + '" aria-pressed="' + chon + '"' + (xong ? ' disabled' : '') + '><span class="opt-letter">' + 'ABCD'[i] + '</span><span>' + trongDong(x) + '</span></button>';
    }).join('') + '</div>';
    else if (!tu) than = '<div class="nen-cac-o">' + c.o.map((o, i) => {
      const nhan = o.nhan ? '<span class="nen-o-nhan">' + trongDong(o.nhan) + '</span>' : '';
      if (o.kieu === 'ds') return '<div class="nen-o">' + nhan + ['Đúng', 'Sai'].map((x, k) => { const gt = k ? 0 : 1, chon = v[i] !== undefined && +v[i] === gt; return '<button type="button" class="tf-btn nen-ds' + (chon ? ' chon' + lopO(i) : '') + '" data-v="nen-chon"' + d + ' data-o="' + i + '" data-gt="' + gt + '" aria-pressed="' + chon + '"' + (xong ? ' disabled' : '') + '>' + x + '</button>'; }).join('') + '</div>';
      return '<label class="nen-o">' + nhan + '<input type="text" class="sa-input nen-go' + lopO(i) + '" placeholder="Đáp số" aria-label="Đáp số Câu ' + c.so + (o.nhan ? ' ' + thoatThuocTinh(o.nhan) : '') + '" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="done" data-nen-go' + d + ' data-o="' + i + '" value="' + thoatThuocTinh(v[i] || '') + '"' + (xong ? ' disabled' : '') + '>' + (o.kq.donVi ? '<span>' + thoat(o.kq.donVi) + '</span>' : '') + '</label>';
    }).join('') + '</div>' + (!xong && c.o.some((o) => o.kieu === 'go') ? '<div class="nen-phim" role="group" aria-label="Phím kí hiệu">' + PHIM.map((p) => '<button type="button" tabindex="-1" data-phim="' + p[1] + '">' + p[0] + '</button>').join('') + '</div>' : '');

    const LOI = { sai: 'Chưa khớp, thử lại nhé.', thieu: 'Còn ô chưa ghi.', la: 'Chưa đọc được cách ghi này. Ví dụ cách ghi: 3/4, x^2, sqrt(3), (1; 5).', de: 'Đây vẫn là biểu thức trong đề, làm thêm bước nữa nhé.' };
    let bao = '';
    if (tu && kq === 'sai') bao = '<div class="nen-bao" role="status"><strong>So lại từng bước với lời giải để tìm chỗ khác nhau.</strong>' + (c.neuSai ? '<div class="nen-neu-sai">' + noiBai(ctx.nd(c.neuSai), ctx) + '</div>' : '') + '</div>';
    else if (xong) bao = '<div class="nen-bao dung" role="status"><strong>Đúng rồi.</strong> Đáp án: ' + trongDong(c.dapAn.replace(/\n+/g, '; ')) + '</div>';
    else if (kq) bao = '<div class="nen-bao" role="status"><strong>' + (LOI[kq] || LOI.sai) + '</strong>' + (kq === 'sai' && c.neuSai ? '<div class="nen-neu-sai">' + noiBai(ctx.nd(c.neuSai), ctx) + '</div>' : '') + '</div>';

    const goi = c.goiY.slice(0, g).map((x, i) => '<div class="nen-goi-y"><span class="nen-goi-so">Gợi ý ' + (i + 1) + '</span><div>' + ctx.nd(x) + '</div></div>').join('');
    const giai = st.giai ? '<div class="nen-giai"><strong>' + (xong ? 'Lời giải' : 'Đáp án: ' + trongDong(c.dapAn.replace(/\n+/g, '; '))) + '</strong>' + ctx.nd(c.loiGiai) + '</div>' : '';
    const nut = [];
    if (tu && !xong) nut.push(st.giai ? '<button type="button" class="btn btn-sm btn-primary" data-v="nen-tu"' + d + ' data-gt="1">Mình làm đúng</button><button type="button" class="btn btn-sm" data-v="nen-tu"' + d + ' data-gt="0">Mình làm chưa đúng</button>' : '<span class="nen-nho">Làm ra giấy, rồi mở lời giải để so.</span>');
    else if (!xong) nut.push('<button type="button" class="btn btn-sm btn-primary" data-v="nen-kiemtra"' + d + '>Kiểm tra</button>');
    if (!xong && !hetGoiY) nut.push('<button type="button" class="btn btn-sm" data-v="nen-goiy"' + d + '>Mở gợi ý ' + (g + 1) + '/' + c.goiY.length + '</button>');
    if (!st.giai && (xong || hetGoiY)) nut.push('<button type="button" class="btn btn-sm" data-v="nen-giai"' + d + '>Xem lời giải</button>');
    return '<div class="nen-cau' + (xong ? ' xong' : '') + '" id="nen-cau-' + c.so + '"><div class="nen-cau-dau"><span class="q-num">Câu ' + c.so + '</span>' + (c.mucDo ? '<span class="nen-muc">' + thoat(c.mucDo) + '</span>' : '') + (xong ? '<span class="nen-tich">✓ Đúng</span>' : '') + '</div>' +
      '<div class="q-stem">' + ctx.nd(c.de) + '</div>' + than + goi + bao + giai + (nut.length ? '<div class="nen-nut no-print">' + nut.join('') + '</div>' : '') + '</div>';
  }
  const veDem = (b, lam) => 'Đúng ' + demDung(b, lam) + '/' + b.cau.length + ' câu';

  // Thân của một bài (không gồm tên chặng và nút chuyển bài)
  function veBai(b, ctx) {
    const lam = ctx.lam || {};
    return '<div class="nen-bai"><div class="editorial-card guide-khoi nen-dau"><span class="cluster-tag">' + thoat(b.nhan) + '</span><h2>' + trongDong(b.tieuDe) + '</h2>' +
      b.phan.filter((p) => p.ma === 'dau').map((p) => ctx.nd(p.chu)).join('') +
      '<ol class="nen-buoc">' + b.phan.filter((p) => TEN_PHAN[p.ma] && p.chu).map((p) => '<li><button type="button" data-v="nen-toi" data-toi="nen-' + p.ma + '">' + TEN_PHAN[p.ma] + '</button></li>').join('') + '</ol></div>' +
      b.phan.filter((p) => TEN_PHAN[p.ma] && p.chu).map((p) => {
        const dau = '<section class="editorial-card guide-khoi nen-phan nen-' + p.ma + '" id="nen-' + p.ma + '"><h3>' + TEN_PHAN[p.ma] + (p.ma === 'luyenTap' && b.cau.length ? '<span class="nen-dem" id="nenDem">' + veDem(b, lam) + '</span>' : '') + '</h3>';
        if (p.ma === 'tuLam' && b.tuLam) return dau + ctx.nd(b.tuLam.de) + (b.tuLam.buoc.length ? '<div class="nen-mo">' + b.tuLam.buoc.map((x) => '<div class="nen-mot-buoc" hidden>' + ctx.nd(x) + '</div>').join('') + '<div class="nen-nut no-print"><button type="button" class="btn btn-sm" data-v="nen-buoc">' + tenNutBuoc(b.tuLam.buoc.length, 0) + '</button></div></div>' : '') + '</section>';
        if (p.ma === 'luyenTap') return dau + (p.dau ? ctx.nd(p.dau) : '') + '<p class="nen-nho">Bí thì mở gợi ý từng cái một. Nhiều đáp số thì ngăn bằng dấu chấm phẩy, ví dụ 2; 5.</p>' + b.cau.map((c) => '<div data-o-cau="' + c.so + '">' + veCau(c, lam[c.so], ctx) + '</div>').join('') +
          '<div class="nen-nut no-print"><button type="button" class="btn btn-sm" data-v="nen-lamlai">Làm lại các câu này từ đầu</button></div></section>';
        if (p.ma === 'video') return dau + '<p class="nen-nho">Gõ một trong các cụm này vào ô tìm kiếm, chọn video ngắn và chỉ xem đoạn đúng dạng của bài.</p><ul class="nen-tu-khoa">' + p.chu.split('\n').map((x) => x.replace(/^\s*(?:-|\d+[.)])\s+/, '').replace(/^["“”']+|["“”'.;]+$/g, '').trim()).filter(Boolean).map((x) => '<li>' + trongDong(x) + '</li>').join('') + '</ul></section>';
        if (p.vd && p.vd.length > 1) return dau + p.vd.map((x) => '<div class="nen-vd">' + ctx.nd(x) + '</div>').join('') + '</section>';
        return dau + ctx.nd(p.chu) + '</section>';
      }).join('') + '</div>';
  }
  const tenNutBuoc = (n, da) => (n === 1 ? 'Xem lời giải' : 'Xem bước ' + (da + 1) + '/' + n);
  // Bấm "Xem bước": mở bước kế tiếp, hết bước thì bỏ nút
  function moBuoc(nut) {
    const o = nut.closest('.nen-mo'), b = [...o.querySelectorAll('.nen-mot-buoc')], k = b.findIndex((x) => x.hidden);
    if (k >= 0) b[k].hidden = false;
    if (k + 1 >= b.length) nut.parentElement.remove(); else nut.textContent = tenNutBuoc(b.length, k + 1);
  }

  // -----------------------------------------------------------------------
  // BẤM, GÕ
  // lay() trả về bài đang mở: { bai, lam: bài làm sửa thẳng được, nd, linkBai, xong(phần vừa vẽ lại) }, null nếu không ở trang này
  // -----------------------------------------------------------------------
  function nghe(vung, lay) {
    const cau = (x, so) => x.bai.cau.find((c) => c.so === +so);
    const tt = (x, so) => (x.lam[so] = x.lam[so] || { v: {}, g: 0 });
    const veLai = (x, so) => {
      const o = vung.querySelector('[data-o-cau="' + so + '"]'), d = vung.querySelector('#nenDem');
      o.innerHTML = veCau(cau(x, so), x.lam[so], x);
      if (d) d.textContent = veDem(x.bai, x.lam);
      x.xong(o);
    };
    const kiemTra = (x, so) => { const st = tt(x, so); st.kq = cham(cau(x, so), st.v).chung; veLai(x, so); };
    const toi = (id) => vung.querySelector('#' + id).scrollIntoView({ behavior: 'smooth', block: 'start' });
    const VIEC = {
      'nen-toi': (x, d) => toi(d.toi),
      'nen-buoc': (x, d, nut) => { const o = nut.closest('.nen-mo'); moBuoc(nut); x.xong(o); },
      'nen-chon': (x, d) => { const st = tt(x, d.cau); st.v[d.o] = +d.gt; delete st.kq; if (cau(x, d.cau).o.length === 1) kiemTra(x, d.cau); else veLai(x, d.cau); },
      'nen-kiemtra': (x, d) => kiemTra(x, d.cau),
      'nen-goiy': (x, d) => { tt(x, d.cau).g++; veLai(x, d.cau); },
      'nen-giai': (x, d) => { tt(x, d.cau).giai = 1; veLai(x, d.cau); },
      'nen-tu': (x, d) => { tt(x, d.cau).kq = d.gt === '1' ? 'dung' : 'sai'; veLai(x, d.cau); },
      'nen-lamlai': (x) => { Object.keys(x.lam).forEach((k) => delete x.lam[k]); x.bai.cau.forEach((c) => veLai(x, c.so)); toi('nen-luyenTap'); }
    };
    vung.addEventListener('click', (e) => {
      const nut = e.target.closest('[data-v]'), viec = nut && !nut.disabled && VIEC[nut.dataset.v], x = viec && lay();
      if (x) viec(x, nut.dataset, nut);
    });
    const laGo = (n) => n && n.dataset && n.dataset.nenGo !== undefined;
    // Chỉ mở khi gõ. Mở lúc nút nhận focus sẽ đẩy chính nút khỏi con trỏ trước sự kiện click.
    vung.addEventListener('focusin', (e) => {
      if (laGo(e.target)) e.target.closest('.nen-cau').classList.add('co-phim');
    });
    vung.addEventListener('input', (e) => { const x = laGo(e.target) && lay(); if (x) { tt(x, e.target.dataset.cau).v[e.target.dataset.o] = e.target.value; x.xong(); } });
    vung.addEventListener('keydown', (e) => { const x = e.key === 'Enter' && laGo(e.target) && lay(); if (x) { e.preventDefault(); kiemTra(x, e.target.dataset.cau); } });
    // Phím kí hiệu: chèn vào chỗ con trỏ, không làm mất bàn phím
    vung.addEventListener('pointerdown', (e) => {
      const p = e.target.closest('[data-phim]');
      if (!p) return;
      e.preventDefault();
      const o = laGo(document.activeElement) ? document.activeElement : p.closest('.nen-cau').querySelector('[data-nen-go]');
      o.focus();
      o.setRangeText(p.dataset.phim, o.selectionStart, o.selectionEnd, 'end');
      o.dispatchEvent(new Event('input', { bubbles: true }));
    });
  }

  return { nghe, doc, chuanMd, hinh, docKq, docDapAn, soGo, cham, phang, bieuThuc, veBai, veCau, veDem, demDung, moBuoc };
});
