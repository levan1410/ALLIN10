# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-2.txt (Bài 1.3 - 1.6).

Không dùng thư viện ngoài (chỉ stdlib: fractions, math, pathlib, re, sys).
Đọc trực tiếp du-lieu/toan-12/nen-2.txt, đối chiếu từng kết quả với phép tính
độc lập bằng Fraction / đa thức chính xác / giải phương trình bậc nhất & bậc hai.
Sai bất kì mục nào -> in lỗi và thoát mã 1.
"""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
NEN2 = ROOT / "du-lieu" / "toan-12" / "nen-2.txt"
MON = ROOT / "du-lieu" / "toan-12" / "mon.txt"

ERRORS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


# ---------------------------------------------------------------------------
# Bộ tính đa thức 1 biến x (hệ số Fraction) + kiểm chứng nhiều điểm
# ---------------------------------------------------------------------------
def poly_clean(p: dict[int, Fraction]) -> dict[int, Fraction]:
    return {deg: coef for deg, coef in p.items() if coef != 0}


def poly_add(a: dict[int, Fraction], b: dict[int, Fraction]) -> dict[int, Fraction]:
    res = dict(a)
    for d, c in b.items():
        res[d] = res.get(d, Fraction(0)) + c
    return poly_clean(res)


def poly_sub(a: dict[int, Fraction], b: dict[int, Fraction]) -> dict[int, Fraction]:
    return poly_add(a, {d: -c for d, c in b.items()})


def poly_mul(a: dict[int, Fraction], b: dict[int, Fraction]) -> dict[int, Fraction]:
    res: dict[int, Fraction] = {}
    for d1, c1 in a.items():
        for d2, c2 in b.items():
            res[d1 + d2] = res.get(d1 + d2, Fraction(0)) + c1 * c2
    return poly_clean(res)


def poly_eval(p: dict[int, Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for d, c in p.items():
        total += c * (x ** d)
    return total


def poly_const(v: int | Fraction) -> dict[int, Fraction]:
    return poly_clean({0: Fraction(v)})


def poly_x(coef: int | Fraction = 1, deg: int = 1) -> dict[int, Fraction]:
    return poly_clean({deg: Fraction(coef)})


def parse_frac_latex(s: str) -> Fraction:
    """Chuyển chuỗi LaTeX đơn giản như -\\frac{2}{3}, \\frac{-1}{5}, 15 thành Fraction."""
    t = s.strip().strip("$").strip()
    t = re.sub(r"\\left|\\right|\\cdot", "", t).strip()
    t = t.replace("−", "-").replace(" ", "")
    m = re.fullmatch(r"([+-]?)\\frac\{([+-]?\d+)\}\{([+-]?\d+)\}", t)
    if m:
        sign = -1 if m.group(1) == "-" else 1
        return sign * Fraction(int(m.group(2)), int(m.group(3)))
    m2 = re.fullmatch(r"([+-]?\d+)/([+-]?\d+)", t)
    if m2:
        return Fraction(int(m2.group(1)), int(m2.group(2)))
    m3 = re.fullmatch(r"[+-]?\d+", t)
    if m3:
        return Fraction(int(t))
    raise ValueError(f"Không đọc được phân số/số từ: {s!r}")


def parse_poly_latex(s: str) -> dict[int, Fraction]:
    """Đọc đa thức dạng ax^2 + bx + c (chấp nhận cả ngoặc và nhân ngầm)."""
    t = s.strip().strip("$").strip()
    t = t.replace("−", "-").replace(r"\left", "").replace(r"\right", "")
    t = t.replace(r"\cdot", "*")
    # Chèn dấu * cho nhân ngầm: 2x -> 2*x, )( -> )*(, x( -> x*(, 2( -> 2*(
    t = re.sub(r"\s+", "", t)
    t = re.sub(r"(\d)(x|\()", r"\1*\2", t)
    t = re.sub(r"(x|\))(\()", r"\1*\2", t)
    t = re.sub(r"(\))(x|\d)", r"\1*\2", t)
    # Tokenize
    tokens = re.findall(r"\d+|x|\^|\+|\-|\*|\(|\)", t)
    if "".join(tokens) != t:
        raise ValueError(f"Không tách được đa thức từ: {s!r}")
    pos = 0

    def peek() -> str | None:
        return tokens[pos] if pos < len(tokens) else None

    def take(tok: str | None = None) -> str:
        nonlocal pos
        cur = peek()
        if cur is None or (tok is not None and cur != tok):
            raise ValueError(f"Lỗi cú pháp tại {pos} trong {s!r}: mong {tok}, gặp {cur}")
        pos += 1
        return cur

    def parse_expr() -> dict[int, Fraction]:
        val = parse_term()
        while peek() in ("+", "-"):
            op = take()
            rhs = parse_term()
            val = poly_add(val, rhs) if op == "+" else poly_sub(val, rhs)
        return val

    def parse_term() -> dict[int, Fraction]:
        val = parse_unary()
        while peek() == "*":
            take("*")
            val = poly_mul(val, parse_unary())
        return val

    def parse_unary() -> dict[int, Fraction]:
        if peek() == "-":
            take("-")
            return poly_mul(poly_const(-1), parse_unary())
        if peek() == "+":
            take("+")
            return parse_unary()
        return parse_pow()

    def parse_pow() -> dict[int, Fraction]:
        base = parse_atom()
        if peek() == "^":
            take("^")
            exp_tok = take()
            if not exp_tok.isdigit():
                raise ValueError(f"Số mũ không hợp lệ: {exp_tok}")
            exp = int(exp_tok)
            res = poly_const(1)
            for _ in range(exp):
                res = poly_mul(res, base)
            return res
        return base

    def parse_atom() -> dict[int, Fraction]:
        cur = peek()
        if cur is None:
            raise ValueError(f"Thiếu toán hạng trong {s!r}")
        if cur.isdigit():
            return poly_const(int(take()))
        if cur == "x":
            take("x")
            return poly_x(1, 1)
        if cur == "(":
            take("(")
            val = parse_expr()
            take(")")
            return val
        raise ValueError(f"Kí hiệu lạ {cur!r} trong {s!r}")

    out = parse_expr()
    if pos != len(tokens):
        raise ValueError(f"Dư kí hiệu cuối chuỗi: {tokens[pos:]}")
    return out


def same_poly(p1: dict[int, Fraction], p2: dict[int, Fraction]) -> bool:
    if poly_clean(p1) != poly_clean(p2):
        return False
    # Kiểm chứng chéo bằng nhiều điểm thử độc lập
    for xv in (Fraction(-3), Fraction(-1, 2), Fraction(0), Fraction(1), Fraction(2), Fraction(7, 3)):
        if poly_eval(p1, xv) != poly_eval(p2, xv):
            return False
    return True


def solve_linear(a: Fraction, b: Fraction) -> tuple[str, Fraction | None]:
    """Giải a*x + b = 0."""
    if a == 0:
        return ("vo_so_nghiem", None) if b == 0 else ("vo_nghiem", None)
    return ("mot_nghiem", -b / a)


def solve_quadratic(a: Fraction, b: Fraction, c: Fraction) -> tuple[Fraction, list[Fraction]]:
    """Giải a*x^2 + b*x + c = 0 bằng biệt thức Delta."""
    assert a != 0
    delta = b * b - 4 * a * c
    if delta < 0:
        return delta, []
    if delta == 0:
        r = -b / (2 * a)
        assert a * r * r + b * r + c == 0
        return delta, [r]
    # Kiểm tra delta là bình phương số hữu tỉ (tất cả bài trong nen-2.txt đều hữu tỉ)
    sn = math.isqrt(delta.numerator)
    sd = math.isqrt(delta.denominator)
    assert sn * sn == delta.numerator and sd * sd == delta.denominator, f"Delta không chính phương: {delta}"
    sq = Fraction(sn, sd)
    r1 = (-b - sq) / (2 * a)
    r2 = (-b + sq) / (2 * a)
    for r in (r1, r2):
        assert a * r * r + b * r + c == 0
    return delta, sorted([r1, r2])


def parse_roots_latex(s: str) -> list[Fraction]:
    t = s.strip().strip("$").strip()
    parts = [p.strip() for p in re.split(r";", t) if p.strip()]
    roots = []
    for p in parts:
        p = re.sub(r"^x\s*=\s*", "", p)
        roots.append(parse_frac_latex(p))
    return sorted(roots)


def parse_mcq_options(block: str) -> dict[str, str]:
    opts: dict[str, str] = {}
    for letter in "ABCD":
        m = re.search(rf"(?m)^{letter}\.\s*(.+)$", block)
        if m:
            opts[letter] = m.group(1).strip()
    return opts


def main() -> int:
    check(NEN2.exists(), f"Không thấy {NEN2}")
    check(MON.exists(), f"Không thấy {MON}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    raw_nen2 = NEN2.read_bytes()
    raw_mon = MON.read_bytes()
    check(b"\r\n" not in raw_nen2, "du-lieu/toan-12/nen-2.txt còn CRLF!")
    check(b"\r\n" not in raw_mon, "du-lieu/toan-12/mon.txt còn CRLF!")

    text = raw_nen2.decode("utf-8")
    mon_text = raw_mon.decode("utf-8")
    check("File phần nền: nen-1.txt, nen-2.txt" in mon_text, "mon.txt chưa cập nhật File phần nền: nen-1.txt, nen-2.txt")

    # Kiểm từ cấm và câu dài
    banned = ["dễ thấy", "tương tự", "xem hình", "hiển nhiên", "rõ ràng là", "cần kiểm tra lại", "http://", "https://", r"\times", r"\div"]
    for idx, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for kw in banned:
            if kw in low:
                check(False, f"nen-2.txt dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")

    # Tách 4 bài học
    chunks = re.split(r"(?m)^### Bài ", text)
    check(text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"), "Tiêu đề chương đầu file chưa đúng.")
    check(len(chunks) == 5, f"Mong đợi đúng 4 bài, tìm thấy {len(chunks) - 1}")

    lessons: dict[str, str] = {}
    print("=== Thống kê số từ từng bài ===")
    for ch in chunks[1:]:
        first_line = ch.splitlines()[0].strip()
        num = first_line.split(".", 2)[0] + "." + first_line.split(".", 2)[1]
        lessons[num] = ch
        raw_words = len(ch.split())
        no_md = re.sub(r"[|#*_`]", " ", ch)
        no_md = re.sub(r"\\[a-zA-Z]+", " ", no_md)
        no_md = re.sub(r"\$+", " ", no_md)
        clean_words = len(re.findall(r"[0-9A-Za-zÀ-ỹΔ]+", no_md))
        print(f"  Bài {num}: {raw_words} token (tính cả LaTeX/bảng) | {clean_words} từ/số thuần")
        for sec in ["**Cần nhớ**", "**Vì sao**", "**Ví dụ mẫu**", "**Tự làm lại**", "**Luyện tập**", "**Từ khóa tìm video**"]:
            check(sec in ch, f"Bài {num} thiếu mục {sec}")
        # Kiểm số câu mỗi đoạn văn thường <= 4
        for para in ch.split("\n\n"):
            p = para.strip()
            if (
                not p
                or p.startswith("|")
                or p.startswith("$$")
                or p.startswith("-")
                or re.match(r"^\d+\.", p)
                or p.startswith("Câu ")
                or p.startswith("**")
                or p.startswith("Gợi ý")
                or p.startswith("Lời giải")
                or p.startswith("A.")
            ):
                continue
            sents = [s for s in re.split(r"(?<!\d)[.!?](?=\s|$)", p) if s.strip()]
            check(len(sents) <= 4, f"Bài {num} có đoạn văn > 4 câu ({len(sents)}): {p[:80]}...")

    expected_nums = ["1.3", "1.4", "1.5", "1.6"]
    check(sorted(lessons.keys()) == expected_nums, f"Danh sách bài sai: {sorted(lessons.keys())}")

    # Hàm tách 10 câu luyện và ví dụ
    def parse_questions(lesson_text: str, lesson_id: str) -> dict[int, dict[str, str]]:
        lt_part = lesson_text.split("**Luyện tập**", 1)[1].split("**Từ khóa tìm video**", 1)[0]
        parts = re.split(r"(?m)^(?=Câu\s+\d+\.)", lt_part.strip())
        qs: dict[int, dict[str, str]] = {}
        level_count = {"Rất dễ": 0, "Dễ": 0, "Vừa": 0}
        for p in parts:
            p = p.strip()
            if not p:
                continue
            m = re.match(r"^Câu\s+(\d+)\.\s*\[(Rất dễ|Dễ|Vừa)\]\s*(.+?)(?=\nGợi ý 1:)", p, flags=re.S)
            check(m is not None, f"Bài {lesson_id} lỗi cấu trúc câu: {p[:60]}")
            if not m:
                continue
            qnum = int(m.group(1))
            lvl = m.group(2)
            stem = m.group(3).strip()
            level_count[lvl] += 1
            m_da = re.search(r"(?m)^Đáp án:\s*(.+)$", p)
            m_g1 = re.search(r"(?m)^Gợi ý 1:\s*(.+)$", p)
            m_g2 = re.search(r"(?m)^Gợi ý 2:\s*(.+)$", p)
            m_ns = re.search(r"(?m)^Nếu sai:\s*(.+)$", p)
            check(all([m_da, m_g1, m_g2, m_ns]), f"Bài {lesson_id} Câu {qnum} thiếu Gợi ý/Đáp án/Nếu sai")
            qs[qnum] = {
                "level": lvl,
                "stem": stem,
                "dap_an": m_da.group(1).strip() if m_da else "",
                "block": p,
            }
        check(len(qs) == 10, f"Bài {lesson_id} phải có 10 câu luyện, thực tế {len(qs)}")
        check(level_count == {"Rất dễ": 4, "Dễ": 4, "Vừa": 2}, f"Bài {lesson_id} phân bố mức độ sai: {level_count}")
        return qs

    def assert_text_contains(lesson_id: str, label: str, section_text: str, needle: str) -> None:
        check(needle in section_text, f"Bài {lesson_id} [{label}] không thấy kết quả '{needle}' trong văn bản.")

    def section_of(lesson_id: str, start_marker: str, end_marker: str) -> str:
        t = lessons[lesson_id]
        return t.split(start_marker, 1)[1].split(end_marker, 1)[0]

    verified_examples = 0
    verified_tut = 0
    verified_practice = 0
    mcq_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    ds_dist = {"Đúng": 0, "Sai": 0}

    # -----------------------------------------------------------------------
    # BÀI 1.3: PHÂN SỐ
    # -----------------------------------------------------------------------
    vd13 = section_of("1.3", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl13 = section_of("1.3", "**Tự làm lại**", "**Luyện tập**")
    # 3 ví dụ (5 phép tính)
    ex13 = [
        ("VD1a", Fraction(-18, 24), r"-\frac{3}{4}"),
        ("VD1b", Fraction(15, -25), r"-\frac{3}{5}"),
        ("VD2a", Fraction(1, 4) + Fraction(5, 6), r"\frac{13}{12}"),
        ("VD2b", Fraction(2, 3) - Fraction(3, 5), r"\frac{1}{15}"),
        ("VD3", (Fraction(1, 2) - Fraction(2, 3)) / Fraction(5, 6), r"-\frac{1}{5}"),
    ]
    for label, expected, tex in ex13:
        check(parse_frac_latex(tex) == expected, f"Bài 1.3 {label} tính sai: {tex} != {expected}")
        assert_text_contains("1.3", label, vd13, tex)
    verified_examples += 3

    tl13_val = (Fraction(5, 6) - Fraction(1, 4)) / Fraction(7, 8)
    check(tl13_val == Fraction(2, 3), f"Bài 1.3 Tự làm lại: {tl13_val}")
    assert_text_contains("1.3", "Tự làm lại", tl13, r"B = \frac{2}{3}")
    verified_tut += 1

    q13 = parse_questions(lessons["1.3"], "1.3")
    expected_13_num = {
        1: Fraction(-12, 18),
        2: Fraction(5, 9) + Fraction(1, 9),
        4: Fraction(3 * 20, 4),
        5: Fraction(3, 4) - Fraction(5, 6),
        6: Fraction(-4, 9) * Fraction(3, 8),
        7: Fraction(5, 6) / Fraction(-10, 9),
        9: Fraction(2) - (Fraction(1, 3) + Fraction(3, 4)),
    }
    for qnum, exp in expected_13_num.items():
        got = parse_frac_latex(q13[qnum]["dap_an"])
        check(got == exp, f"Bài 1.3 Câu {qnum}: file='{q13[qnum]['dap_an']}' ({got}) != {exp}")
        # Kiểm tra đã tối giản
        raw_da = q13[qnum]["dap_an"]
        if r"\frac" in raw_da:
            m = re.fullmatch(r"\$-?\\frac\{(\d+)\}\{(\d+)\}\$", raw_da)
            check(m is not None and math.gcd(int(m.group(1)), int(m.group(2))) == 1, f"Bài 1.3 Câu {qnum} chưa tối giản: {raw_da}")
        verified_practice += 1

    # Câu 3 Đúng/Sai
    check(Fraction(1, 2) + Fraction(1, 3) != Fraction(2, 5), "Bài 1.3 Câu 3 kiểm logic")
    check(q13[3]["dap_an"] == "Sai", f"Bài 1.3 Câu 3 đáp án sai: {q13[3]['dap_an']}")
    ds_dist[q13[3]["dap_an"]] += 1
    verified_practice += 1

    # Câu 8 MCQ (BCNN(4, 6, 12))
    lcm_8 = math.lcm(4, 6, 12)
    opts_13_8 = parse_mcq_options(q13[8]["stem"])
    da_13_8 = q13[8]["dap_an"]
    check(da_13_8 in opts_13_8 and parse_frac_latex(opts_13_8[da_13_8]) == lcm_8, f"Bài 1.3 Câu 8 sai: {da_13_8}")
    mcq_dist[da_13_8] += 1
    verified_practice += 1

    # Câu 10 MCQ (2/3 + 4/5 : (-2/5))
    val_13_10 = Fraction(2, 3) + Fraction(4, 5) / Fraction(-2, 5)
    opts_13_10 = parse_mcq_options(q13[10]["stem"])
    da_13_10 = q13[10]["dap_an"]
    check(da_13_10 in opts_13_10 and parse_frac_latex(opts_13_10[da_13_10]) == val_13_10, f"Bài 1.3 Câu 10 sai: {da_13_10}")
    mcq_dist[da_13_10] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.4: ĐA THỨC & BA HẰNG ĐẲNG THỨC
    # -----------------------------------------------------------------------
    vd14 = section_of("1.4", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl14 = section_of("1.4", "**Tự làm lại**", "**Luyện tập**")
    ex14 = [
        ("VD1", "3x(x - 4) - 2x^2 + 5x", "x^2 - 7x"),
        ("VD2a", "(x + 5)^2", "x^2 + 10x + 25"),
        ("VD2b", "(2x - 3)^2", "4x^2 - 12x + 9"),
        ("VD2c", "(x - 4)(x + 4)", "x^2 - 16"),
        ("VD3", "(x + 2)^2 - (x - 1)(x + 3)", "2x + 7"),
    ]
    for label, expr, ans in ex14:
        check(same_poly(parse_poly_latex(expr), parse_poly_latex(ans)), f"Bài 1.4 {label} sai: {expr} != {ans}")
        assert_text_contains("1.4", label, vd14, ans)
    verified_examples += 3

    tl14_expr = parse_poly_latex("(x - 3)^2 - (x + 2)(x - 5)")
    tl14_ans = parse_poly_latex("-3x + 19")
    check(same_poly(tl14_expr, tl14_ans), "Bài 1.4 Tự làm lại sai")
    assert_text_contains("1.4", "Tự làm lại", tl14, "= -3x + 19")
    verified_tut += 1

    q14 = parse_questions(lessons["1.4"], "1.4")
    ex14_q = {
        1: "5x^2 - 3x - 2x^2 + 7x",
        2: "-2x(x - 4)",
        3: "(x + 3)^2",
        5: "(2x - 1)^2",
        6: "(3x - 2)(3x + 2)",
        7: "(x + 2)(x - 5)",
        9: "(x + 1)^2 - (x - 2)(x + 2)",
    }
    for qnum, expr in ex14_q.items():
        p_exp = parse_poly_latex(expr)
        p_got = parse_poly_latex(q14[qnum]["dap_an"])
        check(same_poly(p_exp, p_got), f"Bài 1.4 Câu {qnum}: {q14[qnum]['dap_an']} != {expr}")
        verified_practice += 1

    # Câu 4 Đúng/Sai
    check(not same_poly(parse_poly_latex("(x - 4)^2"), parse_poly_latex("x^2 - 16")), "Bài 1.4 Câu 4 kiểm logic")
    check(q14[4]["dap_an"] == "Sai", f"Bài 1.4 Câu 4 sai: {q14[4]['dap_an']}")
    ds_dist[q14[4]["dap_an"]] += 1
    verified_practice += 1

    # Câu 8 MCQ (x^2 - 25)
    opts_14_8 = parse_mcq_options(q14[8]["stem"])
    da_14_8 = q14[8]["dap_an"]
    target_14_8 = parse_poly_latex("x^2 - 25")
    matching_14_8 = [k for k, v in opts_14_8.items() if same_poly(parse_poly_latex(v), target_14_8)]
    check(matching_14_8 == [da_14_8], f"Bài 1.4 Câu 8 đáp án duy nhất sai: {matching_14_8} vs {da_14_8}")
    mcq_dist[da_14_8] += 1
    verified_practice += 1

    # Câu 10 MCQ ((2x + 1)^2 - 4x(x + 1) tại x = 2026)
    p_14_10 = parse_poly_latex("(2x + 1)^2 - 4x(x + 1)")
    val_14_10 = poly_eval(p_14_10, Fraction(2026))
    opts_14_10 = parse_mcq_options(q14[10]["stem"])
    da_14_10 = q14[10]["dap_an"]
    check(val_14_10 == 1 and parse_frac_latex(opts_14_10[da_14_10]) == val_14_10, f"Bài 1.4 Câu 10 sai: {val_14_10}")
    mcq_dist[da_14_10] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.5: PHƯƠNG TRÌNH BẬC NHẤT MỘT ẨN
    # -----------------------------------------------------------------------
    vd15 = section_of("1.5", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl15 = section_of("1.5", "**Tự làm lại**", "**Luyện tập**")
    # Giải bằng kiểm chứng trực tiếp hàm f(x) = VT - VP = a*x + b
    ex15 = [
        ("VD1a", lambda x: (3 * x - 7) - 8, Fraction(5), "x = 5"),
        ("VD1b", lambda x: (-2 * x + 5) - 11, Fraction(-3), "x = -3"),
        ("VD2", lambda x: 3 * (x - 2) - (x + 4), Fraction(5), "x = 5"),
        ("VD3", lambda x: (2 * x - 1) / 3 - (x + 2) / 2 - 1, Fraction(14), "x = 14"),
    ]
    for label, fn, root, tex in ex15:
        check(fn(root) == 0, f"Bài 1.5 {label}: f({root}) != 0")
        assert_text_contains("1.5", label, vd15, tex)
    verified_examples += 3

    tl15_fn = lambda x: (x + 3) / 2 - (x - 1) / 5 - 2
    check(tl15_fn(Fraction(1)) == 0, "Bài 1.5 Tự làm lại sai")
    assert_text_contains("1.5", "Tự làm lại", tl15, r"x = \frac{3}{3} = 1")
    verified_tut += 1

    q15 = parse_questions(lessons["1.5"], "1.5")
    lin_15 = {
        1: (Fraction(1), Fraction(9 - 4)),
        2: (Fraction(-4), Fraction(-12)),
        3: (Fraction(5), Fraction(-3 - 17)),
        5: (Fraction(7 - 3), Fraction(-5 - 7)),
        6: (Fraction(2 - 1), Fraction(-6 - 1 - 5)),
        7: (Fraction(4 - 2), Fraction(5 - 2)),
        9: (Fraction(1, 2) + Fraction(1, 3), Fraction(-1, 2) + Fraction(2, 3) - 2),
    }
    for qnum, (a, b) in lin_15.items():
        status, root = solve_linear(a, b)
        check(status == "mot_nghiem" and root is not None, f"Bài 1.5 Câu {qnum} không có 1 nghiệm")
        got = parse_roots_latex(q15[qnum]["dap_an"])
        check(len(got) == 1 and got[0] == root, f"Bài 1.5 Câu {qnum}: file={got} != [{root}]")
        # Thay ngược kiểm tra
        check(a * got[0] + b == 0, f"Bài 1.5 Câu {qnum} thay ngược sai")
        verified_practice += 1

    # Câu 4 Đúng/Sai: x = 4 có là nghiệm của 3x - 1 = 2x + 3?
    is_root_4 = (3 * 4 - 1) == (2 * 4 + 3)
    check(is_root_4 and q15[4]["dap_an"] == "Đúng", f"Bài 1.5 Câu 4 sai: {is_root_4}, {q15[4]['dap_an']}")
    ds_dist[q15[4]["dap_an"]] += 1
    verified_practice += 1

    # Câu 8 MCQ: -3x + 6 = 0
    _, root_15_8 = solve_linear(Fraction(-3), Fraction(6))
    da_15_8 = q15[8]["dap_an"]
    opts_15_8 = parse_mcq_options(q15[8]["stem"])
    check(root_15_8 == 2 and da_15_8 == "A" and "x = 2" in opts_15_8["A"], f"Bài 1.5 Câu 8 sai: {root_15_8}, {da_15_8}")
    mcq_dist[da_15_8] += 1
    verified_practice += 1

    # Câu 10 MCQ: 2(x + 3) - 5 = 2x + 4
    status_10, _ = solve_linear(Fraction(2 - 2), Fraction(6 - 5 - 4))
    da_15_10 = q15[10]["dap_an"]
    opts_15_10 = parse_mcq_options(q15[10]["stem"])
    check(status_10 == "vo_nghiem" and da_15_10 == "B" and "vô nghiệm" in opts_15_10["B"], f"Bài 1.5 Câu 10 sai: {status_10}, {da_15_10}")
    mcq_dist[da_15_10] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.6: PHƯƠNG TRÌNH BẬC HAI MỘT ẨN
    # -----------------------------------------------------------------------
    vd16 = section_of("1.6", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl16 = section_of("1.6", "**Tự làm lại**", "**Luyện tập**")
    # Kiểm luôn ví dụ trong phần Vì sao của Bài 1.6: x^2 + 6x + 5 = 0
    vs16 = section_of("1.6", "**Vì sao**", "**Ví dụ mẫu**")
    d_vs, r_vs = solve_quadratic(Fraction(1), Fraction(6), Fraction(5))
    check(d_vs == 16 and r_vs == [Fraction(-5), Fraction(-1)], f"Bài 1.6 Vì sao sai: {d_vs}, {r_vs}")
    assert_text_contains("1.6", "Vì sao", vs16, "x = -1")
    assert_text_contains("1.6", "Vì sao", vs16, "x = -5")

    ex16 = [
        ("VD1a", (1, -5, 0), None, [Fraction(0), Fraction(5)], ["x = 0", "x = 5"]),
        ("VD1b", (2, 0, -18), None, [Fraction(-3), Fraction(3)], ["x = 3", "x = -3"]),
        ("VD2", (1, -5, 6), Fraction(1), [Fraction(2), Fraction(3)], ["= 3", "= 2"]),
        ("VD3", (2, -3, -2), Fraction(25), [Fraction(-1, 2), Fraction(2)], [r"-\frac{1}{2}", "= 2"]),
    ]
    for label, (a, b, c), exp_d, exp_roots, needles in ex16:
        d, rs = solve_quadratic(Fraction(a), Fraction(b), Fraction(c))
        if exp_d is not None:
            check(d == exp_d, f"Bài 1.6 {label} Delta sai: {d} != {exp_d}")
        check(rs == exp_roots, f"Bài 1.6 {label} nghiệm sai: {rs} != {exp_roots}")
        for nd in needles:
            assert_text_contains("1.6", label, vd16, nd)
    verified_examples += 3

    d_tl, rs_tl = solve_quadratic(Fraction(3), Fraction(-5), Fraction(-2))
    check(d_tl == 49 and rs_tl == [Fraction(-1, 3), Fraction(2)], f"Bài 1.6 Tự làm lại sai: {d_tl}, {rs_tl}")
    assert_text_contains("1.6", "Tự làm lại", tl16, r"-\frac{1}{3}")
    assert_text_contains("1.6", "Tự làm lại", tl16, "= 2")
    verified_tut += 1

    q16 = parse_questions(lessons["1.6"], "1.6")
    quad_16 = {
        1: (1, 4, 0),
        2: (1, 0, -16),
        5: (1, -6, 9),
        6: (1, 2, 5),
        7: (1, -1, -6),
        9: (2, 3, -2),
    }
    for qnum, (a, b, c) in quad_16.items():
        d, rs = solve_quadratic(Fraction(a), Fraction(b), Fraction(c))
        da = q16[qnum]["dap_an"]
        if not rs:
            check(da.lower() == "vô nghiệm", f"Bài 1.6 Câu {qnum}: mong Vô nghiệm, gặp '{da}'")
        else:
            got = parse_roots_latex(da)
            check(got == rs, f"Bài 1.6 Câu {qnum}: file={got} != {rs}")
        verified_practice += 1

    # Câu 3: tính Delta của x^2 - 4x + 3 = 0
    d_16_3, _ = solve_quadratic(Fraction(1), Fraction(-4), Fraction(3))
    m_d3 = re.fullmatch(r"\$\\Delta\s*=\s*(-?\d+)\$", q16[3]["dap_an"])
    check(m_d3 is not None and Fraction(int(m_d3.group(1))) == d_16_3, f"Bài 1.6 Câu 3 sai: {q16[3]['dap_an']} vs {d_16_3}")
    verified_practice += 1

    # Câu 4 Đúng/Sai: x^2 - 9 = 0 có đúng hai nghiệm là 3 và -3
    _, rs_16_4 = solve_quadratic(Fraction(1), Fraction(0), Fraction(-9))
    check(rs_16_4 == [Fraction(-3), Fraction(3)] and q16[4]["dap_an"] == "Đúng", f"Bài 1.6 Câu 4 sai: {rs_16_4}, {q16[4]['dap_an']}")
    ds_dist[q16[4]["dap_an"]] += 1
    verified_practice += 1

    # Câu 8 MCQ: Delta của 2x^2 - 5x - 3 = 0
    d_16_8, _ = solve_quadratic(Fraction(2), Fraction(-5), Fraction(-3))
    opts_16_8 = parse_mcq_options(q16[8]["stem"])
    da_16_8 = q16[8]["dap_an"]
    check(da_16_8 in opts_16_8 and parse_frac_latex(opts_16_8[da_16_8]) == d_16_8, f"Bài 1.6 Câu 8 sai: {da_16_8} vs {d_16_8}")
    mcq_dist[da_16_8] += 1
    verified_practice += 1

    # Câu 10 MCQ: x(x - 2) = 3x - 4 <=> x^2 - 5x + 4 = 0
    _, rs_16_10 = solve_quadratic(Fraction(1), Fraction(-5), Fraction(4))
    opts_16_10 = parse_mcq_options(q16[10]["stem"])
    da_16_10 = q16[10]["dap_an"]
    m_set = re.search(r"\\\{([^}]+)\\\}", opts_16_10.get(da_16_10, ""))
    check(m_set is not None and parse_roots_latex(m_set.group(1)) == rs_16_10, f"Bài 1.6 Câu 10 sai: {opts_16_10.get(da_16_10)} vs {rs_16_10}")
    mcq_dist[da_16_10] += 1
    verified_practice += 1

    # Kiểm cân bằng MCQ và Đúng/Sai
    check(mcq_dist == {"A": 2, "B": 2, "C": 2, "D": 2}, f"Phân bố đáp án trắc nghiệm không đều: {mcq_dist}")
    check(ds_dist == {"Đúng": 2, "Sai": 2}, f"Phân bố Đúng/Sai không đều: {ds_dist}")

    total_items = verified_examples + verified_tut + verified_practice
    print("=== Kết quả kiểm đáp án độc lập ===")
    print(f"  Ví dụ mẫu: {verified_examples}/12 (18 phép tính/đáp án con + 1 ví dụ mục Vì sao Bài 1.6)")
    print(f"  Tự làm lại: {verified_tut}/4")
    print(f"  Luyện tập: {verified_practice}/40")
    print(f"  Tổng mục kết quả đã kiểm: {total_items}/56")
    print(f"  Phân bố trắc nghiệm A-D: {mcq_dist}")
    print(f"  Phân bố Đúng/Sai: {ds_dist}")

    if ERRORS:
        print(f"\nPHÁT HIỆN {len(ERRORS)} LỖI:")
        for err in ERRORS:
            print("  -", err)
        return 1

    print("\nĐẠT 100%: không phát hiện lỗi đáp án hay cấu trúc.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
