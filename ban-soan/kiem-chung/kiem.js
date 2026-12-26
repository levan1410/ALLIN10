// Không đọc các bước biến đổi để suy ra đáp số. So đề với dữ kiện đã khóa
// rồi tính lại riêng bằng phép thử, đồng nhất thức hoặc duyệt miền giá trị.
const assert = require('node:assert/strict');
const N = require('../../engine/hoc-nen');
const {so,tinh} = require('./phep-tinh');
const de = require('./de.json');
module.exports = bai => {
  assert.ok(bai.length>=30);
  assert.deepEqual(bai.map(b=>b.so.join(".")),Object.keys(tinh));
  let dem=0;
  for (const b of bai) {
    const id=b.so.join('.');
    const vd=b.phan.find(x=>x.ma==='viDu').chu.split(/\*\*Ví dụ \d+\.\*\* /).slice(1);
    assert.equal(vd.length,3,id);
    assert.equal(b.cau.length,10,id);
    assert.ok(b.tuLam.buoc.length>=2,id);
    assert.ok(!/tương tự|dễ thấy/i.test(b.phan.map(p=>p.chu).join(' ')),id);
    const ds=[...vd.map(v=>[v.split('\n')[0],v]),[b.tuLam.de.split('\n')[0],b.tuLam.buoc.join(' ')],
      ...b.cau.map((c,i)=>{
        assert.equal(c.mucDo,i<4?'Rất dễ':i<8?'Dễ':'Vừa',id);
        assert.equal(c.goiY.length,2,id);
        assert.ok(c.neuSai.includes('Bài '),id);
        return [c.de,c.loiGiai,c];
      })];
    assert.equal(new Set(ds.map(d=>d[0])).size,14,id);
    ds.forEach(([q,loi,c],i)=>{
      const ten=id+' · '+(i<3?'ví dụ '+(i+1):i===3?'tự làm':'câu '+(i-3));
      assert.equal(q,de[id][i],ten);
      const n=tinh[id](...so[i]);
      assert.ok(Number.isInteger(n),ten);
      assert.equal(loi.match(/Kết quả là \$([^$]+)\$\./)?.[1],String(n),ten);
      if ([2,12,13].includes(i)) {
        const sai=Number(q.match(/Có bạn ghi \$(-?\d+)\$/)?.[1]);
        assert.ok(loi.includes((sai>n?'lớn':'nhỏ')+' hơn kết quả đúng $'+Math.abs(sai-n)+'$'),ten);
      }
      if(c) {
        assert.equal(c.dapAn,'$'+n+'$',ten);
        assert.equal(N.cham(c,{0:String(n)}).chung,'dung',ten);
        assert.equal(N.cham(c,{0:String(n+1)}).chung,'sai',ten);
      }
      dem++;
    });
  }
  console.log(dem,'kết quả đã tính lại, gồm',bai.length*10,'câu luyện.');
};
