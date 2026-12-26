from chay import mo, bo_cuc, expect
from test_05_video import them,nguon
from test_00_cu import sao_luu


def thu(p):
    nguon(p)
    mo(p,'#toan-12--bai-5','.video-bai')
    them(p,'https://www.youtube.com/watch?v=abcdefghijk')
    p.click('.doan summary')
    p.fill('[name=tu]','1:15')
    p.fill('[name=den]','1')
    p.click('[data-khoang] button')
    expect(p.locator('.doan [role=alert]')).to_contain_text('kết thúc')
    p.fill('[name=den]','2,5')
    p.click('[data-khoang] button')
    p.fill('[name=moc]','1:45')
    p.fill('[name=ghi]','<b>Ôn</b>')
    p.click('[data-them-ghi] button')
    assert not p.locator('.dong-ghi b').count()
    bo_cuc(p)
    p.click('[data-phat]')
    p.frame_locator('.phim iframe').get_by_text('Khung kiểm thử').wait_for()
    f=p.frames[1]
    assert 'start=75' in f.url and 'end=150' in f.url and 'enablejsapi=1' in f.url
    f.evaluate("window.nhan=[];addEventListener('message',e=>nhan.push(JSON.parse(e.data)))")
    for gt in ('1.25','1.5','1'):
        p.select_option('[data-toc]',gt)
        f.wait_for_function("n=>nhan.some(m=>m.func==='setPlaybackRate' && m.args[0]===n)",arg=float(gt))
    p.click('[data-tua]')
    f.wait_for_function("nhan.some(m=>m.func==='seekTo' && m.args[0]===105)")
    p.click('[data-dong-video]')
    v=next(iter(sao_luu(p)['boSung']['ontap.video'].values()))
    assert (v['tu'],v['den'],v['ghi'])==(75,150,[dict(t=105,chu='<b>Ôn</b>')])
