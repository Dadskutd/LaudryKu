"""MODELS - DetailTransaksiModel."""
from entities.detail_transaksi import DetailTransaksi
from models.base_model import BaseModel
from models.layanan_model import LayananModel


class DetailTransaksiModel(BaseModel):
    TABEL = "detail_transaksi"
    KOLOM_ID = "id_detail"

    def __init__(self, database=None):
        super().__init__(database)
        self._layanan_model = LayananModel(self._db)

    def _ke_entitas(self, row):
        layanan = self._layanan_model.cari_id(row["id_layanan"])
        return DetailTransaksi(layanan, row["berat_atau_jumlah"], row["id_detail"], row["subtotal"])

    def per_transaksi(self, id_transaksi):
        """Semua detail milik satu transaksi."""
        rows = self._db.ambil("SELECT * FROM detail_transaksi WHERE id_transaksi = ? ORDER BY id_detail",
                              (id_transaksi,))
        return [self._ke_entitas(r) for r in rows]

    def tambah(self, detail, id_transaksi=None):
        """Menambah satu detail ke transaksi yang sudah tersimpan (id_transaksi wajib diisi)."""
        self._db.jalankan(
            "INSERT INTO detail_transaksi (id_transaksi, id_layanan, berat_atau_jumlah, subtotal) "
            "VALUES (?, ?, ?, ?)",
            (id_transaksi, detail.layanan.id, detail.berat_atau_jumlah, detail.subtotal))
        return detail

    def ubah(self, detail):
        self._pastikan_id(detail)
        self._db.jalankan(
            "UPDATE detail_transaksi SET berat_atau_jumlah = ?, subtotal = ? WHERE id_detail = ?",
            (detail.berat_atau_jumlah, detail.subtotal, detail.id))