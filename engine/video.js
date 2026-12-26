// Nguồn phát chỉ được tạo từ mã video đã kiểm tra. Không mở mạng khi liệt kê.
(function () {
  'use strict';
  const S = window.SaoLuu, D = window.DocDe, K = 'ontap.video';
  const khung = document.querySelector('.video-hoc'), phim = khung.querySelector('.phim');
  let dang = '', cuoi = 0, tocDo = 1, choTua = null;
  function dong() {
    phim.replaceChildren();
    dang = '';
    khung.hidden = true;
    khung.classList.remove('gon', 'chia');
    canKhung();
  }
  khung.querySelector('[data-dong-video]').onclick = dong;

  const YT = 'https://www.youtube-nocookie.com';
  function gui(noiDung) {
    phim.querySelector('iframe')?.contentWindow?.postMessage(JSON.stringify(noiDung),YT);
  }
  const lenh = (func,...args) => gui({ event:'command', func, args });
  function tua(t) {
    lenh('seekTo', t, true);
    lenh('playVideo');
  }
  window.addEventListener('message', e => {
    if (e.origin !== YT || !dang || e.source !== phim.querySelector('iframe')?.contentWindow) return;
    let m;
    try { m = JSON.parse(e.data); } catch { return; }
    if (m?.event === 'onReady' || m?.event === 'initialDelivery') {
      if (choTua !== null) { tua(choTua); choTua = null; }
      lenh('setPlaybackRate', tocDo);
    }
    const t = m?.info?.currentTime;
    if (cuoi && typeof t === 'number' && t >= cuoi && m.info.playerState !== 2) lenh('pauseVideo');
  });

  function phat(id, batDau, toc = 1) {
    const v = S.docBang(K)[id];
    if (!v) return;
    const { url, loai } = S.video(v.url);
    tocDo = toc;
    cuoi = v.den;
    choTua = batDau ?? null;
    if (loai === 'YouTube') {
      url.searchParams.set('enablejsapi','1');
      url.searchParams.set('origin',location.origin);
      url.searchParams.set('playsinline','1');
      if (batDau || v.tu) url.searchParams.set('start',batDau ?? v.tu);
      if (cuoi) url.searchParams.set('end',cuoi);
    }
    khung.querySelector('strong').textContent = v.ten;
    const frame = document.createElement('iframe');
    frame.title = v.ten;
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    if (loai === 'YouTube') frame.onload = () => {
      if (frame.isConnected) gui({ event:'listening', id:'allin10' });
    };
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

  const moc = t => Math.floor(t / 60) + ':' + String(t % 60).padStart(2,'0');
  function thoiGian(s) {
    const t = s.trim().replace(',','.');
    const m = t.match(/^(\d+):([0-5]?\d)$/);
    const n = m ? +m[1]*60 + +m[2] : /^\d+(\.\d+)?$/.test(t) ? Math.round(+t*60) : NaN;
    return n <= 604800 ? n : NaN;
  }
  function doan(v) {
    const yt = S.video(v.url).loai === 'YouTube';
    const input = (ten, nhan, gt) => '<label class="truong">' + nhan + '<input name="' + ten +
      '" value="' + gt + '" placeholder="0:00" maxlength="12"></label>';
    return '<details class="doan"><summary>Học theo đoạn · ' + moc(v.tu) + ' – ' + (v.den ? moc(v.den) : 'hết') +
      ' · ' + v.ghi.length + ' ghi chú</summary><p class="nen-nho">Nhập số phút hoặc phút:giây, ví dụ 2:15. ' +
      (yt ? 'Bấm thời gian của ghi chú để tua.' : 'Drive không hỗ trợ tua tự động. Em tự kéo đến mốc đã ghi.') + '</p>' +
      '<form class="hang" data-khoang>' + input('tu','Bắt đầu',moc(v.tu)) + input('den','Kết thúc',v.den ? moc(v.den) : '') +
      '<button class="btn btn-sm">Lưu đoạn</button></form>' +
      (yt ? '<label class="hang">Tốc độ YouTube<select data-toc><option value="1">1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option></select></label>' : '') +
      '<form class="hang" data-them-ghi>' + input('moc','Mốc thời gian','') +
      '<label class="truong">Ghi chú<input name="ghi" required maxlength="1000"></label>' +
      '<button class="btn btn-sm">Thêm ghi chú</button></form><p role="alert"></p>' +
      v.ghi.map((g,i) => '<div class="hang dong-ghi">' + (yt ? '<button class="btn btn-sm" type="button" data-tua="' + g.t + '">' + moc(g.t) + '</button>' : moc(g.t)) +
        '<span>' + D.thoat(g.chu) + '</span><button class="btn btn-sm" data-bo-ghi="' + i + '">Xóa ghi chú</button></div>').join('') + '</details>';
  }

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
    LopHoc.gan(o.querySelector('.thanh-bai'));
    const f = o.querySelector('form'), bao = f.querySelector('[role=alert]'), ds = o.querySelector('.ds-video');
    function ve(moId) {
      ds.innerHTML = Object.entries(S.docBang(K)).filter(([,v]) => v.bai === bai).map(([id,v]) =>
        '<div class="muc-video" data-id="' + D.thoatThuocTinh(id) + '"><div class="hang"><button class="btn btn-sm" data-phat>▷ ' +
        D.thoat(v.ten) + '</button><small>' + S.video(v.url).loai + '</small><button class="btn btn-sm" data-xoa>Xóa</button></div>' + doan(v) + '</div>').join('');
      for (const muc of ds.children) {
        if (muc.dataset.id === moId) muc.querySelector('details').open = true;
        if (muc.dataset.id === dang && muc.querySelector('[data-toc]')) muc.querySelector('[data-toc]').value = String(tocDo);
      }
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
    ds.onsubmit = e => {
      e.preventDefault();
      const form = e.target, muc = form.closest('[data-id]'), id = muc.dataset.id;
      const v = S.docBang(K)[id], loi = muc.querySelector('[role=alert]');
      if (!v) return;
      if (form.hasAttribute('data-khoang')) {
        v.tu = thoiGian(form.elements.tu.value || '0');
        v.den = form.elements.den.value ? thoiGian(form.elements.den.value) : 0;
        if (isNaN(v.tu) || isNaN(v.den) || (form.elements.den.value && v.den <= v.tu)) {
          loi.textContent = 'Kiểm tra mốc thời gian. Điểm kết thúc phải sau điểm bắt đầu.'; return;
        }
      } else {
        const t = thoiGian(form.elements.moc.value), chu = form.elements.ghi.value.trim();
        if (isNaN(t) || !chu) { loi.textContent = 'Nhập mốc và nội dung ghi chú.'; return; }
        v.ghi.push({ t, chu }); v.ghi.sort((a,b) => a.t - b.t);
      }
      if (!S.ghiBang(K,id,v)) { loi.textContent = 'Chưa lưu được.'; return; }
      if (dang === id && form.hasAttribute('data-khoang')) phat(id, undefined, tocDo);
      ve(id);
    };
    ds.onchange = e => {
      if (!e.target.matches('[data-toc]')) return;
      const id = e.target.closest('[data-id]').dataset.id;
      if (id === dang) { tocDo = +e.target.value; lenh('setPlaybackRate',tocDo); }
    };
    ds.onclick = e => {
      const n = e.target.closest('button');
      if (!n) return;
      const id = n.closest('[data-id]').dataset.id;
      const toc = +(n.closest('[data-id]').querySelector('[data-toc]')?.value || 1);
      if (n.hasAttribute('data-phat')) phat(id, undefined, toc);
      if (n.hasAttribute('data-tua')) {
        const t = +n.dataset.tua, v = S.docBang(K)[id];
        if (v.den && t >= v.den) {
          n.closest('details').querySelector('[role=alert]').textContent = 'Hãy bỏ hoặc tăng mốc kết thúc để xem ghi chú này.';
        } else if (dang === id) tua(t);
        else phat(id, t, toc);
      }
      if (n.hasAttribute('data-bo-ghi')) {
        const v = S.docBang(K)[id];
        v.ghi.splice(+n.dataset.boGhi,1);
        S.ghiBang(K,id,v); ve(id);
      }
      if (n.hasAttribute('data-xoa') && confirm('Xóa video đã lưu cho bài này?')) {
        if (dang === id) dong();
        S.ghiBang(K,id,null); ve();
      }
    };
    ve();
  }
  window.VideoHoc = { gan, dong };
})();
