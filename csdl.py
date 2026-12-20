"""csdl.py - Lưu trữ lịch sử và bảng xếp hạng bằng SQLite."""

import sqlite3
from datetime import datetime
from pathlib import Path

import logic

DUONG_DAN = Path(__file__).with_name("doan_so.db")

TAO_BANG = """
CREATE TABLE IF NOT EXISTS van_choi (
    id INTEGER PRIMARY KEY AUTOINCREMENT, nguoi_choi TEXT NOT NULL, thoi_diem TEXT NOT NULL,
    so_chu_so INTEGER NOT NULL, cho_phep_trung INTEGER NOT NULL, bi_mat TEXT NOT NULL,
    so_luot INTEGER NOT NULL, so_goi_y INTEGER NOT NULL, thoi_gian_giay INTEGER NOT NULL,
    thang INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS luot_doan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    van_id INTEGER NOT NULL REFERENCES van_choi(id) ON DELETE CASCADE,
    lan INTEGER NOT NULL, so_doan TEXT NOT NULL, so_trung INTEGER NOT NULL, dung_vi_tri INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_luot_van ON luot_doan(van_id);
"""


class CoSoDuLieu:
    def __init__(self, duong_dan=DUONG_DAN):
        self.kn = sqlite3.connect(duong_dan)
        self.kn.row_factory = sqlite3.Row
        self.kn.execute("PRAGMA foreign_keys = ON")
        self.kn.executescript(TAO_BANG)

    def dong(self):
        self.kn.close()

    def _hoi(self, sql, *tham_so):
        return self.kn.execute(sql, tham_so).fetchall()

    def luu_van(self, nguoi_choi, n, trung, bi_mat, thang, so_goi_y, giay, cac_luot):
        with self.kn:
            van_id = self.kn.execute(
                "INSERT INTO van_choi (nguoi_choi, thoi_diem, so_chu_so, cho_phep_trung, bi_mat,"
                " so_luot, so_goi_y, thoi_gian_giay, thang) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (nguoi_choi, datetime.now().isoformat(timespec="seconds"), n, int(trung),
                 bi_mat, len(cac_luot), so_goi_y, int(giay), int(thang))).lastrowid
            self.kn.executemany(
                "INSERT INTO luot_doan (van_id, lan, so_doan, so_trung, dung_vi_tri) VALUES (?, ?, ?, ?, ?)",
                [(van_id, lan, *luot) for lan, luot in enumerate(cac_luot, 1)])
        return van_id

    def xoa_lich_su(self):
        with self.kn:
            self.kn.execute("DELETE FROM van_choi")

    def lay_lich_su(self, gioi_han=200):
        return self._hoi("SELECT * FROM van_choi ORDER BY id DESC LIMIT ?", gioi_han)

    def lay_luot(self, van_id):
        return self._hoi("SELECT lan, so_doan, so_trung, dung_vi_tri FROM luot_doan WHERE van_id = ? ORDER BY lan", van_id)

    def bang_xep_hang(self, n, trung, gioi_han=10):
        """Ván thắng; điểm = số lượt + PHAT_GOI_Y x số gợi ý (thấp xếp trên), bằng điểm thì nhanh hơn xếp trên."""
        return self._hoi(
            "SELECT nguoi_choi, so_luot, so_goi_y, so_luot + ? * so_goi_y AS diem, thoi_gian_giay, thoi_diem"
            " FROM van_choi WHERE thang = 1 AND so_chu_so = ? AND cho_phep_trung = ?"
            " ORDER BY diem, thoi_gian_giay LIMIT ?", logic.PHAT_GOI_Y, n, int(trung), gioi_han)

    def ky_luc(self, n, trung):
        dong = self.bang_xep_hang(n, trung, gioi_han=1)
        return dong[0] if dong else None
