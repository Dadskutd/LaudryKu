"""MODELS - kelas induk abstrak untuk semua model (akses data)."""
from abc import ABC, abstractmethod

from config.database import db
from utils.validasi import ValidasiError


class BaseModel(ABC):
    """Berisi operasi umum yang sama untuk semua tabel: semua, cari_id, hapus."""

    TABEL = ""          # diisi oleh kelas turunan, contoh: "pelanggan"
    KOLOM_ID = ""       # diisi oleh kelas turunan, contoh: "id_pelanggan"

    def __init__(self, database=None):
        # bila tidak diberi database, pakai objek db bersama dari config/database.py
        self._db = database if database is not None else db

    @abstractmethod
    def _ke_entitas(self, row):
        """Mengubah satu baris database menjadi objek entity."""

    @abstractmethod
    def tambah(self, entitas):
        """Menyimpan entity baru ke database."""

    @abstractmethod
    def ubah(self, entitas):
        """Memperbarui entity yang sudah ada."""

    def semua(self):
        rows = self._db.ambil(f"SELECT * FROM {self.TABEL} ORDER BY {self.KOLOM_ID}")
        return [self._ke_entitas(r) for r in rows]

    def cari_id(self, id_):
        row = self._db.ambil_satu(f"SELECT * FROM {self.TABEL} WHERE {self.KOLOM_ID} = ?", (id_,))
        return self._ke_entitas(row) if row else None

    def hapus(self, id_):
        self._db.jalankan(f"DELETE FROM {self.TABEL} WHERE {self.KOLOM_ID} = ?", (id_,))

    def _pastikan_id(self, entitas):
        if entitas.id is None:
            raise ValidasiError("Data ini belum tersimpan di database (id masih kosong).")