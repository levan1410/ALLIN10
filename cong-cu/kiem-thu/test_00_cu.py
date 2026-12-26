"""Các hành vi gốc C1–C10. Chỉ dùng hồ sơ tạm do Playwright tạo."""
import json
from chay import mo, nut, bo_cuc, expect, GOC


def sao_luu(p):
    mo(p, '', '.mon-grid')
    truoc = p.evaluate('Object.fromEntries(Object.entries(localStorage).filter(([k])=>k.startsWith("ontap.")))')
    with p.expect_download() as tai:
        p.click('#nutSaoLuu')
    tep = tai.value.path()
    ban = json.loads(tep.read_text(encoding='utf8'))
    p.evaluate('localStorage.clear()')
    p.set_input_files('#tepSaoLuu', tep)
    p.click('[data-sl="hoi-thay"]')
    p.click('[data-sl="thay"]')
    p.wait_for_selector('#hopSaoLuu.ok')
    sau = p.evaluate('Object.fromEntries(Object.entries(localStorage))')
    for k,v in truoc.items():
        assert k in sau, k
        if k.startswith('ontap.mon.'):
            assert p.evaluate('v=>SaoLuu.chuanMon(JSON.parse(v))',v) == json.loads(sau[k]),k
        elif k in ('ontap.nen','ontap.che-cong-thuc'):
            assert v == sau[k],k
        else:
            assert json.loads(v) == json.loads(sau[k]),k
    return ban


def thu(p):
    mo(p,'','.mon-grid')
    p.click('#themeToggleBtn')
    assert p.evaluate('document.body.classList.contains("dark")')
    p.click('[href="#toan-12"].mon-card')
    p.click('.nut-tiep')
    nut(p,'dahoc').click()
    expect(nut(p,'dahoc')).to_have_attribute('aria-pressed','true')
    p.reload()
    expect(nut(p,'dahoc')).to_have_attribute('aria-pressed','true')
    nut(p,'dahoc').click()
    expect(nut(p,'dahoc')).to_have_attribute('aria-pressed','false')
    nut(p,'sangbai').click()
    p.wait_for_url('**/#toan-12--bai-2')
    p.wait_for_selector('#danBai .da-hoc',state='attached')
    mo(p,'#toan-12--bai-5','.vi-du')
    p.click('.xem-giai summary')
    assert p.locator('.xem-giai[open]').count()
    p.keyboard.press('h')
    p.locator('.dang-che .ct-che').first.click()
    assert p.locator('.da-lat').count()==1
    nut(p,'che-lai').click()
    assert not p.locator('.da-lat').count()
    nut(p,'che').click()
    assert not p.locator('.dang-che').count()
    mo(p,'#toan-12--nen-1','#nen-cau-1')
    nut(p,'nen-toi').click()
    nut(p,'nen-buoc').click()
    assert p.locator('.nen-mot-buoc:visible').count()==1
    c = p.locator('#nen-cau-1')
    for i in (1,2):
        c.locator('[data-v=nen-goiy]').click()
        assert c.locator('.nen-goi-y').count() == i
    c.locator('[data-nen-go]').fill('1')
    c.locator('[data-v=nen-kiemtra]').click()
    assert c.locator('.nen-neu-sai').count()
    c.locator('[data-nen-go]').fill('-8')
    c.locator('[data-nen-go]').press('Enter')
    c.locator('.nen-bao.dung').wait_for()
    c.locator('[data-v=nen-giai]').click()
    assert c.locator('.nen-giai').count()
    nut(p,'nen-lamlai').click()
    expect(c.locator('[data-nen-go]')).to_have_value('')
    c.locator('[data-nen-go]').fill('-8')
    c.locator('[data-nen-go]').press('Enter')
    mo(p,'#lich-thi','.lt-dong')
    p.click('a.mon-card[href="#lich-thi--qda"]')
    p.locator('[data-viec]').first.check()
    p.reload()
    expect(p.locator('[data-viec]').first).to_be_checked()
    assert p.locator('.lt-nguon a[href^="https://"]').count()
    mo(p,'#vat-li-12--de-3','.exam-paper')
    p.click('[data-v=chedo][data-gt=mock]')
    p.click('[data-v=datlai]')
    assert p.locator('[data-giay]').first.inner_text()
    q=p.locator('#q-0-0')
    q.locator('.opt-gach').first.click()
    assert q.locator('.is-struck').count()
    q.locator('.opt-btn').first.click(button='right')
    assert not q.locator('.is-struck').count()
    q.hover()
    p.keyboard.press('a')
    expect(q.locator('.opt-btn').first).to_have_attribute('aria-pressed','true')
    assert not q.locator('.explain-box').count()
    p.locator('#q-1-0 .tf-btn').first.click()
    p.locator('#q-2-0 .sa-input').fill('1')
    p.click('#oNutCham [data-v=cham]')
    p.wait_for_selector('.score-big')
    assert p.locator('#banDo .wrong').count()
    assert p.locator('#nutIn').is_visible()
    bo_cuc(p)
    p.click('a[href$="--cau-sai"]')
    p.click('[data-v=locsai][data-loai=tn]')
    nut(p,'luyensai').click()
    p.wait_for_selector('#conSai')
    assert p.locator('.q-card').count()==18
    p.locator('[data-tu-go]').uncheck()
    p.locator('.opt-btn').first.click()
    assert p.locator('#q-0-0 .explain-box').count()
    p.locator('[data-tu-go]').check()
    p.click('[data-v=on-chedo][data-gt=mock]')
    p.click('#oNutCham [data-v=cham]')
    p.wait_for_selector('#scoreResultMount .score-banner')
    mo(p,'#vat-li-12--de-3','#examGrid10')
    nut(p,'lamlai').click()
    nut(p,'lamlai-khong').click()
    nut(p,'lamlai').click()
    nut(p,'lamlai-co').click()
    assert not p.locator('.score-big').count()
    p.click('[data-v=chedo][data-gt=practice]')
    p.keyboard.press(']')
    p.wait_for_url('**/#vat-li-12--de-4')
    mo(p,'#vat-li-12--meo','#oMeo')
    p.locator('.compare-btn').last.click()
    expect(p.locator('.compare-btn').last).to_have_attribute('aria-pressed','true')
    ban=sao_luu(p)
    cu={k:ban[k] for k in ('ungDung','mon','lichThi','cheCongThuc','nen')}
    cu['phienBan']=2
    def nap(x):
        p.set_input_files('#tepSaoLuu',dict(name='cu.json',mimeType='application/json',buffer=json.dumps(x).encode()))
    nap(cu)
    p.click('[data-sl=gop]')
    p.wait_for_selector('#hopSaoLuu.ok')
    assert p.evaluate("SaoLuu.goi(localStorage).mon") == cu['mon']
    nap({})
    p.wait_for_selector('#hopSaoLuu.loi')
    p.click('#themeToggleBtn')
    assert not p.evaluate('document.body.classList.contains("dark")')
    mo(p,'nap-de.html','#chonMon option')
    p.set_input_files('#chonFile',GOC/'mau/de-mau.txt')
    p.wait_for_selector('#xemTruoc .tl-o')
    p.locator('#hienDapAn').uncheck()
    assert not p.locator('.explain-box').count()
    with p.expect_download() as tai:
        nut(p,'tai').click()
    assert tai.value.path().stat().st_size
    p.fill('#oNhap','?')
    p.wait_for_selector('#ketQua .bao-loi')
    p.fill('#mTen','Môn thử')
    expect(p.locator('#monKetQua')).to_contain_text('mon-thu')
    assert p.locator('#monKetQua a[href^="https://github.com/"]').count()
    assert p.evaluate("NapDe.tuWord('<p><u>A.</u> x<sup>2</sup></p>').chu")=='*A. x^{2}'
