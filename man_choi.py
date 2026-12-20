"""man_choi.py - Màn hình chơi game với các ô số gợi ý tách khối trực quan."""

import sqlite3
import time
import tkinter as tk
from tkinter import messagebox
import logic
from widgets import (COT_LUOT, CHU, CHU_MO, DO, NEN, NEN_PHU, PANEL, PANEL_SANG, VIEN, VANG,
                     XANH_DUONG, XANH_LA, Bang, NutBam, khung, nhan)


class ManHinhChoi(tk.Frame):
    def __init__(self, cha, ung):
        super().__init__(cha, bg=NEN)
        self.ung, self.db = ung, ung.db
        self.dang_choi, self.id_dong_ho, self.o_so = False, None, []

        # Thanh tiêu đề
        dau = khung(self, PANEL, pad=(16, 10), vien=VIEN, pack={"fill": "x", "padx": 20, "pady": (14, 10)})
        NutBam(dau, "← Menu", self.ve_menu, PANEL_SANG, CHU, 10, (10, 4), side="left")
        self.nhan_che_do = nhan(dau, "", XANH_DUONG, 12, True, nen=PANEL, side="right")

        # Các ô số bí mật ([?] [?] [7] [?])
        self.khung_o = khung(self, pack={"pady": (10, 6)})

        # Khung nhập dự đoán
        nhap = khung(self, pack={"pady": 6})
        self.o_nhap = tk.Entry(
            nhap, font=("Consolas", 22, "bold"), width=11, justify="center", bg=PANEL, fg=CHU,
            insertbackground=CHU, relief="flat", highlightbackground=XANH_DUONG, highlightthickness=1,
            disabledbackground=NEN_PHU, disabledforeground=CHU_MO,
            validate="key", validatecommand=(self.register(self.kiem_tra_go), "%P"))
        self.o_nhap.pack(side="left", padx=(0, 10), ipady=5)
        self.o_nhap.bind("<Return>", lambda e: self.doan())
        self.nut_doan = NutBam(nhap, "ĐOÁN", self.doan, XANH_DUONG, co=12, pad=(18, 9), side="left", padx=(0, 8))
        self.nut_goi_y = NutBam(nhap, "💡 Gợi ý", self.goi_y, VANG, co=11, pad=(12, 9), side="left")

        self.nhan_thong_bao = nhan(self, "", CHU_MO, 11, True, cao=2, pady=(2, 4))

        # Thanh chỉ số
        tt = khung(self, PANEL, pad=(14, 7), vien=VIEN, pack={"fill": "x", "padx": 20, "pady": (0, 8)})
        self.nhan_luot = nhan(tt, "", VANG, 10, True, nen=PANEL, side="left")
        self.nhan_dong_ho = nhan(tt, "", XANH_DUONG, 10, True, nen=PANEL, side="left", padx=22)
        self.nhan_ky_luc = nhan(tt, "", CHU_MO, 10, nen=PANEL, side="right")

        self.bang = Bang(self, COT_LUOT, so_dong=9, pady=(0, 12))

        cuoi = khung(self)
        cuoi.pack()
        NutBam(cuoi, "↻ Ván mới", self.van_moi, XANH_LA, co=10, side="left", padx=6)
        self.nut_bo_cuoc = NutBam(cuoi, "Bỏ cuộc & xem đáp án", self.bo_cuoc, DO, co=10, side="left", padx=6)
        self.nut = (self.nut_doan, self.nut_goi_y, self.nut_bo_cuoc)

    def kiem_tra_go(self, noi_dung):
        return all(c in logic.CHU_SO for c in noi_dung) and len(noi_dung) <= self.n

    def mo(self, che_do, n, trung):
        self.n, self.trung = n, trung
        self.nhan_che_do.config(text=f"{che_do}  •  {logic.mo_ta_muc(n, trung)}")
        self.van_moi()

    def van_moi(self):
        self.bi_mat = logic.tao_so_bi_mat(self.n, self.trung)
        self.cac_luot, self.da_lo, self.so_goi_y, self.dang_choi = [], set(), 0, True
        for w in self.khung_o.winfo_children():
            w.destroy()
        self.o_so = [tk.Label(self.khung_o, text="?", font=("Consolas", 20, "bold"), width=2,
                              bg=PANEL, fg=CHU_MO, pady=4, highlightbackground=VIEN, highlightthickness=1)
                     for _ in range(self.n)]
        for lb in self.o_so:
            lb.pack(side="left", padx=4)

        self.bang.xoa()
        self.o_nhap.config(state="normal", width=max(self.n + 2, 8))
        self.o_nhap.delete(0, tk.END)
        self.o_nhap.focus()
        for nut in self.nut:
            nut.dat_bat(True)
        self.thong_bao("Nhập số dự đoán và nhấn Enter", CHU_MO)
        self.cap_nhat()
        self.dung_dong_ho()
        self.bat_dau = time.monotonic()
        self.chay_dong_ho()

    def ve_menu(self):
        if self.dang_choi and self.cac_luot and not messagebox.askyesno("Về menu", "Ván đang chơi sẽ không được lưu. Về menu?"):
            return
        self.dang_choi = False
        self.dung_dong_ho()
        self.ung.hien("menu")

    def chay_dong_ho(self):
        if self.dang_choi:
            self.nhan_dong_ho.config(text=f"⏱ {logic.dinh_dang_thoi_gian(time.monotonic() - self.bat_dau)}")
            self.id_dong_ho = self.after(500, self.chay_dong_ho)

    def dung_dong_ho(self):
        if self.id_dong_ho:
            self.after_cancel(self.id_dong_ho)
            self.id_dong_ho = None

    def thong_bao(self, noi_dung, mau):
        self.nhan_thong_bao.config(text=noi_dung, fg=mau)

    def cap_nhat(self):
        for i, lb in enumerate(self.o_so):
            if i in self.da_lo:
                lb.config(text=self.bi_mat[i], fg=VANG, highlightbackground=VANG)
            else:
                lb.config(text="?", fg=CHU_MO, highlightbackground=VIEN)
        self.nut_goi_y.config(text=f"💡 Gợi ý ({self.so_goi_y}/{logic.so_goi_y_toi_da(self.n)})")
        self.nhan_luot.config(text=f"🎯 Lần đoán: {len(self.cac_luot)}")
        self.nhan_ky_luc.config(text="🏆 Kỷ lục: " + logic.mo_ky_luc(self.db.ky_luc(self.n, self.trung)))

    def doan(self):
        if not self.dang_choi:
            return
        so_doan = self.o_nhap.get().strip()
        loi = logic.kiem_tra_hop_le(so_doan, self.n, self.trung)
        if loi:
            self.thong_bao(loi, DO)
            return
        trung, vi_tri = logic.tinh_ket_qua(self.bi_mat, so_doan)
        self.cac_luot.append((so_doan, trung, vi_tri))
        thang = so_doan == self.bi_mat
        self.bang.them((len(self.cac_luot), so_doan, trung, vi_tri), "thang" if thang else "")
        self.o_nhap.delete(0, tk.END)
        self.cap_nhat()
        self.thong_bao(f"{so_doan}: trúng {trung} số, đúng vị trí {vi_tri} số", XANH_DUONG)
        if thang:
            self.xu_ly_thang()

    def goi_y(self):
        if not self.dang_choi:
            return
        toi_da = logic.so_goi_y_toi_da(self.n)
        if self.so_goi_y >= toi_da:
            self.thong_bao(f"Đã dùng hết {toi_da} gợi ý của ván này!", DO)
            return
        self.da_lo.add(logic.chon_vi_tri_goi_y(self.n, self.da_lo))
        self.so_goi_y += 1
        self.cap_nhat()
        self.thong_bao(f"Lưu ý: mỗi gợi ý bị cộng thêm {logic.PHAT_GOI_Y} điểm vào xếp hạng", VANG)

    def bo_cuoc(self):
        if self.dang_choi and messagebox.askyesno("Bỏ cuộc", "Xem đáp án sẽ tính ván này là thua. Bạn chắc chứ?"):
            self.ket_thuc(thang=False)
            self.thong_bao(f"Đáp án là {self.bi_mat}. Bấm 'Ván mới' để chơi tiếp!", VANG)

    def xu_ly_thang(self):
        cu = self.db.ky_luc(self.n, self.trung)
        so_luot = len(self.cac_luot)
        diem = logic.tinh_diem(so_luot, self.so_goi_y)
        ky_luc_moi = cu is None or diem < cu["diem"]
        self.ket_thuc(thang=True)
        self.thong_bao(f"Chính xác! Đúng sau {so_luot} lần ({logic.dinh_dang_thoi_gian(self.giay)}), {diem} điểm."
                       + (" 🏆 Kỷ lục mới!" if ky_luc_moi else ""), XANH_LA)
        self.update_idletasks()
        if messagebox.askyesno("Chúc mừng!", f"Bạn đoán đúng sau {so_luot} lần! Chơi ván mới nhé?"):
            self.van_moi()

    def ket_thuc(self, thang):
        self.dang_choi = False
        self.dung_dong_ho()
        self.giay = int(time.monotonic() - self.bat_dau)
        self.o_nhap.config(state="disabled")
        for nut in self.nut:
            nut.dat_bat(False)
        for i, lb in enumerate(self.o_so):
            lb.config(text=self.bi_mat[i], fg=XANH_LA if thang else DO, highlightbackground=XANH_LA if thang else DO)
        try:
            self.db.luu_van(self.ung.ten.get().strip()[:20] or "Người chơi", self.n, self.trung,
                            self.bi_mat, thang, self.so_goi_y, self.giay, self.cac_luot)
        except sqlite3.Error as loi:
            messagebox.showerror("Lỗi lưu dữ liệu", f"Không lưu được ván chơi:\n{loi}")
        self.cap_nhat()
