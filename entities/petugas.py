"""ENTITIES - kelas Petugas."""
from entities.entitas import Entitas
from utils.keamanan import Keamanan
from utils.validasi import Validasi, ValidasiError


class Petugas(Entitas):
    def __init__(self, username, nama, password_hash="", id_petugas=None):
        super().__init__(id_petugas)
        self.username = username
        self.nama = nama
        self.__password_hash = password_hash

    @property
    def username(self):
        return self.__username

    @username.setter
    def username(self, nilai):
        teks = Validasi.wajib_isi(nilai, "Username")
        if " " in teks:
            raise ValidasiError("Username tidak boleh mengandung spasi.")
        self.__username = teks

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = Validasi.wajib_isi(nilai, "Nama petugas")

    @property
    def password_hash(self):
        """Hanya bisa dibaca (tidak ada setter), dipakai model untuk menyimpan ke database."""
        return self.__password_hash

    def atur_password(self, password_polos):
        """Mengganti password: divalidasi lalu disimpan dalam bentuk hash."""
        if len(str(password_polos or "")) < 6:
            raise ValidasiError("Password minimal 6 karakter.")
        self.__password_hash = Keamanan.hash_password(password_polos)

    def cek_password(self, password_polos):
        """True bila password yang diketik cocok (dipakai saat login)."""
        return Keamanan.cocok(str(password_polos or ""), self.__password_hash)

    def ke_dict(self):
        # password_hash sengaja tidak ikut, supaya tidak bocor ke tampilan
        return {"id_petugas": self.id, "username": self.username, "nama": self.nama}

    @classmethod
    def dari_row(cls, row):
        return cls(row["username"], row["nama"], row["password"], row["id_petugas"])