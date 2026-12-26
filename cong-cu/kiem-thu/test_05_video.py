import re
from chay import mo, bo_cuc, expect
from test_00_cu import sao_luu


def nguon(p):
    # Không đưa đường dẫn của người thật vào kho, không phụ thuộc mạng bên ngoài.
    ds=[]
    def phuc_vu(r):
        ds.append(r.request.url)
        r.fulfill(content_type='text/html; charset=utf-8',body='<body>Khung kiểm thử</body>')
    p.context.route(re.compile(r'^https://(www\.youtube-nocookie\.com|drive\.google\.com)/'),phuc_vu)
    return ds


def them(p,url,ten='Video thử'):
    p.click('[data-them-video]')
    p.fill('.video-bai [name=ten]',ten)
    p.fill('.video-bai [name=url]',url)
    p.click('.video-bai form button:first-child')


def thu(p):
    ds=nguon(p)
    mo(p,'#toan-12--nen-1','.video-bai')
    them(p,'https://youtu.be/abcdefghijk','<b>Thử</b>')
    them(p,'https://drive.google.com/file/d/videogia/view')
    assert not ds
    assert not p.locator('[data-phat] b').count()
    p.reload()
    p.locator('[data-phat]').first.click()
    frame=p.locator('.phim iframe')
    expect(frame).to_have_attribute('src',re.compile(r'^https://www\.youtube-nocookie\.com/embed/abcdefghijk'))
    p.frame_locator('.phim iframe').get_by_text('Khung kiểm thử').wait_for()
    bo_cuc(p)
    p.click('[data-dong-video]')
    p.locator('[data-phat]').last.click()
    p.frame_locator('.phim iframe').get_by_text('Khung kiểm thử').wait_for()
    assert ds[-1]=='https://drive.google.com/file/d/videogia/preview'
    p.click('[data-dong-video]')
    mo(p,'#vat-li-12--bai-3','#danBai .dang[href="#vat-li-12--bai-3"]')
    assert p.locator('[data-them-video]').count() and not p.locator('[data-phat]').count()
    ban=sao_luu(p)
    assert len(ban['boSung']['ontap.video'])==2
