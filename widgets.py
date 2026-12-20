"""widgets.py - Hệ thống màu Catppuccin Mocha & các widget rút gọn."""

import tkinter as tk
from tkinter import ttk
import logic

NEN, NEN_PHU, PANEL, PANEL_SANG, VIEN = "#181825", "#1e1e2e", "#2a2b3d", "#3b3d54", "#45475a"
CHU, CHU_MO = "#cdd6f4", "#9399b2"
XANH_DUONG, XANH_LA, DO, VANG, TIM = "#89b4fa", "#a6e3a1", "#f38ba8", "#f9e2af", "#cba6f7"
FONT = "Segoe UI"

COT_LUOT = (("lan", "Lần", 65), ("so", "Số đã đoán", 200), ("trung", "Trúng số", 95), ("vitri", "Đúng vị trí", 115))


def khung(cha, nen=NEN, pad=(0, 0), vien=None, pack=None, **kw):
    if vien:
        kw.update(highlightbackground=vien, highlightthickness=1)
    f = tk.Frame(cha, bg=nen, padx=pad[0], pady=pad[1], **kw)
    if pack is not None:
        f.pack(**pack)
    return f


def nhan(cha, text="", mau=CHU, co=11, dam=False, nen=NEN, font=FONT, cao=None, **pack):
    lb = tk.Label(cha, text=text, bg=nen, fg=mau, font=(font, co, "bold" if dam else "normal"), height=cao)
    if pack:
        lb.pack(**pack)
    return lb


def ap_dung_kieu(goc):
    k = ttk.Style(goc)
    k.theme_use("clam")
    k.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=CHU, rowheight=30, font=("Consolas", 11), borderwidth=0)
    k.configure("Treeview.Heading", background=PANEL_SANG, foreground=XANH_DUONG, font=(FONT, 10, "bold"), borderwidth=0, relief="flat")
    k.map("Treeview", background=[("selected", VIEN)])
    k.configure("TNotebook", background=NEN, borderwidth=0)
    k.configure("TNotebook.Tab", background=PANEL, foreground=CHU_MO, padding=(20, 8), font=(FONT, 10, "bold"), borderwidth=0)
    k.map("TNotebook.Tab", background=[("selected", NEN_PHU)], foreground=[("selected", XANH_DUONG)])
    k.configure("Vertical.TScrollbar", background=PANEL_SANG, troughcolor=PANEL, bordercolor=PANEL, arrowcolor=CHU, relief="flat")


class NutBam(tk.Label):
    def __init__(self, cha, text, command, mau=XANH_DUONG, chu=NEN, co=11, pad=(15, 7), **pack):
        super().__init__(cha, text=text, bg=mau, fg=chu, font=(FONT, co, "bold"), padx=pad[0], pady=pad[1], cursor="hand2")
        self.mau, self.chu, self.bat = mau, chu, True
        sang = "#%02x%02x%02x" % tuple(min(255, int(mau[i:i + 2], 16) + 22) for i in (1, 3, 5))
        self.bind("<Button-1>", lambda e: command() if self.bat else None)
        self.bind("<Enter>", lambda e: self.bat and self.config(bg=sang))
        self.bind("<Leave>", lambda e: self.bat and self.config(bg=self.mau))
        if pack:
            self.pack(**pack)

    def dat_bat(self, bat):
        self.bat = bat
        self.config(bg=self.mau if bat else PANEL_SANG, fg=self.chu if bat else CHU_MO, cursor="hand2" if bat else "arrow")


class The(tk.Frame):
    def __init__(self, cha, command, dong):
        super().__init__(cha, bg=PANEL, padx=22, pady=12, cursor="hand2", highlightbackground=VIEN, highlightthickness=1)
        self.nhan = [nhan(self, t, m, c, d, nen=PANEL, pady=1) for t, m, c, d in dong]
        for w in (self, *self.nhan):
            w.bind("<Button-1>", lambda e: command())
            w.bind("<Enter>", lambda e: self._to_mau(PANEL_SANG, XANH_DUONG))
            w.bind("<Leave>", lambda e: self._to_mau(PANEL, VIEN))

    def _to_mau(self, nen, vien):
        self.config(bg=nen, highlightbackground=vien)
        for lb in self.nhan:
            lb.config(bg=nen)


class BoCaiDat(tk.Frame):
    def __init__(self, cha, nen=PANEL, khi_doi=None, **pack):
        super().__init__(cha, bg=nen)
        self.n, self.trung = tk.IntVar(value=4), tk.BooleanVar()
        nhan(self, "Số chữ số:", nen=nen, side="left")
        tk.Spinbox(self, from_=logic.MIN_CHU_SO, to=logic.MAX_CHU_SO, width=3, state="readonly",
                   textvariable=self.n, font=(FONT, 11, "bold"), justify="center", relief="flat",
                   readonlybackground=PANEL_SANG, fg=VANG, buttonbackground=PANEL_SANG).pack(side="left", padx=8)
        tk.Checkbutton(self, text="Cho phép trùng", variable=self.trung, bg=nen, fg=CHU,
                       selectcolor=PANEL_SANG, activebackground=nen, activeforeground=CHU,
                       font=(FONT, 10), cursor="hand2").pack(side="left")
        if khi_doi:
            for b in (self.n, self.trung):
                b.trace_add("write", lambda *_: khi_doi())
        if pack:
            self.pack(**pack)

    def lay(self):
        return self.n.get(), self.trung.get()


class Bang(tk.Frame):
    def __init__(self, cha, cot, so_dong=8, nen=NEN, **pack):
        super().__init__(cha, bg=nen)
        self.tree = ttk.Treeview(self, columns=[c[0] for c in cot], show="headings", height=so_dong)
        for ma, tieu_de, rong in cot:
            self.tree.heading(ma, text=tieu_de)
            self.tree.column(ma, width=rong, anchor="center", stretch=False)
        cuon = ttk.Scrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=cuon.set)
        self.tree.pack(side="left")
        cuon.pack(side="left", fill="y")
        self.tree.tag_configure("thang", foreground=XANH_LA)
        self.tree.tag_configure("thua", foreground=DO)
        if pack:
            self.pack(**pack)

    def xoa(self):
        self.tree.delete(*self.tree.get_children())

    def them(self, values, tag="", iid=None):
        self.tree.see(self.tree.insert("", "end", iid=iid, values=values, tags=(tag,) if tag else ()))

    def do(self, rows):
        self.xoa()
        for r in rows:
            self.them(*r)
        self.tree.yview_moveto(0)
