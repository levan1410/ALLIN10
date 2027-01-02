"""Chạy mọi script kiểm đáp án độc lập trong cong-cu/kiem-dap-an/. Thoát mã khác 0 nếu có lỗi."""
import subprocess
import sys
from pathlib import Path

THU = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    scripts = sorted(p for p in THU.glob('*.py') if p.name != 'chay.py')
    if not scripts:
        print('Không tìm thấy script kiểm đáp án nào.')
        return 0
    loi = 0
    for s in scripts:
        print(f'=== {s.name} ===')
        r = subprocess.run([sys.executable, str(s)], capture_output=True, text=True, encoding='utf-8')
        if r.stdout:
            print(r.stdout.rstrip())
        if r.stderr:
            print(r.stderr.rstrip(), file=sys.stderr)
        if r.returncode != 0:
            loi += 1
            print(f'LỖI: {s.name} thoát mã {r.returncode}')
    print(f'Tổng kết kiểm đáp án: {len(scripts) - loi}/{len(scripts)} script đạt.')
    return 1 if loi else 0


if __name__ == '__main__':
    sys.exit(main())
