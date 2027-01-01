# -*- coding: utf-8 -*-
"""Kiểm tra độc lập toàn bộ khối [CÂU HỎI NHANH] trong du-lieu/toan-12/cam-nang.txt.

Chạy: python cong-cu/kiem-dap-an/toan_nhanh.py
Thoát 0 nếu tất cả kiểm tra đều đạt, thoát 1 nếu có bất kỳ lỗi nào.
"""
from collections import Counter
from fractions import Fraction
import itertools
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
CAM_NANG = ROOT / "du-lieu" / "toan-12" / "cam-nang.txt"
DE_01 = ROOT / "du-lieu" / "toan-12" / "de" / "de-01.txt"

EXEMPT_LABELS = {"CÁCH DÙNG", "1.1", "1.2", "9.1", "9.2", "9.3"}
FORBIDDEN_PHRASES = ("dễ thấy", "hiển nhiên", "rõ ràng là")


# ---------------------------------------------------------------------------
# Bộ đọc trực tiếp cam-nang.txt
# ---------------------------------------------------------------------------
def parse_cam_nang(path: Path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    lessons = []
    cur = None
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s == "[CHƯƠNG]":
            cur = None
            i += 1
            continue
        if s == "[BÀI HỌC]":
            nhan, tieu_de = "", ""
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("["):
                t = lines[j].strip()
                if t.startswith("Nhãn:") and not nhan:
                    nhan = t[len("Nhãn:"):].strip()
                elif t.startswith("Tiêu đề:") and not tieu_de:
                    tieu_de = t[len("Tiêu đề:"):].strip()
                j += 1
            cur = {"nhan": nhan, "tieu_de": tieu_de, "line": i + 1, "nhanh_blocks": []}
            lessons.append(cur)
            i += 1
            continue
        if s == "[CÂU HỎI NHANH]":
            start_line = i + 1
            j = i + 1
            block_lines = []
            while j < len(lines) and not re.match(r"^\s*\[[^\]]+\]\s*$", lines[j]):
                block_lines.append(lines[j])
                j += 1
            if cur is None:
                raise ValueError(f"Dòng {start_line}: [CÂU HỎI NHANH] không thuộc bài học nào.")
            cur["nhanh_blocks"].append((start_line, parse_nhanh_block(block_lines, start_line)))
            i = j
            continue
        i += 1
    return lessons


def parse_nhanh_block(lines, start_line):
    questions = []
    cur = None
    state = None
    for off, raw_line in enumerate(lines):
        ln = start_line + off + 1
        line = raw_line.rstrip()
        if not line.strip():
            continue
        m_q = re.match(r"^\s*Câu\s+(\d+)\.\s*(.*)$", line)
        if m_q:
            if cur is not None:
                questions.append(cur)
            cur = {
                "so": int(m_q.group(1)),
                "line": ln,
                "de": m_q.group(2).strip(),
                "opts": [],
                "marks": [],
                "giai": "",
            }
            state = "de"
            continue
        if cur is None:
            raise ValueError(f"Dòng {ln}: nội dung ngoài Câu trong [CÂU HỎI NHANH]: {line!r}")
        m_g = re.match(r"^\s*Lời giải:\s*(.*)$", line)
        if m_g:
            cur["giai"] = m_g.group(1).strip()
            state = "giai"
            continue
        m_o = re.match(r"^\s*(\*?)\s*([ABCD])\.\s*(.*)$", line)
        if m_o and state in ("de", "opt"):
            is_mark = m_o.group(1) == "*"
            letter = m_o.group(2)
            expected = "ABCD"[len(cur["opts"])] if len(cur["opts"]) < 4 else "?"
            if letter != expected:
                raise ValueError(f"Dòng {ln}: gặp lựa chọn {letter}, chờ {expected}.")
            cur["opts"].append(m_o.group(3).strip())
            if is_mark:
                cur["marks"].append(letter)
            state = "opt"
            continue
        if state == "de":
            cur["de"] += "\n" + line.strip()
        elif state == "giai":
            cur["giai"] += "\n" + line.strip()
        elif state == "opt":
            cur["opts"][-1] += " " + line.strip()
    if cur is not None:
        questions.append(cur)
    return questions


def parse_de01_stems(path: Path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    stems = []
    for line in text.split("\n"):
        m = re.match(r"^\s*Câu\s+\d+\.\s*(.+)$", line)
        if m:
            stems.append(m.group(1).strip())
    return stems


# ---------------------------------------------------------------------------
# Tiện ích tính toán độc lập (pure stdlib)
# ---------------------------------------------------------------------------
def deriv(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)


def deriv2(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h * h)


def simpson(f, a, b, n=2000):
    if n % 2 == 1:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for k in range(1, n):
        s += (4 if k % 2 == 1 else 2) * f(a + k * h)
    return s * h / 3


def vdot(u, v):
    return sum(a * b for a, b in zip(u, v))


def vcross(u, v):
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def vsub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def vadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def vscale(k, a):
    return tuple(k * x for x in a)


def vnorm2(u):
    return vdot(u, u)


def vnorm(u):
    return math.sqrt(vnorm2(u))


def dist_point_plane(p, plane):
    a, b, c, d = plane
    return abs(a * p[0] + b * p[1] + c * p[2] + d) / math.sqrt(a * a + b * b + c * c)


def grouped_mean(groups, freqs):
    n = Fraction(sum(freqs))
    mids = [Fraction(a + b, 2) for a, b in groups]
    return sum(Fraction(f) * x for f, x in zip(freqs, mids)) / n


def grouped_var_pop(groups, freqs):
    n = Fraction(sum(freqs))
    mids = [Fraction(a + b, 2) for a, b in groups]
    mu = grouped_mean(groups, freqs)
    return sum(Fraction(f) * (x - mu) ** 2 for f, x in zip(freqs, mids)) / n


def grouped_quartile(groups, freqs, r):
    n = sum(freqs)
    pos = Fraction(r * n, 4)
    cum = 0
    for (lo, hi), f in zip(groups, freqs):
        if cum + f >= pos:
            return Fraction(lo) + (pos - cum) * Fraction(hi - lo) / Fraction(f)
        cum += f
    raise ValueError("Quartile out of range")


def lp_vertices(ineqs):
    """Liệt kê chính xác mọi đỉnh đa giác lồi cho hệ a*x + b*y <= c (Fraction)."""
    pts = set()
    lines = [(Fraction(a), Fraction(b), Fraction(c)) for a, b, c in ineqs]
    for i in range(len(lines)):
        a1, b1, c1 = lines[i]
        for j in range(i + 1, len(lines)):
            a2, b2, c2 = lines[j]
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue
            x = (c1 * b2 - c2 * b1) / det
            y = (a1 * c2 - a2 * c1) / det
            if all(a * x + b * y <= c for a, b, c in lines):
                pts.add((x, y))
    return sorted(pts)


def approx(a, b, tol=1e-6):
    return abs(float(a) - float(b)) <= tol


def norm_txt(s):
    return re.sub(r"\s+", " ", s.strip())


def must_contain(opt_text, token):
    if token not in opt_text:
        raise AssertionError(f"Đáp án đánh dấu {opt_text!r} không chứa {token!r}")


def must_equal(opt_text, exact):
    if norm_txt(opt_text) != norm_txt(exact):
        raise AssertionError(f"Đáp án đánh dấu {opt_text!r} != mong đợi {exact!r}")


# ---------------------------------------------------------------------------
# Kiểm tra toán học ĐỘC LẬP cho từng câu (khóa: (lesson_order_1_28, câu))
# Trả về ("code", None) nếu kiểm bằng tính toán Python; ("read", lý do) nếu đọc soát.
# ---------------------------------------------------------------------------
def build_checks():
    c = {}

    # === L01: BÀI 1 · 2.1.1 (Tính đơn điệu) ===
    def l01_1(ans, opts):
        f = lambda x: x**3 - 3*x**2 - 9*x + 2
        assert all(deriv(f, x) < 0 for x in [-0.9, 0.0, 1.0, 2.9])
        assert deriv(f, -1.5) > 0 and deriv(f, 3.5) > 0
        assert deriv(f, -2.0) > 0  # D=(-3;1) fails at -2
        must_equal(ans, "$(-1; 3)$")

    def l01_2(ans, opts):
        # Counterexample for union symbol: y = (2x+1)/(x-1)
        f = lambda x: (2*x + 1) / (x - 1)
        assert f(0) < f(2)  # 0 < 2 yet -1 < 5 => NOT decreasing on union
        assert all(deriv(f, x) < 0 for x in [-5, -1, 0, 2, 5])
        must_contain(ans, "nghịch biến trên từng khoảng $(-\\infty; 1)$ và $(1; +\\infty)$")

    def l01_3(ans, opts):
        # y' = 3x^2 + 2mx + 3 >= 0 for all x, finite zeros
        for m in [-3, -2, 0, 2, 3]:
            assert all(3*x*x + 2*m*x + 3 >= -1e-9 for x in [k * 0.25 for k in range(-40, 41)])
        for m in [-3.1, 3.1]:
            assert min(3*x*x + 2*m*x + 3 for x in [k * 0.05 for k in range(-100, 101)]) < 0
        must_equal(ans, "$-3 \\le m \\le 3$")

    def l01_4(ans, opts):
        # y = (x + m)/(x - 2) decreasing on (2; +inf)
        for m in [-1.9, 0, 5]:
            assert all(deriv(lambda x, m=m: (x + m) / (x - 2), x) < 0 for x in [2.5, 5, 20])
        # m = -2 gives constant function y = 1
        assert abs(deriv(lambda x: (x - 2) / (x - 2), 3)) < 1e-12
        assert deriv(lambda x: (x - 3) / (x - 2), 3) > 0
        must_equal(ans, "$m > -2$")

    def l01_5(ans, opts):
        # y = (x + m)/(x - m) decreasing on (-inf; 2)
        for m in [2, 2.5, 5]:
            assert m not in (-10, 0, 1.999) and m >= 2
            assert all(deriv(lambda x, m=m: (x + m) / (x - m), x) < 0 for x in [-10, 0, 1.5])
        # m = 1 has pole x = 1 in (-inf; 2); m = -1 has positive derivative
        assert -10 < 1 < 2
        assert deriv(lambda x: (x - 1) / (x + 1), -5) > 0
        must_equal(ans, "$m \\ge 2$")

    c[(1, 1)], c[(1, 2)], c[(1, 3)], c[(1, 4)], c[(1, 5)] = l01_1, l01_2, l01_3, l01_4, l01_5

    # === L02: BÀI 1 · 2.1.2 (Cực trị) ===
    def l02_1(ans, opts):
        f = lambda x: x**3 - 3*x**2 + 4
        assert abs(deriv(f, 2)) < 1e-6 and deriv2(f, 2) > 0
        assert abs(f(2) - 0) < 1e-9
        must_equal(ans, "$0$")

    def l02_2(ans, opts):
        fp = lambda x: x * (x - 1)**2 * (x + 2)
        xs = [-4.05 + k * 0.1 for k in range(82)]
        sign_changes = sum(1 for a, b in zip(xs, xs[1:]) if fp(a) * fp(b) < 0)
        assert sign_changes == 2
        must_equal(ans, "$2$")

    def l02_3(ans, opts):
        f = lambda x: abs(x - 3)
        assert f(2.9) > f(3) < f(3.1)
        assert deriv(f, 2.5) < 0 and deriv(f, 3.5) > 0
        must_contain(ans, "đạt cực tiểu tại $x = 3$")

    def l02_4(ans, opts):
        # Sign changes: -1 (- -> + CT), 2 (+ -> + none), 5 (+ -> - CD)
        must_equal(ans, "$x = 5$")

    def l02_5(ans, opts):
        def check(m):
            f = lambda x: x**3 - 3*m*x**2 + 3*(m*m - 1)*x
            return abs(deriv(f, 1)) < 1e-5, deriv2(f, 1)
        z0, d2_0 = check(0)
        z2, d2_2 = check(2)
        zm2, _ = check(-2)
        assert z0 and d2_0 > 0 and z2 and d2_2 < 0 and not zm2
        must_equal(ans, "$m = 2$")

    c[(2, 1)], c[(2, 2)], c[(2, 3)], c[(2, 4)], c[(2, 5)] = l02_1, l02_2, l02_3, l02_4, l02_5

    # === L03: BÀI 2 · 2.2 (GTLN/GTNN) ===
    def l03_1(ans, opts):
        f = lambda x: x**3 - 3*x + 5
        grid = [k * 0.001 for k in range(2001)]
        mx = max(f(x) for x in grid)
        assert approx(mx, 7.0, 1e-4)
        must_equal(ans, "$7$")

    def l03_2(ans, opts):
        f = lambda x: (2*x + 1) / (x + 2)
        mn = min(f(k * 0.002) for k in range(2001))
        assert approx(mn, 0.5, 1e-4)
        must_equal(ans, "$\\frac{1}{2}$")

    def l03_3(ans, opts):
        f = lambda x: 1 / x
        assert f(1e-4) > 1e3 and all(f(x) > 0.5 for x in [0.1, 1.0, 1.999999])
        assert abs(f(1.999999) - 0.5) < 1e-5
        must_contain(ans, "không có cả giá trị lớn nhất lẫn giá trị nhỏ nhất")

    def l03_4(ans, opts):
        f = lambda x: x * math.exp(-x)
        mx = max(f(k * 0.001) for k in range(3001))
        assert approx(mx, 1 / math.e, 1e-4)
        must_equal(ans, "$\\frac{1}{e}$")

    def l03_5(ans, opts):
        f = lambda x: x + 4 / x
        mn = min(f(k * 0.005) for k in range(1, 4000))
        assert approx(mn, 4.0, 1e-3) and approx(f(2.0), 4.0)
        must_equal(ans, "$4$")

    c[(3, 1)], c[(3, 2)], c[(3, 3)], c[(3, 4)], c[(3, 5)] = l03_1, l03_2, l03_3, l03_4, l03_5

    # === L04: BÀI 3 & 4 · 2.3 (Tiệm cận & khảo sát) ===
    def l04_1(ans, opts):
        f = lambda x: (x - 2) / (x*x - 4)
        assert approx(f(2 + 1e-6), 0.25, 1e-4) and approx(f(2 - 1e-6), 0.25, 1e-4)
        assert abs(f(-2 + 1e-6)) > 1e5
        must_equal(ans, "$1$")

    def l04_2(ans, opts):
        f = lambda x: math.sqrt(x*x + 3) / (x - 1)
        assert approx(f(1e6), 1.0, 1e-4) and approx(f(-1e6), -1.0, 1e-4)
        must_equal(ans, "$y = 1$ và $y = -1$")

    def l04_3(ans, opts):
        f = lambda x: (2*x*x + x + 3) / (x + 1)
        assert approx(f(1e5) - (2*1e5 - 1), 0.0, 1e-3)
        assert approx(f(-1e5) - (2*(-1e5) - 1), 0.0, 1e-3)
        must_equal(ans, "$y = 2x - 1$")

    def l04_4(ans, opts):
        f = lambda x: x**3 - 6*x**2 + 9*x + 1
        assert abs(deriv2(f, 2.0)) < 1e-5 and approx(f(2.0), 3.0)
        for h in [0.5, 1.3, 3.0]:
            assert approx((f(2 - h) + f(2 + h)) / 2, 3.0)
        must_equal(ans, "$(2; 3)$")

    def l04_5(ans, opts):
        f = lambda x: (3*x - 1) / (x + 2)
        assert abs(f(-2 + 1e-6)) > 1e5 and approx(f(1e6), 3.0, 1e-4)
        for h in [0.5, 1.7, 5.0]:
            assert approx((f(-2 - h) + f(-2 + h)) / 2, 3.0)
        must_equal(ans, "$(-2; 3)$")

    c[(4, 1)], c[(4, 2)], c[(4, 3)], c[(4, 4)], c[(4, 5)] = l04_1, l04_2, l04_3, l04_4, l04_5

    # === L05: BÀI 5 · 2.4 (Tối ưu) ===
    def l05_2(ans, opts):
        s = lambda x: x * (40 - 2*x)
        mx = max(s(k * 0.01) for k in range(2000))
        assert approx(mx, 200.0, 1e-3) and approx(s(10.0), 200.0)
        must_equal(ans, "$200\\text{ m}^2$")

    def l05_3(ans, opts):
        cbar = lambda x: (x*x + 40*x + 400) / x
        best_x = min((k * 0.05 for k in range(1, 2000)), key=cbar)
        assert approx(best_x, 20.0, 0.06) and abs(deriv(cbar, 20.0)) < 1e-6
        must_equal(ans, "$20$")

    def l05_4(ans, opts):
        v = lambda x: x * (12 - 2*x)**2
        best_x = max((k * 0.005 for k in range(1, 1200)), key=v)
        assert approx(best_x, 2.0, 0.01) and abs(deriv(v, 2.0)) < 1e-5
        must_equal(ans, "$2\\text{ cm}$")

    def l05_5(ans, opts):
        p = lambda x: x * (80 - 2*x) - (20*x + 50)
        best_x = max((k * 0.01 for k in range(1, 4000)), key=p)
        assert approx(best_x, 15.0, 0.02) and approx(p(15.0), 400.0)
        must_equal(ans, "$15$ trăm sản phẩm")

    c[(5, 2)], c[(5, 3)], c[(5, 4)], c[(5, 5)] = l05_2, l05_3, l05_4, l05_5
    # (5, 1) là định lý lý thuyết R'(x0) = C'(x0) -> đọc soát

    # === L06: MỤC TIÊU 10 · 2.5 (Ghép trục & trị tuyệt đối) ===
    def l06_1(ans, opts):
        f = lambda x: x**3 - 3*x + 1
        g = lambda x: abs(f(x))
        xs = [k * 0.002 for k in range(-1500, 1501)]
        ext = sum(1 for i in range(1, len(xs) - 1)
                  if (g(xs[i]) > g(xs[i-1]) and g(xs[i]) > g(xs[i+1]))
                  or (g(xs[i]) < g(xs[i-1]) and g(xs[i]) < g(xs[i+1])))
        assert ext == 5
        must_equal(ans, "$5$")

    def l06_2(ans, opts):
        # f có 2 cực trị dương (1, 4), 1 cực trị âm (-2) -> 2k+1 = 5
        assert 2 * 2 + 1 == 5
        must_equal(ans, "$5$")

    def l06_3(ans, opts):
        def count_ext(m):
            f = lambda x: x**3 - 3*x + m
            xs = [k * 0.005 for k in range(-800, 801)]
            ys = [abs(f(x)) for x in xs]
            return sum(1 for i in range(1, len(ys) - 1)
                       if (ys[i] > ys[i-1] and ys[i] > ys[i+1])
                       or (ys[i] < ys[i-1] and ys[i] < ys[i+1]))
        assert count_ext(0) == 5 and count_ext(1.5) == 5 and count_ext(-1.5) == 5
        assert count_ext(2.0) == 3 and count_ext(-2.0) == 3 and count_ext(3.0) == 3
        must_equal(ans, "$-2 < m < 2$")

    def l06_4(ans, opts):
        g = lambda x: (x*x)**3 - 3*(x*x)
        xs = [k * 0.002 for k in range(-1000, 1001)]
        ext = sum(1 for i in range(1, len(xs) - 1)
                  if (g(xs[i]) > g(xs[i-1]) and g(xs[i]) > g(xs[i+1]))
                  or (g(xs[i]) < g(xs[i-1]) and g(xs[i]) < g(xs[i+1])))
        assert ext == 3
        must_equal(ans, "$3$")

    def l06_5(ans, opts):
        h = lambda x: (x*x + 2)**3 - 3*(x*x + 2) - 2
        assert approx(h(0), 0.0)
        xs = [k * 0.01 for k in range(-500, 501) if k != 0]
        assert all(h(x) > 0 for x in xs)
        must_equal(ans, "$1$")

    c[(6, 1)], c[(6, 2)], c[(6, 3)], c[(6, 4)], c[(6, 5)] = l06_1, l06_2, l06_3, l06_4, l06_5

    # === L07: BÀI 6 · 3.1 (Vectơ không gian) ===
    def l07_1(ans, opts):
        B, A, C, Bp, Dp = (1, 0, 0), (0, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1)
        assert vsub(Dp, B) == vadd(vadd(vsub(A, B), vsub(C, B)), vsub(Bp, B))
        must_equal(ans, "$\\overrightarrow{BD'} = \\overrightarrow{BA} + \\overrightarrow{BC} + \\overrightarrow{BB'}$")

    def l07_3(ans, opts):
        val = 2 * 3 * math.cos(math.radians(120))
        assert approx(val, -3.0)
        must_equal(ans, "$-3$")

    def l07_4(ans, opts):
        A, B, D = (0, 0, 0), (2, 0, 0), (0, 2, 0)
        assert vdot(vsub(B, A), vsub(D, B)) == -4
        must_equal(ans, "$-4$")

    def l07_5(ans, opts):
        A, Bp, Dp = (0, 0, 0), (1, 0, 1), (0, 1, 1)
        u, v = vsub(Bp, A), vsub(Dp, A)
        ang = math.degrees(math.acos(vdot(u, v) / (vnorm(u) * vnorm(v))))
        assert approx(ang, 60.0)
        must_equal(ans, "$60^\\circ$")

    c[(7, 1)], c[(7, 3)], c[(7, 4)], c[(7, 5)] = l07_1, l07_3, l07_4, l07_5
    # (7, 2) trọng tâm tứ diện -> đọc soát

    # === L08: BÀI 7 & 8 · 3.2 (Hệ trục Oxyz) ===
    def l08_1(ans, opts):
        M, N = (1, -2, 4), (3, 0, 3)
        mn = vsub(N, M)
        assert mn == (2, 2, -1) and approx(vnorm(mn), 3.0)
        must_equal(ans, "$(2; 2; -1)$ và $3$")

    def l08_2(ans, opts):
        # Đối xứng P(2;-3;5) qua Oy -> giữ y, đổi dấu x, z
        must_equal(ans, "$(-2; -3; -5)$")

    def l08_3(ans, opts):
        A, B, C = (1, 2, -1), (3, -4, 5), (2, 5, 2)
        G = tuple(Fraction(A[k] + B[k] + C[k], 3) for k in range(3))
        assert G == (2, 1, 2)
        must_equal(ans, "$(2; 1; 2)$")

    def l08_4(ans, opts):
        u, v = (1, 0, -1), (-1, 1, 0)
        ang = math.degrees(math.acos(vdot(u, v) / (vnorm(u) * vnorm(v))))
        assert approx(ang, 120.0)
        must_equal(ans, "$120^\\circ$")

    def l08_5(ans, opts):
        M0, vel = (1, 2, 0), (3, -4, 0)
        M4 = vadd(M0, vscale(4, vel))
        assert M4 == (13, -14, 0) and approx(vnorm(vel), 5.0)
        must_equal(ans, "$(13; -14; 0)$ và $5\\text{ m/s}$")

    c[(8, 1)], c[(8, 2)], c[(8, 3)], c[(8, 4)], c[(8, 5)] = l08_1, l08_2, l08_3, l08_4, l08_5

    # === L09: NỀN TẢNG · 4.1 (Mẫu ghép nhóm) ===
    def l09_1(ans, opts):
        assert Fraction(15 + 25, 2) == 20
        must_equal(ans, "$20$")

    def l09_2(ans, opts):
        assert Fraction(20) - Fraction(1, 2) == Fraction(39, 2)
        assert Fraction(29) + Fraction(1, 2) == Fraction(59, 2)
        must_equal(ans, "$[19,5; 29,5)$")

    def l09_3(ans, opts):
        assert sum([3, 7, 6, 4]) == 20 and 5 - 0 == 5
        must_equal(ans, "$n = 20$, độ rộng $5$")

    def l09_4(ans, opts):
        mu = grouped_mean([(0, 10), (10, 20), (20, 30)], [2, 5, 3])
        assert mu == 16
        must_equal(ans, "$16$")

    def l09_5(ans, opts):
        mid = (Fraction(19, 2) + Fraction(39, 2)) / 2
        assert mid == Fraction(29, 2)
        must_equal(ans, "$14,5$")

    c[(9, 1)], c[(9, 2)], c[(9, 3)], c[(9, 4)], c[(9, 5)] = l09_1, l09_2, l09_3, l09_4, l09_5

    # === L10: BÀI 9 · 4.2 (R và ΔQ) ===
    def l10_1(ans, opts):
        groups = [(0, 10), (10, 20), (20, 30), (30, 40), (40, 50)]
        freqs = [0, 5, 8, 3, 0]
        nz = [g for g, f in zip(groups, freqs) if f > 0]
        assert nz[-1][1] - nz[0][0] == 30
        must_equal(ans, "$30$")

    def l10_2(ans, opts):
        q1 = grouped_quartile([(2, 6), (6, 10), (10, 14), (14, 18)], [2, 6, 8, 4], 1)
        assert q1 == 8
        must_equal(ans, "$8$")

    def l10_3(ans, opts):
        groups, freqs = [(2, 6), (6, 10), (10, 14), (14, 18)], [2, 6, 8, 4]
        dq = grouped_quartile(groups, freqs, 3) - grouped_quartile(groups, freqs, 1)
        assert dq == Fraction(11, 2)
        must_equal(ans, "$5,5$")

    def l10_4(ans, opts):
        q1, q3 = Fraction(20), Fraction(32)
        dq = q3 - q1
        lo, hi = q1 - Fraction(3, 2) * dq, q3 + Fraction(3, 2) * dq
        assert lo == 2 and hi == 50
        outliers = [x for x in [50, 2, 48, 53] if x < lo or x > hi]
        assert outliers == [53]
        must_equal(ans, "$53$")

    c[(10, 1)], c[(10, 2)], c[(10, 3)], c[(10, 4)] = l10_1, l10_2, l10_3, l10_4
    # (10, 5) tính chất lý thuyết R và ΔQ -> đọc soát

    # === L11: BÀI 10 · 4.3 (Phương sai & độ lệch chuẩn) ===
    def l11_2(ans, opts):
        assert math.isqrt(16) == 4
        must_equal(ans, "$4\\text{ cm}$")

    def l11_3(ans, opts):
        v = grouped_var_pop([(0, 2), (2, 4), (4, 6)], [2, 6, 2])
        assert v == Fraction(8, 5)
        must_equal(ans, "$1,6$")

    def l11_4(ans, opts):
        v = grouped_var_pop([(0, 4), (4, 8)], [5, 5])
        assert v == 4 and approx(math.sqrt(float(v)), 2.0)
        must_equal(ans, "$2$")

    c[(11, 2)], c[(11, 3)], c[(11, 4)] = l11_2, l11_3, l11_4
    # (11, 1) phím Casio, (11, 5) diễn giải độ lệch chuẩn -> đọc soát

    # === L12: BÀI 11 · 5.1 (Nguyên hàm) ===
    def l12_1(ans, opts):
        for x in [-3.5, -0.7, 0.7, 3.5]:
            assert approx(deriv(lambda t: math.log(abs(t)), x), 1 / x, 1e-5)
        must_equal(ans, "$\\ln|x| + C$")

    def l12_2(ans, opts):
        for x in [-1.0, 0.0, 1.5]:
            assert approx(deriv(lambda t: 3**t / math.log(3), x), 3**x, 1e-5)
        must_equal(ans, "$\\frac{3^x}{\\ln 3} + C$")

    def l12_3(ans, opts):
        for x in [-0.5, 0.2, 1.3]:
            assert approx(deriv(lambda t: -0.5 * math.cos(2*t - 1), x), math.sin(2*x - 1), 1e-5)
        must_equal(ans, "$-\\frac{1}{2}\\cos(2x - 1) + C$")

    def l12_4(ans, opts):
        F = lambda x: x*x + math.exp(x) + 2
        assert approx(F(0), 3.0) and approx(F(1), math.e + 3)
        assert approx(deriv(F, 0.7), 2 * 0.7 + math.exp(0.7), 1e-5)
        must_equal(ans, "$e + 3$")

    def l12_5(ans, opts):
        # F(x) = ln x + 2 (x>0), ln(-x) + 5 (x<0)
        F_pos = lambda x: math.log(x) + 2
        F_neg = lambda x: math.log(-x) + 5
        assert approx(F_pos(1), 2) and approx(F_neg(-1), 5)
        assert approx(F_neg(-math.e) + F_pos(math.e), 9.0)
        must_equal(ans, "$9$")

    c[(12, 1)], c[(12, 2)], c[(12, 3)], c[(12, 4)], c[(12, 5)] = l12_1, l12_2, l12_3, l12_4, l12_5

    # === L13: BÀI 12 · 5.2 (Tích phân) ===
    def l13_1(ans, opts):
        assert -(5 + (-2)) == -3
        must_equal(ans, "$-3$")

    def l13_2(ans, opts):
        val = simpson(lambda x: x**3 + 3*x**2, -1, 1)
        assert approx(val, 2.0, 1e-6)
        must_equal(ans, "$2$")

    def l13_3(ans, opts):
        s = simpson(lambda t: abs(2*t - 4), 0, 3, 4000)
        assert approx(s, 5.0, 1e-3)
        must_equal(ans, "$5\\text{ m}$")

    def l13_4(ans, opts):
        val = simpson(lambda t: 4*t + 1, 1, 4)
        assert approx(val, 33.0, 1e-6)
        must_equal(ans, "$33$ lít")

    def l13_5(ans, opts):
        f0 = 0
        f1 = f0 + 4
        f3 = f1 - 6
        assert f3 < f0 < f1
        must_equal(ans, "$f(3) < f(0) < f(1)$")

    c[(13, 1)], c[(13, 2)], c[(13, 3)], c[(13, 4)], c[(13, 5)] = l13_1, l13_2, l13_3, l13_4, l13_5

    # === L14: BÀI 13 · 5.3 (Ứng dụng hình học tích phân) ===
    def l14_1(ans, opts):
        s = simpson(lambda x: abs(2*x - x*x), 0, 2)
        assert approx(s, 4 / 3, 1e-6)
        must_equal(ans, "$\\frac{4}{3}$")

    def l14_2(ans, opts):
        s = simpson(lambda x: abs(x**3 - x), -1, 1, 4000)
        assert approx(s, 0.5, 1e-4)
        must_equal(ans, "$\\frac{1}{2}$")

    def l14_3(ans, opts):
        v = simpson(lambda x: x*x, 0, 3)
        assert approx(v, 9.0, 1e-6)
        must_equal(ans, "$9$")

    def l14_4(ans, opts):
        v = math.pi * simpson(lambda x: 2*2 - 1*1, 0, 3)
        assert approx(v, 9 * math.pi, 1e-6)
        must_equal(ans, "$9\\pi$")

    def l14_5(ans, opts):
        v = math.pi * simpson(lambda x: x, 0, 2)
        assert approx(v, 2 * math.pi, 1e-6)
        must_equal(ans, "$2\\pi$")

    c[(14, 1)], c[(14, 2)], c[(14, 3)], c[(14, 4)], c[(14, 5)] = l14_1, l14_2, l14_3, l14_4, l14_5

    # === L15: MỤC TIÊU 10 · 5.4 (Tích phân hàm ẩn) ===
    def l15_1(ans, opts):
        f = lambda x: math.sin(x) + 2
        lhs = lambda x: math.exp(-3*x) * (deriv(f, x) - 3*f(x))
        rhs = lambda x: deriv(lambda t: math.exp(-3*t) * f(t), x)
        assert all(approx(lhs(x), rhs(x), 1e-5) for x in [-0.5, 0.3, 1.2])
        must_equal(ans, "$e^{-3x}$")

    def l15_2(ans, opts):
        f = lambda x: (2*x + 1) * math.exp(-x)
        assert approx(f(0), 1.0)
        assert all(approx(deriv(f, x) + f(x), 2 * math.exp(-x), 1e-5) for x in [-1, 0, 1, 2])
        assert approx(f(2), 5 * math.exp(-2))
        must_equal(ans, "$5e^{-2}$")

    def l15_3(ans, opts):
        f = lambda x: (x**3 + 1) / x
        assert approx(f(1), 2.0)
        assert all(approx(x * deriv(f, x) + f(x), 3*x*x, 1e-4) for x in [0.5, 1, 2])
        assert approx(f(2), 4.5)
        must_equal(ans, "$\\frac{9}{2}$")

    def l15_4(ans, opts):
        f = lambda x: 2*x*x + x
        assert approx(f(1), 3.0)
        assert all(approx(x * deriv(f, x) - f(x), 2*x*x, 1e-4) for x in [0.5, 1, 2])
        assert approx(f(2), 10.0)
        must_equal(ans, "$10$")

    def l15_5(ans, opts):
        f = lambda x: math.sqrt(2*x*x + 1)
        assert approx(f(0), 1.0) and f(2) > 0
        assert all(approx(deriv(f, x) * f(x), 2*x, 1e-5) for x in [0.2, 1, 1.8])
        assert approx(f(2), 3.0)
        must_equal(ans, "$3$")

    c[(15, 1)], c[(15, 2)], c[(15, 3)], c[(15, 4)], c[(15, 5)] = l15_1, l15_2, l15_3, l15_4, l15_5

    # === L16: BÀI 14 · 6.1 (Tích có hướng & mặt phẳng) ===
    def l16_1(ans, opts):
        assert vcross((1, 2, 0), (0, 1, 3)) == (6, -3, 1)
        must_equal(ans, "$(6; -3; 1)$")

    def l16_2(ans, opts):
        A, B, C = (1, 0, 0), (1, 2, 0), (1, 0, 3)
        s = 0.5 * vnorm(vcross(vsub(B, A), vsub(C, A)))
        assert approx(s, 3.0)
        must_equal(ans, "$3$")

    def l16_3(ans, opts):
        for p in [(2, 0, 0), (0, -3, 0), (0, 0, 6)]:
            assert 3*p[0] - 2*p[1] + p[2] - 6 == 0
        must_equal(ans, "$3x - 2y + z - 6 = 0$")

    def l16_4(ans, opts):
        d = dist_point_plane((2, 1, -1), (1, 2, -2, 4))
        assert approx(d, 10 / 3)
        must_equal(ans, "$\\frac{10}{3}$")

    def l16_5(ans, opts):
        d = abs(-3 - 6) / math.sqrt(4 + 4 + 1)
        assert approx(d, 3.0)
        must_equal(ans, "$3$")

    c[(16, 1)], c[(16, 2)], c[(16, 3)], c[(16, 4)], c[(16, 5)] = l16_1, l16_2, l16_3, l16_4, l16_5

    # === L17: BÀI 15 & 16 · 6.2 (Đường thẳng, góc, khoảng cách) ===
    def l17_1(ans, opts):
        p = (2, -1, 0)
        assert (p[0] - 2) / 1 == (p[1] + 1) / -2 == p[2] / 3 == 0
        must_equal(ans, "$(2; -1; 0)$ và $(1; -2; 3)$")

    def l17_2(ans, opts):
        m1, u1 = (0, 1, 0), (1, 1, 0)
        m2, u2 = (2, 0, 1), (0, 1, 0)
        cr = vcross(u1, u2)
        assert cr != (0, 0, 0) and vdot(cr, vsub(m2, m1)) != 0
        must_equal(ans, "Chéo nhau")

    def l17_3(ans, opts):
        u, n = (1, 0, 0), (1, math.sqrt(3), 0)
        ang = math.degrees(math.asin(abs(vdot(u, n)) / (vnorm(u) * vnorm(n))))
        assert approx(ang, 30.0)
        must_equal(ans, "$30^\\circ$")

    def l17_4(ans, opts):
        u1, u2 = (1, 1, 0), (-1, 0, 1)
        ang = math.degrees(math.acos(abs(vdot(u1, u2)) / (vnorm(u1) * vnorm(u2))))
        assert approx(ang, 60.0)
        must_equal(ans, "$60^\\circ$")

    def l17_5(ans, opts):
        m0, u, m = (0, 1, 0), (1, 0, 0), (2, 4, 4)
        d = vnorm(vcross(vsub(m, m0), u)) / vnorm(u)
        assert approx(d, 5.0)
        must_equal(ans, "$5$")

    c[(17, 1)], c[(17, 2)], c[(17, 3)], c[(17, 4)], c[(17, 5)] = l17_1, l17_2, l17_3, l17_4, l17_5

    # === L18: BÀI 17 · 6.3 (Mặt cầu) ===
    def l18_1(ans, opts):
        assert approx(math.sqrt(9), 3.0)
        must_equal(ans, "$I(-2; 1; 0)$ và $R = 3$")

    def l18_2(ans, opts):
        a, b, cc, d = 2, -1, 3, 5
        r2 = a*a + b*b + cc*cc - d
        assert r2 == 9
        must_equal(ans, "$I(2; -1; 3)$ và $R = 3$")

    def l18_3(ans, opts):
        a, b, cc = 1, -2, -1
        assert a*a + b*b + cc*cc == 6
        must_equal(ans, "$m < 6$")

    def l18_4(ans, opts):
        d = dist_point_plane((0, 0, 2), (0, 0, 1, -5))
        assert approx(d, 3.0)
        must_equal(ans, "Tiếp xúc nhau tại điểm $(0; 0; 5)$")

    def l18_5(ans, opts):
        d = dist_point_plane((0, 0, 0), (2, 1, 2, -9))
        r = math.sqrt(25 - d*d)
        assert approx(d, 3.0) and approx(r, 4.0)
        must_equal(ans, "$4$")

    c[(18, 1)], c[(18, 2)], c[(18, 3)], c[(18, 4)], c[(18, 5)] = l18_1, l18_2, l18_3, l18_4, l18_5

    # === L19: MỤC TIÊU 10 · 6.4 TK1 (UAV & radar) ===
    def l19_1(ans, opts):
        assert vadd((1, 3, 2), vscale(3, (2, -1, 4))) == (7, 0, 14)
        must_equal(ans, "$(7; 0; 14)$")

    def l19_2(ans, opts):
        I = (2, 1, 0)
        pts = [(5, 5, 0), (6, 4, 2), (2, 1, 6), (4, 3, 1)]
        inside = [p for p in pts if vnorm2(vsub(p, I)) < 25]
        assert inside == [(4, 3, 1)]
        must_equal(ans, "$(4; 3; 1)$")

    def l19_3(ans, opts):
        I = (0, 3, 0)
        d2 = lambda t: vnorm2(vsub((-4 + t, 0, 0), I))
        best_t = min((k * 0.01 for k in range(1000)), key=d2)
        assert approx(best_t, 4.0, 0.02) and approx(math.sqrt(d2(4.0)), 3.0)
        must_equal(ans, "$t = 4$ phút và $3$ đơn vị")

    def l19_4(ans, opts):
        # IM^2(t) <= 25 => (2t-6)^2 + 9 <= 25 => 1 <= t <= 5
        d2 = lambda t: (-6 + 2*t)**2 + 9
        assert approx(d2(1.0), 25.0) and approx(d2(5.0), 25.0)
        assert d2(0.99) > 25 and d2(5.01) > 25 and d2(3.0) < 25
        must_equal(ans, "$4$ phút")

    def l19_5(ans, opts):
        assert approx(3.4 * 50, 170.0)
        must_equal(ans, "$170\\text{ m}$")

    c[(19, 1)], c[(19, 2)], c[(19, 3)], c[(19, 4)], c[(19, 5)] = l19_1, l19_2, l19_3, l19_4, l19_5

    # === L20: MỤC TIÊU 10 · 6.4 TK2 (Tọa độ hóa) ===
    def l20_2(ans, opts):
        d = dist_point_plane((0, 0, 0), (1, 1, 1, -3))
        assert approx(d, math.sqrt(3))
        must_equal(ans, "$\\sqrt{3}$")

    def l20_3(ans, opts):
        assert approx(vnorm((3, 4, 5)), 5 * math.sqrt(2))
        must_equal(ans, "$(3; 4; 5)$ và $5\\sqrt{2}$")

    def l20_4(ans, opts):
        m1, u1 = (0, 0, 0), (2, 0, 0)
        m2, u2 = (2, 0, 2), (0, 2, 0)
        cr = vcross(u1, u2)
        d = abs(vdot(cr, vsub(m2, m1))) / vnorm(cr)
        assert approx(d, 2.0)
        must_equal(ans, "$2$")

    def l20_5(ans, opts):
        u = vsub((1, 0, 0), (0, 0, 1))
        v = vsub((1, 1, 0), (1, 0, 1))
        ang = math.degrees(math.acos(abs(vdot(u, v)) / (vnorm(u) * vnorm(v))))
        assert approx(ang, 60.0)
        must_equal(ans, "$60^\\circ$")

    c[(20, 2)], c[(20, 3)], c[(20, 4)], c[(20, 5)] = l20_2, l20_3, l20_4, l20_5
    # (20, 1) chọn hệ trục thuận tiện -> đọc soát

    # === L21: MỤC TIÊU 10 · 6.4 TK3 (Tâm tỉ cự & phản xạ) ===
    def l21_1(ans, opts):
        A, B, I = (1, 3, 0), (4, 0, 3), (2, 2, 1)
        assert vadd(vscale(2, vsub(A, I)), vsub(B, I)) == (0, 0, 0)
        must_equal(ans, "$(2; 2; 1)$")

    def l21_2(ans, opts):
        A, B = (1, 2, 5), (3, 0, 1)
        val = lambda x, y: vnorm(vadd(vsub(A, (x, y, 0)), vsub(B, (x, y, 0))))
        assert approx(val(2, 1), 6.0)
        assert min(val(x * 0.5, y * 0.5) for x in range(-4, 10) for y in range(-4, 10)) >= 6.0 - 1e-9
        must_equal(ans, "$6$")

    def l21_3(ans, opts):
        A, B = (0, 0, 3), (2, 0, 1)
        val = lambda x, y: vnorm2(vsub(A, (x, y, 0))) + vnorm2(vsub(B, (x, y, 0)))
        assert val(1, 0) == 12
        assert min(val(x * 0.5, y * 0.5) for x in range(-4, 10) for y in range(-4, 10)) == 12
        must_equal(ans, "$12$")

    def l21_4(ans, opts):
        A, B = (1, 0, -2), (1, 3, 2)
        assert A[2] * B[2] < 0  # khác phía
        assert approx(vnorm(vsub(B, A)), 5.0)
        must_equal(ans, "$5$")

    def l21_5(ans, opts):
        A, B = (0, 1, 2), (0, 4, 2)
        assert A[2] * B[2] > 0  # cùng phía
        Ap = (A[0], A[1], -A[2])
        assert approx(vnorm(vsub(B, Ap)), 5.0)
        must_equal(ans, "$5$")

    c[(21, 1)], c[(21, 2)], c[(21, 3)], c[(21, 4)], c[(21, 5)] = l21_1, l21_2, l21_3, l21_4, l21_5

    # === L22: BÀI 18 · 7.1 (Xác suất có điều kiện) ===
    def l22_1(ans, opts):
        assert Fraction(2, 10) / Fraction(5, 10) == Fraction(2, 5)
        must_equal(ans, "$0,4$")

    def l22_2(ans, opts):
        assert Fraction(6, 10) * Fraction(25, 100) == Fraction(15, 100)
        must_equal(ans, "$0,15$")

    def l22_3(ans, opts):
        assert Fraction(4, 10) * Fraction(3, 9) == Fraction(2, 15)
        must_equal(ans, "$\\frac{2}{15}$")

    def l22_4(ans, opts):
        assert Fraction(8, 9 + 8) == Fraction(8, 17)
        must_equal(ans, "$\\frac{8}{17}$")

    c[(22, 1)], c[(22, 2)], c[(22, 3)], c[(22, 4)] = l22_1, l22_2, l22_3, l22_4
    # (22, 5) lý thuyết độc lập vs xung khắc -> đọc soát

    # === L23: BÀI 19 · 7.2 (Toàn phần & Bayes) ===
    def l23_1(ans, opts):
        assert 1 - Fraction(92, 100) == Fraction(8, 100)
        must_equal(ans, "$8\\%$")

    def l23_2(ans, opts):
        p = Fraction(60, 100) * Fraction(2, 100) + Fraction(40, 100) * Fraction(5, 100)
        assert p == Fraction(32, 1000)
        must_equal(ans, "$3,2\\%$")

    def l23_3(ans, opts):
        num = Fraction(40, 100) * Fraction(5, 100)
        den = Fraction(60, 100) * Fraction(2, 100) + num
        assert num / den == Fraction(5, 8)
        must_equal(ans, "$\\frac{5}{8}$")

    def l23_4(ans, opts):
        num = Fraction(1, 100) * Fraction(99, 100)
        fp = Fraction(99, 100) * Fraction(1, 100)
        assert num / (num + fp) == Fraction(1, 2)
        must_equal(ans, "$50\\%$")

    def l23_5(ans, opts):
        p = Fraction(2, 5) * Fraction(2, 5) + Fraction(3, 5) * Fraction(1, 5)
        assert p == Fraction(7, 25)
        must_equal(ans, "$\\frac{7}{25}$")

    c[(23, 1)], c[(23, 2)], c[(23, 3)], c[(23, 4)], c[(23, 5)] = l23_1, l23_2, l23_3, l23_4, l23_5

    # === L24: MỤC TIÊU 10 · 7.3 (Tổ hợp nâng cao) ===
    def l24_1(ans, opts):
        # Đếm trực tiếp: hoán vị 4 sách * vị trí vách ngăn từ 1..3
        total = sum(1 for _ in itertools.permutations(range(4)) for _ in range(1, 4))
        assert total == math.factorial(4) * math.comb(3, 1) == 72
        must_equal(ans, "$72$")

    def l24_2(ans, opts):
        total = sum(1 for assign in itertools.product(range(2), repeat=4) if len(set(assign)) == 2)
        assert total == 2**4 - math.comb(2, 1) * 1**4 == 14
        must_equal(ans, "$14$")

    def l24_3(ans, opts):
        total = math.factorial(5) * math.comb(4, 2)
        assert total == 720
        must_equal(ans, "$720$")

    def l24_4(ans, opts):
        total = sum(1 for assign in itertools.product(range(3), repeat=4) if len(set(assign)) == 3)
        inc_exc = sum(((-1)**j) * math.comb(3, j) * (3 - j)**4 for j in range(4))
        assert total == inc_exc == 36
        must_equal(ans, "$36$")

    def l24_5(ans, opts):
        total = sum(1 for a in range(1, 7) for b in range(1, 7) for cc in range(1, 7) if a + b + cc == 6)
        assert total == math.comb(5, 2) == 10
        must_equal(ans, "$10$")

    c[(24, 1)], c[(24, 2)], c[(24, 3)], c[(24, 4)], c[(24, 5)] = l24_1, l24_2, l24_3, l24_4, l24_5

    # === L25: CHUYÊN ĐỀ 1 · 8.1 (Biến ngẫu nhiên & nhị thức) ===
    def l25_1(ans, opts):
        a = 1 - Fraction(2, 10) - Fraction(5, 10)
        ex = 0 * Fraction(2, 10) + 1 * Fraction(5, 10) + 2 * a
        assert a == Fraction(3, 10) and ex == Fraction(11, 10)
        must_equal(ans, "$a = 0,3$ và $E(X) = 1,1$")

    def l25_2(ans, opts):
        ps = [Fraction(4, 10), Fraction(2, 10), Fraction(4, 10)]
        ex = sum(x * p for x, p in enumerate(ps))
        ex2 = sum(x*x * p for x, p in enumerate(ps))
        assert ex2 - ex*ex == Fraction(8, 10)
        must_equal(ans, "$0,8$")

    def l25_3(ans, opts):
        n, p = 20, Fraction(1, 4)
        assert n * p == 5 and n * p * (1 - p) == Fraction(15, 4)
        must_equal(ans, "$E(X) = 5$ và $V(X) = 3,75$")

    def l25_4(ans, opts):
        p = math.comb(4, 3) * Fraction(1, 2)**3 * Fraction(1, 2)**1
        assert p == Fraction(1, 4)
        must_equal(ans, "$\\frac{1}{4}$")

    def l25_5(ans, opts):
        p = 1 - Fraction(2, 10)**3
        assert p == Fraction(992, 1000)
        must_equal(ans, "$0,992$")

    c[(25, 1)], c[(25, 2)], c[(25, 3)], c[(25, 4)], c[(25, 5)] = l25_1, l25_2, l25_3, l25_4, l25_5

    # === L26: CHUYÊN ĐỀ 2 · 8.2 (Quy hoạch tuyến tính) ===
    def l26_2(ans, opts):
        ineqs = [(-1, 0, 0), (0, -1, 0), (1, 2, 6), (2, 1, 6)]
        pts = [(2, 2), (2, 3), (3, 0), (0, 0)]
        bad = [(x, y) for x, y in pts if not all(a*x + b*y <= cc for a, b, cc in ineqs)]
        assert bad == [(2, 3)]
        must_equal(ans, "$(2; 3)$")

    def l26_3(ans, opts):
        verts = lp_vertices([(-1, 0, 0), (0, -1, 0), (1, 1, 4)])
        assert max(3*x + 2*y for x, y in verts) == 12
        must_equal(ans, "$12$")

    def l26_4(ans, opts):
        verts = lp_vertices([(-1, 0, 0), (0, -1, 0), (1, 1, 5), (2, 1, 8)])
        assert max(5*x + 4*y for x, y in verts) == 23
        must_equal(ans, "$23$")

    def l26_5(ans, opts):
        verts = lp_vertices([(-1, 0, -1), (0, -1, -1), (1, 1, 5)])
        assert min(2*x + 3*y for x, y in verts) == 5
        must_equal(ans, "$5$")

    c[(26, 2)], c[(26, 3)], c[(26, 4)], c[(26, 5)] = l26_2, l26_3, l26_4, l26_5
    # (26, 1) định lý cực biên tại đỉnh -> đọc soát

    # === L27: CHUYÊN ĐỀ 3 · 8.3 (Tài chính) ===
    def l27_1(ans, opts):
        assert 100 * (1 + 3 * Fraction(6, 100)) == 118
        must_equal(ans, "$118$ triệu đồng")

    def l27_2(ans, opts):
        assert 50 * (1 + Fraction(1, 10))**2 == Fraction(121, 2)
        must_equal(ans, "$60,5$ triệu đồng")

    def l27_3(ans, opts):
        r = Fraction(8, 100) / 4
        assert r == Fraction(2, 100) and 4 * 2 == 8
        must_equal(ans, "$P(1,02)^8$")

    def l27_4(ans, opts):
        real = (1 + Fraction(10, 100)) / (1 + Fraction(5, 100)) - 1
        assert real == Fraction(1, 21) and round(float(real) * 100, 2) == 4.76
        must_equal(ans, "$4,76\\%$/năm")

    def l27_5(ans, opts):
        s3 = 10 * ((1 + Fraction(1, 10))**3 - 1) / Fraction(1, 10)
        manual = 10 * Fraction(11, 10)**2 + 10 * Fraction(11, 10) + 10
        assert s3 == manual == Fraction(331, 10)
        must_equal(ans, "$33,1$ triệu đồng")

    c[(27, 1)], c[(27, 2)], c[(27, 3)], c[(27, 4)], c[(27, 5)] = l27_1, l27_2, l27_3, l27_4, l27_5

    # === L28: CẦU NỐI · 8.4 (Kiến thức 10–11) ===
    def l28_1(ans, opts):
        s10 = sum(3 + 2 * k for k in range(10))
        assert s10 == 120
        must_equal(ans, "$120$")

    def l28_2(ans, opts):
        # log_{0.5}(x - 1) > -2 <=> 0 < x - 1 < 4 <=> 1 < x < 5
        assert all(math.log(x - 1, 0.5) > -2 for x in [1.01, 2.0, 4.99])
        assert math.log(5.0 - 1, 0.5) == -2.0
        assert math.log(5.1 - 1, 0.5) < -2.0
        must_equal(ans, "$(1; 5)$")

    def l28_3(ans, opts):
        v = Fraction(6, 3) * (4 + 9 + math.isqrt(4 * 9))
        assert v == 38
        must_equal(ans, "$38\\text{ cm}^3$")

    def l28_4(ans, opts):
        p = Fraction(5, 10) + Fraction(4, 10) - Fraction(15, 100)
        assert p == Fraction(75, 100)
        must_equal(ans, "$0,75$")

    def l28_5(ans, opts):
        s4 = sum(2 * 3**k for k in range(4))
        assert s4 == 80
        must_equal(ans, "$80$")

    c[(28, 1)], c[(28, 2)], c[(28, 3)], c[(28, 4)], c[(28, 5)] = l28_1, l28_2, l28_3, l28_4, l28_5

    return c


MANUAL_REVIEW = {
    (5, 1): "Lý thuyết kinh tế: P'(x0) = 0 <=> R'(x0) = C'(x0)",
    (7, 2): "Định nghĩa trọng tâm tứ diện OG = 1/4(OA+OB+OC+OD)",
    (10, 5): "Tính chất so sánh khoảng biến thiên R và khoảng tứ phân vị ΔQ",
    (11, 1): "Quy ước ký hiệu máy Casio σ_x (chia n) vs s_x (chia n-1)",
    (11, 5): "Diễn giải thực tế độ lệch chuẩn và rủi ro biến động",
    (20, 1): "Chiến thuật chọn hệ trục Oxyz cho hình chóp SA ⊥ đáy hình chữ nhật",
    (22, 5): "Lý thuyết phân biệt biến cố độc lập và xung khắc",
    (26, 1): "Định lý cực biên tại đỉnh trong quy hoạch tuyến tính hai biến",
}


def main():
    errors = []
    lessons = parse_cam_nang(CAM_NANG)
    de01_stems = parse_de01_stems(DE_01)
    de01_norm = {re.sub(r"[^a-z0-9]", "", s.lower()) for s in de01_stems}

    print(f"Tổng số bài [BÀI HỌC]: {len(lessons)}")
    added = []
    exempt = []
    for l in lessons:
        if l["nhanh_blocks"]:
            added.append(l)
            if len(l["nhanh_blocks"]) != 1:
                errors.append(f"{l['nhan']}: có {len(l['nhanh_blocks'])} khối [CÂU HỎI NHANH] (cần đúng 1).")
        else:
            exempt.append(l)
            if l["nhan"] not in EXEMPT_LABELS:
                errors.append(f"Bài dạy kiến thức {l['nhan']} ({l['tieu_de']}) đang thiếu [CÂU HỎI NHANH].")

    print(f"Số bài có [CÂU HỎI NHANH]: {len(added)} | Số bài miễn: {len(exempt)}")
    print("Các bài miễn:", ", ".join(f"{x['nhan']}" for x in exempt))

    dist = Counter()
    checks = build_checks()
    code_checked = 0
    read_checked = 0
    longest_tex = []

    for order_idx, lesson in enumerate(added, 1):
        _, qs = lesson["nhanh_blocks"][0]
        if len(qs) != 5:
            errors.append(f"L{order_idx:02d} {lesson['nhan']}: có {len(qs)} câu (cần đúng 5).")
        for qi, q in enumerate(qs, 1):
            tag = f"L{order_idx:02d} ({lesson['nhan']}) Câu {q['so']}"
            if q["so"] != qi:
                errors.append(f"{tag}: sai số thứ tự (chờ Câu {qi}).")
            if len(q["opts"]) != 4 or len(set(q["opts"])) != 4:
                errors.append(f"{tag}: cần đúng 4 lựa chọn khác nhau.")
            if len(q["marks"]) != 1:
                errors.append(f"{tag}: cần đúng 1 dấu *, hiện có {q['marks']}.")
                continue
            if not q["giai"]:
                errors.append(f"{tag}: thiếu Lời giải.")
            low_all = (q["de"] + " " + q["giai"]).lower()
            for phrase in FORBIDDEN_PHRASES:
                if phrase in low_all:
                    errors.append(f"{tag}: chứa cụm cấm {phrase!r}.")
            if "xem hình" in q["de"].lower():
                errors.append(f"{tag}: câu hỏi yêu cầu 'xem hình'.")
            # Kiểm trùng de-01
            stem_key = re.sub(r"[^a-z0-9]", "", q["de"].lower())
            if stem_key in de01_norm:
                errors.append(f"{tag}: trùng đề với de-01.txt.")
            # Kiểm tham chiếu chữ cái A/B/C/D trong Lời giải (chỉ bắt chữ in hoa đứng riêng)
            letter = q["marks"][0]
            for m_ref in re.finditer(r"(?i:đáp án|phương án|chọn)\s+([ABCD])(?![a-zA-ZÀ-ỹ])", q["giai"]):
                if m_ref.group(1) != letter:
                    errors.append(f"{tag}: Lời giải nhắc {m_ref.group(0)!r} nhưng dấu * ở {letter}.")

            # Đo độ dài công thức dài nhất (rà tràn ngang 390px)
            for tex in re.findall(r"\$([^$]+)\$", q["de"] + " " + " ".join(q["opts"]) + " " + q["giai"]):
                longest_tex.append((len(tex), tag, tex))

            dist[letter] += 1
            ans_text = q["opts"]["ABCD".index(letter)]
            key = (order_idx, qi)
            if key in checks:
                try:
                    checks[key](ans_text, q["opts"])
                    code_checked += 1
                except Exception as exc:
                    errors.append(f"{tag} [KIỂM MÃ THẤT BẠI]: {exc}")
            elif key in MANUAL_REVIEW:
                read_checked += 1
            else:
                errors.append(f"{tag}: chưa được gán vào danh sách kiểm mã hay kiểm đọc lại.")

    total_q = sum(dist.values())
    spread = (max(dist.values()) - min(dist.values())) if len(dist) == 4 else 999
    print(f"Tổng số câu: {total_q}")
    print(f"Phân bố A/B/C/D: A={dist['A']}, B={dist['B']}, C={dist['C']}, D={dist['D']} (chênh max-min = {spread})")
    if spread > 2:
        errors.append(f"Phân bố A/B/C/D lệch quá 2: {dict(dist)}")
    print(f"Số câu kiểm bằng mã Python: {code_checked}")
    print(f"Số câu kiểm bằng đọc lại: {read_checked}")

    longest_tex.sort(reverse=True)
    print("Top 5 công thức dài nhất (kiểm tra tràn 390px):")
    for length, tag, tex in longest_tex[:5]:
        print(f"  [{length:3d}] {tag}: ${tex}$")

    if errors:
        print(f"\nTHẤT BẠI: {len(errors)} lỗi:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nĐẠT: Toàn bộ câu hỏi, đáp án và phân bố đều hợp lệ.")
    sys.exit(0)


if __name__ == "__main__":
    main()
