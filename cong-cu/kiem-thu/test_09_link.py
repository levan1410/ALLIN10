import json
from chay import mo,expect,bo_cuc
from test_05_video import them


def thu(p):
    ngoai=[]
    p.on('request',lambda r:ngoai.append(r.url) if r.url.startswith('https:') else None)
    mo(p,'#hoc/lop','.lop-ds')
    p.fill('[name=ten]','<img src=x onerror=alert(1)>')
    for url in ['http://example.invalid','javascript:alert(1)','https://x@example.invalid']:
        p.fill('[name=url]',url)
        p.click('form .btn-primary')
        assert not p.locator('.lop-ds li').count()
    canh=[]
    def huy(d):
        canh.append(d.message)
        d.dismiss()
    p.on('dialog',huy)
    for i,duoi in enumerate(['?pwd=', '#TOKEN=', '?%70assword%3D', '?access_token=']):
        p.fill('[name=url]','https://example.invalid/'+duoi)
        p.click('form .btn-primary')
        assert len(canh)==i+1 and not p.locator('.lop-ds li').count()
    p.fill('[name=url]','https://example.invalid/')
    p.click('form .btn-primary')
    expect(p.locator('.lop-ds h2')).to_have_text('<img src=x onerror=alert(1)>')
    assert not p.locator('.lop-ds img').count()
    mo(p,'#vat-li-12--bai-1','.video-bai')
    them(p,'https://youtube.com.example.invalid/watch?v=abcdefghijk')
    assert not p.locator('[data-phat]').count()
    them(p,'https://youtu.be/abcdefghijk?token=')
    assert len(canh)==5 and not p.locator('[data-phat]').count()
    assert not ngoai
    p.remove_listener('dialog',huy)
    p.once('dialog',lambda d:d.accept())
    them(p,'https://youtu.be/abcdefghijk?pwd=')
    assert p.locator('[data-phat]').count()==1
    ban=p.evaluate('SaoLuu.goi(localStorage)')
    ban['boSung']['ontap.lop']['interdit']=dict(luc=1,thuTu=1,ten='X',url='javascript:alert(1)')
    assert p.evaluate("b=>!SaoLuu.doc(JSON.stringify(b)).x.boSung['ontap.lop'].interdit",ban)
    p.set_input_files('#tepSaoLuu',dict(name='thu.json',mimeType='application/json',buffer=json.dumps(ban).encode()))
    p.once('dialog',huy)
    p.click('[data-sl=gop]')
    assert len(canh)==6 and not ngoai
    bo_cuc(p)
