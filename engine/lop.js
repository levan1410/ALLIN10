// Mọi trang lớp học đều mở riêng, tuyệt đối không đặt trong iframe.
(function () {
  'use strict';
  const S = window.SaoLuu, K = 'ontap.lop', { thoat, thoatThuocTinh: tt } = window.DocDe;
  const ds = () => Object.entries(S.docBang(K)).sort((a,b) => a[1].thuTu - b[1].thuTu);
  const mo = id => {
    const url = S.https(S.docBang(K)[id]?.url);
    if (!url) return;
    const w = Math.min(screen.availWidth, Math.max(360, Math.round(screen.availWidth * .43)));
    const left = (screen.availLeft || 0) + screen.availWidth - w;
    const h = Math.max(420,screen.availHeight - 60);
    window.open(url.href,'_blank','popup,noopener,noreferrer,width=' + w + ',height=' + h + ',left=' + left + ',top=' + (screen.availTop || 0));
  };
  function gan(o) {
    const a = document.createElement('a');
    a.href = '#hoc/lop'; a.className = 'btn btn-sm'; a.textContent = 'Lớp học online';
    o.append(a);
    const lop = ds();
    if (!lop.length) return;
    const n = document.createElement('div');
    n.className = 'hang lop-nhanh';
    n.innerHTML = '<select aria-label="Chọn lớp">' + lop.map(([id,x]) =>
      '<option value="' + tt(id) + '">' + thoat(x.ten) + '</option>').join('') +
      '</select><button class="btn btn-sm">Mở cạnh bài học</button>';
    n.querySelector('button').onclick = () => mo(n.querySelector('select').value);
    o.append(n);
  }

  Hoc.trang.set('lop', o => {
    o.innerHTML = '<div class="hom-dau"><h1>Lớp học online</h1><a href="#">Về trang chủ</a></div>' +
      '<form class="editorial-card"><div class="hang"><label class="truong">Tên trang học<input required maxlength="120" name="ten" autocomplete="off"></label>' +
      '<label class="truong">Đường dẫn HTTPS<input name="url" type="url" required maxlength="4096" placeholder="https://" autocomplete="off"></label></div>' +
      '<p class="nen-nho">Em đăng nhập trực tiếp trên trang học. Không ghi mật khẩu ở đây. Đường dẫn chỉ lưu trên máy và trong file sao lưu.</p>' +
      '<div class="hang"><button class="btn btn-primary">Thêm lớp</button><button type="button" class="btn" hidden>Hủy</button><span role="status"></span></div></form>' +
      '<p class="nen-nho">Cửa sổ mở ở bên phải nếu trình duyệt cho phép. Trên điện thoại, lớp có thể mở ở tab mới.</p>' +
      '<ol class="lop-ds"></ol>';
    const f = o.querySelector('form'), bao = f.querySelector('[role=status]'), danhSach = o.querySelector('ol');
    let sua = '';
    const huy = f.querySelector('[type=button]'), luu = f.querySelector('button');
    const nut = (k, t, khoa) => '<button class="btn btn-sm" data-lop="' + k + '"' + (khoa ? ' disabled' : '') + '>' + t + '</button>';
    function ve() {
      const lop = ds();
      danhSach.innerHTML = lop.map(([id,x],i) =>
        '<li class="editorial-card" data-id="' + tt(id) + '"><h2>' + thoat(x.ten) + '</h2><span class="che-chu">' +
        thoat(S.https(x.url).hostname) + '</span><div class="hang">' + nut('mo','Mở cạnh bài học') + nut('sua','Sửa') +
        nut('len','Lên',!i) + nut('xuong','Xuống',i===lop.length-1) + nut('xoa','Xóa') + '</div></li>').join('');
    }
    function xong() {
      sua = ''; f.reset(); huy.hidden = true; luu.textContent = 'Thêm lớp'; bao.textContent = ''; ve();
    }
    huy.onclick = xong;
    f.onsubmit = e => {
      e.preventDefault();
      const ten = f.elements.ten.value.trim(), url = f.elements.url.value.trim();
      if (!ten || !S.https(url)) { bao.textContent = 'Điền tên và đường dẫn HTTPS hợp lệ.'; return; }
      if (/[?&#](pwd|password|token)=/i.test(url) && !confirm('Link có thể chứa mã riêng tư. Vẫn lưu trên máy?')) return;
      const id = sua || Date.now() + '-' + Math.random().toString(36).slice(2);
      const thuTu = S.docBang(K)[id]?.thuTu ?? (ds().at(-1)?.[1].thuTu ?? -1)+1;
      if (!S.ghiBang(K,id,{ten,url,thuTu})) { bao.textContent = 'Không lưu được.'; return; }
      xong(); bao.textContent = 'Đã lưu trên máy.';
    };
    danhSach.onclick = e => {
      const n = e.target.closest('[data-lop]');
      if (!n || n.disabled) return;
      const id = n.closest('li').dataset.id, k = n.dataset.lop, x = S.docBang(K)[id];
      if (!x) { xong(); return; }
      if (k === 'mo') mo(id);
      else if (k === 'sua') {
        sua = id; f.elements.ten.value = x.ten; f.elements.url.value = x.url;
        huy.hidden = false; luu.textContent = 'Lưu thay đổi'; bao.textContent = ''; f.elements.ten.focus();
      } else if (k === 'xoa') {
        if (confirm('Xóa trang học này khỏi danh sách?')) {
          if (!S.ghiBang(K,id,null)) { bao.textContent = 'Không xóa được.'; return; }
          if (id === sua) xong(); else ve();
        }
      } else {
        const ids = ds().map(([key]) => key);
        const i = ids.indexOf(id), j = i + (k === 'len' ? -1 : 1);
        if (j < 0 || j >= ids.length) return;
        [ids[i],ids[j]] = [ids[j],ids[i]];
        if (S.sapXep(K,ids)) ve(); else bao.textContent = 'Không đổi được thứ tự.';
      }
    };
    ve();
  });
  window.LopHoc = { gan };
})();
