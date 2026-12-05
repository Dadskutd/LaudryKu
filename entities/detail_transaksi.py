"""ENTITIES - kelas DetailTransaksi (satu baris layanan di dalam transaksi)."""
from entities.entitas import Entitas
from utils.validasi import Validasi


class DetailTransaksi(Entitas):
    def __init__(self, layanan, berat_atau_jumlah, id_detail=None, subtotal=None):
        super().__init__(id_detail)
        self.__layanan = layanan                # asosiasi: detail merujuk ke satu Layanan
        self.__subtotal = 0
        self.berat_atau_jumlah = berat_atau_jumlah   # setter otomatis menghitung subtotal
        if subtotal is not None:
            # data dari database: pertahankan subtotal yang tersimpan (harga layanan bisa berubah di kemudian hari)
            self.__subtotal = int(subtotal)

    @property
    def layanan(self):
        return self.__layanan

    @property
    def berat_atau_jumlah(self):
        return self.__berat_atau_jumlah

    @berat_atau_jumlah.setter
    def berat_atau_jumlah(self, nilai):
        self.__berat_atau_jumlah = Validasi.bilangan_positif(nilai, "Berat/jumlah")
        self.hitung_subtotal()

    @property
    def subtotal(self):
        return self.__subtotal

    def hitung_subtotal(self):
        self.__subtotal = self.__layanan.hitung_biaya(self.__berat_atau_jumlah)
        return self.__subtotal

    def ke_dict(self):
        return {"id_detail": self.id, "id_layanan": self.__layanan.id,
                "nama_layanan": self.__layanan.nama_layanan,
                "berat_atau_jumlah": self.berat_atau_jumlah, "subtotal": self.subtotal}