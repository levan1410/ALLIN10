// Kiểm tra mọi file trong du-lieu. Chạy: node cong-cu/kiem-tra.js
// Dùng cùng bộ đọc với trang web, nên ở đây đạt thì trên web đạt.
const fs = require('fs'), path = require('path');
const D = require('../engine/doc-de.js');
const N = require('../engine/hoc-nen.js');
const katex = require('../engine/katex/katex.min.js');
global.katex = katex;
// mhchem (công thức hóa học \ce) đòi gói "katex" cài sẵn, nên đưa luôn bản nằm trong kho cho nó
new Function('module', 'exports', 'require', fs.readFileSync(path.join(__dirname, '../engine/katex/mhchem.min.js'), 'utf8'))({ exports: {} }, {}, () => katex);
const GOC = path.resolve(__dirname, '..', process.argv[2] || 'du-lieu');
let soLoi = 0, soDe = 0;

const doc = (f) => D.giaiMa(fs.readFileSync(f));
function bao(f, kq) {
  const ten = path.relative(path.join(GOC, '..'), f);
  kq.loi.forEach((x) => { soLoi++; console.log('LỖI   ' + ten + (x.dong ? ', dòng ' + x.dong : '') + ': ' + x.chu); });
  kq.canhBao.forEach((x) => console.log('Nhắc  ' + ten + (x.dong ? ', dòng ' + x.dong : '') + ': ' + x.chu));
}
// Thử mọi công thức $...$ trong file
function soatTex(chu) {
  const loi = [];
  let trongMa = false;
  D.chuanHoa(chu).split('\n').forEach((l, i) => {
    if (/^\s*```/.test(l)) { trongMa = !trongMa; return; }
    if (trongMa) return;
    if (/^\s*#(\s|$)/.test(l)) return;
    for (const m of D.trongDong(l).matchAll(/data-tex="([^"]*)"/g)) {
      const tex = m[1].replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      try { katex.renderToString(tex, { throwOnError: true, strict: false }); } catch (e) { loi.push({ dong: i + 1, chu: 'công thức $' + tex + '$ viết sai: ' + e.message }); }
    }
  });
  return loi;
}
function kiemHinh(mon, ten) {
  return ten.filter((t) => !fs.existsSync(path.join(GOC, mon, 'hinh', t))).map((t) => ({ chu: 'thiếu hình hinh/' + t }));
}

if (!fs.existsSync(path.join(GOC,'trang-web.txt'))) {
  const thuMuc = path.join(GOC,'toan-12');
  const cac = fs.readdirSync(thuMuc).filter(f=>/^nen-\d+\.txt$/.test(f)).sort();
  const bai = [];
  for (const ten of cac) {
    const f = path.join(thuMuc,ten), chu = doc(f), kq = N.doc(chu);
    kq.loi.push(...soatTex(N.chuanMd(chu).join('\n')), ...kiemHinh('toan-12', kq.lt.bai.flatMap(N.hinh)));
    bao(f,kq);
    bai.push(...kq.lt.bai);
    console.log(ten, kq.lt.bai.length, 'bài');
  }
  require('../ban-soan/kiem-chung/kiem.js')(bai);
  if (soLoi) process.exitCode=1;
  else console.log('Bản soạn đạt, 0 lỗi.');
  return;
}
const web = D.docTrangWeb(doc(path.join(GOC, 'trang-web.txt')));
bao(path.join(GOC, 'trang-web.txt'), web);
const fLich = path.join(GOC, 'lich-thi.txt');
if (fs.existsSync(fLich)) {
  const lich = require('../engine/lich-thi.js').doc(doc(fLich));
  lich.ki.forEach((k) => k.mon.forEach((m) => { if (!web.web.mon.includes(m.ma)) lich.loi.push({ dong: 1, chu: 'Kì thi "' + k.ten + '" nhắc môn ' + m.ma + ' chưa có trong trang-web.txt.' }); }));
  bao(fLich, lich);
}
web.web.mon.forEach((mon) => {
  const fMon = path.join(GOC, mon, 'mon.txt');
  if (!fs.existsSync(fMon)) { soLoi++; console.log('LỖI   Không thấy ' + path.join('du-lieu', mon, 'mon.txt')); return; }
  const thongTin = D.docMon(doc(fMon));
  bao(fMon, thongTin);
  // Lộ trình học từ gốc: soát từng file, rồi soát cả bộ để bắt bài bị lặp
  const nen = thongTin.mon.fileNen.map((t) => path.join(GOC, mon, t));
  nen.filter((f) => !fs.existsSync(f)).forEach((f) => { soLoi++; console.log('LỖI   Không thấy ' + path.relative(path.join(GOC, '..'), f)); });
  const coNen = nen.filter((f) => fs.existsSync(f));
  coNen.forEach((f) => {
    const kq = N.doc(doc(f));
    kq.loi.push(...soatTex(N.chuanMd(doc(f)).join('\n')), ...kiemHinh(mon, kq.lt.bai.flatMap(N.hinh)));
    bao(f, kq);
    console.log(path.basename(f) + ': ' + kq.lt.bai.length + ' bài, ' + kq.lt.bai.reduce((s, b) => s + b.cau.length, 0) + ' câu luyện.');
  });
  if (coNen.length > 1) N.doc(coNen.map(doc)).loi.filter((x) => /hai lần/.test(x.chu)).forEach((x) => { soLoi++; console.log('LỖI   ' + mon + ', phần nền: ' + x.chu); });
  fs.readdirSync(path.join(GOC, mon)).filter((f) => /^nen\b.*\.(txt|md)$/.test(f) && !thongTin.mon.fileNen.includes(f)).forEach((f) => console.log('Nhắc  du-lieu/' + mon + '/' + f + ': chưa ghi ở dòng "File phần nền" trong mon.txt nên chưa hiện lên web.'));
  [...new Set([...thongTin.mon.fileCn, 'meo-lam-de.txt'])].forEach((ten) => {
    const fCn = path.join(GOC, mon, ten);
    if (!fs.existsSync(fCn)) return;
    const chu = doc(fCn), kq = D.docCamNang(chu);
    kq.loi.push(...soatTex(chu), ...kiemHinh(mon, D.hinhCamNang(kq.muc)));
    bao(fCn, kq);
    const nhanh = kq.muc.filter(m => m.loai === 'nhanh');
    if (nhanh.length) console.log(mon + '/' + ten + ': ' + nhanh.reduce((s,m)=>s+m.cau.length,0) + ' câu hỏi nhanh.');
  });
  const tm = path.join(GOC, mon, 'de');
  const cac = fs.existsSync(tm) ? fs.readdirSync(tm).sort() : [];
  let cau = 0;
  cac.forEach((f) => {
    if (!/^de-\d{2,}\.txt$/.test(f)) { console.log('Nhắc  du-lieu/' + mon + '/de/' + f + ': trang web chỉ nhận tên dạng de-01.txt.'); return; }
    const chu = doc(path.join(tm, f)), kq = D.docDe(chu);
    kq.loi.push(...soatTex(chu), ...kiemHinh(mon, D.hinhTrongDe(kq.de)));
    bao(path.join(tm, f), kq);
    soDe++; cau += kq.de.phan.reduce((s, p) => s + p.cau.length, 0);
  });
  console.log(mon + ': ' + cac.length + ' đề, ' + cau + ' câu.');
});
// Mẫu nhập cũng phải qua bộ đọc dùng trên web.
const mau = path.join(__dirname, '../mau/cam-nang-mau.txt');
const viDu = D.docCamNang(doc(mau));
viDu.loi.push(...soatTex(doc(mau)));
if (!viDu.muc.some(x=>x.loai==='nhanh')) viDu.loi.push({chu:'Mẫu thiếu câu hỏi nhanh.'});
bao(mau,viDu);
console.log(soLoi ? soLoi + ' lỗi cần sửa.' : soDe + ' đề đều đúng mẫu.');
process.exitCode = soLoi ? 1 : 0;
