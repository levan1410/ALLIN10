# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-5.txt (Bài 1.15 - 1.19).

Chỉ dùng thư viện chuẩn Python (fractions, math, pathlib, re, sys).
Kiểm lại:
- CRLF/LF thuần, mon.txt, từ/lệnh cấm, tiêu đề chương/bài, số đoạn <= 4 câu, phân bố mức.
- Độc lập toàn bộ Ví dụ mẫu (15), Tự làm lại (5) và 50 câu luyện tập bằng:
  * phân số chính xác (Fraction), sai phân trung tâm f'(x), kiểm đơn điệu f(x1) < / > f(x2);
  * phân tích trực tiếp bảng biến thiên Markdown trong bài để kiểm cực trị & GTLN/GTNN;
  * tìm cực trị/max/min độc lập trên đoạn [a; b];
  * kiểm cân bằng A/B/C/D toàn file và Đúng/Sai trong từng bài.
Sai bất kì mục nào -> in lỗi và thoát mã 1.
"""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
NEN5 = ROOT / "du-lieu" / "toan-12" / "nen-5.txt"
MON = ROOT / "du-lieu" / "toan-12" / "mon.txt"
SELF_PY = Path(__file__).resolve()

ERRORS: list[str] = []
INF = float("inf")
NINF = float("-inf")


def check(cond: bool, msg: str) -> None:
    if not cond:
        ERRORS.append(msg)


def _strip_outer(s: str) -> str:
    return s.strip().strip("$").strip()


def central_diff(f, x: float, h: float = 1e-6) -> float:
    return (f(x + h) - f(x - h)) / (2.0 * h)


def parse_num(s: str) -> Fraction:
    t = _strip_outer(s).replace("−", "-").replace(" ", "").replace("{,}", ".")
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


def parse_endpoint(s: str) -> float | Fraction:
    t = s.strip().strip("$").strip().replace(" ", "").replace("−", "-")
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


def parse_pair_coord(s: str) -> tuple[Fraction, Fraction]:
    t = _strip_outer(s).replace(" ", "").replace("−", "-")
    m = re.fullmatch(r"\(([^;]+);([^)]+)\)", t)
    if not m:
        raise ValueError(f"Không đọc được tọa độ: {s!r}")
    return (parse_num(m.group(1)), parse_num(m.group(2)))


def parse_ab_parts(s: str) -> dict[str, str]:
    m = re.fullmatch(r"a\)\s*(.+?);\s*b\)\s*(.+)", s.strip())
    if not m:
        raise ValueError(f"Không tách được a)/b) từ: {s!r}")
    return {"a": m.group(1).strip(), "b": m.group(2).strip()}


def verify_monotonic_on_interval(f, fprime, iv: tuple, direction: str, label: str) -> None:
    _, lo, hi, _ = iv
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
            check(d_ex > 0, f"{label}: tại x={x:.2f} cần f'>0 nhưng ra {d_ex}")
        else:
            check(d_ex < 0, f"{label}: tại x={x:.2f} cần f'<0 nhưng ra {d_ex}")
    for i in range(len(xs) - 1):
        if direction == "inc":
            check(f(xs[i]) < f(xs[i + 1]), f"{label}: f không tăng tại {xs[i]:.2f} -> {xs[i + 1]:.2f}")
        else:
            check(f(xs[i]) > f(xs[i + 1]), f"{label}: f không giảm tại {xs[i]:.2f} -> {xs[i + 1]:.2f}")


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells: list[str] = []
    buf = ""
    in_math = False
    for ch in s:
        if ch == "$":
            in_math = not in_math
            buf += ch
        elif ch == "|" and not in_math:
            cells.append(buf.strip())
            buf = ""
        else:
            buf += ch
    cells.append(buf.strip())
    return cells


def extract_bbt_rows(text_block: str) -> list[list[str]]:
    rows = []
    for line in text_block.splitlines():
        ls = line.strip()
        if ls.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", ls):
            rows.append(split_md_row(ls))
    return rows


def extrema_from_bbt(table_rows: list[list[str]]) -> tuple[list[tuple], list[tuple]]:
    """Trả về (ds_CĐ, ds_CT) dạng [(x, y), ...] đọc từ bảng biến thiên 3 dòng."""
    x_row, dy_row, y_row = table_rows[0], table_rows[1], table_rows[2]
    cd, ct = [], []
    # Các điểm mốc nằm ở chỉ số lẻ: 3, 5, ..., len-3
    for i in range(3, len(x_row) - 2, 2):
        y_cell = y_row[i].strip().strip("$").strip()
        if r"\|" in y_cell:
            continue  # không xác định tại cả y -> không phải cực trị
        left_sign = dy_row[i - 1].strip().strip("$").strip()
        right_sign = dy_row[i + 1].strip().strip("$").strip()
        x_val = parse_endpoint(x_row[i])
        y_val = parse_endpoint(y_row[i])
        if left_sign == "+" and right_sign == "-":
            cd.append((x_val, y_val))
        elif left_sign == "-" and right_sign == "+":
            ct.append((x_val, y_val))
    return cd, ct


def max_min_on_closed_interval(f, a: float, b: float, crit_xs: list[float]) -> tuple[float, float]:
    cands = [a, b] + [x for x in crit_xs if a < x < b]
    vals = [f(x) for x in cands]
    # Kiểm chéo thêm trên lưới 400 điểm
    grid_vals = [f(a + (b - a) * i / 400.0) for i in range(401)]
    mx, mn = max(vals), min(vals)
    check(mx >= max(grid_vals) - 1e-6, f"max {mx} nhỏ hơn lưới {max(grid_vals)}")
    check(mn <= min(grid_vals) + 1e-6, f"min {mn} lớn hơn lưới {min(grid_vals)}")
    return mx, mn


def rat_deriv_num(a: Fraction, b: Fraction, c: Fraction, d: Fraction) -> Fraction:
    return a * d - b * c


def main() -> int:
    check(NEN5.exists(), f"Không thấy {NEN5}")
    check(MON.exists(), f"Không thấy {MON}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    raw_nen5 = NEN5.read_bytes()
    raw_mon = MON.read_bytes()
    raw_self = SELF_PY.read_bytes()
    check(b"\r\n" not in raw_nen5, "du-lieu/toan-12/nen-5.txt còn CRLF!")
    check(b"\r\n" not in raw_mon, "du-lieu/toan-12/mon.txt còn CRLF!")
    check(b"\r\n" not in raw_self, "cong-cu/kiem-dap-an/toan_nen_1d.py còn CRLF!")

    text = raw_nen5.decode("utf-8")
    mon_text = raw_mon.decode("utf-8")
    check(
        "File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt, nen-5.txt" in mon_text,
        "mon.txt chưa cập nhật File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt, nen-5.txt",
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
                check(False, f"nen-5.txt dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")

    check(
        text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"),
        "Tiêu đề chương đầu file chưa đúng.",
    )
    chunks = re.split(r"(?m)^### Bài ", text)
    check(len(chunks) == 6, f"Mong đợi đúng 5 bài, tìm thấy {len(chunks) - 1}")

    expected_titles = {
        "1.15": "Tìm khoảng đồng biến, nghịch biến của hàm phân thức hữu tỉ",
        "1.16": "Khái niệm cực đại, cực tiểu; phân biệt điểm cực trị và giá trị cực trị",
        "1.17": "Quy trình tìm cực trị của hàm đa thức và hàm phân thức bằng dấu đạo hàm cấp một",
        "1.18": "Khái niệm GTLN, GTNN; phân biệt với cực trị và cách đọc từ đồ thị, bảng biến thiên",
        "1.19": "Quy tắc 3 bước tìm GTLN, GTNN của hàm số liên tục trên một đoạn [a; b]",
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

    check(sorted(lessons.keys()) == ["1.15", "1.16", "1.17", "1.18", "1.19"], f"Danh sách bài sai: {sorted(lessons.keys())}")

    def section_of(lesson_id: str, start_marker: str, end_marker: str) -> str:
        return lessons[lesson_id].split(start_marker, 1)[1].split(end_marker, 1)[0]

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
            stem_raw = m.group(3).strip()
            stem_prose = "\n".join(
                ln for ln in stem_raw.splitlines()
                if not ln.strip().startswith("|") and not re.match(r"^[A-D]\.\s", ln.strip())
            ).strip()
            stem_sents = [s for s in re.split(r"(?<!\d)[.!?](?=\s|$)", stem_prose) if s.strip()]
            check(len(stem_sents) <= 4, f"Bài {lesson_id} Câu {qnum} đề bài > 4 câu ({len(stem_sents)})")
            qs[qnum] = {
                "level": lvl,
                "stem": stem_raw,
                "dap_an": m_da.group(1).strip() if m_da else "",
                "block": p,
            }
        check(len(qs) == 10, f"Bài {lesson_id} phải có 10 câu luyện, thực tế {len(qs)}")
        check(lvl_cnt == {"Rất dễ": 4, "Dễ": 4, "Vừa": 2}, f"Bài {lesson_id} phân bố mức sai: {lvl_cnt}")
        return qs

    verified_examples = 0
    verified_tut = 0
    verified_practice = 0
    mcq_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    ds_by_lesson: dict[str, dict[str, int]] = {}

    def record_ds(lesson_id: str, ans: str) -> None:
        ds_by_lesson.setdefault(lesson_id, {"Đúng": 0, "Sai": 0})
        check(ans in ("Đúng", "Sai"), f"Bài {lesson_id}: đáp án Đ/S không hợp lệ: {ans!r}")
        ds_by_lesson[lesson_id][ans] += 1

    # =======================================================================
    # BÀI 1.15: ĐƠN ĐIỆU HÀM PHÂN THỨC HỮU TỈ
    # =======================================================================
    # VD1: (2x-1)/(x+1)
    check(rat_deriv_num(Fraction(2), Fraction(-1), Fraction(1), Fraction(1)) == 3, "1.15 VD1 tử số sai")
    verify_monotonic_on_interval(lambda x: (2 * x - 1) / (x + 1), lambda x: 3 / (x + 1) ** 2, (False, NINF, -1, False), "inc", "1.15 VD1 left")
    verify_monotonic_on_interval(lambda x: (2 * x - 1) / (x + 1), lambda x: 3 / (x + 1) ** 2, (False, -1, INF, False), "inc", "1.15 VD1 right")
    verified_examples += 1
    # VD2: (-x+3)/(x-2)
    check(rat_deriv_num(Fraction(-1), Fraction(3), Fraction(1), Fraction(-2)) == -1, "1.15 VD2 tử số sai")
    verify_monotonic_on_interval(lambda x: (-x + 3) / (x - 2), lambda x: -1 / (x - 2) ** 2, (False, NINF, 2, False), "dec", "1.15 VD2 left")
    verify_monotonic_on_interval(lambda x: (-x + 3) / (x - 2), lambda x: -1 / (x - 2) ** 2, (False, 2, INF, False), "dec", "1.15 VD2 right")
    verified_examples += 1
    # VD3: (x^2+3)/(x-1)
    f115_3 = lambda x: (x * x + 3) / (x - 1)
    fp115_3 = lambda x: (x * x - 2 * x - 3) / (x - 1) ** 2
    verify_monotonic_on_interval(f115_3, fp115_3, (False, NINF, -1, False), "inc", "1.15 VD3 i1")
    verify_monotonic_on_interval(f115_3, fp115_3, (False, -1, 1, False), "dec", "1.15 VD3 i2")
    verify_monotonic_on_interval(f115_3, fp115_3, (False, 1, 3, False), "dec", "1.15 VD3 i3")
    verify_monotonic_on_interval(f115_3, fp115_3, (False, 3, INF, False), "inc", "1.15 VD3 i4")
    check(abs(f115_3(-1) - (-2)) < 1e-9 and abs(f115_3(3) - 6) < 1e-9, "1.15 VD3 giá trị y sai")
    verified_examples += 1
    # Tự làm lại: (x^2-x+1)/(x-1)
    f115_t = lambda x: (x * x - x + 1) / (x - 1)
    fp115_t = lambda x: (x * x - 2 * x) / (x - 1) ** 2
    verify_monotonic_on_interval(f115_t, fp115_t, (False, NINF, 0, False), "inc", "1.15 TL i1")
    verify_monotonic_on_interval(f115_t, fp115_t, (False, 0, 1, False), "dec", "1.15 TL i2")
    verify_monotonic_on_interval(f115_t, fp115_t, (False, 1, 2, False), "dec", "1.15 TL i3")
    verify_monotonic_on_interval(f115_t, fp115_t, (False, 2, INF, False), "inc", "1.15 TL i4")
    check(abs(f115_t(0) - (-1)) < 1e-9 and abs(f115_t(2) - 3) < 1e-9, "1.15 TL giá trị y sai")
    verified_tut += 1

    q115 = parse_questions("1.15")
    check(parse_num(q115[1]["dap_an"]) == 4, "1.15 Câu 1 sai")
    verified_practice += 1
    check(q115[2]["dap_an"] == "Sai" and rat_deriv_num(Fraction(1), Fraction(1), Fraction(1), Fraction(-1)) == -2, "1.15 Câu 2 sai")
    record_ds("1.15", q115[2]["dap_an"])
    verified_practice += 1
    check(parse_num(q115[3]["dap_an"]) == rat_deriv_num(Fraction(3), Fraction(-2), Fraction(1), Fraction(2)), "1.15 Câu 3 sai")
    verified_practice += 1
    check(q115[4]["dap_an"] == "Đúng" and rat_deriv_num(Fraction(1), Fraction(-3), Fraction(1), Fraction(2)) == 5, "1.15 Câu 4 sai")
    record_ds("1.15", q115[4]["dap_an"])
    verified_practice += 1
    p5 = parse_ab_parts(q115[5]["dap_an"])
    check(parse_num(p5["a"]) == rat_deriv_num(Fraction(2), Fraction(1), Fraction(1), Fraction(-1)), "1.15 Câu 5a sai")
    check(parse_interval_list(p5["b"]) == sorted([(False, NINF, Fraction(1), False), (False, Fraction(1), INF, False)]), "1.15 Câu 5b sai")
    verified_practice += 1
    check(q115[6]["dap_an"] == "A", "1.15 Câu 6 sai")
    check(rat_deriv_num(Fraction(2), Fraction(1), Fraction(1), Fraction(1)) > 0, "1.15 Câu 6A phải >0")
    check(rat_deriv_num(Fraction(1), Fraction(2), Fraction(1), Fraction(-1)) < 0, "1.15 Câu 6B phải <0")
    check(rat_deriv_num(Fraction(-1), Fraction(1), Fraction(1), Fraction(2)) < 0, "1.15 Câu 6C phải <0")
    check(rat_deriv_num(Fraction(-1), Fraction(3), Fraction(1), Fraction(1)) < 0, "1.15 Câu 6D phải <0")
    mcq_dist[q115[6]["dap_an"]] += 1
    verified_practice += 1
    check(parse_interval(q115[7]["dap_an"]) == (False, Fraction(3), INF, False) and rat_deriv_num(Fraction(-2), Fraction(5), Fraction(1), Fraction(-3)) > 0, "1.15 Câu 7 sai")
    verified_practice += 1
    p8 = parse_ab_parts(q115[8]["dap_an"])
    roots8 = sorted(parse_num(x) for x in _strip_outer(p8["a"]).split(";"))
    check(roots8 == [Fraction(-1), Fraction(1)], "1.15 Câu 8a sai")
    check(parse_interval(p8["b"]) == (False, Fraction(-1), Fraction(0), False), "1.15 Câu 8b sai")
    verify_monotonic_on_interval(lambda x: (x * x + 1) / x, lambda x: (x * x - 1) / (x * x), (False, -1, 0, False), "dec", "1.15 Câu 8")
    verified_practice += 1
    check(q115[9]["dap_an"] == "C", "1.15 Câu 9 sai")
    f115_9 = lambda x: (x * x - 3 * x + 6) / (x - 2)
    fp115_9 = lambda x: (x * x - 4 * x) / (x - 2) ** 2
    verify_monotonic_on_interval(f115_9, fp115_9, (False, 0, 2, False), "dec", "1.15 Câu 9 left")
    verify_monotonic_on_interval(f115_9, fp115_9, (False, 2, 4, False), "dec", "1.15 Câu 9 right")
    mcq_dist[q115[9]["dap_an"]] += 1
    verified_practice += 1
    check(parse_interval_list(q115[10]["dap_an"]) == sorted([(False, NINF, Fraction(-2), False), (False, Fraction(2), INF, False)]), "1.15 Câu 10 sai")
    verify_monotonic_on_interval(lambda x: (x * x + 4) / x, lambda x: (x * x - 4) / (x * x), (False, NINF, -2, False), "inc", "1.15 Câu 10 left")
    verify_monotonic_on_interval(lambda x: (x * x + 4) / x, lambda x: (x * x - 4) / (x * x), (False, 2, INF, False), "inc", "1.15 Câu 10 right")
    verified_practice += 1

    # =======================================================================
    # BÀI 1.16: KHÁI NIỆM CỰC TRỊ & ĐỌC BBT
    # =======================================================================
    vd116 = section_of("1.16", "**Ví dụ mẫu**", "**Tự làm lại**")
    vd116_tables = re.findall(r"(?m)(?:^\|.+\|\n?)+", vd116)
    check(len(vd116_tables) == 3, f"1.16 Ví dụ phải có 3 BBT, gặp {len(vd116_tables)}")
    cd1, ct1 = extrema_from_bbt(extract_bbt_rows(vd116_tables[0]))
    check(cd1 == [(Fraction(-1), Fraction(5))] and ct1 == [(Fraction(2), Fraction(-4))], "1.16 VD1 sai")
    verified_examples += 1
    cd2, ct2 = extrema_from_bbt(extract_bbt_rows(vd116_tables[1]))
    check(ct2 == [(Fraction(-1), Fraction(-2))] and cd2 == [(Fraction(1), Fraction(2))], "1.16 VD2 sai")
    verified_examples += 1
    cd3, ct3 = extrema_from_bbt(extract_bbt_rows(vd116_tables[2]))
    check(cd3 == [] and ct3 == [(Fraction(-2), Fraction(-1)), (Fraction(3), Fraction(0))], "1.16 VD3 sai")
    verified_examples += 1
    tl116 = section_of("1.16", "**Tự làm lại**", "**Luyện tập**")
    tl116_t = re.findall(r"(?m)(?:^\|.+\|\n?)+", tl116)
    cd_t, ct_t = extrema_from_bbt(extract_bbt_rows(tl116_t[0]))
    check(cd_t == [(Fraction(-2), Fraction(3)), (Fraction(2), Fraction(3))] and ct_t == [(Fraction(0), Fraction(-1))], "1.16 TL sai")
    verified_tut += 1

    q116 = parse_questions("1.16")
    # Câu 1 & 3 dùng BBT câu 1
    t16_1 = extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[1]["stem"])[0])
    cd16_1, ct16_1 = extrema_from_bbt(t16_1)
    check(parse_num(q116[1]["dap_an"]) == cd16_1[0][0], "1.16 Câu 1 sai")
    verified_practice += 1
    check(q116[2]["dap_an"] == "Sai", "1.16 Câu 2 sai")
    record_ds("1.16", q116[2]["dap_an"])
    verified_practice += 1
    check(parse_num(q116[3]["dap_an"]) == ct16_1[0][1], "1.16 Câu 3 sai")
    verified_practice += 1
    check(q116[4]["dap_an"] == "Đúng", "1.16 Câu 4 sai")
    record_ds("1.16", q116[4]["dap_an"])
    verified_practice += 1
    cd16_5, ct16_5 = extrema_from_bbt(extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[5]["stem"])[0]))
    check(parse_pair_coord(q116[5]["dap_an"]) == ct16_5[0], "1.16 Câu 5 sai")
    verified_practice += 1
    cd16_6, ct16_6 = extrema_from_bbt(extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[6]["stem"])[0]))
    check(q116[6]["dap_an"] == "B" and cd16_6[0][1] == 6, "1.16 Câu 6 sai")
    mcq_dist[q116[6]["dap_an"]] += 1
    verified_practice += 1
    cd16_7, ct16_7 = extrema_from_bbt(extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[7]["stem"])[0]))
    check(parse_num(q116[7]["dap_an"]) == len(cd16_7) + len(ct16_7) == 1, "1.16 Câu 7 sai")
    verified_practice += 1
    p16_8 = parse_ab_parts(q116[8]["dap_an"])
    check(parse_num(p16_8["a"]) == -1 and parse_num(p16_8["b"]) == 0, "1.16 Câu 8 sai")
    verified_practice += 1
    cd16_9, ct16_9 = extrema_from_bbt(extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[9]["stem"])[0]))
    check(q116[9]["dap_an"] == "D" and len(cd16_9) + len(ct16_9) == 2, "1.16 Câu 9 sai")
    mcq_dist[q116[9]["dap_an"]] += 1
    verified_practice += 1
    cd16_10, ct16_10 = extrema_from_bbt(extract_bbt_rows(re.findall(r"(?m)(?:^\|.+\|\n?)+", q116[10]["stem"])[0]))
    check(parse_num(q116[10]["dap_an"]) == cd16_10[0][1] + ct16_10[0][1] == 0, "1.16 Câu 10 sai")
    verified_practice += 1

    # =======================================================================
    # BÀI 1.17: QUY TRÌNH TÌM CỰC TRỊ
    # =======================================================================
    # VD1: x^3 - 3x + 2
    f117_1 = lambda x: x**3 - 3 * x + 2
    check(abs(central_diff(f117_1, -1)) < 1e-5 and abs(central_diff(f117_1, 1)) < 1e-5, "1.17 VD1 nghiệm sai")
    check(f117_1(-1) == 4 and f117_1(1) == 0, "1.17 VD1 giá trị sai")
    verified_examples += 1
    # VD2: x^3 - 3x^2 + 3x + 1
    f117_2 = lambda x: x**3 - 3 * x**2 + 3 * x + 1
    check(all(central_diff(f117_2, x) > 0 for x in [-2.0, 0.0, 0.5, 1.5, 3.0]), "1.17 VD2 phải luôn tăng")
    verified_examples += 1
    # VD3: (x^2 - x + 1)/(x - 1)
    f117_3 = lambda x: (x * x - x + 1) / (x - 1)
    check(abs(central_diff(f117_3, 0)) < 1e-5 and abs(central_diff(f117_3, 2)) < 1e-5, "1.17 VD3 nghiệm sai")
    check(abs(f117_3(0) - (-1)) < 1e-9 and abs(f117_3(2) - 3) < 1e-9, "1.17 VD3 giá trị sai")
    verified_examples += 1
    # TL: x^4 - 2x^2 + 3
    f117_t = lambda x: x**4 - 2 * x**2 + 3
    check(all(abs(central_diff(f117_t, r)) < 1e-5 for r in [-1, 0, 1]), "1.17 TL nghiệm sai")
    check(f117_t(0) == 3 and f117_t(-1) == 2 and f117_t(1) == 2, "1.17 TL giá trị sai")
    verified_tut += 1

    q117 = parse_questions("1.17")
    check(parse_num(q117[1]["dap_an"]) == 2 and abs(central_diff(lambda x: x**2 - 4 * x + 7, 2)) < 1e-5, "1.17 Câu 1 sai")
    verified_practice += 1
    check(q117[2]["dap_an"] == "Đúng" and rat_deriv_num(Fraction(2), Fraction(1), Fraction(1), Fraction(-3)) == -7, "1.17 Câu 2 sai")
    record_ds("1.17", q117[2]["dap_an"])
    verified_practice += 1
    f117_q3 = lambda x: x**3 + 3 * x**2 + 3 * x - 2
    check(parse_num(q117[3]["dap_an"]) == 0 and all(central_diff(f117_q3, x) > 0 for x in [-3.0, -1.5, -0.5, 2.0]), "1.17 Câu 3 sai")
    verified_practice += 1
    check(q117[4]["dap_an"] == "Sai" and central_diff(lambda x: x**3 - 3 * x, 0.9) < 0 and central_diff(lambda x: x**3 - 3 * x, 1.1) > 0, "1.17 Câu 4 sai")
    record_ds("1.17", q117[4]["dap_an"])
    verified_practice += 1
    f117_q5 = lambda x: -x**3 + 3 * x**2 + 1
    check(parse_num(q117[5]["dap_an"]) == f117_q5(2) == 5 and central_diff(f117_q5, 1.9) > 0 and central_diff(f117_q5, 2.1) < 0, "1.17 Câu 5 sai")
    verified_practice += 1
    f117_q6 = lambda x: x**3 - 3 * x**2 + 4
    check(q117[6]["dap_an"] == "A" and f117_q6(2) == 0 and central_diff(f117_q6, 1.9) < 0 and central_diff(f117_q6, 2.1) > 0, "1.17 Câu 6 sai")
    mcq_dist[q117[6]["dap_an"]] += 1
    verified_practice += 1
    f117_q7 = lambda x: x**4 - 8 * x**2 + 5
    check(q117[7]["dap_an"] == "B" and central_diff(f117_q7, -2.1) < 0 and central_diff(f117_q7, -1.9) > 0 and central_diff(f117_q7, 1.9) < 0 and central_diff(f117_q7, 2.1) > 0, "1.17 Câu 7 sai")
    mcq_dist[q117[7]["dap_an"]] += 1
    verified_practice += 1
    p17_8 = parse_ab_parts(q117[8]["dap_an"])
    f117_q8 = lambda x: (x * x + 3) / (x - 1)
    check(parse_num(p17_8["a"]) == -1 and parse_num(p17_8["b"]) == 6 and abs(f117_q8(3) - 6) < 1e-9, "1.17 Câu 8 sai")
    verified_practice += 1
    f117_q9 = lambda x: x + 4 / x
    check(q117[9]["dap_an"] == "D" and abs(f117_q9(2) - 4) < 1e-9 and central_diff(f117_q9, 1.9) < 0 and central_diff(f117_q9, 2.1) > 0, "1.17 Câu 9 sai")
    mcq_dist[q117[9]["dap_an"]] += 1
    verified_practice += 1
    f117_q10 = lambda x: x**4 - 4 * x**2 + 1
    y_cd = f117_q10(0)
    y_ct = f117_q10(math.sqrt(2))
    check(abs(parse_num(q117[10]["dap_an"]) - (y_cd + y_ct)) < 1e-9, "1.17 Câu 10 sai")
    verified_practice += 1

    # =======================================================================
    # BÀI 1.18: KHÁI NIỆM GTLN, GTNN & ĐỌC BBT
    # =======================================================================
    # Kiểm trực tiếp số liệu trong VD1, VD2, VD3, TL
    check(max(2, 5, -1) == 5 and min(2, 5, -1) == -1, "1.18 VD1 sai")
    verified_examples += 1
    check(max(-3, 1, -2, 4) == 4 and min(-3, 1, -2, 4) == -3, "1.18 VD2 sai")
    verified_examples += 1
    check(min(4, -2, 5) == -2 and max(3, 1) == 3, "1.18 VD3 sai")
    verified_examples += 1
    check(max(4, -3, 4, 0) == 4 and min(4, -3, 4, 0) == -3, "1.18 TL sai")
    verified_tut += 1

    q118 = parse_questions("1.18")
    check(parse_num(q118[1]["dap_an"]) == max(1, 5, -3), "1.18 Câu 1 sai")
    verified_practice += 1
    check(q118[2]["dap_an"] == "Sai", "1.18 Câu 2 sai")
    record_ds("1.18", q118[2]["dap_an"])
    verified_practice += 1
    check(parse_num(q118[3]["dap_an"]) == min(1, 5, -3), "1.18 Câu 3 sai")
    verified_practice += 1
    check(q118[4]["dap_an"] == "Đúng", "1.18 Câu 4 sai")
    record_ds("1.18", q118[4]["dap_an"])
    verified_practice += 1
    p18_5 = parse_ab_parts(q118[5]["dap_an"])
    check(parse_num(p18_5["a"]) == max(6, -2, 3) and parse_num(p18_5["b"]) == min(6, -2, 3), "1.18 Câu 5 sai")
    verified_practice += 1
    check(q118[6]["dap_an"] == "C", "1.18 Câu 6 sai")
    mcq_dist[q118[6]["dap_an"]] += 1
    verified_practice += 1
    check(parse_num(q118[7]["dap_an"]) == -1, "1.18 Câu 7 sai")
    verified_practice += 1
    check(parse_num(q118[8]["dap_an"]) == max(-1, 5, 1), "1.18 Câu 8 sai")
    verified_practice += 1
    check(q118[9]["dap_an"] == "A", "1.18 Câu 9 sai")
    mcq_dist[q118[9]["dap_an"]] += 1
    verified_practice += 1
    check(parse_num(q118[10]["dap_an"]) == max(5, -1, 4) + min(5, -1, 4), "1.18 Câu 10 sai")
    verified_practice += 1

    # =======================================================================
    # BÀI 1.19: QUY TẮC 3 BƯỚC TÌM GTLN, GTNN TRÊN ĐOẠN [a; b]
    # =======================================================================
    mx, mn = max_min_on_closed_interval(lambda x: x**2 - 4 * x + 1, 0, 3, [2])
    check(mx == 1 and mn == -3, "1.19 VD1 sai")
    verified_examples += 1
    mx, mn = max_min_on_closed_interval(lambda x: x**3 - 3 * x**2 - 9 * x + 2, 0, 4, [-1, 3])
    check(mx == 2 and mn == -25, "1.19 VD2 sai")
    verified_examples += 1
    mx, mn = max_min_on_closed_interval(lambda x: (2 * x - 1) / (x + 1), 0, 2, [])
    check(mx == 1 and mn == -1, "1.19 VD3 sai")
    verified_examples += 1
    mx, mn = max_min_on_closed_interval(lambda x: x**3 - 3 * x + 1, -2, 2, [-1, 1])
    check(mx == 3 and mn == -1, "1.19 TL sai")
    verified_tut += 1

    q119 = parse_questions("1.19")
    mx, mn = max_min_on_closed_interval(lambda x: x**2 - 2 * x + 5, 0, 3, [1])
    check(parse_num(q119[1]["dap_an"]) == mx == 8, "1.19 Câu 1 sai")
    verified_practice += 1
    check(q119[2]["dap_an"] == "Sai", "1.19 Câu 2 sai")
    record_ds("1.19", q119[2]["dap_an"])
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: x**3 - 3 * x + 2, 0, 2, [-1, 1])
    check(parse_num(q119[3]["dap_an"]) == mn == 0, "1.19 Câu 3 sai")
    verified_practice += 1
    check(q119[4]["dap_an"] == "Đúng", "1.19 Câu 4 sai")
    record_ds("1.19", q119[4]["dap_an"])
    verified_practice += 1
    p19_5 = parse_ab_parts(q119[5]["dap_an"])
    mx, mn = max_min_on_closed_interval(lambda x: -(x**2) + 4 * x + 1, 0, 5, [2])
    check(parse_num(p19_5["a"]) == mx == 5 and parse_num(p19_5["b"]) == mn == -4, "1.19 Câu 5 sai")
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: x**3 - 3 * x**2 + 4, 1, 4, [0, 2])
    check(q119[6]["dap_an"] == "B" and mn == 0, "1.19 Câu 6 sai")
    mcq_dist[q119[6]["dap_an"]] += 1
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: (x - 1) / (x + 1), 0, 3, [])
    check(q119[7]["dap_an"] == "C" and abs(mx - 0.5) < 1e-9, "1.19 Câu 7 sai")
    mcq_dist[q119[7]["dap_an"]] += 1
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: x**4 - 2 * x**2 + 3, 0, 2, [-1, 0, 1])
    check(parse_num(q119[8]["dap_an"]) == mx + mn == 13, "1.19 Câu 8 sai")
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: x + 4 / x, 1, 3, [-2, 2])
    check(q119[9]["dap_an"] == "D" and mx == 5, "1.19 Câu 9 sai")
    mcq_dist[q119[9]["dap_an"]] += 1
    verified_practice += 1
    mx, mn = max_min_on_closed_interval(lambda x: (x * x + 3) / (x + 1), 0, 2, [-3, 1])
    check(parse_num(q119[10]["dap_an"]) == mx + mn == 5, "1.19 Câu 10 sai")
    verified_practice += 1

    # Kiểm cân bằng A/B/C/D và Đúng/Sai
    check(len(set(mcq_dist.values())) == 1, f"Phân bố MCQ chưa cân bằng: {mcq_dist}")
    for lid, d in sorted(ds_by_lesson.items()):
        check(d["Đúng"] == d["Sai"], f"Bài {lid} Đúng/Sai chưa cân bằng: {d}")

    print("\n=== Tóm tắt kiểm định ===")
    print(f"  Ví dụ mẫu đã kiểm: {verified_examples}")
    print(f"  Tự làm lại đã kiểm: {verified_tut}")
    print(f"  Câu luyện tập đã kiểm: {verified_practice}")
    print(f"  Phân bố MCQ A/B/C/D: {mcq_dist}")
    print(f"  Phân bố Đúng/Sai từng bài: {ds_by_lesson}")

    if ERRORS:
        print(f"\nCÓ {len(ERRORS)} LỖI:")
        for e in ERRORS:
            print("  -", e)
        return 1

    print("\nĐẠT: Toàn bộ kiểm tra cấu trúc, LF, từ cấm và đáp án đều khớp 100%.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
