from chay import mo,bo_cuc,expect


def thu(p):
    mo(p,'','.mon-grid')
    p.click('.tim-nut')
    def tim(chu):
        p.fill('.tim-bai input',chu)
        return p.locator('.ket-qua a').evaluate_all('xs=>xs.map(x=>x.hash)')
    ds=tim('Đạo hàm')
    assert ds and ds==tim('dao ham')==tim('ĐẠO HÀM')
    assert any(s.startswith('#toan-12--bai') for s in ds)
    for ma,q in [('toan-12','so am'),('vat-li-12','nhiet do'),('tin-hoc-12','trí tuệ nhân tạo'),('hoa-hoc-12','ester'),('ngu-van-12','đọc hiểu'),('v-act','ngu phap')]:
        p.select_option('.tim-bai select',ma)
        kq=tim(q)
        assert kq and all(s.startswith('#'+ma+'--') for s in kq)
        bo_cuc(p)
    p.locator('.ket-qua a').first.click()
    p.wait_for_selector('#oBai')
    assert p.url.endswith(kq[0])
    p.go_back()
    expect(p.locator('.tim-bai input')).to_have_value('ngu phap')
    assert not tim('<script>khongcotrongbai</script>')
