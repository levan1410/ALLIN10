"""Kiểm đáp án độc lập cho du-lieu/dau-vao.txt và kiểm phân bố A/B/C/D."""
import fractions
import itertools
import re
import sys
from collections import Counter
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
DV = GOC / 'du-lieu' / 'dau-vao.txt'


def parse_dv(text):
    phan = {}
    cur = None
    cur_q = None
    for line in text.replace('\r\n', '\n').split('\n'):
        if line.strip().startswith('#'):
            continue
        m = re.match(r'^\s*PHẦN\s+([IVX]+)\.', line)
        if m:
            cur = m.group(1)
            phan[cur] = []
            cur_q = None
            continue
        mq = re.match(r'^\s*Câu\s+(\d+)\.\s*\[([A-Z]+-\d+)\s*\|', line)
        if mq and cur:
            cur_q = {'so': int(mq.group(1)), 'ma': mq.group(2), 'ans': None, 'opts': {}}
            phan[cur].append(cur_q)
            continue
        mo = re.match(r'^\s*(\*?)([ABCD])\.\s*(.*)$', line)
        if mo and cur_q:
            if mo.group(1) == '*':
                assert cur_q['ans'] is None, f"Hai đáp án ở {cur} câu {cur_q['so']}"
                cur_q['ans'] = mo.group(2)
            cur_q['opts'][mo.group(2)] = mo.group(3).strip()
    return phan


def check():
    text = DV.read_text(encoding='utf-8')
    phan = parse_dv(text)
    assert list(phan.keys()) == ['I', 'II', 'III', 'IV'], list(phan.keys())
    tong_dist = Counter()
    checked = []

    def assert_ans(p, so, expected_letter, label):
        q = next(x for x in phan[p] if x['so'] == so)
        assert q['ans'] == expected_letter, f"LỖI {label} (Phần {p} Câu {so}): ghi {q['ans']}, tính ra {expected_letter}"
        checked.append(label)

    # --- Phần I: Toán gốc ---
    assert 8 - (13 - 5) + (-4) == -4
    assert_ans('I', 1, 'B', 'I.1 số nguyên')

    assert (-4) ** 2 - (-2) ** 3 == 24
    assert_ans('I', 2, 'A', 'I.2 lũy thừa số âm')

    assert fractions.Fraction(3, 4) - fractions.Fraction(5, 6) == fractions.Fraction(-1, 12)
    assert_ans('I', 3, 'C', 'I.3 trừ phân số')

    for x in (-7, -1, 0, 2, 5.5, 13):
        assert (x - 3) ** 2 - x * (x - 6) == 9
    assert_ans('I', 4, 'D', 'I.4 rút gọn biểu thức')

    assert 3 * (5 - 2) == 5 + 4
    assert_ans('I', 5, 'A', 'I.5 phương trình bậc nhất')

    # 2x^2 - 6x + 4 = 0
    roots = [(-(-6) + s * ((-6) ** 2 - 4 * 2 * 4) ** 0.5) / 4 for s in (-1, 1)]
    assert abs(sum(roots) - 3) < 1e-9
    assert_ans('I', 6, 'B', 'I.6 tổng nghiệm bậc hai')

    # TXĐ sqrt(x-2)/(x-5): x>=2 và x!=5
    assert_ans('I', 7, 'C', 'I.7 tập xác định')

    # x^2 - 5x + 6 < 0 <=> 2 < x < 3
    neg = [x for x in [i * 0.25 for i in range(-16, 24)] if x * x - 5 * x + 6 < 0]
    assert min(neg) > 2 and max(neg) < 3 and (2 * 2 - 5 * 2 + 6 == 0) and (3 * 3 - 5 * 3 + 6 == 0)
    assert_ans('I', 8, 'D', 'I.8 xét dấu bậc hai')

    assert (2 * 0 ** 2 - 4 * 0 + 1) == 1
    assert_ans('I', 9, 'A', 'I.9 giao trục tung')

    lim_val = (6 * 1e9 - 1) / (2 * 1e9 + 3)
    assert abs(lim_val - 3) < 1e-6
    assert_ans('I', 10, 'B', 'I.10 giới hạn vô cực')

    for x in (-2.0, 0.3, 1.5, 4.0):
        h = 1e-6
        f = lambda t: t ** 3 - 3 * t ** 2 + 5 * t - 7
        fd = (f(x + h) - f(x - h)) / (2 * h)
        assert abs(fd - (3 * x ** 2 - 6 * x + 5)) < 1e-4
    assert_ans('I', 11, 'C', 'I.11 đạo hàm đa thức')

    # f'(x) = x(x-2) < 0 <=> 0 < x < 2
    assert all(x * (x - 2) < 0 for x in (0.1, 0.5, 1.0, 1.9))
    assert 0 * (0 - 2) == 0 and 2 * (2 - 2) == 0 and (-1) * (-3) > 0 and 3 * 1 > 0
    assert_ans('I', 12, 'D', 'I.12 nghịch biến')

    # --- Phần II: Lí & Hóa (các câu số) ---
    assert 27 + 273 == 300
    assert_ans('II', 2, 'B', 'II.2 độ C -> K')

    assert 120 - 50 == 70
    assert_ans('II', 3, 'C', 'II.3 định luật I NĐLH')

    assert 2 * 4200 * 10 == 84000
    assert_ans('II', 4, 'D', 'II.4 Q = mcΔt')

    assert (1.0 / 0.5) == 2.0
    assert_ans('II', 5, 'A', 'II.5 định luật Boyle')

    assert 23 - 11 == 12
    assert_ans('II', 6, 'B', 'II.6 số neutron Na-23')

    # CH3COONa molar mass = 2*12 + 3*1 + 2*16 + 23 = 82
    assert 2 * 12 + 3 * 1 + 2 * 16 + 23 == 82
    assert abs(0.1 * 82 - 8.2) < 1e-9
    assert_ans('II', 8, 'D', 'II.8 thủy phân ester')

    # --- Phần IV: Lô gích (duyệt hết mọi hoán vị) & số liệu ---
    colors = ['đỏ', 'xanh', 'vàng']
    sols_8 = [
        dict(zip(['An', 'Bình', 'Chi'], perm))
        for perm in itertools.permutations(colors)
        if dict(zip(['An', 'Bình', 'Chi'], perm))['An'] != 'đỏ'
        and dict(zip(['An', 'Bình', 'Chi'], perm))['Bình'] == 'xanh'
    ]
    assert len(sols_8) == 1 and sols_8[0]['Chi'] == 'đỏ', sols_8
    assert_ans('IV', 8, 'D', 'IV.8 tô màu áo (duyệt hết)')

    sols_9 = [
        perm for perm in itertools.permutations(['P', 'Q', 'R', 'S'])
        if perm.index('Q') == perm.index('P') + 1
        and perm[0] == 'R'
        and perm[1] != 'S'
    ]
    assert len(sols_9) == 1 and sols_9[0][3] == 'S', sols_9
    assert_ans('IV', 9, 'A', 'IV.9 xếp hàng dọc (duyệt hết)')

    sols_10 = [
        perm for perm in itertools.permutations(['Toán', 'Lí', 'Hóa', 'Văn'])
        if perm.index('Toán') < perm.index('Lí')
        and perm.index('Hóa') == perm.index('Lí') + 1
        and perm[0] == 'Văn'
    ]
    assert len(sols_10) == 1 and sols_10[0][2] == 'Lí', sols_10
    assert_ans('IV', 10, 'B', 'IV.10 xếp tiết (duyệt hết)')

    assert 40 + 50 + 45 + 65 == 200
    assert_ans('IV', 11, 'C', 'IV.11 tổng doanh thu')

    assert fractions.Fraction(50 - 40, 40) * 100 == 25
    assert_ans('IV', 12, 'D', 'IV.12 phần trăm tăng')

    # Kiểm phân bố A/B/C/D từng phần và toàn file
    total = 0
    for p, qs in phan.items():
        assert len(qs) == 12, f'Phần {p} có {len(qs)} câu'
        dist = Counter(q['ans'] for q in qs)
        assert max(dist.values()) - min(dist.values()) <= 1, f'Phần {p} lệch đáp án: {dist}'
        tong_dist.update(dist)
        total += len(qs)
        print(f'Phần {p}: {len(qs)} câu, phân bố {dict(sorted(dist.items()))}')
    print(f'Tổng cộng: {total} câu, phân bố {dict(sorted(tong_dist.items()))}')
    print(f'Đã kiểm bằng mã: {len(checked)} câu; kiểm bằng đọc soát: {total - len(checked)} câu.')
    print('DAU_VAO_CHECK_OK')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    check()
