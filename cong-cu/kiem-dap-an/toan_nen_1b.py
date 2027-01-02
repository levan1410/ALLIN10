# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-3.txt (Bài 1.7 - 1.10).

Không dùng thư viện ngoài (chỉ stdlib: fractions, math, pathlib, re, sys).
Đọc trực tiếp du-lieu/toan-12/nen-3.txt, đối chiếu từng kết quả với phép tính
độc lập: tập hợp khoảng/đoạn, giải bất phương trình, xét dấu bậc nhất/bậc hai/thương,
tọa độ và đọc bảng đồ thị, giới hạn tại điểm / dạng 0/0 / một bên / vô cực.
Sai bất kì mục nào -> in lỗi và thoát mã 1.
"""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
NEN3 = ROOT / "du-lieu" / "toan-12" / "nen-3.txt"
MON = ROOT / "du-lieu" / "toan-12" / "mon.txt"

ERRORS: list[str] = []
INF = float("inf")
NINF = float("-inf")


def check(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


# ---------------------------------------------------------------------------
# Bộ công cụ biểu diễn số, khoảng/đoạn/tập xác định, tọa độ
# ---------------------------------------------------------------------------
def parse_num(s: str) -> Fraction:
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
    raise ValueError(f"Không đọc được số/phân số từ: {s!r}")


def parse_endpoint(s: str) -> float | Fraction:
    t = s.strip().replace(" ", "").replace("−", "-")
    if t in ("+\\infty", "\\infty", "+∞", "∞"):
        return INF
    if t in ("-\\infty", "-∞"):
        return NINF
    return parse_num(t)


def parse_interval_or_domain(s: str) -> tuple:
    """Chuẩn hóa tập xác định / khoảng / đoạn thành tuple có thể so sánh bằng."""
    t = s.strip().strip("$").strip()
    t = re.sub(r"^[DS]\s*=\s*", "", t)
    t = t.replace(" ", "").replace("−", "-")
    if t == r"\mathbb{R}":
        return ("R", frozenset())
    m_rm = re.fullmatch(r"\\mathbb\{R\}\\setminus\\\{([^}]+)\\\}", t)
    if m_rm:
        vals = frozenset(parse_num(p) for p in m_rm.group(1).split(";") if p)
        return ("R", vals)
    m_iv_rm = re.fullmatch(
        r"([\[(])([^;]+);([^\]\)]+)([\])])\\setminus\\\{([^}]+)\\\}", t
    )
    if m_iv_rm:
        lo_inc = m_iv_rm.group(1) == "["
        lo = parse_endpoint(m_iv_rm.group(2))
        hi = parse_endpoint(m_iv_rm.group(3))
        hi_inc = m_iv_rm.group(4) == "]"
        excl = frozenset(parse_num(p) for p in m_iv_rm.group(5).split(";") if p)
        return ("IV", lo_inc, lo, hi, hi_inc, excl)
    m_iv = re.fullmatch(r"([\[(])([^;]+);([^\]\)]+)([\])])", t)
    if m_iv:
        lo_inc = m_iv.group(1) == "["
        lo = parse_endpoint(m_iv.group(2))
        hi = parse_endpoint(m_iv.group(3))
        hi_inc = m_iv.group(4) == "]"
        return ("IV", lo_inc, lo, hi, hi_inc, frozenset())
    raise ValueError(f"Không đọc được khoảng/tập xác định: {s!r}")


def in_domain_set(dom: tuple, x: Fraction) -> bool:
    if dom[0] == "R":
        return x not in dom[1]
    _, lo_inc, lo, hi, hi_inc, excl = dom
    if x in excl:
        return False
    if lo != NINF:
        if lo_inc and x < lo:
            return False
        if not lo_inc and x <= lo:
            return False
    if hi != INF:
        if hi_inc and x > hi:
            return False
        if not hi_inc and x >= hi:
            return False
    return True


def verify_domain_by_sampling(dom_parsed: tuple, pred, label: str) -> None:
    """So khớp tập xác định trên nhiều điểm thử quanh các mốc nguyên và phân số."""
    pts: set[Fraction] = set()
    for n in range(-12, 13):
        pts.add(Fraction(n))
        pts.add(Fraction(n, 2))
        pts.add(Fraction(n, 4))
    for x in sorted(pts):
        got = in_domain_set(dom_parsed, x)
        exp = bool(pred(x))
        check(got == exp, f"{label}: sai tại x={x} (tập cho {got}, điều kiện gốc cho {exp})")


def solve_quad_roots(a: int | Fraction, b: int | Fraction, c: int | Fraction) -> tuple[Fraction, list[Fraction]]:
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    delta = b * b - 4 * a * c
    if delta < 0:
        return delta, []
    if delta == 0:
        r = -b / (2 * a)
        assert a * r * r + b * r + c == 0
        return delta, [r]
    sn = math.isqrt(delta.numerator)
    sd = math.isqrt(delta.denominator)
    assert sn * sn == delta.numerator and sd * sd == delta.denominator
    sq = Fraction(sn, sd)
    r1, r2 = (-b - sq) / (2 * a), (-b + sq) / (2 * a)
    assert a * r1 * r1 + b * r1 + c == 0
    assert a * r2 * r2 + b * r2 + c == 0
    return delta, sorted([r1, r2])


def parse_pair(s: str) -> tuple[Fraction, Fraction]:
    t = s.strip().strip("$").strip().replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"\(([^;]+);([^)]+)\)", t)
    if not m:
        raise ValueError(f"Không đọc được cặp tọa độ: {s!r}")
    return (parse_num(m.group(1)), parse_num(m.group(2)))


def parse_ab_parts(s: str) -> dict[str, str]:
    """Tách đáp án dạng 'a) ...; b) ...'."""
    t = s.strip()
    m = re.fullmatch(r"a\)\s*(.+?);\s*b\)\s*(.+)", t)
    if not m:
        raise ValueError(f"Không tách được a)/b) từ: {s!r}")
    return {"a": m.group(1).strip(), "b": m.group(2).strip()}


def parse_limit_val(s: str) -> tuple[str, Fraction | None]:
    t = s.strip().strip("$").strip().replace(" ", "").replace("−", "-")
    if t in ("+\\infty", "\\infty", "+∞"):
        return ("+inf", None)
    if t in ("-\\infty", "-∞"):
        return ("-inf", None)
    return ("num", parse_num(t))


def parse_mcq_options(block: str) -> dict[str, str]:
    opts: dict[str, str] = {}
    for letter in "ABCD":
        m = re.search(rf"(?m)^{letter}\.\s*(.+)$", block)
        if m:
            opts[letter] = m.group(1).strip()
    return opts


def count_horizontal_crossings(points: list[tuple[int, int]], level: float) -> int:
    """Đếm số giao điểm của đồ thị nối đơn điệu từng đoạn với đường y = level."""
    hits = 0
    for i in range(len(points) - 1):
        y1 = points[i][1]
        y2 = points[i + 1][1]
        if i == 0 and y1 == level:
            hits += 1
        elif (y1 < level < y2) or (y2 < level < y1):
            hits += 1
        elif y2 == level:
            hits += 1
    return hits


def poly_limit_inf(coeffs_desc: list[Fraction], direction: str) -> str:
    """Tính giới hạn đa thức khi x -> +inf hoặc -inf từ hệ số bậc cao nhất."""
    lead = coeffs_desc[0]
    deg = len(coeffs_desc) - 1
    if deg == 0:
        return "num"
    if direction == "+inf":
        return "+inf" if lead > 0 else "-inf"
    sign = lead * ((-1) ** deg)
    return "+inf" if sign > 0 else "-inf"


def rational_limit_inf(num_desc: list[Fraction], den_desc: list[Fraction]) -> tuple[str, Fraction | None]:
    """Tính giới hạn phân thức hữu tỉ khi x -> ±inf khi bậc tử <= bậc mẫu."""
    mn = len(num_desc) - 1
    md = len(den_desc) - 1
    if mn < md:
        return ("num", Fraction(0))
    if mn == md:
        return ("num", num_desc[0] / den_desc[0])
    raise AssertionError("Chỉ xử lý mn <= md ở hàm này.")


def one_sided_limit_pole(num_fn, den_fn, x0: Fraction, side: str) -> str:
    """Kiểm giới hạn một bên khi tử -> L != 0 và mẫu -> 0."""
    L = num_fn(x0)
    assert L != 0 and den_fn(x0) == 0
    eps = Fraction(1, 100000)
    xp = x0 + eps if side == "+" else x0 - eps
    val = num_fn(xp) / den_fn(xp)
    assert abs(val) > 1000
    return "+inf" if val > 0 else "-inf"


def main() -> int:
    check(NEN3.exists(), f"Không thấy {NEN3}")
    check(MON.exists(), f"Không thấy {MON}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    raw_nen3 = NEN3.read_bytes()
    raw_mon = MON.read_bytes()
    check(b"\r\n" not in raw_nen3, "du-lieu/toan-12/nen-3.txt còn CRLF!")
    check(b"\r\n" not in raw_mon, "du-lieu/toan-12/mon.txt còn CRLF!")

    text = raw_nen3.decode("utf-8")
    mon_text = raw_mon.decode("utf-8")
    check(
        "File phần nền: nen-1.txt, nen-2.txt, nen-3.txt" in mon_text,
        "mon.txt chưa cập nhật File phần nền: nen-1.txt, nen-2.txt, nen-3.txt",
    )

    # Kiểm từ cấm và lệnh cấm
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
                check(False, f"nen-3.txt dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")

    # Tách 4 bài học
    chunks = re.split(r"(?m)^### Bài ", text)
    check(
        text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"),
        "Tiêu đề chương đầu file chưa đúng.",
    )
    check(len(chunks) == 5, f"Mong đợi đúng 4 bài, tìm thấy {len(chunks) - 1}")

    lessons: dict[str, str] = {}
    expected_titles = {
        "1.7": "Tập xác định cơ bản (mẫu khác 0, căn thức) và cách đọc kí hiệu khoảng, đoạn, vô cực",
        "1.8": "Xét dấu biểu thức bậc nhất, bậc hai và lập bảng xét dấu",
        "1.9": "Hệ trục tọa độ Oxy và cách đọc thông tin từ một đồ thị hàm số",
        "1.10": "Giới hạn cơ bản tại vô cực và tại một điểm",
    }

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
        print(f"  Bài {num}: {raw_words} token (tính cả LaTeX/bảng) | {clean_words} từ/số thuần")
        for sec in [
            "**Cần nhớ**",
            "**Vì sao**",
            "**Ví dụ mẫu**",
            "**Tự làm lại**",
            "**Luyện tập**",
            "**Từ khóa tìm video**",
        ]:
            check(sec in ch, f"Bài {num} thiếu mục {sec}")

        # Kiểm mục Từ khóa tìm video có đúng 2 cụm
        vid_part = ch.split("**Từ khóa tìm video**", 1)[1].strip()
        vid_lines = [l.strip() for l in vid_part.splitlines() if l.strip()]
        check(len(vid_lines) == 2, f"Bài {num} phần Từ khóa tìm video phải có đúng 2 dòng, gặp {len(vid_lines)}")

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

    check(sorted(lessons.keys()) == ["1.10", "1.7", "1.8", "1.9"], f"Danh sách bài sai: {sorted(lessons.keys())}")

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
            m_lg = re.search(r"(?m)^Lời giải:", p)
            check(all([m_da, m_g1, m_g2, m_ns, m_lg]), f"Bài {lesson_id} Câu {qnum} thiếu Gợi ý/Đáp án/Lời giải/Nếu sai")
            qs[qnum] = {
                "level": lvl,
                "stem": stem,
                "dap_an": m_da.group(1).strip() if m_da else "",
                "block": p,
            }
        check(len(qs) == 10, f"Bài {lesson_id} phải có 10 câu luyện, thực tế {len(qs)}")
        check(level_count == {"Rất dễ": 4, "Dễ": 4, "Vừa": 2}, f"Bài {lesson_id} phân bố mức độ sai: {level_count}")
        return qs

    def section_of(lesson_id: str, start_marker: str, end_marker: str) -> str:
        t = lessons[lesson_id]
        return t.split(start_marker, 1)[1].split(end_marker, 1)[0]

    def assert_contains(lesson_id: str, label: str, section_text: str, needle: str) -> None:
        check(needle in section_text, f"Bài {lesson_id} [{label}] thiếu chuỗi kết quả '{needle}'")

    verified_examples = 0
    verified_tut = 0
    verified_practice = 0
    mcq_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    ds_dist = {"Đúng": 0, "Sai": 0}

    # -----------------------------------------------------------------------
    # BÀI 1.7: TẬP XÁC ĐỊNH & KÍ HIỆU KHOẢNG, ĐOẠN, VÔ CỰC
    # -----------------------------------------------------------------------
    vd17 = section_of("1.7", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl17 = section_of("1.7", "**Tự làm lại**", "**Luyện tập**")
    # VD1a: -2 < x <= 5 -> (-2; 5]
    iv_17_1a = parse_interval_or_domain("(-2; 5]")
    verify_domain_by_sampling(iv_17_1a, lambda x: -2 < x <= 5, "1.7 VD1a")
    assert_contains("1.7", "VD1a", vd17, "(-2; 5]")
    # VD1b: y = (x+3)/(x-4) -> x != 4
    dom_17_1b = parse_interval_or_domain(r"\mathbb{R} \setminus \{4\}")
    verify_domain_by_sampling(dom_17_1b, lambda x: x - 4 != 0, "1.7 VD1b")
    assert_contains("1.7", "VD1b", vd17, r"D = \mathbb{R} \setminus \{4\}")
    verified_examples += 1
    # VD2a: sqrt(2x - 6) -> x >= 3
    dom_17_2a = parse_interval_or_domain("[3; +\\infty)")
    verify_domain_by_sampling(dom_17_2a, lambda x: 2 * x - 6 >= 0, "1.7 VD2a")
    assert_contains("1.7", "VD2a", vd17, r"D = [3; +\infty)")
    # VD2b: sqrt(8 - 2x) -> x <= 4
    dom_17_2b = parse_interval_or_domain("(-\\infty; 4]")
    verify_domain_by_sampling(dom_17_2b, lambda x: 8 - 2 * x >= 0, "1.7 VD2b")
    assert_contains("1.7", "VD2b", vd17, r"D = (-\infty; 4]")
    verified_examples += 1
    # VD3: sqrt(x+1)/(x-3) -> x >= -1 and x != 3
    dom_17_3 = parse_interval_or_domain(r"[-1; +\infty) \setminus \{3\}")
    verify_domain_by_sampling(dom_17_3, lambda x: x + 1 >= 0 and x - 3 != 0, "1.7 VD3")
    assert_contains("1.7", "VD3", vd17, r"D = [-1; +\infty) \setminus \{3\}")
    verified_examples += 1
    # Tự làm lại: sqrt(x-2)/(x-5) -> x >= 2 and x != 5
    dom_17_tl = parse_interval_or_domain(r"[2; +\infty) \setminus \{5\}")
    verify_domain_by_sampling(dom_17_tl, lambda x: x - 2 >= 0 and x - 5 != 0, "1.7 Tự làm lại")
    assert_contains("1.7", "Tự làm lại", tl17, r"D = [2; +\infty) \setminus \{5\}")
    verified_tut += 1

    q17 = parse_questions(lessons["1.7"], "1.7")
    dom_checks_17 = {
        1: lambda x: -3 <= x < 4,
        2: lambda x: x + 2 != 0,
        4: lambda x: True,
        5: lambda x: 3 * x - 12 >= 0,
        6: lambda x: 6 - 2 * x >= 0,
        7: lambda x: x - 5 > 0,
        9: lambda x: x * x - 9 != 0,
    }
    for qnum, pred in dom_checks_17.items():
        got = parse_interval_or_domain(q17[qnum]["dap_an"])
        verify_domain_by_sampling(got, pred, f"1.7 Câu {qnum}")
        verified_practice += 1
    # Câu 3 Đ/S: [1; 5] gồm 1 < x < 5 là Sai
    check(not in_domain_set(parse_interval_or_domain("(1; 5)"), Fraction(1)) and in_domain_set(parse_interval_or_domain("[1; 5]"), Fraction(1)), "1.7 Câu 3 kiểm logic")
    check(q17[3]["dap_an"] == "Sai", f"1.7 Câu 3 đáp án sai: {q17[3]['dap_an']}")
    ds_dist[q17[3]["dap_an"]] += 1
    verified_practice += 1
    # Câu 8 MCQ: chỉ A đúng quy ước ngoặc tròn quanh vô cực
    opts_17_8 = parse_mcq_options(q17[8]["stem"])
    da_17_8 = q17[8]["dap_an"]
    valid_17_8 = [
        k for k, v in opts_17_8.items()
        if not re.search(r"\[\s*-\\infty|\+\\infty\s*\]", v)
    ]
    check(valid_17_8 == [da_17_8], f"1.7 Câu 8 sai: {valid_17_8} vs {da_17_8}")
    mcq_dist[da_17_8] += 1
    verified_practice += 1
    # Câu 10 MCQ: sqrt(x+2)/(x-1)
    opts_17_10 = parse_mcq_options(q17[10]["stem"])
    da_17_10 = q17[10]["dap_an"]
    matching_17_10 = []
    for k, v in opts_17_10.items():
        dv = parse_interval_or_domain(v)
        ok = all(
            in_domain_set(dv, Fraction(n, 2)) == (Fraction(n, 2) + 2 >= 0 and Fraction(n, 2) - 1 != 0)
            for n in range(-10, 11)
        )
        if ok:
            matching_17_10.append(k)
    check(matching_17_10 == [da_17_10], f"1.7 Câu 10 sai: {matching_17_10} vs {da_17_10}")
    mcq_dist[da_17_10] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.8: XÉT DẤU & LẬP BẢNG XÉT DẤU
    # -----------------------------------------------------------------------
    vd18 = section_of("1.8", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl18 = section_of("1.8", "**Tự làm lại**", "**Luyện tập**")
    # VD1: -2x + 6 -> nghiệm 3, >0 khi x < 3, <0 khi x > 3
    check((-2 * 3 + 6) == 0 and (-2 * 0 + 6) > 0 and (-2 * 4 + 6) < 0, "1.8 VD1 sai")
    assert_contains("1.8", "VD1", vd18, r"(-\infty; 3)")
    assert_contains("1.8", "VD1", vd18, r"(3; +\infty)")
    verified_examples += 1
    # VD2: x^2 - 5x + 4 < 0 -> (1; 4)
    d18_2, r18_2 = solve_quad_roots(1, -5, 4)
    check(d18_2 == 9 and r18_2 == [Fraction(1), Fraction(4)], "1.8 VD2 nghiệm sai")
    verify_domain_by_sampling(parse_interval_or_domain("(1; 4)"), lambda x: x * x - 5 * x + 4 < 0, "1.8 VD2")
    assert_contains("1.8", "VD2", vd18, "(1; 4)")
    verified_examples += 1
    # VD3: (x-2)/(x+3) <= 0 -> (-3; 2]
    verify_domain_by_sampling(
        parse_interval_or_domain("(-3; 2]"),
        lambda x: x + 3 != 0 and (x - 2) / (x + 3) <= 0,
        "1.8 VD3",
    )
    assert_contains("1.8", "VD3", vd18, "(-3; 2]")
    verified_examples += 1
    # Tự làm lại: (x+1)/(x-4) <= 0 -> [-1; 4)
    verify_domain_by_sampling(
        parse_interval_or_domain("[-1; 4)"),
        lambda x: x - 4 != 0 and (x + 1) / (x - 4) <= 0,
        "1.8 Tự làm lại",
    )
    assert_contains("1.8", "Tự làm lại", tl18, "[-1; 4)")
    verified_tut += 1

    q18 = parse_questions(lessons["1.8"], "1.8")
    # Câu 1: nghiệm 3x - 9 = 0
    m_18_1 = re.fullmatch(r"\$x\s*=\s*(-?\d+)\$", q18[1]["dap_an"])
    check(m_18_1 is not None and 3 * int(m_18_1.group(1)) - 9 == 0, f"1.8 Câu 1 sai: {q18[1]['dap_an']}")
    verified_practice += 1
    # Câu 2, 3, 5, 7, 9: khoảng/đoạn nghiệm bất phương trình
    ineq_checks_18 = {
        2: lambda x: 2 * x - 8 > 0,
        3: lambda x: -x + 5 < 0,
        5: lambda x: x * x - 4 * x + 3 < 0,
        7: lambda x: -x * x + 9 > 0,
        9: lambda x: (x - 1) * (x + 2) <= 0,
    }
    for qnum, pred in ineq_checks_18.items():
        got = parse_interval_or_domain(q18[qnum]["dap_an"])
        verify_domain_by_sampling(got, pred, f"1.8 Câu {qnum}")
        verified_practice += 1
    # Câu 4 Đ/S: x^2 + 4 > 0 với mọi x
    d18_4, r18_4 = solve_quad_roots(1, 0, 4)
    all_pos = d18_4 < 0 and not r18_4 and all(Fraction(n, 2) ** 2 + 4 > 0 for n in range(-20, 21))
    check(all_pos and q18[4]["dap_an"] == "Đúng", f"1.8 Câu 4 sai: {q18[4]['dap_an']}")
    ds_dist[q18[4]["dap_an"]] += 1
    verified_practice += 1
    # Câu 6: a) f(0); b) f(3) cho f(x) = -x^2 + 6x - 5
    f18_6 = lambda x: -(x * x) + 6 * x - 5
    p18_6 = parse_ab_parts(q18[6]["dap_an"])
    check(parse_num(p18_6["a"]) == f18_6(Fraction(0)), f"1.8 Câu 6a sai: {p18_6['a']}")
    check(parse_num(p18_6["b"]) == f18_6(Fraction(3)), f"1.8 Câu 6b sai: {p18_6['b']}")
    verified_practice += 1
    # Câu 8 MCQ: x^2 - 6x + 9
    d18_8, r18_8 = solve_quad_roots(1, -6, 9)
    da_18_8 = q18[8]["dap_an"]
    opts_18_8 = parse_mcq_options(q18[8]["stem"])
    check(
        d18_8 == 0 and r18_8 == [Fraction(3)] and da_18_8 == "D" and "f(3) = 0" in opts_18_8["D"],
        f"1.8 Câu 8 sai: {d18_8}, {r18_8}, {da_18_8}",
    )
    mcq_dist[da_18_8] += 1
    verified_practice += 1
    # Câu 10 MCQ: (x - 3)/(x + 1) <= 0
    opts_18_10 = parse_mcq_options(q18[10]["stem"])
    da_18_10 = q18[10]["dap_an"]
    # Kiểm riêng A, B, D (C là hợp hai khoảng)
    pred_18_10 = lambda x: x + 1 != 0 and (x - 3) / (x + 1) <= 0
    ok_list = []
    for k, v in opts_18_10.items():
        if r"\cup" in v:
            # C: (-inf; -1) U [3; +inf) -> tại x = 0 là False (đề <= 0 cho -3 <= 0 True)
            if pred_18_10(Fraction(0)) == False:
                ok_list.append(k)
        else:
            iv = parse_interval_or_domain(v)
            if all(in_domain_set(iv, Fraction(n, 2)) == pred_18_10(Fraction(n, 2)) for n in range(-10, 11)):
                ok_list.append(k)
    check(ok_list == [da_18_10], f"1.8 Câu 10 sai: {ok_list} vs {da_18_10}")
    mcq_dist[da_18_10] += 1
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.9: HỆ TRỤC TỌA ĐỘ OXY & ĐỌC ĐỒ THỊ
    # -----------------------------------------------------------------------
    vd19 = section_of("1.9", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl19 = section_of("1.9", "**Tự làm lại**", "**Luyện tập**")
    # VD1: A(3;-2) góc IV, B(0;4) trên Oy, C(-5;0) trên Ox
    check("góc phần tư IV" in vd19 and "trục tung $Oy$" in vd19 and "trục hoành $Ox$" in vd19, "1.9 VD1 sai")
    verified_examples += 1
    # VD2: f(x) = x^2 - 2x - 3
    f19_2 = lambda x: x * x - 2 * x - 3
    tbl_19_2 = {x: f19_2(x) for x in range(-2, 5)}
    check(tbl_19_2 == {-2: 5, -1: 0, 0: -3, 1: -4, 2: -3, 3: 0, 4: 5}, f"1.9 VD2 bảng sai: {tbl_19_2}")
    check(tbl_19_2[0] == -3 and tbl_19_2[-1] == 0 and tbl_19_2[3] == 0, "1.9 VD2 giao trục sai")
    check(f19_2(2) == -3 and f19_2(-1) != 4, "1.9 VD2 kiểm điểm sai")
    assert_contains("1.9", "VD2", vd19, "(0; -3)")
    assert_contains("1.9", "VD2", vd19, "(-1; 0)")
    assert_contains("1.9", "VD2", vd19, "(3; 0)")
    verified_examples += 1
    # VD3: bảng 7 điểm y = g(x) cắt y = 2 tại 3 điểm
    pts_g = [(-2, -3), (-1, 1), (0, 3), (1, 1), (2, -1), (3, 1), (4, 5)]
    cross_g_2 = count_horizontal_crossings(pts_g, 2)
    check(cross_g_2 == 3 and dict(pts_g)[0] == 3, f"1.9 VD3 sai: {cross_g_2}")
    assert_contains("1.9", "VD3", vd19, "3$ điểm")
    verified_examples += 1
    # Tự làm lại: bảng 6 điểm y = h(x)
    pts_h = [(-3, 4), (-1, 0), (0, -1), (1, 0), (2, 2), (3, 0)]
    check(dict(pts_h)[2] == 2 and dict(pts_h)[0] == -1, "1.9 Tự làm lại giá trị sai")
    check(count_horizontal_crossings(pts_h, 0) == 3, "1.9 Tự làm lại số giao điểm Ox sai")
    check(max(y for _, y in pts_h) == 4, "1.9 Tự làm lại GTLN sai")
    assert_contains("1.9", "Tự làm lại", tl19, "(0; -1)")
    verified_tut += 1

    q19 = parse_questions(lessons["1.9"], "1.9")
    # Câu 1: M(-4; 7) -> a) -4; b) 7
    p19_1 = parse_ab_parts(q19[1]["dap_an"])
    check(parse_num(p19_1["a"]) == -4 and parse_num(p19_1["b"]) == 7, f"1.9 Câu 1 sai: {p19_1}")
    verified_practice += 1
    # Câu 2: y = 3x - 5 cắt Oy tại (0; -5)
    check(parse_pair(q19[2]["dap_an"]) == (Fraction(0), Fraction(3 * 0 - 5)), f"1.9 Câu 2 sai: {q19[2]['dap_an']}")
    verified_practice += 1
    # Câu 3 Đ/S: A(2; 1) thuộc y = x^2 - 3
    check((2 * 2 - 3 == 1) and q19[3]["dap_an"] == "Đúng", f"1.9 Câu 3 sai: {q19[3]['dap_an']}")
    ds_dist[q19[3]["dap_an"]] += 1
    verified_practice += 1
    # Câu 4 MCQ: K(-3; -5) ở góc phần tư III
    da_19_4 = q19[4]["dap_an"]
    opts_19_4 = parse_mcq_options(q19[4]["stem"])
    check((-3 < 0 and -5 < 0) and da_19_4 == "C" and "III" in opts_19_4["C"], f"1.9 Câu 4 sai: {da_19_4}")
    mcq_dist[da_19_4] += 1
    verified_practice += 1
    # Câu 5: y = 2x - 6 cắt Ox tại (3; 0)
    pair_19_5 = parse_pair(q19[5]["dap_an"])
    check(pair_19_5[1] == 0 and 2 * pair_19_5[0] - 6 == 0, f"1.9 Câu 5 sai: {pair_19_5}")
    verified_practice += 1
    # Câu 6: f(-2) với f(x) = x^2 - 4x + 1
    f19_6 = (-2) ** 2 - 4 * (-2) + 1
    check(parse_num(q19[6]["dap_an"]) == f19_6, f"1.9 Câu 6 sai: {q19[6]['dap_an']} vs {f19_6}")
    verified_practice += 1
    # Câu 7: tìm x để f(x) = 5 từ bảng
    tbl_19_7 = [(-2, 5), (-1, 2), (0, 1), (1, 2), (2, 5)]
    xs_19_7 = sorted(Fraction(x) for x, y in tbl_19_7 if y == 5)
    raw_19_7 = q19[7]["dap_an"].strip().strip("$")
    got_19_7 = sorted(parse_num(re.sub(r"^x\s*=\s*", "", p.strip())) for p in raw_19_7.split(";"))
    check(got_19_7 == xs_19_7, f"1.9 Câu 7 sai: {got_19_7} vs {xs_19_7}")
    verified_practice += 1
    # Câu 8 MCQ: điểm nào nằm trên Oy
    opts_19_8 = parse_mcq_options(q19[8]["stem"])
    da_19_8 = q19[8]["dap_an"]
    on_oy = [k for k, v in opts_19_8.items() if parse_pair(v)[0] == 0]
    check(on_oy == [da_19_8], f"1.9 Câu 8 sai: {on_oy} vs {da_19_8}")
    mcq_dist[da_19_8] += 1
    verified_practice += 1
    # Câu 9: hai giao điểm Ox của y = x^2 - 2x - 3
    _, rs_19_9 = solve_quad_roots(1, -2, -3)
    p19_9 = parse_ab_parts(q19[9]["dap_an"])
    check(
        parse_pair(p19_9["a"]) == (rs_19_9[0], Fraction(0))
        and parse_pair(p19_9["b"]) == (rs_19_9[1], Fraction(0)),
        f"1.9 Câu 9 sai: {p19_9} vs {rs_19_9}",
    )
    verified_practice += 1
    # Câu 10: số giao điểm g(x) với y = 2
    check(int(parse_num(q19[10]["dap_an"])) == count_horizontal_crossings(pts_g, 2), f"1.9 Câu 10 sai: {q19[10]['dap_an']}")
    verified_practice += 1

    # -----------------------------------------------------------------------
    # BÀI 1.10: GIỚI HẠN CƠ BẢN TẠI VÔ CỰC VÀ TẠI MỘT ĐIỂM
    # -----------------------------------------------------------------------
    vd110 = section_of("1.10", "**Ví dụ mẫu**", "**Tự làm lại**")
    tl110 = section_of("1.10", "**Tự làm lại**", "**Luyện tập**")
    # VD1a: lim x->3 (2x^2 - 5x + 1) = 4; VD1b: lim x->1 (3x+1)/(x+1) = 2
    check(2 * 3 * 3 - 5 * 3 + 1 == 4, "1.10 VD1a sai")
    check(Fraction(3 * 1 + 1, 1 + 1) == 2, "1.10 VD1b sai")
    assert_contains("1.10", "VD1a", vd110, "bằng $4$")
    assert_contains("1.10", "VD1b", vd110, "= 2")
    verified_examples += 1
    # VD2a: (4x - 1)/(2x + 3) -> 2; VD2b: -2x^3 + 5x khi x -> -inf -> +inf
    check(rational_limit_inf([Fraction(4), Fraction(-1)], [Fraction(2), Fraction(3)]) == ("num", Fraction(2)), "1.10 VD2a sai")
    check(poly_limit_inf([Fraction(-2), Fraction(0), Fraction(5), Fraction(0)], "-inf") == "+inf", "1.10 VD2b sai")
    assert_contains("1.10", "VD2a", vd110, "= 2")
    assert_contains("1.10", "VD2b", vd110, r"+\infty")
    verified_examples += 1
    # VD3a: (x^2 - 4)/(x - 2) khi x -> 2 -> 4; VD3b: (2x+1)/(x-3) khi x -> 3+ -> +inf
    f110_3a = lambda x: (x * x - 4) / (x - 2)
    check(abs(f110_3a(Fraction(20001, 10000)) - 4) < Fraction(1, 1000), "1.10 VD3a kiểm số sai")
    check(abs(f110_3a(Fraction(19999, 10000)) - 4) < Fraction(1, 1000), "1.10 VD3a kiểm số sai")
    check(one_sided_limit_pole(lambda x: 2 * x + 1, lambda x: x - 3, Fraction(3), "+") == "+inf", "1.10 VD3b sai")
    assert_contains("1.10", "VD3a", vd110, "A = 2 + 2 = 4")
    assert_contains("1.10", "VD3b", vd110, r"B = +\infty")
    verified_examples += 1
    # Tự làm lại: I = lim x->3 (x^2 - 9)/(x - 3) = 6; J = lim x->1- (x+2)/(x-1) = -inf
    f110_tla = lambda x: (x * x - 9) / (x - 3)
    check(abs(f110_tla(Fraction(30001, 10000)) - 6) < Fraction(1, 1000), "1.10 Tự làm lại a sai")
    check(one_sided_limit_pole(lambda x: x + 2, lambda x: x - 1, Fraction(1), "-") == "-inf", "1.10 Tự làm lại b sai")
    assert_contains("1.10", "Tự làm lại a", tl110, "= 6")
    assert_contains("1.10", "Tự làm lại b", tl110, r"J = -\infty")
    verified_tut += 1

    # Kiểm bảng chia bánh & bảng 1/(x-2) ở phần Vì sao
    vs110 = section_of("1.10", "**Vì sao**", "**Ví dụ mẫu**")
    check(Fraction(1, 1000) == Fraction(1, 1000) and "0{,}001" in vs110, "1.10 Vì sao bảng 1/x sai")
    check(Fraction(1, Fraction(2001, 1000) - 2) == 1000 and "+1\\,000" in vs110, "1.10 Vì sao bảng 1/(x-2) sai")

    q110 = parse_questions(lessons["1.10"], "1.10")
    # Câu 1: lim x->2 (x^2 + 3x - 1) = 9
    check(parse_limit_val(q110[1]["dap_an"]) == ("num", Fraction(2 * 2 + 3 * 2 - 1)), f"1.10 Câu 1 sai: {q110[1]['dap_an']}")
    verified_practice += 1
    # Câu 2 Đ/S: (x + 2)/(x^2 + 1) -> 0 != 1 nên Sai
    lim_110_2 = rational_limit_inf([Fraction(1), Fraction(2)], [Fraction(1), Fraction(0), Fraction(1)])
    check(lim_110_2 == ("num", Fraction(0)) and q110[2]["dap_an"] == "Sai", f"1.10 Câu 2 sai: {lim_110_2}, {q110[2]['dap_an']}")
    ds_dist[q110[2]["dap_an"]] += 1
    verified_practice += 1
    # Câu 3: lim x->+inf 5/x = 0
    check(parse_limit_val(q110[3]["dap_an"]) == rational_limit_inf([Fraction(5)], [Fraction(1), Fraction(0)]), f"1.10 Câu 3 sai: {q110[3]['dap_an']}")
    verified_practice += 1
    # Câu 4: lim x->-1 (x + 5)/(x + 3) = 2
    check(parse_limit_val(q110[4]["dap_an"]) == ("num", Fraction(-1 + 5, -1 + 3)), f"1.10 Câu 4 sai: {q110[4]['dap_an']}")
    verified_practice += 1
    # Câu 5: lim x->+inf (6x - 5)/(2x + 1) = 3
    check(parse_limit_val(q110[5]["dap_an"]) == rational_limit_inf([Fraction(6), Fraction(-5)], [Fraction(2), Fraction(1)]), f"1.10 Câu 5 sai: {q110[5]['dap_an']}")
    verified_practice += 1
    # Câu 6: lim x->-inf (-3x + 2)/(2x - 7) = -3/2
    check(parse_limit_val(q110[6]["dap_an"]) == rational_limit_inf([Fraction(-3), Fraction(2)], [Fraction(2), Fraction(-7)]), f"1.10 Câu 6 sai: {q110[6]['dap_an']}")
    verified_practice += 1
    # Câu 7: lim x->+inf (4x^2 + x - 1)/(2x^2 + 3) = 2
    check(parse_limit_val(q110[7]["dap_an"]) == rational_limit_inf([Fraction(4), Fraction(1), Fraction(-1)], [Fraction(2), Fraction(0), Fraction(3)]), f"1.10 Câu 7 sai: {q110[7]['dap_an']}")
    verified_practice += 1
    # Câu 8 MCQ: lim x->-inf (x^3 - 4x) = -inf
    exp_110_8 = poly_limit_inf([Fraction(1), Fraction(0), Fraction(-4), Fraction(0)], "-inf")
    opts_110_8 = parse_mcq_options(q110[8]["stem"])
    da_110_8 = q110[8]["dap_an"]
    match_110_8 = [k for k, v in opts_110_8.items() if parse_limit_val(v)[0] == exp_110_8]
    check(match_110_8 == [da_110_8], f"1.10 Câu 8 sai: {match_110_8} vs {da_110_8}")
    mcq_dist[da_110_8] += 1
    verified_practice += 1
    # Câu 9: a) lim x->4 (x^2-16)/(x-4) = 8; b) lim x->0 (x^2+5x)/x = 5
    p110_9 = parse_ab_parts(q110[9]["dap_an"])
    val_9a = ((Fraction(40001, 10000) ** 2 - 16) / (Fraction(40001, 10000) - 4))
    val_9b = ((Fraction(1, 10000) ** 2 + 5 * Fraction(1, 10000)) / Fraction(1, 10000))
    check(abs(val_9a - parse_num(p110_9["a"])) < Fraction(1, 1000), f"1.10 Câu 9a sai: {p110_9['a']} vs {val_9a}")
    check(abs(val_9b - parse_num(p110_9["b"])) < Fraction(1, 1000), f"1.10 Câu 9b sai: {p110_9['b']} vs {val_9b}")
    verified_practice += 1
    # Câu 10 MCQ: lim x->2- 3/(x - 2) = -inf
    exp_110_10 = one_sided_limit_pole(lambda x: Fraction(3), lambda x: x - 2, Fraction(2), "-")
    opts_110_10 = parse_mcq_options(q110[10]["stem"])
    da_110_10 = q110[10]["dap_an"]
    match_110_10 = [k for k, v in opts_110_10.items() if parse_limit_val(v)[0] == exp_110_10]
    check(match_110_10 == [da_110_10], f"1.10 Câu 10 sai: {match_110_10} vs {da_110_10}")
    mcq_dist[da_110_10] += 1
    verified_practice += 1

    # Kiểm cân bằng MCQ và Đúng/Sai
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
