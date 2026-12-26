// Trích từ phần lý thuyết. Không dùng đáp án, ví dụ hay ghi chú cá nhân làm thẻ.
(function () {
  'use strict';
  const D = DocDe, H = HienThi, S = SaoLuu, K = 'ontap.the';
  function lyThuyet(b) {
    return b.phan ? b.phan.filter(p => ['canNho','viSao'].includes(p.ma)).map(p => p.chu).join('\n') :
      b.muc.filter(m => !['nhanh','viDu'].includes(m.loai)).map(m => m.congThuc + '\n' + m.noiDung).join('\n');
  }
  function congThuc(b) {
    const ds = new Set();
    const t = document.createElement('template');
    t.innerHTML = H.veNoiDung(lyThuyet(b), {});
    for (const n of t.content.querySelectorAll('.tex')) {
      const s = n.dataset.tex.trim();
      if (/[=<>+÷×]|\\(?:d?frac|int|lim|sqrt|sum|approx|neq?|leq?|geq?|to|iff|Rightarrow|ce|times|cdot)\b/.test(s) ||
          n.classList.contains('tex-khoi')) ds.add(s);
    }
    return [...ds];
  }
  function tao(b) {
    const nho = b.phan?.find(p => p.ma === 'canNho')?.chu || '';
    const ds = [];
    for (const dong of (nho || lyThuyet(b)).split('\n')) {
      if (/^\s*\|/.test(dong)) {
        const cot = D.tachO(dong);
        if (cot[0]?.includes('**') && cot[1]) ds.push({hoi:cot[0],dap:cot.slice(1).join(' · ')});
        continue;
      }
      const khop = dong.match(/\*\*([^*]+)\*\*/);
      if ((nho || /cần nhớ/i.test(dong)) && khop && dong.length > khop[0].length + 3) {
        ds.push({hoi:dong.replace(khop[0],'[…]'),dap:khop[1]});
      } else if (nho && dong.trim() && !khop && dong.length > 8) {
        const an = dong.match(/\$[^$]+\$/);
        if (an && dong.trim() !== an[0]) ds.push({ hoi:dong.replace(an[0],'[…]'), dap:an[0] });
      }
    }
    for (const tex of congThuc(b)) {
      const i = tex.indexOf('=');
      const trai = tex.slice(0,i).trim();
      if (i > 0 && trai && !/[{}]/.test(trai.replace(/\{[^{}]*\}/g,'')) &&
          !/\\(?:left|right|begin|end)\b|[<>!^_\\]$/.test(trai)) {
        ds.push({hoi:'$' + trai + ' = \\ldots$',dap:'$'+tex+'$'});
      } else {
        const dong = lyThuyet(b).split('\n').find(x => x.includes('$'+tex+'$'));
        const hoi = dong?.replace('$$'+tex+'$$','[…]').replace('$'+tex+'$','[…]').replace(/ \| /g,' · ');
        if (hoi && hoi.length > 10 && hoi.length < 500 && !hoi.includes('\\begin')) ds.push({hoi,dap:'$'+tex+'$'});
      }
    }
    return [...new Map(ds.map(t => [JSON.stringify([t.hoi,t.dap]),t])).values()];
  }
  function gan(vung,bai,id) {
    const ds = tao(bai);
    if (!ds.length) return;
    const nut = document.createElement('button'), o = document.createElement('div');
    nut.className = 'btn btn-sm'; nut.textContent = 'Thẻ ghi nhớ ('+ds.length+')';
    nut.setAttribute('aria-expanded','false');
    vung.querySelector('.thanh-bai').append(nut);
    o.className = 'editorial-card the-nho no-print'; o.hidden = true;
    vung.querySelector('.video-bai').after(o);
    const khoa = t => JSON.stringify([id,t.hoi,t.dap]);
    let i = 0, lat = false, loc = 'tat', hien = ds;
    function ve() {
      const da = S.docBang(K);
      const thuoc = t => da[khoa(t)]?.thuoc;
      const d = ds.filter(thuoc).length, c = ds.filter(t => thuoc(t) === false).length;
      hien = ds.filter(t => loc === 'tat' || (loc === 'thuoc' ? thuoc(t) : thuoc(t) === false));
      i = hien.length ? (i+hien.length)%hien.length : 0;
      const t = hien[i];
      const chon = (k,chu) => '<button class="btn btn-sm" data-loc-the="' + k + '" aria-pressed="' + (k===loc) + '">' + chu + '</button>';
      o.innerHTML = '<div class="hang">' + chon('tat','Tất cả '+ds.length) + chon('chua','Chưa thuộc '+c) +
        chon('thuoc','Đã thuộc '+d) + '</div>' + (!t ? '<p class="nen-nho">Chưa có thẻ trong nhóm này.</p>' :
        '<button class="mat-the" data-the="lat" aria-pressed="' + lat + '"><small>Thẻ ' + (i+1) + '/' + hien.length +
        (lat ? ' · Đáp án' : ' · Bấm để lật') + '</small><span>' + D.trongDong(lat ? t.dap : t.hoi) + '</span></button>' +
        '<div class="hang"><button class="btn" data-the="truoc">← Trước</button>' +
        (lat ? '<button class="btn" data-the="chua">Chưa thuộc</button><button class="btn btn-primary" data-the="thuoc">Đã thuộc</button>' : '') +
        '<button class="btn" data-the="sau">Sau →</button></div>');
      H.veTex(o);
    }
    nut.onclick = () => { o.hidden = !o.hidden; nut.setAttribute('aria-expanded',!o.hidden); if (!o.hidden) ve(); };
    o.onclick = e => {
      const n = e.target.closest('button');
      if (!n) return;
      const k = n.dataset.the;
      lat = k === 'lat' && !lat;
      if (n.dataset.locThe) { loc = n.dataset.locThe; i = 0; }
      else if (k === 'truoc') i--;
      else if (k === 'sau') i++;
      else if (k === 'chua' || k === 'thuoc') {
        S.ghiBang(K,khoa(hien[i]),{thuoc:k==='thuoc'});
        DongHoHoc.ghiNgay();
        if (loc === 'tat' || loc === k) i++;
      }
      ve();
    };
  }
  window.GhiNho = { gan, lyThuyet, congThuc };
})();
