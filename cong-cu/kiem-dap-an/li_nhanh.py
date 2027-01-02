# -*- coding: utf-8 -*-
"""Kiểm tra độc lập toàn bộ khối [CÂU HỎI NHANH] trong du-lieu/vat-li-12/cam-nang.txt.

Chạy: python cong-cu/kiem-dap-an/li_nhanh.py
Thoát mã 0 nếu tất cả kiểm tra đều đạt, thoát mã 1 nếu có bất kì lỗi nào.
"""

from collections import Counter
import math
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
CAM_NANG = ROOT / "du-lieu" / "vat-li-12" / "cam-nang.txt"
MIEN = {"CÁCH DÙNG", "0.1", "5.1", "5.2", "5.3"}
FORBIDDEN_RE = re.compile(
    r"\b(dễ thấy|xem hình|như hình|hình vẽ|hình bên|hình trên|hình dưới)\b",
    re.IGNORECASE,
)


def parse_cam_nang(text: str):
    """Tách danh sách bài học, nhãn mọi mục và các khối [CÂU HỎI NHANH]."""
    lines = text.replace("\r\n", "\n").split("\n")
    all_labels = re.findall(r"^Nhãn:\s*(.+)$", text.replace("\r\n", "\n"), re.M)
    bai_hoc = []
    nhanh_by_bai = {}
    cur_bai = None
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s == "[BÀI HỌC]":
            if i + 1 < len(lines) and lines[i + 1].startswith("Nhãn:"):
                cur_bai = lines[i + 1].split(":", 1)[1].strip()
                bai_hoc.append(cur_bai)
            i += 1
            continue
        if s == "[CHƯƠNG]":
            cur_bai = None
            i += 1
            continue
        if s == "[CÂU HỎI NHANH]":
            i += 1
            block = []
            while i < len(lines) and not re.match(r"^\s*\[[^\]]+\]\s*$", lines[i]):
                block.append(lines[i])
                i += 1
            if cur_bai is None:
                raise ValueError("Gặp [CÂU HỎI NHANH] không thuộc bài học nào.")
            if cur_bai in nhanh_by_bai:
                raise ValueError(f"Bài '{cur_bai}' có nhiều hơn 1 khối [CÂU HỎI NHANH].")
            nhanh_by_bai[cur_bai] = parse_block(cur_bai, block)
            continue
        i += 1
    return all_labels, bai_hoc, nhanh_by_bai


def parse_block(label: str, lines: list[str]):
    """Đọc 5 câu trắc nghiệm từ một khối [CÂU HỎI NHANH]."""
    questions = []
    cur = None
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        m_q = re.match(r"^Câu\s+(\d+)\.\s*(.+)$", line)
        if m_q:
            if cur is not None:
                questions.append(cur)
            cur = {"so": int(m_q.group(1)), "de": m_q.group(2), "opts": {}, "dung": None, "giai": ""}
            continue
        m_opt = re.match(r"^(\*?)([ABCD])\.\s*(.+)$", line)
        if m_opt and cur is not None and not cur["giai"]:
            star, letter, content = m_opt.groups()
            cur["opts"][letter] = content
            if star == "*":
                if cur["dung"] is not None:
                    raise ValueError(f"[{label}] Câu {cur['so']}: có nhiều hơn 1 dấu *.")
                cur["dung"] = letter
            continue
        m_exp = re.match(r"^Lời giải:\s*(.+)$", line)
        if m_exp and cur is not None:
            cur["giai"] = m_exp.group(1)
            continue
        if cur is not None and cur["giai"]:
            cur["giai"] += " " + line
        elif cur is not None:
            cur["de"] += " " + line
    if cur is not None:
        questions.append(cur)
    return questions


def parse_nums(s: str) -> list[float]:
    """Rút mọi giá trị số thực (kể cả dạng a × 10^b và số âm/dấu phẩy VN) từ chuỗi."""
    s = s.replace("\\,", "").replace("\\ ", " ").replace("−", "-").replace("–", "-")
    # Chuẩn hóa dạng khoa học LaTeX: a \times 10^{b} hoặc a \times 10^b
    nums = []
    used = []

    def repl_sci(m):
        mant = float(m.group(1).replace(",", "."))
        exp = int(m.group(2))
        val = mant * (10.0 ** exp)
        nums.append((m.start(), val))
        used.append((m.start(), m.end()))
        return " " * (m.end() - m.start())

    s_clean = re.sub(
        r"([+-]?\d+(?:,\d+)?)\s*\\times\s*10\^\{?([+-]?\d+)\}?",
        repl_sci,
        s,
    )
    # Dạng 10^{b} đứng một mình (ví dụ 10^{-5})
    s_clean = re.sub(
        r"(?<!\d)10\^\{?([+-]?\d+)\}?",
        lambda m: (nums.append((m.start(), 10.0 ** int(m.group(1)))) or " " * (m.end() - m.start())),
        s_clean,
    )
    # Dạng k\pi (ví dụ 40\pi)
    s_clean = re.sub(
        r"([+-]?\d+(?:,\d+)?)\s*\\pi\b",
        lambda m: (nums.append((m.start(), float(m.group(1).replace(",", ".")) * math.pi)) or " " * (m.end() - m.start())),
        s_clean,
    )
    # Số thông thường (loại trừ chỉ số mũ/chỉ số dưới kiểu x_1 hoặc ^2 nếu dính liền)
    for m in re.finditer(r"(?<![A-Za-z_\\^{])([+-]?\d+(?:,\d+)?)(?![A-Za-z_\d}])", s_clean):
        nums.append((m.start(), float(m.group(1).replace(",", "."))))
    nums.sort(key=lambda x: x[0])
    return [v for _, v in nums]


def approx(got: float, exp: float, rel: float = 0.015, abs_tol: float = 1e-12) -> bool:
    return abs(got - exp) <= max(abs_tol, rel * abs(exp))


def check_nums(got_list: list[float], expected: list[tuple[float, float]]):
    """So khớp từng cặp (giá_trị_kỳ_vọng, sai_số_tương_đối) theo thứ tự xuất hiện."""
    if len(got_list) < len(expected):
        return False, f"thiếu số: tìm thấy {got_list}, cần {expected}"
    for i, (exp, rel) in enumerate(expected):
        if not approx(got_list[i], exp, rel=rel, abs_tol=1e-9 if exp == 0 else 1e-15):
            return False, f"vị trí {i}: được {got_list[i]}, tính độc lập ra {exp}"
    return True, ""


def verify_calculations(nhanh_by_bai: dict) -> tuple[int, list[str]]:
    """Tính lại độc lập toàn bộ câu có phép tính/định lượng."""
    def ans(lbl, so):
        q = nhanh_by_bai[lbl][so - 1]
        return q["opts"][q["dung"]], q["de"]

    # Danh sách kiểm: (nhãn, số_câu, danh_sách_giá_trị_tính_độc_lập, kiểm_bổ_sung_chữ)
    # Mỗi phép tính được viết lại hoàn toàn độc lập từ công thức vật lí gốc.
    def num_tests():
        R_gas = 8.31
        k_B = 1.38e-23
        c_light = 3e8
        h_planck = 6.626e-34
        u_mev = 931.5
        m_e = 0.0005486
        c_nuoc = 4200.0
        c_da = 2100.0
        c_al = 880.0
        lam_da_334 = 3.34e5
        lam_da_336 = 3.36e5

        # 1.8 Q3 & Q4 (cân bằng nhiệt)
        q_tan = 0.20 * lam_da_336
        t_18_3 = (1.00 * c_nuoc * 50 - q_tan) / ((0.20 + 1.00) * c_nuoc)
        t_18_4 = (0.90 * 1.00 * c_nuoc * 50 - q_tan) / (0.20 * c_nuoc + 0.90 * 1.00 * c_nuoc)
        # 1.8 Q5 (kiểm tra năng lượng đá -20°C vs nước 10°C)
        assert 0.50 * c_da * 20 > 0.40 * c_nuoc * 10
        # 1.8 Q2
        q_toa_18_2 = 0.50 * c_nuoc * 30
        assert q_toa_18_2 < 0.30 * lam_da_334
        m_tan_18_2 = q_toa_18_2 / lam_da_334

        # 2.6 Q3 & Q4 (Boyle ống thủy ngân)
        p1_26 = 76 + 16
        l2_ngang = 30 * p1_26 / 76
        l2_up = 30 * p1_26 / (76 - 16)
        assert l2_up + 16 < 80

        # 3.10 Q1 (máy phát điện xoay chiều, pi = 3.14 theo đề)
        omega_310 = 2 * math.pi * (1200 / 60)
        e0_310 = (2 * 3.14 * 20) * (200 * 0.20 * 0.010)
        # 3.10 Q3, Q4 (truyền tải điện)
        dp_310 = ((20e6) ** 2 * 10) / ((200e3) ** 2) / 1e6
        h_310 = (20 - dp_310) / 20 * 100

        # 4.2 Q2, Q3
        dm_he = 2 * 1.0073 + 2 * 1.0087 - 4.0015
        w_lk_he = dm_he * u_mev
        w_lkr_he = w_lk_he / 4

        # 4.10 Q1 (beta+ F-18)
        de_f18 = (18.000938 - 17.999160 - 2 * m_e) * u_mev

        return [
            ("0.2", 1, [((20.1 + 20.3 + 20.2) / 3, 0.005), ((abs(20.1 - 20.2) + abs(20.3 - 20.2) + 0.0) / 3, 0.06)]),
            ("0.2", 2, [(0.1 / 2, 0.005)]),
            ("0.2", 3, [(50.0 - 30.0, 0.005), (0.2 + 0.3, 0.005)]),
            ("0.2", 4, [(1.0 + 2 * 2.0 + 1.5, 0.005)]),
            ("1.2", 1, [(35 + 273, 0.001)]),
            ("1.2", 2, [(82 - 37, 0.001)]),
            ("1.2", 3, [((50 - 32) / 1.8, 0.001)]),
            ("1.2", 4, [(1.8 * 25, 0.001)]),
            ("1.3", 2, [(120, 0.001), (-75, 0.001)]),
            ("1.3", 3, [(180, 0.001)]),
            ("1.3", 4, [(abs(90 - 250), 0.001)]),
            ("1.4", 1, [(2.0 * c_al * (75 - 25) / 1e3, 0.005)]),
            ("1.4", 3, [(2.3e6 * 0.40 / 1e3, 0.005)]),
            ("1.4", 4, [(0.80 * 1500 * 140 / 1e3, 0.005)]),
            ("THỰC HÀNH 1 · 1.5", 3, [(20 * 450 / (0.20 * (35 - 25)), 0.005)]),
            ("THỰC HÀNH 2 · 1.6", 3, [(20 * 200 / ((18.0 - 2 * 3.0) * 1e-3), 0.005)]),
            ("THỰC HÀNH 2 · 1.6", 5, [(40 * 1260 / 0.15, 0.005)]),
            ("THỰC HÀNH 3 · 1.7", 2, [(345 * (300 - 100) / ((320 - 290) * 1e-3), 0.005)]),
            ("THỰC HÀNH 3 · 1.7", 5, [(565 * 240 / 2.26e6 * 1e3, 0.005)]),
            ("DẠNG 1 · 1.8", 2, [(0.0, 0.001), (m_tan_18_2, 0.005)]),
            ("DẠNG 1 · 1.8", 3, [(t_18_3, 0.005)]),
            ("DẠNG 1 · 1.8", 4, [(t_18_4, 0.005)]),
            ("DẠNG 2 · 1.9", 1, [(0.90 * 3500 / (c_nuoc * (45 - 20)) * 60, 0.005)]),
            ("DẠNG 2 · 1.9", 3, [((0.1 + 0.1) / (30.0 - 22.0) * 100, 0.005)]),
            ("DẠNG 2 · 1.9", 4, [(4200 * (1.0 + 0.5 + 0.5 + 2.5) / 100, 0.005)]),
            ("2.2", 1, [(1.0 * 24 / 8, 0.005)]),
            ("2.2", 2, [(1.2e5 * 400 / 300, 0.005)]),
            ("2.2", 4, [(6.0 * 350 / 300, 0.005)]),
            ("2.2", 5, [(2.00 * R_gas * 300 / 8.31e-3, 0.005)]),
            ("2.3", 1, [(math.sqrt(32 / 2), 0.005)]),
            ("2.3", 2, [(1.5 * k_B * 300, 0.005)]),
            ("2.3", 3, [(28 / 1000, 0.005)]),
            ("2.3", 4, [(2 / 3 * 2.0e25 * 6.0e-21, 0.005)]),
            ("2.3", 5, [(math.sqrt(4), 0.005)]),
            ("2.4", 1, [(-2.0e5 * (5.0 - 3.0) * 1e-3, 0.005)]),
            ("2.4", 2, [(1.5 * 2.0 * R_gas * (350 - 300), 0.005)]),
            ("2.4", 4, [(800 - 560, 0.005), ((800 - 560) / 800 * 100, 0.005)]),
            ("DẠNG 1 · 2.5", 2, [((1 - 4.5 / 6.0) * 100, 0.005)]),
            ("DẠNG 1 · 2.5", 3, [(1.0 * (1 + 30 * 0.20 / 4.0), 0.005)]),
            ("DẠNG 1 · 2.5", 4, [((1 - 300 / 350) * 100, 0.005)]),
            ("DẠNG 1 · 2.5", 5, [(1.0 * 2 * 330 / 300, 0.005)]),
            ("DẠNG 2 · 2.6", 1, [(76 + 16, 0.005)]),
            ("DẠNG 2 · 2.6", 3, [(l2_ngang, 0.005)]),
            ("DẠNG 2 · 2.6", 4, [(l2_up, 0.005), (l2_up, 0.005), (16, 0.005), (l2_up + 16, 0.005), (80, 0.005)]),
            ("DẠNG 3 · 2.7", 2, [(1.20 * 300 / 400, 0.005)]),
            ("DẠNG 3 · 2.7", 3, [((1.20 - 0.90) * 1000, 0.005)]),
            ("DẠNG 3 · 2.7", 4, [(300 * 1.20 / (1.20 - 20 / 100), 0.005)]),
            ("3.1", 3, [(2e-7 * 5.0 / 0.10, 0.005)]),
            ("3.1", 4, [(4 * 3.14 * 1e-7 * (800 / 0.40) * 2.0, 0.005)]),
            ("3.2", 1, [(0.20 * 4.0 * 0.50, 0.005)]),
            ("3.2", 2, [(0.20 * 4.0 * 0.50 * math.sin(math.radians(30)), 0.005)]),
            ("3.2", 5, [(2.0, 0.005)]),
            ("THỰC HÀNH · 3.3", 2, [(0.10 / (200 * 0.50 * 0.05), 0.005)]),
            ("THỰC HÀNH · 3.3", 3, [(0.049 / 9.8 * 1000, 0.005)]),
            ("THỰC HÀNH · 3.3", 5, [(0.20 / (100 * 0.04), 0.005)]),
            ("3.4", 1, [(50 * 0.40 * 0.02 * math.cos(math.radians(60)), 0.005)]),
            ("3.4", 3, [(abs(0.10 - 0.60) / 0.25, 0.005)]),
            ("3.4", 5, [(0.30 * 0.50 * 4.0, 0.005)]),
            ("3.5", 1, [(4 * math.sqrt(2) / math.sqrt(2), 0.005)]),
            ("3.5", 3, [(750 * 4 / 60, 0.005)]),
            ("3.5", 4, [(2 * 50, 0.005)]),
            ("3.6", 2, [(0.0, 0.001)]),
            ("3.6", 3, [(220 * 100 / 1000, 0.005), (50.0, 0.005)]),
            ("3.6", 4, [(5 ** 2, 0.005)]),
            ("3.7", 4, [(c_light / 1e8, 0.005)]),
            ("DẠNG 1 · 3.8", 1, [(0.40 * 0.20 * 2.5, 0.005), (0.40 * 0.20 * 2.5 / 0.50, 0.005)]),
            ("DẠNG 1 · 3.8", 2, [(0.40 ** 2 * 0.50, 0.005), (0.40 * 0.40 * 0.20, 0.005)]),
            ("DẠNG 2 · 3.9", 2, [(math.cos(math.radians(60)), 0.005)]),
            ("DẠNG 2 · 3.9", 3, [(10.0 / 100, 0.005)]),
            ("DẠNG 2 · 3.9", 4, [(5.0e-5 / (100 * 0.020) * 1e6, 0.005)]),
            ("DẠNG 3 · 3.10", 1, [(omega_310, 0.005), (e0_310, 0.005)]),
            ("DẠNG 3 · 3.10", 2, [(200 * 1.5, 0.005), (1.5, 0.005)]),
            ("DẠNG 3 · 3.10", 3, [(dp_310, 0.005)]),
            ("DẠNG 3 · 3.10", 4, [(h_310, 0.005)]),
            ("4.1", 3, [(92, 0.001), (235 - 92, 0.001)]),
            ("4.1", 5, [((64 / 8) ** (1 / 3), 0.005)]),
            ("4.2", 2, [(dm_he, 0.005)]),
            ("4.2", 3, [(w_lk_he, 0.005), (w_lkr_he, 0.005)]),
            ("4.3", 2, [(4 + 14 - 17, 0.001), (2 + 7 - 8, 0.001)]),
            ("4.3", 3, [(167.6 - 150.0, 0.005)]),
            ("4.3", 4, [(0.0040 * u_mev, 0.005)]),
            ("4.4", 4, [(17.6 / 5, 0.02), ((17.6 / 5) / (200 / 236), 0.05), (200 / 236, 0.02)]),
            ("4.6", 1, [(8.0e20 * (2 ** (-30 / 10)), 0.005)]),
            ("4.6", 2, [(8.0e20 * (1 - 2 ** (-20 / 10)), 0.005)]),
            ("4.6", 4, [(0.693 / 100 * 1.0e15, 0.005)]),
            ("4.6", 5, [(206 / 210 * (2 ** 1 - 1), 0.005)]),
            ("DẠNG 1 · 4.8", 1, [(5.0e-10 * 2.0e22, 0.005)]),
            ("DẠNG 1 · 4.8", 2, [(1.0e13 * 8.0e-13 * 0.05, 0.005)]),
            ("DẠNG 1 · 4.8", 4, [(0.80 * 60, 0.005)]),
            ("DẠNG 1 · 4.8", 5, [(math.exp(-2.0e-9 * 5.0e7) * 100, 0.005)]),
            ("DẠNG 2 · 4.9", 2, [(222 / 226 * 4.87, 0.005)]),
            ("DẠNG 2 · 4.9", 3, [(4.5 + (-1.5), 0.005)]),
            ("DẠNG 3 · 4.10", 1, [(de_f18, 0.01)]),
            ("DẠNG 3 · 4.10", 2, [(700 / 0.35, 0.005)]),
            ("DẠNG 3 · 4.10", 3, [(2 * 5730, 0.005)]),
            ("DẠNG 3 · 4.10", 4, [(400 * (2 ** (-4.0 / 8.0)), 0.005)]),
            ("CHUYÊN ĐỀ 1", 1, [(math.sqrt(30 ** 2 + (70 - 30) ** 2), 0.005)]),
            ("CHUYÊN ĐỀ 1", 2, [(30 / 50, 0.005), ((100 / 50) ** 2 * 30, 0.005)]),
            ("CHUYÊN ĐỀ 1", 4, [(1 / math.sqrt(0.10 * 10e-6), 0.005)]),
            ("CHUYÊN ĐỀ 2", 3, [(math.exp(-0.35 * 2.0) * 100, 0.01)]),
            ("CHUYÊN ĐỀ 3", 1, [(h_planck * c_light / 3.313e-19 * 1e6, 0.005)]),
            ("CHUYÊN ĐỀ 3", 2, [(3.20 - 2.10, 0.005)]),
            ("CHUYÊN ĐỀ 3", 4, [(-1.51 - (-3.40), 0.005)]),
        ]

    errors = []
    verified = 0
    for lbl, so, expected in num_tests():
        chosen, _ = ans(lbl, so)
        got = parse_nums(chosen)
        ok, msg = check_nums(got, expected)
        if not ok:
            errors.append(f"[{lbl}] Câu {so}: đáp án '{chosen}' -> {msg}")
        else:
            verified += 1

    # Kiểm tra thêm các câu định lượng diễn đạt bằng chữ (phân số/tỉ số/so sánh năng lượng)
    word_checks = [
        ("DẠNG 1 · 1.8", 5, "đông đặc", 0.50 * 2100 * 20 > 0.40 * 4200 * 10),
        ("DẠNG 2 · 1.9", 2, "một nửa", (45 - 5) / (45 - 25) == 2.0),
        ("4.2", 4, "gấp đôi", (1 / 12) / (1 / 24) == 2.0),
    ]
    for lbl, so, kw, cond in word_checks:
        chosen, _ = ans(lbl, so)
        if not cond or kw not in chosen.lower():
            errors.append(f"[{lbl}] Câu {so}: kiểm định lượng bằng chữ thất bại (đáp án '{chosen}').")
        else:
            verified += 1

    # Kiểm dấu phản ứng 4.3 Q3 phải là "Tỏa"
    if "tỏa" not in ans("4.3", 3)[0].lower():
        errors.append("[4.3] Câu 3: phải là phản ứng TỎA năng lượng (W_sau > W_trước).")
    # Kiểm dấu tăng giảm 1.3 Q4 phải là "Giảm"
    if "giảm" not in ans("1.3", 4)[0].lower():
        errors.append("[1.3] Câu 4: phải là GIẢM 160 J.")
    # Kiểm tăng thêm 3.3 Q3 phải là "Tăng thêm"
    if "tăng thêm" not in ans("THỰC HÀNH · 3.3", 3)[0].lower():
        errors.append("[THỰC HÀNH · 3.3] Câu 3: cân phải TĂNG THÊM 5,0 g.")
    # Kiểm không tràn 2.6 Q4
    if "không tràn" not in ans("DẠNG 2 · 2.6", 4)[0].lower():
        errors.append("[DẠNG 2 · 2.6] Câu 4: phải là KHÔNG TRÀN.")
    # Kiểm hướng 2.3 Q1: H2 nhanh hơn O2 4 lần
    if "h₂ gấp $4$ lần" not in ans("2.3", 1)[0].lower():
        errors.append("[2.3] Câu 1: v_rms của H2 phải gấp 4 lần O2.")

    return verified, errors


def main() -> int:
    text = CAM_NANG.read_text(encoding="utf-8")
    all_labels, bai_hoc, nhanh_by_bai = parse_cam_nang(text)
    errors = []

    # 1. Đối chiếu mọi dòng Nhãn: với HEAD
    try:
        head_text = subprocess.check_output(
            ["git", "-C", str(ROOT), "show", "HEAD:du-lieu/vat-li-12/cam-nang.txt"],
            stderr=subprocess.STDOUT,
        ).decode("utf-8").replace("\r\n", "\n")
        head_labels = re.findall(r"^Nhãn:\s*(.+)$", head_text, re.M)
        if head_labels != all_labels:
            errors.append(
                f"Nhãn bài cũ bị thay đổi so với HEAD ({len(head_labels)} -> {len(all_labels)})."
            )
    except Exception as exc:
        errors.append(f"Không đối chiếu được nhãn với HEAD: {exc}")

    # 2. Kiểm tra bài học và bài miễn
    expected_with_nhanh = [b for b in bai_hoc if b not in MIEN]
    missing = [b for b in expected_with_nhanh if b not in nhanh_by_bai]
    unexpected = [b for b in nhanh_by_bai if b in MIEN]
    if missing:
        errors.append(f"Bài thiếu [CÂU HỎI NHANH]: {missing}")
    if unexpected:
        errors.append(f"Bài thuộc diện miễn nhưng lại có [CÂU HỎI NHANH]: {unexpected}")

    # 3. Kiểm tra định dạng, đáp án duy nhất, phân bố A/B/C/D, từ cấm, chữ cái trong Lời giải
    dist = Counter()
    total_q = 0
    for lbl, qs in nhanh_by_bai.items():
        if len(qs) != 5:
            errors.append(f"[{lbl}] Có {len(qs)} câu, yêu cầu đúng 5 câu.")
        for idx, q in enumerate(qs, 1):
            total_q += 1
            if q["so"] != idx:
                errors.append(f"[{lbl}] Đánh số sai: gặp Câu {q['so']} ở vị trí {idx}.")
            if sorted(q["opts"].keys()) != ["A", "B", "C", "D"]:
                errors.append(f"[{lbl}] Câu {idx}: thiếu lựa chọn A/B/C/D.")
            if len(set(q["opts"].values())) != 4:
                errors.append(f"[{lbl}] Câu {idx}: có lựa chọn trùng nhau.")
            if q["dung"] not in ("A", "B", "C", "D"):
                errors.append(f"[{lbl}] Câu {idx}: thiếu đáp án đúng đánh dấu *.")
            else:
                dist[q["dung"]] += 1
            if not q["giai"]:
                errors.append(f"[{lbl}] Câu {idx}: thiếu Lời giải.")
            for part in [q["de"], q["giai"], *q["opts"].values()]:
                m_bad = FORBIDDEN_RE.search(part)
                if m_bad:
                    errors.append(f"[{lbl}] Câu {idx}: chứa cụm cấm '{m_bad.group(0)}'.")
            m_letters = re.findall(r"(?:chọn|đáp án|phương án)\s+([ABCD])\b", q["giai"], re.I)
            if m_letters and m_letters[-1].upper() != q["dung"]:
                errors.append(
                    f"[{lbl}] Câu {idx}: Lời giải nhắc đáp án {m_letters[-1]} khác dấu * ({q['dung']})."
                )

    diff = (max(dist.values()) - min(dist.values())) if len(dist) == 4 else 999
    if diff > 2:
        errors.append(f"Phân bố đáp án lệch quá mức (max-min = {diff} > 2): {dict(sorted(dist.items()))}")

    # 4. Kiểm tra trùng câu với de-01..de-10
    def toks(s: str) -> set[str]:
        s = re.sub(
            r"[^a-zàáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ0-9]+",
            " ",
            s.lower(),
        )
        return {w for w in s.split() if len(w) > 1}

    de_stems = []
    for p in sorted((ROOT / "du-lieu" / "vat-li-12" / "de").glob("de-*.txt")):
        txt = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        for m in re.finditer(r"^Câu\s+\d+\.\s*(.+)$", txt, re.M):
            st = re.sub(r"^\[[^\]]+\]\s*", "", m.group(1))
            de_stems.append((p.name, toks(st)))
    for lbl, qs in nhanh_by_bai.items():
        for q in qs:
            tq = toks(q["de"])
            for fn, td in de_stems:
                if tq and td and (len(tq & td) / len(tq | td)) >= 0.65:
                    errors.append(f"[{lbl}] Câu {q['so']}: nghi trùng câu với {fn}.")
                    break

    # 5. Tính lại độc lập các câu tính toán
    n_code, calc_errors = verify_calculations(nhanh_by_bai)
    errors.extend(calc_errors)
    n_read = total_q - n_code

    print(f"Tổng số bài học: {len(bai_hoc)} (thêm câu hỏi nhanh: {len(nhanh_by_bai)}, miễn: {len(MIEN)})")
    print(f"Bài miễn: {sorted(MIEN)}")
    print(f"Tổng số câu hỏi nhanh: {total_q}")
    print(f"Phân bố đáp án A/B/C/D: {dict(sorted(dist.items()))} (chênh max-min = {diff})")
    print(f"Số câu kiểm bằng mã (tính lại độc lập): {n_code}")
    print(f"Số câu kiểm bằng đọc lại (lí thuyết/định tính): {n_read}")

    if errors:
        print(f"PHÁT HIỆN {len(errors)} LỖI:")
        for e in errors:
            print("  -", e)
        return 1
    print("ĐẠT: tất cả kiểm tra đều hợp lệ.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
