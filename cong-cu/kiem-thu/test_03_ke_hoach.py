from datetime import datetime,timedelta,timezone
from chay import mo, expect, bo_cuc
from test_00_cu import sao_luu


def thu(p):
    ngay=datetime(2027,6,6,0,30,tzinfo=timezone(timedelta(hours=7)))
    p.clock.set_fixed_time(ngay)
    mo(p,'#hoc/ke-hoach','.ke-hoach')
    p.select_option('[name=mon]','tin-hoc-12')
    p.select_option('[name=phut]','90')
    p.check('[name=nghi][value="0"]')
    p.click('.ke-hoach button')
    expect(p.locator('#lichHoc h2')).to_contain_text('Hôm nay nghỉ')
    assert p.locator('.buoi').count()==4
    assert p.locator('.buoi a[href^="#tin-hoc-12--bai"]').count()==35
    assert p.locator('.buoi').first.locator('a').count()==9
    bo_cuc(p)
    ban=sao_luu(p)
    assert ban['boSung']['ontap.ke-hoach']['em']['phut']==90
    expect(p.locator('.viec').first).to_have_attribute('href','#tin-hoc-12--bai-1')
    p.clock.set_fixed_time(ngay+timedelta(days=3))
    mo(p,'#hoc/ke-hoach','.ke-hoach')
    assert p.locator('.buoi').count()==2
    assert p.locator('.buoi').first.locator('a').count()==18
    p.locator('.buoi a').first.click()
    p.wait_for_selector('#oBai')
    assert p.url.endswith('#tin-hoc-12--bai-1')
    p.clock.set_fixed_time(ngay+timedelta(days=20))
    mo(p,'#hoc/ke-hoach','.ke-hoach')
    assert p.locator('.buoi').count()==6
    for n in range(1,7):
        p.check(f'[name=nghi][value="{n}"]')
    expect(p.locator('#lichHoc h2')).to_contain_text('chọn thêm ngày')
