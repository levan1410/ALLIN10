from chay import mo, bo_cuc, expect
from test_00_cu import sao_luu


def chon(p):
    return p.evaluate("""() => {
      const cay = document.createTreeWalker(document.getElementById('oBai'),NodeFilter.SHOW_TEXT);
      while (cay.nextNode()) {
        const n = cay.currentNode;
        if (!n.parentElement.closest('.guide-text') || n.parentElement.closest('.tex') || n.data.trim().length < 12) continue;
        const r = new Range();
        r.setStart(n,0); r.setEnd(n,12);
        getSelection().removeAllRanges(); getSelection().addRange(r);
        return r.toString();
      }
    }""")


def thu(p):
    mo(p,'#toan-12--nen-1','[data-ghi-bai]')
    mau = chon(p)
    assert mau
    p.click('[data-to]')
    p.reload()
    to = p.locator('mark[data-ghi]')
    expect(to).to_have_count(1)
    assert to.text_content() == mau
    to.click()
    ghi = '<strong>Kiểm tra dấu</strong>'
    p.fill('.ghi-bai textarea',ghi)
    p.click('.ghi-bai form .btn-primary')
    assert p.locator('.da-ghi p').inner_text()==ghi
    assert not p.locator('.da-ghi p strong').count()
    bo_cuc(p)
    mo(p,'#toan-12--bai-3','#danBai .dang[href="#toan-12--bai-3"]')
    assert not to.count()
    assert chon(p)
    p.click('[data-them]')
    p.fill('.ghi-bai textarea','Chú ý')
    p.click('.ghi-bai form .btn-primary')
    assert to.count()==1
    mo(p,'#vat-li-12--bai-6','#danBai .dang[href="#vat-li-12--bai-6"]')
    p.click('[data-ghi-bai]')
    p.fill('.ghi-bai textarea','Đơn vị')
    p.click('.ghi-bai form .btn-primary')
    assert len(sao_luu(p)['boSung']['ontap.ghi-chu'])==3
    p.reload()
    p.click('a[href="#hoc/ghi"]')
    expect(p.locator('.da-ghi h2')).to_have_count(2)
    expect(p.locator('[data-mo-ghi]')).to_have_count(3)
    bo_cuc(p)
    p.click('[data-mo-ghi][href="#toan-12--nen-1"]')
    to.click()
    expect(p.locator('.ghi-bai textarea')).to_have_value(ghi)
    p.once('dialog', lambda d:d.accept())
    p.click('.da-ghi [data-xoa]')
    assert not to.count()
    assert len(p.evaluate("SaoLuu.docBang('ontap.ghi-chu')"))==2
