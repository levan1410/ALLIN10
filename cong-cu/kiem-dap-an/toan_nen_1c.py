# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-4.txt (Bài 1.11 - 1.14).

Chỉ dùng thư viện chuẩn Python (fractions, math, pathlib, re, sys).
Đọc trực tiếp du-lieu/toan-12/nen-4.txt, tính độc lập mọi kết quả của Ví dụ mẫu,
Tự làm lại, bảng phần Vì sao và 40 câu luyện tập bằng:
- sai phân trung tâm độ chính xác cao so sánh tại nhiều điểm thử;
- phép tính đại số chính xác với phân số (Fraction) cho đa thức/phân thức;
- xét dấu đạo hàm và kiểm định đơn điệu f(x1) < f(x2) / f(x1) > f(x2) trên từng khoảng BBT;
- kiểm duy nhất đáp án đúng cho trắc nghiệm A-D và cân bằng A/B/C/D, Đúng/Sai.
Sai bất kì mục nào -> in lỗi và thoát mã 1.
"""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
NEN4 = ROOT / "du-lieu" / "toan-12" / "nen-4.txt"
MON = ROOT / "du-lieu" / "toan-12" / "mon.txt"
SELF_PY = Path(__file__).resolve()

ERRORS: list[str] = []
INF = float("inf")
NINF = float("-inf")


def check(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


# ---------------------------------------------------------------------------
# Bộ phân tích biểu thức LaTeX đơn giản -> hàm số thực để so khớp tại nhiều điểm
# ---------------------------------------------------------------------------
def _strip_outer(s: str) -> str:
    return s.strip().strip("$").strip()


def _replace_frac_sqrt(s: str) -> str:
    t = s.replace("{,}", ".").replace("−", "-")
    t = re.sub(r"\\left|\\right|\\cdot|\\,|\\;|\\quad|\\qquad", lambda m: "*" if m.group(0) == r"\cdot" else " ", t)
    # Lặp để xử lí lồng nhau
    prev = None
    while prev != t:
        prev = t
        t = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
        t = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"math.sqrt(\1)", t)
    return t


def latex_to_expr(s: str) -> str:
    """Chuyển biểu thức LaTeX trong Đáp án sang biểu thức Python an toàn."""
    t = _strip_outer(s)
    t = _replace_frac_sqrt(t)
    t = re.sub(r"\^\s*\{([^{}]*)\}", r"**(\1)", t)
    t = re.sub(r"\^\s*(-?\d+|[a-zA-Z])", r"**(\1)", t)
    t = t.replace("{", "(").replace("}", ")")
    t = t.replace(" ", "")
    # Nhân ngầm: 2x -> 2*x, 2( -> 2*(, )( -> )*(, )x -> )*x, x( -> x*(, 2math. -> 2*math.
    t = re.sub(r"(\d)(x|math\.|\()", r"\1*\2", t)
    t = re.sub(r"(\))(\d|x|math\.|\()", r"\1*\2", t)
    t = re.sub(r"(x)(\(|math\.|\d)", r"\1*\2", t)
    return t


def eval_latex_fn(s: str, x: float) -> float:
    expr = latex_to_expr(s)
    return float(eval(expr, {"__builtins__": {}, "math": math}, {"x": x}))


def central_diff(f, x: float, h: float = 1e-6) -> float:
    return (f(x + h) - f(x - h)) / (2.0 * h)


def check_derivative_expr(ans_latex: str, f, test_xs: list[float], label: str, tol: float = 1e-5) -> None:
    for x in test_xs:
        got = eval_latex_fn(ans_latex, x)
        exp = central_diff(f, x)
        check(
            abs(got - exp) <= tol * max(1.0, abs(exp)),
            f"{label}: đạo hàm {ans_latex!r} tại x={x} cho {got:.8g}, sai phân cho {exp:.8g}",
        )


def parse_num(s: str) -> Fraction:
    t = _strip_outer(s)
    t = t.replace("−", "-").replace(" ", "").replace("{,}", ".")
    m = re.fullmatch(r"([+-]?)\\frac\{([+-]?\d+)\}\{([+-]?\d+)\}", t)
    if m:
        sign = -1 if m.group(1) == "-" else 1
        return sign * Fraction(int(m.group(2)), int(m.group(3)))
    if re.fullmatch(r"[+-]?\d+(\.\d+)?", t):
        return Fraction(t)
    m2 = re.fullmatch(r"([+-]?\d+)/([+-]?\d+)", t)
    if m2:
        return Fraction(int(m2.group(1)), int(m2.group(2)))
    raise ValueError(f"Không đọc được số từ: {s!r}")


def parse_num_list(s: str) -> list[Fraction]:
    t = _strip_outer(s)
    parts = [p.strip() for p in t.split(";") if p.strip()]
    return sorted(parse_num(p) for p in parts)


def parse_endpoint(s: str) -> float | Fraction:
    t = s.strip().replace(" ", "").replace("−", "-")
    if t in (r"+\infty", r"\infty", "+∞", "∞"):
        return INF
    if t in (r"-\infty", "-∞"):
        return NINF
    return parse_num(t)


def parse_interval(s: str) -> tuple[bool, float | Fraction, float | Fraction, bool]:
    t = _strip_outer(s).replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"([\[(])([^;]+);([^\]\)]+)([\])])", t)
    if not m:
        raise ValueError(f"Không đọc được khoảng/đoạn: {s!r}")
    return (m.group(1) == "[", parse_endpoint(m.group(2)), parse_endpoint(m.group(3)), m.group(4) == "]")


def parse_interval_list(s: str) -> list[tuple]:
    t = _strip_outer(s)
    # Tách theo '; ' nằm ngoài dấu ngoặc
    items: list[str] = []
    depth = 0
    buf = ""
    for ch in t:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == ";" and depth == 0:
            items.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        items.append(buf.strip())
    return sorted(parse_interval(x) for x in items)


def parse_ab_parts(s: str) -> dict[str, str]:
    t = s.strip()
    m = re.fullmatch(r"a\)\s*(.+?);\s*b\)\s*(.+)", t)
    if not m:
        raise ValueError(f"Không tách được a)/b) từ: {s!r}")
    return {"a": m.group(1).strip(), "b": m.group(2).strip()}


def parse_mcq_options(block: str) -> dict[str, str]:
    opts: dict[str, str] = {}
    for letter in "ABCD":
        m = re.search(rf"(?m)^{letter}\.\s*(.+)$", block)
        if m:
            opts[letter] = m.group(1).strip()
    return opts


def verify_monotonic_on_interval(f, fprime, iv: tuple, direction: str, label: str) -> None:
    """Kiểm độc lập f'(x) cùng dấu và f(x1) < f(x2) (hoặc >) trên nhiều cặp điểm trong khoảng."""
    lo_inc, lo, hi, hi_inc = iv
    a = -6.0 if lo == NINF else float(lo) + 0.05
    b = 6.0 if hi == INF else float(hi) - 0.05
    if lo != NINF and hi != INF:
        span = float(hi) - float(lo)
        a = float(lo) + 0.05 * span
        b = float(hi) - 0.05 * span
    steps = 12
    xs = [a + (b - a) * i / steps for i in range(steps + 1)]
    for x in xs:
        d_num = central_diff(f, x)
        d_ex = fprime(x)
        check(abs(d_num - d_ex) <= 1e-4 * max(1.0, abs(d_ex)), f"{label}: sai phân f'({x:.2f}) lệch")
        if direction == "inc":
            check(d_ex >= -1e-9, f"{label}: tại x={x:.2f} cần f'>=0 nhưng ra {d_ex}")
        else:
            check(d_ex <= 1e-9, f"{label}: tại x={x:.2f} cần f'<=0 nhưng ra {d_ex}")
    for i in range(len(xs) - 1):
        if direction == "inc":
            check(f(xs[i]) < f(xs[i + 1]), f"{label}: f không tăng tại {xs[i]:.2f} -> {xs[i + 1]:.2f}")
        else:
            check(f(xs[i]) > f(xs[i + 1]), f"{label}: f không giảm tại {xs[i]:.2f} -> {xs[i + 1]:.2f}")


def split_md_row(line: str) -> list[str]:
    """Tách ô của một hàng bảng Markdown, giữ nguyên dấu | bên trong $...$ (như $\\|$)."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: list[str] = []
    buf = ""
    in_math = False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "$":
            in_math = not in_math
            buf += ch
        elif ch == "|" and not in_math:
            cells.append(buf.strip())
            buf = ""
        else:
            buf += ch
        i += 1
    cells.append(buf.strip())
    return cells


def parse_bbt_intervals(table_text: str) -> tuple[list[tuple], list[tuple]]:
    """Đọc bảng biến thiên Markdown 3 dòng (x, y', y) và trả về (tăng, giảm)."""
    rows = []
    for line in table_text.splitlines():
        ls = line.strip()
        if ls.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", ls):
            rows.append(split_md_row(ls))
    check(len(rows) == 3, f"BBT phải có đúng 3 dòng, gặp {len(rows)}")
    x_row, dy_row = rows[0], rows[1]
    inc, dec = [], []
    for i in range(1, len(dy_row)):
        mark = dy_row[i].strip().strip("$").strip()
        if mark in ("+", "-"):
            left = parse_endpoint(x_row[i - 1].strip("$"))
            right = parse_endpoint(x_row[i + 1].strip("$"))
            iv = (False, left, right, False)
            if mark == "+":
                inc.append(iv)
            else:
                dec.append(iv)
    return sorted(inc), sorted(dec)


def parse_points_intervals(pts: list[tuple[int, int]]) -> tuple[list[tuple], list[tuple], list[tuple]]:
    inc, dec, const = [], [], []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        iv = (False, Fraction(x1), Fraction(x2), False)
        if y2 > y1:
            inc.append(iv)
        elif y2 < y1:
            dec.append(iv)
        else:
            const.append(iv)
    return sorted(inc), sorted(dec), sorted(const)


def parse_line_eq(s: str) -> tuple[Fraction, Fraction]:
    """Đọc phương trình đường thẳng y = mx + b -> (m, b)."""
    t = _strip_outer(s).replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"y=([+-]?\d*)x([+-]\d+)", t)
    if not m:
        raise ValueError(f"Không đọc được phương trình y=mx+b: {s!r}")
    slope_s = m.group(1)
    slope = Fraction(1) if slope_s in ("", "+") else Fraction(-1) if slope_s == "-" else Fraction(int(slope_s))
    return (slope, Fraction(int(m.group(2))))


def solve_poly_deriv_roots_quad(a: Fraction, b: Fraction, c: Fraction) -> list[Fraction]:
    delta = b * b - 4 * a * c
    if delta < 0:
        return []
    if delta == 0:
        return [-b / (2 * a)]
    sn, sd = math.isqrt(delta.numerator), math.isqrt(delta.denominator)
    assert sn * sn == delta.numerator and sd * sd == delta.denominator
    sq = Fraction(sn, sd)
    return sorted([(-b - sq) / (2 * a), (-b + sq) / (2 * a)])


def parse_interval_union_and(s: str) -> list[tuple]:
    """Đọc dạng '(a; b) và (c; d)' thành danh sách các khoảng."""
    found = re.findall(r"[\[(][^;()\[\]]+;[^;()\[\]]+[\])]", s)
    return sorted(parse_interval(x) for x in found)


def main() -> int:
    check(NEN4.exists(), f"Không thấy {NEN4}")
    check(MON.exists(), f"Không thấy {MON}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    raw_nen4 = NEN4.read_bytes()
    raw_mon = MON.read_bytes()
    raw_self = SELF_PY.read_bytes()
    check(b"\r\n" not in raw_nen4, "du-lieu/toan-12/nen-4.txt còn CRLF!")
    check(b"\r\n" not in raw_mon, "du-lieu/toan-12/mon.txt còn CRLF!")
    check(b"\r\n" not in raw_self, "cong-cu/kiem-dap-an/toan_nen_1c.py còn CRLF!")

    text = raw_nen4.decode("utf-8")
    mon_text = raw_mon.decode("utf-8")
    check(
        "File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt" in mon_text,
        "mon.txt chưa cập nhật File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt",
    )

    banned = [
        "dễ thấy",
        "tương tự",
        "xem hình",
        "hiển nhiên",
        "rõ ràng là",
        "cần kiểm tra lại",
        "http://",
        "https://",
        r"\times",
        r"\div",
    ]
    for idx, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for kw in banned:
            if kw in low:
                check(False, f"nen-4.txt dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")

    check(
        text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"),
        "Tiêu đề chương đầu file chưa đúng.",
    )
    chunks = re.split(r"(?m)^### Bài ", text)
    check(len(chunks) == 5, f"Mong đợi đúng 4 bài, tìm thấy {len(chunks) - 1}")

    expected_titles = {
        "1.11": "Đạo hàm là gì và bảng công thức đạo hàm của hàm đa thức cơ bản",
        "1.12": "Quy tắc tính đạo hàm của tích, thương, hàm phân thức và hàm hợp đơn giản",
        "1.13": "Khái niệm đồng biến, nghịch biến; đọc khoảng đơn điệu từ đồ thị và bảng biến thiên",
        "1.14": "Tìm khoảng đồng biến, nghịch biến của hàm đa thức bằng bảng biến thiên",
    }

    lessons: dict[str, str] = {}
    print("=== Thống kê số từ từng bài ===")
    for ch in chunks[1:]:
        first_line = ch.splitlines()[0].strip()
        m_head = re.fullmatch(r"(\d+\.\d+)\.\s*(.+)", first_line)
        check(m_head is not None, f"Tiêu đề bài sai định dạng: {first_line}")
        if not m_head:
            continue
        num, title = m_head.group(1), m_head.group(2).strip()
        lessons[num] = ch
        check(expected_titles.get(num) == title, f"Bài {num} sai tên bài: {title!r}")
        raw_words = len(ch.split())
        no_md = re.sub(r"[|#*_`]", " ", ch)
        no_md = re.sub(r"\\[a-zA-Z]+", " ", no_md)
        no_md = re.sub(r"\$+", " ", no_md)
        clean_words = len(re.findall(r"[0-9A-Za-zÀ-ỹΔ]+", no_md))
        print(f"  Bài {num}: {raw_words} token (cả LaTeX/bảng) | {clean_words} từ/số thuần")
        for sec in [
            "**Cần nhớ**",
            "**Vì sao**",
            "**Ví dụ mẫu**",
            "**Tự làm lại**",
            "**Luyện tập**",
            "**Từ khóa tìm video**",
        ]:
            check(sec in ch, f"Bài {num} thiếu mục {sec}")

        vid_part = ch.split("**Từ khóa tìm video**", 1)[1].strip()
        vid_lines = [l.strip() for l in vid_part.splitlines() if l.strip()]
        check(len(vid_lines) == 2, f"Bài {num} Từ khóa tìm video phải có đúng 2 dòng, gặp {len(vid_lines)}")

        # Kiểm số câu mỗi đoạn văn thường <= 4 (tách phần lý thuyết/ví dụ và từng ô câu luyện)
        body_before_lt = ch.split("**Luyện tập**", 1)[0]
        for para in body_before_lt.split("\n\n"):
            p = para.strip()
            if (
                not p
                or p.startswith("|")
                or p.startswith("$$")
                or p.startswith("-")
                or re.match(r"^\d+\.", p)
                or p.startswith("**")
                or p.startswith("Lời giải")
            ):
                continue
            sents = [s for s in re.split(r"(?<!\d)[.!?](?=\s|$)", p) if s.strip()]
            check(len(sents) <= 4, f"Bài {num} có đoạn văn > 4 câu ({len(sents)}): {p[:80]}...")

    check(sorted(lessons.keys()) == ["1.11", "1.12", "1.13", "1.14"], f"Danh sách bài sai: {sorted(lessons.keys())}")

    def section_of(lesson_id: str, start_marker: str, end_marker: str) -> str:
        return lessons[lesson_id].split(start_marker, 1)[1].split(end_marker, 1)[0]

    def assert_contains(lesson_id: str, label: str, section_text: str, needle: str) -> None:
        check(needle in section_text, f"Bài {lesson_id} [{label}] thiếu chuỗi '{needle}'")

    def parse_questions(lesson_id: str) -> dict[int, dict[str, str]]:
        lt_part = section_of(lesson_id, "**Luyện tập**", "**Từ khóa tìm video**")
        parts = re.split(r"(?m)^(?=Câu\s+\d+\.)", lt_part.strip())
        qs: dict[int, dict[str, str]] = {}
        lvl_cnt = {"Rất dễ": 0, "Dễ": 0, "Vừa": 0}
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
            lvl_cnt[lvl] += 1
            m_da = re.search(r"(?m)^Đáp án:\s*(.+)$", p)
            m_g1 = re.search(r"(?m)^Gợi ý 1:\s*(.+)$", p)
            m_g2 = re.search(r"(?m)^Gợi ý 2:\s*(.+)$", p)
            m_ns = re.search(r"(?m)^Nếu sai:\s*(.+)$", p)
            m_lg = re.search(r"(?m)^Lời giải:", p)
            check(all([m_da, m_g1, m_g2, m_ns, m_lg]), f"Bài {lesson_id} Câu {qnum} thiếu Gợi ý/Đáp án/Lời giải/Nếu sai")
            # Kiểm đề bài (bỏ bảng BBT & lựa chọn A-D) không vượt quá 4 câu
            stem_raw = m.group(3).strip()
            stem_prose = "\n".join(
                ln for ln in stem_raw.splitlines()
                if not ln.strip().startswith("|") and not re.match(r"^[A-D]\.\s", ln.strip())
            ).strip()
            stem_sents = [s for s in re.split(r"(?<!\d)[.!?](?=\s|$)", stem_prose) if s.strip()]
            check(len(stem_sents) <= 4, f"Bài {lesson_id} Câu {qnum} đề bài > 4 câu ({len(stem_sents)})")
            qs[qnum] = {
                "level": lvl,
                "stem": m.group(3).strip(),
                "dap_an": m_da.group(1).strip() if m_da else "",
                "block": p,
            }
        check(len(qs) == 10, f"Bài {lesson_id} phải có 10 câu luyện, thực tế {len(qs)}")
        check(lvl_cnt == {"Rất dễ": 4, "Dễ": 4, "Vừa": 2}, f"Bài {lesson_id} phân bố mức sai: {lvl_cnt}")
        return qs

    xs_poly = [-2.3, -1.1, 0.0, 0.7, 1.8, 3.2]
    verified_examples = 0
    verified_tut = 0
    verified_practice = 0
    mcq_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    ds_dist = {"Đúng": 0, "Sai": 0}

    # -----------------------------------------------------------------------
    # BÀI 1.11: ĐẠO HÀM LÀ GÌ VÀ BẢNG CÔNG THỨC ĐẠO HÀM ĐA THỨC CƠ BẢN
    # -----------------------------------------------------------------------
    vs111 = section_of("1.11", "**Vì sao**", "**Ví dụ mẫu**")
    for dt, res in [(1.0, "5"), (0.5, "4{,}5"), (0.1, "4{,}1"), (0.01, "4{,}01")]:
        v = ((2 + dt) ** 2 - 4) / dt
        check(abs(v - float(res.replace("{,}", "."))) < 1e-9, f"1.11 Vì sao bảng s(t)=t^2 sai ở dt={dt}")
        assert_contains("1.11", "Vì sao", vs111, f"= {res}")

    vd111 = section_of("1.11", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl111 = section_of("1.11", "**Tự làm lại**", "**Luyện tập**")
    # VD1a: x^4 - 3x^2 + 5 -> 4x^3 - 6x; VD1b: 2x^3 - x + 7 -> 6x^2 - 1
    check_derivative_expr("4x^3 - 6x", lambda x: x**4 - 3 * x**2 + 5, xs_poly, "1.11 VD1a")
    check_derivative_expr("6x^2 - 1", lambda x: 2 * x**3 - x + 7, xs_poly, "1.11 VD1b")
    assert_contains("1.11", "VD1a", vd111, "y' = 4x^3 - 6x")
    assert_contains("1.11", "VD1b", vd111, "y' = 6x^2 - 1")
    verified_examples += 1

    # VD2: f(x) = x^2 + 3x, f'(2) = 7
    check(abs(central_diff(lambda x: x**2 + 3 * x, 2.0) - 7.0) < 1e-6, "1.11 VD2 sai")
    assert_contains("1.11", "VD2", vd111, "= 7")
    verified_examples += 1

    # VD3: f(x) = x^3 - 3x^2 + 2x - 1
    f111_3 = lambda x: x**3 - 3 * x**2 + 2 * x - 1
    check_derivative_expr("3x^2 - 6x + 2", f111_3, xs_poly, "1.11 VD3a")
    check(abs(central_diff(f111_3, 1.0) - (-1.0)) < 1e-5, "1.11 VD3b f'(1) sai")
    check(abs(central_diff(f111_3, -1.0) - 11.0) < 1e-5, "1.11 VD3b f'(-1) sai")
    check(solve_poly_deriv_roots_quad(Fraction(3), Fraction(-6), Fraction(0)) == [Fraction(0), Fraction(2)], "1.11 VD3c sai")
    assert_contains("1.11", "VD3a", vd111, "f'(x) = 3x^2 - 6x + 2")
    assert_contains("1.11", "VD3b", vd111, "= -1")
    assert_contains("1.11", "VD3b", vd111, "= 11")
    assert_contains("1.11", "VD3c", vd111, "$x = 0$ hoặc $x = 2$")
    verified_examples += 1

    # Tự làm lại: g(x) = x^3 - 6x^2 + 9x + 4
    g111_tl = lambda x: x**3 - 6 * x**2 + 9 * x + 4
    check_derivative_expr("3x^2 - 12x + 9", g111_tl, xs_poly, "1.11 Tự làm lại")
    check(abs(central_diff(g111_tl, 2.0) - (-3.0)) < 1e-5, "1.11 Tự làm lại g'(2) sai")
    check(solve_poly_deriv_roots_quad(Fraction(3), Fraction(-12), Fraction(0)) == [Fraction(0), Fraction(4)], "1.11 Tự làm lại nghiệm sai")
    assert_contains("1.11", "Tự làm lại", tl111, "g'(x) = 3x^2 - 12x + 9")
    assert_contains("1.11", "Tự làm lại", tl111, "= -3")
    assert_contains("1.11", "Tự làm lại", tl111, "$x = 0$ hoặc $x = 4$")
    verified_tut += 1

    q111 = parse_questions("1.11")
    # Câu 1: y = x^3 + 5
    check_derivative_expr(q111[1]["dap_an"], lambda x: x**3 + 5, xs_poly, "1.11 Câu 1")
    verified_practice += 1
    # Câu 2 Đ/S: (17)' = 0
    check(all(abs(central_diff(lambda x: 17.0, x0)) < 1e-9 for x0 in xs_poly) and q111[2]["dap_an"] == "Đúng", "1.11 Câu 2 sai")
    ds_dist[q111[2]["dap_an"]] += 1
    verified_practice += 1
    # Câu 3: y = 4x^2 - 7x + 3
    check_derivative_expr(q111[3]["dap_an"], lambda x: 4 * x**2 - 7 * x + 3, xs_poly, "1.11 Câu 3")
    verified_practice += 1
    # Câu 4: f(x) = 2x^3 - 5x + 1, f'(1)
    check(abs(float(parse_num(q111[4]["dap_an"])) - central_diff(lambda x: 2 * x**3 - 5 * x + 1, 1.0)) < 1e-5, "1.11 Câu 4 sai")
    verified_practice += 1
    # Câu 5 MCQ: y = x^4 - 2x^2 + 3x - 8
    f111_5 = lambda x: x**4 - 2 * x**2 + 3 * x - 8
    opts_111_5 = parse_mcq_options(q111[5]["stem"])
    ok_111_5 = []
    for k, v in opts_111_5.items():
        if all(abs(eval_latex_fn(v, x0) - central_diff(f111_5, x0)) < 1e-4 for x0 in xs_poly):
            ok_111_5.append(k)
    check(ok_111_5 == [q111[5]["dap_an"]], f"1.11 Câu 5 sai: {ok_111_5} vs {q111[5]['dap_an']}")
    mcq_dist[q111[5]["dap_an"]] += 1
    verified_practice += 1
    # Câu 6: f(x) = -x^3 + 4x^2 - x + 2 -> a) f'(0); b) f'(2)
    f111_6 = lambda x: -(x**3) + 4 * x**2 - x + 2
    p111_6 = parse_ab_parts(q111[6]["dap_an"])
    check(abs(float(parse_num(p111_6["a"])) - central_diff(f111_6, 0.0)) < 1e-5, "1.11 Câu 6a sai")
    check(abs(float(parse_num(p111_6["b"])) - central_diff(f111_6, 2.0)) < 1e-5, "1.11 Câu 6b sai")
    verified_practice += 1
    # Câu 7: hệ số góc y = x^2 - 4x + 5 tại x0 = 4
    check(abs(float(parse_num(q111[7]["dap_an"])) - central_diff(lambda x: x**2 - 4 * x + 5, 4.0)) < 1e-5, "1.11 Câu 7 sai")
    verified_practice += 1
    # Câu 8: s(t) = 3t^2 + 2t, v(4)
    check(abs(float(parse_num(q111[8]["dap_an"])) - central_diff(lambda t: 3 * t**2 + 2 * t, 4.0)) < 1e-5, "1.11 Câu 8 sai")
    verified_practice += 1
    # Câu 9: f(x) = (1/3)x^3 - 2x^2 + 3x - 5 -> a) f'(x); b) nghiệm f'(x)=0
    f111_9 = lambda x: (1.0 / 3.0) * x**3 - 2 * x**2 + 3 * x - 5
    p111_9 = parse_ab_parts(q111[9]["dap_an"])
    check_derivative_expr(p111_9["a"], f111_9, xs_poly, "1.11 Câu 9a")
    check(parse_num_list(p111_9["b"]) == solve_poly_deriv_roots_quad(Fraction(1), Fraction(-4), Fraction(3)), "1.11 Câu 9b sai")
    verified_practice += 1
    # Câu 10 MCQ: tiếp tuyến f(x) = x^3 - 3x tại M(2; 2)
    f111_10 = lambda x: x**3 - 3 * x
    k_10 = round(central_diff(f111_10, 2.0))
    b_10 = round(f111_10(2.0) - k_10 * 2)
    opts_111_10 = parse_mcq_options(q111[10]["stem"])
    ok_111_10 = [k for k, v in opts_111_10.items() if parse_line_eq(v) == (Fraction(k_10), Fraction(b_10))]
    check(ok_111_10 == [q111[10]["dap_an"]], f"1.11 Câu 10 sai: {ok_111_10} vs {q111[10]['dap_an']}")
    mcq_dist[q111[10]["dap_an"]] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.12: QUY TẮC TÍCH, THƯƠNG, PHÂN THỨC, HÀM HỢP ĐƠN GIẢN
    # -----------------------------------------------------------------------
    vd112 = section_of("1.12", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl112 = section_of("1.12", "**Tự làm lại**", "**Luyện tập**")
    # VD1: (2x+3)/(x-1)
    xs_no1 = [-2.3, -0.5, 0.2, 2.1, 3.5]
    check_derivative_expr(r"-\frac{5}{(x - 1)^2}", lambda x: (2 * x + 3) / (x - 1), xs_no1, "1.12 VD1")
    assert_contains("1.12", "VD1", vd112, r"-\frac{5}{(x - 1)^2}")
    verified_examples += 1
    # VD2a: (2x-1)(x^2+3); VD2b: (3x-2)^4
    check_derivative_expr("6x^2 - 2x + 6", lambda x: (2 * x - 1) * (x**2 + 3), xs_poly, "1.12 VD2a")
    check_derivative_expr("12(3x - 2)^3", lambda x: (3 * x - 2) ** 4, xs_poly, "1.12 VD2b")
    assert_contains("1.12", "VD2a", vd112, "6x^2 - 2x + 6")
    assert_contains("1.12", "VD2b", vd112, "12(3x - 2)^3")
    verified_examples += 1
    # VD3a: (x^2+2x-1)/(x+1); VD3b: sqrt(2x+5)
    check_derivative_expr(r"\frac{x^2 + 2x + 3}{(x + 1)^2}", lambda x: (x**2 + 2 * x - 1) / (x + 1), [-3.2, -2.1, 0.0, 1.3, 2.7], "1.12 VD3a")
    check_derivative_expr(r"\frac{1}{\sqrt{2x + 5}}", lambda x: math.sqrt(2 * x + 5), [-2.0, -1.0, 0.0, 1.5, 4.0], "1.12 VD3b")
    assert_contains("1.12", "VD3a", vd112, r"\frac{x^2 + 2x + 3}{(x + 1)^2}")
    assert_contains("1.12", "VD3b", vd112, r"\frac{1}{\sqrt{2x + 5}}")
    verified_examples += 1
    # Tự làm lại: (x^2+x+1)/(x-1) và sqrt(4x-3)
    check_derivative_expr(r"\frac{x^2 - 2x - 2}{(x - 1)^2}", lambda x: (x**2 + x + 1) / (x - 1), xs_no1, "1.12 Tự làm lại a")
    check_derivative_expr(r"\frac{2}{\sqrt{4x - 3}}", lambda x: math.sqrt(4 * x - 3), [1.0, 1.5, 2.5, 4.0, 6.0], "1.12 Tự làm lại b")
    assert_contains("1.12", "Tự làm lại a", tl112, r"\frac{x^2 - 2x - 2}{(x - 1)^2}")
    assert_contains("1.12", "Tự làm lại b", tl112, r"\frac{2}{\sqrt{4x - 3}}")
    verified_tut += 1

    q112 = parse_questions("1.12")
    # Câu 1 Đ/S: (uv)' = u'v' là Sai
    counter_ok = abs(central_diff(lambda x: x * x, 2.0) - (1.0 * 1.0)) > 1.0
    check(counter_ok and q112[1]["dap_an"] == "Sai", "1.12 Câu 1 sai")
    ds_dist[q112[1]["dap_an"]] += 1
    verified_practice += 1
    # Câu 2: (x+1)/(x-2)
    check_derivative_expr(q112[2]["dap_an"], lambda x: (x + 1) / (x - 2), [-2.0, -0.5, 0.5, 3.0, 5.0], "1.12 Câu 2")
    verified_practice += 1
    # Câu 3: (x+2)^3
    check_derivative_expr(q112[3]["dap_an"], lambda x: (x + 2) ** 3, xs_poly, "1.12 Câu 3")
    verified_practice += 1
    # Câu 4: 1/(x+1) tại x=1
    check(abs(float(parse_num(q112[4]["dap_an"])) - central_diff(lambda x: 1.0 / (x + 1), 1.0)) < 1e-6, "1.12 Câu 4 sai")
    verified_practice += 1
    # Câu 5: (2x-3)(x+4)
    check_derivative_expr(q112[5]["dap_an"], lambda x: (2 * x - 3) * (x + 4), xs_poly, "1.12 Câu 5")
    verified_practice += 1
    # Câu 6: (3-x)/(2x-1)
    check_derivative_expr(q112[6]["dap_an"], lambda x: (3 - x) / (2 * x - 1), [-2.0, -0.5, 0.0, 1.5, 3.2], "1.12 Câu 6")
    verified_practice += 1
    # Câu 7 MCQ: (2x+1)^5
    f112_7 = lambda x: (2 * x + 1) ** 5
    opts_112_7 = parse_mcq_options(q112[7]["stem"])
    ok_112_7 = [k for k, v in opts_112_7.items() if all(abs(eval_latex_fn(v, x0) - central_diff(f112_7, x0)) <= 1e-3 * max(1.0, abs(central_diff(f112_7, x0))) for x0 in [-1.2, 0.0, 0.4, 1.1])]
    check(ok_112_7 == [q112[7]["dap_an"]], f"1.12 Câu 7 sai: {ok_112_7} vs {q112[7]['dap_an']}")
    mcq_dist[q112[7]["dap_an"]] += 1
    verified_practice += 1
    # Câu 8: f(x) = sqrt(3x+1) -> a) f'(x); b) f'(1)
    f112_8 = lambda x: math.sqrt(3 * x + 1)
    p112_8 = parse_ab_parts(q112[8]["dap_an"])
    check_derivative_expr(p112_8["a"], f112_8, [0.0, 0.5, 1.0, 2.5, 5.0], "1.12 Câu 8a")
    check(abs(float(parse_num(p112_8["b"])) - central_diff(f112_8, 1.0)) < 1e-6, "1.12 Câu 8b sai")
    verified_practice += 1
    # Câu 9: (x^2+3x+1)/(x+2)
    check_derivative_expr(q112[9]["dap_an"], lambda x: (x**2 + 3 * x + 1) / (x + 2), [-4.2, -3.1, -0.5, 1.0, 2.8], "1.12 Câu 9")
    verified_practice += 1
    # Câu 10 MCQ: (2x-5)/(x+2) tại x=0
    val_112_10 = central_diff(lambda x: (2 * x - 5) / (x + 2), 0.0)
    opts_112_10 = parse_mcq_options(q112[10]["stem"])
    ok_112_10 = [k for k, v in opts_112_10.items() if abs(float(parse_num(v)) - val_112_10) < 1e-6]
    check(ok_112_10 == [q112[10]["dap_an"]], f"1.12 Câu 10 sai: {ok_112_10} vs {q112[10]['dap_an']}")
    mcq_dist[q112[10]["dap_an"]] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.13: ĐỒNG BIẾN, NGHỊCH BIẾN; ĐỌC TỪ ĐỒ THỊ & BBT
    # -----------------------------------------------------------------------
    vd113 = section_of("1.13", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl113 = section_of("1.13", "**Tự làm lại**", "**Luyện tập**")
    # VD1: bảng điểm
    inc_1, dec_1, _ = parse_points_intervals([(-3, 2), (-1, 5), (2, -1), (4, 3)])
    check(inc_1 == [parse_interval("(-3; -1)"), parse_interval("(2; 4)")], "1.13 VD1 đồng biến sai")
    check(dec_1 == [parse_interval("(-1; 2)")], "1.13 VD1 nghịch biến sai")
    assert_contains("1.13", "VD1", vd113, "(-3; -1)")
    assert_contains("1.13", "VD1", vd113, "(-1; 2)")
    assert_contains("1.13", "VD1", vd113, "(2; 4)")
    verified_examples += 1
    # VD2: BBT của g(x)
    bbt_113_2 = vd113.split("**Ví dụ 2", 1)[1].split("**Ví dụ 3", 1)[0]
    inc_2, dec_2 = parse_bbt_intervals(bbt_113_2)
    check(inc_2 == parse_interval_list(r"(-\infty; -1); (2; +\infty)"), "1.13 VD2 đồng biến sai")
    check(dec_2 == [parse_interval("(-1; 2)")], "1.13 VD2 nghịch biến sai")
    assert_contains("1.13", "VD2", bbt_113_2, "g(0) > g(1)")
    verified_examples += 1
    # VD3: h(x) = (2x-1)/(x-1)
    h113_3 = lambda x: (2 * x - 1) / (x - 1)
    hp113_3 = lambda x: -1.0 / ((x - 1) ** 2)
    verify_monotonic_on_interval(h113_3, hp113_3, parse_interval(r"(-\infty; 1)"), "dec", "1.13 VD3 trái")
    verify_monotonic_on_interval(h113_3, hp113_3, parse_interval(r"(1; +\infty)"), "dec", "1.13 VD3 phải")
    check(h113_3(0) == 1.0 and h113_3(2) == 3.0 and h113_3(0) < h113_3(2), "1.13 VD3 phản ví dụ sai")
    assert_contains("1.13", "VD3", vd113, "h(0) = 1 < 3 = h(2)")
    verified_examples += 1
    # Tự làm lại: BBT của k(x)
    inc_tl, dec_tl = parse_bbt_intervals(tl113)
    check(inc_tl == parse_interval_list(r"(-2; 0); (2; +\infty)"), "1.13 Tự làm lại đồng biến sai")
    check(dec_tl == parse_interval_list(r"(-\infty; -2); (0; 2)"), "1.13 Tự làm lại nghịch biến sai")
    assert_contains("1.13", "Tự làm lại", tl113, "k(0{,}5) > k(1{,}5)")
    verified_tut += 1

    q113 = parse_questions("1.13")
    # Câu 1: y' > 0 trên (-inf; 2)
    check(parse_interval(q113[1]["dap_an"]) == parse_interval(r"(-\infty; 2)"), "1.13 Câu 1 sai")
    verified_practice += 1
    # Câu 2 Đ/S: đọc dòng y là Sai
    check(q113[2]["dap_an"] == "Sai", "1.13 Câu 2 sai")
    ds_dist[q113[2]["dap_an"]] += 1
    verified_practice += 1
    # Câu 3: đọc BBT
    inc_q3, dec_q3 = parse_bbt_intervals(q113[3]["stem"])
    p113_3 = parse_ab_parts(q113[3]["dap_an"])
    check(parse_interval_list(p113_3["a"]) == inc_q3 and parse_interval_list(p113_3["b"]) == dec_q3, "1.13 Câu 3 sai")
    verified_practice += 1
    # Câu 4: đếm khoảng đồng biến
    check(parse_num(q113[4]["dap_an"]) == Fraction(2), "1.13 Câu 4 sai")
    verified_practice += 1
    # Câu 5: bảng 4 điểm (-2;4), (1;-2), (4;6), (5;3)
    inc_q5, _, _ = parse_points_intervals([(-2, 4), (1, -2), (4, 6), (5, 3)])
    check(parse_interval_list(q113[5]["dap_an"]) == inc_q5, "1.13 Câu 5 sai")
    verified_practice += 1
    # Câu 6: bảng 4 điểm (-3;-2), (-1;4), (2;4), (5;-1) -> hàm hằng (-1; 2)
    _, _, const_q6 = parse_points_intervals([(-3, -2), (-1, 4), (2, 4), (5, -1)])
    check(parse_interval_list(q113[6]["dap_an"]) == const_q6, "1.13 Câu 6 sai")
    verified_practice += 1
    # Câu 7: đọc BBT 4 khoảng
    inc_q7, dec_q7 = parse_bbt_intervals(q113[7]["stem"])
    p113_7 = parse_ab_parts(q113[7]["dap_an"])
    check(parse_interval_list(p113_7["a"]) == inc_q7 and parse_interval_list(p113_7["b"]) == dec_q7, "1.13 Câu 7 sai")
    verified_practice += 1
    # Câu 8 MCQ: y = 1/x không dùng U hay R\{0}
    opts_113_8 = parse_mcq_options(q113[8]["stem"])
    ok_113_8 = [k for k, v in opts_113_8.items() if r"(-\infty; 0) và trên (0; +\infty)" in v.replace("$", "")]
    check(ok_113_8 == [q113[8]["dap_an"]], f"1.13 Câu 8 sai: {ok_113_8} vs {q113[8]['dap_an']}")
    # Phản ví dụ -1 < 1 nhưng 1/(-1) < 1/1
    check((1 / -1) < (1 / 1), "1.13 Câu 8 phản ví dụ sai")
    mcq_dist[q113[8]["dap_an"]] += 1
    verified_practice += 1
    # Câu 9: BBT có || tại x=0, khoảng nghịch biến chứa x=1
    _, dec_q9 = parse_bbt_intervals(q113[9]["stem"])
    containing = [iv for iv in dec_q9 if float(iv[1]) < 1.0 < float(iv[2])]
    check(len(containing) == 1 and parse_interval(q113[9]["dap_an"]) == containing[0], f"1.13 Câu 9 sai: {containing}")
    verified_practice += 1
    # Câu 10 MCQ: khoảng con nằm trong (-1; 4)
    opts_113_10 = parse_mcq_options(q113[10]["stem"])
    ok_113_10 = []
    for k, v in opts_113_10.items():
        _, lo, hi, _ = parse_interval(v)
        if lo != NINF and hi != INF and lo >= -1 and hi <= 4:
            ok_113_10.append(k)
    check(ok_113_10 == [q113[10]["dap_an"]], f"1.13 Câu 10 sai: {ok_113_10} vs {q113[10]['dap_an']}")
    mcq_dist[q113[10]["dap_an"]] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.14: TÌM KHOẢNG ĐỒNG BIẾN, NGHỊCH BIẾN HÀM ĐA THỨC BẰNG BBT
    # -----------------------------------------------------------------------
    vd114 = section_of("1.14", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl114 = section_of("1.14", "**Tự làm lại**", "**Luyện tập**")
    # VD1: y = x^2 - 4x + 3
    bbt_114_1 = vd114.split("**Ví dụ 1", 1)[1].split("**Ví dụ 2", 1)[0]
    inc_14_1, dec_14_1 = parse_bbt_intervals(bbt_114_1)
    f14_1 = lambda x: x**2 - 4 * x + 3
    fp14_1 = lambda x: 2 * x - 4
    check(inc_14_1 == [parse_interval(r"(2; +\infty)")] and dec_14_1 == [parse_interval(r"(-\infty; 2)")], "1.14 VD1 BBT sai")
    verify_monotonic_on_interval(f14_1, fp14_1, inc_14_1[0], "inc", "1.14 VD1 inc")
    verify_monotonic_on_interval(f14_1, fp14_1, dec_14_1[0], "dec", "1.14 VD1 dec")
    check(f14_1(2) == -1, "1.14 VD1 y(2) sai")
    verified_examples += 1
    # VD2: y = -x^3 + 3x^2 - 2
    bbt_114_2 = vd114.split("**Ví dụ 2", 1)[1].split("**Ví dụ 3", 1)[0]
    inc_14_2, dec_14_2 = parse_bbt_intervals(bbt_114_2)
    f14_2 = lambda x: -(x**3) + 3 * x**2 - 2
    fp14_2 = lambda x: -3 * x**2 + 6 * x
    check(inc_14_2 == [parse_interval("(0; 2)")] and dec_14_2 == parse_interval_list(r"(-\infty; 0); (2; +\infty)"), "1.14 VD2 BBT sai")
    for iv in inc_14_2:
        verify_monotonic_on_interval(f14_2, fp14_2, iv, "inc", "1.14 VD2 inc")
    for iv in dec_14_2:
        verify_monotonic_on_interval(f14_2, fp14_2, iv, "dec", "1.14 VD2 dec")
    check(f14_2(0) == -2 and f14_2(2) == 2, "1.14 VD2 giá trị cực trị sai")
    verified_examples += 1
    # VD3: y = x^4 - 2x^2 + 3
    bbt_114_3 = vd114.split("**Ví dụ 3", 1)[1]
    inc_14_3, dec_14_3 = parse_bbt_intervals(bbt_114_3)
    f14_3 = lambda x: x**4 - 2 * x**2 + 3
    fp14_3 = lambda x: 4 * x**3 - 4 * x
    check(inc_14_3 == parse_interval_list(r"(-1; 0); (1; +\infty)") and dec_14_3 == parse_interval_list(r"(-\infty; -1); (0; 1)"), "1.14 VD3 BBT sai")
    for iv in inc_14_3:
        verify_monotonic_on_interval(f14_3, fp14_3, iv, "inc", "1.14 VD3 inc")
    for iv in dec_14_3:
        verify_monotonic_on_interval(f14_3, fp14_3, iv, "dec", "1.14 VD3 dec")
    check(f14_3(-1) == 2 and f14_3(0) == 3 and f14_3(1) == 2, "1.14 VD3 y(x) sai")
    verified_examples += 1
    # Tự làm lại: y = x^4 - 8x^2 + 5
    f14_tl = lambda x: x**4 - 8 * x**2 + 5
    fp14_tl = lambda x: 4 * x**3 - 16 * x
    check(fp14_tl(-3) == -60 and fp14_tl(-1) == 12 and fp14_tl(1) == -12 and fp14_tl(3) == 60, "1.14 Tự làm lại dấu sai")
    check(f14_tl(-2) == -11 and f14_tl(0) == 5 and f14_tl(2) == -11, "1.14 Tự làm lại y(x) sai")
    for iv in parse_interval_list(r"(-2; 0); (2; +\infty)"):
        verify_monotonic_on_interval(f14_tl, fp14_tl, iv, "inc", "1.14 Tự làm lại inc")
    for iv in parse_interval_list(r"(-\infty; -2); (0; 2)"):
        verify_monotonic_on_interval(f14_tl, fp14_tl, iv, "dec", "1.14 Tự làm lại dec")
    assert_contains("1.14", "Tự làm lại", tl114, r"(-2; 0)$ và $(2; +\infty)")
    assert_contains("1.14", "Tự làm lại", tl114, r"(-\infty; -2)$ và $(0; 2)")
    verified_tut += 1

    q114 = parse_questions("1.14")
    # Câu 1: y = -x^2 + 6x - 1, y'=0 tại 3
    check(abs(central_diff(lambda x: -(x**2) + 6 * x - 1, float(parse_num(q114[1]["dap_an"])))) < 1e-6, "1.14 Câu 1 sai")
    verified_practice += 1
    # Câu 2: y = x^2 + 2x - 5 đồng biến trên (-1; +inf)
    iv_114_2 = parse_interval(q114[2]["dap_an"])
    check(iv_114_2 == parse_interval(r"(-1; +\infty)"), "1.14 Câu 2 sai")
    verify_monotonic_on_interval(lambda x: x**2 + 2 * x - 5, lambda x: 2 * x + 2, iv_114_2, "inc", "1.14 Câu 2")
    verified_practice += 1
    # Câu 3 Đ/S: y = x^3 + 3x + 2 đồng biến trên R
    verify_monotonic_on_interval(lambda x: x**3 + 3 * x + 2, lambda x: 3 * x**2 + 3, parse_interval(r"(-\infty; +\infty)"), "inc", "1.14 Câu 3")
    check(q114[3]["dap_an"] == "Đúng", "1.14 Câu 3 sai")
    ds_dist[q114[3]["dap_an"]] += 1
    verified_practice += 1
    # Câu 4: y = x^3 - 3x^2 - 9x + 1 -> a) y'; b) nghiệm y'=0
    p114_4 = parse_ab_parts(q114[4]["dap_an"])
    check_derivative_expr(p114_4["a"], lambda x: x**3 - 3 * x**2 - 9 * x + 1, xs_poly, "1.14 Câu 4a")
    check(parse_num_list(p114_4["b"]) == solve_poly_deriv_roots_quad(Fraction(3), Fraction(-6), Fraction(-9)), "1.14 Câu 4b sai")
    verified_practice += 1
    # Câu 5: y = x^3 - 3x^2 + 2 nghịch biến trên (0; 2)
    iv_114_5 = parse_interval(q114[5]["dap_an"])
    check(iv_114_5 == parse_interval("(0; 2)"), "1.14 Câu 5 sai")
    verify_monotonic_on_interval(lambda x: x**3 - 3 * x**2 + 2, lambda x: 3 * x**2 - 6 * x, iv_114_5, "dec", "1.14 Câu 5")
    verified_practice += 1
    # Câu 6: y = -x^3 + 3x + 4 đồng biến trên (-1; 1)
    iv_114_6 = parse_interval(q114[6]["dap_an"])
    check(iv_114_6 == parse_interval("(-1; 1)"), "1.14 Câu 6 sai")
    verify_monotonic_on_interval(lambda x: -(x**3) + 3 * x + 4, lambda x: -3 * x**2 + 3, iv_114_6, "inc", "1.14 Câu 6")
    verified_practice += 1
    # Câu 7 MCQ: y = -x^3 + 3x^2 - 3x + 5 nghịch biến trên R
    verify_monotonic_on_interval(lambda x: -(x**3) + 3 * x**2 - 3 * x + 5, lambda x: -3 * x**2 + 6 * x - 3, parse_interval(r"(-\infty; +\infty)"), "dec", "1.14 Câu 7")
    opts_114_7 = parse_mcq_options(q114[7]["stem"])
    ok_114_7 = [k for k, v in opts_114_7.items() if v.strip() == r"Nghịch biến trên $\mathbb{R}$"]
    check(ok_114_7 == [q114[7]["dap_an"]], f"1.14 Câu 7 sai: {ok_114_7} vs {q114[7]['dap_an']}")
    mcq_dist[q114[7]["dap_an"]] += 1
    verified_practice += 1
    # Câu 8: y = (1/3)x^3 - x^2 - 3x + 2
    f114_8 = lambda x: (1.0 / 3.0) * x**3 - x**2 - 3 * x + 2
    fp114_8 = lambda x: x**2 - 2 * x - 3
    p114_8 = parse_ab_parts(q114[8]["dap_an"])
    dec_114_8 = parse_interval_list(p114_8["a"])
    inc_114_8 = parse_interval_list(p114_8["b"])
    check(dec_114_8 == [parse_interval("(-1; 3)")] and inc_114_8 == parse_interval_list(r"(-\infty; -1); (3; +\infty)"), "1.14 Câu 8 sai")
    for iv in dec_114_8:
        verify_monotonic_on_interval(f114_8, fp114_8, iv, "dec", "1.14 Câu 8 dec")
    for iv in inc_114_8:
        verify_monotonic_on_interval(f114_8, fp114_8, iv, "inc", "1.14 Câu 8 inc")
    verified_practice += 1
    # Câu 9: y = (1/2)x^4 - 4x^2 + 3
    f114_9 = lambda x: 0.5 * x**4 - 4 * x**2 + 3
    fp114_9 = lambda x: 2 * x**3 - 8 * x
    p114_9 = parse_ab_parts(q114[9]["dap_an"])
    roots_114_9 = parse_num_list(p114_9["a"])
    check(roots_114_9 == [Fraction(-2), Fraction(0), Fraction(2)], "1.14 Câu 9a sai")
    check(all(abs(fp114_9(float(r))) < 1e-9 for r in roots_114_9), "1.14 Câu 9a nghiệm không khớp y'=0")
    inc_114_9 = parse_interval_list(p114_9["b"])
    check(inc_114_9 == parse_interval_list(r"(-2; 0); (2; +\infty)"), "1.14 Câu 9b sai")
    for iv in inc_114_9:
        verify_monotonic_on_interval(f114_9, fp114_9, iv, "inc", "1.14 Câu 9b")
    verified_practice += 1
    # Câu 10 MCQ: y = -x^4 + 2x^2 + 3 đồng biến trên (-inf; -1) và (0; 1)
    f114_10 = lambda x: -(x**4) + 2 * x**2 + 3
    fp114_10 = lambda x: -4 * x**3 + 4 * x
    opts_114_10 = parse_mcq_options(q114[10]["stem"])
    ok_114_10 = []
    for k, v in opts_114_10.items():
        ivs = parse_interval_union_and(v)
        all_inc = True
        for iv in ivs:
            lo = -3.0 if iv[1] == NINF else float(iv[1]) + 0.05
            hi = 3.0 if iv[2] == INF else float(iv[2]) - 0.05
            if any(fp114_10(lo + (hi - lo) * i / 8.0) <= 0 for i in range(9)):
                all_inc = False
                break
        if all_inc and ivs:
            ok_114_10.append(k)
    check(ok_114_10 == [q114[10]["dap_an"]], f"1.14 Câu 10 sai: {ok_114_10} vs {q114[10]['dap_an']}")
    mcq_dist[q114[10]["dap_an"]] += 1
    verified_practice += 1

    # Kiểm cân bằng A/B/C/D và Đúng/Sai
    check(mcq_dist == {"A": 2, "B": 2, "C": 2, "D": 2}, f"Phân bố đáp án trắc nghiệm không đều: {mcq_dist}")
    check(ds_dist == {"Đúng": 2, "Sai": 2}, f"Phân bố Đúng/Sai không đều: {ds_dist}")

    total_items = verified_examples + verified_tut + verified_practice
    print("=== Kết quả kiểm đáp án độc lập ===")
    print(f"  Ví dụ mẫu: {verified_examples}/12")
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
