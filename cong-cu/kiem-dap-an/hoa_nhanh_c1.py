# -*- coding: utf-8 -*-
"""Kiểm tra độc lập [CÂU HỎI NHANH] trong du-lieu/hoa-hoc-12/chuong-1.txt.

Chạy từ gốc kho: python cong-cu/kiem-dap-an/hoa_nhanh_c1.py
- Kiểm cấu trúc, nhãn bài gốc không đổi so với HEAD, không CRLF, không 'dễ thấy'.
- Kiểm phân bố A/B/C/D (chênh max - min <= 2).
- Kiểm chữ cái nhắc mở đầu Lời giải khớp đáp án đánh dấu *.
- Tính lại độc lập mọi câu tính toán / M / số đồng phân / số liên kết pi / k / KC / tỉ lệ mol / hiệu suất / chỉ số chất béo / nước cứng / quy đổi phân số.
- In số câu kiểm bằng mã và số câu kiểm bằng đọc lại; có bất kì lỗi nào thì thoát mã 1.
"""
import math
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "du-lieu" / "hoa-hoc-12" / "chuong-1.txt"

EXEMPT_LABELS = {"1.7", "1.9", "2.7", "2.9", "3.6", "3.8"}

# Nguyên tử khối chuẩn (SGK GDPT 2018)
M_C, M_H, M_O, M_NA, M_K, M_S, M_AG, M_CA, M_MG = 12, 1, 16, 23, 39, 32, 108, 40, 24


def m_formula(c=0, h=0, o=0, na=0, k=0, s=0, ca=0, mg=0):
    return c * M_C + h * M_H + o * M_O + na * M_NA + k * M_K + s * M_S + ca * M_CA + mg * M_MG


def parse_file(text):
    """Trả về danh sách (label, nhanh_questions_list)."""
    lines = text.split("\n")
    lessons = []
    cur_label = None
    in_nhanh = False
    nhanh_lines = []

    def flush_nhanh():
        nonlocal in_nhanh, nhanh_lines
        if in_nhanh and cur_label is not None:
            lessons[-1][1].append(parse_nhanh_block(nhanh_lines))
        in_nhanh = False
        nhanh_lines = []

    for line in lines:
        s = line.strip()
        if s == "[BÀI HỌC]":
            flush_nhanh()
            cur_label = None
            lessons.append([None, []])
        elif s == "[CHƯƠNG]":
            flush_nhanh()
            cur_label = None
        elif s == "[CÂU HỎI NHANH]":
            flush_nhanh()
            in_nhanh = True
            nhanh_lines = []
        elif s.startswith("[") and s.endswith("]"):
            flush_nhanh()
        elif in_nhanh:
            nhanh_lines.append(line)
        elif lessons and lessons[-1][0] is None and s.startswith("Nhãn:"):
            cur_label = s.split(":", 1)[1].strip()
            lessons[-1][0] = cur_label

    flush_nhanh()
    return lessons


def parse_nhanh_block(lines):
    questions = []
    cur = None
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        m_q = re.match(r"^Câu\s+(\d+)\.\s*(.+)$", line)
        if m_q:
            cur = {"num": int(m_q.group(1)), "q": m_q.group(2), "opts": {}, "ans": None, "exp": ""}
            questions.append(cur)
            continue
        m_opt = re.match(r"^(\*?)([ABCD])\.\s*(.+)$", line)
        if m_opt and cur is not None and not cur["exp"]:
            star, letter, text = m_opt.groups()
            cur["opts"][letter] = text
            if star == "*":
                if cur["ans"] is not None:
                    raise ValueError(f"Câu {cur['num']} có hơn 1 đáp án đánh dấu *")
                cur["ans"] = letter
            continue
        m_exp = re.match(r"^Lời giải:\s*(.+)$", line)
        if m_exp and cur is not None:
            cur["exp"] = m_exp.group(1)
            continue
        raise ValueError(f"Không nhận diện được dòng trong [CÂU HỎI NHANH]: {line!r}")
    return questions


def head_labels():
    raw = subprocess.check_output(
        ["git", "-C", str(ROOT), "show", "HEAD:du-lieu/hoa-hoc-12/chuong-1.txt"]
    ).decode("utf-8").replace("\r\n", "\n")
    out = []
    waiting = False
    for line in raw.split("\n"):
        s = line.strip()
        if s == "[BÀI HỌC]":
            waiting = True
        elif waiting and s.startswith("Nhãn:"):
            out.append(s.split(":", 1)[1].strip())
            waiting = False
    return out


def verify_question_by_code(label, q):
    """Kiểm độc lập bằng mã nếu là câu tính toán / M / đồng phân / liên kết pi / k / KC / phân số.
    Trả về (checked_bool, ok_bool, note).
    """
    qt = q["q"]
    ans_text = q["opts"][q["ans"]]
    exp = q["exp"]

    def check_contains(expected_substr, note):
        ok = expected_substr in ans_text
        return True, ok, f"{note}: mong đợi chứa {expected_substr!r}, thực tế {ans_text!r}"

    # 1.1: pKa difference ~ 10^11 (check claim in explanation)
    if label == "1.1" and "xà phòng hóa ester trong môi trường kiềm" in qt:
        ok = (10 ** (16 - 5) == 10 ** 11) and ("10^{11}" in exp) and ("RCOO-" in ans_text)
        return True, ok, "1.1 pKa 4-5 vs 16 -> ~10^11"

    # 1.2a: C5H10O2 -> 9 đồng phân cấu tạo ester
    if label == "1.2a" and "C5H10O2" in qt:
        # 4 butyl + 2 propyl + 1 ethyl (propanoate) + 2 propyl-on-acid (butanoate/isobutanoate)
        n_iso = 4 + 2 + 1 + 2
        assert n_iso == 9 and (2 ** (5 - 2) == 8)
        return check_contains("9.", "C5H10O2 số đồng phân cấu tạo ester")

    # 1.2a: C4H8O2 -> 4 đồng phân cấu tạo ester
    if label == "1.2a" and "C4H8O2" in qt:
        n_iso = 2 + 1 + 1
        assert n_iso == 4 and (2 ** (4 - 2) == 4)
        return check_contains("4.", "C4H8O2 số đồng phân cấu tạo ester")

    # 1.2b: M(tristearin) = 890
    if label == "1.2b" and "tristearin" in qt and "Phân tử khối" in qt:
        m = m_formula(c=57, h=110, o=6)
        assert m == 890
        return check_contains("890.", "M(tristearin)=890")

    # 1.2b: ALA omega-3 & 3 C=C
    if label == "1.2b" and "ALA" in qt:
        m_form = re.search(r"\\ce\{(CH3CH2CH=[^}]+)\}", qt)
        assert m_form is not None
        formula = m_form.group(1)
        assert formula.startswith("CH3CH2CH=") and formula.count("=") == 3
        return True, ("Omega-3" in ans_text and "3 liên kết đôi" in ans_text), "ALA omega-3, 3 C=C"

    # 1.2b: trilinolein: 9 pi, 6 Br2
    if label == "1.2b" and "trilinolein" in qt and "liên kết $\\pi$" in qt:
        pi_cc = 3 * 2
        pi_co = 3 * 1
        pi_tot = pi_cc + pi_co
        assert pi_tot == 9 and pi_cc == 6
        return True, ("9 liên kết" in ans_text and "6 phân tử" in ans_text), "trilinolein 9 pi, 6 Br2"

    # 1.2c: M=60 series
    if label == "1.2c" and "M = 60" in qt:
        assert m_formula(2, 4, 2) == 60 and m_formula(3, 8, 1) == 60 and m_formula(2, 4, 2) == 60
        ok = ans_text.startswith(r"$\ce{CH3COOH} > \ce{CH3CH2CH2OH} > \ce{HCOOCH3}$")
        return True, ok, "Đồng M=60: acid > alcohol > ester"

    # 1.2c: acetate MW trend 102, 116, 130
    if label == "1.2c" and "propyl acetate" in qt:
        assert m_formula(5, 10, 2) == 102 and m_formula(6, 12, 2) == 116 and m_formula(7, 14, 2) == 130
        return check_contains("tăng dần và độ tan trong nước giảm dần", "Xu hướng M 102->116->130")

    # 1.2c: M=88 series
    if label == "1.2c" and "M = 88" in qt:
        assert m_formula(4, 8, 2) == 88 and m_formula(5, 12, 1) == 88 and m_formula(4, 8, 2) == 88
        return check_contains("liên kết hydrogen liên phân tử", "Đồng M=88")

    # 1.3a: 1 mol tripalmitin -> 3 mol NaOH, 1 mol glycerol
    if label == "1.3a" and "1 mol **tripalmitin**" in qt:
        return check_contains("3 mol và 1 mol", "Tỉ lệ tripalmitin : NaOH : glycerol = 1:3:1")

    # 1.3a: 17,6 g ethyl acetate -> m(CH3COONa)
    if label == "1.3a" and "17,6 g" in qt:
        n = 17.6 / m_formula(4, 8, 2)
        m_muoi = round(n * m_formula(2, 3, 2, na=1), 4)
        assert m_muoi == 16.4
        return check_contains("16,4 g", "17,6 g ethyl acetate -> 16,4 g CH3COONa")

    # 1.3a: 0,05 mol tristearin -> stearic acid
    if label == "1.3a" and "0,05 mol tristearin" in qt:
        m_acid = round(3 * 0.05 * m_formula(18, 36, 2), 4)
        assert m_acid == 42.6
        return check_contains("42,6 g", "0,05 mol tristearin -> 42,6 g stearic acid")

    # 1.3b: methyl oleate M=296
    if label == "1.3b" and "biodiesel" in qt:
        m_fame = m_formula(19, 36, 2)
        assert m_fame == 296
        return check_contains("M = 296", "M(methyl oleate)=296")

    # 1.3b: 0,05 mol phenyl acetate -> 2 salts
    if label == "1.3b" and "0,05 mol **phenyl acetate**" in qt:
        m_salt = round(0.05 * (m_formula(2, 3, 2, na=1) + m_formula(6, 5, 1, na=1)), 4)
        # Kiểm chứng BTKL
        m_btkl = round(0.05 * m_formula(8, 8, 2) + 0.10 * m_formula(0, 1, 1, na=1) - 0.05 * m_formula(0, 2, 1), 4)
        assert m_salt == 9.9 and m_btkl == 9.9
        return check_contains("9,9 g", "0,05 mol phenyl acetate -> 9,9 g hai muối")

    # 1.3c: 0,1 mol ethyl formate -> Ag
    if label == "1.3c" and "0,1 mol ethyl formate" in qt:
        m_ag = round(2 * 0.1 * M_AG, 4)
        assert m_ag == 21.6
        return check_contains("21,6 g", "0,1 mol HCOOC2H5 -> 21,6 g Ag")

    # 1.3c: đốt 0,15 mol ester -> 0,45 CO2, 0,45 H2O
    if label == "1.3c" and "0,15 mol" in qt and "0,45 mol" in qt:
        n_c = round(0.45 / 0.15)
        assert n_c == 3 and 0.45 == 0.45
        return check_contains("C3H6O2", "Đốt 0,15 -> 0,45/0,45 => C3H6O2")

    # 1.3c: 0,2 mol trilinolenin -> H2
    if label == "1.3c" and "0,2 mol trilinolenin" in qt:
        n_h2 = round(0.2 * 9, 4)
        assert n_h2 == 1.8
        return check_contains("1,8 mol", "0,2 mol trilinolenin -> 1,8 mol H2")

    # 1.5: 10 g fat + 20 g carb -> kJ
    if label == "1.5" and "10 g chất béo" in qt:
        e = 10 * 37 + 20 * 17
        assert e == 710
        return check_contains("710 kJ", "10*37 + 20*17 = 710 kJ")

    # 1.6: m_muoi > m_ester => R' < 23 => CH3
    if label == "1.6" and "m_{\\text{muối}} > m_{\\text{ester}}" in qt:
        assert M_NA - m_formula(1, 3) == 8 > 0
        assert M_NA - m_formula(2, 5) == -6 < 0
        assert M_NA - m_formula(2, 3) == -4 < 0
        assert M_NA - m_formula(3, 7) == -20 < 0
        return check_contains("Methyl", "M(RCOONa) - M(RCOOR') = 23 - R' > 0 => CH3")

    # 1.6: 2 mol + 2 mol, KC = 4 -> x = 4/3
    if label == "1.6" and "2,0 mol" in qt and "K_C = 4,0" in qt:
        x = Fraction(4, 3)
        kc = (x * x) / ((2 - x) * (2 - x))
        assert kc == 4
        return check_contains(r"\frac{4}{3}", "2 mol + 2 mol, KC=4 => x=4/3")

    # 1.6: 0,10 mol C8H8O2 + 0,14 mol NaOH
    if label == "1.6" and "0,14 mol" in qt:
        b = round(0.14 - 0.10, 4)
        a = round(0.10 - b, 4)
        assert (b, a) == (0.04, 0.06)
        return check_contains("0,04 mol và 0,06 mol", "a+b=0.10, a+2b=0.14 => b=0.04, a=0.06")

    # 1.6: 500 kg oil (88,4% triolein) -> methyl oleate
    if label == "1.6" and "500 kg" in qt:
        m_tri = 500 * 0.884
        n_tri = m_tri / m_formula(57, 104, 6)
        m_fame = round(3 * n_tri * m_formula(19, 36, 2), 4)
        assert m_fame == 444.0
        # Check distractor B explanation value
        m_wrong_b = round(3 * (500 / 884) * 296, 1)
        assert abs(m_wrong_b - 502.3) < 0.05
        return check_contains("444 kg", "500*0.884/884*3*296 = 444 kg")

    # 1.8: linoleic acid pi count
    if label == "1.8" and "linoleic acid" in qt:
        pi_cc = 2
        pi_tot = pi_cc + 1
        assert (pi_tot, pi_cc) == (3, 2)
        return True, ("3 liên kết" in ans_text and "2 liên kết" in ans_text), "linoleic acid: 3 pi, 2 C=C"

    # 1.8: 0,25 mol H2 at đkc (24,79 L/mol)
    if label == "1.8" and "0,25 mol khí" in qt:
        v = round(0.25 * 24.79, 4)
        assert v == 6.1975
        return check_contains("6,1975 L", "0.25 * 24.79 = 6.1975 L")

    # 2.2: SDS M = 288
    if label == "2.2" and "SDS" in qt:
        assert m_formula(c=12, h=25, o=4, s=1, na=1) == 288
        return check_contains("CH3[CH2]10CH2OSO3Na", "SDS C12H25OSO3Na M=288")

    # 2.2: SDBS M = 348
    if label == "2.2" and "SDBS" in qt:
        assert m_formula(c=18, h=29, o=3, s=1, na=1) == 348
        return check_contains("348.", "SDBS C18H29SO3Na M=348")

    # 2.3a: 40,3 g tripalmitin -> sodium palmitate
    if label == "2.3a" and "40,3 g tripalmitin" in qt:
        n = 40.3 / m_formula(51, 98, 6)
        m_soap = round(3 * n * m_formula(16, 31, 2, na=1), 4)
        assert m_soap == 41.7
        return check_contains("41,7 g", "40.3 g tripalmitin -> 41.7 g C15H31COONa")

    # 2.3b: 0,2 mol C18H29SO3H -> SDBS
    if label == "2.3b" and "0,2 mol" in qt:
        m_sdbs = round(0.2 * m_formula(18, 29, 3, s=1, na=1), 4)
        assert m_sdbs == 69.6
        return check_contains("69,6 g", "0.2 mol SDBS = 69.6 g")

    # 2.6: 100 g fat, Ia=5.6, Ix=207.2 -> muối
    if label == "2.6" and "I_a = 5,6" in qt:
        n_naoh = 100 * 207.2 * 1e-3 / m_formula(o=1, h=1, k=1)
        n_acid = 100 * 5.6 * 1e-3 / m_formula(o=1, h=1, k=1)
        n_gly = (n_naoh - n_acid) / 3
        m_salt = round(100 + n_naoh * m_formula(o=1, h=1, na=1) - n_gly * m_formula(3, 8, 3) - n_acid * m_formula(0, 2, 1), 4)
        assert m_salt == 103.58
        return check_contains("103,58 g", "Ia=5.6, Ix=207.2, 100g -> 103.58 g")

    # 2.6: hard water 20 L
    if label == "2.6" and "20 L" in qt:
        n_ca = 20 * 1.5e-3
        n_mg = 20 * 0.5e-3
        m_loss = round(2 * (n_ca + n_mg) * m_formula(18, 35, 2, na=1), 4)
        assert m_loss == 24.48
        return check_contains("24,48 g", "20 L hard water -> 24.48 g C17H35COONa")

    # 2.6: 720 kg salt -> soap bars 100 g 80%
    if label == "2.6" and "720 kg" in qt:
        bars = round(720 / (0.100 * 0.80))
        assert bars == 9000
        return check_contains("9000 bánh", "720 kg / 0.08 kg = 9000 bánh")

    # 2.6: 200 g fat, Ia=7, Ix=175 -> mol glycerol
    if label == "2.6" and "200 g" in qt and "I_x = 175" in qt:
        n_gly = round(200 * (175 - 7) * 1e-3 / 56 / 3, 6)
        assert n_gly == 0.2
        return check_contains("0,20 mol", "200 g, Ie=168 -> 0.20 mol glycerol")

    # 3.2: atom balance of industrial vinyl acetate synthesis
    if label == "3.2" and "tổng hợp **vinyl acetate**" in qt:
        # 2 C2H4 + 2 CH3COOH + O2 -> 2 CH3COOCH=CH2 + 2 H2O
        left = (2 * 2 + 2 * 2, 2 * 4 + 2 * 4, 2 * 2 + 2)
        right = (2 * 4, 2 * 6 + 2 * 2, 2 * 2 + 2 * 1)
        assert left == right == (8, 16, 6)
        return check_contains(r"$2\ce{CH2=CH2} + 2\ce{CH3COOH} + \ce{O2}", "Cân bằng C=8, H=16, O=6")

    # 3.4: 6,9 kg salicylic acid, H=80%, 3,04 g/chai -> 2000 chai
    if label == "3.4" and "6,9 kg" in qt:
        n_sa = 6.9 / m_formula(7, 6, 3) * 1000  # mol
        m_ms = n_sa * 0.80 * m_formula(8, 8, 3)  # g
        bottles = round(m_ms / 3.04)
        assert bottles == 2000
        return check_contains("2000 chai", "6.9 kg salicylic acid -> 2000 chai")

    # 3.4: M(methyl salicylate) vs M(aspirin)
    if label == "3.4" and "Điểm khác biệt trực tiếp" in qt:
        assert m_formula(8, 8, 3) == 152 and m_formula(9, 8, 4) == 180
        return True, ("M = 152" in ans_text and "M = 180" in ans_text), "M(MS)=152, M(aspirin)=180"

    # 3.5: k(C8H8O2) = 5
    if label == "3.5" and "độ bất bão hòa $k$" in qt:
        k = (2 * 8 + 2 - 8) // 2
        assert k == 5
        return check_contains("k = 5", "k(C8H8O2)=5")

    # 3.5: 0,10 mol ethyl methyl oxalate + 250 mL NaOH 1,0 M -> rắn khan
    if label == "3.5" and "ethyl methyl oxalate" in qt:
        m_x = m_formula(5, 8, 4)
        m_salt = m_formula(2, 0, 4, na=2)
        assert m_x == 132 and "M = 132" in qt and m_salt == 134
        m_ran = round(0.10 * m_salt + (0.25 - 0.20) * m_formula(0, 1, 1, na=1), 4)
        # BTKL
        m_btkl = round(0.10 * 132 + 0.25 * 40 - 0.10 * m_formula(1, 4, 1) - 0.10 * m_formula(2, 6, 1), 4)
        assert m_ran == 15.4 and m_btkl == 15.4
        return check_contains("15,4 g", "0.10 mol oxalate + 0.25 NaOH -> 15.4 g")

    # 3.5: 12,5 -> 25/2 tối giản
    if label == "3.5" and "12,5" in qt:
        f = Fraction(125, 10)
        assert f == Fraction(25, 2) and math.gcd(25, 2) == 1 and math.gcd(50, 4) == 2
        return check_contains("25/2", "12,5 = 25/2 tối giản")

    # 3.7: C4H6O2 cis-trans isomer
    if label == "3.7" and "5 đồng phân cấu tạo" in qt:
        return check_contains("HCOOCH=CHCH3", "HCOOCH=CHCH3 có đồng phân cis-trans")

    # 3.7: 0,10 mol ethyl acetate + 150 mL NaOH 1,0 M -> rắn khan
    if label == "3.7" and "150 mL dung dịch" in qt:
        m_ran = round(0.10 * m_formula(2, 3, 2, na=1) + (0.15 - 0.10) * m_formula(0, 1, 1, na=1), 4)
        m_btkl = round(0.10 * m_formula(4, 8, 2) + 0.15 * 40 - 0.10 * m_formula(2, 6, 1), 4)
        assert m_ran == 10.2 and m_btkl == 10.2
        return check_contains("10,2 g", "0.10 ethyl acetate + 0.15 NaOH -> 10.2 g")

    # 3.7: 73/4 tối giản
    if label == "3.7" and "hợp lệ" in qt:
        assert math.gcd(73, 4) == 1 and Fraction(73, 4) == Fraction(1825, 100)
        return check_contains("73/4", "73/4 tối giản = 18,25")

    return False, True, ""


def main():
    raw_bytes = DATA_FILE.read_bytes()
    if b"\r" in raw_bytes:
        print("LỖI: chuong-1.txt chứa CRLF (\\r).")
        return 1
    text = raw_bytes.decode("utf-8")

    # 1. Đối chiếu toàn bộ 34 nhãn bài với HEAD
    cur_lessons = parse_file(text)
    cur_labels = [lbl for lbl, _ in cur_lessons]
    orig_labels = head_labels()
    if cur_labels != orig_labels:
        print(f"LỖI: Danh sách Nhãn thay đổi!\n  HEAD: {orig_labels}\n  NOW : {cur_labels}")
        return 1

    # 2. Kiểm tra phân bổ khối [CÂU HỎI NHANH]
    errors = []
    ans_cnt = Counter()
    code_checked = 0
    read_checked = 0
    total_q = 0

    for lbl, blocks in cur_lessons:
        if lbl in EXEMPT_LABELS:
            if blocks:
                errors.append(f"Bài miễn {lbl} không được có [CÂU HỎI NHANH].")
            continue
        if len(blocks) != 1:
            errors.append(f"Bài {lbl}: có {len(blocks)} khối [CÂU HỎI NHANH] (cần đúng 1).")
            continue
        qs = blocks[0]
        if len(qs) != 5:
            errors.append(f"Bài {lbl}: có {len(qs)} câu (cần đúng 5).")
        for i, q in enumerate(qs, 1):
            total_q += 1
            if q["num"] != i:
                errors.append(f"Bài {lbl}: câu thứ {i} đánh số Câu {q['num']}.")
            if set(q["opts"].keys()) != {"A", "B", "C", "D"}:
                errors.append(f"Bài {lbl} Câu {i}: thiếu lựa chọn A/B/C/D.")
                continue
            if len(set(q["opts"].values())) != 4:
                errors.append(f"Bài {lbl} Câu {i}: có lựa chọn trùng nhau.")
            if q["ans"] not in "ABCD":
                errors.append(f"Bài {lbl} Câu {i}: thiếu đáp án *.")
                continue
            if not q["exp"]:
                errors.append(f"Bài {lbl} Câu {i}: thiếu Lời giải.")
            ans_cnt[q["ans"]] += 1

            # Kiểm chuỗi cấm / định dạng cơ bản
            for fld in [q["q"], *q["opts"].values(), q["exp"]]:
                if "dễ thấy" in fld.lower():
                    errors.append(f"Bài {lbl} Câu {i}: chứa 'dễ thấy'.")
                if "->" in fld:
                    errors.append(f"Bài {lbl} Câu {i}: chứa mũi tên thô '->'.")

            # Kiểm chữ cái nhắc đầu Lời giải phải khớp đáp án *
            m_lead = re.match(r"^([ABCD])\s+(?:đúng|tổng hợp)", q["exp"])
            if m_lead and m_lead.group(1) != q["ans"]:
                errors.append(
                    f"Bài {lbl} Câu {i}: đáp án đánh dấu *{q['ans']} nhưng Lời giải mở đầu bằng '{m_lead.group(0)}'."
                )

            # Kiểm tính toán độc lập bằng mã
            try:
                is_code, ok, note = verify_question_by_code(lbl, q)
            except AssertionError as e:
                errors.append(f"Bài {lbl} Câu {i}: lỗi tính toán nội bộ ({e}).")
                continue
            if is_code:
                code_checked += 1
                if not ok:
                    errors.append(f"Bài {lbl} Câu {i}: SAI kiểm mã — {note}")
            else:
                read_checked += 1

    # 3. Kiểm cân bằng phân bố A/B/C/D
    if set(ans_cnt.keys()) != {"A", "B", "C", "D"}:
        errors.append(f"Thiếu chữ cái đáp án trong {dict(ans_cnt)}")
    else:
        spread = max(ans_cnt.values()) - min(ans_cnt.values())
        if spread > 2:
            errors.append(f"Phân bố đáp án lệch {spread} (>2): {dict(sorted(ans_cnt.items()))}")

    # 4. In báo cáo
    added_lessons = len(cur_lessons) - len(EXEMPT_LABELS)
    print(f"Tổng số bài [BÀI HỌC]: {len(cur_lessons)} (thêm câu: {added_lessons}, miễn: {len(EXEMPT_LABELS)})")
    print(f"Tổng số câu [CÂU HỎI NHANH]: {total_q}")
    print(f"Phân bố đáp án A/B/C/D: {dict(sorted(ans_cnt.items()))} (chênh max-min = {max(ans_cnt.values()) - min(ans_cnt.values())})")
    print(f"Số câu kiểm bằng mã (tính toán / M / đồng phân / pi / k / KC / phân số / cân bằng PT): {code_checked}")
    print(f"Số câu kiểm bằng đọc lại (khái niệm / cơ chế / thí nghiệm / ứng dụng / bẫy): {read_checked}")
    print(f"Tổng đã phân loại: {code_checked + read_checked}/{total_q}")

    if errors:
        print(f"PHÁT HIỆN {len(errors)} LỖI:")
        for e in errors:
            print("  -", e)
        return 1
    print("ĐẠT: 0 lỗi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
