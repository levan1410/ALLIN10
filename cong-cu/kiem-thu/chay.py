"""Chạy từ thư mục gốc: python cong-cu/kiem-thu/chay.py (Playwright, Chrome)."""
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from runpy import run_path
from threading import Thread
from time import monotonic
from urllib.parse import urlsplit
import os
import sys

from playwright.sync_api import sync_playwright, expect

GOC = Path(__file__).resolve().parents[2]
THU = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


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


def cac_trang(p):
    mo(p, '', '.mon-hoc .mon-tiep')
    p.wait_for_function("Array.from(document.querySelectorAll('.mon-hoc')).every(n => n.childElementCount)")
    bo_cuc(p)
    links = p.locator('a.mon-card').evaluate_all("a=>a.map(n=>n.hash)")
    assert len(links) >= 7
    dem = 0
    for h in links:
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
            dem += 1
        if h.endswith('--nen'):
            continue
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
            mo(p, h+'--cau-sai', '#clearMistakesWrap')
            bo_cuc(p)
            mo(p, h+'--on-sai', '.trong h2')
            bo_cuc(p)
        # Tách tài liệu giữa các môn để tránh hạn mức đổi URL cùng trang của Chrome.
        p.goto("about:blank")
        mo(p, '', '.mon-grid')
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
    return f'{dem} bài / {len(links)} lộ trình, {len(ki)} kì, các đề và 4 mẫu'


def chay(w, goc):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel=os.getenv('CHROME', 'chrome'))
        print(f'{w}px: Chrome {b.version}', flush=True)
        for ten, thu in [('cac_trang',cac_trang)] + [(f.stem,run_path(str(f))['thu']) for f in sorted(THU.glob('test_*.py'))]:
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
                print(w, ten, kq, 'lỗi',len(loi),flush=True)
                assert not loi, (len(loi),list(dict.fromkeys(map(str,loi)))[:4])
                print(f'{w}px ✓ {ten} {kq or ""}', flush=True)
            except Exception:
                print(w, ten, p.url, loi[:2], flush=True)
                raise
            finally:
                ctx.close()
        b.close()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    bat_dau = monotonic()
    with May(('127.0.0.1', 0), partial(Tinh, directory=str(GOC))) as may:
        Thread(target=may.serve_forever,daemon=True).start()
        try:
            with ThreadPoolExecutor(2) as nhom:
                list(nhom.map(lambda w: chay(w,'http://127.0.0.1:%s/' % may.server_port), [390,1440]))
        finally:
            may.shutdown()
    print(f'ĐẠT cả hai bề ngang sau {monotonic()-bat_dau:.1f} s.')
