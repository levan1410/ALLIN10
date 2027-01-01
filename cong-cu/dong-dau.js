// Đóng dấu phiên bản: node cong-cu/dong-dau.js
// Dấu ?v=... trong index.html và nap-de.html lấy từ nội dung mọi file .js, .css ngay trong engine/.
// Sửa engine mà quên đóng dấu thì máy đã mở trang có thể chạy lẫn file cũ với file mới. kiem-tra.js sẽ báo lỗi.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const GOC = path.join(__dirname, '..'), TRANG = ['index.html', 'nap-de.html'], RE = /\?v=[0-9a-f]{8}/g;
// Bỏ \r để Windows và GitHub ra cùng một dấu.
const doc = (f) => fs.readFileSync(path.join(GOC, f)).toString('latin1').replace(/\r\n/g, '\n');
function dau() {
  const s = crypto.createHash('sha1');
  fs.readdirSync(path.join(GOC, 'engine')).filter((f) => /\.(?:js|css)$/.test(f)).sort().forEach((f) => s.update(Buffer.from(doc('engine/' + f), 'latin1')));
  return s.digest('hex').slice(0, 8);
}
const cu = () => TRANG.filter((f) => doc(f).match(RE)?.some((x) => x !== '?v=' + dau()) ?? true);
if (require.main === module) {
  const moi = dau();
  TRANG.forEach((f) => { const t = path.join(GOC, f), chu = fs.readFileSync(t, 'utf8'); fs.writeFileSync(t, chu.replace(RE, '?v=' + moi)); });
  console.log('Dấu phiên bản: ' + moi);
}
module.exports = { dau, cu };
