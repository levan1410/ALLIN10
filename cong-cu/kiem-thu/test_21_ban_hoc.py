from chay import mo,bo_cuc,expect
from test_00_cu import sao_luu


def thu(p):
    mo(p,'','.ban-hoc')
    loc=p.locator('.loc-viec button')
    ten=p.locator('.viec-rieng input[name=ten]')
    loc.nth(1).click()
    ten.fill('<b>Ôn bài</b>')
    ten.press('Enter')
    assert not p.locator('.ds-viec b').count()
    p.click('.dong-viec [aria-label="Ưu tiên"]')
    loc.nth(0).click()
    assert not p.locator('.dong-viec').count()
    loc.nth(2).click()
    p.click('.dong-viec input')
    expect(p.locator('.dong-viec')).to_have_count(0)
    loc.nth(3).click()
    expect(p.locator('.dong-viec input')).to_be_checked()
    p.click('[data-bat]')
    expect(p.locator('#chayHoc')).to_have_text('Tạm dừng')
    p.reload()
    expect(p.locator('[data-bat]')).to_have_text('Tạm dừng')
    p.click('[data-dat]')
    expect(p.locator('.vong strong')).to_have_text('25:00')
    p.click('#themeToggleBtn')
    bo_cuc(p)
    assert len(sao_luu(p)['boSung']['ontap.viec'])==1
    loc.nth(3).click()
    p.once('dialog',lambda d:d.accept())
    p.click('[aria-label="Xóa việc"]')
    expect(p.locator('.dong-viec')).to_have_count(0)
