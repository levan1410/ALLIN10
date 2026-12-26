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
