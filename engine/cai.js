(function () {
  'use strict';
  let loiMoi;
  window.addEventListener('beforeinstallprompt',e=>{
    e.preventDefault(); loiMoi=e;
    const nut=document.querySelector('[data-cai]');
    if (nut) nut.hidden=false;
  });
  async function tai(bao) {
    if (!navigator.serviceWorker?.controller || !navigator.onLine) throw Error();
    const goc = new URL('./',location.href).href;
    const kho = await caches.open('allin10:'+goc);
    const ds = new Set(['index.html','nap-de.html','manifest.webmanifest','engine/icon-192.png','engine/icon-512.png',
      'engine/katex/katex.min.js','engine/katex/mhchem.min.js','engine/katex/katex.min.css',
      'mau/mon-mau.txt','mau/nen-mau.txt','mau/de-mau.txt','mau/cam-nang-mau.txt','du-lieu/lich-thi.txt','du-lieu/ban-do.txt','du-lieu/dau-vao.txt']);
    for (const file of ['index.html','nap-de.html']) {
      const doc = new DOMParser().parseFromString(await (await fetch(file)).text(),'text/html');
      for (const n of doc.querySelectorAll('script[src],link[rel=stylesheet]')) ds.add(n.getAttribute('src')||n.getAttribute('href'));
    }
    for (const file of ['engine/phong/phong.css','engine/katex/katex.min.css']) {
      const css = await (await fetch(file)).text();
      for (const m of css.matchAll(/url\(["']?([^"')]+\.woff2)/g)) ds.add(file.slice(0,file.lastIndexOf('/')+1)+m[1]);
    }
    const web = await Kho.layWeb();
    for (const ma of web.web.mon) {
      bao.textContent='Đang tải bài và đề của '+ma+'…';
      const {mon,nen} = await Kho.layMon(ma);
      const cn = await Kho.layCamNang(ma,mon.fileCn);
      const hinh = new Set(cn ? DocDe.hinhCamNang(cn.muc) : []);
      for (const b of nen?.bai || []) HocNen.hinh(b).forEach(n=>hinh.add(n));
      for (const {de} of (await Kho.layCacDe(ma)).values()) if (de) DocDe.hinhTrongDe(de).forEach(n=>hinh.add(n));
      const meo = await Kho.layChu(Kho.goc(ma)+'meo-lam-de.txt',true);
      if (meo) DocDe.hinhCamNang(DocDe.docCamNang(meo).muc).forEach(n=>hinh.add(n));
      for (const n of hinh) if (!/[:]|^\//.test(n) && !n.includes('..')) ds.add(Kho.goc(ma)+'hinh/'+n);
      for (const f of [...mon.fileCn,...mon.fileNen]) await Kho.layChu(Kho.goc(ma)+f,true);
    }
    const hang=[...ds];
    await Promise.all(Array.from({length:5},async()=>{
      while (hang.length) {
        const f=hang.pop(), url=new URL(f,goc);
        if (!url.href.startsWith(goc)) throw Error();
        const res=await fetch(url);
        url.search='';
        if (!res.ok || !await kho.match(url)) throw Error();
        bao.textContent='Đang lưu trang, hình và phông chữ… '+(ds.size-hang.length)+'/'+ds.size;
      }
    }));
    if (!navigator.onLine || !await kho.match(goc+'du-lieu/trang-web.txt')) throw Error();
  }
  Hoc.trang.set('cai',async o=>{
    o.innerHTML='<div class="hom-dau"><h1>Học ngoại tuyến</h1></div><section class="editorial-card trang-cai">' +
      '<h2>1. Lưu bài trên máy</h2><p>Khi có mạng, tải bài, hình và đề trước. Tải lại sau khi có bài mới. Video và lớp online vẫn cần mạng.</p>' +
      '<button class="btn btn-primary" data-tai-bai>Tải để học ngoại tuyến</button><p role="status"></p>' +
      '<h2>2. Thêm vào màn hình chính</h2><p><strong>Đã học trên trình duyệt rồi thì sao lưu trước khi cài.</strong> Ứng dụng trên iPhone không lấy được tiến độ đang có trong Safari. Cài xong, mở ứng dụng rồi bấm Khôi phục ở cuối trang và chọn file vừa tải.</p><p>Android mở trình đơn Chrome, chọn Cài đặt ứng dụng hoặc Thêm vào màn hình chính. Trên iPhone mở Safari, bấm Chia sẻ rồi Thêm vào MH chính. Mở từ biểu tượng và tải bài trong ứng dụng vừa cài.</p>' +
      '<button class="btn" data-cai>Cài ứng dụng</button>' +
      '<h2>3. Giữ tiến độ không bị mất</h2><p data-giu></p></section>';
    o.querySelector('[data-giu]').textContent = (await SaoLuu.giuLau(false)
      ? 'Trình duyệt đã nhận giữ tiến độ, không tự xóa khi máy đầy.'
      : 'Trình duyệt chưa hứa giữ tiến độ lâu dài. Safari có thể xóa dữ liệu của trang sau bảy ngày không mở.') +
      ' Xóa dữ liệu duyệt web hoặc mất máy thì vẫn mất, nên mỗi tuần hãy bấm Sao lưu tiến độ ở cuối trang một lần.';
    const cai=o.querySelector('[data-cai]'), nut=o.querySelector('[data-tai-bai]'), bao=o.querySelector('[role=status]');
    cai.hidden=!loiMoi;
    cai.onclick=async()=>{await loiMoi.prompt(); loiMoi=null; cai.hidden=true;};
    nut.onclick=async()=>{
      nut.disabled=true;
      try { await tai(bao); bao.textContent='Đã tải xong. Có thể học ngoại tuyến.'; }
      catch { bao.textContent='Chưa tải đủ. Kiểm tra mạng, dung lượng máy và thử lại trên HTTPS.'; }
      finally { nut.disabled=false; }
    };
  });
})();
