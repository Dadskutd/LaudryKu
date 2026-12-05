"""MODELS - PelangganModel."""
from entities.pelanggan import Pelanggan
from models.base_model import BaseModel


class PelangganModel(BaseModel):
    TABEL = "pelanggan"
    KOLOM_ID = "id_pelanggan"

    def _ke_entitas(self, row):
        return Pelanggan.dari_row(row)

    def semua(self, cari=""):
        """Semua pelanggan; bila 'cari' diisi, cocokkan dengan nama atau nomor HP."""
        if cari.strip():
            pola = f"%{cari.strip()}%"
            rows = self._db.ambil("SELECT * FROM pelanggan WHERE nama LIKE ? OR no_hp LIKE ? ORDER BY nama",
                                  (pola, pola))
        else:
            rows = self._db.ambil("SELECT * FROM pelanggan ORDER BY nama")
        return [self._ke_entitas(r) for r in rows]

    def tambah(self, pelanggan):
        pelanggan.id = self._db.jalankan(
            "INSERT INTO pelanggan (nama, no_hp, alamat) VALUES (?, ?, ?)",
            (pelanggan.nama, pelanggan.no_hp, pelanggan.alamat))
        return pelanggan

    def ubah(self, pelanggan):
        self._pastikan_id(pelanggan)
        self._db.jalankan(
            "UPDATE pelanggan SET nama = ?, no_hp = ?, alamat = ? WHERE id_pelanggan = ?",
            (pelanggan.nama, pelanggan.no_hp, pelanggan.alamat, pelanggan.id))