/* =========================================================================
   DOC-DE.JS: đọc file chữ (.txt) thành dữ liệu cho trang web.
   Chạy được trong trình duyệt (biến DocDe) và trong Node (require).
   Bốn loại file: đề (de-01.txt), cẩm nang (cam-nang.txt),
   thông tin môn (mon.txt) và thông tin web (trang-web.txt).
   ========================================================================= */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.DocDe = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const CHU = 'ABCDEF';
  const TEN_LOAI = {
    tn: 'trắc nghiệm nhiều lựa chọn', ds: 'Đúng/Sai', tln: 'trả lời ngắn', tl: 'tự luận'
  };

  // -----------------------------------------------------------------------
  // CHUẨN HÓA CHỮ
  // -----------------------------------------------------------------------

  // Đổi nội dung file (byte) thành chữ. Nhận UTF-8 và UTF-16 của Notepad.
  function giaiMa(buffer) {
    const b = new Uint8Array(buffer);
    if (b[0] === 0xff && b[1] === 0xfe) return new TextDecoder('utf-16le').decode(b);
    if (b[0] === 0xfe && b[1] === 0xff) return new TextDecoder('utf-16be').decode(b);
    try {
      return new TextDecoder('utf-8', { fatal: true }).decode(b);
    } catch (e) {
      const loi = new Error('File không lưu dạng UTF-8 nên chữ có dấu bị hỏng. Mở file bằng Notepad, chọn Lưu thành (Save As), mục Encoding chọn UTF-8 rồi lưu lại.');
      loi.sai = 'ma-hoa';
      throw loi;
    }
  }

  // Dấu tiếng Việt tổ hợp về dựng sẵn, chữ Ð (eth) về Đ, bỏ BOM, thống nhất xuống dòng.
  function chuanHoa(text) {
    return String(text).replace(/^\uFEFF/, '').normalize('NFC')
      .replace(/\u00D0/g, 'Đ').replace(/[\u200B\u200C\u2060]/g, '')
      .replace(/\r\n?/g, '\n');
  }

  // "−0,96" -> -0.96. Trả NaN nếu không phải một số.
  function docSo(str) {
    if (str === undefined || str === null) return NaN;
    const s = String(str).trim().replace(/[\u2212\u2013\u2014]/g, '-').replace(/\s+/g, '').replace(/,/g, '.');
    return /^[+-]?(\d+(\.\d*)?|\.\d+)$/.test(s) ? Number(s) : NaN;
  }

  const thoat = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const thoatThuocTinh = (s) => thoat(s).replace(/"/g, '&quot;');

  // -----------------------------------------------------------------------
  // ĐỊNH DẠNG TRONG DÒNG: **đậm**, //nghiêng//, `công thức`, ``mã lệnh``, x_{i}, 10^{-3},
  // \frac{a}{b}, \overline{v}, \sqrt{x}, $LaTeX$ và các thẻ <u> <sub> <sup> <br>
  // Mọi thẻ HTML khác bị hiện thành chữ, không chạy.
  // -----------------------------------------------------------------------

  // Từ vị trí dấu "{" trả về vị trí dấu "}" tương ứng, -1 nếu thiếu.
  function dongNgoac(s, i) {
    let sau = 0;
    for (let k = i; k < s.length; k++) {
      if (s[k] === '{') sau++;
      else if (s[k] === '}' && --sau === 0) return k;
    }
    return -1;
  }

  // Tìm dấu $ đóng. "$5 and $10" không bị coi là công thức.
  function dongDoLa(s, i) {
    if (!s[i + 1] || /\s/.test(s[i + 1])) return -1;
    for (let k = i + 1; k < s.length; k++) {
      if (s[k] === '\\') { k++; continue; }
      if (s[k] === '$') return /\s/.test(s[k - 1]) || /\d/.test(s[k + 1] || '') ? -1 : k;
    }
    return -1;
  }

  function trongDong(s, bao) {
    let out = '', i = 0;
    const loi = (m) => { if (bao) bao(m); };
    while (i < s.length) {
      const c = s[i];
      const con = s.slice(i);
      let m;

      if (c === '\\') {
        if ((m = con.match(/^\\(frac|overline|sqrt)\{/))) {
          const a1 = i + m[0].length - 1, a2 = dongNgoac(s, a1);
          if (a2 < 0) { loi('\\' + m[1] + ' thiếu dấu } để đóng'); out += '\\'; i++; continue; }
          const a = trongDong(s.slice(a1 + 1, a2), bao);
          if (m[1] === 'overline') { out += '<span style="text-decoration:overline">' + a + '</span>'; i = a2 + 1; continue; }
          if (m[1] === 'sqrt') { out += '√<span style="text-decoration:overline">' + a + '</span>'; i = a2 + 1; continue; }
          const b2 = s[a2 + 1] === '{' ? dongNgoac(s, a2 + 1) : -1;
          if (b2 < 0) { loi('\\frac cần đủ hai ngoặc: \\frac{tử}{mẫu}'); out += '\\'; i++; continue; }
          out += '<span class="frac"><span>' + a + '</span><span>' + trongDong(s.slice(a2 + 2, b2), bao) + '</span></span>';
          i = b2 + 1; continue;
        }
        if (/^\\[$*`_^|\\/]/.test(con)) { out += thoat(s[i + 1]); i += 2; continue; }
        out += '\\'; i++; continue;
      }

      if (c === '$') {
        if (s[i + 1] === '$') {
          const k = s.indexOf('$$', i + 2);
          if (k > 0) { out += '<span class="tex tex-khoi" data-tex="' + thoatThuocTinh(s.slice(i + 2, k).trim()) + '">' + thoat(s.slice(i + 2, k)) + '</span>'; i = k + 2; continue; }
          loi('công thức mở bằng $$ mà chưa có $$ đóng');
        } else {
          const k = dongDoLa(s, i);
          if (k > 0) { out += '<span class="tex" data-tex="' + thoatThuocTinh(s.slice(i + 1, k)) + '">' + thoat(s.slice(i + 1, k)) + '</span>'; i = k + 1; continue; }
          if (/^\$\s*\\[a-z]/i.test(con)) loi('công thức mở bằng $ mà chưa có $ đóng');
        }
        out += '$'; i++; continue;
      }

      // ``mã lệnh``: giữ nguyên từng kí tự, kể cả thẻ HTML
      if (con.startsWith('``')) {
        const k = s.indexOf('``', i + 2);
        if (k > i + 2) { out += '<code class="ma">' + thoat(s.slice(i + 2, k)) + '</code>'; i = k + 2; continue; }
      }
      if (c === '`') {
        const k = s.indexOf('`', i + 1);
        if (k > 0) { out += '<span class="math">' + trongDong(s.slice(i + 1, k), bao) + '</span>'; i = k + 1; continue; }
      }
      if (con.startsWith('**')) {
        const k = s.indexOf('**', i + 2);
        if (k > i + 2) { out += '<strong>' + trongDong(s.slice(i + 2, k), bao) + '</strong>'; i = k + 2; continue; }
        if (k < 0) loi('chữ đậm mở bằng ** mà chưa có ** đóng');
        out += '**'; i += 2; continue;
      }
      if (con.startsWith('//') && !/https?:$/i.test(s.slice(0, i))) {
        const k = s.indexOf('//', i + 2);
        if (k > i + 2) { out += '<em>' + trongDong(s.slice(i + 2, k), bao) + '</em>'; i = k + 2; continue; }
      }
      if ((c === '_' || c === '^') && s[i + 1] === '{') {
        const k = dongNgoac(s, i + 1), the = c === '_' ? 'sub' : 'sup';
        if (k > 0) { out += '<' + the + '>' + trongDong(s.slice(i + 2, k), bao) + '</' + the + '>'; i = k + 1; continue; }
        loi(c + '{ thiếu dấu } để đóng');
      }
      if (c === '^' && (m = con.match(/^\^([+\-\u2212]?\d+|[+\-\u2212])/))) { out += '<sup>' + m[1] + '</sup>'; i += m[0].length; continue; }
      if (c === '_' && /[\p{L})\]]/u.test(s[i - 1] || '') && (m = con.match(/^_(\d+)(?!_)/))) { out += '<sub>' + m[1] + '</sub>'; i += m[0].length; continue; }
      if (c === '<' && (m = con.match(/^<(\/?)(sub|sup|b|strong|i|em|u|br|kbd)\s*\/?>/i))) { out += '<' + m[1] + m[2].toLowerCase() + '>'; i += m[0].length; continue; }

      out += thoat(c); i++;
    }
    return out;
  }

  // -----------------------------------------------------------------------
  // KHỐI CHỮ NHIỀU DÒNG: bảng bằng dấu |, dòng "Hình: ten-file.svg", đoạn văn
  // -----------------------------------------------------------------------
  const RE_RAO = /^\s*```/; // dòng mở và đóng một khối mã lệnh
  const RE_HINH = /^\s*(?:Hình vẽ|Hình ảnh|Hình|Ảnh)\s*:\s*(.+)$/iu;
  const RE_DUOI = /\.(svg|png|jpe?g|webp|gif)$/i;

  // "a.svg, b.svg | mô tả" -> { ten: ['a.svg','b.svg'], moTa: 'mô tả' }; null nếu không phải dòng hình
  function docDongHinh(line) {
    const m = line.match(RE_HINH);
    if (!m || !/\.(svg|png|jpe?g|webp|gif)\b/i.test(m[1])) return null;
    const [tenGop, ...moTa] = m[1].split('|');
    return { ten: tenGop.split(/[,;]/).map((x) => x.trim()).filter(Boolean), moTa: moTa.join('|').trim() };
  }

  // Tách một hàng bảng thành các ô. Dấu | nằm trong $công thức$ được giữ nguyên; ngoài ra gõ \\|
  function tachO(line) {
    const o = [''];
    const l = line.trim().replace(/^\|/, '');
    for (let i = 0; i < l.length; i++) {
      const k = l[i] === '$' ? dongDoLa(l, i) : l.startsWith('``', i) && l.indexOf('``', i + 2) > 0 ? l.indexOf('``', i + 2) + 1 : -1;
      if (k > 0) { o[o.length - 1] += l.slice(i, k + 1); i = k; }
      else if (l[i] === '\\' && l[i + 1] === '|') { o[o.length - 1] += '\\|'; i++; }
      else if (l[i] === '|') o.push('');
      else o[o.length - 1] += l[i];
    }
    if (o.length > 1 && !o[o.length - 1].trim()) o.pop();
    return o.map((x) => x.trim());
  }

  function veBang(dong, lop, bao) {
    const laVach = (l) => /^\s*\|?[\s:|-]*-{2,}[\s:|-]*\|?\s*$/.test(l);
    const coDau = dong.length > 1 && laVach(dong[1]);
    const hang = dong.filter((l) => !laVach(l)).map(tachO);
    const o = (the, x) => '<' + the + '>' + trongDong(x, bao) + '</' + the + '>';
    const tr = (cells, the) => '<tr>' + cells.map((x) => o(the, x)).join('') + '</tr>';
    if (bao) {
      const n = hang[0].length;
      hang.forEach((h, i) => { if (h.length !== n) bao('bảng: hàng ' + (i + 1) + ' có ' + h.length + ' ô, hàng đầu có ' + n + ' ô'); });
    }
    if (coDau) return '<table class="' + lop + '"><thead>' + tr(hang[0], 'th') + '</thead><tbody>' + hang.slice(1).map((h) => tr(h, 'td')).join('') + '</tbody></table>';
    return '<table class="' + lop + '"><tbody>' + hang.map((h) => '<tr>' + o('th', h[0]) + h.slice(1).map((x) => o('td', x)).join('') + '</tr>').join('') + '</tbody></table>';
  }

  // tuyChon.hinh(ten, moTa) trả về HTML của một hình; tuyChon.bao(thongBao) nhận lỗi định dạng
  function khoi(text, tuyChon) {
    const t = tuyChon || {};
    const dong = String(text || '').split('\n');
    const out = [];
    let doan = [];
    const xaDoan = () => { if (doan.length) { out.push({ chu: doan.map((l) => trongDong(l, t.bao)).join('<br>') }); doan = []; } };
    for (let i = 0; i < dong.length; i++) {
      const l = dong[i];
      const h = docDongHinh(l);
      if (RE_RAO.test(l)) {
        xaDoan();
        const ma = [];
        while (++i < dong.length && !RE_RAO.test(dong[i])) ma.push(dong[i]);
        if (i >= dong.length && t.bao) t.bao('khối mã mở bằng ``` mà chưa có ``` đóng');
        out.push({ khoi: '<pre class="ma-nguon"><code>' + thoat(ma.join('\n')) + '</code></pre>' });
      } else if (h) {
        xaDoan();
        out.push({ khoi: '<div class="svg-box">' + h.ten.map((ten) => (t.hinh ? t.hinh(ten, h.moTa) : '')).join('') + '</div>' });
      } else if (/^\s*\|/.test(l)) {
        xaDoan();
        const b = [];
        while (i < dong.length && /^\s*\|/.test(dong[i])) b.push(dong[i++]);
        i--;
        out.push({ khoi: '<div class="bang-cuon">' + veBang(b, t.lopBang || 'data-table', t.bao) + '</div>' });
      } else if (!l.trim()) xaDoan();
      else doan.push(l.trim());
    }
    xaDoan();
    if (out.length === 1 && out[0].chu !== undefined) return out[0].chu;
    return out.map((x) => (x.khoi ? x.khoi : '<p class="doan">' + x.chu + '</p>')).join('');
  }

  // Mọi hình được nhắc tới trong một đoạn chữ
  function timHinh(text) {
    return String(text || '').split('\n').map(docDongHinh).filter(Boolean).flatMap((h) => h.ten);
  }

  // -----------------------------------------------------------------------
  // ĐỌC MỘT ĐỀ
  // -----------------------------------------------------------------------
  const RE_PHAN = /^\s*(?:PHẦN|Phần)\s+([IVX]+|\d+)(?![\p{L}\d])\s*[.:\-–]?\s*(.*)$/u;
  const RE_CAU = /^\s*(?:Câu|CÂU|Bài|BÀI|Question|QUESTION)\s*(\d+)(?!\d)\s*(.*)$/u;
  const RE_GIAI = /^\s*(?:⚡\s*)?(?:Lời giải chi tiết|Lời giải|Hướng dẫn giải|Hướng dẫn chấm|Giải thích|Giải|HDG|HD)\s*(?::\s*(.*)|)$/iu;
  const RE_MEO = /^\s*(?:⚡\s*)?(?:Mẹo giải vượt trội|Mẹo giải nhanh|Mẹo)\s*:\s*(.*)$/iu;
  const RE_DAPAN = /^\s*(?:Đáp án|Đáp số|ĐA|ĐS|Answer|Key)\s*:\s*(.*)$/iu;
  const RE_CHON = /^\s*(?:Chọn|Chọn đáp án)\s*:?\s*([A-F])\s*\.?\s*$/iu;
  const RE_SAISO = /^\s*(?:Sai số|Dung sai)\s*:\s*(.*)$/iu;
  const RE_DONVI = /^\s*Đơn vị\s*:\s*(.*)$/iu;
  const RE_TIEUDE = /^\s*Tiêu đề\s*:\s*(.*)$/iu;
  const RE_NGULIEU = /^\s*(?:Ngữ liệu|Đoạn văn|Bài đọc|Passage)\s*:\s*(.*)$/iu;
  const RE_VI = /^\s*(?:Vì\s*:|Giải thích\s*:|→|⇒|=>)\s*(.*)$/iu;
  const RE_HET = /^[\s\-–—=_*.]*HẾT[\s\-–—=_*.]*$/u;
  const RE_BANGDA = /^\s*(?:BẢNG ĐÁP ÁN|ĐÁP ÁN)\s*:?\s*$/iu;
  const RE_DIEM = /\(\s*([\d,.]+)\s*(?:điểm|đ)\s*\)/iu;

  const KHOA_DE = {
    'tên đề': 'ten', 'tiêu đề': 'ten', 'mã đề': 'ma', 'trọng tâm': 'trongTam', 'thời gian': 'phut', 'ghi chú': 'ghiChu'
  };

  function loaiPhan(so, ten) {
    const t = ten.toLowerCase();
    if (/tự luận|viết/.test(t)) return 'tl';
    if (/đúng\s*[/\-–,]?\s*(?:hoặc\s*)?sai/.test(t)) return 'ds';
    if (/trả lời ngắn|điền/.test(t)) return 'tln';
    if (/lựa chọn|trắc nghiệm|multiple/.test(t)) return 'tn';
    return { I: 'tn', 1: 'tn', II: 'ds', 2: 'ds', III: 'tln', 3: 'tln' }[so] || 'tl';
  }

  // "ĐSĐS", "Đ S Đ S", "a) Đ, b) S", "Đúng, Sai" -> [true,false,...]
  function docDaySai(s) {
    const x = String(s).replace(/Đúng/giu, 'Đ').replace(/Sai/giu, 'S').replace(/(^|[^\p{L}])[a-f]\s*[.):\-–]?\s*(?=[ĐS])/gu, '$1');
    if (!/^[ĐSđs\s,;./\-–|]+$/u.test(x)) return null;
    return [...x.toUpperCase()].filter((c) => c === 'Đ' || c === 'S').map((c) => c === 'Đ');
  }

  // Tách nhiều lựa chọn nằm chung một dòng: "A. 10 J.   B. 70 J.   C. −10 J."
  function tachLuaChon(line, tuChu) {
    const moc = [];
    let tu = 0;
    for (let k = tuChu; k < CHU.length; k++) {
      const re = new RegExp((k === tuChu ? '^\\s*' : '(\\s+)') + '(\\*?)\\s*' + CHU[k] + '\\s*(\\*?)\\s*[.)]\\s*', 'u');
      const m = line.slice(tu).match(re);
      if (!m) break;
      const dau = k === tuChu ? 0 : 1;
      moc.push({ vt: tu + m.index, dai: m[0].length, cach: dau ? m[1] : '', dung: !!(m[1 + dau] || m[2 + dau]) });
      tu += m.index + m[0].length;
    }
    // Chỉ tách khi đủ tới D, hoặc các lựa chọn cách nhau bằng tab / từ 2 dấu cách
    const cuoi = tuChu + moc.length - 1;
    let n = moc.length;
    if (cuoi < 3) { n = 1; while (n < moc.length && /\t|\s{2,}/.test(moc[n].cach)) n++; }
    return moc.slice(0, n).map((x, i) => ({
      chu: line.slice(x.vt + x.dai, i + 1 < n ? moc[i + 1].vt : undefined).trim(), dung: x.dung
    }));
  }

  function docDe(raw) {
    const loi = [], canhBao = [];
    const themLoi = (dong, chu) => loi.push({ dong, chu });
    const themCanhBao = (dong, chu) => canhBao.push({ dong, chu });
    const de = { ten: '', ma: '', trongTam: '', phut: 0, ghiChu: '', phan: [] };
    const dongs = chuanHoa(raw).split('\n');

    let phan = null, cau = null, o = null, nguLieu = null, cheDo = 'dau', trongMa = false;
    const them = (chu) => { if (o) o.obj[o.khoa] = o.obj[o.khoa] ? o.obj[o.khoa] + '\n' + chu : chu; };
    const moO = (obj, khoa, chu) => { o = { obj, khoa }; if (chu) them(chu); };
    const tenCau = () => 'Câu ' + cau.so + ' phần ' + phan.so;

    const moPhan = (so, ten, dong, dongChu) => {
      const d = ten.match(RE_DIEM);
      phan = { so, ten: dongChu, loai: loaiPhan(so, ten), diem: d ? docSo(d[1]) : null, gioiThieu: '', cau: [], dong };
      de.phan.push(phan);
      cau = null;
      moO(phan, 'gioiThieu', '');
    };

    const moCau = (so, con, dong) => {
      cau = { so, dong, the: [], tieuDe: '', diem: null, nguLieu: '', de: '', luaChon: [], dung: null, y: [], dapAn: null, dapAnChu: '', saiSo: null, donVi: '', loiGiai: '', meo: '' };
      // Đầu câu: [Chương | Mức độ], (0,5 điểm), dấu chấm, theo thứ tự nào cũng được
      for (let m; ;) {
        if ((m = con.match(/^\s*\[([^\]]*)\]\s*/))) { cau.the = m[1].split('|').map((x) => x.trim()).filter(Boolean); con = con.slice(m[0].length); }
        else if ((m = con.match(/^\s*\(\s*([\d,.]+)\s*(?:điểm|đ)\s*\)\s*/iu))) { cau.diem = docSo(m[1]); con = con.slice(m[0].length); }
        else if ((m = con.match(/^\s*[.:)]\s*/))) con = con.slice(m[0].length);
        else break;
      }
      if (nguLieu) { cau.nguLieu = nguLieu.chu; nguLieu = null; }
      phan.cau.push(cau);
      moO(cau, 'de', con.trim());
    };

    const ganDung = (k, dong, nguon) => {
      if (cau.dung !== null && cau.dung !== k) themLoi(dong, tenCau() + ': có hai đáp án khác nhau (' + CHU[cau.dung] + ' và ' + CHU[k] + '). Giữ lại một đáp án thôi.');
      else cau.dung = k;
      if (nguon) cau.nguonDung = nguon;
    };

    const ganDapAn = (chu, dong) => {
      const s = chu.trim().replace(/\*\*/g, '');
      if (phan.loai === 'tn') {
        const m = s.match(/^([A-F])(?![\p{L}\d])/u);
        if (m) ganDung(CHU.indexOf(m[1]), dong);
        else themLoi(dong, tenCau() + ': đáp án "' + s + '" không phải một chữ cái A, B, C, D.');
      } else if (phan.loai === 'ds') {
        const d = docDaySai(s);
        if (d) cau.dayDung = { d, dong };
        else themLoi(dong, tenCau() + ': đáp án "' + s + '" chưa đúng kiểu. Viết ví dụ: Đáp án: Đ S Đ S');
      } else if (phan.loai === 'tln') { cau.dapAnChu = s; cau.dongDapAn = dong; }
      else { moO(cau, 'loiGiai', s); }
    };

    dongs.forEach((goc, i) => {
      const dong = i + 1;
      const l = goc.replace(/\s+$/, '');
      let m;
      // Trong khối mã lệnh mọi dòng được giữ nguyên, kể cả dòng bắt đầu bằng # hay A.
      if (RE_RAO.test(l)) { trongMa = !trongMa; if (o) them(l.trim()); return; }
      if (trongMa) { if (o) them(l); return; }
      if (/^\s*#(\s|$)/.test(l)) return;

      if (RE_HET.test(l)) { cheDo = 'het'; o = null; return; }
      if (RE_BANGDA.test(l) && !(o && o.khoa === 'loiGiai')) { cheDo = 'bang'; o = null; phan = null; return; }
      if (cheDo === 'bang' || cheDo === 'het') {
        if (cheDo === 'bang' && l.trim()) docBangDapAn(l, dong);
        else if (cheDo === 'het' && RE_CAU.test(l)) { themLoi(dong, 'Có câu hỏi nằm sau dòng HẾT. Bỏ dòng HẾT đi hoặc chuyển câu này lên trên.'); cheDo = 'xong'; }
        return;
      }
      if (cheDo === 'xong') return;

      if ((m = l.match(RE_PHAN))) { cheDo = 'than'; nguLieu = null; moPhan(m[1], m[2], dong, l.trim()); return; }

      if ((m = l.match(RE_CAU))) {
        const so = +m[1], coDau = /^[.:)\[(]/.test(m[2]) || !m[2];
        const ke = cau ? cau.so + 1 : so;
        if (coDau || so === ke) {
          if (!phan) {
            themCanhBao(dong, 'Chưa thấy dòng "PHẦN I. ..." nên cả đề được coi là trắc nghiệm A, B, C, D, tổng 10 điểm.');
            moPhan('I', 'Câu trắc nghiệm nhiều lựa chọn (10 điểm)', dong, 'PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn (10 điểm)');
          }
          cheDo = 'than';
          moCau(so, m[2], dong);
          return;
        }
      }

      if (cheDo === 'dau') {
        if (!l.trim()) return;
        m = l.match(/^\s*([^:]{2,20}?)\s*:\s*(.*)$/u);
        const khoa = m && KHOA_DE[m[1].toLowerCase()];
        if (khoa === 'phut') de.phut = parseInt(m[2], 10) || 0;
        else if (khoa) de[khoa] = m[2].trim();
        else themCanhBao(dong, 'Không hiểu dòng "' + l.trim().slice(0, 50) + '" ở đầu đề nên bỏ qua. Đầu đề chỉ có: Tên đề, Mã đề, Trọng tâm, Thời gian, Ghi chú.');
        return;
      }

      if ((m = l.match(RE_NGULIEU))) { nguLieu = { chu: '' }; moO(nguLieu, 'chu', m[1].trim()); return; }
      if (!cau) { if (l.trim() || (o && o.obj[o.khoa])) them(l); return; }
      if (nguLieu) { them(l); return; }

      if ((m = l.match(RE_TIEUDE))) { cau.tieuDe = m[1].trim(); moO(cau, 'de', ''); return; }
      if ((m = l.match(RE_MEO))) { moO(cau, 'meo', m[1].trim()); return; }
      if ((m = l.match(RE_DAPAN)) && m[1].trim()) { ganDapAn(m[1], dong); if (phan.loai !== 'tl') o = null; return; }
      if (phan.loai === 'tn' && (m = l.match(RE_CHON))) { ganDung(CHU.indexOf(m[1].toUpperCase()), dong); return; }
      if (phan.loai === 'tln' && (m = l.match(RE_SAISO))) {
        cau.saiSo = docSo(m[1]);
        if (Number.isNaN(cau.saiSo) || cau.saiSo < 0) { themLoi(dong, tenCau() + ': sai số "' + m[1] + '" không phải một số.'); cau.saiSo = null; }
        o = null; return;
      }
      if (phan.loai === 'tln' && (m = l.match(RE_DONVI))) { cau.donVi = m[1].trim(); o = null; return; }

      if (phan.loai === 'ds') {
        const k = cau.y.length;
        if ((m = l.match(/^\s*([a-f])\s*[.)]\s*(.*)$/u)) && !(o && o.khoa === 'loiGiai')) {
          if (m[1] === 'abcdef'[k]) {
            const y = { de: '', dung: null, vi: '', dong };
            let chu = m[2], d;
            if ((d = chu.match(/^[[(](Đ|S|Đúng|Sai)[\])]\s*/iu))) chu = chu.slice(d[0].length);
            else if ((d = chu.match(/\s*[[(](Đ|S|Đúng|Sai)[\])]\s*$/iu))) chu = chu.slice(0, d.index);
            if (d) y.dung = /^đ/iu.test(d[1]);
            cau.y.push(y);
            moO(y, 'de', chu.trim());
            return;
          }
          themLoi(dong, tenCau() + ': gặp ý ' + m[1] + ') nhưng đang chờ ý ' + 'abcdef'[k] + ').');
          return;
        }
        if (k && o && (o.khoa === 'de' || o.khoa === 'vi') && o.obj === cau.y[k - 1] && (m = l.match(RE_VI))) { moO(cau.y[k - 1], 'vi', m[1].trim()); return; }
      }

      if (phan.loai === 'tn' && o && (o.khoa === 'de' || o.khoa === 'chu')) {
        const k = cau.luaChon.length;
        if ((m = l.match(/^\s*\*?\s*([A-F])\s*\*?\s*[.)]/u))) {
          if (m[1] === CHU[k]) {
            tachLuaChon(l, k).forEach((x) => {
              const lc = { chu: x.chu };
              cau.luaChon.push(lc);
              if (x.dung) ganDung(cau.luaChon.length - 1, dong);
              o = { obj: lc, khoa: 'chu' };
            });
            return;
          }
          if (k && CHU.indexOf(m[1]) > k) { themLoi(dong, tenCau() + ': gặp lựa chọn ' + m[1] + ' nhưng chưa có lựa chọn ' + CHU[k] + '.'); return; }
        }
      }
      if ((m = l.match(RE_GIAI))) { moO(cau, 'loiGiai', (m[1] || '').trim()); return; }

      if (!o) { if (l.trim()) themCanhBao(dong, tenCau() + ': dòng "' + l.trim().slice(0, 50) + '" không thuộc mục nào nên bị bỏ qua. Nếu là lời giải, thêm chữ "Lời giải:" ở đầu.'); return; }
      them(l.trim() ? l : '');
    });

    // Bảng đáp án gộp ở cuối đề
    function docBangDapAn(l, dong) {
      let m = l.match(RE_PHAN), con = l;
      if (m) {
        phan = de.phan.find((p) => p.so === m[1]) || null;
        if (!phan) { themLoi(dong, 'Bảng đáp án nhắc tới phần ' + m[1] + ' nhưng đề không có phần này.'); return; }
        con = m[2];
      }
      if (!phan) phan = de.phan[0];
      if (!phan) return;
      const gan = (so, chu) => {
        cau = phan.cau.find((c) => c.so === so);
        if (!cau) { themLoi(dong, 'Bảng đáp án có Câu ' + so + ' nhưng phần ' + phan.so + ' không có câu này.'); return; }
        ganDapAn(chu, dong);
      };
      if (phan.loai === 'tn') for (const x of con.matchAll(/(\d+)\s*[.:)\-–]?\s*([A-F])(?![\p{L}])/gu)) gan(+x[1], x[2]);
      else if (phan.loai === 'ds') for (const x of con.matchAll(/(\d+)\s*[.:)\-–]?\s*((?:(?:[a-f]\s*[.):\-–]?\s*)?[ĐS](?:[\s,;/]*)){2,6})/gu)) gan(+x[1], x[2]);
      else if (phan.loai === 'tln') for (const x of con.split(';')) { const y = x.match(/^\s*(?:Câu\s*)?(\d+)\s*[:=]\s*(.+?)\s*$/u); if (y) gan(+y[1], y[2]); }
    }

    // ---- Hoàn thiện và soát lỗi ----
    const catRong = (obj, khoa) => { obj[khoa] = String(obj[khoa] || '').replace(/^\s*\n/, '').replace(/\s+$/, ''); };
    if (!de.phan.some((p) => p.cau.length)) themLoi(1, 'Chưa tìm thấy câu hỏi nào. Mỗi câu phải bắt đầu bằng "Câu 1.", "Câu 2."...');

    de.phan.forEach((p) => {
      catRong(p, 'gioiThieu');
      if (!p.cau.length && de.phan.some((x) => x.cau.length)) themLoi(p.dong, 'Phần ' + p.so + ' chưa có câu nào.');
      const daCo = new Set();
      let truoc = 0;
      p.cau.forEach((c) => {
        const ten = 'Câu ' + c.so + ' phần ' + p.so;
        ['de', 'loiGiai', 'meo', 'nguLieu'].forEach((k) => catRong(c, k));
        if (daCo.has(c.so)) themLoi(c.dong, ten + ' bị lặp số thứ tự. Mỗi câu trong một phần cần một số riêng.');
        else if (truoc && c.so !== truoc + 1) themCanhBao(c.dong, 'Phần ' + p.so + ' nhảy từ Câu ' + truoc + ' sang Câu ' + c.so + ', có thể thiếu câu ở giữa.');
        daCo.add(c.so); truoc = c.so;
        if (!c.de) themLoi(c.dong, ten + ': chưa có nội dung câu hỏi.');

        if (p.loai === 'tn') {
          c.luaChon = c.luaChon.map((x) => String(x.chu || '').trim());
          const n = c.luaChon.length;
          if (n < 2) themLoi(c.dong, ten + ': mới có ' + n + ' lựa chọn. Cần các dòng bắt đầu bằng A. B. C. D.');
          else {
            if (n !== 4) themCanhBao(c.dong, ten + ': có ' + n + ' lựa chọn, thường là 4.');
            c.luaChon.forEach((x, k) => { if (!x) themLoi(c.dong, ten + ': lựa chọn ' + CHU[k] + ' đang trống.'); });
            const lap = c.luaChon.find((x, k) => x && c.luaChon.indexOf(x) !== k);
            if (lap) themCanhBao(c.dong, ten + ': hai lựa chọn giống hệt nhau ("' + lap.slice(0, 40) + '").');
            if (c.dung === null) themLoi(c.dong, ten + ': chưa có đáp án đúng. Thêm dấu * trước lựa chọn đúng, ví dụ *B. ...');
            else if (c.dung >= n) themLoi(c.dong, ten + ': đáp án là ' + CHU[c.dung] + ' nhưng câu chỉ có ' + n + ' lựa chọn.');
          }
        }
        if (p.loai === 'ds') {
          if (c.dayDung) {
            if (c.dayDung.d.length !== c.y.length) themLoi(c.dayDung.dong, ten + ': có ' + c.y.length + ' ý nhưng đáp án ghi ' + c.dayDung.d.length + ' chữ Đ/S.');
            else c.y.forEach((y, k) => {
              if (y.dung !== null && y.dung !== c.dayDung.d[k]) themLoi(y.dong, ten + ', ý ' + 'abcdef'[k] + '): dấu [Đ]/[S] khác với dòng đáp án.');
              y.dung = c.dayDung.d[k];
            });
          }
          if (c.y.length < 2) themLoi(c.dong, ten + ': phần Đúng/Sai cần các ý a) b) c) d), mới thấy ' + c.y.length + ' ý.');
          else if (c.y.length !== 4) themCanhBao(c.dong, ten + ': có ' + c.y.length + ' ý, thường là 4.');
          c.y.forEach((y, k) => {
            catRong(y, 'de'); catRong(y, 'vi');
            if (!y.de) themLoi(y.dong, ten + ', ý ' + 'abcdef'[k] + '): chưa có nội dung.');
            if (y.dung === null) themLoi(y.dong, ten + ', ý ' + 'abcdef'[k] + '): chưa ghi đúng hay sai. Thêm [Đ] hoặc [S] ngay sau ' + 'abcdef'[k] + ').');
          });
        }
        if (p.loai === 'tln') {
          if (!c.dapAnChu) themLoi(c.dong, ten + ': chưa có đáp số. Thêm một dòng "Đáp án: ..."');
          else {
            const so = docSo(c.dapAnChu);
            c.dapAn = Number.isNaN(so) ? null : so;
            if (c.dapAn === null && c.saiSo !== null) themCanhBao(c.dongDapAn, ten + ': đáp án là chữ nên dòng Sai số không dùng tới.');
            if (c.dapAn === null && /^[+\-−]?\d/.test(c.dapAnChu) && !c.dapAnChu.split('|').every((x) => /^\s*[+\-−]?\d+(?:[,.]\d+|\/\d+)?\s*$/.test(x))) themCanhBao(c.dongDapAn, ten + ': đáp án "' + c.dapAnChu + '" không phải số thuần nên học sinh phải gõ y hệt. Nếu có đơn vị, chuyển đơn vị sang dòng "Đơn vị: ..."');
          }
        }
        ['nguonDung', 'dayDung', 'dongDapAn'].forEach((k) => delete c[k]);

        // Soát định dạng trong chữ
        const soat = (chu, noi) => khoi(chu, { bao: (m) => themLoi(c.dong, ten + (noi ? ', ' + noi : '') + ': ' + m + '.') });
        soat(c.nguLieu, 'ngữ liệu'); soat(c.de); soat(c.loiGiai, 'lời giải'); soat(c.meo, 'mẹo');
        c.luaChon.forEach((x, k) => soat(x, 'lựa chọn ' + CHU[k]));
        c.y.forEach((y, k) => { soat(y.de, 'ý ' + 'abcdef'[k]); soat(y.vi, 'ý ' + 'abcdef'[k]); });
      });
    });

    chiaDiem(de, themLoi, themCanhBao);
    return { de, loi, canhBao };
  }

  // Điểm mỗi câu = điểm ghi ở tên phần chia đều cho số câu, trừ câu tự ghi điểm riêng
  function chiaDiem(de, themLoi, themCanhBao) {
    const MAC = { tn: 0.25, ds: 1, tln: 0.25, tl: 1 };
    let tong = 0;
    de.phan.forEach((p) => {
      const rieng = p.cau.filter((c) => c.diem !== null);
      const chung = p.cau.filter((c) => c.diem === null);
      const daCo = rieng.reduce((s, c) => s + c.diem, 0);
      if (p.diem === null || Number.isNaN(p.diem)) {
        chung.forEach((c) => { c.diem = MAC[p.loai]; });
        p.diem = daCo + chung.length * MAC[p.loai];
        if (chung.length) themCanhBao(p.dong, 'Phần ' + p.so + ' chưa ghi điểm nên mỗi câu tính ' + String(MAC[p.loai]).replace('.', ',') + ' điểm. Có thể ghi ở tên phần, ví dụ (4,5 điểm).');
      } else if (chung.length) {
        const con = (p.diem - daCo) / chung.length;
        if (con <= 0) themLoi(p.dong, 'Phần ' + p.so + ': điểm riêng của các câu đã vượt quá ' + p.diem + ' điểm của cả phần.');
        chung.forEach((c) => { c.diem = con; });
      } else if (p.cau.length && Math.abs(daCo - p.diem) > 0.001) {
        themLoi(p.dong, 'Phần ' + p.so + ' ghi ' + p.diem + ' điểm nhưng cộng điểm các câu ra ' + daCo + '.');
      }
      tong += p.diem || 0;
    });
    de.tongDiem = +tong.toFixed(3);
    if (de.phan.some((p) => p.cau.length) && Math.abs(tong - 10) > 0.001) themCanhBao(1, 'Tổng điểm cả đề là ' + String(+tong.toFixed(2)).replace('.', ',') + ', không phải 10.');
  }

  // Mọi hình một đề cần
  function hinhTrongDe(de) {
    const ds = [];
    de.phan.forEach((p) => p.cau.forEach((c) => {
      [c.nguLieu, c.de, c.loiGiai, c.meo, ...c.luaChon, ...c.y.flatMap((y) => [y.de, y.vi])].forEach((t) => ds.push(...timHinh(t)));
    }));
    return [...new Set(ds)];
  }

  // -----------------------------------------------------------------------
  // THÔNG TIN MÔN (mon.txt) VÀ TRANG WEB (trang-web.txt)
  // -----------------------------------------------------------------------
  const KHOA_MON = {
    'tên môn': 'ten', 'tên ngắn': 'tenNgan', 'kí hiệu': 'kiHieu', 'ký hiệu': 'kiHieu', 'dòng phụ': 'dongPhu', 'dòng phụ đề': 'dongPhuDe',
    'giới thiệu': 'gioiThieu', 'đơn vị ra đề': 'donVi', 'tên đề': 'tenDe', 'thời gian': 'phut',
    'dòng cuối đề': 'dongCuoi', 'lưu ý đề': 'luuY', 'tên cẩm nang': 'tenCamNang',
    'file kiến thức': 'fileCn',
    'phần nền': 'tenNen', 'giới thiệu phần nền': 'gioiThieuNen', 'file phần nền': 'fileNen'
  };
  function docKhoa(raw, bang, dich) {
    const loi = [], canhBao = [], con = [];
    chuanHoa(raw).split('\n').forEach((l, i) => {
      if (!l.trim() || /^\s*#/.test(l)) return;
      const m = l.match(/^\s*([^:]{2,30}?)\s*:\s*(.*)$/u);
      const k = m && bang[m[1].toLowerCase()];
      if (k) dich[k] = m[2].trim();
      else con.push({ chu: l.trim(), dong: i + 1 });
    });
    return { loi, canhBao, con };
  }
  function docMon(raw) {
    const mon = { ten: '', tenNgan: '', kiHieu: '', dongPhu: '', dongPhuDe: '', gioiThieu: '', donVi: '', tenDe: 'Đề ôn tập', phut: 45, dongCuoi: 'HẾT', luuY: '', tenCamNang: 'Cẩm nang', fileCn: 'cam-nang.txt', tenNen: 'Học từ gốc', gioiThieuNen: '', fileNen: '' };
    const r = docKhoa(raw, KHOA_MON, mon);
    r.con.forEach((x) => r.canhBao.push({ dong: x.dong, chu: 'Không hiểu dòng "' + x.chu.slice(0, 50) + '" nên bỏ qua.' }));
    if (!mon.ten) r.loi.push({ dong: 1, chu: 'Thiếu dòng "Tên môn: ..."' });
    const p = parseInt(mon.phut, 10);
    if (!(p > 0)) r.loi.push({ dong: 1, chu: 'Dòng "Thời gian" phải là số phút, ví dụ "Thời gian: 50".' });
    mon.phut = p > 0 ? p : 45;
    ['fileNen', 'fileCn'].forEach((k) => { mon[k] = mon[k].split(/[,;]/).map((x) => x.trim()).filter((x) => /^[\w-]+\.(?:txt|md)$/.test(x)); });
    if (!mon.fileCn.length) mon.fileCn = ['cam-nang.txt'];
    if (!mon.tenNgan) mon.tenNgan = mon.ten;
    if (!mon.kiHieu) mon.kiHieu = (mon.ten.trim()[0] || '?').toUpperCase();
    return { mon, loi: r.loi, canhBao: r.canhBao };
  }
  function docTrangWeb(raw) {
    const web = { ten: 'Trang ôn tập', nhan: '', tieuDe: '', gioiThieu: '', kho: '', mon: [] };
    const r = docKhoa(raw, { 'tên web': 'ten', 'nhãn': 'nhan', 'tiêu đề': 'tieuDe', 'giới thiệu': 'gioiThieu', 'kho github': 'kho', 'các môn': 'cacMon' }, web);
    delete web.cacMon;
    web.kho = web.kho.replace(/^https?:\/\/github\.com\//i, '').replace(/\/$/, '');
    if (web.kho && !/^[\w.-]+\/[\w.-]+$/.test(web.kho)) { r.loi.push({ dong: 1, chu: 'Dòng "Kho GitHub" phải có dạng tên-tài-khoản/tên-kho.' }); web.kho = ''; }
    r.con.forEach((x) => {
      const ten = x.chu.replace(/^[-•*]\s*/, '').replace(/\/$/, '');
      if (/^[a-z0-9]+(-[a-z0-9]+)*$/.test(ten)) { if (!web.mon.includes(ten)) web.mon.push(ten); }
      else r.loi.push({ dong: x.dong, chu: 'Tên thư mục môn "' + ten + '" chỉ được có chữ thường không dấu, số và dấu gạch ngang, ví dụ hoa-hoc-12.' });
    });
    if (!web.mon.length) r.loi.push({ dong: 1, chu: 'Chưa có môn nào. Ghi mỗi thư mục môn trên một dòng dưới chữ "Các môn:".' });
    return { web, loi: r.loi, canhBao: r.canhBao };
  }

  // -----------------------------------------------------------------------
  // CẨM NANG (cam-nang.txt): các mục bắt đầu bằng [TÊN MỤC]
  // -----------------------------------------------------------------------
  const MUC = {
    'CẢNH BÁO': 'canhBao', 'MỞ ĐẦU': 'moDau', 'MA TRẬN': 'maTran', 'THẺ': 'the', 'BÀI HỌC': 'baiHoc',
    'CHƯƠNG': 'chuong', 'VÍ DỤ': 'viDu', 'CÂU HỎI NHANH': 'nhanh',
    'DANH SÁCH MẸO': 'dsMeo', 'MẸO': 'meo', 'DANH SÁCH BẪY': 'dsBay', 'DANH SÁCH BẢNG': 'dsBang', 'BẢNG': 'bang'
  };
  const KHOA_MUC = { 'nhãn': 'nhan', 'tiêu đề': 'tieuDe', 'công thức': 'congThuc', 'nội dung': 'noiDung', 'lời giải': 'loiGiai' };

  // Dùng lại bộ đọc trắc nghiệm. Trừ dòng tiêu đề phần được thêm ở đây.
  function docNhanh(raw, dong = 1) {
    const d = docDe('PHẦN I. Trắc nghiệm (10 điểm)\n' + raw);
    const loi = d.loi.map(x => ({ dong: dong + x.dong - 1, chu: x.chu }));
    const cau = d.de.phan[0].cau;
    const bao = (n,chu) => loi.push({ dong:n, chu:'[CÂU HỎI NHANH] ' + chu });
    if (d.de.phan.length !== 1 || cau.length < 3 || cau.length > 5) bao(dong,'Mỗi bài cần 3 đến 5 câu trắc nghiệm.');
    cau.forEach((c,i) => {
      c.dong += dong - 1;
      if (c.so !== i + 1) bao(c.dong,'Đánh số liên tục từ Câu 1.');
      if (c.luaChon.length !== 4 || new Set(c.luaChon).size !== 4) bao(c.dong,'Cần bốn lựa chọn khác nhau A, B, C, D.');
      if (!c.loiGiai) bao(c.dong,'Thêm Lời giải ngắn để người học biết vì sao.');
    });
    return { cau, loi };
  }

  function docCamNang(raw) {
    const loi = [], canhBao = [], muc = [];
    let m = null, o = null, trongMa = false;
    chuanHoa(raw).split('\n').forEach((l, i) => {
      const dong = i + 1;
      if (m && RE_RAO.test(l)) { trongMa = !trongMa; m[o] += (m[o] ? '\n' : '') + l.trim(); return; }
      if (trongMa) { m[o] += '\n' + l.trimEnd(); return; }
      if (/^\s*#(\s|$)/.test(l)) return;
      let x = l.match(/^\s*\[([^\]]+)\]\s*$/u);
      if (x) {
        const loai = MUC[x[1].trim().toUpperCase()];
        if (!loai) { loi.push({ dong, chu: 'Không có mục [' + x[1] + ']. Các mục dùng được: ' + Object.keys(MUC).map((k) => '[' + k + ']').join(' ') + '.' }); m = null; return; }
        m = { loai, nhan: '', tieuDe: '', congThuc: '', noiDung: '', loiGiai: '', dong };
        muc.push(m); o = 'noiDung';
        return;
      }
      if (!m) { if (l.trim() && !loi.length) loi.push({ dong, chu: 'Dòng này nằm ngoài mọi mục. Thêm một dòng tên mục phía trên, ví dụ [THẺ].' }); return; }
      if (m.loai === 'nhanh') { m.noiDung += l + '\n'; return; }
      x = l.match(/^\s*([^:]{2,12}?)\s*:\s*(.*)$/u);
      const k = x && KHOA_MUC[x[1].toLowerCase()];
      if (k) { m[k] = x[2].trim(); o = k === 'nhan' || k === 'tieuDe' ? 'noiDung' : k; return; }
      if (l.trim() || m[o]) m[o] += (m[o] ? '\n' : '') + l.trimEnd();
    });
    let coBai = false, daHoi = false;
    muc.forEach((x) => {
      if (x.loai === 'chuong') coBai = false;
      if (MO_BAI[x.loai]) { coBai = true; daHoi = false; }
      if (x.loai === 'nhanh') {
        if (!coBai || daHoi) loi.push({ dong:x.dong, chu:'Chỉ đặt một mục [CÂU HỎI NHANH] sau mỗi bài.' });
        daHoi = true;
        const r = docNhanh(x.noiDung, x.dong);
        x.cau = r.cau;
        loi.push(...r.loi);
        return;
      }
      ['noiDung', 'congThuc', 'loiGiai'].forEach((k) => { x[k] = x[k].trim(); });
      const ten = '[' + Object.keys(MUC).find((k) => MUC[k] === x.loai) + ']';
      const soat = (chu, kieu) => (kieu === 'dong' ? String(chu).split('\n').forEach((d) => trongDong(d, baoLoi)) : khoi(chu, { bao: baoLoi }));
      const baoLoi = (t) => loi.push({ dong: x.dong, chu: ten + ' ' + (x.tieuDe || '').slice(0, 40) + ': ' + t + '.' });
      soat(x.tieuDe, 'dong'); soat(x.congThuc, 'dong'); soat(x.loiGiai, 'khoi'); soat(x.noiDung, x.loai === 'maTran' ? 'dong' : 'khoi');
      if (!x.tieuDe && x.loai !== 'canhBao') canhBao.push({ dong: x.dong, chu: ten + ' chưa có dòng "Tiêu đề:".' });
      if (x.loai === 'bang' && !/^\s*\|/m.test(x.noiDung)) loi.push({ dong: x.dong, chu: ten + ' ' + x.tieuDe + ': chưa có hàng nào. Mỗi hàng bắt đầu bằng dấu |.' });
      if (x.loai === 'maTran') x.noiDung.split('\n').forEach((d) => { if (d.trim() && !d.includes('|')) canhBao.push({ dong: x.dong, chu: ten + ': dòng "' + d.trim().slice(0, 40) + '" nên có dạng "- tên | giá trị".' }); });
    });
    if (!muc.length && !loi.length) loi.push({ dong: 1, chu: 'Cẩm nang chưa có mục nào.' });
    return { muc, loi, canhBao };
  }

  // Chia cẩm nang thành lộ trình học: mỗi [CHƯƠNG] là một chặng, mỗi [BÀI HỌC] là một bài, theo đúng thứ tự trong file.
  // [VÍ DỤ] và [CẢNH BÁO] đi kèm bài đứng trước. Trả về { dau, chang: [{ chuong, bai: [bài] }], bai: [mọi bài] };
  // mỗi bài: { khoa, nhan, tieuDe, muc, chang, vt } với vt là số thứ tự từ 0, khoa dùng để nhớ bài đã học.
  const MO_BAI = { baiHoc: 1, the: 1, dsMeo: 1, meo: 1, dsBay: 1, dsBang: 1, bang: 1 };
  const DI_KEM = { meo: ['meo', 'dsMeo'], bang: ['bang', 'dsBang'] };
  function chiaLoTrinh(muc) {
    const lt = { dau: [], chang: [], bai: [] };
    let chang = null, bai = null, cho = [];
    const moBai = (m) => {
      if (!chang) { chang = { chuong: null, bai: [] }; lt.chang.push(chang); }
      bai = { nhan: m.nhan, tieuDe: m.tieuDe, loai: m.loai, muc: cho, chang: lt.chang.length - 1, vt: lt.bai.length };
      cho = [];
      chang.bai.push(bai); lt.bai.push(bai);
    };
    const dongChang = () => { if (chang && chang.chuong && !chang.bai.length) moBai(chang.chuong); };
    muc.forEach((m) => {
      if (m.loai === 'moDau' || m.loai === 'maTran' || (m.loai === 'canhBao' && !chang)) { lt.dau.push(m); return; }
      if (m.loai === 'chuong') { dongChang(); chang = { chuong: m, bai: [] }; lt.chang.push(chang); bai = null; return; }
      if (m.loai === 'canhBao' && !bai) { cho.push(m); return; }
      const kem = bai && (!MO_BAI[m.loai] || (DI_KEM[m.loai] || []).includes(bai.loai));
      if (!kem) moBai(m);
      bai.muc.push(m);
    });
    dongChang();
    const dem = {};
    lt.bai.forEach((b) => { if (b.nhan) dem[b.nhan] = (dem[b.nhan] || 0) + 1; });
    const co = new Set();
    lt.bai.forEach((b) => {
      let k = b.nhan && dem[b.nhan] === 1 ? b.nhan : (b.nhan + '|' + b.tieuDe);
      while (co.has(k)) k += '+';
      co.add(k); b.khoa = k;
    });
    return lt;
  }
  const hinhCamNang = (muc) => muc.flatMap((m) => timHinh(m.noiDung).concat(timHinh(m.loiGiai)));

  // -----------------------------------------------------------------------
  // CHẤM
  // -----------------------------------------------------------------------
  const chuan = (s) => String(s).normalize('NFC').trim().toLowerCase().replace(/[’‘]/g, "'").replace(/\s+/g, ' ').replace(/\.$/, '');
  function dungTraLoiNgan(c, nhap) {
    if (c.dapAn !== null) {
      const so = docSo(nhap);
      return !Number.isNaN(so) && Math.abs(so - c.dapAn) <= (c.saiSo || 0) + 1e-9;
    }
    return !!String(nhap || '').trim() && c.dapAnChu.split('|').some((x) => chuan(x) === chuan(nhap) || (docSo(x) === docSo(nhap)));
  }
  // Đúng/Sai 4 ý theo barem 0,1 · 0,25 · 0,5 · 1 của điểm tối đa; số ý khác thì chia đều
  function diemDungSai(soDung, soY, toiDa) {
    const ti = soY === 4 ? [0, 0.1, 0.25, 0.5, 1][soDung] : soDung / soY;
    return ti * toiDa;
  }
  // tl = câu trả lời của cả đề: { phần: { câu: giá trị } }
  function chamCau(p, c, v) {
    if (p.loai === 'tn') return { dung: v === c.dung, diem: v === c.dung ? c.diem : 0 };
    if (p.loai === 'ds') {
      const y = v || {};
      const soDung = c.y.filter((it, i) => y[i] === it.dung).length;
      return { dung: soDung === c.y.length, soDung, diem: diemDungSai(soDung, c.y.length, c.diem) };
    }
    if (p.loai === 'tln') { const d = dungTraLoiNgan(c, v); return { dung: d, diem: d ? c.diem : 0 }; }
    const diem = Math.min(c.diem, Math.max(0, docSo(v && v.diem) || 0));
    return { dung: diem >= c.diem, diem, tuCham: true };
  }
  function chamDe(de, tl) {
    let tong = 0;
    const phan = de.phan.map((p, pi) => {
      const kq = p.cau.map((c, ci) => chamCau(p, c, ((tl || {})[pi] || {})[ci]));
      const diem = kq.reduce((s, k) => s + k.diem, 0);
      tong += diem;
      return { so: p.so, loai: p.loai, diem: +diem.toFixed(2), toiDa: p.diem, soCau: p.cau.length, soDung: kq.filter((k) => k.dung).length, soY: kq.reduce((s, k) => s + (k.soDung || 0), 0), tongY: p.cau.reduce((s, c) => s + c.y.length, 0), cau: kq };
    });
    return { tong: +tong.toFixed(2), toiDa: de.tongDiem, phan };
  }

  return {
    CHU, TEN_LOAI, giaiMa, chuanHoa, docSo, thoat, thoatThuocTinh, trongDong, khoi, tachO, timHinh, hinhTrongDe,
    docDe, docMon, docTrangWeb, docCamNang, docNhanh, chiaLoTrinh, hinhCamNang, chamCau, chamDe, dungTraLoiNgan
  };
});
