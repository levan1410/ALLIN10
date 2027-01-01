"""Câu hỏi nhanh làm sai phải vào sổ câu sai và chỉ ra khỏi sổ khi ôn lại đúng."""
from chay import mo, bo_cuc, expect, nut
from test_00_cu import sao_luu

SAI = "Object.keys(SaoLuu.docBang('ontap.sai-nhanh')).length"


def bai_nhanh(p, ma):
    """Bài đầu tiên của môn có câu hỏi nhanh: đường dẫn, mã bài và vị trí đáp án đúng."""
    return p.evaluate("""async ma => {
      const x=(await Hoc.danhMuc()).find(x=>x.ma===ma&&!x.lt.duoiBai).ds.find(x=>x.b.muc.some(m=>m.loai==='nhanh'));
      return {href:x.href,id:x.id,dung:x.b.muc.find(m=>m.loai==='nhanh').cau.map(c=>c.dung)};
    }""", ma)


def bam(p, i, k):
    p.click(f'[data-cau-nhanh="{i}"] [data-dap="{k}"]')


def thu(p):
    mo(p,'','#homNay .viec')
    b = bai_nhanh(p,'v-act')
    dung = b['dung']
    lech = lambda i: (dung[i]+1) % 4
    mo(p,b['href'],'.nhanh')
    bam(p,0,lech(0))
    bam(p,1,lech(1))
    bam(p,2,dung[2])
    assert p.evaluate(SAI) == 2
    expect(p.locator('.nhanh [href="#v-act--cau-sai"]')).to_have_count(2)
    bo_cuc(p)
    # Làm lại ngay sau khi xem lời giải chưa chứng tỏ đã nhớ, nên câu vẫn nằm trong sổ.
    p.click('[data-lai]')
    bam(p,0,dung[0])
    assert p.evaluate(SAI) == 2

    # Sổ của môn gộp cả câu trong đề, câu mới sai lên trước.
    p.evaluate("""() => {
        const k='ontap.mon.v-act', tt=SaoLuu.chuanMon(JSON.parse(localStorage.getItem(k)));
        tt.sai['1-0-0']={luc:Date.now()-86400000,v:3};
        localStorage.setItem(k,JSON.stringify(tt));
    }""")
    mo(p,'','#homNay .viec')
    expect(p.locator('#homNay .viec').last).to_contain_text('3 câu')
    p.goto(p.goc+'#v-act--cau-sai')
    p.reload()
    the = p.locator('#app .editorial-card')
    expect(the).to_have_count(3)
    expect(p.locator('#mistakeBadge')).to_have_text('3')
    expect(the.first).to_contain_text('Câu hỏi nhanh')
    expect(the.last).to_contain_text('Đề 01')
    expect(the.first.locator('a.btn')).to_have_attribute('href',b['href'])
    bo_cuc(p)

    # Trang ôn hằng ngày: đúng thì gỡ, sai thì giữ và ghi lại lần chọn mới.
    mo(p,'#hoc/on-sai','.cau-ngay')
    o = p.locator('.cau-ngay')
    expect(o).to_have_count(3)
    thu_tu = p.evaluate("""async()=>Nhanh.dsSai((await Hoc.danhMuc()).flatMap(x=>x.ds)).map(x=>x.c.so-1)""")
    expect(o.first.locator('a.bai-nhan')).to_have_attribute('href','#v-act--cau-sai')
    i, j = thu_tu
    moi = (dung[j]+2) % 4
    o.nth(0).locator('.opt-btn').nth(dung[i]).click()
    o.nth(1).locator('.opt-btn').nth(moi).click()
    expect(p.locator('#app [role=status]').first).to_contain_text('Đúng 1 câu')
    con = p.evaluate("SaoLuu.docBang('ontap.sai-nhanh')")
    assert list(con) == [f"{b['id']}#{j+1}"] and con[f"{b['id']}#{j+1}"]['v'] == moi, con
    # Thống kê lấy lần trả lời mới nhất.
    chon = p.evaluate("id=>SaoLuu.docBang('ontap.nhanh')[id].chon",b['id'])
    assert chon[i] == dung[i] and chon[j] == moi, chon
    bo_cuc(p)

    # Đề ôn trong sổ của môn.
    mo(p,'#v-act--cau-sai','[data-v="luyensai"]')
    nut(p,'luyensai').click()
    p.wait_for_selector('#conSai')
    expect(p.locator('.q-card')).to_have_count(2)
    expect(p.locator('.q-card').first).to_contain_text('Câu hỏi nhanh')
    p.locator('.q-card').first.locator('.opt-btn').nth(dung[j]).click()
    expect(p.locator('#conSai')).to_contain_text('Sổ tay còn 1 câu')
    assert p.evaluate(SAI) == 0
    bo_cuc(p)

    # Môn chưa có đề vẫn có sổ câu sai. Xóa một câu, rồi xóa sạch.
    v = bai_nhanh(p,'ngu-van-12')
    mo(p,v['href'],'.nhanh')
    for k in range(3):
        bam(p,k,(v['dung'][k]+1) % 4)
    p.locator('.nhanh [href="#ngu-van-12--cau-sai"]').first.click()
    p.wait_for_selector('[data-v="xoasai"]')
    expect(p.locator('#mistakeBadge')).to_have_text('3')
    nut(p,'xoasai').click()
    expect(p.locator('#mistakeBadge')).to_have_text('2')
    bo_cuc(p)
    ban = sao_luu(p)
    assert len(ban['boSung']['ontap.sai-nhanh']) == 2
    mo(p,'#ngu-van-12--cau-sai','[data-v="xoahet"]')
    nut(p,'xoahet').click()
    nut(p,'xoahet-co').click()
    p.wait_for_selector('.trong')
    assert p.evaluate(SAI) == 0
    # Câu đã được soạn lại thì bản ghi cũ không còn khớp và không hiện.
    p.evaluate("id=>SaoLuu.ghiBang('ontap.sai-nhanh',id+'#1',{v:0,de:'[]'})",v['id'])
    mo(p,'','#homNay .viec')
    expect(p.locator('#homNay .viec').last).to_contain_text('1 câu')
