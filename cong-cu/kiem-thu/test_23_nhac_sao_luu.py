"""Chống mất tiến độ: xin trình duyệt giữ dữ liệu, nhắc sao lưu đúng lúc, nạp được dữ liệu của bản cũ."""
import json
from chay import mo, bo_cuc, expect
from test_22_sai_nhanh import bai_nhanh, bam

NGAY = 86400000
# Đúng những gì bản trước ngày 01/01/2027 ghi trên máy người học, chưa có khóa nào của bản này.
CU = {
    'ontap.mon.vat-li-12': {'nen': {'hoc': {}, 'bai': '', 'lam': {}}, 'hoc': {'1.1': 1766000000000}, 'bai': '1.1',
        'cheDo': 'practice', 'deHienTai': 2, 'de': {'2': {'tl': {'0': {'0': 1, '1': 3}, '1': {'0': {'0': True, '1': False}}, '2': {'0': '30'}},
        'mo': {'0': {'0': True}}, 'gach': {'0': {'1': {'2': True}}}, 'daCham': True, 'diemCuoi': 0.5, 'diemCao': 1.25, 'conLai': None}},
        'sai': {'2-0-1': {'luc': 1766000000500, 'v': 3}}},
    'ontap.ngay-hoc': {'2026-12-30': {'hoc': True, 'luc': 1767060000000}},
    'ontap.nhanh': {'toan-12/bai/x': {'chon': [0, -1, 2], 'de': '[]', 'luc': 1766000000000}},
    'ontap.on-lai': {'vat-li-12/bai/1.1': {'bac': 1, 'goc': 1766000000000, 'hoc': 1766000000000, 'luc': 1766000000000}},
}
TEP_CU = {'ungDung': 'allin10', 'phienBan': 3, 'xuatLuc': '2026-12-31T10:00:00.000Z', 'nen': 'light', 'cheCongThuc': False,
          'lichThi': {'viec': {'a': 1766000000000}}, 'mon': {'vat-li-12': CU['ontap.mon.vat-li-12']},
          'boSung': {k: v for k, v in CU.items() if not k.startswith('ontap.mon.')}}


def doi_luc(p, khoa, ma, truoc):
    p.evaluate("""([k,ma,truoc]) => {
        const x=JSON.parse(localStorage.getItem(k)||'{}');
        x[ma]={...x[ma],luc:Date.now()-truoc};
        localStorage.setItem(k,JSON.stringify(x));
    }""",[khoa,ma,truoc])


def ngay_hoc(p, *truoc):
    """Ghi lại lịch học: mỗi số là học cách đây bấy nhiêu ngày."""
    p.evaluate("""ds => localStorage.setItem('ontap.ngay-hoc',JSON.stringify(Object.fromEntries(ds.map(n=>{
        const luc=Hoc.congNgay(Date.now(),-n); return [DongHoHoc.maNgay(new Date(luc)),{hoc:true,luc}]; }))))""",list(truoc))


def trang_chu(p):
    mo(p,'','#homNay .viec')
    return p.locator('#nhacSaoLuu')


def thu(p):
    p.add_init_script("""if (navigator.storage) {
        window.demXin=0;
        navigator.storage.persist=async()=>{demXin++;localStorage.setItem('thu-giu','1');return true};
        navigator.storage.persisted=async()=>!!localStorage.getItem('thu-giu');
    }""")
    # Chưa học gì thì không xin quyền, không nhắc.
    nhac = trang_chu(p)
    expect(nhac).to_be_hidden()
    mo(p,'#hoc/cai','[data-giu]')
    expect(p.locator('[data-giu]')).to_contain_text('chưa hứa')
    assert p.evaluate('demXin') == 0
    b = bai_nhanh(p,'v-act')
    mo(p,b['href'],'.nhanh')
    bam(p,0,b['dung'][0])
    bam(p,1,b['dung'][1])
    p.wait_for_function('demXin===1')
    mo(p,'#hoc/cai','[data-giu]')
    expect(p.locator('[data-giu]')).to_contain_text('đã nhận giữ')
    expect(p.locator('.trang-hoc')).to_contain_text('sao lưu trước')
    bo_cuc(p)

    # Ngày học đầu tiên chưa nhắc, từ ngày thứ hai mới nhắc.
    expect(trang_chu(p)).to_be_hidden()
    ngay_hoc(p,0,1)
    p.reload()
    expect(nhac).to_be_visible()
    expect(nhac).to_contain_text('chưa sao lưu lần nào')
    assert p.evaluate("document.querySelector('#nhacSaoLuu').nextElementSibling.id") == 'homNay'
    bo_cuc(p)
    nhac.get_by_role('button',name='Để mai').click()
    expect(nhac).to_be_hidden()
    p.reload()
    p.wait_for_selector('#homNay .viec')
    expect(nhac).to_be_hidden()
    doi_luc(p,'ontap.sao-luu','hoan',NGAY)
    p.reload()
    expect(nhac).to_be_visible()
    with p.expect_download() as tai:
        nhac.get_by_role('button',name='Sao lưu ngay').click()
    tep = json.loads(tai.value.path().read_text(encoding='utf8'))
    assert tep['boSung']['ontap.sao-luu']['file']['luc']
    expect(nhac).to_be_hidden()
    expect(p.locator('#hopSaoLuu')).to_contain_text('Đã tạo file')

    # Quá 7 ngày và có học thêm thì nhắc lại. Nghỉ học thì không nhắc.
    doi_luc(p,'ontap.sao-luu','file',6*NGAY)
    expect(trang_chu(p)).to_be_hidden()
    doi_luc(p,'ontap.sao-luu','file',8*NGAY)
    doi_luc(p,'ontap.sao-luu','hoan',NGAY)
    p.reload()
    expect(nhac).to_contain_text('8 ngày')
    bo_cuc(p)
    ngay_hoc(p,9,10)
    p.reload()
    p.wait_for_selector('#homNay .viec')
    expect(nhac).to_be_hidden()

    # Bộ nhớ trống thì nút sao lưu không tạo file và không ghi là đã sao lưu.
    p.evaluate('localStorage.clear()')
    p.reload()
    p.wait_for_selector('#homNay .viec')
    p.click('#nutSaoLuu')
    expect(p.locator('#hopSaoLuu')).to_contain_text('Chưa có tiến độ')
    assert not p.evaluate("localStorage.getItem('ontap.sao-luu')")

    # Dữ liệu bản cũ: mở web mới, đi qua các trang, không mục nào mất hay đổi.
    p.evaluate("cu=>Object.entries(cu).forEach(([k,v])=>localStorage.setItem(k,JSON.stringify(v)))",CU)
    p.reload()
    p.wait_for_selector('#homNay .viec')
    mo(p,'#vat-li-12--cau-sai','[data-v="xoasai"]')
    mo(p,'#hoc/thong-ke','.trang-hoc h1')
    mo(p,'','#homNay .viec')
    for k,v in CU.items():
        assert p.evaluate('k=>JSON.parse(localStorage.getItem(k))',k) == v,k
    # File sao lưu của bản cũ gộp vào máy đang có dữ liệu mới: cũ về đủ, mới còn nguyên.
    p.evaluate("""() => { localStorage.clear(); SaoLuu.ghiBang('ontap.sai-nhanh','v-act/bai/y#1',{v:2,de:'[]'}); }""")
    p.reload()
    p.set_input_files('#tepSaoLuu',{'name':'cu.json','mimeType':'application/json','buffer':json.dumps(TEP_CU).encode()})
    p.click('[data-sl="gop"]')
    p.wait_for_selector('#hopSaoLuu.ok')
    for k,v in CU.items():
        assert p.evaluate('k=>JSON.parse(localStorage.getItem(k))',k) == v,k
    assert p.evaluate("SaoLuu.docBang('ontap.sai-nhanh')['v-act/bai/y#1'].v") == 2
