"""logic.py - Phần LOGIC thuần của game đoán số (tách biệt hoàn toàn khỏi UI & CSDL)."""

import random
from collections import Counter

CHU_SO = "0123456789"
MIN_CHU_SO, MAX_CHU_SO = 3, 15
PHAT_GOI_Y = 5  # mỗi lần dùng gợi ý bị cộng thêm 5 điểm (điểm càng thấp càng tốt)
CHE_DO = (("Dễ", 3, False), ("Thường", 4, False), ("Khó", 5, True), ("Cực khó", 8, True))


def tao_so_bi_mat(n, trung):
    if n>10:
        return "".join(random.sample(CHU_SO,k=n))
    return "".join(random.choices(CHU_SO, k=n) if trung else random.sample(CHU_SO, n))


def tinh_ket_qua(bi_mat, doan):
    return sum((Counter(bi_mat) & Counter(doan)).values()), sum(a == b for a, b in zip(bi_mat, doan))


def kiem_tra_hop_le(doan, n, trung):
    if len(doan) != n or not all(c in CHU_SO for c in doan):
        return f"Hãy nhập đúng {n} chữ số!"
    if not trung and len(set(doan)) != n:
        return "Chế độ này không cho phép chữ số trùng nhau!"
    return None


def so_goi_y_toi_da(n):
    return max(1, n // 3)


def chon_vi_tri_goi_y(n, da_lo):
    con_lai = [i for i in range(n) if i not in da_lo]
    return random.choice(con_lai) if con_lai else None


def dinh_dang_thoi_gian(giay):
    return f"{int(giay) // 60}:{int(giay) % 60:02d}"


def tinh_diem(so_luot, so_goi_y):
    """Điểm xếp hạng = số lượt đoán + PHAT_GOI_Y x số gợi ý đã dùng."""
    return so_luot + PHAT_GOI_Y * so_goi_y


def mo_ky_luc(dong):
    return f"{dong['diem']} điểm ({dong['nguoi_choi']})" if dong else "Chưa có"


def mo_ta_muc(n, trung):
    return f"{n} số • {'Có trùng' if trung else 'Không trùng'}"
