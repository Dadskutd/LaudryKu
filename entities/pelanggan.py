"""ENTITIES - kelas Pelanggan."""
from entities.entitas import Entitas
from utils.validasi import Validasi


class Pelanggan(Entitas):
    def __init__(self, nama, no_hp, alamat="", id_pelanggan=None):
        super().__init__(id_pelanggan)
        self.nama = nama            # lewat setter, jadi otomatis divalidasi
        self.no_hp = no_hp
        self.alamat = alamat

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = Validasi.wajib_isi(nilai, "Nama pelanggan")

    @property
    def no_hp(self):
        return self.__no_hp

    @no_hp.setter
    def no_hp(self, nilai):
        self.__no_hp = Validasi.nomor_hp(nilai)

    @property
    def alamat(self):
        return self.__alamat

    @alamat.setter
    def alamat(self, nilai):
        self.__alamat = str(nilai or "").strip()

    def ke_dict(self):
        return {"id_pelanggan": self.id, "nama": self.nama,
                "no_hp": self.no_hp, "alamat": self.alamat}

    @classmethod
    def dari_row(cls, row):
        """Membuat objek Pelanggan dari satu baris hasil query database."""
        return cls(row["nama"], row["no_hp"], row["alamat"], row["id_pelanggan"])