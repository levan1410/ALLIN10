(function () {
  'use strict';
  const S = SaoLuu, D = DocDe, K = 'ontap.ghi-chu';
  const { thoat, thoatThuocTinh: tt } = D;
  const tatCa = () => Object.entries(S.docBang(K)).sort((a,b) => b[1].luc - a[1].luc);
  let huy, den = '';
  const dong = () => { huy?.abort(); huy = null; };

  // Đếm chữ của bài gốc, bỏ giao diện, ví dụ động, lời giải và DOM do KaTeX tạo.
  function vanBan(o) {
    const ds = [];
    let chu = '';
    const cay = document.createTreeWalker(o, NodeFilter.SHOW_TEXT);
    while (cay.nextNode()) {
      const n = cay.currentNode, p = n.parentElement;
      if (!p.closest('.guide-khoi, .guide-text, .trick-card, .trap-item') ||
          p.closest('.tex,svg,button,.nen-luyenTap,.nen-mo,.xem-giai,.nhanh,.no-print')) continue;
      ds.push({ n, tu:chu.length, den:chu.length+n.length });
      chu += n.data;
    }
    return { ds, chu };
  }
  function to(o, ghi) {
    o.querySelectorAll('mark[data-ghi]').forEach(m => {
      const p = m.parentNode;
      m.replaceWith(...m.childNodes); p.normalize();
    });
    const {chu} = vanBan(o);
    for (const [id,x] of ghi) {
      if (!x.trich) continue;
      let a = x.tu;
      if (a < 0 || !chu.startsWith(x.trich,a)) {
        a = chu.indexOf(x.trich);
        if (a < 0 || a !== chu.lastIndexOf(x.trich)) continue;
      }
      const b = a+x.trich.length;
      for (const {n,tu,den} of vanBan(o).ds) {
        if (tu >= b || den <= a || !n.length) continue;
        const r = new Range();
        r.setStart(n, Math.max(0,a-tu)); r.setEnd(n,Math.min(n.length,b-tu));
        const m = document.createElement('mark');
        m.dataset.ghi = id; m.title = x.chu || 'Đoạn đã tô';
        r.surroundContents(m);
      }
    }
  }
  const noiDung = x => (x.trich ? '<blockquote>' + thoat(x.trich) + '</blockquote>' : '') + '<p>' + thoat(x.chu) + '</p>';
  function gan(o,b,ma,bai) {
    dong(); huy = new AbortController();
    const thanh = o.querySelector('.thanh-bai');
    thanh.insertAdjacentHTML('beforeend','<button class="btn btn-sm" data-ghi-bai>Ghi chú</button>');
    const nut = thanh.querySelector('[data-ghi-bai]');
    const hop = document.createElement('section');
    hop.className = 'ghi-bai editorial-card no-print'; hop.hidden = true;
    hop.innerHTML = '<div class="chang-dau"><h2>Ghi chú của em</h2><a href="#hoc/ghi">Xem mọi môn</a></div>' +
      '<form><blockquote hidden></blockquote><label class="truong">Ghi chú cho bài<textarea class="tl-o" maxlength="4000"></textarea></label>' +
      '<div class="hang"><button class="btn btn-primary">Lưu ghi chú</button><button class="btn" type="button">Hủy</button><span role="status"></span></div></form>' +
      '<p class="nen-nho">Chọn chữ trong phần bài đọc rồi bấm Tô đậm. Em có thể thêm lời nhắc sau.</p><div class="da-ghi"></div>';
    o.querySelector('.video-bai').after(hop);
    const chon = document.createElement('div');
    chon.className = 'nut-to no-print hang'; chon.hidden = true;
    chon.innerHTML = '<button class="btn btn-primary" data-to>Tô đậm</button><button class="btn" data-them>Ghi chú đoạn này</button>';
    o.append(chon);
    const form = hop.querySelector('form'), v = form.querySelector('textarea'), bao = form.querySelector('[role=status]');
    let doan = null, sua = '', canLuu = {};
    const danhSach = () => tatCa().filter(([,x]) => x.bai === bai);
    function ve() {
      const ds = danhSach();
      nut.textContent = 'Ghi chú' + (ds.length ? ' (' + ds.length + ')' : '');
      hop.querySelector('.da-ghi').innerHTML = ds.map(([id,x]) => '<article data-id="' + tt(id) + '">' + noiDung(x) +
        '<div class="hang"><button class="btn btn-sm" data-sua>Sửa</button><button class="btn btn-sm" data-xoa>Xóa</button></div></article>').join('');
      to(o,ds);
    }
    document.addEventListener('selectionchange', () => {
      const s = getSelection();
      chon.hidden = true;
      if (s.isCollapsed || !s.rangeCount || !o.contains(s.anchorNode) || !o.contains(s.focusNode)) return;
      const r = s.getRangeAt(0), {ds,chu} = vanBan(o);
      const a = ds.find(x => x.n === r.startContainer), z = ds.find(x => x.n === r.endContainer);
      if (!a || !z || r.cloneContents().querySelector('.tex,svg,button')) return;
      const tu = a.tu+r.startOffset, trich = chu.slice(tu,z.tu+r.endOffset);
      if (!trich.trim() || trich.length > 2000) return;
      doan = {tu,trich}; chon.hidden = false;
    }, {signal:huy.signal});
    chon.onpointerdown = e => e.preventDefault();
    function suaGhi(id,x) {
      sua = id; canLuu = x; v.value = x.chu || ''; bao.textContent = '';
      const trich = form.querySelector('blockquote');
      trich.textContent = x.trich || ''; trich.hidden = !x.trich;
      hop.hidden = false; hop.scrollIntoView({block:'center'}); v.focus({preventScroll:true});
    }
    function luu(id,x) {
      if (!S.ghiBang(K,id || Date.now()+'-'+Math.random().toString(36).slice(2),{bai,ma,ten:b.tieuDe,...x})) {
        hop.hidden = false; bao.textContent = 'Không lưu được ghi chú.'; return false;
      }
      ve(); return true;
    }
    chon.onclick = e => {
      if (!doan) return;
      getSelection().removeAllRanges(); chon.hidden = true;
      if (e.target.closest('[data-to]')) luu('',{...doan,chu:''});
      else suaGhi('', doan);
    };
    nut.onclick = () => {
      if (hop.hidden) suaGhi('',{tu:0,trich:''});
      else hop.hidden = true;
    };
    form.onsubmit = e => {
      e.preventDefault();
      if (!canLuu.trich && !v.value.trim()) { bao.textContent = 'Viết lời nhắc trước khi lưu.'; return; }
      if (luu(sua,{...canLuu,chu:v.value.trim()})) {
        sua = ''; canLuu = {tu:0,trich:''}; v.value = ''; form.querySelector('blockquote').hidden = true;
        bao.textContent = 'Đã lưu trên máy.';
      }
    };
    form.querySelector('[type=button]').onclick = () => { hop.hidden = true; };
    hop.onclick = e => {
      const id = e.target.closest('[data-id]')?.dataset.id;
      if (!id) return;
      if (e.target.closest('[data-sua]')) suaGhi(id,S.docBang(K)[id]);
      if (e.target.closest('[data-xoa]') && confirm('Xóa ghi chú và dấu tô của đoạn này?')) {
        S.ghiBang(K,id,null);
        if (sua === id) suaGhi('',{tu:0,trich:''});
        ve();
      }
    };
    o.addEventListener('click', e => {
      const m = e.target.closest('mark[data-ghi]');
      if (m) suaGhi(m.dataset.ghi,S.docBang(K)[m.dataset.ghi]);
    });
    ve();
    if (den) {
      const id = den; den = '';
      requestAnimationFrame(() => {
        const m = [...o.querySelectorAll('mark[data-ghi]')].find(n=>n.dataset.ghi===id);
        if (m) m.scrollIntoView({block:'center'});
        else if (o.isConnected && S.docBang(K)[id]?.bai === bai) suaGhi(id,S.docBang(K)[id]);
      });
    }
  }
  Hoc.trang.set('ghi', async o => {
    const ds = await Hoc.danhMuc(), bai = new Map(ds.flatMap(x => x.ds).map(b => [b.id,b]));
    const mon = new Map(ds.map(x=>[x.ma,x.ten])), ghi = tatCa();
    for (const [,x] of ghi) if (!mon.has(x.ma)) mon.set(x.ma,x.ma);
    o.innerHTML = '<div class="hom-dau"><h1>Ghi chú theo môn</h1></div>' + (!ghi.length ? 'Chọn Ghi chú trong một bài để bắt đầu.' : '') +
      [...mon].map(([ma,ten]) => {
        const dung = ghi.filter(([,x]) => x.ma === ma);
        if (!dung.length) return '';
        return '<section class="editorial-card da-ghi"><h2>' + thoat(ten) + '</h2>' + dung.map(([id,x]) => {
          const b = bai.get(x.bai);
          return '<article>' + (b ? '<a href="' + b.href + '" data-mo-ghi="' + tt(id) + '">' + HienThi.tenBai(b.b) + '</a>' :
            thoat(x.ten) + ' (bài chưa có trên máy)') + noiDung(x) + '</article>';
        }).join('') + '</section>';
      }).join('');
    o.onclick = e => { den = e.target.closest('[data-mo-ghi]')?.dataset.moGhi || ''; };
  });
  window.GhiChu = { gan, dong };
})();
