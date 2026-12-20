"""man_ho_so.py - Màn hình Hồ sơ gồm 2 tab: Lịch sử, Xếp hạng."""

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
import logic
from widgets import (COT_LUOT, CHU, CHU_MO, DO, NEN, NEN_PHU, PANEL, PANEL_SANG, VIEN,
                     VANG, XANH_DUONG, Bang, BoCaiDat, NutBam, khung, nhan)

def ngay(iso):
    return datetime.fromisoformat(iso).strftime("%d/%m/%Y %H:%M")


class TabBang(tk.Frame):
    TIEU_DE = GHI_CHU = ""
    COT, SO_DONG = (), 12

    def __init__(self, cha, db):
        super().__init__(cha, bg=NEN_PHU)
        self.db = db
        nhan(self, self.TIEU_DE, XANH_DUONG, 16, True, nen=NEN_PHU, pady=(14, 2))
        nhan(self, self.GHI_CHU, CHU_MO, 10, nen=NEN_PHU, pady=(0, 2))
        self.khung_tren = khung(self, NEN_PHU, pack={})
        self.bang = Bang(self, self.COT, self.SO_DONG, nen=NEN_PHU, pady=10)
        self.khung_duoi = khung(self, NEN_PHU, pack={})

    def lam_moi(self):
        self.bang.do(self.lay_hang())


class TabLichSu(TabBang):
    TIEU_DE, GHI_CHU = "LỊCH SỬ CÁC VÁN ĐÃ CHƠI", "Bấm đúp vào một ván để xem lại từng lượt đoán"
    COT = (("ngay", "Thời điểm", 145), ("ten", "Người chơi", 110), ("muc", "Chế độ", 155),
           ("luot", "Lần", 45), ("giay", "Thời gian", 75), ("gy", "Gợi ý", 55), ("kq", "Kết quả", 80))
    SO_DONG = 11

    def __init__(self, cha, db):
        super().__init__(cha, db)
        self.van = {}
        self.bang.tree.bind("<Double-1>", self.chi_tiet)
        NutBam(self.khung_duoi, "Xem chi tiết", self.chi_tiet, co=10, side="left", padx=6)
        NutBam(self.khung_duoi, "Xóa lịch sử", self.xoa, DO, co=10, side="left", padx=6)

    def lay_hang(self):
        self.van = {v["id"]: v for v in self.db.lay_lich_su()}
        return [((ngay(v["thoi_diem"]), v["nguoi_choi"], logic.mo_ta_muc(v["so_chu_so"], v["cho_phep_trung"]),
                  v["so_luot"], logic.dinh_dang_thoi_gian(v["thoi_gian_giay"]), v["so_goi_y"],
                  "Thắng" if v["thang"] else "Bỏ cuộc"), "thang" if v["thang"] else "thua", str(v["id"]))
                for v in self.van.values()]

    def xoa(self):
        if self.van and messagebox.askyesno("Xóa lịch sử", "Xóa TOÀN BỘ lịch sử, xếp hạng và thống kê?"):
            self.db.xoa_lich_su()
            self.lam_moi()

    def chi_tiet(self, _=None):
        chon = self.bang.tree.selection()
        if not chon:
            return
        v = self.van[int(chon[0])]
        cs = tk.Toplevel(self, bg=NEN_PHU)
        cs.title(f"Chi tiết ván #{v['id']}")
        cs.transient(self.winfo_toplevel())
        nhan(cs, f"Số bí mật: {v['bi_mat']}", VANG, 18, True, nen=NEN_PHU, font="Consolas", pady=(14, 0))
        nhan(cs, f"{v['nguoi_choi']}  •  {logic.mo_ta_muc(v['so_chu_so'], v['cho_phep_trung'])}  •  "
                 f"{'Thắng' if v['thang'] else 'Bỏ cuộc'}  •  {v['so_goi_y']} gợi ý", CHU_MO, 10, nen=NEN_PHU)
        bang = Bang(cs, COT_LUOT, 10, nen=NEN_PHU, padx=20, pady=14)
        for luot in self.db.lay_luot(v["id"]):
            bang.them(tuple(luot), "thang" if v["thang"] and luot["so_doan"] == v["bi_mat"] else "")


class TabXepHang(TabBang):
    TIEU_DE = "BẢNG XẾP HẠNG"
    GHI_CHU = f"Điểm = số lần đoán + {logic.PHAT_GOI_Y} x số gợi ý (điểm thấp xếp trên)"
    COT = (("hang", "Hạng", 55), ("ten", "Người chơi", 135), ("luot", "Lần đoán", 80), ("gy", "Gợi ý", 60),
           ("diem", "Điểm", 65), ("giay", "Thời gian", 80), ("ngay", "Ngày chơi", 140))

    def __init__(self, cha, db):
        super().__init__(cha, db)
        bo_loc = khung(self.khung_tren, PANEL, pad=(14, 6), vien=VIEN, pack={"pady": (8, 0)})
        self.cai_dat = BoCaiDat(bo_loc, khi_doi=self.lam_moi, side="left")
        self.nhan_trong = nhan(self.khung_duoi, "", CHU_MO, nen=NEN_PHU, pady=(0, 6))

    def lay_hang(self):
        ds = self.db.bang_xep_hang(*self.cai_dat.lay())
        self.nhan_trong.config(text="" if ds else "Chưa có ván nào ở mức này. Hãy chơi thử!")
        return [((f"#{h}", d["nguoi_choi"], d["so_luot"], d["so_goi_y"], d["diem"],
                  logic.dinh_dang_thoi_gian(d["thoi_gian_giay"]), ngay(d["thoi_diem"])),
                 "thang" if h == 1 else "", None) for h, d in enumerate(ds, 1)]


class ManHinhHoSo(tk.Frame):
    def __init__(self, cha, ung):
        super().__init__(cha, bg=NEN)
        NutBam(self, "← Menu", lambda: ung.hien("menu"), PANEL_SANG, CHU, 10, (12, 5), anchor="w", padx=16, pady=(12, 0))
        self.tab = ttk.Notebook(self)
        self.tab.pack(fill="both", expand=True, padx=12, pady=10)
        for ten, lop in (("📜 Lịch sử", TabLichSu), ("🏆 Xếp hạng", TabXepHang)):
            self.tab.add(lop(self.tab, ung.db), text=f"  {ten}  ")
        self.tab.bind("<<NotebookTabChanged>>", lambda e: self.lam_moi())

    def mo(self, so_tab=0):
        self.tab.select(so_tab)
        self.lam_moi()

    def lam_moi(self):
        self.tab.nametowidget(self.tab.select()).lam_moi()
