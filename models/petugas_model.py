"""MODELS - PetugasModel."""
from entities.petugas import Petugas
from models.base_model import BaseModel
from utils.validasi import ValidasiError


class PetugasModel(BaseModel):
    TABEL = "petugas"
    KOLOM_ID = "id_petugas"

    def _ke_entitas(self, row):
        return Petugas.dari_row(row)

    def cari_username(self, username):
        """Dipakai saat login. Mengembalikan Petugas atau None."""
        row = self._db.ambil_satu("SELECT * FROM petugas WHERE username = ?", (username,))
        return self._ke_entitas(row) if row else None

    def tambah(self, petugas):
        if not petugas.password_hash:
            raise ValidasiError("Password petugas belum diatur.")
        petugas.id = self._db.jalankan(
            "INSERT INTO petugas (username, password, nama) VALUES (?, ?, ?)",
            (petugas.username, petugas.password_hash, petugas.nama))
        return petugas

    def ubah(self, petugas):
        self._pastikan_id(petugas)
        self._db.jalankan(
            "UPDATE petugas SET username = ?, password = ?, nama = ? WHERE id_petugas = ?",
            (petugas.username, petugas.password_hash, petugas.nama, petugas.id))