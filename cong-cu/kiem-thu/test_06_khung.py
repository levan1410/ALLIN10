from chay import mo, bo_cuc, expect
from test_05_video import nguon,them


def thu(p):
    ds=nguon(p)
    mo(p,'#toan-12--nen-1','.video-bai')
    them(p,'https://youtu.be/abcdefghijk','Khung thử')
    p.click('[data-phat]')
    p.frame_locator('.phim iframe').get_by_text('Khung kiểm thử').wait_for()
    p.frames[1].evaluate("window.phien=123")
    kh=p.locator('.video-hoc')
    if p.viewport_size['width']>900:
        rong=[]
        for _ in range(3):
            p.click('[data-co-video]')
            rong.append(kh.bounding_box()['width'])
        assert len(set(rong))==3
        truoc=kh.bounding_box()
        p.locator('.dau-video strong').hover()
        p.mouse.down()
        p.mouse.move(580,240,steps=10)
        p.mouse.up()
        assert abs(kh.bounding_box()['x']-truoc['x'])>100
        p.click('[data-chia-video]')
        assert kh.bounding_box()['x']>=p.locator('#app').bounding_box()['width']
        bo_cuc(p)
    else:
        p.evaluate('window.scrollTo(0,1800)')
        p.wait_for_function('window.scrollY>1000')
        assert abs(kh.bounding_box()['y']-p.locator('.topbar').bounding_box()['height'])<=1
    p.click('[data-gon-video]')
    assert not p.locator('.phim iframe').is_visible()
    p.click('[data-gon-video]')
    expect(p.locator('.phim iframe')).to_be_visible()
    p.click('[data-v=sangbai]')
    p.wait_for_selector('#danBai .dang[href="#toan-12--nen-2"]',state='attached')
    assert len(ds)==1 and p.frames[1].evaluate('window.phien')==123
    bo_cuc(p)
    p.click('[data-dong-video]')
    assert not p.locator('iframe').count()
