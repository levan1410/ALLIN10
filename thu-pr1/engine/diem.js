(function () {
  'use strict';
  const S = SaoLuu, K = 'ontap.diem';
  const so = d => d.toLocaleString('vi-VN',{maximumFractionDigits:3});
  const ngay = s => s.split('-').reverse().join('/');
  function bieuDo(ds,moc) {
    if (!ds.length) return '<p>Nhập điểm lần thi đầu để bắt đầu theo dõi.</p>';
    const dau = ds[0], cuoi = ds.at(-1);
    const x = d => ds.length === 1 ? 172 : 36 + 272*(Date.parse(d.ngay)-Date.parse(dau.ngay))/(Date.parse(cuoi.ngay)-Date.parse(dau.ngay));
    const y = n => 168 - 15*n;
    const mota = !moc ? 'Em có thể đặt mốc để so sánh.' : cuoi.diem === moc.diem ? 'Đã đạt đúng mốc.' :
      (cuoi.diem > moc.diem ? 'Vượt mốc ' : 'Còn cách mốc ') + so(Math.abs(cuoi.diem-moc.diem)) + ' điểm.';
    return '<h2>Đường tiến bộ</h2><p>Gần nhất ' + so(cuoi.diem) + ' điểm. ' + mota + '</p>' +
      '<svg viewBox="0 0 340 203" class="do-thi" role="img" aria-label="Điểm theo ngày. Số liệu đầy đủ ở danh sách dưới.">' +
      [0,2,4,6,8,10].map(n => '<text x="6" y="'+(y(n)+4)+'">'+n+'</text><path d="M32 '+y(n)+'H316" stroke="var(--line)"/>').join('') +
      (moc ? '<path d="M32 '+y(moc.diem)+'H316" stroke="currentColor" stroke-dasharray="5 4"/>' : '') +
      '<polyline points="' + ds.map(d=>x(d)+','+y(d.diem)).join(' ') + '" fill="none" stroke="var(--terracotta)" stroke-width="2"/>' +
      ds.map(d => '<circle cx="'+x(d)+'" cy="'+y(d.diem)+'" r="3.5" fill="var(--terracotta)"><title>'+ngay(d.ngay)+' · '+so(d.diem)+'</title></circle>').join('') +
      '<text x="8" y="192">'+ngay(dau.ngay)+'</text>'+(ds.length>1?'<text x="332" text-anchor="end" y="192">'+ngay(cuoi.ngay)+'</text>':'') +
      '</svg>' + (moc ? '<p>Đường nét đứt là mốc ' + so(moc.diem) + ' điểm.</p>' : '');
  }
  Hoc.trang.set('diem',async o=>{
    const mon = new Map((await Hoc.danhMuc()).map(x=>[x.ma,x.ten]));
    const nay = DongHoHoc.maNgay(new Date());
    const nhap = (k,t) => '<label class="truong">'+t+'<input name="'+k+'" inputmode="decimal" required maxlength="6"></label>';
    o.innerHTML = '<div class="hom-dau"><h1>Sổ điểm thi thử</h1><label class="truong">Môn<select>' +
      [...mon].map(([m,t])=>'<option value="'+m+'">'+DocDe.thoat(t)+'</option>').join('') + '</select></label></div>' +
      '<section class="editorial-card so-diem"><form class="hang"><label class="truong">Ngày thi<input type="date" name="ngay" value="'+nay+'" max="'+nay+'" required></label>' +
      nhap('diem','Điểm trên 10') + '<button class="btn btn-primary">Lưu điểm</button></form>' +
      '<form class="hang">'+nhap('moc','Mốc em tự đặt')+'<button class="btn">Lưu mốc</button><button class="btn" type="button" data-xoa="moc">Bỏ mốc</button></form>' +
      '<p role="status"></p><div class="tien-bo"></div><ul></ul></section>';
    const q = s=>o.querySelector(s), monHoc=q('select'), ngayThi=q('[name=ngay]'), diem=q('[name=diem]'), moc=q('[name=moc]'), bao=q('[role=status]');
    const id = d => monHoc.value+'/'+d;
    function ve() {
      const all = S.docBang(K), m = all[id('moc')];
      const ds = Object.values(all).filter(x=>x.ma===monHoc.value && x.ngay!=='moc').sort((a,b)=>a.ngay.localeCompare(b.ngay));
      moc.value = m ? so(m.diem) : ''; q('[data-xoa=moc]').hidden = !m;
      q('.tien-bo').innerHTML = bieuDo(ds,m);
      q('ul').innerHTML = ds.reverse().map(x=>'<li class="hang"><strong>'+ngay(x.ngay)+' · '+so(x.diem)+'</strong>' +
        '<button class="btn btn-sm" data-sua="'+x.ngay+'">Sửa</button><button class="btn btn-sm" data-xoa="'+x.ngay+'">Xóa</button></li>').join('');
    }
    monHoc.onchange = () => { diem.value=''; ngayThi.value=nay; bao.textContent=''; ve(); };
    o.onsubmit = e => {
      e.preventDefault();
      const m = e.target === moc.form, v = (m?moc:diem).value.trim(), n = Number(v.replace(',','.')), d = m?'moc':ngayThi.value;
      if (!/^\d{1,2}([,.]\d{1,3})?$/.test(v) || n>10) { bao.textContent='Nhập từ 0 đến 10, tối đa ba chữ số sau dấu phẩy.'; return; }
      if (!m && S.docBang(K)[id(d)] && !confirm('Thay điểm đã lưu ngày '+ngay(d)+'?')) return;
      if (!S.ghiBang(K,id(d),{ma:monHoc.value,ngay:d,diem:n})) { bao.textContent='Không lưu được trên máy.'; return; }
      if (!m) diem.value='';
      bao.textContent='Đã lưu trên máy.'; ve();
    };
    o.onclick = e => {
      const {sua,xoa} = e.target.dataset;
      if (sua) { ngayThi.value=sua; diem.value=so(S.docBang(K)[id(sua)].diem); diem.focus(); }
      if (xoa && confirm(xoa==='moc'?'Bỏ mốc này?':'Xóa điểm ngày '+ngay(xoa)+'?')) {
        bao.textContent=S.ghiBang(K,id(xoa),null)?'Đã xóa.':'Không thể xóa.'; ve();
      }
    };
    ve();
  });
})();
