"""ENTITIES - kelas Layanan."""
from entities.entitas import Entitas
from utils.validasi import Validasi


class Layanan(Entitas):
    JENIS = ("Kiloan", "Satuan", "Express")

    def __init__(self, nama_layanan, jenis_layanan, harga, estimasi_hari=2, id_layanan=None):
        super().__init__(id_layanan)
        self.nama_layanan = nama_layanan
        self.jenis_layanan = jenis_layanan
        self.harga = harga
        self.estimasi_hari = estimasi_hari

    @property
    def nama_layanan(self):
        return self.__nama_layanan

    @nama_layanan.setter
    def nama_layanan(self, nilai):
        self.__nama_layanan = Validasi.wajib_isi(nilai, "Nama layanan")

    @property
    def jenis_layanan(self):
        return self.__jenis_layanan

    @jenis_layanan.setter
    def jenis_layanan(self, nilai):
        self.__jenis_layanan = Validasi.pilihan(nilai, self.JENIS, "Jenis layanan")

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        self.__harga = int(Validasi.bilangan_positif(nilai, "Harga"))

    @property
    def estimasi_hari(self):
        return self.__estimasi_hari

    @estimasi_hari.setter
    def estimasi_hari(self, nilai):
        self.__estimasi_hari = int(Validasi.bilangan_positif(nilai, "Estimasi hari"))

    def hitung_biaya(self, jumlah):
        """Harga x berat (kg) atau jumlah (pcs), dibulatkan ke rupiah."""
        jumlah = Validasi.bilangan_positif(jumlah, "Berat/jumlah")
        return int(round(self.__harga * jumlah))

    def ke_dict(self):
        return {"id_layanan": self.id, "nama_layanan": self.nama_layanan,
                "jenis_layanan": self.jenis_layanan, "harga": self.harga,
                "estimasi_hari": self.estimasi_hari}

    @classmethod
    def dari_row(cls, row):
        return cls(row["nama_layanan"], row["jenis_layanan"],
                   row["harga_per_kg_atau_pcs"], row["estimasi_hari"], row["id_layanan"])