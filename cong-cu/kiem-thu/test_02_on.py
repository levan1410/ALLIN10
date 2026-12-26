from datetime import datetime, timedelta, timezone
from chay import mo, nut, expect, bo_cuc
from test_00_cu import sao_luu


def thu(p):
    ngay = datetime(2027,1,1,0,30,tzinfo=timezone(timedelta(hours=7)))
    def toi(n):
        p.clock.set_fixed_time(ngay+timedelta(days=n))
        mo(p,'','#homNay .viec')
    toi(0)
    assert p.evaluate('new Date().getHours()')==0
    p.locator('.viec').first.click()
    nut(p,'dahoc').click()
    expect(p.locator('.nhac-on')).to_contain_text('3/1/2027')
    on = p.locator('.viec').filter(has_text='Đến lúc ôn')
    toi(1)
    expect(on).to_have_count(0)
    for n,m in [(2,7),(7,21),(21,0)]:
        toi(n)
        on.click()
        expect(p.locator('.nhac-on')).to_contain_text('mốc '+str(n))
        bo_cuc(p)
        p.click('[data-nho="1"]')
        expect(p.locator('.nhac-on')).to_contain_text('Mốc '+str(m) if m else 'đủ ba mốc')
    toi(22)
    expect(on).to_have_count(0)
    mo(p,'#toan-12--nen-1','.nhac-on')
    p.click('[data-nho="0"]')
    expect(p.locator('.nhac-on')).to_contain_text('25/1/2027')
    ban=sao_luu(p)
    assert ban['boSung']['ontap.on-lai']
    toi(24)
    on.click()
    p.click('[data-nho="0"]')
    expect(p.locator('.nhac-on')).to_contain_text('27/1/2027')
    nut(p,'dahoc').click()
    expect(p.locator('.nhac-on')).to_have_count(0)
    # Đưa dữ liệu v2 trực tiếp vào hồ sơ trình duyệt rồi tải lại bản mới.
    p.evaluate("""mon => {
      localStorage.clear();
      for (const [k,v] of Object.entries(mon)) localStorage.setItem('ontap.mon.'+k,JSON.stringify(v));
      localStorage.setItem('ontap.nen','dark');
      localStorage.setItem('ontap.che-cong-thuc','1');
      localStorage.setItem('ontap.lich-thi', JSON.stringify({viec:{cu:1}}));
    }""",ban['mon'])
    p.reload()
    expect(nut(p,'dahoc')).to_have_attribute('aria-pressed','true')
    assert p.evaluate('SaoLuu.goi(localStorage).mon') == ban['mon']
    assert p.evaluate("HienThi.docNen() && LichThi.docTich().cu && localStorage.getItem(SaoLuu.CHE)==='1'")
