from chay import mo, bo_cuc, expect
import re


def thu(p):
    p.clock.set_fixed_time('2026-12-29T00:30:00+07:00')
    mo(p,'#hoc/tuan','.bao-tuan')
    expect(p.locator('.bao-tuan')).to_contain_text('Đã học 0 ngày')
    p.evaluate("""async()=>{
      const x=(await Hoc.danhMuc()).find(x=>x.ma==='toan-12'&&x.tt.de);
      x.ds.slice(0,9).forEach((b,i)=>x.tt.hoc[b.b.khoa]=Date.now()-Math.min(2,i%9===8?2:i%2)*86400000);
      x.tt.de[1]={daCham:true};
      localStorage.setItem('ontap.mon.toan-12',JSON.stringify(x.tt));
    }""")
    p.reload()
    expect(p.locator('.bao-tuan')).to_contain_text('Đã học 2 ngày · Hoàn thành 8 bài')
    assert p.locator('.bao-tuan ul li').count()==4
    assert p.locator('.on-yeu a').count()==3
    bo_cuc(p)
    p.evaluate('window.print=()=>window.daIn=true')
    p.click('.trang-hoc button')
    p.wait_for_function('window.daIn')
    assert len(re.findall(rb'/Type\s*/Page\b',p.pdf(format='A4')))==1
