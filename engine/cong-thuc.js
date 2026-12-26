// Dùng chung bộ trích với thẻ ghi nhớ. Mỗi mục giữ liên kết về bài gốc.
(function () {
  'use strict';
  const D = DocDe, H = HienThi;
  function trich(x) {
    const chu = GhiNho.lyThuyet(x.b);
    const ds = GhiNho.congThuc(x.b).filter(t => t.length > 1).map(t => ({
      chu:t, html:'<span class="tex" data-tex="' + D.thoatThuocTinh(t) + '">' + D.thoat(t) + '</span>'
    }));
    if (x.ma === 'tin-hoc-12') {
      const o = document.createElement('template');
      o.innerHTML = H.veNoiDung(chu,{});
      const ma = new Set([...o.content.querySelectorAll('code.ma')].map(n => n.textContent.trim()));
      for (const t of ma) if (t.length > 2 && /[<>=({}]/.test(t)) ds.push({chu:t,html:'<code>' + D.thoat(t) + '</code>'});
    }
    if (x.ma === 'ngu-van-12') {
      let khuon = false;
      for (const dong of chu.split('\n')) {
        if (!/^\s*\|/.test(dong)) { khuon = false; continue; }
        const cot = D.tachO(dong);
        if (/công thức|cách trả lời/i.test(cot.at(-1))) { khuon = true; continue; }
        if (khuon && cot.length > 1 && !/^[-:\s]+$/.test(cot[0])) {
          ds.push({chu:dong,html:'<strong>' + D.trongDong(cot[0]) + '</strong> · ' + D.trongDong(cot.at(-1))});
        }
      }
    }
    return ds;
  }

  Hoc.trang.set('cong-thuc', async (o,ma) => {
    const ds = await Hoc.danhMuc();
    const mon = new Map(ds.map(x => [x.ma,x.ten]));
    if (!mon.has(ma)) { o.textContent = 'Chọn Bảng công thức trong lộ trình một môn.'; return; }
    const bai = ds.filter(x => x.ma === ma).sort((a,b) => Number(a.lt.duoi != null) - Number(b.lt.duoi != null))
      .flatMap(x => x.ds).map(x => ({x, muc:trich(x)})).filter(b => b.muc.length);
    const phu = ma === 'tin-hoc-12' ? 'Mẫu câu lệnh và cú pháp' : ma === 'ngu-van-12' ? 'Khung trả lời' : 'Công thức và biểu thức';
    o.innerHTML = '<div class="hom-dau"><h1>Bảng công thức · ' + D.thoat(mon.get(ma)) + '</h1>' +
      '<button class="btn btn-primary no-print" data-in-bang>In bảng</button></div>' +
      '<div class="hang tim-bai no-print"><label class="truong">Tra theo chủ đề hoặc kí hiệu<input type="search" maxlength="150" placeholder="Gõ để lọc"></label>' +
      '<label class="truong">Môn<select>' + [...mon].map(([m,t]) => '<option value="' + m + '"' + (ma===m?' selected':'') +
        '>' + D.thoat(t) + '</option>').join('') + '</select></label><a href="#' + ma + '">Xem lộ trình</a></div>' +
      '<p class="nen-nho" role="status"></p><div class="bang-ct">' + bai.map(({x,muc}) =>
        '<section class="editorial-card"><h2><a href="' + x.href + '">' + (x.goc ? D.thoat(x.ten) + ' · ' : '') +
        H.tenBai(x.b) + '</a></h2><ul>' + muc.map(i => '<li>' + i.html + '</li>').join('') + '</ul></section>'
      ).join('') + '</div>';
    const inBang = o.querySelector('[data-in-bang]'), tim = o.querySelector('input');
    inBang.onclick = async () => { await H.veTex(o); await document.fonts.ready; window.print(); };
    o.querySelector('select').onchange = e => { location.hash = 'hoc/cong-thuc/' + e.target.value; };
    const gon = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/\s+/g,' ').trim();
    const nhom = [...o.querySelectorAll('.bang-ct section')].map((el,i) => {
      const {x,muc} = bai[i];
      const ten = gon([x.ten,x.chuong?.tieuDe,x.b.nhan,x.b.tieuDe].join(' '));
      return {el,ten,ds:[...el.querySelectorAll('li')].map((li,j) => ({li,chu:gon(muc[j].chu)}))};
    });
    function loc() {
      let n = 0;
      const q = gon(tim.value);
      for (const {el,ten,ds} of nhom) {
        const tat = ten.includes(q), truoc = n;
        for (const {li,chu} of ds) {
          li.hidden = !(tat || chu.includes(q));
          if (!li.hidden) n++;
        }
        el.hidden = n === truoc;
      }
      o.querySelector('[role=status]').textContent = !n ?
        (nhom.length ? 'Chưa tìm thấy. Thử một từ ngắn hơn.' : 'Bài học của môn này chưa có công thức.') :
        phu + ' · ' + n + ' mục. Bấm tên bài để xem cách dùng.';
      inBang.disabled = !n;
    }
    tim.oninput = loc;
    loc();
  });
})();
