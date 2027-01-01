// Đếm một lần cho mỗi câu đã chấm. Kết quả luyện lại được ưu tiên đến lần làm đề sau.
(function () {
  'use strict';
  const D = DocDe, S = SaoLuu, K = Kho, LAI = 'ontap.luyen-lai';
  const loai = {tn:'Trắc nghiệm',ds:'Đúng / sai',tln:'Trả lời ngắn',tl:'Tự luận'};
  function luyen(ma,key,dung) {
    const id = ma + '/' + key;
    if (dung === undefined && !S.docBang(LAI)[id]) return;
    S.ghiBang(LAI,id,dung === undefined ? null : { dung });
  }
  // Nhãn lộ trình thay vì vị trí trong mảng, để thêm bài không làm lệch liên kết.
  const toan = [
    [/ràng buộc|tuyến tính hai biến/,'8.2'], [/độc lập.*sản phẩm|nhị thức/,'8.1'],
    [/hộp i|bayes|toàn phần/,'7.2'], [/xác suất/,'7.1'],
    [/uav|radar/,'6.4',/chuyển động/], [/hình chóp|tứ diện/,'6.4',/tọa độ hóa/],
    [/điểm .*thay đổi trên mặt phẳng/,'6.4',/cực trị/],
    [/mặt cầu/,'6.3'], [/đường thẳng/,'6.2'], [/mặt phẳng/,'6.1'],
    [/oxyz/,'3.2'], [/vectơ|véc tơ/,'3.1'],
    [/tứ phân vị|khoảng biến thiên/,'4.2'], [/phương sai|độ lệch chuẩn/,'4.3'], [/ghép nhóm/,'4.1'],
    [/nguyên hàm/,'5.1'], [/diện tích|thiết diện|thể tích/,'5.3'], [/đạo hàm liên tục.*f'/,'5.4'],
    [/quãng đường|tốc độ lưu trữ|tích phân/,'5.2'],
    [/chi phí|lợi nhuận/,'2.4'], [/đồng biến|nghịch biến|đơn điệu/,'2.1.1'],
    [/cực trị|cực đại|cực tiểu/,'2.1.2'], [/tiệm cận|khảo sát/,'2.3'],
    [/lớn nhất|nhỏ nhất/,'2.2']
  ];
  const li = [
    [/khinh khí cầu/,'2.7'], [/thủy ngân|thuỷ ngân/,'2.6'],
    [/bơm|lốp|xả khí/,'2.5'], [/chu trình|nội năng|thực hiện công/,'2.4'],
    [/động năng|tốc độ căn|bình phương.*tốc độ|áp suất.*phân tử/,'2.3'],
    [/đẳng|thể tích|áp suất|bình|pit.tông|xi.lanh|trạng thái/,'2.2'],
    [/cân bằng nhiệt|pha nước|nhiệt lượng kế|trộn|rót/,'1.8'],
    [/đo nhiệt dung/,'1.5'], [/đo nhiệt nóng chảy/,'1.6'], [/đo nhiệt h[oó]a hơi/,'1.7'],
    [/nội năng|nhiệt động lực|thực hiện công/,'1.3'],
    [/nhiệt lượng|riêng|đun|công suất|nhiệt dung/,'1.4'],
    [/nhiệt giai|thang đo|fahrenheit|kelvin|nhiệt kế|nhiệt độ/,'1.2']
  ];
  const soChuong = ['','i','ii','iii','iv','v','vi','vii','viii'];
  function timBai(ds,c) {
    const s = (c.tieuDe + ' ' + c.de).toLowerCase(), ma = ds[0].ma, duoi = x => x.b.nhan.split(' · ').at(-1);
    // Câu ghi sẵn bài cần ôn, ví dụ [Bài 1.2c | Hiểu], thì khỏi đoán theo từ khóa.
    const ghi = c.the.map(t => t.match(/^bài (\S+)$/iu)?.[1]).find(Boolean);
    const san = ghi && ds.find(x => !x.goc && duoi(x) === ghi);
    if (san) return san;
    const nhan = c.the.join(' ').toLowerCase().match(/chương\s+([ivx]+|\d+)/)?.[1];
    const n = Number(nhan) || soChuong.indexOf(nhan);
    const trung = n > 0 ? ds.filter(x => {
      const chuong = x.chuong?.nhan.toLowerCase();
      return chuong === 'chương '+n || chuong === 'chương '+soChuong[n];
    }) : [];
    const nhom = trung.length ? trung : ds;
    for (const [dau,k,them] of (ma === 'toan-12' ? toan : ma === 'vat-li-12' ? li : [])) {
      if (!dau.test(s)) continue;
      const x = nhom.find(x => duoi(x) === k && (!them || them.test(x.b.tieuDe.toLowerCase())));
      if (x) return x;
    }
    if (ma === 'vat-li-12' && trung.length && [1,2].includes(n)) return nhom[0];
    const tu = new Set((c.the.join(' ') + ' ' + s).toLowerCase().match(/[\p{L}]{3,}/gu));
    let max = 0, bai = null;
    for (const x of nhom) {
      const diem = (x.b.tieuDe.toLowerCase().match(/[\p{L}]{3,}/gu) || []).filter(t => tu.has(t)).length;
      if (diem > max) { max = diem; bai = x; }
    }
    return bai || trung[0] || null;
  }

  async function tongHop(ds) {
    const nhanh = S.docBang('ontap.nhanh'), lai = S.docBang(LAI);
    const ten = new Map(ds.map(x => [x.ma,x.ten])), dem = [];
    let thieu = 0;
    const them = (ma,x,dang,dung) => dem.push({ma,mon:ten.get(ma),x,dang,dung,
      chuong:x ? [x.goc ? x.ten : ten.get(ma),x.chuong?.nhan,x.chuong?.tieuDe].filter(Boolean).join(' · ') :
        ten.get(ma)+' · Chưa xác định chương'});
    for (const {ma,goc,tt,ds:bai} of ds) {
      for (const x of bai) {
        if (x.goc) {
          for (const c of x.b.cau) {
            const kq = tt.lam[x.b.khoa]?.[c.so]?.kq;
            if (kq === 'dung' || kq === 'sai') them(ma,x,'Luyện từ gốc',kq === 'dung');
          }
        }
        const cu = nhanh[x.id], cau = x.b.muc?.find(m => m.loai === 'nhanh')?.cau;
        if (cu && cau && cu.de === JSON.stringify(cau.map(c=>[c.de,c.luaChon,c.dung]))) {
          cau.forEach((c,i) => { if (cu.chon[i] >= 0) them(ma,x,'Câu hỏi nhanh',cu.chon[i] === c.dung); });
        }
      }
      if (!tt.de) continue;
      const soDe = new Set([
        ...Object.keys(tt.de).filter(k => tt.de[k].daCham || Object.keys(tt.de[k].mo).length),
        ...Object.keys(tt.sai).map(k => k.split('-')[0]),
        ...Object.keys(lai).filter(k => k.startsWith(ma+'/') && /^\d{1,4}-\d+-\d+$/.test(k.split('/')[1]))
          .map(k => k.split('/')[1].split('-')[0])
      ]);
      await Promise.all([...soDe].map(async so => {
        const t = tt.de[so];
        let de;
        try {
          const chu = await K.layChu(K.goc(ma)+'de/'+K.tenDe(+so),true);
          if (chu) de = D.docDe(chu).de;
        } catch { /* báo thiếu bên dưới */ }
        if (!de) { thieu++; return; }
        de.phan.forEach((p,pi) => p.cau.forEach((c,ci) => {
          const key = [so,pi,ci].join('-'), cu = lai[ma+'/'+key];
          const da = t?.daCham || t?.mo[pi]?.[ci], v = t?.tl[pi]?.[ci];
          if ((!cu && !da && !tt.sai[key]) || (p.loai === 'tl' && !v?.diem?.trim())) return;
          const dung = cu ? cu.dung : !!da && D.chamCau(p,c,v).dung;
          them(ma,timBai(bai,c),loai[p.loai],dung);
        }));
      }));
    }
    return {dem,thieu};
  }
  function nhom(ds,khoa) {
    const m = new Map();
    for (const d of ds) {
      const k = khoa(d);
      if (!m.has(k)) m.set(k,{k,dung:0,sai:0,mon:d.mon,x:d.x});
      m.get(k)[d.dung?'dung':'sai']++;
    }
    return [...m.values()].sort((a,b) => a.k.localeCompare(b.k,'vi',{numeric:true}));
  }
  function yeu(ds) {
    return nhom(ds.filter(d=>d.x),d=>d.x.id).filter(x=>x.sai)
      .sort((a,b)=>b.sai*a.dung-a.sai*b.dung || b.sai-a.sai).slice(0,3);
  }
  function canOn(ds) {
    const cac = yeu(ds);
    return cac.length ? '<ol class="on-yeu">' + cac.map(({x,mon,dung,sai}) =>
      '<li><a href="' + x.href + '">' + D.thoat(mon) + ' · ' + HienThi.tenBai(x.b) +
      '</a> <span>Sai ' + sai + '/' + (dung+sai) + ' câu</span></li>').join('') + '</ol>' :
      '<p>' + (ds.some(d=>!d.dung) ? 'Chưa xác định được bài tương ứng.' : ds.length ?
        'Các câu đã chấm đều đúng.' : 'Làm bài rồi kiểm tra đáp án để biết nên ôn gì.') + '</p>';
  }
  function bang(ds,k,ten) {
    return '<section class="editorial-card bang-dung" data-nhom="'+k+'"><h2>' + ten + '</h2>' +
      '<table><thead><tr><th scope="col">Nhóm</th><th scope="col">Đúng</th><th scope="col">Sai</th></tr></thead><tbody>' +
      nhom(ds,d=>d[k]).map(x => '<tr><th scope="row">' + D.trongDong(x.k) + '</th><td>' + x.dung +
        '</td><td>' + x.sai + '</td></tr>').join('') + '</tbody></table></section>';
  }
  Hoc.trang.set('thong-ke', async o => {
    const ds = await Hoc.danhMuc(), {dem,thieu} = await tongHop(ds);
    const mon = new Map(ds.map(x => [x.ma,x.ten]));
    o.innerHTML = '<div class="hom-dau"><h1>Thống kê</h1><label class="truong">Môn<select><option value="">Tất cả các môn</option>' +
      [...mon].map(([ma,t]) => '<option value="'+ma+'">'+D.thoat(t)+'</option>').join('') + '</select></label></div>' +
      '<p class="nen-nho">Mỗi câu tính một lần theo kết quả đã chấm gần nhất còn trên máy. Câu bỏ trống khi nộp tính sai. Câu đúng / sai cần đúng đủ các ý.</p>' +
      (thieu ? '<p>Chưa tải được '+thieu+' đề. Thử lại khi có mạng.</p>' : '') + '<div class="kq-hoc"></div>';
    const chon = o.querySelector('select');
    function ve() {
      const cac = dem.filter(d=>!chon.value || d.ma===chon.value);
      o.querySelector('.kq-hoc').innerHTML = '<section class="editorial-card"><h2>Ưu tiên học lại</h2>' + canOn(cac) + '</section>' +
        (cac.length ? bang(cac,'mon','Theo môn') + bang(cac,'chuong','Theo chương') + bang(cac,'dang','Theo dạng bài') : '');
      HienThi.veTex(o);
    }
    chon.onchange = ve;
    ve();
  });
  Hoc.trang.set('tuan',async o=>{
    const ds = await Hoc.danhMuc(), {dem,thieu} = await tongHop(ds);
    const nay = Hoc.ngay(), dau = Hoc.congNgay(nay,-((nay.getDay()+6)%7));
    const xong = ds.flatMap(x=>x.ds).filter(x=>x.luc>=dau && x.luc<=Date.now());
    const mon = new Map();
    for (const x of xong) mon.set(x.ten,(mon.get(x.ten)||0)+1);
    const ngay = n => new Date(n).toLocaleDateString('vi-VN');
    o.innerHTML = '<div class="hom-dau"><h1>Báo cáo tuần</h1><button class="btn btn-primary no-print">In báo cáo</button></div>' +
      '<article class="editorial-card bao-tuan"><p class="eyebrow">'+ngay(dau)+' – '+ngay(nay)+'</p>' +
      '<h2>Đã học '+DongHoHoc.tuan()+' ngày · Hoàn thành '+xong.length+' bài</h2>' +
      '<p>'+[...mon].map(([m,n])=>D.thoat(m)+' ('+n+')').join(' · ')+'</p>' +
      '<ul>'+xong.sort((a,b)=>b.luc-a.luc).slice(0,4).map(x=>'<li><a href="'+x.href+'">'+HienThi.tenBai(x.b)+'</a></li>').join('')+'</ul>' +
      (xong.length>4?'<p>Và '+(xong.length-4)+' bài khác.</p>':'') +
      '<h2>Chỗ còn yếu</h2><p class="nen-nho">Theo kết quả gần nhất còn lưu, kể cả các tuần trước.</p>' +
      canOn(dem) + (thieu?'<p>Thiếu dữ liệu của '+thieu+' đề.</p>':'') + '</article>';
    o.querySelector('button').onclick = async () => { await HienThi.veTex(o); await document.fonts.ready; window.print(); };
  });
  window.ThongKeHoc = { tongHop, canOn, luyen };
})();
