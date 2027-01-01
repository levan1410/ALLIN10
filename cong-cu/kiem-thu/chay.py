"""Chạy từ thư mục gốc: python cong-cu/kiem-thu/chay.py (Playwright, Chrome).

Mọi ca chạy ở cả hai bề ngang, chia cho vài Chrome cùng lúc.
--luong 2   bớt số Chrome khi máy yếu (mặc định 4)
--ca 10 19  chỉ chạy các ca có tên chứa chữ này, dùng khi đang sửa
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from runpy import run_path
from queue import Empty, SimpleQueue
from threading import Lock, Thread
from time import monotonic
from traceback import format_exc
from urllib.parse import urlsplit
import os
import sys

from playwright.sync_api import sync_playwright, expect

GOC = Path(__file__).resolve().parents[2]
THU = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
LAU = ('test_14', 'test_00', 'test_18', 'test_10', 'test_23')


class Tinh(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):
        pass


class May(ThreadingHTTPServer):
    request_queue_size = 64


def mo(p, duoi, cho):
    p.goto(p.goc + duoi, wait_until="domcontentloaded" if not duoi.startswith("#") else "commit")
    p.locator(cho).first.wait_for(state='attached')


def nut(p, ten):
    return p.locator(f'[data-v="{ten}"]').first


def bo_cuc(p):
    loi = p.evaluate("""async () => {
        if (window.HienThi) await HienThi.veTex(document);
        const anh = Array.from(document.images);
        anh.forEach(i => i.loading = 'eager');
        await Promise.all(anh.map(i => i.decode().catch(() => null)));
        document.body.offsetWidth;
        await document.fonts.ready;
        const w = document.documentElement.scrollWidth;
        const loi = [];
        if (w > innerWidth) loi.push('tràn ' + w + '/' + innerWidth);
        if (anh.some(i => !i.naturalWidth) || document.querySelector('.thieu-hinh')) loi.push('thiếu hình');
        if (document.querySelector('.katex-error, .bao-loi')) loi.push('lỗi nội dung');
        return loi;
    }""")
    if loi:
        p.loi.append((p.url,loi))
        print(p.url,loi,flush=True)


def so_lo_trinh():
    """Mỗi môn một lộ trình, môn có phần nền thì thêm một."""
    mon = [f.read_text(encoding='utf8') for f in (GOC/'du-lieu').glob('*/mon.txt')]
    return len(mon) + sum('\nFile phần nền:' in '\n'+t for t in mon)


def trang_chu(p):
    mo(p, '', '.mon-hoc .mon-tiep')
    p.wait_for_function("Array.from(document.querySelectorAll('.mon-hoc')).every(n => n.childElementCount)")
    links = p.locator('a.mon-card').evaluate_all("a=>a.map(n=>n.hash)")
    # Mỗi lộ trình là một ca riêng. Lệch số thì có lộ trình không được duyệt.
    assert len(links) == so_lo_trinh(), links
    return links


def mot_lo_trinh(i, p):
    h = trang_chu(p)[i]
    dem = 0
    mo(p, h, '.lo-trinh')
    bo_cuc(p)
    bai = p.locator('.lo-trinh .bai-dong').evaluate_all("a=>a.map(n=>n.hash)")
    assert bai, h
    # Theo từng liên kết thật. Đợi đúng bài và kiểm tra cả khi công thức vừa dựng xong.
    for link in bai:
        p.evaluate("""link => new Promise((ok, fail) => {
          const timer = setTimeout(() => { obs.disconnect(); fail(Error(link)); }, 12000);
          const obs = new MutationObserver(() => {
            if (document.querySelector('#danBai .dang')?.hash === link && document.querySelector('#oBai .cuoi-bai')) {
              clearTimeout(timer); obs.disconnect(); ok();
            }
          });
          obs.observe(document.getElementById('app'), {childList:true, subtree:true});
          location.hash = link;
        })""", link)
        bo_cuc(p)
        # Trả lời hết câu hỏi nhanh để lời giải cũng được kiểm bố cục.
        if p.evaluate("""() => { const o=document.querySelectorAll('[data-cau-nhanh]');
            o.forEach(n => n.querySelector('[data-dap="0"]').click()); return o.length; }"""):
            bo_cuc(p)
        dem += 1
    if h.endswith('--nen'):
        return f'{dem} bài'
    mo(p, h+'--lam-de', '#examGrid10, .trong h2')
    bo_cuc(p)
    de = p.locator('.exam-pill').evaluate_all('a=>a.map(n=>n.dataset.so)')
    assert len(de) == len(list((GOC/'du-lieu'/h[1:]/'de').glob('de-*.txt'))), h
    for so in de:
        mo(p, h+'--de-'+so, '.exam-pill.current[data-so="'+so+'"]')
        assert p.locator('.q-card').count()
        bo_cuc(p)
    if p.locator('[href$="--meo"]').count():
        mo(p, h+'--meo', '#oMeo')
        bo_cuc(p)
    if de:
        # Xóa câu hỏi nhanh vừa làm sai ở trên để xem sổ lúc trống, rồi chấm mọi đề để xem sổ lúc đầy.
        p.evaluate("localStorage.removeItem('ontap.sai-nhanh')")
        mo(p, h+'--cau-sai', '#clearMistakesWrap')
        bo_cuc(p)
        mo(p, h+'--on-sai', '.trong h2')
        bo_cuc(p)
        for so in de:
            mo(p, h+'--de-'+so, '.exam-pill.current[data-so="'+so+'"]')
            p.locator('[data-v="cham"]:visible').first.click()
            p.wait_for_selector('.score-banner')
            bo_cuc(p)
        mo(p, h+'--cau-sai', '[data-v="xoasai"]')
        bo_cuc(p)
    return f'{dem} bài'


def trang_khac(p):
    trang_chu(p)
    bo_cuc(p)
    mo(p, '#lich-thi', '.lt-dong')
    bo_cuc(p)
    ki = p.locator('.mon-card').evaluate_all('a=>a.map(n=>n.hash)')
    assert len(ki) >= 4
    for link in ki:
        mo(p, link, '.lt-chon .active[href="'+link+'"]')
        bo_cuc(p)
    mo(p, 'nap-de.html', '#chonMon option')
    bo_cuc(p)
    for loai in ('de','camnang','nen','mon'):
        nut(p, 'xoa').click()
        p.locator('[data-loai="'+loai+'"]').click()
        nut(p, 'mau').click()
        p.locator('.bao-tot').wait_for()
        bo_cuc(p)
    return f'{len(ki)} kì và 4 mẫu'


def cac_ca():
    ca = [(f'trang_lo_trinh_{i+1}', partial(mot_lo_trinh, i)) for i in range(so_lo_trinh())]
    ca.append(('trang_khac', trang_khac))
    return ca + [(f.stem, run_path(str(f))['thu']) for f in sorted(THU.glob('test_*.py'))]


def mot_ca(b, goc, w, ten, thu):
    """Trả về (đạt, dòng báo). Hồ sơ trình duyệt riêng cho từng ca."""
    bat_dau = monotonic()
    ctx = b.new_context(viewport={'width':w, 'height':844 if w == 390 else 960},
                        timezone_id='Asia/Ho_Chi_Minh', locale='vi-VN', reduced_motion='reduce')
    p = ctx.new_page()
    p.set_default_timeout(10000)
    p.goc = goc
    p.loi = loi = []
    p.on('pageerror', lambda x: loi.append(str(x)))
    p.on('console', lambda m: loi.append(m.text+' '+urlsplit(m.location['url']).path)
         if m.type == 'error' else None)
    try:
        kq = thu(p)
        assert not loi, (len(loi),list(dict.fromkeys(map(str,loi)))[:4])
        return True, f'{w}px ✓ {ten} {kq or ""}'.rstrip() + f' · {monotonic()-bat_dau:.1f} s'
    except Exception:
        return False, f'{w}px ✗ {ten} {p.url} {loi[:2]}\n{format_exc()}'
    finally:
        ctx.close()


def tho(viec, goc, kq, khoa):
    """Một Chrome lấy việc tới khi hết. Chrome hỏng thì việc đang làm vẫn bị tính là lỗi."""
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel=os.getenv('CHROME', 'chrome'))
        while True:
            try:
                w, ten, thu = viec.get_nowait()
            except Empty:
                break
            dat, dong = mot_ca(b, goc, w, ten, thu)
            with khoa:
                kq.append(dat)
                print(dong, flush=True)
        b.close()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    doc = argparse.ArgumentParser(description='Kiểm tra web bằng Chrome thật.')
    doc.add_argument('--luong', type=int, default=4)
    doc.add_argument('--ca', nargs='*', default=[])
    chon = doc.parse_args()
    bat_dau = monotonic()
    tat_ca = cac_ca()
    ca = [x for x in tat_ca if not chon.ca or any(c in x[0] for c in chon.ca)]
    viec, kq, khoa = SimpleQueue(), [], Lock()
    # Giao ca lâu nhất trước, để cuối buổi không phải chờ một Chrome làm nốt.
    for ten, thu in sorted(ca, key=lambda x: not x[0].startswith(LAU)):
        for w in (390, 1440):
            viec.put((w, ten, thu))
    with May(('127.0.0.1', 0), partial(Tinh, directory=str(GOC))) as may:
        Thread(target=may.serve_forever,daemon=True).start()
        try:
            nhom = [Thread(target=tho, args=(viec, 'http://127.0.0.1:%s/' % may.server_port, kq, khoa))
                    for _ in range(max(1, chon.luong))]
            for t in nhom: t.start()
            for t in nhom: t.join()
        finally:
            may.shutdown()
    giay = f'{monotonic()-bat_dau:.1f} s.'
    # So với số việc đã giao, để một Chrome chết giữa chừng không bị tính là đạt.
    if not ca or kq.count(True) != 2*len(ca):
        sys.exit(f'CHƯA ĐẠT: {kq.count(True)}/{2*len(ca)} lượt đạt sau {giay}')
    print(f'ĐẠT cả hai bề ngang, {2*len(ca)} lượt sau {giay}' if len(ca) == len(tat_ca) else
          f'Các ca đã chọn đều đạt ({len(ca)}/{len(tat_ca)} ca) sau {giay} Chưa phải cả bộ.')
