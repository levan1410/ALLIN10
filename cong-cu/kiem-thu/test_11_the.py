from chay import mo,bo_cuc,expect
from test_00_cu import sao_luu


def thu(p):
    mo(p,'#toan-12--nen-1','.video-bai')
    nut=p.get_by_role('button',name='Thẻ ghi nhớ',exact=False)
    nut.click()
    for k in ('thuoc','chua'):
        p.click('[data-the=lat]')
        expect(p.locator('.mat-the')).to_contain_text('Đáp án')
        p.click(f'[data-the={k}]')
    p.reload()
    nut.click()
    for k in ('thuoc','chua'):
        p.click(f'[data-loc-the={k}]')
        expect(p.locator('.mat-the')).to_contain_text('1/1')
    bo_cuc(p)
    mo(p,'#vat-li-12--bai-6','#danBai .dang[href="#vat-li-12--bai-6"]')
    nut.click()
    assert p.evaluate("GhiNho.congThuc({muc:[{loai:'baiHoc',noiDung:'$x=2$',congThuc:''}]}).length===1")
    assert len(sao_luu(p)['boSung']['ontap.the'])==2
