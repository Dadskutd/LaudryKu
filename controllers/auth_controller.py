"""controller - login dan pengelolaan akun petugas (validasi input + aturan bisnis)."""

# library untuk mengubah password menjadi hash
import hashlib

# mengambil model petugas untuk mengakses data di database
from model.petugas_model import PetugasModel


# fungsi untuk mengubah password menjadi hash sha-256
def hash_password(password):
    # password diubah dulu menjadi bytes, lalu dibuat hash
    # supaya password tidak disimpan dalam bentuk aslinya
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# controller untuk mengatur proses login petugas
class AuthController:

    def __init__(self):
        # membuat objek model petugas agar bisa mengambil data akun
        self.model = PetugasModel()

    # proses untuk mengecek username dan password saat login
    def login(self, username, password):

        # mengecek apakah username atau password masih kosong
        if not username.strip() or not password:
            raise ValueError("Username dan password wajib diisi.")

        # mencari akun berdasarkan username dan password yang sudah di-hash
        petugas = self.model.cari_login(
            username.strip(),
            hash_password(password)
        )

        # kalau akun tidak ditemukan, berarti login gagal
        if petugas is None:
            raise ValueError("Username atau password salah.")

        # kalau berhasil, data petugas dikembalikan
        return petugas


# controller untuk mengatur data akun petugas
class PetugasController:

    def __init__(self, petugas_login):
        # membuat objek model untuk mengakses data petugas
        self.model = PetugasModel()

        # menyimpan data akun petugas yang sedang login
        self.login = petugas_login

    # mengambil semua data petugas dari database
    def daftar(self):
        return self.model.semua()

    # mengecek apakah username dan nama sudah diisi dengan benar
    def _cek(self, username, nama):

        # username dan nama tidak boleh kosong
        if not username.strip() or not nama.strip():
            raise ValueError("Nama dan username wajib diisi.")

        # username tidak boleh menggunakan spasi
        if " " in username.strip():
            raise ValueError("Username tidak boleh mengandung spasi.")

    # proses untuk menambahkan akun petugas baru
    def tambah(self, username, password, nama):

        # mengecek username dan nama sebelum disimpan
        self._cek(username, nama)

        # password harus memiliki minimal 6 karakter
        if len(password) < 6:
            raise ValueError("Password minimal 6 karakter.")

        # menyimpan akun baru ke database
        # password diubah menjadi hash sebelum dikirim ke model
        self.model.tambah(
            username.strip(),
            hash_password(password),
            nama.strip()
        )

    # proses untuk mengubah data akun petugas
    def ubah(self, id_petugas, username, password, nama):

        # memastikan akun sudah dipilih dari tabel
        if id_petugas is None:
            raise ValueError("Pilih petugas dari tabel dulu.")

        # mengecek kembali username dan nama
        self._cek(username, nama)

        # kalau password diisi, minimal harus 6 karakter
        if password and len(password) < 6:
            raise ValueError("Password minimal 6 karakter.")

        # menyimpan perubahan data akun petugas
        # kalau password diisi, password akan di-hash
        # kalau kosong, password lama tetap digunakan
        self.model.ubah(
            id_petugas,
            username.strip(),
            nama.strip(),
            hash_password(password) if password else None
        )

    # proses untuk menghapus akun petugas
    def hapus(self, id_petugas):

        # memastikan akun yang akan dihapus sudah dipilih
        if id_petugas is None:
            raise ValueError("Pilih petugas dari tabel dulu.")

        # akun yang sedang digunakan tidak boleh dihapus
        if id_petugas == self.login["id_petugas"]:
            raise ValueError("Akun yang sedang dipakai tidak boleh dihapus.")

        # menghapus data petugas melalui model
        self.model.hapus(id_petugas)