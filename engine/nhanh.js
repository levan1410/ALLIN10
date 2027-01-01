// Dùng chung trên bài học và trang xem trước. Chỉ lưu khi có mã bài.
(function () {
  'use strict';
  const K = 'ontap.nhanh', SAI = 'ontap.sai-nhanh', H = window.HienThi, D = window.DocDe;
  // Câu đã được soạn lại thì lựa chọn cũ không còn nghĩa, nên lưu kèm nội dung câu để so.
  const ruot = c => [c.de,c.luaChon,c.dung];
  const chuKi = cau => JSON.stringify(cau.map(ruot));

  // ---- Câu hỏi nhanh trong sổ câu sai ----
  // Đưa vào H.veCau và D.chamCau như một câu trắc nghiệm trong đề.
  const PHAN = { loai: 'tn', so: 'I' }, DIEM = 0.25;
  const ghiSai = (khoa, c, v) => SaoLuu.ghiBang(SAI,khoa,{ v: v ?? -1, de: JSON.stringify(ruot(c)) });
  // bai: các bài { ma, id, href, b } như trong Hoc.danhMuc(). Câu mới sai lên trước.
  function dsSai(bai) {
    const sai = SaoLuu.docBang(SAI);
    return bai.flatMap(x => (x.b.muc || []).filter(m => m.loai === 'nhanh').flatMap(m => m.cau.map((c,vt) => {
      const khoa = x.id + '#' + c.so, s = sai[khoa];
      return s && s.de === JSON.stringify(ruot(c)) &&
        { khoa, bai: x, cau: m.cau, vt, c: { ...c, diem: DIEM }, v: s.v < 0 ? undefined : s.v, luc: s.luc };
    }))).filter(Boolean).sort((a,b) => b.luc - a.luc);
  }
  // Kết quả ôn lại một câu trong sổ. go: làm đúng thì gỡ khỏi sổ.
  function onLai(x, v, go = true) {
    const dung = v === x.c.dung, cu = SaoLuu.docBang(K)[x.bai.id];
    if (v >= 0 && cu?.de === chuKi(x.cau)) { // thống kê lấy lần trả lời mới nhất
      cu.chon[x.vt] = v;
      SaoLuu.ghiBang(K,x.bai.id,cu);
    }
    return dung ? !go || SaoLuu.ghiBang(SAI,x.khoa,null) : ghiSai(x.khoa,x.c,v);
  }
  const boSai = khoa => SaoLuu.ghiBang(SAI,khoa,null);

  function gan(vung, muc, id, hinh) {
    vung.querySelectorAll('[data-nhanh]').forEach(o => {
      const cau = muc[+o.dataset.nhanh]?.cau;
      if (!cau?.length) return;
      if (id) vung.querySelector('.cuoi-bai').before(o);
      const de = chuKi(cau);
      const cu = id && SaoLuu.docBang(K)[id];
      let chon = cu?.de === de ? cu.chon : cau.map(() => -1);
      const dem = () => 'Đúng ' + cau.filter((c,i) => chon[i] === c.dung).length + '/' + cau.length;
      const so = id ? '<p class="nen-nho"><a href="#' + id.split('/')[0] + '--cau-sai">Đã lưu vào sổ câu sai</a></p>' : '';
      function veCau(c,i) {
        const da = chon[i] >= 0;
        return '<h3 class="q-num">Câu ' + c.so + '</h3><div class="q-stem">' + D.khoi(c.de,{hinh}) +
          '</div><div class="options-list">' + c.luaChon.map((s,k) =>
            '<button class="opt-btn' + (da && k === c.dung ? ' is-correct' : da && k === chon[i] ? ' is-wrong' : '') +
            '" data-dap="' + k + '"' + (da ? ' disabled' : '') + '><span class="opt-letter">' + D.CHU[k] +
            '</span><span>' + D.trongDong(s) + '</span></button>').join('') + '</div>' +
          (da ? '<div role="status" class="explain-box' + (chon[i] === c.dung ? '' : ' wrong-exp') + '">' +
           (chon[i] === c.dung ? 'Đúng. ' : 'Đáp án ' + D.CHU[c.dung] + '. ') + D.khoi(c.loiGiai,{hinh}) +
           (luuSai[i] ? so : '') + '</div>' : '');
      }
      // Chỉ báo đã lưu khi câu thật sự nằm trong sổ: trình duyệt có thể chặn lưu, hoặc câu đã được ôn xong.
      const sai = id ? SaoLuu.docBang(SAI) : {};
      const luuSai = cau.map((c,i) => chon[i] !== c.dung && sai[id + '#' + c.so]?.de === JSON.stringify(ruot(c)));
      function ve() {
        o.className = 'editorial-card nhanh';
        o.innerHTML = '<div class="chang-dau"><h2>Câu hỏi nhanh</h2><span class="nen-dem">' + dem() + '</span></div>' +
          cau.map((c,i) => '<section class="nen-cau" data-cau-nhanh="' + i + '">' + veCau(c,i) + '</section>').join('') +
          '<button class="btn btn-sm" data-lai>Làm lại câu hỏi nhanh</button>';
        H.veTex(o);
      }
      o.onclick = e => {
        const n = e.target.closest('button');
        if (!n || n.disabled) return;
        if (n.hasAttribute('data-lai')) {
          chon = cau.map(() => -1); ve();
        } else {
          const khung = n.closest('[data-cau-nhanh]'), i = +khung.dataset.cauNhanh;
          chon[i] = +n.dataset.dap;
          // Làm đúng ở đây không gỡ câu khỏi sổ: vừa xem lời giải xong thì chưa biết đã nhớ hay chưa.
          luuSai[i] = !!id && chon[i] !== cau[i].dung && ghiSai(id + '#' + cau[i].so,cau[i],chon[i]);
          khung.innerHTML = veCau(cau[i],i);
          o.querySelector('.nen-dem').textContent = dem();
          H.veTex(khung);
          if (id) DongHoHoc.ghiNgay();
        }
        if (id) SaoLuu.ghiBang(K,id,{de,chon});
      };
      ve();
    });
  }
  window.Nhanh = { PHAN, gan, dsSai, onLai, boSai };
})();
