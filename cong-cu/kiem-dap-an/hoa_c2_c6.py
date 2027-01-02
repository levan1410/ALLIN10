"""Kiểm tra độc lập nội dung, đáp án số/công thức/molar mass/E°pin/Faraday,
cấu trúc, LF và cân bằng A/B/C/D cho Hóa học 12 Chương 2–6.
Chỉ dùng thư viện chuẩn Python (không dùng sympy).
"""

from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "du-lieu" / "hoa-hoc-12"

EXPECTED_FILES = {
    "chuong-2.txt": ("CHƯƠNG 2 · CARBOHYDRATE", ["4.1", "4.2"]),
    "chuong-3.txt": ("CHƯƠNG 3 · HỢP CHẤT CHỨA NITROGEN", ["5.1", "5.2"]),
    "chuong-4.txt": ("CHƯƠNG 4 · POLYMER", ["6.1", "6.2"]),
    "chuong-5.txt": ("CHƯƠNG 5 · PIN ĐIỆN VÀ ĐIỆN PHÂN", ["7.1", "7.2"]),
    "chuong-6.txt": ("CHƯƠNG 6 · ĐẠI CƯƠNG VỀ KIM LOẠI", ["8.1", "8.2"]),
}

# Atomic masses (g/mol) theo chương trình THPT
AR = {
    "H": 1.0,
    "C": 12.0,
    "N": 14.0,
    "O": 16.0,
    "Na": 23.0,
    "Al": 27.0,
    "S": 32.0,
    "Cl": 35.5,
    "Fe": 56.0,
    "Cu": 64.0,
    "Zn": 65.0,
    "Br": 80.0,
    "Ag": 108.0,
}

V_MOL_DKC = 24.79
F_CONST = 96500.0


def molar_mass(formula: dict[str, int]) -> float:
    return sum(AR[el] * count for el, count in formula.items())


def parse_file_structure(path: Path) -> tuple[str, list[str], list[dict]]:
    raw = path.read_bytes()
    assert b"\r" not in raw, f"{path.name}: phát hiện CRLF/CR (phải dùng LF \\n)"
    text = raw.decode("utf-8")
    lines = text.split("\n")

    chapter_label = ""
    lesson_labels: list[str] = []
    questions: list[dict] = []

    current_tag = None
    current_lesson = None
    lesson_examples: dict[str, int] = {}
    lesson_quick_blocks: dict[str, int] = {}
    lesson_q_counts: dict[str, int] = {}

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line in ("[CHƯƠNG]", "[BÀI HỌC]", "[VÍ DỤ]", "[CÂU HỎI NHANH]"):
            current_tag = line
            if line == "[VÍ DỤ]":
                assert current_lesson is not None, f"{path.name}:{i+1}: [VÍ DỤ] nằm ngoài bài học"
                lesson_examples[current_lesson] = lesson_examples.get(current_lesson, 0) + 1
            elif line == "[CÂU HỎI NHANH]":
                assert current_lesson is not None, f"{path.name}:{i+1}: [CÂU HỎI NHANH] nằm ngoài bài học"
                lesson_quick_blocks[current_lesson] = lesson_quick_blocks.get(current_lesson, 0) + 1
            i += 1
            continue

        if current_tag == "[CHƯƠNG]" and line.startswith("Nhãn:"):
            chapter_label = line.split(":", 1)[1].strip()
        elif current_tag == "[BÀI HỌC]" and line.startswith("Nhãn:"):
            current_lesson = line.split(":", 1)[1].strip()
            lesson_labels.append(current_lesson)
            lesson_examples.setdefault(current_lesson, 0)
            lesson_quick_blocks.setdefault(current_lesson, 0)
            lesson_q_counts.setdefault(current_lesson, 0)
            current_tag = None
        elif current_tag == "[CÂU HỎI NHANH]" and re.match(r"^Câu \d+\.", line):
            q_num = int(re.match(r"^Câu (\d+)\.", line).group(1))
            options = {}
            starred = []
            solution_line = ""
            j = i + 1
            while j < len(lines) and j <= i + 6:
                ol = lines[j].strip()
                m_opt = re.match(r"^(\*?)([ABCD])\.\s*(.+)$", ol)
                if m_opt:
                    mark, letter, body = m_opt.groups()
                    options[letter] = body
                    if mark == "*":
                        starred.append(letter)
                elif ol.startswith("Lời giải:"):
                    solution_line = ol
                    break
                j += 1

            assert set(options.keys()) == {"A", "B", "C", "D"}, (
                f"{path.name} bài {current_lesson} Câu {q_num}: thiếu đáp án A/B/C/D"
            )
            assert len(starred) == 1, (
                f"{path.name} bài {current_lesson} Câu {q_num}: phải có đúng 1 đáp án '*', thấy {starred}"
            )
            m_sol = re.search(r"Chọn\s+([ABCD])\.", solution_line)
            assert m_sol, (
                f"{path.name} bài {current_lesson} Câu {q_num}: lời giải thiếu 'Chọn X.'"
            )
            assert m_sol.group(1) == starred[0], (
                f"{path.name} bài {current_lesson} Câu {q_num}: '*' là {starred[0]} nhưng lời giải ghi {m_sol.group(1)}"
            )

            questions.append({
                "file": path.name,
                "lesson": current_lesson,
                "num": q_num,
                "stem": line,
                "options": options,
                "answer": starred[0],
                "answer_text": options[starred[0]],
                "solution": solution_line,
            })
            lesson_q_counts[current_lesson] += 1
            i = j
        i += 1

    for lb in lesson_labels:
        assert lesson_examples[lb] >= 1, f"{path.name} bài {lb}: cần ít nhất 1 [VÍ DỤ]"
        assert lesson_quick_blocks[lb] == 1, f"{path.name} bài {lb}: cần đúng 1 [CÂU HỎI NHANH]"
        assert lesson_q_counts[lb] == 5, (
            f"{path.name} bài {lb}: cần đúng 5 câu hỏi nhanh, thấy {lesson_q_counts[lb]}"
        )

    return chapter_label, lesson_labels, questions


def get_q(all_q: dict, fname: str, lesson: str, num: int) -> dict:
    return all_q[(fname, lesson, num)]


def verify_math_and_chemistry(texts: dict[str, str], all_q: dict) -> int:
    """Chạy kiểm tra độc lập cho mọi phép tính số, molar mass, E°pin và Faraday."""
    checks = 0

    def check_eq(label: str, actual: float, expected: float, tol: float = 1e-6) -> None:
        nonlocal checks
        assert abs(actual - expected) <= tol, f"SAI [{label}]: actual={actual}, expected={expected}"
        checks += 1

    def check_in(label: str, needle: str, haystack: str) -> None:
        nonlocal checks
        assert needle in haystack, f"KHÔNG THẤY [{label}]: '{needle}' trong '{haystack[:160]}'"
        checks += 1

    # --- CHƯƠNG 2: CARBOHYDRATE ---
    c2 = texts["chuong-2.txt"]
    m_glu = molar_mass({"C": 6, "H": 12, "O": 6})
    check_eq("M(glucose/fructose)", m_glu, 180.0)
    m_sac = molar_mass({"C": 12, "H": 22, "O": 11})
    check_eq("M(saccharose/maltose)", m_sac, 342.0)
    m_cell_unit = molar_mass({"C": 6, "H": 10, "O": 5})
    check_eq("M(mắt xích tinh bột/cellulose)", m_cell_unit, 162.0)
    m_cell_trinitrate = molar_mass({"C": 6, "H": 7, "O": 11, "N": 3})
    check_eq("M(cellulose trinitrate)", m_cell_trinitrate, 297.0)
    m_etoh = molar_mass({"C": 2, "H": 6, "O": 1})
    check_eq("M(ethanol)", m_etoh, 46.0)

    # VD1 (4.1): 36 g glucose
    n_glu_vd1 = 36 / m_glu
    m_ag_vd1 = 2 * n_glu_vd1 * AR["Ag"]
    n_etoh_vd1 = 2 * n_glu_vd1 * 0.80
    m_etoh_vd1 = n_etoh_vd1 * m_etoh
    v_co2_vd1 = n_etoh_vd1 * V_MOL_DKC
    check_eq("C2 VD1 m(Ag)", m_ag_vd1, 43.2)
    check_in("C2 VD1 m(Ag) text", "43{,}2", c2)
    check_eq("C2 VD1 m(EtOH)", m_etoh_vd1, 14.72)
    check_in("C2 VD1 m(EtOH) text", "14{,}72", c2)
    check_eq("C2 VD1 V(CO2)", v_co2_vd1, 7.9328)
    check_in("C2 VD1 V(CO2) text", "7{,}93", c2)

    # 4.1 Q3: 9.0 g glucose -> Ag
    m_ag_41q3 = 2 * (9.0 / m_glu) * AR["Ag"]
    check_eq("C2 4.1 Q3 m(Ag)", m_ag_41q3, 10.8)
    check_in("C2 4.1 Q3 opt", "10{,}8", get_q(all_q, "chuong-2.txt", "4.1", 3)["answer_text"])

    # 4.1 Q5: 45 g glucose, H=75% -> EtOH
    m_etoh_41q5 = 2 * (45 / m_glu) * 0.75 * m_etoh
    check_eq("C2 4.1 Q5 m(EtOH)", m_etoh_41q5, 17.25)
    check_in("C2 4.1 Q5 opt", "17{,}25", get_q(all_q, "chuong-2.txt", "4.1", 5)["answer_text"])

    # VD2 (4.2): 34.2 g saccharose -> Ag; 16.2 kg cellulose, H=90% -> trinitrate
    m_ag_vd2 = 4 * (34.2 / m_sac) * AR["Ag"]
    m_tn_vd2 = (16.2 / m_cell_unit) * 0.90 * m_cell_trinitrate
    check_eq("C2 VD2 m(Ag)", m_ag_vd2, 43.2)
    check_eq("C2 VD2 m(trinitrate)", m_tn_vd2, 26.73)
    check_in("C2 VD2 m(trinitrate) text", "26{,}73", c2)

    # 4.2 Q3: 17.1 g saccharose -> Ag
    m_ag_42q3 = 4 * (17.1 / m_sac) * AR["Ag"]
    check_eq("C2 4.2 Q3 m(Ag)", m_ag_42q3, 21.6)
    check_in("C2 4.2 Q3 opt", "21{,}6", get_q(all_q, "chuong-2.txt", "4.2", 3)["answer_text"])

    # 4.2 Q5: 32.4 kg cellulose, H=80% -> trinitrate
    m_tn_42q5 = (32.4 / m_cell_unit) * 0.80 * m_cell_trinitrate
    check_eq("C2 4.2 Q5 m(trinitrate)", m_tn_42q5, 47.52)
    check_in("C2 4.2 Q5 opt", "47{,}52", get_q(all_q, "chuong-2.txt", "4.2", 5)["answer_text"])

    # --- CHƯƠNG 3: HỢP CHẤT CHỨA NITROGEN ---
    c3 = texts["chuong-3.txt"]
    m_ch3nh2 = molar_mass({"C": 1, "H": 5, "N": 1})
    m_c2h5nh2 = molar_mass({"C": 2, "H": 7, "N": 1})
    m_ch33n = molar_mass({"C": 3, "H": 9, "N": 1})
    m_aniline = molar_mass({"C": 6, "H": 7, "N": 1})
    m_tbaniline = molar_mass({"C": 6, "H": 4, "N": 1, "Br": 3})
    m_hcl = molar_mass({"H": 1, "Cl": 1})
    m_naoh = molar_mass({"Na": 1, "O": 1, "H": 1})
    m_h2o = molar_mass({"H": 2, "O": 1})

    check_eq("M(CH3NH2)", m_ch3nh2, 31.0)
    check_eq("M(C2H5NH2)", m_c2h5nh2, 45.0)
    check_eq("M((CH3)3N)", m_ch33n, 59.0)
    check_eq("M(aniline)", m_aniline, 93.0)
    check_eq("M(2,4,6-tribromoaniline)", m_tbaniline, 330.0)

    # VD1 (5.1)
    m_salt_vd1 = 9.0 + (9.0 / m_c2h5nh2) * m_hcl
    m_ppt_vd1 = (9.3 / m_aniline) * m_tbaniline
    check_eq("C3 VD1 m(muối)", m_salt_vd1, 16.3)
    check_in("C3 VD1 m(muối) text", "16{,}3", c3)
    check_eq("C3 VD1 m(kết tủa)", m_ppt_vd1, 33.0)
    check_in("C3 VD1 m(kết tủa) text", "33{,}0", c3)

    # 5.1 Q3: 6.2 g CH3NH2 + HCl
    m_salt_51q3 = 6.2 + (6.2 / m_ch3nh2) * m_hcl
    check_eq("C3 5.1 Q3 m(muối)", m_salt_51q3, 13.5)
    check_in("C3 5.1 Q3 opt", "13{,}5", get_q(all_q, "chuong-3.txt", "5.1", 3)["answer_text"])

    # Amino acids
    m_gly = molar_mass({"C": 2, "H": 5, "N": 1, "O": 2})
    m_ala = molar_mass({"C": 3, "H": 7, "N": 1, "O": 2})
    m_val = molar_mass({"C": 5, "H": 11, "N": 1, "O": 2})
    m_glu = molar_mass({"C": 5, "H": 9, "N": 1, "O": 4})
    m_lys = molar_mass({"C": 6, "H": 14, "N": 2, "O": 2})
    check_eq("M(Gly)", m_gly, 75.0)
    check_eq("M(Ala)", m_ala, 89.0)
    check_eq("M(Val)", m_val, 117.0)
    check_eq("M(Glu)", m_glu, 147.0)
    check_eq("M(Lys)", m_lys, 146.0)

    # VD2 (5.2)
    n_lys = 14.6 / m_lys
    v_hcl_ml = 2 * n_lys * 1000
    m_lys_salt = 14.6 + 2 * n_lys * m_hcl
    m_gav = m_gly + m_ala + m_val - 2 * m_h2o
    m_salt_gav = 0.10 * m_gav + 0.30 * m_naoh - 0.10 * m_h2o
    check_eq("C3 VD2 V(HCl)", v_hcl_ml, 200.0)
    check_eq("C3 VD2 m(muối Lys)", m_lys_salt, 21.9)
    check_in("C3 VD2 m(muối Lys) text", "21{,}9", c3)
    check_eq("C3 VD2 M(Gly-Ala-Val)", m_gav, 245.0)
    check_eq("C3 VD2 m(muối GAV)", m_salt_gav, 34.7)
    check_in("C3 VD2 m(muối GAV) text", "34{,}7", c3)

    # 5.2 Q3: M(Gly-Ala-Gly)
    m_gag = m_gly + m_ala + m_gly - 2 * m_h2o
    check_eq("C3 5.2 Q3 M(Gly-Ala-Gly)", m_gag, 203.0)
    check_in("C3 5.2 Q3 opt", "203", get_q(all_q, "chuong-3.txt", "5.2", 3)["answer_text"])

    # 5.2 Q4: 14.7 g Glu + NaOH
    n_glu = 14.7 / m_glu
    m_glu_salt = 14.7 + 2 * n_glu * m_naoh - 2 * n_glu * m_h2o
    check_eq("C3 5.2 Q4 m(muối Glu)", m_glu_salt, 19.1)
    check_in("C3 5.2 Q4 opt", "19{,}1", get_q(all_q, "chuong-3.txt", "5.2", 4)["answer_text"])

    # --- CHƯƠNG 4: POLYMER ---
    c4 = texts["chuong-4.txt"]
    m_pe = molar_mass({"C": 2, "H": 4})
    m_pp = molar_mass({"C": 3, "H": 6})
    m_pvc = molar_mass({"C": 2, "H": 3, "Cl": 1})
    m_ps = molar_mass({"C": 8, "H": 8})
    m_pmma = molar_mass({"C": 5, "H": 8, "O": 2})
    m_buna = molar_mass({"C": 4, "H": 6})
    m_an = molar_mass({"C": 3, "H": 3, "N": 1})
    m_iso = molar_mass({"C": 5, "H": 8})
    m_capron = molar_mass({"C": 6, "H": 11, "N": 1, "O": 1})
    m_nylon66 = molar_mass({"C": 12, "H": 22, "N": 2, "O": 2})

    check_eq("M(PE)", m_pe, 28.0)
    check_eq("M(PP)", m_pp, 42.0)
    check_eq("M(PVC)", m_pvc, 62.5)
    check_eq("M(PS)", m_ps, 104.0)
    check_eq("M(PMMA)", m_pmma, 100.0)
    check_eq("M(buta-1,3-diene)", m_buna, 54.0)
    check_eq("M(acrylonitrile)", m_an, 53.0)
    check_eq("M(isoprene)", m_iso, 68.0)
    check_eq("M(capron)", m_capron, 113.0)
    check_eq("M(nylon-6,6)", m_nylon66, 226.0)

    # VD1 (6.1)
    check_eq("C4 VD1 n(PVC)", 250000 / m_pvc, 4000.0)
    pct_cl = (AR["Cl"] / m_pvc) * 100
    check_eq("C4 VD1 %Cl", pct_cl, 56.8)
    check_in("C4 VD1 %Cl text", "56{,}8", c4)
    check_eq("C4 VD1 M(PE)", 3500 * m_pe, 98000.0)
    check_in("C4 VD1 M(PE) text", "98\\,000", c4)

    # 6.1 Q2: PP n = 168000 / 42
    check_eq("C4 6.1 Q2 n(PP)", 168000 / m_pp, 4000.0)
    check_in("C4 6.1 Q2 opt", "4000", get_q(all_q, "chuong-4.txt", "6.1", 2)["answer_text"])

    # 6.1 Q5: %Cl in PVC
    check_in("C4 6.1 Q5 opt", "56{,}8", get_q(all_q, "chuong-4.txt", "6.1", 5)["answer_text"])

    # VD2 (6.2)
    m_pvc_vd2 = (280 / m_pe) * 0.75 * m_pvc
    check_eq("C4 VD2 m(PVC)", m_pvc_vd2, 468.75)
    check_in("C4 VD2 m(PVC) text", "468{,}75", c4)
    pct_n_2_1 = (1 * AR["N"]) / (2 * m_buna + 1 * m_an) * 100
    check_eq("C4 VD2 %N (2:1)", round(pct_n_2_1, 2), 8.70)
    check_in("C4 VD2 %N text", "8{,}70", c4)

    # 6.2 Q5: 560 kg C2H4 -> PVC, H=75%
    m_pvc_62q5 = (560 / m_pe) * 0.75 * m_pvc
    check_eq("C4 6.2 Q5 m(PVC)", m_pvc_62q5, 937.5)
    check_in("C4 6.2 Q5 opt", "937{,}5", get_q(all_q, "chuong-4.txt", "6.2", 5)["answer_text"])

    # --- CHƯƠNG 5: PIN ĐIỆN VÀ ĐIỆN PHÂN ---
    c5 = texts["chuong-5.txt"]
    e0 = {
        "Mg2+/Mg": -2.36,
        "Al3+/Al": -1.66,
        "Zn2+/Zn": -0.76,
        "Fe2+/Fe": -0.44,
        "Ni2+/Ni": -0.26,
        "H+/H2": 0.00,
        "Cu2+/Cu": 0.34,
        "Fe3+/Fe2+": 0.77,
        "Ag+/Ag": 0.80,
    }

    # VD1 (7.1)
    check_eq("C5 VD1 E°pin(Zn-Cu)", e0["Cu2+/Cu"] - e0["Zn2+/Zn"], 1.10)
    check_in("C5 VD1 E°pin(Zn-Cu) text", "1{,}10", c5)
    check_eq("C5 VD1 E°pin(Fe-Ag)", e0["Ag+/Ag"] - e0["Fe2+/Fe"], 1.24)
    check_in("C5 VD1 E°pin(Fe-Ag) text", "1{,}24", c5)

    # 7.1 Q2: Mg-Cu
    check_eq("C5 7.1 Q2 E°pin(Mg-Cu)", e0["Cu2+/Cu"] - e0["Mg2+/Mg"], 2.70)
    check_in("C5 7.1 Q2 opt", "2{,}70", get_q(all_q, "chuong-5.txt", "7.1", 2)["answer_text"])

    # 7.1 Q4: rule alpha Cu + 2Fe3+ -> Cu2+ + 2Fe2+
    assert e0["Fe3+/Fe2+"] > e0["Cu2+/Cu"], "C5 7.1 Q4: quy tắc alpha sai"
    checks += 1

    # 7.1 Q5: Ni-Ag
    check_eq("C5 7.1 Q5 E°pin(Ni-Ag)", e0["Ag+/Ag"] - e0["Ni2+/Ni"], 1.06)
    check_in("C5 7.1 Q5 opt", "1{,}06", get_q(all_q, "chuong-5.txt", "7.1", 5)["answer_text"])

    # VD2 (7.2): Faraday
    t_a = 32 * 60 + 10
    ne_a = (5 * t_a) / F_CONST
    m_cu_a = (ne_a / 2) * AR["Cu"]
    v_o2_a = (ne_a / 4) * V_MOL_DKC
    check_eq("C5 VD2a t", t_a, 1930)
    check_eq("C5 VD2a ne", ne_a, 0.10)
    check_eq("C5 VD2a m(Cu)", m_cu_a, 3.2)
    check_in("C5 VD2a m(Cu) text", "3{,}2", c5)
    check_eq("C5 VD2a V(O2)", v_o2_a, 0.61975)
    check_in("C5 VD2a V(O2) text", "0{,}62", c5)

    t_b = 19 * 60 + 18
    ne_b = (2.5 * t_b) / F_CONST
    m_ag_b = ne_b * AR["Ag"]
    check_eq("C5 VD2b t", t_b, 1158)
    check_eq("C5 VD2b ne", ne_b, 0.03)
    check_eq("C5 VD2b m(Ag)", m_ag_b, 3.24)
    check_in("C5 VD2b m(Ag) text", "3{,}24", c5)

    # 7.2 Q3: I=2 A, t=965 s -> Cu
    ne_72q3 = (2 * 965) / F_CONST
    m_cu_72q3 = (ne_72q3 / 2) * AR["Cu"]
    check_eq("C5 7.2 Q3 m(Cu)", m_cu_72q3, 0.64)
    check_in("C5 7.2 Q3 opt", "0{,}64", get_q(all_q, "chuong-5.txt", "7.2", 3)["answer_text"])

    # 7.2 Q5: I=1.93 A, t=25 min -> Ag
    ne_72q5 = (1.93 * 25 * 60) / F_CONST
    m_ag_72q5 = ne_72q5 * AR["Ag"]
    check_eq("C5 7.2 Q5 m(Ag)", m_ag_72q5, 3.24)
    check_in("C5 7.2 Q5 opt", "3{,}24", get_q(all_q, "chuong-5.txt", "7.2", 5)["answer_text"])

    # --- CHƯƠNG 6: ĐẠI CƯƠNG VỀ KIM LOẠI ---
    c6 = texts["chuong-6.txt"]
    m_fe2o3 = molar_mass({"Fe": 2, "O": 3})
    m_al2o3 = molar_mass({"Al": 2, "O": 3})
    m_cuo = molar_mass({"Cu": 1, "O": 1})
    check_eq("M(Fe2O3)", m_fe2o3, 160.0)
    check_eq("M(Al2O3)", m_al2o3, 102.0)
    check_eq("M(CuO)", m_cuo, 80.0)

    # VD1 (8.1)
    n_fe_vd1 = 11.2 / AR["Fe"]
    m_cu_vd1 = n_fe_vd1 * AR["Cu"]
    dm_vd1 = m_cu_vd1 - 11.2
    check_eq("C6 VD1 m(Cu)", m_cu_vd1, 12.8)
    check_in("C6 VD1 m(Cu) text", "12{,}8", c6)
    check_eq("C6 VD1 delta_m", dm_vd1, 1.6)
    check_in("C6 VD1 delta_m text", "1{,}6", c6)
    v_h2_vd1 = (5.6 / AR["Fe"]) * V_MOL_DKC
    check_eq("C6 VD1 V(H2)", v_h2_vd1, 2.479)
    check_in("C6 VD1 V(H2) text", "2{,}48", c6)

    # 8.1 Q3: Zn + 0.10 mol CuSO4
    dm_81q3 = 0.10 * (AR["Cu"] - AR["Zn"])
    check_eq("C6 8.1 Q3 delta_m", dm_81q3, -0.1)
    check_in("C6 8.1 Q3 opt", "Giảm $0{,}1\\text{ g}$", get_q(all_q, "chuong-6.txt", "8.1", 3)["answer_text"])

    # 8.1 Q5: 8.1 g Al + H2SO4 loang -> V(H2)
    v_h2_81q5 = 1.5 * (8.1 / AR["Al"]) * V_MOL_DKC
    check_eq("C6 8.1 Q5 V(H2)", v_h2_81q5, 11.1555)
    check_in("C6 8.1 Q5 opt", "11{,}16", get_q(all_q, "chuong-6.txt", "8.1", 5)["answer_text"])

    # VD2 (8.2)
    m_fe_vd2a = 2 * (32.0 / m_fe2o3) * AR["Fe"]
    check_eq("C6 VD2a m(Fe)", m_fe_vd2a, 22.4)
    check_in("C6 VD2a m(Fe) text", "22{,}4", c6)
    m_fe_vd2b = 2 * (16.0 / m_fe2o3) * AR["Fe"]
    m_ran_vd2b = m_fe_vd2b + 10.2
    check_eq("C6 VD2b m(Fe)", m_fe_vd2b, 11.2)
    check_eq("C6 VD2b m(rắn)", m_ran_vd2b, 21.4)
    check_in("C6 VD2b m(rắn) text", "21{,}4", c6)

    # 8.2 Q5: 24.0 g CuO + CO, H=90% -> Cu
    m_cu_82q5 = (24.0 / m_cuo) * 0.90 * AR["Cu"]
    check_eq("C6 8.2 Q5 m(Cu)", m_cu_82q5, 17.28)
    check_in("C6 8.2 Q5 opt", "17{,}28", get_q(all_q, "chuong-6.txt", "8.2", 5)["answer_text"])

    return checks


def main() -> int:
    total_counts: Counter[str] = Counter()
    all_questions: dict[tuple[str, str, int], dict] = {}
    texts: dict[str, str] = {}

    print("Kiểm tra Hóa học 12 Chương 2–6:")
    for fname, (expected_ch, expected_lessons) in EXPECTED_FILES.items():
        path = DATA_DIR / fname
        assert path.exists(), f"Thiếu file: {path}"
        ch_label, lesson_labels, questions = parse_file_structure(path)
        assert ch_label == expected_ch, f"{fname}: nhãn chương sai '{ch_label}' != '{expected_ch}'"
        assert lesson_labels == expected_lessons, (
            f"{fname}: nhãn bài sai {lesson_labels} != {expected_lessons}"
        )

        counts = Counter(q["answer"] for q in questions)
        dist = {k: counts.get(k, 0) for k in "ABCD"}
        assert sorted(dist.values()) == [2, 2, 3, 3], (
            f"{fname}: phân bố A/B/C/D chưa cân bằng 3/3/2/2: {dist}"
        )
        total_counts.update(counts)

        texts[fname] = path.read_text(encoding="utf-8")
        for q in questions:
            all_questions[(fname, q["lesson"], q["num"])] = q

        print(f"  OK {fname}: {ch_label} | bài {lesson_labels} | {len(questions)} câu | {dist}")

    total_dist = {k: total_counts.get(k, 0) for k in "ABCD"}
    assert sum(total_dist.values()) == 50, f"Tổng số câu phải là 50, thấy {sum(total_dist.values())}"
    assert sorted(total_dist.values()) == [12, 12, 13, 13], (
        f"Phân bố toàn đợt chưa cân bằng 13/13/12/12: {total_dist}"
    )

    n_checks = verify_math_and_chemistry(texts, all_questions)
    print(f"Tổng 50 câu | phân bố toàn đợt: {total_dist}")
    print(f"Kiểm độc lập (molar mass, phép tính số, E°pin, Faraday, text match): {n_checks}/{n_checks} ĐẠT.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        sys.exit(1)
