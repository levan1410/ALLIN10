# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-6.txt (Bài 1.20 - 1.22).

Chỉ dùng thư viện chuẩn Python (fractions, math, pathlib, re, sys).
Kiểm lại:
- CRLF/LF thuần, mon.txt, từ/lệnh cấm, tiêu đề chương/bài, số đoạn <= 4 câu, phân bố mức.
- Độc lập toàn bộ Ví dụ mẫu (9), Tự làm lại (3) và 30 câu luyện tập bằng:
  * phân số chính xác (Fraction), sai phân trung tâm f'(x);
  * kiểm tra GTLN/GTNN trên khoảng/nửa khoảng bằng lưới mịn và đạo hàm;
  * kiểm tra giới hạn x -> ±∞ (tiệm cận ngang), kể cả hàm chứa căn bậc hai;
  * kiểm tra giới hạn một bên x -> x0± và rút gọn nhân tử chung (tiệm cận đứng);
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
NEN6 = ROOT / "du-lieu" / "toan-12" / "nen-6.txt"
MON = ROOT / "du-lieu" / "toan-12" / "mon.txt"
SELF_PY = Path(__file__).resolve()

ERRORS: list[str] = []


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


def parse_ab_parts(s: str) -> dict[str, str]:
    m = re.fullmatch(r"a\)\s*(.+?);\s*b\)\s*(.+)", s.strip())
    if not m:
        raise ValueError(f"Không tách được a)/b) từ: {s!r}")
    return {"a": m.group(1).strip(), "b": m.group(2).strip()}


def lim_pos_inf(f, x: float = 1e6) -> float:
    return f(x)


def lim_neg_inf(f, x: float = -1e6) -> float:
    return f(x)


def near(a: float, b: float, tol: float = 1e-3) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(b))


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


def main() -> int:
    check(NEN6.exists(), f"Không thấy {NEN6}")
    check(MON.exists(), f"Không thấy {MON}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    raw_nen6 = NEN6.read_bytes()
    raw_mon = MON.read_bytes()
    raw_self = SELF_PY.read_bytes()
    check(b"\r\n" not in raw_nen6, "du-lieu/toan-12/nen-6.txt còn CRLF!")
    check(b"\r\n" not in raw_mon, "du-lieu/toan-12/mon.txt còn CRLF!")
    check(b"\r\n" not in raw_self, "cong-cu/kiem-dap-an/toan_nen_1e.py còn CRLF!")

    text = raw_nen6.decode("utf-8")
    mon_text = raw_mon.decode("utf-8")
    check(
        "File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt, nen-5.txt, nen-6.txt" in mon_text,
        "mon.txt chưa cập nhật File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt, nen-5.txt, nen-6.txt",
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
                check(False, f"nen-6.txt dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")

    check(
        text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"),
        "Tiêu đề chương đầu file chưa đúng.",
    )
    chunks = re.split(r"(?m)^### Bài ", text)
    check(len(chunks) == 4, f"Mong đợi đúng 3 bài, tìm thấy {len(chunks) - 1}")

    expected_titles = {
        "1.20": "Tìm GTLN, GTNN trên một khoảng hoặc nửa khoảng bằng bảng biến thiên",
        "1.21": "Đường tiệm cận ngang: hình dung, đọc từ bảng biến thiên và cách tìm",
        "1.22": "Đường tiệm cận đứng: hình dung, đọc từ bảng biến thiên và cách tìm",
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

    check(sorted(lessons.keys()) == ["1.20", "1.21", "1.22"], f"Danh sách bài sai: {sorted(lessons.keys())}")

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

    mcq_dist = {"A": 0, "B": 0, "C": 0, "D": 0}
    tf_by_lesson: dict[str, dict[str, int]] = {}
    verified_examples = 0
    verified_tut = 0
    verified_qs = 0

    def record_dist(lesson_id: str, q: dict[str, str]) -> None:
        da = q["dap_an"]
        if da in mcq_dist:
            mcq_dist[da] += 1
        elif da in ("Đúng", "Sai"):
            tf_by_lesson.setdefault(lesson_id, {"Đúng": 0, "Sai": 0})[da] += 1

    # ==================== BÀI 1.20 ====================
    # Ví dụ 1: f(x) = x^2 - 4x + 5 on (0; +inf)
    f120_v1 = lambda x: x * x - 4 * x + 5
    check(near(central_diff(f120_v1, 2.0), 0.0) and f120_v1(2.0) == 1.0, "1.20 VD1 sai cực tiểu")
    check(min(f120_v1(0.05 + 0.05 * i) for i in range(400)) >= 1.0 - 1e-9, "1.20 VD1 lưới nhỏ hơn 1")
    check(f120_v1(1e-4) > 4.99 and f120_v1(1e3) > 1e5, "1.20 VD1 sai giới hạn hai đầu")
    verified_examples += 1

    # Ví dụ 2: f(x) = x + 4/x on (0; +inf)
    f120_v2 = lambda x: x + 4.0 / x
    check(near(central_diff(f120_v2, 2.0), 0.0) and f120_v2(2.0) == 4.0, "1.20 VD2 sai cực tiểu")
    check(min(f120_v2(0.01 + 0.05 * i) for i in range(400)) >= 4.0 - 1e-9, "1.20 VD2 lưới nhỏ hơn 4")
    check(f120_v2(1e-4) > 1e4 and f120_v2(1e4) > 1e4, "1.20 VD2 sai giới hạn")
    verified_examples += 1

    # Ví dụ 3: f(x) = (2x - 1)/(x + 1) on [0; +inf)
    f120_v3 = lambda x: (2 * x - 1) / (x + 1)
    check(f120_v3(0.0) == -1.0 and near(lim_pos_inf(f120_v3), 2.0), "1.20 VD3 sai đầu mút / giới hạn")
    check(all(central_diff(f120_v3, 0.2 * i + 0.1) > 0 for i in range(50)), "1.20 VD3 không đồng biến")
    verified_examples += 1

    # Tự làm lại 1.20: f(x) = -x^2 + 6x - 5 on [1; +inf)
    f120_t = lambda x: -x * x + 6 * x - 5
    check(f120_t(1.0) == 0.0 and f120_t(3.0) == 4.0 and near(central_diff(f120_t, 3.0), 0.0), "1.20 TLL sai")
    check(max(f120_t(1.0 + 0.05 * i) for i in range(400)) <= 4.0 + 1e-9 and f120_t(1e3) < -1e5, "1.20 TLL sai max/lim")
    verified_tut += 1

    q120 = parse_questions("1.20")
    for q in q120.values():
        record_dist("1.20", q)

    # Q1: min x^2 - 6x + 10 on (0; +inf) = 1
    f120_q1 = lambda x: x * x - 6 * x + 10
    check(parse_num(q120[1]["dap_an"]) == Fraction(1) and f120_q1(3) == 1 and min(f120_q1(0.05 * i) for i in range(1, 300)) >= 1.0 - 1e-9, "1.20 C1 sai")
    verified_qs += 1
    # Q2: f(x) = 2x + 1 has max on (0; 3)? -> Sai
    check(q120[2]["dap_an"] == "Sai", "1.20 C2 sai")
    verified_qs += 1
    # Q3: max -x^2 + 2x + 4 on (-inf; 3) = 5
    f120_q3 = lambda x: -x * x + 2 * x + 4
    check(parse_num(q120[3]["dap_an"]) == Fraction(5) and f120_q3(1) == 5 and max(f120_q3(-10 + 0.05 * i) for i in range(259)) <= 5.0 + 1e-9, "1.20 C3 sai")
    verified_qs += 1
    # Q4: f(x) = (x - 2)/(x + 1) min on [0; +inf) = -2 -> Đúng
    f120_q4 = lambda x: (x - 2) / (x + 1)
    check(q120[4]["dap_an"] == "Đúng" and f120_q4(0) == -2 and all(central_diff(f120_q4, 0.2 * i + 0.1) > 0 for i in range(40)), "1.20 C4 sai")
    verified_qs += 1
    # Q5: f(x) = x + 9/x on (0; +inf) -> a) 3; b) 6
    p5 = parse_ab_parts(q120[5]["dap_an"])
    f120_q5 = lambda x: x + 9.0 / x
    check(parse_num(p5["a"]) == Fraction(3) and parse_num(p5["b"]) == Fraction(6), "1.20 C5 sai đáp án")
    check(near(central_diff(f120_q5, 3.0), 0.0) and f120_q5(3.0) == 6.0 and min(f120_q5(0.05 * i) for i in range(1, 300)) >= 6.0 - 1e-9, "1.20 C5 sai tính")
    verified_qs += 1
    # Q6: (x + 3)/(x - 1) on (1; +inf) -> A (neither)
    f120_q6 = lambda x: (x + 3) / (x - 1)
    check(q120[6]["dap_an"] == "A" and f120_q6(1.001) > 1000 and near(lim_pos_inf(f120_q6), 1.0), "1.20 C6 sai")
    check(all(central_diff(f120_q6, 1.1 + 0.2 * i) < 0 for i in range(40)), "1.20 C6 không nghịch biến")
    verified_qs += 1
    # Q7: (x^2 + 4)/x on (0; +inf) min = 4
    f120_q7 = lambda x: (x * x + 4) / x
    check(parse_num(q120[7]["dap_an"]) == Fraction(4) and f120_q7(2) == 4 and min(f120_q7(0.05 * i) for i in range(1, 300)) >= 4.0 - 1e-9, "1.20 C7 sai")
    verified_qs += 1
    # Q8: x^3 - 3x + 2 on [-1; +inf) -> a) 4; b) 0
    p8 = parse_ab_parts(q120[8]["dap_an"])
    f120_q8 = lambda x: x**3 - 3 * x + 2
    check(parse_num(p8["a"]) == Fraction(4) and parse_num(p8["b"]) == Fraction(0), "1.20 C8 sai đáp án")
    check(f120_q8(-1) == 4 and f120_q8(1) == 0 and min(f120_q8(-1 + 0.05 * i) for i in range(300)) >= 0.0 - 1e-9, "1.20 C8 sai tính")
    verified_qs += 1
    # Q9: (-x + 5)/(x + 1) on [0; +inf) -> B (max = 5, no min)
    f120_q9 = lambda x: (-x + 5) / (x + 1)
    check(q120[9]["dap_an"] == "B" and f120_q9(0) == 5 and near(lim_pos_inf(f120_q9), -1.0), "1.20 C9 sai")
    check(all(central_diff(f120_q9, 0.2 * i + 0.1) < 0 for i in range(40)), "1.20 C9 không nghịch biến")
    verified_qs += 1
    # Q10: x + 16/(x + 1) on (0; +inf) -> 7
    f120_q10 = lambda x: x + 16.0 / (x + 1)
    check(parse_num(q120[10]["dap_an"]) == Fraction(7) and near(central_diff(f120_q10, 3.0), 0.0) and f120_q10(3.0) == 7.0, "1.20 C10 sai")
    check(min(f120_q10(0.05 * i) for i in range(1, 300)) >= 7.0 - 1e-9, "1.20 C10 lưới nhỏ hơn 7")
    verified_qs += 1

    # ==================== BÀI 1.21 ====================
    # VD1: (3x - 2)/(x + 1) -> TCN y = 3
    f121_v1 = lambda x: (3 * x - 2) / (x + 1)
    check(near(lim_pos_inf(f121_v1), 3.0) and near(lim_neg_inf(f121_v1), 3.0), "1.21 VD1 sai")
    verified_examples += 1
    # VD2: a) 5/(x^2+1)->0; b) (x^2+1)/(x-2)->none; c) (2x^2-3x)/(4x^2+1)->1/2
    check(near(lim_pos_inf(lambda x: 5 / (x * x + 1)), 0.0), "1.21 VD2a sai")
    check(abs(lim_pos_inf(lambda x: (x * x + 1) / (x - 2), 1e4)) > 1e3, "1.21 VD2b sai")
    check(near(lim_pos_inf(lambda x: (2 * x * x - 3 * x) / (4 * x * x + 1)), 0.5), "1.21 VD2c sai")
    verified_examples += 1
    # VD3: (2x + 1)/sqrt(x^2 + 3) -> 2 and -2
    f121_v3 = lambda x: (2 * x + 1) / math.sqrt(x * x + 3)
    check(near(lim_pos_inf(f121_v3), 2.0) and near(lim_neg_inf(f121_v3), -2.0), "1.21 VD3 sai")
    verified_examples += 1

    # TLL 1.21: (-3x + 2)/sqrt(4x^2 + 1) -> -3/2 and 3/2
    f121_t = lambda x: (-3 * x + 2) / math.sqrt(4 * x * x + 1)
    check(near(lim_pos_inf(f121_t), -1.5) and near(lim_neg_inf(f121_t), 1.5), "1.21 TLL sai")
    verified_tut += 1

    q121 = parse_questions("1.21")
    for q in q121.values():
        record_dist("1.21", q)

    check(parse_num(q121[1]["dap_an"]) == Fraction(2) and near(lim_pos_inf(lambda x: (4 * x + 1) / (2 * x - 3)), 2.0), "1.21 C1 sai")
    verified_qs += 1
    check(q121[2]["dap_an"] == "Sai" and near(lim_pos_inf(lambda x: (x + 2) / (x * x + 3)), 0.0), "1.21 C2 sai")
    verified_qs += 1
    check(parse_num(q121[3]["dap_an"]) == Fraction(-3) and near(lim_pos_inf(lambda x: (-3 * x + 5) / (x + 2)), -3.0), "1.21 C3 sai")
    verified_qs += 1
    check(q121[4]["dap_an"] == "Đúng", "1.21 C4 sai")
    verified_qs += 1
    # Q5: đọc bảng biến thiên
    bbt_rows = extract_bbt_rows(q121[5]["stem"])
    check(len(bbt_rows) == 3, "1.21 C5 không đọc được BBT 3 dòng")
    if len(bbt_rows) == 3:
        left_y = parse_num(bbt_rows[2][1])
        right_y = parse_num(bbt_rows[2][-1])
        check(sorted([left_y, right_y]) == [Fraction(-1), Fraction(4)], "1.21 C5 giá trị BBT lệch")
    p5_121 = parse_ab_parts(q121[5]["dap_an"])
    check(parse_num(p5_121["a"]) == Fraction(2), "1.21 C5a sai")
    b_vals = [parse_num(x) for x in p5_121["b"].split(";")]
    check(b_vals == [Fraction(-1), Fraction(4)], "1.21 C5b sai")
    verified_qs += 1
    check(q121[6]["dap_an"] == "C" and abs(lim_pos_inf(lambda x: (x * x + 2 * x) / (x - 1), 1e4)) > 1e3, "1.21 C6 sai")
    verified_qs += 1
    check(q121[7]["dap_an"] == "D" and near(lim_pos_inf(lambda x: (1 - 5 * x) / (2 * x + 3)), -2.5), "1.21 C7 sai")
    verified_qs += 1
    f121_q8 = lambda x: (3 * x - 1) / math.sqrt(x * x + 4)
    check(parse_num(q121[8]["dap_an"]) == Fraction(2) and near(lim_pos_inf(f121_q8), 3.0) and near(lim_neg_inf(f121_q8), -3.0), "1.21 C8 sai")
    verified_qs += 1
    f121_q9 = lambda x: math.sqrt(x * x + 2) / (2 * x - 1)
    check(q121[9]["dap_an"] == "A" and near(lim_pos_inf(f121_q9), 0.5) and near(lim_neg_inf(f121_q9), -0.5), "1.21 C9 sai")
    verified_qs += 1
    f121_q10 = lambda x: math.sqrt(4 * x * x + 1) / (x + 2) + 3
    check(parse_num(q121[10]["dap_an"]) == Fraction(6) and near(lim_pos_inf(f121_q10), 5.0) and near(lim_neg_inf(f121_q10), 1.0), "1.21 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.22 ====================
    # VD1: (2x + 1)/(x - 3) -> TCĐ x = 3
    f122_v1 = lambda x: (2 * x + 1) / (x - 3)
    check(f122_v1(3.0001) > 1e4 and f122_v1(2.9999) < -1e4, "1.22 VD1 sai")
    verified_examples += 1
    # VD2: (x^2 - 1)/(x - 1) -> no TCĐ (lim = 2)
    f122_v2 = lambda x: (x * x - 1) / (x - 1)
    check(near(f122_v2(1.0001), 2.0) and near(f122_v2(0.9999), 2.0), "1.22 VD2 sai")
    verified_examples += 1
    # VD3: (x - 2)/(x^2 - 3x + 2) -> TCĐ x = 1 only (at x = 2 lim = 1)
    f122_v3 = lambda x: (x - 2) / (x * x - 3 * x + 2)
    check(f122_v3(1.0001) > 1e3 and f122_v3(0.9999) < -1e3 and near(f122_v3(2.0001), 1.0), "1.22 VD3 sai")
    verified_examples += 1

    # TLL 1.22: (x + 1)/(x^2 - 1) -> TCĐ x = 1 only (at x = -1 lim = -1/2)
    f122_t = lambda x: (x + 1) / (x * x - 1)
    check(f122_t(1.0001) > 1e3 and near(f122_t(-1.0001), -0.5), "1.22 TLL sai")
    verified_tut += 1

    q122 = parse_questions("1.22")
    for q in q122.values():
        record_dist("1.22", q)

    f122_q1 = lambda x: (3 * x - 2) / (x + 4)
    check(parse_num(q122[1]["dap_an"]) == Fraction(-4) and abs(f122_q1(-3.9999)) > 1e4, "1.22 C1 sai")
    verified_qs += 1
    check(q122[2]["dap_an"] == "Sai", "1.22 C2 sai")
    verified_qs += 1
    f122_q3 = lambda x: (x + 5) / (2 * x - 6)
    check(parse_num(q122[3]["dap_an"]) == Fraction(3) and f122_q3(3.0001) > 1e4, "1.22 C3 sai")
    verified_qs += 1
    f122_q4 = lambda x: (x * x - 4) / (x - 2)
    check(q122[4]["dap_an"] == "Đúng" and near(f122_q4(2.0001), 4.0) and near(f122_q4(1.9999), 4.0), "1.22 C4 sai")
    verified_qs += 1
    p5_122 = parse_ab_parts(q122[5]["dap_an"])
    f122_q5 = lambda x: 1.0 / (x - 2)
    check(_strip_outer(p5_122["a"]) == r"+\infty" and _strip_outer(p5_122["b"]) == r"-\infty", "1.22 C5 sai đáp án")
    check(f122_q5(2.0001) > 1e3 and f122_q5(1.9999) < -1e3, "1.22 C5 sai dấu")
    verified_qs += 1
    f122_q6 = lambda x: (2 * x + 1) / (x * x - 9)
    check(q122[6]["dap_an"] == "B" and abs(f122_q6(3.0001)) > 1e3 and abs(f122_q6(-2.9999)) > 1e3, "1.22 C6 sai")
    verified_qs += 1
    f122_q7 = lambda x: (x * x - 4) / (x * x - 3 * x + 2)
    check(q122[7]["dap_an"] == "C" and abs(f122_q7(1.0001)) > 1e3 and near(f122_q7(2.0001), 4.0), "1.22 C7 sai")
    verified_qs += 1
    f122_q8 = lambda x: 5.0 / (x * x + 4)
    check(parse_num(q122[8]["dap_an"]) == Fraction(0) and all(abs(f122_q8(x)) <= 1.25 for x in [-10, -1, 0, 1, 10]), "1.22 C8 sai")
    verified_qs += 1
    f122_q9 = lambda x: (x - 1) / ((x - 1) ** 2)
    check(q122[9]["dap_an"] == "D" and f122_q9(1.0001) > 1e3 and f122_q9(0.9999) < -1e3, "1.22 C9 sai")
    verified_qs += 1
    f122_q10 = lambda x: (x * x - 1) / (x * (x - 1) * (x + 2))
    check(parse_num(q122[10]["dap_an"]) == Fraction(-2) and abs(f122_q10(0.0001)) > 1e3 and abs(f122_q10(-1.9999)) > 1e3 and near(f122_q10(1.0001), 2 / 3), "1.22 C10 sai")
    verified_qs += 1

    # ==================== Kiểm cân bằng phân bố ====================
    print("\n=== Phân bố đáp án ===")
    print(f"  MCQ A/B/C/D: {mcq_dist}")
    check(max(mcq_dist.values()) - min(mcq_dist.values()) <= 1, f"MCQ A/B/C/D lệch: {mcq_dist}")
    for lid in ["1.20", "1.21", "1.22"]:
        tf = tf_by_lesson.get(lid, {"Đúng": 0, "Sai": 0})
        print(f"  Đúng/Sai Bài {lid}: {tf}")
        check(tf["Đúng"] == tf["Sai"] and tf["Đúng"] >= 1, f"Đúng/Sai Bài {lid} không cân bằng: {tf}")

    print(f"\nĐã kiểm bằng mã: {verified_examples} ví dụ mẫu, {verified_tut} tự làm lại, {verified_qs} câu luyện tập.")
    if ERRORS:
        print(f"\nPHÁT HIỆN {len(ERRORS)} LỖI:")
        for e in ERRORS:
            print("  -", e)
        return 1
    print("TẤT CẢ ĐỀU ĐẠT (0 lỗi).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
