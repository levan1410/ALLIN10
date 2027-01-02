"""Kiểm tra cấu trúc, đáp án và chất lượng văn bản cho:
- du-lieu/ngu-van-12/phan-3.txt (TV 1..TV 8, 40 câu, phân bố 10/10/10/10)
- du-lieu/v-act/phan-4.txt (TVV 1..TVV 6, 30 câu, chênh max-min <= 2)

Chạy: python cong-cu/kiem-dap-an/tieng_viet.py
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    {
        "path": ROOT / "du-lieu" / "ngu-van-12" / "phan-3.txt",
        "labels": [f"TV {i}" for i in range(1, 9)],
        "min_examples": 2,
        "exact_dist": {"A": 10, "B": 10, "C": 10, "D": 10},
        "max_spread": 0,
        "expected_total": 40,
    },
    {
        "path": ROOT / "du-lieu" / "v-act" / "phan-4.txt",
        "labels": [f"TVV {i}" for i in range(1, 7)],
        "min_examples": 3,
        "exact_dist": None,
        "max_spread": 2,
        "expected_total": 30,
    },
]

FORBIDDEN = [
    (re.compile(r"dễ thấy", re.IGNORECASE), "cụm cấm 'dễ thấy'"),
    (re.compile(r"tương tự", re.IGNORECASE), "cụm cấm 'tương tự'"),
    (re.compile(r"\[cite\b", re.IGNORECASE), "dấu [cite]"),
    (re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b"), "ghi chú nháp TODO/TBD/FIXME"),
    (re.compile(r"\bWait\s*[—:-]"), "ghi chú nháp tiếng Anh 'Wait'"),
]

VALID_SECTIONS = {"CHƯƠNG", "BÀI HỌC", "VÍ DỤ", "CÂU HỎI NHANH"}
META_KEYS = {"nhãn", "tiêu đề", "công thức", "nội dung", "lời giải"}
RE_SECTION = re.compile(r"^\s*\[([^\]]+)\]\s*$")
RE_META = re.compile(r"^\s*([^:]{2,12}?)\s*:\s*(.*)$")
RE_Q = re.compile(r"^Câu\s+(\d+)\.\s*(.*)$")
RE_OPT = re.compile(r"^(\*?)\s*([ABCD])\.\s*(.*)$")
RE_SOL = re.compile(r"^Lời giải:\s*(.*)$")


def check_text_hygiene(raw_bytes: bytes, rel: str, errors: list[str]) -> str:
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{rel}: có UTF-8 BOM")
    if b"\r" in raw_bytes:
        errors.append(f"{rel}: có xuống dòng CRLF/CR (phải dùng LF \\n)")
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{rel}: lỗi mã hóa UTF-8: {exc}")
        return ""

    if text != unicodedata.normalize("NFC", text):
        errors.append(f"{rel}: chứa ký tự Unicode chưa chuẩn hóa NFC")

    for ch_name, ch in [("ZWSP", "\u200b"), ("ZWNJ", "\u200c"), ("WJ", "\u2060")]:
        if ch in text:
            errors.append(f"{rel}: chứa ký tự ẩn {ch_name}")

    lines = text.split("\n")
    in_table = False
    table_cols = None
    for idx, line in enumerate(lines, start=1):
        for pat, desc in FORBIDDEN:
            if pat.search(line):
                errors.append(f"{rel}:{idx}: phát hiện {desc}: {line.strip()[:80]}")

        # Kiểm tra dấu ** và // cân bằng trên từng dòng (bỏ qua dòng chú thích #)
        if not line.lstrip().startswith("#"):
            if line.count("**") % 2 != 0:
                errors.append(f"{rel}:{idx}: dấu ** không cân bằng")
            # Bỏ qua http:// và https:// nếu có
            sanitized = re.sub(r"https?://", "", line)
            if sanitized.count("//") % 2 != 0:
                errors.append(f"{rel}:{idx}: dấu // không cân bằng")
            if line.count("<u>") != line.count("</u>"):
                errors.append(f"{rel}:{idx}: thẻ <u> và </u> không cân bằng")

        # Kiểm tra số cột bảng Markdown
        if line.lstrip().startswith("|"):
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                in_table = True
                table_cols = len(cols)
            elif len(cols) != table_cols:
                errors.append(
                    f"{rel}:{idx}: bảng có {len(cols)} cột, hàng đầu có {table_cols} cột"
                )
        else:
            in_table = False
            table_cols = None

    return text


def parse_sections(text: str, rel: str, errors: list[str]) -> list[dict]:
    sections: list[dict] = []
    cur: dict | None = None
    for idx, line in enumerate(text.split("\n"), start=1):
        if line.lstrip().startswith("#"):
            continue
        m_sec = RE_SECTION.match(line)
        if m_sec:
            name = m_sec.group(1).strip().upper()
            if name not in VALID_SECTIONS:
                errors.append(f"{rel}:{idx}: mục không hợp lệ [{name}]")
                cur = None
                continue
            cur = {"type": name, "line": idx, "meta": {}, "body": [], "sol_count": 0}
            sections.append(cur)
            continue
        if cur is None:
            if line.strip():
                errors.append(f"{rel}:{idx}: dòng nằm ngoài mọi mục: {line.strip()[:60]}")
            continue
        if cur["type"] == "CÂU HỎI NHANH":
            cur["body"].append((idx, line))
            continue

        m_meta = RE_META.match(line)
        if m_meta and m_meta.group(1).lower() in META_KEYS:
            key = m_meta.group(1).lower()
            val = m_meta.group(2).strip()
            if key == "lời giải":
                cur["sol_count"] += 1
                if cur["type"] == "VÍ DỤ" and cur["sol_count"] > 1:
                    errors.append(f"{rel}:{idx}: [VÍ DỤ] có hơn một dòng 'Lời giải:'")
                if cur["type"] == "BÀI HỌC":
                    errors.append(f"{rel}:{idx}: [BÀI HỌC] không nên có dòng bắt đầu bằng 'Lời giải:'")
                cur["body"].append((idx, f"__SOL__:{val}"))
            else:
                if key in cur["meta"]:
                    errors.append(f"{rel}:{idx}: lặp khóa '{m_meta.group(1)}:' trong [{cur['type']}]")
                cur["meta"][key] = val
            continue
        cur["body"].append((idx, line))
    return sections


def check_lesson_body(body_lines: list[tuple[int, str]], label: str, rel: str, errors: list[str]) -> None:
    text = "\n".join(line for _, line in body_lines)
    required = ["**Cần nhớ**", "**Kiến thức gốc**", "**Cách làm từng bước**", "**Các bẫy thường gặp**"]
    for heading in required:
        if heading not in text:
            errors.append(f"{rel} [{label}]: thiếu tiểu mục {heading}")

    # Đếm gạch đầu dòng dưới **Cần nhớ** cho tới heading đậm tiếp theo
    in_remember = False
    bullets = 0
    for _, line in body_lines:
        s = line.strip()
        if s == "**Cần nhớ**":
            in_remember = True
            continue
        if in_remember:
            if s.startswith("**") and s.endswith("**"):
                break
            if s.startswith("- "):
                bullets += 1
    if bullets == 0 or bullets > 6:
        errors.append(f"{rel} [{label}]: mục Cần nhớ có {bullets} gạch đầu dòng (cần 1..6)")


def check_solution_letters(
    sol: str, right: str, rel: str, label: str, qnum: int, line_no: int, errors: list[str]
) -> None:
    # 1. Đối chiếu chữ cái đáp án đúng được nêu trực tiếp
    m_ans = re.search(r"Đáp án đúng\s+(?:là\s+|:?\s*)([ABCD])(?![\wÀ-ỹ])", sol)
    if not m_ans:
        errors.append(
            f"{rel}:{line_no} [{label} Câu {qnum}]: Lời giải không nêu rõ 'Đáp án đúng là X'"
        )
    elif m_ans.group(1) != right:
        errors.append(
            f"{rel}:{line_no} [{label} Câu {qnum}]: Lời giải ghi đáp án {m_ans.group(1)} "
            f"nhưng dấu * đặt ở {right}"
        )

    # 2. Tách phần sau câu đầu để kiểm các chữ cái sai được nhắc tới
    wrong_letters = {c for c in "ABCD" if c != right}
    # Tìm các mệnh đề nói phương án sai
    mentioned_wrong: set[str] = set()
    # Bắt mẫu "Phương án X ... sai", "Các phương án X, Y và Z ... sai",
    # "Các phần A, B và C đều đúng" (riêng câu lỗi sai thì phương án khác đều đúng)
    clauses = re.split(r"(?<=[.!?])\s+", sol)
    for cl in clauses:
        if "Đáp án đúng" in cl:
            continue
        letters_in_cl = set(re.findall(r"(?<![A-Za-zÀ-ỹ])([ABCD])(?![A-Za-zÀ-ỹ])", cl))
        if re.search(r"^(?:Các\s+)?[Pp]hương\s+án\b|\b(sai|mâu thuẫn|trái|ngược|thừa|thiếu|nhầm|lỗi|mơ hồ|không phải|không hợp|đặt dấu phẩy sai|ghép sai|dùng nghĩa gốc|chỉ cành|chỉ quả|quá hẹp|bịa|đảo ngược|mắc bẫy|mô tả thể|nhầm lẫn|là đặc điểm của|là ngôn ngữ|mang sắc thái|liệt kê đúng|dùng đúng|đúng nghĩa|đều đúng|hoàn chỉnh|là câu văn|là văn|là hai|là tên|không có|trùng|chưa)\b", cl, re.IGNORECASE):
            mentioned_wrong.update(letters_in_cl)
        # Kiểm tra trực tiếp xem đáp án đúng có bị gán là "sai" không
        if re.search(rf"Phương án\s+{right}\s+sai\b", cl):
            errors.append(
                f"{rel}:{line_no} [{label} Câu {qnum}]: Lời giải ghi 'Phương án {right} sai' "
                f"nhưng dấu * đặt ở {right}"
            )
        for m_multi in re.finditer(
            r"Các phương án\s+([ABCD](?:\s*,\s*[ABCD])*(?:\s+và\s+[ABCD])?)\s+(?:đều\s+)?sai\b",
            cl,
        ):
            grp = set(re.findall(r"[ABCD]", m_multi.group(1)))
            if right in grp:
                errors.append(
                    f"{rel}:{line_no} [{label} Câu {qnum}]: Lời giải gộp {right} vào nhóm sai"
                )

    missing = sorted(wrong_letters - mentioned_wrong)
    if missing:
        errors.append(
            f"{rel}:{line_no} [{label} Câu {qnum}]: Lời giải chưa giải thích đủ phương án nhiễu {missing}"
        )


def parse_quick_quiz(
    body_lines: list[tuple[int, str]], label: str, rel: str, errors: list[str]
) -> list[str]:
    answers: list[str] = []
    questions: list[dict] = []
    cur: dict | None = None
    in_sol = False

    for line_no, raw_line in body_lines:
        s = raw_line.strip()
        if not s:
            continue
        m_q = RE_Q.match(s)
        if m_q:
            cur = {
                "num": int(m_q.group(1)),
                "line": line_no,
                "prompt": m_q.group(2),
                "opts": {},
                "stars": [],
                "sol": "",
            }
            questions.append(cur)
            in_sol = False
            continue
        if cur is None:
            # Đoạn dẫn ngữ liệu trước Câu 1 (như TVV 5, TVV 6)
            continue
        m_sol = RE_SOL.match(s)
        if m_sol:
            cur["sol"] = m_sol.group(1).strip()
            in_sol = True
            continue
        if in_sol:
            cur["sol"] += " " + s
            continue
        m_opt = RE_OPT.match(s)
        if m_opt:
            star, letter, text = m_opt.groups()
            if letter in cur["opts"]:
                errors.append(f"{rel}:{line_no} [{label} Câu {cur['num']}]: trùng lựa chọn {letter}")
            cur["opts"][letter] = text.strip()
            if star:
                cur["stars"].append(letter)
            continue
        # Dòng tiếp theo của câu hỏi (ví dụ ngữ liệu nhiều dòng trong TV 6 Câu 5)
        cur["prompt"] += "\n" + s

    if len(questions) != 5:
        errors.append(f"{rel} [{label}]: có {len(questions)} câu hỏi nhanh (yêu cầu đúng 5)")

    for i, q in enumerate(questions, start=1):
        if q["num"] != i:
            errors.append(f"{rel}:{q['line']} [{label}]: đánh số Câu {q['num']}, mong đợi Câu {i}")
        if list(q["opts"].keys()) != ["A", "B", "C", "D"]:
            errors.append(
                f"{rel}:{q['line']} [{label} Câu {q['num']}]: lựa chọn phải đủ và theo thứ tự A, B, C, D "
                f"(hiện có {list(q['opts'].keys())})"
            )
        norm_vals = [re.sub(r"\s+", " ", v.strip()) for v in q["opts"].values()]
        if any(not v for v in norm_vals):
            errors.append(f"{rel}:{q['line']} [{label} Câu {q['num']}]: có lựa chọn bị trống")
        if len(set(norm_vals)) != len(norm_vals):
            errors.append(f"{rel}:{q['line']} [{label} Câu {q['num']}]: có hai lựa chọn trùng nội dung")
        if len(q["stars"]) != 1:
            errors.append(
                f"{rel}:{q['line']} [{label} Câu {q['num']}]: có {len(q['stars'])} dấu * (cần đúng 1)"
            )
            continue
        right = q["stars"][0]
        answers.append(right)
        if not q["sol"]:
            errors.append(f"{rel}:{q['line']} [{label} Câu {q['num']}]: thiếu 'Lời giải:'")
        else:
            check_solution_letters(q["sol"], right, rel, label, q["num"], q["line"], errors)

    return answers


def validate_file(spec: dict) -> tuple[bool, list[str]]:
    path: Path = spec["path"]
    rel = str(path.relative_to(ROOT)).replace("\\", "/")
    errors: list[str] = []

    if not path.exists():
        return False, [f"{rel}: không tìm thấy file"]

    text = check_text_hygiene(path.read_bytes(), rel, errors)
    if not text:
        return False, errors

    sections = parse_sections(text, rel, errors)
    chapters = [s for s in sections if s["type"] == "CHƯƠNG"]
    if len(chapters) < 2:
        errors.append(f"{rel}: nên có ít nhất 2 mục [CHƯƠNG] (hiện có {len(chapters)})")

    lessons: list[dict] = []
    cur_lesson: dict | None = None
    for sec in sections:
        if sec["type"] == "CHƯƠNG":
            cur_lesson = None
        elif sec["type"] == "BÀI HỌC":
            cur_lesson = {
                "label": sec["meta"].get("nhãn", ""),
                "title": sec["meta"].get("tiêu đề", ""),
                "line": sec["line"],
                "body": sec["body"],
                "examples": [],
                "quizzes": [],
            }
            lessons.append(cur_lesson)
        elif sec["type"] == "VÍ DỤ":
            if cur_lesson is None:
                errors.append(f"{rel}:{sec['line']}: [VÍ DỤ] không nằm sau [BÀI HỌC]")
            else:
                cur_lesson["examples"].append(sec)
        elif sec["type"] == "CÂU HỎI NHANH":
            if cur_lesson is None:
                errors.append(f"{rel}:{sec['line']}: [CÂU HỎI NHANH] không nằm sau [BÀI HỌC]")
            else:
                cur_lesson["quizzes"].append(sec)

    got_labels = [l["label"] for l in lessons]
    if got_labels != spec["labels"]:
        errors.append(f"{rel}: nhãn bài không khớp. Mong đợi {spec['labels']}, thực tế {got_labels}")

    dist: Counter[str] = Counter()
    all_answers: list[str] = []
    print(f"\n=== {rel} ===")
    for lesson in lessons:
        lbl = lesson["label"] or f"(dòng {lesson['line']})"
        if not lesson["title"]:
            errors.append(f"{rel}:{lesson['line']} [{lbl}]: thiếu Tiêu đề:")
        check_lesson_body(lesson["body"], lbl, rel, errors)

        n_ex = len(lesson["examples"])
        if n_ex < spec["min_examples"]:
            errors.append(f"{rel} [{lbl}]: chỉ có {n_ex} [VÍ DỤ] (cần >= {spec['min_examples']})")
        for ex in lesson["examples"]:
            if ex["sol_count"] != 1:
                errors.append(f"{rel}:{ex['line']} [{lbl}]: [VÍ DỤ] cần đúng 1 dòng 'Lời giải:' (có {ex['sol_count']})")

        if len(lesson["quizzes"]) != 1:
            errors.append(f"{rel} [{lbl}]: có {len(lesson['quizzes'])} mục [CÂU HỎI NHANH] (cần đúng 1)")
            ans = []
        else:
            ans = parse_quick_quiz(lesson["quizzes"][0]["body"], lbl, rel, errors)
        for a in ans:
            dist[a] += 1
        all_answers.extend(ans)
        print(f"  {lbl:6s} | {n_ex} ví dụ | {len(ans)} câu | đáp án: {','.join(ans)} | {lesson['title']}")

    total = sum(dist.values())
    if total != spec["expected_total"]:
        errors.append(f"{rel}: tổng {total} câu hỏi nhanh (mong đợi {spec['expected_total']})")

    dist_dict = {k: dist.get(k, 0) for k in "ABCD"}
    print(f"  Tổng: {total} câu | Phân bố A/B/C/D: {dist_dict}")
    if spec["exact_dist"] is not None:
        if dist_dict != spec["exact_dist"]:
            errors.append(f"{rel}: phân bố {dist_dict} không khớp chuẩn {spec['exact_dist']}")
    else:
        spread = max(dist_dict.values()) - min(dist_dict.values())
        if spread > spec["max_spread"]:
            errors.append(f"{rel}: chênh lệch max-min = {spread} (> {spec['max_spread']})")

    # Kiểm chuỗi đáp án giống nhau liên tiếp >= 3
    for i in range(len(all_answers) - 2):
        if all_answers[i] == all_answers[i + 1] == all_answers[i + 2]:
            errors.append(
                f"{rel}: có 3 đáp án '{all_answers[i]}' liên tiếp quanh câu toàn cục {i+1}"
            )

    return len(errors) == 0, errors


def main() -> int:
    all_errors: list[str] = []
    for spec in TARGETS:
        ok, errs = validate_file(spec)
        if not ok:
            all_errors.extend(errs)

    if all_errors:
        print("\nLỖI PHÁT HIỆN:")
        for err in all_errors:
            print("  - " + err)
        return 1

    print("\nĐẠT: Cả hai file đều vượt qua mọi kiểm tra cấu trúc, đáp án và văn bản.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
