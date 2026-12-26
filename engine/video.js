// Nguồn phát chỉ được tạo từ mã video đã kiểm tra. Không mở mạng khi liệt kê.
(function () {
  'use strict';
  const S = window.SaoLuu, D = window.DocDe, K = 'ontap.video';
  const khung = document.querySelector('.video-hoc'), phim = khung.querySelector('.phim');
  let dang = '';
  function dong() {
    phim.replaceChildren();
    dang = '';
    khung.hidden = true;
    khung.classList.remove('gon', 'chia');
    canKhung();
  }
  khung.querySelector('[data-dong-video]').onclick = dong;

  function phat(id) {
    const v = S.docBang(K)[id];
    if (!v) return;
    const { url } = S.video(v.url);
    khung.querySelector('strong').textContent = v.ten;
    const frame = document.createElement('iframe');
    frame.title = v.ten;
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = url.href;
    phim.replaceChildren(frame);
    dang = id;
    khung.hidden = false;
    khung.classList.remove('gon');
    canKhung();
  }
  // Giữ nguyên iframe ngoài #app khi đổi bài và chỉ đổi bố cục bằng CSS.
  const co = khung.querySelector('[data-co-video]'), chia = khung.querySelector('[data-chia-video]');
  const gon = khung.querySelector('[data-gon-video]'), tay = khung.querySelector('strong');
  const nho = matchMedia('(max-width: 900px)');
  let kich = 1, keo = null, viTri = null;
  function canKhung() {
    const nhoLai = khung.classList.contains('gon');
    const doi = khung.classList.contains('chia') && !nhoLai && !nho.matches;
    document.body.classList.toggle('chia-video', doi && !khung.hidden);
    document.body.classList.toggle('co-video', !khung.hidden);
    chia.textContent = doi ? 'Khung nổi' : 'Chia đôi';
    chia.setAttribute('aria-pressed',doi);
    co.hidden = doi || nhoLai;
    chia.hidden = nhoLai;
    gon.textContent = nhoLai ? 'Mở rộng' : 'Thu gọn';
    gon.setAttribute('aria-expanded',!nhoLai);
    khung.style.setProperty('--rong', [360,460,620][kich] + 'px');
    khung.style.left = khung.style.top = '';
    if (viTri && !nho.matches && !doi) datViTri(viTri.x, viTri.y);
    doCao();
  }
  function doCao() {
    document.body.style.setProperty('--dau', document.querySelector('.topbar').offsetHeight + 'px');
    document.body.style.setProperty('--ghim', nho.matches ? khung.offsetHeight + 'px' : '0px');
  }
  function datViTri(x, y) {
    viTri = { x: Math.max(0, Math.min(x, innerWidth - khung.offsetWidth)),
      y: Math.max(0, Math.min(y, innerHeight - khung.offsetHeight)) };
    khung.style.left = viTri.x + 'px';
    khung.style.top = viTri.y + 'px';
  }
  co.onclick = () => {
    kich = (kich + 1) % 3;
    co.textContent = 'Cỡ ' + (kich + 1);
    canKhung();
  };
  chia.onclick = () => { khung.classList.toggle('chia'); canKhung(); };
  gon.onclick = () => { khung.classList.toggle('gon'); canKhung(); };
  tay.onpointerdown = e => {
    if (e.button !== 0 || nho.matches || document.body.classList.contains('chia-video')) return;
    const r = khung.getBoundingClientRect();
    keo = { x: e.clientX - r.left, y: e.clientY - r.top };
    tay.setPointerCapture(e.pointerId);
  };
  tay.onpointermove = e => { if (keo) datViTri(e.clientX - keo.x, e.clientY - keo.y); };
  tay.onlostpointercapture = () => { keo = null; };
  const kichThuoc = new ResizeObserver(doCao);
  kichThuoc.observe(document.querySelector('.topbar'));
  kichThuoc.observe(khung);
  window.addEventListener('resize',canKhung);

  function gan(vung, bai) {
    const o = document.createElement('div');
    o.className = 'video-bai no-print';
    o.innerHTML = '<div class="hang thanh-bai"><button class="btn btn-sm" data-them-video>＋ Thêm video</button></div>' +
      '<form class="editorial-card" hidden><div class="hang">' +
      '<label class="truong">Tên video<input name="ten" required maxlength="120" autocomplete="off"></label>' +
      '<label class="truong">Link YouTube hoặc Google Drive<input name="url" required type="url" maxlength="4096" placeholder="https://" autocomplete="off"></label></div>' +
      '<p class="nen-nho">Chỉ lưu trên máy. Khi em bấm xem, trình phát sẽ kết nối tới YouTube hoặc Google Drive.</p>' +
      '<div class="hang"><button class="btn btn-primary">Lưu video</button><button type="button" class="btn" data-huy>Hủy</button><span role="alert"></span></div></form>' +
      '<div class="ds-video"></div>';
    vung.prepend(o);
    const f = o.querySelector('form'), bao = f.querySelector('[role=alert]'), ds = o.querySelector('.ds-video');
    function ve() {
      ds.innerHTML = Object.entries(S.docBang(K)).filter(([,v]) => v.bai === bai).map(([id,v]) =>
        '<div class="hang" data-id="' + D.thoatThuocTinh(id) + '"><button class="btn btn-sm" data-phat>▷ ' +
        D.thoat(v.ten) + '</button><small>' + S.video(v.url).loai + '</small><button class="btn btn-sm" data-xoa>Xóa</button></div>').join('');
    }
    o.querySelector('[data-them-video]').onclick = () => { f.hidden = false; f.elements.ten.focus(); };
    o.querySelector('[data-huy]').onclick = () => { f.hidden = true; bao.textContent = ''; f.reset(); };
    f.onsubmit = e => {
      e.preventDefault();
      const ten = f.elements.ten.value.trim(), url = f.elements.url.value.trim();
      if (!ten || !S.video(url)) { bao.textContent = 'Nhập tên và link video HTTPS của YouTube hoặc Drive.'; return; }
      if (/[?&#](pwd|password|token)=/i.test(url) && !confirm('Link có thể chứa mã riêng tư. Vẫn lưu trên máy?')) return;
      const id = Date.now() + '-' + Math.random().toString(36).slice(2);
      if (!S.ghiBang(K,id,{ bai, ten, url })) { bao.textContent = 'Không lưu được video.'; return; }
      f.reset(); f.hidden = true; bao.textContent = ''; ve();
    };
    ds.onclick = e => {
      const n = e.target.closest('button');
      if (!n) return;
      const id = n.closest('[data-id]').dataset.id;
      if (n.hasAttribute('data-phat')) phat(id);
      if (n.hasAttribute('data-xoa') && confirm('Xóa video đã lưu cho bài này?')) {
        if (dang === id) dong();
        S.ghiBang(K,id,null); ve();
      }
    };
    ve();
  }
  window.VideoHoc = { gan, dong };
})();
