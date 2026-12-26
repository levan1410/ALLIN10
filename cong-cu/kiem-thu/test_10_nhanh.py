from chay import mo, bo_cuc, expect, GOC
from test_00_cu import sao_luu


def thu(p):
    mau=(GOC/'mau/cam-nang-mau.txt').read_text(encoding='utf8')
    mo(p,'nap-de.html','#chonMon option')
    p.click('[data-loai=camnang]')
    p.fill('#oNhap',mau.replace('*A. Đồng biến','A. Đồng biến'))
    p.wait_for_selector('#ketQua .bao-loi')
    assert p.locator('#ketQua .dong-so').count()
    p.fill('#oNhap',mau)
    p.wait_for_selector('#ketQua .bao-tot')
    p.locator('[data-dap="0"]').first.click()
    expect(p.locator('.nhanh .nen-dem')).to_have_text('Đúng 1/3')
    assert p.evaluate("!localStorage.getItem('ontap.nhanh')")
    assert p.evaluate("DocDe.docNhanh('Câu 1. Chưa đủ').loi.length>0")
    # Thay một cẩm nang trong phản hồi mạng của riêng hồ sơ thử, không sửa du-lieu.
    p.context.route('**/du-lieu/toan-12/cam-nang.txt',lambda r:r.fulfill(content_type='text/plain;charset=utf-8',body=mau))
    mo(p,'#toan-12--bai-1','#oBai')
    assert not p.locator('.nhanh').count()
    mo(p,'#toan-12--bai-3','.nhanh')
    for i,k in enumerate([1,2,1]):
        p.click(f'[data-cau-nhanh="{i}"] [data-dap="{k}"]')
    expect(p.locator('.nhanh .nen-dem')).to_have_text('Đúng 2/3')
    assert p.locator('.nhanh .wrong-exp').count()==1
    bo_cuc(p)
    p.reload()
    expect(p.locator('.nhanh .nen-dem')).to_have_text('Đúng 2/3')
    p.click('[data-lai]')
    expect(p.locator('.nhanh .nen-dem')).to_have_text('Đúng 0/3')
    p.locator('[data-dap="0"]').first.click()
    assert sao_luu(p)['boSung']['ontap.nhanh']
