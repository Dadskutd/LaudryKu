"""controller - validasi data layanan dan harga."""

# mengambil model layanan untuk mengakses data di database
from model.layanan_model import LayananModel


# jenis layanan yang tersedia di aplikasi laundryku
JENIS = ["Kiloan", "Satuan", "Express"]


# controller untuk mengatur data layanan laundry
class LayananController:

    def __init__(self):
        # membuat objek model layanan agar bisa mengakses data layanan
        self.model = LayananModel()

    # mengambil semua data layanan dari database
    def daftar(self):
        return self.model.semua()

    # mengecek data layanan sebelum disimpan
    def _cek(self, nama, jenis, harga, hari):

        # nama layanan tidak boleh kosong
        if not nama.strip():
            raise ValueError("Nama layanan wajib diisi.")

        # jenis layanan harus sesuai dengan pilihan yang tersedia
        if jenis not in JENIS:
            raise ValueError("Pilih jenis layanan.")

        # harga harus berupa angka dan tidak boleh 0 atau kurang
        if not harga.isdigit() or int(harga) <= 0:
            raise ValueError("Harga harus berupa angka lebih dari 0.")

        # estimasi pengerjaan harus berupa angka minimal 1 hari
        if not hari.isdigit() or int(hari) < 1:
            raise ValueError("Estimasi hari harus angka minimal 1.")

        # mengembalikan data yang sudah dibersihkan dan diubah ke tipe angka
        return nama.strip(), jenis, int(harga), int(hari)

    # menambahkan layanan baru ke database
    def tambah(self, nama, jenis, harga, hari):

        # mengecek data dulu sebelum dikirim ke model
        self.model.tambah(*self._cek(nama, jenis, harga, hari))

    # mengubah data layanan yang sudah ada
    def ubah(self, id_layanan, nama, jenis, harga, hari):

        # memastikan layanan sudah dipilih dari tabel
        if id_layanan is None:
            raise ValueError("Pilih layanan dari tabel dulu.")

        # mengecek data baru lalu mengirimnya ke model untuk diperbarui
        self.model.ubah(id_layanan, *self._cek(nama, jenis, harga, hari))

    # menghapus data layanan dari database
    def hapus(self, id_layanan):

        # memastikan layanan yang akan dihapus sudah dipilih
        if id_layanan is None:
            raise ValueError("Pilih layanan dari tabel dulu.")

        # menghapus layanan melalui model
        self.model.hapus(id_layanan)