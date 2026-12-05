"""controller untuk mengelola akun petugas."""

# menghubungkan controller dengan entity, model, dan validasi
from entities.petugas import Petugas
from models.petugas_model import PetugasModel
from utils.validasi import ValidasiError


class PetugasController:

    # menyiapkan model dan data petugas yang sedang login
    def __init__(self, petugas_login=None, model=None):
        self.model = model or PetugasModel()
        self.petugas_login = petugas_login

    # mengambil semua akun petugas tanpa menampilkan password
    def daftar(self):
        return self.model.semua()

    # mengambil id petugas yang sedang login
    def _id_login(self):
        if self.petugas_login is None:
            return None

        # mengecek apakah data login berbentuk dictionary
        if isinstance(self.petugas_login, dict):
            return self.petugas_login.get("id_petugas")

        # mengambil id langsung dari objek petugas
        return getattr(self.petugas_login, "id", None)

    # menambahkan akun petugas baru
    def tambah(self, username, password, nama):

        # membuat objek petugas dan mengecek data yang dimasukkan
        petugas = Petugas(username, nama)

        # mengatur password sebelum akun disimpan
        petugas.atur_password(password)

        return self.model.tambah(petugas)

    # mengubah data akun petugas yang sudah ada
    def ubah(self, id_petugas, username, password, nama):

        # memastikan petugas sudah dipilih
        if id_petugas is None:
            raise ValidasiError("Pilih petugas dari tabel dulu.")

        # mengambil data petugas lama berdasarkan id
        petugas_lama = self.model.cari_id(id_petugas)

        if petugas_lama is None:
            raise ValidasiError("Data petugas tidak ditemukan.")

        # kalau password kosong, password lama tetap digunakan
        petugas_baru = Petugas(username, nama, petugas_lama.password_hash, id_petugas)

        # mengganti password hanya kalau kolom password diisi
        if str(password or ""):
            petugas_baru.atur_password(password)

        return self.model.ubah(petugas_baru)

    # menghapus akun petugas dari sistem
    def hapus(self, id_petugas):

        # memastikan petugas sudah dipilih
        if id_petugas is None:
            raise ValidasiError("Pilih petugas dari tabel dulu.")

        # mencegah petugas menghapus akun yang sedang digunakan
        if id_petugas == self._id_login():
            raise ValidasiError("Akun yang sedang dipakai tidak boleh dihapus.")

        # memastikan data petugas masih tersedia
        if self.model.cari_id(id_petugas) is None:
            raise ValidasiError("Data petugas tidak ditemukan.")

        return self.model.hapus(id_petugas)