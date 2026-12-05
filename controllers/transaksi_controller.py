"""controller untuk mengatur transaksi, nota, dan pesan WhatsApp."""

# menghubungkan controller dengan entity, model, service, dan validasi
from entities.transaksi import Transaksi
from models.transaksi_model import TransaksiModel
from models.pelanggan_model import PelangganModel
from models.petugas_model import PetugasModel
from models.layanan_model import LayananModel
from services.struk_service import StrukService
from services.whatsapp_service import WhatsAppService
from utils.validasi import ValidasiError


class TransaksiController:

    # menyiapkan semua kebutuhan untuk mengelola transaksi
    def __init__(self, model=None, pelanggan_model=None, petugas_model=None,
                 layanan_model=None, struk_service=None, whatsapp_service=None):

        # membuat objek otomatis kalau belum dikirim dari luar
        self.model = model or TransaksiModel()
        self.pelanggan_model = pelanggan_model or PelangganModel()
        self.petugas_model = petugas_model or PetugasModel()
        self.layanan_model = layanan_model or LayananModel()
        self.struk_service = struk_service or StrukService()
        self.whatsapp_service = whatsapp_service or WhatsAppService()

    # mengambil semua data transaksi sekaligus melakukan pencarian
    def daftar(self, cari=""):
        return self.model.semua(str(cari or "").strip())

    # mencari transaksi berdasarkan id
    def cari_id(self, id_transaksi):
        if id_transaksi is None:
            raise ValidasiError("Pilih transaksi terlebih dahulu.")

        transaksi = self.model.cari_id(id_transaksi)

        if transaksi is None:
            raise ValidasiError("Transaksi tidak ditemukan.")

        return transaksi

    # membuat transaksi baru berdasarkan pelanggan, petugas, dan layanan
    def tambah(self, id_pelanggan, id_petugas, daftar_layanan):

        # memastikan pelanggan dan petugas sudah terdaftar
        pelanggan = self.pelanggan_model.cari_id(id_pelanggan)
        petugas = self.petugas_model.cari_id(id_petugas)

        if pelanggan is None:
            raise ValidasiError("Pelanggan tidak ditemukan.")

        if petugas is None:
            raise ValidasiError("Petugas tidak ditemukan.")

        # memastikan transaksi memiliki minimal satu layanan
        if not daftar_layanan:
            raise ValidasiError("Tambahkan minimal satu layanan ke transaksi.")

        # membuat transaksi baru dengan data pelanggan dan petugas
        transaksi = Transaksi(pelanggan, petugas)

        # memasukkan layanan yang dipilih ke detail transaksi
        for item in daftar_layanan:

            # format item: (id_layanan, berat_atau_jumlah)
            if isinstance(item, dict):
                id_layanan = item.get("id_layanan")
                jumlah = item.get("berat_atau_jumlah")
            else:
                id_layanan, jumlah = item

            # mengambil data layanan berdasarkan id
            layanan = self.layanan_model.cari_id(id_layanan)

            if layanan is None:
                raise ValidasiError(f"Layanan dengan ID {id_layanan} tidak ditemukan.")

            # menambahkan layanan dan jumlahnya ke transaksi
            transaksi.tambah_detail(layanan, jumlah)

        # menghitung perkiraan tanggal selesai laundry
        transaksi.hitung_tanggal_selesai()

        # mengambil nomor urut nota berikutnya
        urutan = self.model.nomor_urut_berikutnya(transaksi.tanggal_masuk)

        # membuat id nota berdasarkan nomor urut
        transaksi.buat_nota_id(urutan)

        # menyimpan transaksi ke database
        return self.model.tambah(transaksi)

    # mengubah status pengerjaan transaksi
    def ubah_status(self, id_transaksi, status_baru):
        transaksi = self.cari_id(id_transaksi)
        transaksi.ubah_status(status_baru)
        self.model.ubah(transaksi)
        return transaksi

    # mengubah status pembayaran menjadi lunas
    def tandai_lunas(self, id_transaksi):
        transaksi = self.cari_id(id_transaksi)
        transaksi.tandai_lunas()
        self.model.ubah(transaksi)
        return transaksi

    # menghapus transaksi yang sudah dipastikan tersedia
    def hapus(self, id_transaksi):
        self.cari_id(id_transaksi)
        return self.model.hapus(id_transaksi)

    # mengambil data transaksi untuk dibuatkan nota
    def cetak_struk(self, id_transaksi):
        transaksi = self.cari_id(id_transaksi)
        return self.struk_service.cetak(transaksi)

    # menyiapkan pesan WhatsApp berdasarkan data pelanggan
    def kirim_wa(self, id_transaksi):
        transaksi = self.cari_id(id_transaksi)
        return self.whatsapp_service.kirim(transaksi)