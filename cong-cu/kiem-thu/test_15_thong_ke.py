from chay import mo, bo_cuc, expect
from test_00_cu import sao_luu


def thu(p):
    mo(p,'','.mon-grid')
    p.wait_for_function("Array.from(document.querySelectorAll('.mon-hoc')).every(n=>n.childElementCount)")
    p.click('[href="#hoc/thong-ke"]')
    expect(p.locator('.kq-hoc')).to_contain_text('Làm bài')
    p.evaluate("""() => {
      localStorage.setItem('ontap.mon.toan-12',JSON.stringify({de:{1:{daCham:true}}}));
      localStorage.setItem('ontap.mon.vat-li-12',JSON.stringify({de:{1:{mo:{0:{0:true,1:true}}}}}));
      ThongKeHoc.luyen('vat-li-12','1-0-0',true);
    }""")
    p.reload()
    expect(p.locator('.on-yeu a')).to_have_count(3)
    assert p.locator('[data-nhom=mon] tbody tr').count()==2
    bo_cuc(p)
    p.select_option('.trang-hoc select','vat-li-12')
    assert p.locator('[data-nhom=mon] td').all_text_contents()==['1','1']
    assert p.locator('[data-nhom=chuong] tbody tr').count()==2
    assert p.locator('.on-yeu a').count()==1
    p.select_option('.trang-hoc select','toan-12')
    assert p.locator('[data-nhom=dang] td').all_text_contents()==['0','20']
    assert p.evaluate("""async()=> (await ThongKeHoc.tongHop(await Hoc.danhMuc())).dem
        .filter(d=>d.ma==='toan-12').map(d=>d.x.b.nhan.split(' · ').at(-1))""")==(
        '2.1.1 2.1.2 2.4 2.1.2 3.2 4.2 4.3 5.2 5.2 5.3 5.3 5.4 6.3 6.4 6.4 6.4 6.4 7.2 8.1 8.2'.split())
    # Câu ghi sẵn [Bài ...] thì trỏ đúng bài đó, không đoán theo từ khóa.
    p.evaluate("""()=>localStorage.setItem('ontap.mon.hoa-hoc-12',JSON.stringify({de:{1:{daCham:true}}}))""")
    assert p.evaluate("""async()=>(await ThongKeHoc.tongHop(await Hoc.danhMuc())).dem
        .filter(d=>d.ma==='hoa-hoc-12').map(d=>d.x.b.nhan.split(' · ').at(-1))""")==(
        '1.2c 1.2b 2.2 2.3b 1.2a 1.2d 1.4a 2.4 3.2 1.3d 1.3c 2.6 2.6 1.5 1.3b'.split())
    p.evaluate("localStorage.removeItem('ontap.mon.hoa-hoc-12')")
    a=p.locator('.on-yeu a').first
    h=a.get_attribute('href')
    a.click()
    p.wait_for_selector('#danBai .dang[href="'+h+'"]',state='attached')
    assert len(sao_luu(p)['boSung']['ontap.luyen-lai'])==1
    p.wait_for_selector('[href="#hoc/thong-ke"]')
