from chay import mo, bo_cuc, expect


def thu(p):
    mo(p,'#toan-12','.lo-trinh')
    p.click('[href="#hoc/cong-thuc/toan-12"]')
    ds = p.locator('.bang-ct li:visible')
    p.wait_for_selector('.bang-ct .katex')
    mon = p.locator('.tim-bai select')
    cac_mon = mon.locator('option').evaluate_all('ds=>ds.map(o=>o.value)')
    assert len(cac_mon) >= 6
    n = 0
    for ma in cac_mon:
        mon.select_option(ma)
        p.wait_for_selector('.tim-bai a[href="#'+ma+'"]')
        bo_cuc(p)
        assert ds.count() > 0
        n += ds.count()
        if ma == 'tin-hoc-12':
            assert ds.locator('code').count()
            assert not ds.locator('input,iframe,script').count()
        p.emulate_media(media='print')
        assert not p.locator('[data-in-bang]').is_visible()
        assert p.pdf(format='A4').startswith(b'%PDF')
        p.emulate_media(media='screen')
    mon.select_option('toan-12')
    p.wait_for_selector('.tim-bai a[href="#toan-12"]')
    tong = ds.count()
    p.fill('.tim-bai input','dao ham')
    assert 0 < ds.count() < tong
    p.evaluate('window.print=()=>window.daIn=true')
    p.click('[data-in-bang]')
    p.wait_for_function('window.daIn')
    p.fill('.tim-bai input','__khong_the_tim__')
    expect(p.locator('[data-in-bang]')).to_be_disabled()
    p.fill('.tim-bai input','')
    assert ds.count() == tong
    bai = p.locator('.bang-ct h2 a').first
    href = bai.get_attribute('href')
    bai.click()
    p.wait_for_selector('#danBai .dang[href="'+href+'"]',state='attached')
    assert p.locator('.thanh-bai [href="#hoc/cong-thuc/toan-12"]').is_visible()
    return f'{len(cac_mon)} bản in / {n} mục'
