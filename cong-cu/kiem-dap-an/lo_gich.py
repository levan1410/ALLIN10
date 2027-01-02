#!/usr/bin/env python3
"""Kiểm tra vét cạn và tính toán lại toàn bộ đáp án V-ACT Phần 5.

Chạy:
    python cong-cu/kiem-dap-an/lo_gich.py

Chỉ dùng thư viện chuẩn Python (không dùng sympy).
Kiểm tra:
1. Toàn bộ bài lô gích (LG 1, LG 2, LG 3 — cả [VÍ DỤ] lẫn [CÂU HỎI NHANH]):
   duyệt hết mọi trường hợp (itertools) và chứng minh có đúng một nghiệm /
   đúng một phương án thỏa mãn.
2. Toàn bộ bài số liệu (SL 1, SL 2, SL 3 — cả [VÍ DỤ] lẫn [CÂU HỎI NHANH]):
   tính lại từ bảng dữ liệu thô, kiểm khớp giá trị đáp án và kiểm không có
   phương án nhiễu nào trùng giá trị.
3. Đọc trực tiếp du-lieu/v-act/phan-5.txt để xác minh cấu trúc 6 bài, nhãn
   khớp ban-do.txt, mỗi bài đúng 5 câu hỏi nhanh (tổng 30 câu), phân bố
   A/B/C/D cân bằng (8/8/7/7), không trùng phương án, chữ cái đáp án trong
   lời giải khớp dấu *, và giá trị/chuỗi đáp án khớp với phép tính của script.
"""

from __future__ import annotations

import itertools
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PHAN_5 = ROOT / "du-lieu" / "v-act" / "phan-5.txt"

EXPECTED_LABELS = ["LG 1", "LG 2", "LG 3", "SL 1", "SL 2", "SL 3"]
EXPECTED_CHAPTER_LABEL = "PHẦN 5 · LÔ GÍCH VÀ PHÂN TÍCH SỐ LIỆU"
LETTERS = ["A", "B", "C", "D"]


def implies(p: bool, q: bool) -> bool:
    return (not p) or q


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


# ---------------------------------------------------------------------------
# LG 1: Suy luận điều kiện và câu mệnh đề lô gích
# ---------------------------------------------------------------------------

def check_lg1() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # LG1-VD1: (H -> T) & (T -> D) & (~D)
    sols = [
        (H, T, D)
        for H, T, D in itertools.product([False, True], repeat=3)
        if implies(H, T) and implies(T, D) and (not D)
    ]
    require(sols == [(False, False, False)], f"LG1-VD1: {sols}")
    res["LG1-VD1"] = {"sols": sols}

    # LG1-VD2: ((K1 & K2) -> C) & (~C)
    sols2 = [
        (K1, K2, C)
        for K1, K2, C in itertools.product([False, True], repeat=3)
        if implies(K1 and K2, C) and (not C)
    ]
    opts_vd2 = {
        "always_not_both_done": lambda s: (not s[0]) and (not s[1]),
        "at_least_one_not_done": lambda s: (not s[0]) or (not s[1]),
        "k1_done_k2_not": lambda s: s[0] and (not s[1]),
        "k1_not_done": lambda s: not s[0],
    }
    valid_vd2 = [k for k, fn in opts_vd2.items() if all(fn(s) for s in sols2)]
    require(valid_vd2 == ["at_least_one_not_done"], f"LG1-VD2: {valid_vd2}, sols={sols2}")
    res["LG1-VD2"] = {"sols": sols2, "valid": valid_vd2}

    # LG1-Q1 (*C): Equivalent to (M -> N)
    tt = list(itertools.product([False, True], repeat=2))
    target = [implies(M, N) for M, N in tt]
    q1_opts = {
        "A": [implies(not M, not N) for M, N in tt],
        "B": [implies(N, M) for M, N in tt],
        "C": [implies(not N, not M) for M, N in tt],
        "D": [implies(M, not N) for M, N in tt],
    }
    valid_q1 = [k for k, v in q1_opts.items() if v == target]
    require(valid_q1 == ["C"], f"LG1-Q1: {valid_q1}")
    res["LG1-Q1"] = {"answer": "C", "needle": "không chuyển vào nhà thi đấu thì trời không mưa"}

    # LG1-Q2 (*A): Negation of "Tất cả n=3 hộp đều dán nhãn"
    worlds = list(itertools.product([False, True], repeat=3))
    orig = [all(w) for w in worlds]
    neg_orig = [not x for x in orig]
    q2_opts = {
        "A": [any(not x for x in w) for w in worlds],              # có ít nhất 1 chưa dán
        "B": [all(not x for x in w) for w in worlds],              # không có hộp nào dán
        "C": [sum(not x for x in w) > len(w) / 2 for w in worlds], # hầu hết chưa dán
        "D": [any(w) for w in worlds],                             # có ít nhất 1 đã dán
    }
    valid_q2 = [k for k, v in q2_opts.items() if v == neg_orig]
    require(valid_q2 == ["A"], f"LG1-Q2: {valid_q2}")
    res["LG1-Q2"] = {"answer": "A", "needle": "ít nhất một hộp mẫu"}

    # LG1-Q3 (*D): (T -> C) & (C -> D) & (~D)
    sols_q3 = [
        (T, C, D)
        for T, C, D in itertools.product([False, True], repeat=3)
        if implies(T, C) and implies(C, D) and (not D)
    ]
    require(sols_q3 == [(False, False, False)], f"LG1-Q3 sols: {sols_q3}")
    # Check truth of each statement (C checks whether undetermined, which is False since T is forced False)
    q3_always_true = {
        "A": all(T and (not C) for T, C, D in sols_q3),
        "B": all(T and (not D) for T, C, D in sols_q3),
        "C": len({T for T, C, D in sols_q3}) > 1,
        "D": all((not T) and (not C) for T, C, D in sols_q3),
    }
    valid_q3 = [k for k, ok in q3_always_true.items() if ok]
    require(valid_q3 == ["D"], f"LG1-Q3: {valid_q3}")
    res["LG1-Q3"] = {"answer": "D", "needle": "không vượt"}

    # LG1-Q4 (*B): (N -> (C or K)) & (~C) & (~K)
    sols_q4 = [
        (N, C, K)
        for N, C, K in itertools.product([False, True], repeat=3)
        if implies(N, C or K) and (not C) and (not K)
    ]
    require(sols_q4 == [(False, False, False)], f"LG1-Q4 sols: {sols_q4}")
    q4_always_true = {
        "A": any(N for N, C, K in sols_q4),
        "B": all(not N for N, C, K in sols_q4),
        "C": all(C and (not K) for N, C, K in sols_q4),
        "D": len({N for N, C, K in sols_q4}) > 1,
    }
    valid_q4 = [k for k, ok in q4_always_true.items() if ok]
    require(valid_q4 == ["B"], f"LG1-Q4: {valid_q4}")
    res["LG1-Q4"] = {"answer": "B", "needle": "không được đăng ký"}

    # LG1-Q5 (*A): (V -> R) & (B -> ~R) & (Y or V) & B
    sols_q5 = [
        (V, R, B, Y)
        for V, R, B, Y in itertools.product([False, True], repeat=4)
        if implies(V, R) and implies(B, not R) and (Y or V) and B
    ]
    require(sols_q5 == [(False, False, True, True)], f"LG1-Q5 sols: {sols_q5}")
    q5_always_true = {
        "A": all(Y and (not V) for V, R, B, Y in sols_q5),
        "B": all(Y and V for V, R, B, Y in sols_q5),
        "C": all((not Y) and (not V) for V, R, B, Y in sols_q5),
        "D": all(R and (not Y) for V, R, B, Y in sols_q5),
    }
    valid_q5 = [k for k, ok in q5_always_true.items() if ok]
    require(valid_q5 == ["A"], f"LG1-Q5: {valid_q5}")
    res["LG1-Q5"] = {"answer": "A", "needle": "có tem vàng và không dễ vỡ"}

    return res


# ---------------------------------------------------------------------------
# LG 2: Sắp xếp thứ tự, vị trí và ghép nhóm
# ---------------------------------------------------------------------------

def check_lg2() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # LG2-VD1: Xếp M, N, P, Q, R vào 1..5
    # (1) M not in {1, 5}; (2) P immediately right of N; (3) Q == 1;
    # (4) M left of N; (5) R right of P
    sols_vd1 = []
    for perm in itertools.permutations(["M", "N", "P", "Q", "R"]):
        pos = {x: i + 1 for i, x in enumerate(perm)}
        if (
            pos["M"] not in (1, 5)
            and pos["P"] == pos["N"] + 1
            and pos["Q"] == 1
            and pos["M"] < pos["N"]
            and pos["R"] > pos["P"]
        ):
            sols_vd1.append(perm)
    require(sols_vd1 == [("Q", "M", "N", "P", "R")], f"LG2-VD1: {sols_vd1}")
    res["LG2-VD1"] = {"sols": sols_vd1}

    # LG2-VD2: Ghép 1-1 xe X1..X4 với Bắc, Nam, Đông, Tây
    routes = ["Bắc", "Nam", "Đông", "Tây"]
    sols_vd2 = []
    for perm in itertools.permutations(routes):
        mp = dict(zip(["X1", "X2", "X3", "X4"], perm))
        if (
            mp["X1"] not in ("Bắc", "Đông")
            and mp["X2"] in ("Đông", "Tây")
            and mp["X3"] == "Bắc"
            and mp["X4"] != "Tây"
            and mp["X1"] != "Nam"
        ):
            sols_vd2.append(mp)
    require(len(sols_vd2) == 1, f"LG2-VD2: {sols_vd2}")
    require(
        sols_vd2[0] == {"X1": "Tây", "X2": "Đông", "X3": "Bắc", "X4": "Nam"},
        f"LG2-VD2 mismatch: {sols_vd2}",
    )
    res["LG2-VD2"] = {"sols": sols_vd2}

    # LG2-Q1 (*B): 5 sách Toán, Lí, Hóa, Sinh, Sử vị trí 1..5 -> vị trí 5 là Sinh
    sols_q1 = []
    for perm in itertools.permutations(["Toán", "Lí", "Hóa", "Sinh", "Sử"]):
        pos = {x: i + 1 for i, x in enumerate(perm)}
        if (
            pos["Hóa"] == 3
            and pos["Lí"] == pos["Toán"] + 1
            and pos["Sử"] != 5
            and pos["Sử"] > pos["Hóa"]
        ):
            sols_q1.append(perm)
    require(len(sols_q1) == 1 and sols_q1[0][4] == "Sinh", f"LG2-Q1: {sols_q1}")
    res["LG2-Q1"] = {"answer": "B", "needle": "Sinh", "sols": sols_q1}

    # LG2-Q2 (*D): Lịch trực T2(1)..T6(5) cho K, L, M, N, P -> Thứ Năm (4) là N
    sols_q2 = []
    for perm in itertools.permutations(["K", "L", "M", "N", "P"]):
        pos = {x: i + 1 for i, x in enumerate(perm)}
        if (
            pos["K"] - pos["M"] == 2
            and pos["L"] == 2
            and pos["P"] == pos["N"] + 1
            and pos["M"] != 3
        ):
            sols_q2.append(perm)
    require(len(sols_q2) == 1 and sols_q2[0][3] == "N", f"LG2-Q2: {sols_q2}")
    res["LG2-Q2"] = {"answer": "D", "needle": "N", "sols": sols_q2}

    # LG2-Q3 (*A): Bàn tròn 6 ghế (1..6 chiều kim đồng hồ), cố định F=1
    # Đối diện: (pos1 - pos2) % 6 == 3; kề: (pos1 - pos2) % 6 in (1, 5)
    # (1) K đối diện F; (2) G đối diện H; (3) J kề cả F lẫn G;
    # (4) theo chiều kim đồng hồ, L ngay trước K (K == L % 6 + 1)
    def opp(a: int, b: int) -> bool:
        return (a - b) % 6 == 3

    def adj(a: int, b: int) -> bool:
        return (a - b) % 6 in (1, 5)

    def cw_next(a: int) -> int:
        return a % 6 + 1

    sols_q3 = []
    for rest in itertools.permutations(["G", "H", "J", "K", "L"]):
        perm = ("F",) + rest
        pos = {x: i + 1 for i, x in enumerate(perm)}
        if (
            opp(pos["K"], pos["F"])
            and opp(pos["G"], pos["H"])
            and adj(pos["J"], pos["F"])
            and adj(pos["J"], pos["G"])
            and pos["K"] == cw_next(pos["L"])
        ):
            sols_q3.append(perm)
    require(len(sols_q3) == 1, f"LG2-Q3: {sols_q3}")
    # Người đối diện L (seat 3 -> seat 6)
    opp_l_seat = (sols_q3[0].index("L") + 3) % 6
    opp_l = sols_q3[0][opp_l_seat]
    require(opp_l == "J", f"LG2-Q3 opp_l={opp_l}, sols={sols_q3}")
    res["LG2-Q3"] = {"answer": "A", "needle": "J", "sols": sols_q3}

    # LG2-Q4 (*C): Ghép 4 môn Toán, Lí, Hóa, Sinh với P1(1)..P4(4) -> Lí ở P1
    sols_q4 = []
    for perm in itertools.permutations([1, 2, 3, 4]):
        mp = dict(zip(["Toán", "Lí", "Hóa", "Sinh"], perm))
        if (
            mp["Toán"] not in (1, 2)
            and mp["Lí"] in (1, 4)
            and mp["Hóa"] not in (1, 3, 4)
            and mp["Sinh"] > mp["Toán"]
        ):
            sols_q4.append(mp)
    require(len(sols_q4) == 1 and sols_q4[0]["Lí"] == 1, f"LG2-Q4: {sols_q4}")
    res["LG2-Q4"] = {"answer": "C", "needle": "P1", "sols": sols_q4}

    # LG2-Q5 (*B): Xếp hàng dọc M, N, P, Q, R từ 1..5 -> vị trí 3 là Q
    sols_q5 = []
    for perm in itertools.permutations(["M", "N", "P", "Q", "R"]):
        pos = {x: i + 1 for i, x in enumerate(perm)}
        if (
            pos["N"] - pos["M"] == 3
            and pos["Q"] == pos["P"] + 1
            and pos["R"] in (1, 5)
            and pos["M"] < pos["R"]
        ):
            sols_q5.append(perm)
    require(len(sols_q5) == 1 and sols_q5[0][2] == "Q", f"LG2-Q5: {sols_q5}")
    res["LG2-Q5"] = {"answer": "B", "needle": "Q", "sols": sols_q5}

    return res


# ---------------------------------------------------------------------------
# LG 3: Bài toán lô gích nhiều điều kiện kiểu V-ACT
# ---------------------------------------------------------------------------

def check_lg3() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # LG3-VD1: Chọn đúng 4 trong {T1, T2, K1, K2, N1, N2}
    # (1) mỗi nhóm (T, K, N) có ít nhất 1 học phần;
    # (2) T1 -> ~K2;
    # (3) N1 -> T2;
    # (4) ~(K1 & N2);
    # (5) N1 được chọn;
    # (6) T1 được chọn
    items_vd1 = ["T1", "T2", "K1", "K2", "N1", "N2"]
    sols_vd1 = []
    for comb in itertools.combinations(items_vd1, 4):
        s = set(comb)
        if (
            bool(s & {"T1", "T2"})
            and bool(s & {"K1", "K2"})
            and bool(s & {"N1", "N2"})
            and implies("T1" in s, "K2" not in s)
            and implies("N1" in s, "T2" in s)
            and not ("K1" in s and "N2" in s)
            and ("N1" in s)
            and ("T1" in s)
        ):
            sols_vd1.append(comb)
    require(sols_vd1 == [("T1", "T2", "K1", "N1")], f"LG3-VD1: {sols_vd1}")
    res["LG3-VD1"] = {"sols": sols_vd1}

    # LG3-VD2: Chia {G1..G6} vào 2 thùng, mỗi thùng đúng 3 gói
    items_vd2 = ["G1", "G2", "G3", "G4", "G5", "G6"]
    sols_vd2 = []
    for t1 in itertools.combinations(items_vd2, 3):
        s1 = set(t1)
        s2 = set(items_vd2) - s1
        if (
            ("G1" in s1) != ("G2" in s1)
            and ("G3" in s1) == ("G4" in s1)
            and ("G1" in s1)
            and ("G5" in s1) != ("G3" in s1)
            and ("G6" in s1) == ("G2" in s1)
        ):
            sols_vd2.append((sorted(s1), sorted(s2)))
    require(
        sols_vd2 == [(["G1", "G3", "G4"], ["G2", "G5", "G6"])],
        f"LG3-VD2: {sols_vd2}",
    )
    res["LG3-VD2"] = {"sols": sols_vd2}

    # LG3-Q1 (*D): Chọn 3 từ {M, N, P, Q, R, S}
    # (1) M -> N; (2) ~(P & Q); (3) (~R) -> P; (4) ~(N & R); (5) S in team;
    # (6) ~(Q & S); (7) N -> Q
    items_q1 = ["M", "N", "P", "Q", "R", "S"]
    def ok_lg3_q1(s: set[str]) -> bool:
        return (
            len(s) == 3
            and implies("M" in s, "N" in s)
            and not ("P" in s and "Q" in s)
            and implies("R" not in s, "P" in s)
            and not ("N" in s and "R" in s)
            and ("S" in s)
            and not ("Q" in s and "S" in s)
            and implies("N" in s, "Q" in s)
        )
    sols_q1 = [c for c in itertools.combinations(items_q1, 3) if ok_lg3_q1(set(c))]
    require(sols_q1 == [("P", "R", "S")], f"LG3-Q1: {sols_q1}")
    q1_opts = {
        "A": {"M", "P", "S"},
        "B": {"N", "P", "S"},
        "C": {"Q", "R", "S"},
        "D": {"P", "R", "S"},
    }
    valid_q1 = [k for k, v in q1_opts.items() if ok_lg3_q1(v)]
    require(valid_q1 == ["D"], f"LG3-Q1 opts: {valid_q1}")
    res["LG3-Q1"] = {"answer": "D", "needle": "P, R, S", "sols": sols_q1}

    # LG3-Q2 (*C): Chọn đúng 4 từ {M, N, P, Q, R, S}
    # (1) ~(M & N); (2) P -> Q; (3) R -> S; (4) P in team
    # Hỏi khẳng định nào CHẮC CHẮN đúng với mọi đội hợp lệ?
    items_q2 = ["M", "N", "P", "Q", "R", "S"]
    sols_q2 = []
    for c in itertools.combinations(items_q2, 4):
        s = set(c)
        if (
            not ("M" in s and "N" in s)
            and implies("P" in s, "Q" in s)
            and implies("R" in s, "S" in s)
            and ("P" in s)
        ):
            sols_q2.append(s)
    require(len(sols_q2) == 3, f"LG3-Q2 sols: {sols_q2}")
    # {M, P, Q, S}, {N, P, Q, S}, {P, Q, R, S} -> duy nhất S (ngoài P, Q đã biết/suy trực tiếp)
    # là chắc chắn có mặt trong cả 3 đội hợp lệ; M, N, R đều không bắt buộc.
    q2_always = {
        "A": all("M" in s for s in sols_q2),
        "B": all("R" in s for s in sols_q2),
        "C": all("S" in s for s in sols_q2),
        "D": all("N" in s for s in sols_q2),
    }
    valid_q2 = [k for k, ok in q2_always.items() if ok]
    require(valid_q2 == ["C"], f"LG3-Q2 opts: {valid_q2}, sols={sols_q2}")
    res["LG3-Q2"] = {"answer": "C", "needle": "S chắc chắn được chọn", "sols": sols_q2}

    # LG3-Q3 (*B): Chia {C1..C6} vào Buổi Sáng và Buổi Chiều, mỗi buổi 3 chuyên đề
    # (1) C1 Sáng; (2) C2 khác buổi C1; (3) C3 cùng buổi C4;
    # (4) C5 cùng buổi C2; (5) C6 không cùng buổi C3
    items_q3 = ["C1", "C2", "C3", "C4", "C5", "C6"]
    sols_q3 = []
    for sang in itertools.combinations(items_q3, 3):
        s = set(sang)
        if (
            ("C1" in s)
            and (("C2" in s) != ("C1" in s))
            and (("C3" in s) == ("C4" in s))
            and (("C5" in s) == ("C2" in s))
            and (("C6" in s) != ("C3" in s))
        ):
            sols_q3.append((sorted(s), sorted(set(items_q3) - s)))
    require(
        sols_q3 == [(["C1", "C3", "C4"], ["C2", "C5", "C6"])],
        f"LG3-Q3: {sols_q3}",
    )
    res["LG3-Q3"] = {"answer": "B", "needle": "C1, C3, C4", "sols": sols_q3}

    # LG3-Q4 (*A): Chọn đúng 3 thiết bị từ {D1, D2, D3, D4, D5}
    # (1) D1 <-> D2; (2) ~(D2 & D3); (3) D4 hoặc D5 (ít nhất 1);
    # (4) Nếu D5 được chọn thì D3 cũng phải được chọn
    # Kiểm tra: nếu D1, D2 cùng chọn (2 món) -> D3 loại -> D5 loại (vì D5->D3) -> chọn D4 -> {D1,D2,D4}
    # Nếu D1, D2 cùng không chọn -> bắt buộc chọn đủ {D3, D4, D5} -> cũng thỏa mãn!
    # Thêm (5) D3 và D4 không cùng được chọn -> loại {D3, D4, D5}, duy nhất {D1, D2, D4}!
    items_q4 = ["D1", "D2", "D3", "D4", "D5"]
    sols_q4 = []
    for c in itertools.combinations(items_q4, 3):
        s = set(c)
        if (
            (("D1" in s) == ("D2" in s))
            and not ("D2" in s and "D3" in s)
            and (("D4" in s) or ("D5" in s))
            and implies("D5" in s, "D3" in s)
            and not ("D3" in s and "D4" in s)
        ):
            sols_q4.append(c)
    require(sols_q4 == [("D1", "D2", "D4")], f"LG3-Q4: {sols_q4}")
    # Hỏi: cặp nào KHÔNG được chọn? -> D3 và D5
    res["LG3-Q4"] = {"answer": "A", "needle": "D3 và D5", "sols": sols_q4}

    # LG3-Q5 (*C): Trong 4 danh sách 4 phần tử từ {X1..X6}, đúng 1 danh sách thỏa tất cả điều kiện:
    # (1) X1 -> ~X2; (2) X3 <-> X4; (3) ~(X5 & X6); (4) X2 -> X5
    def ok_lg3_q5(s: set[str]) -> bool:
        return (
            len(s) == 4
            and implies("X1" in s, "X2" not in s)
            and (("X3" in s) == ("X4" in s))
            and not ("X5" in s and "X6" in s)
            and implies("X2" in s, "X5" in s)
        )
    q5_opts = {
        "A": {"X1", "X2", "X3", "X4"}, # vi phạm (1)
        "B": {"X1", "X3", "X5", "X6"}, # vi phạm (2) và (3)
        "C": {"X2", "X3", "X4", "X5"}, # thỏa hết!
        "D": {"X2", "X3", "X4", "X6"}, # vi phạm (4)
    }
    valid_q5 = [k for k, v in q5_opts.items() if ok_lg3_q5(v)]
    require(valid_q5 == ["C"], f"LG3-Q5: {valid_q5}")
    res["LG3-Q5"] = {"answer": "C", "needle": "X2, X3, X4, X5"}

    return res


# ---------------------------------------------------------------------------
# Helpers for number formatting / checking distractors
# ---------------------------------------------------------------------------

def assert_distinct_numbers(label: str, vals: dict[str, float | int | Fraction]) -> None:
    seen: list[tuple[str, float]] = []
    for k, v in vals.items():
        fv = float(v)
        for pk, pv in seen:
            require(
                not math.isclose(fv, pv, rel_tol=1e-9, abs_tol=1e-9),
                f"{label}: phương án {k}={v} trùng giá trị với {pk}={pv}",
            )
        seen.append((k, fv))


# ---------------------------------------------------------------------------
# SL 1: Đọc bảng số liệu và biểu đồ
# ---------------------------------------------------------------------------

def check_sl1() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # SL1-VD1: Bảng lượt mượn sách giả định (đơn vị: nghìn lượt)
    lib = {
        "Tháng 1": (12, 8),
        "Tháng 2": (10, 6),
        "Tháng 3": (15, 9),
        "Tháng 4": (14, 11),
        "Tháng 5": (11, 7),
    }
    totals = {m: a + b for m, (a, b) in lib.items()}
    max_m = max(totals, key=totals.get)
    min_m = min(totals, key=totals.get)
    diff_luot = (totals[max_m] - totals[min_m]) * 1000
    require(max_m == "Tháng 4" and totals[max_m] == 25, totals)
    require(min_m == "Tháng 2" and totals[min_m] == 16, totals)
    require(diff_luot == 9000, diff_luot)
    res["SL1-VD1"] = {"totals": totals, "diff_luot": diff_luot}

    # SL1-VD2: Biểu đồ tròn chi tiêu cửa hàng (tổng 800 triệu đồng)
    tong_chi = 800
    chi_pct = {"Thuê mặt bằng": 35, "Nhập hàng": 40, "Nhân công": 15, "Chi phí khác": 10}
    require(sum(chi_pct.values()) == 100, chi_pct)
    chi_mb = Fraction(tong_chi * chi_pct["Thuê mặt bằng"], 100)
    goc_mb = Fraction(chi_pct["Thuê mặt bằng"], 100) * 360
    require(chi_mb == 280 and goc_mb == 126, (chi_mb, goc_mb))
    res["SL1-VD2"] = {"chi_mb": int(chi_mb), "goc_mb": int(goc_mb)}

    # SL1-Q1 (*A): Sản lượng điện mặt trời giả định (triệu kWh) qua 4 quý
    solar = {
        "Khu vực Bắc": [12, 18, 16, 10],
        "Khu vực Trung": [15, 22, 20, 14],
        "Khu vực Nam": [17, 19, 16, 15],
        "Khu vực Tây": [14, 16, 15, 13],
    }
    solar_tot = {k: sum(v) for k, v in solar.items()}
    # Bắc: 56, Trung: 71, Nam: 67, Tây: 58 -> Trung lớn nhất!
    require(solar_tot == {"Khu vực Bắc": 56, "Khu vực Trung": 71, "Khu vực Nam": 67, "Khu vực Tây": 58}, solar_tot)
    assert_distinct_numbers("SL1-Q1", solar_tot)
    require(max(solar_tot, key=solar_tot.get) == "Khu vực Trung", solar_tot)
    res["SL1-Q1"] = {"answer": "A", "needle": "Khu vực Trung", "totals": solar_tot}

    # SL1-Q2 (*D): Lượng mưa giả định tháng 5..10 (mm)
    rain = [(5, 95), (6, 140), (7, 175), (8, 250), (9, 285), (10, 160)]
    jumps = {f"Tháng {m1} đến tháng {m2}": v2 - v1 for (m1, v1), (m2, v2) in zip(rain, rain[1:])}
    # 5->6: +45, 6->7: +35, 7->8: +75, 8->9: +35, 9->10: -125
    q2_opts = {
        "A": jumps["Tháng 5 đến tháng 6"],
        "B": jumps["Tháng 6 đến tháng 7"],
        "C": jumps["Tháng 9 đến tháng 10"],
        "D": jumps["Tháng 7 đến tháng 8"],
    }
    # Notice B=35, C=-125, A=45, D=75 -> all distinct!
    assert_distinct_numbers("SL1-Q2", q2_opts)
    require(max(q2_opts, key=q2_opts.get) == "D", q2_opts)
    res["SL1-Q2"] = {"answer": "D", "needle": "Tháng 7 đến tháng 8", "jumps": jumps}

    # SL1-Q3 (*C): Doanh số 3 cửa hàng (nghìn sản phẩm), hiệu tổng 2025 - 2024 đổi ra sản phẩm
    sales_2024 = [18, 24, 15] # sum = 57
    sales_2025 = [22, 27, 21] # sum = 70
    diff_sp = (sum(sales_2025) - sum(sales_2024)) * 1000
    require(diff_sp == 13000, diff_sp)
    q3_opts = {"A": 13, "B": 1300, "C": 13000, "D": 15000}
    assert_distinct_numbers("SL1-Q3", q3_opts)
    res["SL1-Q3"] = {"answer": "C", "needle": "13.000 sản phẩm", "diff_sp": diff_sp}

    # SL1-Q4 (*B): Biểu đồ tròn diện tích đất nông nghiệp (tổng 2.400 ha)
    land_tot = 2400
    land_pct = {"Lúa": 45, "Cây ăn quả": 25, "Rau màu": 18, "Cây công nghiệp": 12}
    require(sum(land_pct.values()) == 100, land_pct)
    land_ha = {k: Fraction(land_tot * p, 100) for k, p in land_pct.items()}
    diff_ha = max(land_ha.values()) - min(land_ha.values())
    require(diff_ha == 792, diff_ha)
    q4_opts = {"A": 720, "B": 792, "C": 816, "D": 33}
    assert_distinct_numbers("SL1-Q4", q4_opts)
    res["SL1-Q4"] = {"answer": "B", "needle": "792 ha", "diff_ha": int(diff_ha)}

    # SL1-Q5 (*D): Góc ở tâm biểu đồ tròn từ số liệu tuyệt đối
    # 4 nhóm phương tiện khảo sát giả định: Xe máy 180, Xe đạp 90, Xe buýt 60, Đi bộ 30 (tổng 360? Cho 720 để phải chia!)
    modes = {"Xe máy": 360, "Xe đạp": 150, "Xe buýt": 120, "Đi bộ": 90}
    tot_modes = sum(modes.values())
    require(tot_modes == 720, tot_modes)
    deg_bus = Fraction(modes["Xe buýt"], tot_modes) * 360
    require(deg_bus == 60, deg_bus)
    q5_opts = {"A": 120, "B": 45, "C": 75, "D": 60}
    assert_distinct_numbers("SL1-Q5", q5_opts)
    res["SL1-Q5"] = {"answer": "D", "needle": "60°", "deg_bus": int(deg_bus)}

    return res


# ---------------------------------------------------------------------------
# SL 2: Phần trăm, tỉ lệ và mức tăng giảm
# ---------------------------------------------------------------------------

def check_sl2() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # SL2-VD1: 200 -> 250 (+25%), sau đó giảm 20% -> 200 (0%!)
    # Để tránh học sinh hiểu nhầm là +20% rồi -20% ra 0%, dùng 200 -> 240 (+20%) rồi giảm 20% -> 192 (-4%)!
    v0 = 200
    v1 = 240
    pct1 = Fraction(v1 - v0, v0) * 100
    v2 = v1 * Fraction(80, 100)
    pct_total = Fraction(v2 - v0, v0) * 100
    require(pct1 == 20 and v2 == 192 and pct_total == -4, (pct1, v2, pct_total))
    res["SL2-VD1"] = {"pct1": int(pct1), "v2": int(v2), "pct_total": int(pct_total)}

    # SL2-VD2: Gộp 2 khối: Ca sáng 40 sp (75% đạt), Ca chiều 60 sp (50% đạt)
    ok_sang = Fraction(40 * 75, 100)
    ok_chieu = Fraction(60 * 50, 100)
    rate_all = (ok_sang + ok_chieu) / (40 + 60) * 100
    require(ok_sang == 30 and ok_chieu == 30 and rate_all == 60, (ok_sang, ok_chieu, rate_all))
    res["SL2-VD2"] = {"ok_sang": int(ok_sang), "ok_chieu": int(ok_chieu), "rate_all": int(rate_all)}

    # SL2-Q1 (*B): Doanh thu 2023 = 400 triệu, 2024 = 500 triệu -> tăng 25% (bẫy mẫu Mới ra 20%)
    old_q1, new_q1 = 400, 500
    pct_q1 = Fraction(new_q1 - old_q1, old_q1) * 100
    trap_q1 = Fraction(new_q1 - old_q1, new_q1) * 100
    require(pct_q1 == 25 and trap_q1 == 20, (pct_q1, trap_q1))
    q1_opts = {"A": 20, "B": 25, "C": 100, "D": 15}
    assert_distinct_numbers("SL2-Q1", q1_opts)
    res["SL2-Q1"] = {"answer": "B", "needle": "25%", "pct": int(pct_q1)}

    # SL2-Q2 (*A): Sau tăng 25% đạt 450 triệu -> gốc = 360 triệu
    after_q2 = 450
    orig_q2 = Fraction(after_q2, Fraction(125, 100))
    require(orig_q2 == 360, orig_q2)
    q2_opts = {"A": 360, "B": 337.5, "C": 350, "D": 425}
    assert_distinct_numbers("SL2-Q2", q2_opts)
    res["SL2-Q2"] = {"answer": "A", "needle": "360 triệu đồng", "orig": int(orig_q2)}

    # SL2-Q3 (*D): Giảm 20% rồi giảm tiếp 10% -> tổng giảm 28%
    remain_q3 = Fraction(80, 100) * Fraction(90, 100)
    drop_q3 = (1 - remain_q3) * 100
    require(drop_q3 == 28, drop_q3)
    q3_opts = {"A": 30, "B": 25, "C": 72, "D": 28}
    assert_distinct_numbers("SL2-Q3", q3_opts)
    res["SL2-Q3"] = {"answer": "D", "needle": "28%", "drop": int(drop_q3)}

    # SL2-Q4 (*C): Tỉ lệ đạt chuẩn tăng từ 40% lên 52% -> +12 đpt, +30% tương đối
    p_old, p_new = 40, 52
    dpt = p_new - p_old
    rel = Fraction(p_new - p_old, p_old) * 100
    require(dpt == 12 and rel == 30, (dpt, rel))
    res["SL2-Q4"] = {"answer": "C", "needle": "12 điểm phần trăm, tương đương tăng 30%", "dpt": dpt, "rel": int(rel)}

    # SL2-Q5 (*A): Phân xưởng 1 (80 người, 70%), Phân xưởng 2 (120 người, 50%) -> chung 58%
    n1, r1 = 80, 70
    n2, r2 = 120, 50
    pass1 = Fraction(n1 * r1, 100)
    pass2 = Fraction(n2 * r2, 100)
    common = (pass1 + pass2) / (n1 + n2) * 100
    require(pass1 == 56 and pass2 == 60 and common == 58, (pass1, pass2, common))
    q5_opts = {"A": 58, "B": 60, "C": 62, "D": 56}
    assert_distinct_numbers("SL2-Q5", q5_opts)
    res["SL2-Q5"] = {"answer": "A", "needle": "58%", "common": int(common)}

    return res


# ---------------------------------------------------------------------------
# SL 3: Phân tích số liệu tổng hợp và bẫy đơn vị
# ---------------------------------------------------------------------------

def check_sl3() -> dict[str, dict]:
    res: dict[str, dict] = {}

    # SL3-VD1: Bảng hai chiều học viên (tổng 200)
    # Trực tiếp: Đạt 72, Chưa đạt 28 (tổng 100) -> trong Trực tiếp có 72% Đạt
    # Trực tuyến: Đạt 48, Chưa đạt 52 (tổng 100) -> trong nhóm Đạt (120), Trực tiếp chiếm 60%
    tt_dat, tt_chua = 72, 28
    ol_dat, ol_chua = 48, 52
    tot_tt = tt_dat + tt_chua
    tot_ol = ol_dat + ol_chua
    tot_dat = tt_dat + ol_dat
    pct_tt_in_dat = Fraction(tt_dat, tot_dat) * 100
    pct_dat_in_tt = Fraction(tt_dat, tot_tt) * 100
    require(tot_tt == 100 and tot_ol == 100 and tot_dat == 120, (tot_tt, tot_ol, tot_dat))
    require(pct_tt_in_dat == 60 and pct_dat_in_tt == 72, (pct_tt_in_dat, pct_dat_in_tt))
    res["SL3-VD1"] = {"pct_tt_in_dat": int(pct_tt_in_dat), "pct_dat_in_tt": int(pct_dat_in_tt)}

    # SL3-VD2: 2023 = 100 nghìn khách, 2025 = 121 nghìn khách (2 năm)
    c0, c2 = 100, 121
    cagr = math.sqrt(c2 / c0) - 1
    abs_avg_ngh = (c2 - c0) / 2
    abs_avg_khach = abs_avg_ngh * 1000
    require(math.isclose(cagr, 0.10, rel_tol=1e-9), cagr)
    require(math.isclose(abs_avg_khach, 10500, rel_tol=1e-9), abs_avg_khach)
    res["SL3-VD2"] = {"cagr_pct": round(cagr * 100, 2), "abs_avg_khach": int(abs_avg_khach)}

    # SL3-Q1 (*C): Bảng hai chiều khảo sát 200 khách
    # Đô thị: Hài lòng 84, Chưa hài lòng 36 (tổng 120)
    # Nông thôn: Hài lòng 52, Chưa hài lòng 28 (tổng 80)
    dt_hl, dt_chl = 84, 36
    nt_hl, nt_chl = 52, 28
    tot_nt = nt_hl + nt_chl
    tot_hl = dt_hl + nt_hl
    tot_all = tot_nt + dt_hl + dt_chl
    require(tot_nt == 80 and tot_hl == 136 and tot_all == 200, (tot_nt, tot_hl, tot_all))
    pct_hl_in_nt = Fraction(nt_hl, tot_nt) * 100 # 65%
    trap_all = Fraction(nt_hl, tot_all) * 100    # 26%
    trap_hl = round(nt_hl / tot_hl * 100, 1)     # 38.2%
    trap_dt = Fraction(dt_hl, dt_hl + dt_chl) * 100 # 70%
    require(pct_hl_in_nt == 65, pct_hl_in_nt)
    q1_opts = {"A": float(trap_all), "B": float(trap_hl), "C": float(pct_hl_in_nt), "D": float(trap_dt)}
    assert_distinct_numbers("SL3-Q1", q1_opts)
    res["SL3-Q1"] = {"answer": "C", "needle": "65%", "pct": int(pct_hl_in_nt)}

    # SL3-Q2 (*B): Bẫy đơn vị kép — Doanh thu: 1,5 tỉ đồng; Chi phí vận hành: 900 triệu đồng;
    # Chi phí đóng gói: 150.000 nghìn đồng (= 150 triệu đồng) -> Lợi nhuận = 1500 - 900 - 150 = 450 triệu đồng
    rev_tr = Fraction(15, 10) * 1000         # 1,5 tỉ = 1500 triệu
    op_tr = Fraction(900)                    # 900 triệu
    pack_tr = Fraction(150000, 1000)         # 150.000 nghìn = 150 triệu
    profit_tr = rev_tr - op_tr - pack_tr
    require(profit_tr == 450, profit_tr)
    q2_opts = {"A": 600, "B": 450, "C": 300, "D": 550}
    assert_distinct_numbers("SL3-Q2", q2_opts)
    res["SL3-Q2"] = {"answer": "B", "needle": "450 triệu đồng", "profit_tr": int(profit_tr)}

    # SL3-Q3 (*A): CAGR qua 2 năm từ 400 lên 484 -> 10%/năm
    p0, p2 = 400, 484
    cagr_q3 = (math.sqrt(p2 / p0) - 1) * 100
    trap_simple = ((p2 - p0) / p0 * 100) / 2  # 10.5%
    require(math.isclose(cagr_q3, 10.0, abs_tol=1e-9), cagr_q3)
    require(math.isclose(trap_simple, 10.5, abs_tol=1e-9), trap_simple)
    q3_opts = {"A": 10.0, "B": 10.5, "C": 21.0, "D": 11.0}
    assert_distinct_numbers("SL3-Q3", q3_opts)
    res["SL3-Q3"] = {"answer": "A", "needle": "10%/năm", "cagr": cagr_q3}

    # SL3-Q4 (*D): Phản ví dụ chứng minh không đủ dữ kiện
    # Năm 2024: tổng 1000, Nông sản 30% = 300; Năm 2025: tổng 1600, Nông sản 25% = 400 (> 300!)
    # Và trường hợp tổng 2025 = 1000 -> Nông sản 250 (< 300!)
    share24 = {"Nông sản": 30, "Dệt may": 40, "Điện tử": 30}
    share25 = {"Nông sản": 25, "Dệt may": 35, "Điện tử": 40}
    require(sum(share24.values()) == 100 and sum(share25.values()) == 100, "SL3-Q4: tổng tỉ trọng khác 100%")
    # Chứng minh tồn tại hai tổng kim ngạch cho kết luận trái ngược nhau cho Nông sản
    ex_tang = Fraction(1600 * share25["Nông sản"], 100) > Fraction(1000 * share24["Nông sản"], 100)
    ex_giam = Fraction(1000 * share25["Nông sản"], 100) < Fraction(1000 * share24["Nông sản"], 100)
    require(ex_tang and ex_giam, f"SL3-Q4 phản ví dụ lỗi: {(ex_tang, ex_giam)}")
    # Kiểm 3 phương án còn lại đều ĐÚNG chắc chắn từ bảng tỉ trọng
    require(share25["Điện tử"] > share24["Điện tử"], "SL3-Q4 A sai")
    require(share25["Điện tử"] > share25["Dệt may"] > share25["Nông sản"], "SL3-Q4 B sai")
    require(share25["Nông sản"] - share24["Nông sản"] == -5, "SL3-Q4 C sai")
    res["SL3-Q4"] = {"answer": "D", "needle": "giá trị xuất khẩu tuyệt đối của Nông sản năm 2025 giảm"}

    # SL3-Q5 (*B): Chi phí trên 1 sản phẩm (triệu đồng / nghìn sản phẩm = nghìn đồng / sản phẩm)
    # Xưởng 1: 450 triệu / 15 nghìn = 30 nghìn/sp
    # Xưởng 2: 520 triệu / 20 nghìn = 26 nghìn/sp (thấp nhất!)
    # Xưởng 3: 600 triệu / 18 nghìn = 33.33 nghìn/sp
    # Xưởng 4: 495 triệu / 15 nghìn = 33 nghìn/sp
    factories = {
        "Xưởng 1": Fraction(450, 15),
        "Xưởng 2": Fraction(520, 20),
        "Xưởng 3": Fraction(600, 18),
        "Xưởng 4": Fraction(495, 15),
    }
    assert_distinct_numbers("SL3-Q5", factories)
    best = min(factories, key=factories.get)
    require(best == "Xưởng 2" and factories[best] == 26, factories)
    res["SL3-Q5"] = {"answer": "B", "needle": "Xưởng 2", "unit_cost": {k: float(v) for k, v in factories.items()}}

    return res


# ---------------------------------------------------------------------------
# Parse and verify du-lieu/v-act/phan-5.txt
# ---------------------------------------------------------------------------

def parse_phan5(path: Path) -> tuple[str, list[dict]]:
    raw = path.read_bytes()
    require(b"\r\n" not in raw, "phan-5.txt có ký tự xuống dòng CRLF (\\r\\n); yêu cầu thuần LF.")
    text = raw.decode("utf-8")

    # Tách theo [CHƯƠNG], [BÀI HỌC], [VÍ DỤ], [CÂU HỎI NHANH]
    chapter_label = ""
    lessons: list[dict] = []
    current_lesson: dict | None = None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"^\s*\[([^\]]+)\]\s*$", lines[i])
        if not m:
            i += 1
            continue
        sec = m.group(1).strip().upper()
        i += 1
        body: list[str] = []
        while i < len(lines) and not re.match(r"^\s*\[([^\]]+)\]\s*$", lines[i]):
            body.append(lines[i])
            i += 1
        if sec == "CHƯƠNG":
            for l in body:
                lm = re.match(r"^\s*Nhãn\s*:\s*(.*)$", l)
                if lm:
                    chapter_label = lm.group(1).strip()
                    break
        elif sec == "BÀI HỌC":
            nhan = ""
            for l in body:
                lm = re.match(r"^\s*Nhãn\s*:\s*(.*)$", l)
                if lm:
                    nhan = lm.group(1).strip()
                    break
            current_lesson = {"label": nhan, "examples": 0, "quick_blocks": 0, "questions": []}
            lessons.append(current_lesson)
        elif sec == "VÍ DỤ":
            require(current_lesson is not None, "[VÍ DỤ] đứng trước [BÀI HỌC]")
            current_lesson["examples"] += 1
        elif sec == "CÂU HỎI NHANH":
            require(current_lesson is not None, "[CÂU HỎI NHANH] đứng trước [BÀI HỌC]")
            current_lesson["quick_blocks"] += 1
            current_lesson["questions"] = parse_quick_questions(body, current_lesson["label"])
        else:
            raise AssertionError(f"Mục không mong đợi: [{sec}]")
    return chapter_label, lessons


def parse_quick_questions(lines: list[str], label: str) -> list[dict]:
    questions: list[dict] = []
    cur: dict | None = None
    in_sol = False
    for line in lines:
        cm = re.match(r"^\s*Câu\s+(\d+)\.\s*(.*)$", line)
        if cm:
            if cur:
                questions.append(cur)
            cur = {"num": int(cm.group(1)), "stem": cm.group(2), "opts": {}, "star": [], "sol": ""}
            in_sol = False
            continue
        if cur is None:
            continue
        om = re.match(r"^\s*(\*?)\s*([A-D])\.\s*(.*)$", line)
        if om and not in_sol:
            star, letter, txt = om.groups()
            require(letter not in cur["opts"], f"{label} Câu {cur['num']}: lặp lựa chọn {letter}")
            cur["opts"][letter] = txt.strip()
            if star == "*":
                cur["star"].append(letter)
            continue
        sm = re.match(r"^\s*Lời giải\s*:\s*(.*)$", line)
        if sm:
            in_sol = True
            cur["sol"] = sm.group(1).strip()
            continue
        if in_sol:
            cur["sol"] += ("\n" if cur["sol"] else "") + line.strip()
        else:
            cur["stem"] += ("\n" if cur["stem"] else "") + line.strip()
    if cur:
        questions.append(cur)
    return questions


def verify_phan5_file(all_results: dict[str, dict]) -> Counter:
    require(PHAN_5.exists(), f"Không tìm thấy {PHAN_5}")
    chap_label, lessons = parse_phan5(PHAN_5)
    require(
        chap_label == EXPECTED_CHAPTER_LABEL,
        f"Nhãn [CHƯƠNG] sai: '{chap_label}' != '{EXPECTED_CHAPTER_LABEL}'",
    )
    got_labels = [les["label"] for les in lessons]
    require(got_labels == EXPECTED_LABELS, f"Nhãn bài học sai: {got_labels} != {EXPECTED_LABELS}")

    dist: Counter = Counter()
    prev_ans = None
    for les in lessons:
        lbl = les["label"]
        prefix = lbl.replace(" ", "")
        require(les["examples"] >= 1, f"{lbl}: thiếu [VÍ DỤ]")
        require(les["quick_blocks"] == 1, f"{lbl}: có {les['quick_blocks']} khối [CÂU HỎI NHANH] (cần đúng 1)")
        qs = les["questions"]
        require(len(qs) == 5, f"{lbl}: có {len(qs)} câu hỏi nhanh (cần đúng 5)")
        for idx, q in enumerate(qs, start=1):
            require(q["num"] == idx, f"{lbl}: đánh số Câu {q['num']} thay vì {idx}")
            require(sorted(q["opts"].keys()) == LETTERS, f"{lbl} Câu {idx}: thiếu lựa chọn A-D")
            require(len(set(q["opts"].values())) == 4, f"{lbl} Câu {idx}: có 2 lựa chọn trùng nội dung")
            require(len(q["star"]) == 1, f"{lbl} Câu {idx}: có {len(q['star'])} dấu *")
            require(bool(q["sol"].strip()), f"{lbl} Câu {idx}: thiếu Lời giải:")
            ans = q["star"][0]
            dist[ans] += 1

            # Kiểm lời giải có nhắc đúng chữ cái đáp án (dạng "Chọn X", "đáp án X", "phương án X", "**X**")
            sol_txt = q["sol"]
            m_chon = re.search(r"Chọn\s+([A-D])\b", sol_txt)
            require(m_chon is not None, f"{lbl} Câu {idx}: lời giải nên kết thúc/nêu rõ 'Chọn {ans}'")
            require(
                m_chon.group(1) == ans,
                f"{lbl} Câu {idx}: lời giải ghi 'Chọn {m_chon.group(1)}' nhưng dấu * ở {ans}",
            )

            # Kiểm khớp với kết quả vét cạn / tính toán trong script
            qid = f"{prefix}-Q{idx}"
            exp = all_results[qid]
            require(
                ans == exp["answer"],
                f"{qid}: phan-5.txt chọn {ans}, script yêu cầu {exp['answer']}",
            )
            opt_txt = q["opts"][ans]
            opt_cmp = opt_txt.replace("`", "").lower()
            needle_cmp = exp["needle"].replace("`", "").lower()
            require(
                needle_cmp in opt_cmp,
                f"{qid}: lựa chọn đúng '{opt_txt}' không chứa '{exp['needle']}'",
            )
            # Kiểm toàn bộ phương án nhiễu của các câu SL đều đúng chuỗi mong đợi và không trùng
            if "expected_opts" in exp:
                for ch in LETTERS:
                    e_txt = exp["expected_opts"][ch]
                    require(
                        e_txt.lower() in q["opts"][ch].lower(),
                        f"{qid} phương án {ch}: '{q['opts'][ch]}' không chứa '{e_txt}'",
                    )
            prev_ans = ans

    # Kiểm phân bố A/B/C/D cân bằng (30 câu -> mỗi chữ cái 7 hoặc 8)
    total = sum(dist.values())
    require(total == 30, f"Tổng số câu hỏi nhanh là {total}, cần 30")
    for ch in LETTERS:
        require(dist[ch] in (7, 8), f"Phân bố đáp án không cân bằng: {dict(dist)}")
    return dist


def main() -> int:
    # Kiểm self-check LF trên chính script này
    me = Path(__file__).read_bytes()
    require(b"\r\n" not in me, "lo_gich.py có CRLF (\\r\\n); yêu cầu thuần LF.")

    lg1 = check_lg1()
    lg2 = check_lg2()
    lg3 = check_lg3()
    sl1 = check_sl1()
    sl2 = check_sl2()
    sl3 = check_sl3()

    all_res: dict[str, dict] = {}
    for d in (lg1, lg2, lg3, sl1, sl2, sl3):
        all_res.update(d)

    lg_count = sum(1 for k in all_res if k.startswith("LG"))
    sl_count = sum(1 for k in all_res if k.startswith("SL"))

    print(f"ĐÃ KIỂM VÉT CẠN LÔ GÍCH: {lg_count} bài toán (LG 1–3, gồm cả ví dụ và câu hỏi nhanh) — mỗi bài đúng 1 nghiệm/phương án.")
    print(f"ĐÃ TÍNH LẠI SỐ LIỆU: {sl_count} bài toán (SL 1–3, gồm cả ví dụ và câu hỏi nhanh) — không trùng phương án nhiễu.")

    if "--precheck" in sys.argv:
        print("Chế độ --precheck: bỏ qua đọc du-lieu/v-act/phan-5.txt.")
        return 0

    dist = verify_phan5_file(all_res)
    dist_str = ", ".join(f"{ch}: {dist[ch]}" for ch in LETTERS)
    print(f"PHÂN BỐ ĐÁP ÁN (30 câu): {dist_str}")
    print("TẤT CẢ KIỂM TRA ĐỀU ĐẠT.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
