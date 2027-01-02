// Kiểm tra mọi file trong du-lieu. Chạy: node cong-cu/kiem-tra.js
// Dùng cùng bộ đọc với trang web, nên ở đây đạt thì trên web đạt.
const fs = require('fs'), path = require('path');
const D = require('../engine/doc-de.js');
const N = require('../engine/hoc-nen.js');
const B = require('../engine/ban-do.js');
const katex = require('../engine/katex/katex.min.js');
global.katex = katex;
// mhchem (công thức hóa học \ce) đòi gói "katex" cài sẵn, nên đưa luôn bản nằm trong kho cho nó
new Function('module', 'exports', 'require', fs.readFileSync(path.join(__dirname, '../engine/katex/mhchem.min.js'), 'utf8'))({ exports: {} }, {}, () => katex);
const GOC = path.join(__dirname, '..', 'du-lieu');
let soLoi = 0, soDe = 0;
require('./dong-dau.js').cu().forEach((f) => { soLoi++; console.log('LỖI   ' + f + ': dấu ?v= đã cũ so với engine. Chạy: node cong-cu/dong-dau.js'); });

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

const web = D.docTrangWeb(doc(path.join(GOC, 'trang-web.txt')));
bao(path.join(GOC, 'trang-web.txt'), web);
const baiCo = new Set();
const cauTheoBai = new Map();
const cauTheoMa = new Map();
const congCau = (map, k, n) => { if (k && n > 0) map.set(k, (map.get(k) || 0) + n); };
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
    kq.lt.bai.forEach((b) => {
      const id = mon + '/nen/' + b.khoa;
      baiCo.add(id);
      congCau(cauTheoBai, id, b.cau.filter((c) => c.o[0].kieu !== 'tu').length);
    });
    console.log(path.basename(f) + ': ' + kq.lt.bai.length + ' bài, ' + kq.lt.bai.reduce((s, b) => s + b.cau.length, 0) + ' câu luyện.');
  });
  if (coNen.length > 1) N.doc(coNen.map(doc)).loi.filter((x) => /hai lần/.test(x.chu)).forEach((x) => { soLoi++; console.log('LỖI   ' + mon + ', phần nền: ' + x.chu); });
  fs.readdirSync(path.join(GOC, mon)).filter((f) => /^nen\b.*\.(txt|md)$/.test(f) && !thongTin.mon.fileNen.includes(f)).forEach((f) => console.log('Nhắc  du-lieu/' + mon + '/' + f + ': chưa ghi ở dòng "File phần nền" trong mon.txt nên chưa hiện lên web.'));
  const nhanBai = new Set();
  const nhanSangId = new Map();
  [...new Set([...thongTin.mon.fileCn, 'meo-lam-de.txt'])].forEach((ten) => {
    const fCn = path.join(GOC, mon, ten);
    if (!fs.existsSync(fCn)) return;
    const chu = doc(fCn), kq = D.docCamNang(chu);
    kq.loi.push(...soatTex(chu), ...kiemHinh(mon, D.hinhCamNang(kq.muc)));
    bao(fCn, kq);
    D.chiaLoTrinh(kq.muc).bai.forEach((b) => {
      const n = b.nhan.split(' · ').at(-1);
      const id = mon + '/bai/' + b.khoa;
      nhanBai.add(n);
      nhanSangId.set(n, id);
      baiCo.add(id);
      const nh = b.muc.find((m) => m.loai === 'nhanh');
      if (nh) congCau(cauTheoBai, id, nh.cau.length);
    });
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
    // [Bài 1.2c | ...] chỉ cho người học bài cần ôn, nên bài đó phải có thật
    kq.de.phan.forEach((p) => p.cau.forEach((c) => c.the.forEach((t) => {
      const m = t.match(/^bài (\S+)$/iu);
      if (m && !nhanBai.has(m[1])) kq.loi.push({ dong: c.dong, chu: 'Câu ' + c.so + ' phần ' + p.so + ' ghi [' + t + '] nhưng môn này không có bài ' + m[1] + '.' });
      if (p.loai !== 'tl' && m && nhanSangId.has(m[1])) congCau(cauTheoBai, nhanSangId.get(m[1]), 1);
      if (p.loai !== 'tl' && B.RE_MA.test(t)) congCau(cauTheoMa, t, 1);
    })));
    bao(path.join(tm, f), kq);
    soDe++; cau += kq.de.phan.reduce((s, p) => s + p.cau.length, 0);
  });
  console.log(mon + ': ' + cac.length + ' đề, ' + cau + ' câu.');
});
// Bản đồ kĩ năng (du-lieu/ban-do.txt) và bài đầu vào (du-lieu/dau-vao.txt)
const fBanDo = path.join(GOC, 'ban-do.txt');
if (fs.existsSync(fBanDo)) {
  const bd = B.doc(doc(fBanDo));
  const soUu1 = bd.ds.filter((k) => k.uuTien === 1).length;
  bd.ds.filter((k) => k.uuTien === 1).forEach((k) => {
    if (!baiCo.has(k.baiHoc)) {
      bd.canhBao.push({ dong: k.dong, chu: 'Kĩ năng ưu tiên 1 ' + k.ma + ' chưa có bài học ' + k.baiHoc + '.' });
    } else {
      const soCau = (cauTheoBai.get(k.baiHoc) || 0) + (cauTheoMa.get(k.ma) || 0);
      if (soCau < 8) bd.canhBao.push({ dong: k.dong, chu: 'Kĩ năng ưu tiên 1 ' + k.ma + ' mới có ' + soCau + ' câu tự chấm (cần ít nhất 8).' });
    }
  });
  bao(fBanDo, bd);
  console.log('ban-do.txt: ' + bd.ds.length + ' kĩ năng (' + soUu1 + ' ưu tiên 1).');

  const fDv = path.join(GOC, 'dau-vao.txt');
  if (fs.existsSync(fDv)) {
    const chuDv = doc(fDv);
    const dv = B.docDauVao(chuDv);
    dv.loi.push(...soatTex(chuDv));
    dv.phan.forEach((p) => p.cau.forEach((c) => {
      if (c.ma && !bd.byMa.has(c.ma)) dv.loi.push({ dong: c.dong, chu: 'Phần ' + p.so + ' Câu ' + c.so + ': mã kĩ năng "' + c.ma + '" không có trong ban-do.txt.' });
    }));
    bao(fDv, dv);
    console.log('dau-vao.txt: ' + dv.phan.length + ' phần, ' + dv.phan.reduce((s, p) => s + p.cau.length, 0) + ' câu.');
  }
}
// Mẫu nhập cũng phải qua bộ đọc dùng trên web.
const mau = path.join(__dirname, '../mau/cam-nang-mau.txt');
const viDu = D.docCamNang(doc(mau));
viDu.loi.push(...soatTex(doc(mau)));
if (!viDu.muc.some(x=>x.loai==='nhanh')) viDu.loi.push({chu:'Mẫu thiếu câu hỏi nhanh.'});
bao(mau,viDu);
console.log(soLoi ? soLoi + ' lỗi cần sửa.' : soDe + ' đề đều đúng mẫu.');
process.exitCode = soLoi ? 1 : 0;
