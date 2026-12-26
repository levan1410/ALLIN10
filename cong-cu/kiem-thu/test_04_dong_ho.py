from datetime import datetime,timedelta,timezone
from chay import mo, nut, expect, bo_cuc
from test_00_cu import sao_luu


def thu(p):
    moc=datetime(2027,1,3,0,30,tzinfo=timezone(timedelta(hours=7)))  # Chủ nhật
    def toi(giay):
        p.clock.set_fixed_time(moc+timedelta(seconds=giay))
    toi(0)
    mo(p,'#toan-12--bai-1','#oBai')
    nut(p,'dahoc').click()
    p.click('#dongHoHoc summary')
    tuan=p.locator('#dongHoHoc [data-tuan]')
    expect(tuan).to_contain_text('1 ngày')
    gio=p.locator('[data-gio-hoc]')
    expect(gio).to_have_text('25:00')
    p.click('#chayHoc')
    toi(60)
    expect(gio).to_have_text('24:00')
    p.click('#chayHoc')
    toi(360)
    p.reload()
    p.click('#dongHoHoc summary')
    expect(gio).to_have_text('24:00')
    expect(p.locator('#chayHoc')).to_have_text('Tiếp tục')
    p.click('#chayHoc')
    toi(1800)
    expect(gio).to_have_text('05:00')
    expect(p.locator('#phaHoc')).to_contain_text('Nghỉ')
    expect(tuan).to_contain_text('1 ngày')
    bo_cuc(p)
    toi(2100)
    expect(gio).to_have_text('25:00')
    toi(86400)
    expect(tuan).to_contain_text('0 ngày')
    nut(p,'sangbai').click()
    p.wait_for_selector('#danBai a.dang[href="#toan-12--bai-2"]',state='attached')
    nut(p,'dahoc').click()
    ban=sao_luu(p)
    assert len(ban['boSung']['ontap.ngay-hoc'])==2
    assert 'ontap.dong-ho' in ban['boSung']
    expect(p.locator('#homNay [data-tuan]')).to_contain_text('1 ngày')
