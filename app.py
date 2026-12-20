"""app.py - Điểm khởi động game đoán số. Chạy: python app.py"""

import tkinter as tk
import logic
from csdl import CoSoDuLieu
from man_choi import ManHinhChoi
from man_ho_so import ManHinhHoSo
from widgets import (CHU, CHU_MO, NEN, NEN_PHU, PANEL, PANEL_SANG, VIEN, VANG, XANH_DUONG,
                     XANH_LA, BoCaiDat, NutBam, The, ap_dung_kieu, khung, nhan)


class ManHinhMenu(tk.Frame):
    """Màn hình chọn chế độ trước khi vào game."""

    def __init__(self, cha, ung):
        super().__init__(cha, bg=NEN)
        self.db = ung.db
        card = khung(self, NEN_PHU, pad=(28, 24), vien=VIEN)
        card.place(relx=0.5, rely=0.5, anchor="center", width=560)

        nhan(card, "🎯 ĐOÁN SỐ BÍ MẬT", XANH_DUONG, 24, True, nen=NEN_PHU)
        nhan(card, "Trúng bao nhiêu số? Đúng vị trí bao nhiêu số?", CHU_MO, 10, nen=NEN_PHU, pady=(2, 16))

        hang_ten = khung(card, PANEL, pad=(12, 7), vien=VIEN, pack={"fill": "x", "pady": (0, 16)})
        nhan(hang_ten, "👤 Tên người chơi:", CHU, 10, True, nen=PANEL, side="left")
        tk.Entry(hang_ten, textvariable=ung.ten, font=("Segoe UI", 11), bg=PANEL_SANG, fg=CHU,
                 insertbackground=CHU, relief="flat").pack(side="left", fill="x", expand=True, padx=(10, 0), ipady=3)

        nhan(card, "CHỌN CHẾ ĐỘ CHƠI NHANH", VANG, 11, True, nen=NEN_PHU, pady=(0, 8))
        luoi = khung(card, NEN_PHU, pack={"fill": "x"})
        self.the = []
        for i, (ten_cd, n, trung) in enumerate(logic.CHE_DO):
            the = The(luoi, lambda t=ten_cd, n=n, tr=trung: ung.hien("choi", t, n, tr),
                      [(ten_cd, XANH_LA, 15, True), (logic.mo_ta_muc(n, trung), CHU, 10, False), ("", CHU_MO, 9, False)])
            the.grid(row=i // 2, column=i % 2, padx=6, pady=6, sticky="nsew")
            luoi.columnconfigure(i % 2, weight=1)
            self.the.append((the, n, trung))

        tuy = khung(card, PANEL, pad=(14, 10), vien=VIEN, pack={"fill": "x", "pady": (12, 18)})
        nhan(tuy, "⚙ Tùy chỉnh:", XANH_DUONG, 10, True, nen=PANEL, side="left", padx=(0, 8))
        cai_dat = BoCaiDat(tuy, side="left")
        NutBam(tuy, "Chơi ➜", lambda: ung.hien("choi", "Tùy chỉnh", *cai_dat.lay()), XANH_LA, co=10, pad=(12, 4), side="right")

        cuoi = khung(card, NEN_PHU, pack={})
        for so_tab, ten_nut in enumerate(("📜 Lịch sử", "🏆 Xếp hạng")):
            NutBam(cuoi, ten_nut, lambda t=so_tab: ung.hien("ho_so", t), PANEL_SANG, CHU, 10, (14, 6), side="left", padx=5)

    def mo(self):
        for the, n, trung in self.the:
            the.nhan[2].config(text="🏆 " + logic.mo_ky_luc(self.db.ky_luc(n, trung)))


class UngDung:
    def __init__(self, goc, db=None):
        self.goc, self.db = goc, db or CoSoDuLieu()
        self.ten = tk.StringVar(value="Người chơi")
        goc.title("Game Đoán Số Bí Mật")
        goc.configure(bg=NEN)
        goc.geometry(f"720x660+{(goc.winfo_screenwidth() - 720) // 2}+{max(0, (goc.winfo_screenheight() - 660) // 3)}")
        goc.resizable(False, False)
        ap_dung_kieu(goc)
        self.man = {"menu": ManHinhMenu(goc, self), "choi": ManHinhChoi(goc, self), "ho_so": ManHinhHoSo(goc, self)}
        self.hien_tai = None
        self.hien("menu")
        goc.protocol("WM_DELETE_WINDOW", self.thoat)

    def hien(self, ten_man_hinh, *tham_so):
        if self.hien_tai:
            self.hien_tai.pack_forget()
        self.hien_tai = self.man[ten_man_hinh]
        self.hien_tai.mo(*tham_so)
        self.hien_tai.pack(fill="both", expand=True)

    def thoat(self):
        self.db.dong()
        self.goc.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    UngDung(root)
    root.mainloop()
