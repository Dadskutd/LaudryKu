"""controller - validasi data pelanggan sebelum dikirim ke model."""

# mengambil model pelanggan untuk mengakses data di database
from model.pelanggan_model import PelangganModel


# controller untuk mengatur data pelanggan laundry
class PelangganController:

    def __init__(self):
        # membuat objek model pelanggan agar bisa mengakses data pelanggan
        self.model = PelangganModel()

    # mengambil data pelanggan, bisa juga berdasarkan kata pencarian
    def daftar(self, cari=""):

        # menghapus spasi berlebih dari kata pencarian sebelum dikirim ke model
        return self.model.semua(cari.strip())

    # mengecek data pelanggan sebelum disimpan atau diubah
    def _cek(self, nama, no_hp):

        # nama pelanggan tidak boleh kosong
        if not nama.strip():
            raise ValueError("Nama pelanggan wajib diisi.")

        # nomor hp harus berupa angka dan panjangnya 8 sampai 15 digit
        if not (no_hp.isdigit() and 8 <= len(no_hp) <= 15):
            raise ValueError("No. HP harus angka 8-15 digit (agar bisa dihubungi saat cucian selesai).")

    # menambahkan data pelanggan baru
    def tambah(self, nama, no_hp, alamat):

        # mengecek nama dan nomor hp sebelum data disimpan
        self._cek(nama, no_hp.strip())

        # mengirim data pelanggan yang sudah dibersihkan ke model
        self.model.tambah(nama.strip(), no_hp.strip(), alamat.strip())

    # mengubah data pelanggan yang sudah ada
    def ubah(self, id_pelanggan, nama, no_hp, alamat):

        # memastikan pelanggan sudah dipilih dari tabel
        if id_pelanggan is None:
            raise ValueError("Pilih pelanggan dari tabel dulu.")

        # mengecek kembali nama dan nomor hp yang baru
        self._cek(nama, no_hp.strip())

        # mengirim perubahan data pelanggan ke model
        self.model.ubah(id_pelanggan, nama.strip(), no_hp.strip(), alamat.strip())

    # menghapus data pelanggan dari database
    def hapus(self, id_pelanggan):

        # memastikan pelanggan yang akan dihapus sudah dipilih
        if id_pelanggan is None:
            raise ValueError("Pilih pelanggan dari tabel dulu.")

        # menghapus data pelanggan melalui model
        self.model.hapus(id_pelanggan)