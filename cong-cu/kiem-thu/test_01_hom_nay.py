from chay import mo, bo_cuc, expect


def thu(p):
    mo(p,'','#homNay .viec')
    a = p.locator('#homNay .viec')
    expect(a).to_have_count(1)
    expect(a.first).to_have_attribute('href','#toan-12--nen-1')
    a.first.click()
    p.wait_for_selector('#nen-cau-1')
    mo(p,'#lich-thi','.lt-dong')
    p.evaluate("""() => {
        const tt = SaoLuu.chuanMon({});
        tt.hoc['CÁCH DÙNG']=Date.now()-3*86400000;
        for(let i=0;i<6;i++)tt.sai['3-0-'+i]={luc:Date.now()-i*500,v:0};
        localStorage.setItem('ontap.mon.vat-li-12',JSON.stringify(tt));
        localStorage.setItem('ontap.mon.toan-12',JSON.stringify({sai:{'1-0-0':{luc:Date.now()+1,v:0}}}));
    }""")
    mo(p,'','#homNay .viec')
    expect(a).to_have_count(3)
    expect(a.nth(1)).to_have_attribute('href','#vat-li-12--bai-1')
    expect(a.last).to_contain_text('5 câu')
    bo_cuc(p)
    a.last.click()
    p.wait_for_selector('.cau-ngay')
    assert p.locator('.cau-ngay').count()==5
    assert p.locator('.cau-ngay a.bai-nhan').first.get_attribute('href')=='#toan-12--cau-sai'
    p.locator('.cau-ngay').nth(1).locator('.opt-btn').nth(2).click()
    assert p.locator('.cau-ngay .is-correct').count()==1
    assert p.evaluate("!SaoLuu.goi(localStorage).mon['vat-li-12'].sai['3-0-0']")
    assert p.evaluate("!!SaoLuu.goi(localStorage).mon['toan-12'].sai['1-0-0']")
    bo_cuc(p)
