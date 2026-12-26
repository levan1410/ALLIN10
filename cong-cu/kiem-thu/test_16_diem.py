from chay import mo, bo_cuc, expect
from test_00_cu import sao_luu


def thu(p):
    mo(p,'#hoc/diem','.so-diem')
    assert not p.input_value('[name=moc]')
    p.fill('[name=diem]',str(10+1))
    p.click('.so-diem .btn-primary')
    expect(p.locator('.so-diem [role=status]')).to_contain_text('Nhập')
    for i in (2,1):
        p.fill('[name=ngay]',f'2025-02-0{i}')
        p.fill('[name=diem]',str(i)+',5')
        p.click('.so-diem .btn-primary')
    p.fill('[name=moc]',str(i+2))
    p.press('[name=moc]','Enter')
    assert p.locator('.do-thi [stroke-dasharray]').evaluate(
        "n=>n.getTotalLength()>0 && getComputedStyle(n).stroke!=='none' && n.getBoundingClientRect().width>0")
    assert p.locator('.do-thi circle[cx]').evaluate_all('a=>+a[0].getAttribute("cy")>+a[1].getAttribute("cy")')
    bo_cuc(p)
    p.select_option('.trang-hoc select',index=1)
    assert not p.locator('.do-thi').count()
    p.select_option('.trang-hoc select',index=0)
    p.click('[data-sua]')
    p.fill('[name=diem]',str(i*4))
    p.once('dialog',lambda d:d.accept())
    p.click('.so-diem .btn-primary')
    expect(p.locator('.tien-bo')).to_contain_text('Vượt mốc')
    assert len(sao_luu(p)['boSung']['ontap.diem'])==3
    p.click('[href="#hoc/diem"]')
    p.once('dialog',lambda d:d.accept())
    p.click('li [data-xoa]')
    expect(p.locator('.do-thi circle')).to_have_count(1)
    bo_cuc(p)
