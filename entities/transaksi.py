"""ENTITIES - kelas Transaksi (memiliki banyak DetailTransaksi = komposisi)."""
from entities.entitas import Entitas
from entities.detail_transaksi import DetailTransaksi
from utils.formatter import Formatter
from utils.validasi import Validasi, ValidasiError


class Transaksi(Entitas):
    URUTAN_STATUS = ["Baru", "Proses", "Selesai", "Diambil"]
    STATUS_BAYAR = ["Belum Lunas", "Lunas"]

    def __init__(self, pelanggan, petugas, tanggal_masuk=None, tanggal_selesai=None,
                 nota_id="", status_laundry="Baru", status_pembayaran="Belum Lunas",
                 id_transaksi=None):
        super().__init__(id_transaksi)
        self.__pelanggan = pelanggan
        self.__petugas = petugas
        self.__tanggal_masuk = tanggal_masuk or Formatter.hari_ini()
        self.__tanggal_selesai = tanggal_selesai or self.__tanggal_masuk
        self.__nota_id = nota_id
        self.__status_laundry = Validasi.pilihan(status_laundry, self.URUTAN_STATUS, "Status laundry")
        self.__status_pembayaran = Validasi.pilihan(status_pembayaran, self.STATUS_BAYAR, "Status pembayaran")
        self.__detail = []                      # komposisi: daftar DetailTransaksi milik transaksi ini
        self.__total_biaya = 0

    # ---------- properti (hanya baca) ----------
    @property
    def pelanggan(self):
        return self.__pelanggan

    @property
    def petugas(self):
        return self.__petugas

    @property
    def tanggal_masuk(self):
        return self.__tanggal_masuk

    @property
    def tanggal_selesai(self):
        return self.__tanggal_selesai

    @property
    def nota_id(self):
        return self.__nota_id

    @property
    def status_laundry(self):
        return self.__status_laundry

    @property
    def status_pembayaran(self):
        return self.__status_pembayaran

    @property
    def total_biaya(self):
        return self.__total_biaya

    @property
    def detail(self):
        return list(self.__detail)              # salinan, supaya daftar asli tidak diubah dari luar

    # ---------- detail layanan ----------
    def tambah_detail(self, layanan, berat_atau_jumlah):
        """Transaksi sendiri yang membuat DetailTransaksi (inilah komposisi)."""
        detail = DetailTransaksi(layanan, berat_atau_jumlah)
        self.__detail.append(detail)
        self.hitung_total()
        return detail

    def hapus_detail(self, posisi):
        if not 0 <= posisi < len(self.__detail):
            raise ValidasiError("Detail layanan tidak ditemukan.")
        self.__detail.pop(posisi)
        self.hitung_total()

    def muat_detail(self, daftar_detail):
        """Dipakai model saat membaca dari database: memasang detail yang sudah ada."""
        self.__detail = list(daftar_detail)
        self.hitung_total()    
    # ---------- logika bisnis ----------
    def hitung_total(self):
        self.__total_biaya = sum(d.subtotal for d in self.__detail)
        return self.__total_biaya

    def hitung_tanggal_selesai(self):
        """Tanggal selesai = tanggal masuk + estimasi layanan yang paling lama."""
        if not self.__detail:
            raise ValidasiError("Belum ada layanan di transaksi ini.")
        terlama = max(d.layanan.estimasi_hari for d in self.__detail)
        self.__tanggal_selesai = Formatter.tambah_hari(self.__tanggal_masuk, terlama)
        return self.__tanggal_selesai

    def buat_nota_id(self, urutan):
        """Contoh hasil: NOTA-20261126-001"""
        self.__nota_id = f"NOTA-{self.__tanggal_masuk.replace('-', '')}-{urutan:03d}"
        return self.__nota_id

    def ubah_status(self, status_baru):
        """Status hanya boleh maju satu langkah: Baru -> Proses -> Selesai -> Diambil."""
        Validasi.pilihan(status_baru, self.URUTAN_STATUS, "Status laundry")
        sekarang = self.URUTAN_STATUS.index(self.__status_laundry)
        if sekarang == len(self.URUTAN_STATUS) - 1:
            raise ValidasiError("Laundry sudah diambil, status tidak bisa diubah lagi.")
        berikutnya = self.URUTAN_STATUS[sekarang + 1]
        if status_baru != berikutnya:
            raise ValidasiError(f"Status '{self.__status_laundry}' hanya bisa dilanjutkan ke '{berikutnya}'.")
        self.__status_laundry = status_baru

    def tandai_lunas(self):
        if self.__status_pembayaran == "Lunas":
            raise ValidasiError("Transaksi ini sudah lunas.")
        self.__status_pembayaran = "Lunas"

    def terlambat(self, hari_ini=None):
        """True bila laundry belum selesai padahal tanggal selesai sudah lewat."""
        hari_ini = hari_ini or Formatter.hari_ini()
        belum_selesai = self.__status_laundry in ("Baru", "Proses")
        return belum_selesai and hari_ini > self.__tanggal_selesai

    def ke_dict(self):
        return {"id_transaksi": self.id, "nota_id": self.nota_id,
                "pelanggan": self.pelanggan.nama, "petugas": self.petugas.nama,
                "tanggal_masuk": self.tanggal_masuk, "tanggal_selesai": self.tanggal_selesai,
                "status_laundry": self.status_laundry, "status_pembayaran": self.status_pembayaran,
                "total_biaya": self.total_biaya, "detail": [d.ke_dict() for d in self.__detail]}