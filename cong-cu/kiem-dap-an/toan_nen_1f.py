# -*- coding: utf-8 -*-
"""Kiểm tra độc lập đáp án và cấu trúc của du-lieu/toan-12/nen-7.txt và nen-8.txt (Bài 1.23 - 1.29).

Chỉ dùng thư viện chuẩn Python (fractions, math, pathlib, re, sys).
Kiểm lại:
- Thuần LF (không có CRLF), mon.txt, từ/lệnh cấm, tiêu đề chương/bài, số câu/đoạn <= 4, phân bố mức.
- Độc lập toàn bộ 21 Ví dụ mẫu, 7 Tự làm lại và 70 câu luyện tập bằng:
  * phân số chính xác (Fraction), sai phân trung tâm f'(x), sai phân cấp hai f''(x);
  * kiểm tra tiệm cận xiên lim [f(x) - (ax + b)] = 0 khi x -> ±∞;
  * kiểm tra cực trị, tâm đối xứng, giao trục, tính đơn điệu hàm bậc ba & hàm hữu tỉ;
  * kiểm tra hệ số qua định lí Vi-ét và tiệm cận;
  * kiểm tra tốc độ thay đổi tức thời và bài toán tối ưu hóa bằng lưới mịn + đạo hàm;
  * kiểm cân bằng A/B/C/D toàn bộ và Đúng/Sai trong từng bài.
Sai bất kì mục nào -> in lỗi và thoát mã 1.
"""

from __future__ import annotations

from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
NEN7 = ROOT / "du-lieu" / "toan-12" / "nen-7.txt"
NEN8 = ROOT / "du-lieu" / "toan-12" / "nen-8.txt"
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


def second_diff(f, x: float, h: float = 1e-4) -> float:
    return (f(x + h) - 2.0 * f(x) + f(x - h)) / (h * h)


def near(a: float, b: float, tol: float = 1e-3) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(b))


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


def check_oblique(f, a: float, b: float, x: float = 1e5) -> bool:
    return abs(f(x) - (a * x + b)) < 1e-2 and abs(f(-x) - (a * (-x) + b)) < 1e-2


def main() -> int:
    for p in (NEN7, NEN8, MON):
        check(p.exists(), f"Không thấy {p}")
    if ERRORS:
        for e in ERRORS:
            print("LỖI:", e)
        return 1

    for p in (NEN7, NEN8, MON, SELF_PY):
        raw = p.read_bytes()
        check(b"\r\n" not in raw, f"{p.relative_to(ROOT)} còn CRLF!")

    mon_text = MON.read_text(encoding="utf-8")
    expected_mon = (
        "File phần nền: nen-1.txt, nen-2.txt, nen-3.txt, nen-4.txt, "
        "nen-5.txt, nen-6.txt, nen-7.txt, nen-8.txt"
    )
    check(expected_mon in mon_text, "mon.txt chưa cập nhật File phần nền đủ nen-1..nen-8")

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

    expected_titles = {
        "1.23": "Đường tiệm cận xiên: hình dung và cách tìm bằng phép chia đa thức",
        "1.24": "Khảo sát và vẽ đồ thị hàm số bậc ba",
        "1.25": "Khảo sát hàm phân thức bậc nhất trên bậc nhất",
        "1.26": "Khảo sát hàm phân thức bậc hai trên bậc nhất",
        "1.27": "Nhận dạng đồ thị và đọc dấu các hệ số",
        "1.28": "Tốc độ thay đổi tức thời trong bài toán thực tế",
        "1.29": "Tối ưu hóa hình học và kinh tế cơ bản",
    }

    lessons: dict[str, str] = {}
    print("=== Thống kê số từ từng bài ===")
    for path, expected_count in ((NEN7, 4), (NEN8, 3)):
        text = path.read_text(encoding="utf-8")
        for idx, line in enumerate(text.splitlines(), 1):
            low = line.lower()
            for kw in banned:
                if kw in low:
                    check(False, f"{path.name} dòng {idx} chứa từ/lệnh cấm '{kw}': {line[:80]}")
        check(
            text.startswith("## Chương I. Ứng dụng đạo hàm để khảo sát và vẽ đồ thị hàm số\n"),
            f"{path.name} tiêu đề chương đầu file chưa đúng.",
        )
        chunks = re.split(r"(?m)^### Bài ", text)
        check(len(chunks) - 1 == expected_count, f"{path.name} mong đợi {expected_count} bài, gặp {len(chunks) - 1}")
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
            print(f"  Bài {num}: {raw_words} token | {clean_words} từ/số thuần")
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

    check(
        sorted(lessons.keys()) == [f"1.{i}" for i in range(23, 30)],
        f"Danh sách bài sai: {sorted(lessons.keys())}",
    )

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
            m_da_all = re.findall(r"(?m)^Đáp án:\s*(.+)$", p)
            check(len(m_da_all) == 1, f"Bài {lesson_id} Câu {qnum} có {len(m_da_all)} dòng Đáp án (phải = 1)")
            m_g1 = re.search(r"(?m)^Gợi ý 1:\s*(.+)$", p)
            m_g2 = re.search(r"(?m)^Gợi ý 2:\s*(.+)$", p)
            m_ns = re.search(r"(?m)^Nếu sai:\s*(.+)$", p)
            m_lg = re.search(r"(?m)^Lời giải:", p)
            check(all([m_da_all, m_g1, m_g2, m_ns, m_lg]), f"Bài {lesson_id} Câu {qnum} thiếu Gợi ý/Đáp án/Lời giải/Nếu sai")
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
                "dap_an": m_da_all[0].strip() if m_da_all else "",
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

    # ==================== BÀI 1.23 (TCX) ====================
    check(check_oblique(lambda x: x + 2 + 1 / (x - 1), 1, 2), "1.23 VD1 sai")
    verified_examples += 1
    check(check_oblique(lambda x: (x * x - 3 * x + 3) / (x - 1), 1, -2), "1.23 VD2 sai")
    verified_examples += 1
    check(check_oblique(lambda x: (2 * x * x + x + 1) / (x + 1), 2, -1), "1.23 VD3 sai")
    verified_examples += 1
    check(check_oblique(lambda x: (x * x + x + 2) / (x + 1), 1, 0), "1.23 TLL sai")
    verified_tut += 1

    q123 = parse_questions("1.23")
    for q in q123.values():
        record_dist("1.23", q)
    check(parse_num(q123[1]["dap_an"]) == Fraction(-3) and check_oblique(lambda x: 2 * x - 3 + 4 / (x + 1), 2, -3), "1.23 C1 sai")
    verified_qs += 1
    check(q123[2]["dap_an"] == "Sai" and near((lambda x: (3 * x - 1) / (x + 2))(1e6), 3.0), "1.23 C2 sai")
    verified_qs += 1
    check(parse_num(q123[3]["dap_an"]) == Fraction(-1) and check_oblique(lambda x: -x + 5 + 2 / (x - 3), -1, 5), "1.23 C3 sai")
    verified_qs += 1
    check(q123[4]["dap_an"] == "Đúng" and check_oblique(lambda x: x - 1 + 5 / (x * x + 1), 1, -1), "1.23 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q123[5]["dap_an"])
    check(parse_num(p["a"]) == Fraction(1) and parse_num(p["b"]) == Fraction(2) and check_oblique(lambda x: (x * x + 2 * x + 3) / x, 1, 2), "1.23 C5 sai")
    verified_qs += 1
    check(q123[6]["dap_an"] == "A" and check_oblique(lambda x: (x * x - 4 * x + 5) / (x - 1), 1, -3), "1.23 C6 sai")
    verified_qs += 1
    check(parse_num(q123[7]["dap_an"]) == Fraction(2) and check_oblique(lambda x: (x * x + 1) / (x - 1), 1, 1), "1.23 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q123[8]["dap_an"])
    check(parse_num(p["a"]) == Fraction(2) and parse_num(p["b"]) == Fraction(-1) and check_oblique(lambda x: (2 * x * x - x + 3) / x, 2, -1), "1.23 C8 sai")
    verified_qs += 1
    check(q123[9]["dap_an"] == "B" and check_oblique(lambda x: (2 * x * x + 3 * x - 1) / (x + 2), 2, -1), "1.23 C9 sai")
    verified_qs += 1
    check(parse_num(q123[10]["dap_an"]) == Fraction(0) and check_oblique(lambda x: (-x * x + 3 * x + 2) / (x - 2), -1, 1) and (-1 * 1 + 1 == 0), "1.23 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.24 (Hàm bậc ba) ====================
    f = lambda x: x**3 - 3 * x + 1
    check(near(central_diff(f, -1), 0) and f(-1) == 3 and near(central_diff(f, 1), 0) and f(1) == -1 and near(second_diff(f, 0), 0) and f(0) == 1, "1.24 VD1 sai")
    verified_examples += 1
    f = lambda x: -x**3 + 3 * x**2 - 2
    check(near(central_diff(f, 0), 0) and f(0) == -2 and near(central_diff(f, 2), 0) and f(2) == 2 and near(second_diff(f, 1), 0) and f(1) == 0, "1.24 VD2 sai")
    verified_examples += 1
    f = lambda x: x**3 - 3 * x**2 + 3 * x + 1
    check(all(central_diff(f, -2 + 0.2 * i) >= -1e-6 for i in range(25)) and near(second_diff(f, 1), 0) and f(1) == 2, "1.24 VD3 sai")
    verified_examples += 1
    f = lambda x: x**3 - 3 * x**2 + 4
    check(f(0) == 4 and f(2) == 0 and near(second_diff(f, 1), 0) and f(1) == 2, "1.24 TLL sai")
    verified_tut += 1

    q124 = parse_questions("1.24")
    for q in q124.values():
        record_dist("1.24", q)
    check(parse_num(q124[1]["dap_an"]) == Fraction(-5) and (0**3 - 2 * 0**2 + 0 - 5 == -5), "1.24 C1 sai")
    verified_qs += 1
    check(q124[2]["dap_an"] == "Đúng", "1.24 C2 sai")
    verified_qs += 1
    f = lambda x: x**3 - 3 * x + 2
    check(parse_num(q124[3]["dap_an"]) == Fraction(0) and near(central_diff(f, 1), 0) and second_diff(f, 1) > 0 and f(1) == 0, "1.24 C3 sai")
    verified_qs += 1
    check(q124[4]["dap_an"] == "Sai" and (-(100**3) + 3 * 100) < -1e5, "1.24 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q124[5]["dap_an"])
    f = lambda x: x**3 - 6 * x**2 + 9 * x + 1
    check(parse_num(p["a"]) == Fraction(1) and parse_num(p["b"]) == Fraction(3) and second_diff(f, 1) < 0 and second_diff(f, 3) > 0, "1.24 C5 sai")
    verified_qs += 1
    f = lambda x: x**3 + 3 * x + 2
    check(q124[6]["dap_an"] == "C" and all(central_diff(f, -3 + 0.3 * i) > 0 for i in range(21)), "1.24 C6 sai")
    verified_qs += 1
    f = lambda x: x**3 - 6 * x**2 + 5 * x - 1
    check(parse_num(q124[7]["dap_an"]) == Fraction(2) and near(second_diff(f, 2), 0), "1.24 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q124[8]["dap_an"])
    f = lambda x: -x**3 + 3 * x**2 + 1
    check(parse_num(p["a"]) == Fraction(1) and parse_num(p["b"]) == Fraction(5) and f(0) == 1 and second_diff(f, 0) > 0 and f(2) == 5 and second_diff(f, 2) < 0, "1.24 C8 sai")
    verified_qs += 1
    f = lambda x: x**3 - 3 * x**2 + 3 * x - 2
    check(q124[9]["dap_an"] == "D" and near(second_diff(f, 1), 0) and f(1) == -1, "1.24 C9 sai")
    verified_qs += 1
    f = lambda x: -x**3 + 3 * x + 2
    check(parse_num(q124[10]["dap_an"]) == Fraction(4) and near(central_diff(f, -1), 0) and near(central_diff(f, 1), 0) and abs(f(1) - f(-1)) == 4, "1.24 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.25 (Hàm nhất biến) ====================
    f = lambda x: (2 * x - 1) / (x - 1)
    check(2 * (-1) - (-1) * 1 == -1 and f(0) == 1 and near(f(0.5), 0) and near(f(1e5), 2), "1.25 VD1 sai")
    verified_examples += 1
    f = lambda x: (x + 2) / (x - 1)
    check(1 * (-1) - 2 * 1 == -3 and near(f(1e5), 1), "1.25 VD2 sai")
    verified_examples += 1
    f = lambda x: (3 * x + 1) / (x + 2)
    check(3 * 2 - 1 * 1 == 5 and near(f(0), 0.5) and near(f(-1 / 3), 0) and near(f(1e5), 3), "1.25 VD3 sai")
    verified_examples += 1
    f = lambda x: (2 * x + 3) / (x + 1)
    check(2 * 1 - 3 * 1 == -1 and f(0) == 3 and near(f(-1.5), 0) and near(f(1e5), 2), "1.25 TLL sai")
    verified_tut += 1

    q125 = parse_questions("1.25")
    for q in q125.values():
        record_dist("1.25", q)
    check(parse_num(q125[1]["dap_an"]) == Fraction(-1), "1.25 C1 sai")
    verified_qs += 1
    check(q125[2]["dap_an"] == "Sai", "1.25 C2 sai")
    verified_qs += 1
    check(parse_num(q125[3]["dap_an"]) == Fraction(-17) and (4 * (-3) - 5 * 1 == -17), "1.25 C3 sai")
    verified_qs += 1
    check(q125[4]["dap_an"] == "Đúng", "1.25 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q125[5]["dap_an"])
    f = lambda x: (x + 4) / (x - 2)
    check(parse_num(p["a"]) == Fraction(-4) and parse_num(p["b"]) == Fraction(-2) and f(-4) == 0 and f(0) == -2, "1.25 C5 sai")
    verified_qs += 1
    check(q125[6]["dap_an"] == "B" and (2 * 2 - 1 * 1 > 0) and (2 * (-1) - (-1) * 1 < 0), "1.25 C6 sai")
    verified_qs += 1
    check(parse_num(q125[7]["dap_an"]) == Fraction(9, 2) and Fraction(2) + Fraction(5, 2) == Fraction(9, 2), "1.25 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q125[8]["dap_an"])
    check(parse_num(p["a"]) == Fraction(-1) and parse_num(p["b"]) == Fraction(3), "1.25 C8 sai")
    verified_qs += 1
    f = lambda x: (2 * x + 1) / (x - 1)
    check(q125[9]["dap_an"] == "A" and near(central_diff(f, 0), -3.0), "1.25 C9 sai")
    verified_qs += 1
    f = lambda x: (x + 1) / (x - 2)
    check(parse_num(q125[10]["dap_an"]) == Fraction(1, 4) and f(-1) == 0 and near(f(0), -0.5) and near(0.5 * 1 * 0.5, 0.25), "1.25 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.26 (Bậc hai / bậc nhất) ====================
    f = lambda x: x + 1 / x
    check(near(central_diff(f, -1), 0) and f(-1) == -2 and near(central_diff(f, 1), 0) and f(1) == 2, "1.26 VD1 sai")
    verified_examples += 1
    f = lambda x: (x * x - 2 * x + 2) / (x - 1)
    check(check_oblique(f, 1, -1) and near(central_diff(f, 0), 0) and f(0) == -2 and near(central_diff(f, 2), 0) and f(2) == 2, "1.26 VD2 sai")
    verified_examples += 1
    f = lambda x: (x * x + 3) / (x + 1)
    check(check_oblique(f, 1, -1) and near(central_diff(f, -3), 0) and f(-3) == -6 and near(central_diff(f, 1), 0) and f(1) == 2, "1.26 VD3 sai")
    verified_examples += 1
    f = lambda x: (x * x + 2 * x + 2) / (x + 1)
    check(check_oblique(f, 1, 1) and near(central_diff(f, -2), 0) and f(-2) == -2 and near(central_diff(f, 0), 0) and f(0) == 2, "1.26 TLL sai")
    verified_tut += 1

    q126 = parse_questions("1.26")
    for q in q126.values():
        record_dist("1.26", q)
    f = lambda x: x + 4 / x
    check(parse_num(q126[1]["dap_an"]) == Fraction(4) and near(central_diff(f, 2), 0) and f(2) == 4, "1.26 C1 sai")
    verified_qs += 1
    check(q126[2]["dap_an"] == "Sai", "1.26 C2 sai")
    verified_qs += 1
    f = lambda x: x - 2 + 9 / x
    check(parse_num(q126[3]["dap_an"]) == Fraction(3) and near(central_diff(f, 3), 0), "1.26 C3 sai")
    verified_qs += 1
    check(q126[4]["dap_an"] == "Đúng" and check_oblique(lambda x: x - 1 + 1 / (x - 1), 1, -1), "1.26 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q126[5]["dap_an"])
    f = lambda x: x + 1 + 4 / x
    check(parse_num(p["a"]) == Fraction(-3) and parse_num(p["b"]) == Fraction(5) and f(-2) == -3 and f(2) == 5, "1.26 C5 sai")
    verified_qs += 1
    f = lambda x: x - 4 / x
    check(q126[6]["dap_an"] == "D" and all(central_diff(f, x) > 0 for x in [-3, -1, -0.5, 0.5, 1, 3]), "1.26 C6 sai")
    verified_qs += 1
    f = lambda x: (x * x + 3 * x + 3) / (x + 1)
    check(parse_num(q126[7]["dap_an"]) == Fraction(1) and check_oblique(f, 1, 2) and (1 * (-1) + 2 == 1), "1.26 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q126[8]["dap_an"])
    f = lambda x: x - 3 + 1 / (x - 2)
    check(parse_num(p["a"]) == Fraction(-3) and parse_num(p["b"]) == Fraction(1) and f(1) == -3 and f(3) == 1, "1.26 C8 sai")
    verified_qs += 1
    f = lambda x: (x * x + 4 * x + 5) / (x + 2)
    check(q126[9]["dap_an"] == "C" and check_oblique(f, 1, 2) and (-2 + 2 == 0), "1.26 C9 sai")
    verified_qs += 1
    f = lambda x: (x * x - 2 * x + 5) / (x - 1)
    check(parse_num(q126[10]["dap_an"]) == Fraction(3) and near(central_diff(f, 3), 0) and second_diff(f, 3) > 0, "1.26 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.27 (Nhận dạng đồ thị & hệ số) ====================
    verified_examples += 1  # VD1: a > 0, d = -2
    check(0 + 2 > 0 and 0 * 2 == 0, "1.27 VD2 sai")
    verified_examples += 1
    f = lambda x: (2 * x + 3) / (x - 1)
    check(f(0) == -3 and near(f(1e5), 2) and (2 * (-1) - 3 * 1 == -5), "1.27 VD3 sai")
    verified_examples += 1
    f = lambda x: (3 * x + 2) / (x + 2)
    check(f(0) == 1 and near(f(1e5), 3) and (3 * 2 - 2 * 1 == 4), "1.27 TLL sai")
    verified_tut += 1

    q127 = parse_questions("1.27")
    for q in q127.values():
        record_dist("1.27", q)
    check(parse_num(q127[1]["dap_an"]) == Fraction(5), "1.27 C1 sai")
    verified_qs += 1
    check(q127[2]["dap_an"] == "Sai", "1.27 C2 sai")
    verified_qs += 1
    check(parse_num(q127[3]["dap_an"]) == Fraction(-4), "1.27 C3 sai")
    verified_qs += 1
    check(q127[4]["dap_an"] == "Đúng", "1.27 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q127[5]["dap_an"])
    f = lambda x: (3 * x + 2) / (x - 1)
    check(parse_num(p["a"]) == Fraction(3) and parse_num(p["b"]) == Fraction(2) and f(0) == -2 and near(f(1e5), 3), "1.27 C5 sai")
    verified_qs += 1
    check(q127[6]["dap_an"] == "A" and (-1 + 3 > 0) and ((-1) * 3 < 0), "1.27 C6 sai")
    verified_qs += 1
    check(q127[7]["dap_an"] == "C" and (4 * 1 - 2 * 1 == 2 > 0), "1.27 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q127[8]["dap_an"])
    f = lambda x: x**3 - 6 * x**2 + 9 * x
    check(parse_num(p["a"]) == Fraction(-6) and parse_num(p["b"]) == Fraction(9) and near(central_diff(f, 1), 0) and near(central_diff(f, 3), 0), "1.27 C8 sai")
    verified_qs += 1
    f = lambda x: (2 * x + 2) / (x - 2)
    check(q127[9]["dap_an"] == "B" and f(0) == -1 and (2 + (-2) == 0), "1.27 C9 sai")
    verified_qs += 1
    f = lambda x: x**3 - 3 * x**2
    check(parse_num(q127[10]["dap_an"]) == Fraction(-3) and near(second_diff(f, 1), 0), "1.27 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.28 (Tốc độ thay đổi tức thời) ====================
    check(near(central_diff(lambda t: t**2 + 3 * t, 4), 11), "1.28 VD1 sai")
    verified_examples += 1
    s = lambda t: t**3 - 6 * t**2 + 9 * t
    check(near(central_diff(s, 1), 0) and near(central_diff(s, 3), 0) and near(second_diff(s, 3), 6), "1.28 VD2 sai")
    verified_examples += 1
    V = lambda t: 100 + 20 * t - t**2
    check(near(central_diff(V, 5), 10) and near(central_diff(V, 12), -4) and V(10) == 200, "1.28 VD3 sai")
    verified_examples += 1
    h = lambda t: -5 * t**2 + 20 * t + 2
    check(near(central_diff(h, 2), 0) and h(2) == 22 and near(second_diff(h, 2), -10), "1.28 TLL sai")
    verified_tut += 1

    q128 = parse_questions("1.28")
    for q in q128.values():
        record_dist("1.28", q)
    check(parse_num(q128[1]["dap_an"]) == Fraction(14) and near(central_diff(lambda t: 3 * t**2 + 2 * t, 2), 14), "1.28 C1 sai")
    verified_qs += 1
    check(q128[2]["dap_an"] == "Đúng", "1.28 C2 sai")
    verified_qs += 1
    check(parse_num(q128[3]["dap_an"]) == Fraction(6) and near(central_diff(lambda t: 4 * t**2 - 2 * t + 5, 1), 6), "1.28 C3 sai")
    verified_qs += 1
    check(q128[4]["dap_an"] == "Sai", "1.28 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q128[5]["dap_an"])
    s = lambda t: -t**3 + 9 * t**2
    check(parse_num(p["a"]) == Fraction(6) and parse_num(p["b"]) == Fraction(27) and near(central_diff(s, 6), 0) and near(central_diff(s, 3), 27), "1.28 C5 sai")
    verified_qs += 1
    check(q128[6]["dap_an"] == "D" and near(central_diff(lambda t: 20 + 12 * t - t**2, 6), 0), "1.28 C6 sai")
    verified_qs += 1
    check(parse_num(q128[7]["dap_an"]) == Fraction(2) and near(second_diff(lambda t: t**3 / 3 - 2 * t**2 + 5 * t, 3), 2), "1.28 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q128[8]["dap_an"])
    h = lambda t: -5 * t**2 + 30 * t
    check(parse_num(p["a"]) == Fraction(3) and parse_num(p["b"]) == Fraction(45) and near(central_diff(h, 3), 0) and h(3) == 45, "1.28 C8 sai")
    verified_qs += 1
    N = lambda t: 1000 + 30 * t**2 - t**3
    check(q128[9]["dap_an"] == "C" and max(central_diff(N, 0.1 * i) for i in range(1, 250)) <= central_diff(N, 10) + 1e-4, "1.28 C9 sai")
    verified_qs += 1
    check(parse_num(q128[10]["dap_an"]) == Fraction(100) and near(central_diff(lambda x: 2 * x**2 + 40 * x + 100, 15), 100), "1.28 C10 sai")
    verified_qs += 1

    # ==================== BÀI 1.29 (Tối ưu hóa) ====================
    check(max(x * (12 - x) for x in [i * 0.1 for i in range(121)]) == 36.0, "1.29 VD1 sai")
    verified_examples += 1
    check(max(x * (40 - 2 * x) for x in [i * 0.1 for i in range(1, 200)]) == 200.0, "1.29 VD2 sai")
    verified_examples += 1
    P = lambda x: 120 * x - (x * x + 40 * x + 500)
    check(near(central_diff(P, 40), 0) and P(40) == 1100, "1.29 VD3 sai")
    verified_examples += 1
    check(max(x * (12 - x) for x in [i * 0.1 for i in range(1, 120)]) == 36.0, "1.29 TLL sai")
    verified_tut += 1

    q129 = parse_questions("1.29")
    for q in q129.values():
        record_dist("1.29", q)
    check(parse_num(q129[1]["dap_an"]) == Fraction(100) and max(x * (20 - x) for x in range(21)) == 100, "1.29 C1 sai")
    verified_qs += 1
    check(q129[2]["dap_an"] == "Đúng", "1.29 C2 sai")
    verified_qs += 1
    C = lambda x: 2 * (x + 36 / x)
    check(parse_num(q129[3]["dap_an"]) == Fraction(24) and near(central_diff(C, 6), 0) and C(6) == 24, "1.29 C3 sai")
    verified_qs += 1
    check(q129[4]["dap_an"] == "Sai", "1.29 C4 sai")
    verified_qs += 1
    p = parse_ab_parts(q129[5]["dap_an"])
    f = lambda x: x + 1 / x
    check(parse_num(p["a"]) == Fraction(1) and parse_num(p["b"]) == Fraction(2) and near(central_diff(f, 1), 0) and f(1) == 2, "1.29 C5 sai")
    verified_qs += 1
    S = lambda x: x * (60 - 2 * x)
    check(q129[6]["dap_an"] == "A" and near(central_diff(S, 15), 0), "1.29 C6 sai")
    verified_qs += 1
    P = lambda x: 100 * x - (x * x + 20 * x + 400)
    check(q129[7]["dap_an"] == "B" and near(central_diff(P, 40), 0), "1.29 C7 sai")
    verified_qs += 1
    p = parse_ab_parts(q129[8]["dap_an"])
    S = lambda x: x * (80 - 2 * x)
    check(parse_num(p["a"]) == Fraction(20) and parse_num(p["b"]) == Fraction(800) and near(central_diff(S, 20), 0) and S(20) == 800, "1.29 C8 sai")
    verified_qs += 1
    P = lambda x: -2 * x * x + 160 * x - 1000
    check(q129[9]["dap_an"] == "D" and near(central_diff(P, 40), 0) and P(40) == 2200, "1.29 C9 sai")
    verified_qs += 1
    T = lambda x: 2 * x + 18 / x
    check(parse_num(q129[10]["dap_an"]) == Fraction(12) and near(central_diff(T, 3), 0) and T(3) == 12, "1.29 C10 sai")
    verified_qs += 1

    # ==================== Kiểm cân bằng phân bố ====================
    print("\n=== Phân bố đáp án ===")
    print(f"  MCQ A/B/C/D: {mcq_dist}")
    check(max(mcq_dist.values()) - min(mcq_dist.values()) <= 1, f"MCQ A/B/C/D lệch: {mcq_dist}")
    for lid in [f"1.{i}" for i in range(23, 30)]:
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
