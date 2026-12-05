"""MODELS - LayananModel."""
from entities.layanan import Layanan
from models.base_model import BaseModel


class LayananModel(BaseModel):
    TABEL = "layanan"
    KOLOM_ID = "id_layanan"

    def _ke_entitas(self, row):
        return Layanan.dari_row(row)

    def tambah(self, layanan):
        layanan.id = self._db.jalankan(
            "INSERT INTO layanan (nama_layanan, jenis_layanan, harga_per_kg_atau_pcs, estimasi_hari) "
            "VALUES (?, ?, ?, ?)",
            (layanan.nama_layanan, layanan.jenis_layanan, layanan.harga, layanan.estimasi_hari))
        return layanan

    def ubah(self, layanan):
        self._pastikan_id(layanan)
        self._db.jalankan(
            "UPDATE layanan SET nama_layanan = ?, jenis_layanan = ?, harga_per_kg_atau_pcs = ?, "
            "estimasi_hari = ? WHERE id_layanan = ?",
            (layanan.nama_layanan, layanan.jenis_layanan, layanan.harga, layanan.estimasi_hari, layanan.id))