from chay import mo,expect,bo_cuc
from test_00_cu import sao_luu


def them(p,ten,duoi):
    p.fill('form [name=ten]',ten)
    p.fill('form [name=url]','https://example.invalid/'+duoi)
    p.click('form .btn-primary')


def thu(p):
    mo(p,'#hoc/lop','.lop-ds')
    them(p,'Thứ nhất','a')
    them(p,'Thứ hai','b')
    p.locator('[data-lop=len]').last.click()
    ten=p.locator('.lop-ds h2')
    expect(ten.first).to_have_text('Thứ hai')
    p.locator('[data-lop=sua]').first.click()
    them(p,'Thay đổi','c')
    p.reload()
    expect(ten.first).to_have_text('Thay đổi')
    assert not p.locator('iframe, input[type=password]').count()
    bo_cuc(p)
    p.once('dialog',lambda d:d.accept())
    p.locator('[data-lop=xoa]').last.click()
    expect(ten).to_have_count(1)
    assert len(sao_luu(p)['boSung']['ontap.lop'])==1
    p.context.route('https://example.invalid/**',lambda r:r.fulfill(content_type='text/html',body='<p>OK</p>'))
    mo(p,'#toan-12--bai-4','.lop-nhanh')
    with p.context.expect_page() as popup:
        p.click('.lop-nhanh button')
    q=popup.value
    q.wait_for_selector('p')
    assert q.url=='https://example.invalid/c' and q.evaluate('!window.opener')
    q.close()
    assert not p.locator('iframe').count()
    bo_cuc(p)
