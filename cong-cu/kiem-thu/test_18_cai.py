from chay import mo, bo_cuc, expect, GOC


def thu(p):
    mo(p,'#hoc/cai','[data-tai-bai]')
    manifest=p.evaluate("async()=>await (await fetch(document.querySelector('[rel=manifest]').href)).json()")
    assert manifest['scope']=='./' and manifest['display']=='standalone'
    for ic in manifest['icons']:
        assert p.evaluate('async src=>{const i=new Image();i.src=src;await i.decode();return i.width}',ic['src'])==int(ic['sizes'].split('x')[0])
    p.click('[data-tai-bai]')
    expect(p.locator('.trang-hoc [role=status]')).to_contain_text('Đã tải xong',timeout=30000)
    bo_cuc(p)
    tep=p.evaluate("""async()=> (await (await caches.open('allin10:'+new URL('./',location.href).href)).keys())
        .map(k=>decodeURIComponent(new URL(k.url).pathname.slice(1)))""")
    for f in (GOC/'du-lieu').rglob('*'):
        if f.is_file():
            assert f.relative_to(GOC).as_posix() in tep,f
    p.context.set_offline(True)
    p.goto('about:blank')
    mo(p,'','.mon-grid')
    p.wait_for_selector('[href="#hoc/thong-ke"]')
    bo_cuc(p)
    for h,s in [('#toan-12--nen-2','#nen-cau-1'),('#vat-li-12--de-3','.exam-paper'),
                ('#hoc/cong-thuc/hoa-hoc-12','.bang-ct .katex'),('#lich-thi','.lt-dong')]:
        mo(p,h,s)
        bo_cuc(p)
    p.context.set_offline(False)
    assert p.evaluate("""async()=>{
        const c=await caches.open('allin10:'+new URL('./',location.href).href),key='du-lieu/trang-web.txt';
        await c.put(key,new Response('cu'));
        const r=await (await fetch(key)).text();
        return r.length>20 && await (await c.match(key)).text()===r;
    }""")
    return f'{len(tep)} tệp, mất mạng và nhận lại bản mới'
