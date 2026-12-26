(function(){
  'use strict';
  const K='ontap.viec';
  function gan(o){
    const nav=o.querySelector('nav'), viec=o.querySelector('.viec-hoc');
    const ban=document.createElement('div');
    ban.className='ban-hoc';
    ban.innerHTML='<div class="cot-hoc"><section class="viec-rieng editorial-card">' +
      '<div class="hang"><h2>Việc của em</h2><span class="dem-viec"></span></div>' +
      '<form><input name="ten" maxlength="160" autocomplete="off" aria-label="Việc mới" required placeholder="Thêm việc cần làm…"><button class="btn btn-primary">Thêm</button></form>' +
      '<div class="loc-viec" role="group" aria-label="Lọc việc"><button>Hôm nay</button><button>Ngày mai</button><button>Ưu tiên</button><button>Đã xong</button></div>' +
      '<div class="ds-viec"></div><small role="status"></small></section></div>' +
      '<aside class="phien-hoc editorial-card"><div class="vong"><div><small></small><strong></strong></div></div>' +
      '<div class="hang"><button class="btn btn-primary" data-bat></button><button class="btn" data-dat>Đặt lại</button></div></aside>';
    o.append(ban); ban.prepend(nav);
    nav.insertAdjacentHTML('afterbegin','<div class="eyebrow">Góc học tập</div>');
    ban.querySelector('.cot-hoc').prepend(viec);
    const mat=ban.querySelector('.phien-hoc');
    mat.append(nav.querySelector('.tuan'));
    mat.querySelector('[data-bat]').onclick=()=>document.getElementById('chayHoc').click();
    mat.querySelector('[data-dat]').onclick=()=>document.getElementById('datHoc').click();
    DongHoHoc.ve();
    const v=ban.querySelector('.viec-rieng'), form=v.querySelector('form'), input=form.elements.ten;
    const ds=v.querySelector('.ds-viec'), loc=[...v.querySelectorAll('.loc-viec button')];
    const ngay=n=>DongHoHoc.maNgay(new Date(Hoc.congNgay(Date.now(),n)));
    let nhom=0;
    function ve(){
      const all=Object.entries(SaoLuu.docBang(K)), nay=ngay(0), mai=ngay(1);
      const hien=all.filter(([,x])=>nhom===3?x.xong:!x.xong&&(nhom===2?x.uuTien:nhom===1?x.ngay===mai:x.ngay<=nay));
      hien.sort((a,b)=>Number(b[1].uuTien)-Number(a[1].uuTien)||b[1].luc-a[1].luc);
      loc.forEach((n,i)=>n.setAttribute('aria-pressed',i===nhom));
      form.hidden=nhom===3;
      v.querySelector('.dem-viec').textContent=hien.length+' việc';
      ds.replaceChildren();
      for(const [id,x] of hien){
        const el=document.createElement('div');
        el.className='dong-viec';
        el.innerHTML='<label><input type="checkbox"><span></span></label><button aria-label="Ưu tiên" aria-pressed="'+x.uuTien+'">'+(x.uuTien?'★':'☆')+'</button><button aria-label="Xóa việc">×</button>';
        el.querySelector('span').textContent=x.ten;
        const check=el.querySelector('input');
        check.checked=x.xong;
        check.onchange=()=>luu(id,{...x,xong:check.checked});
        const [sao,xoa]=el.querySelectorAll('button');
        sao.onclick=()=>luu(id,{...x,uuTien:!x.uuTien});
        xoa.onclick=()=>{if(confirm('Xóa việc này?')) luu(id,null);};
        ds.append(el);
      }
      if(!hien.length) ds.textContent=['Chưa có việc riêng cho hôm nay.','Chưa lên lịch cho ngày mai.','Bấm ngôi sao để ưu tiên một việc.','Các việc đã hoàn thành sẽ hiện ở đây.'][nhom];
    }
    function luu(id,x){
      const ok=SaoLuu.ghiBang(K,id,x);
      v.querySelector('[role=status]').textContent=ok?'':'Không lưu được trên máy.';
      ve(); return ok;
    }
    loc.forEach((n,i)=>n.onclick=()=>{nhom=i;ve();});
    form.onsubmit=e=>{
      e.preventDefault();
      const ten=input.value.trim();
      if(ten && luu(Date.now()+'-'+Math.random().toString(36).slice(2),{ten,ngay:ngay(nhom===1?1:0),uuTien:nhom===2,xong:false})) input.value='';
    };
    ve();
  }
  window.BanHoc={gan};
})();
