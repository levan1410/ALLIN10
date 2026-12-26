(function () {
  'use strict';
  const D = DocDe;
  const gon = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/\s+/g,' ').trim();
  let lanCuoi = '', monCu = '';
  Hoc.trang.set('tim', async o => {
    const ds = await Hoc.danhMuc();
    const bai = ds.flatMap(x => x.ds).map(x => {
      const b = x.b;
      const chu = (b.phan ? b.phan.map(p => p.chu) : b.muc.filter(m => m.loai !== 'nhanh')
        .flatMap(m => [m.tieuDe,m.noiDung,m.congThuc,m.loiGiai])).join(' ')
        .replace(/\*\*|\/\/|\x60\x60|\$/g,'').replace(/\s+/g,' ').trim().normalize('NFC');
      return { ...x, chu, tenBai:gon(b.tieuDe), tieuDe:gon([x.ten,b.nhan,b.tieuDe,x.chuong?.tieuDe].join(' ')), noiDung:gon(chu) };
    });
    const mon = new Map(ds.map(x => [x.ma, x.ten]));
    o.innerHTML = '<div class="hom-dau"><h1>Tìm bài học</h1><a href="#">Về trang chủ</a></div>' +
      '<div class="hang tim-bai"><label class="truong">Từ khóa<input type="search" maxlength="180" placeholder="Ví dụ: dao ham" autocomplete="off"></label>' +
      '<label class="truong">Môn<select><option value="">Tất cả các môn</option>' +
      [...mon].map(([ma,t]) => '<option value="'+ma+'">'+D.thoat(t)+'</option>').join('') + '</select></label></div>' +
      '<p class="nen-nho" role="status"></p><ol class="ket-qua"></ol>';
    const input = o.querySelector('input'), chon = o.querySelector('select');
    input.value = lanCuoi; chon.value = monCu;
    function tim() {
      lanCuoi = input.value; monCu = chon.value;
      const q = gon(lanCuoi), tu = q.split(' ');
      const ketQua = [];
      if (q) for (const x of bai) {
        if (monCu && x.ma !== monCu) continue;
        const viTri = x.noiDung.indexOf(q);
        const diem = x.tenBai === q ? 5 : x.tenBai.includes(q) ? 4 : x.tieuDe.includes(q) ? 3 : viTri >= 0 ? 2 :
          tu.every(t => x.tieuDe.includes(t) || x.noiDung.includes(t)) ? 1 : 0;
        if (diem) ketQua.push({x,diem,viTri});
      }
      ketQua.sort((a,b) => b.diem - a.diem);
      o.querySelector('[role=status]').textContent = !q ? 'Gõ có dấu hoặc không dấu để tìm trong ' + bai.length + ' bài.' :
        ketQua.length ? 'Tìm thấy ' + ketQua.length + ' bài.' : 'Chưa thấy bài phù hợp. Thử từ ngắn hơn hoặc chọn tất cả các môn.';
      const dsKq = o.querySelector('.ket-qua');
      dsKq.innerHTML = ketQua.map(({x,viTri}) => {
        const a = Math.max(0,viTri - 55), b = a + 175;
        return '<li><a href="' + x.href + '"><small>' + D.thoat(x.ten + ' · ' + x.b.nhan) + '</small><strong>' +
          D.trongDong(x.b.tieuDe) + '</strong><span>' + (a ? '…' : '') + D.thoat(x.chu.slice(a,b)) +
          (b < x.chu.length ? '…' : '') + '</span></a></li>';
      }).join('');
      HienThi.veTex(dsKq);
    }
    input.oninput = chon.onchange = tim;
    tim();
    requestAnimationFrame(() => { if (o.isConnected) input.focus({preventScroll:true}); });
  });
})();
