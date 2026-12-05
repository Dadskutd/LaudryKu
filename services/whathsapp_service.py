"""service untuk membuka pesan WhatsApp melalui browser."""

# digunakan untuk membersihkan dan memeriksa format nomor hp
import re

# digunakan untuk membuka WhatsApp melalui browser
import webbrowser

# digunakan untuk mengubah teks pesan agar aman dimasukkan ke URL
from urllib.parse import quote

# mengambil pengaturan toko dan kode negara
from config.settings import Settings

# mengambil fungsi untuk memformat angka dan tanggal
from utils.formatter import Formatter


class WhatsAppService:

    # mengatur apakah WhatsApp akan langsung dibuka di browser
    def __init__(self, buka_browser=True):
        self.buka_browser = buka_browser

    # mengubah nomor hp menjadi format internasional
    @staticmethod
    def format_nomor(no_hp):

        # menghapus spasi dan tanda hubung dari nomor hp
        nomor = re.sub(r"[\s-]", "", str(no_hp or ""))

        # menghapus tanda plus jika ada di awal nomor
        if nomor.startswith("+"):
            nomor = nomor[1:]

        # mengubah angka 0 di awal menjadi kode negara
        if nomor.startswith("0"):
            nomor = Settings.KODE_NEGARA + nomor[1:]

        # menambahkan kode negara jika belum tersedia
        elif not nomor.startswith(Settings.KODE_NEGARA):
            nomor = Settings.KODE_NEGARA + nomor

        # memastikan nomor hanya berisi angka dan panjangnya sesuai
        if not nomor.isdigit() or not 10 <= len(nomor) <= 15:
            raise ValueError("Nomor WhatsApp pelanggan tidak valid.")

        return nomor

    # menyusun isi pesan berdasarkan informasi transaksi pelanggan
    def buat_pesan(self, transaksi):
        pelanggan = transaksi.pelanggan

        # memasukkan informasi transaksi ke dalam pesan WhatsApp
        return (
            f"Halo {pelanggan.nama}, kami dari {Settings.NAMA_TOKO}.\n\n"
            f"Berikut informasi laundry Anda:\n"
            f"No. Nota: {transaksi.nota_id}\n"
            f"Tanggal masuk: {Formatter.tanggal(transaksi.tanggal_masuk)}\n"
            f"Estimasi selesai: {Formatter.tanggal(transaksi.tanggal_selesai)}\n"
            f"Total biaya: {Formatter.rupiah(transaksi.total_biaya)}\n"
            f"Status laundry: {transaksi.status_laundry}\n"
            f"Status pembayaran: {transaksi.status_pembayaran}\n\n"
            "Terima kasih telah menggunakan layanan kami."
        )

    # membuat link WhatsApp dengan nomor hp dan pesan yang sudah disiapkan
    def buat_url(self, transaksi):
        nomor = self.format_nomor(transaksi.pelanggan.no_hp)

        # mengubah isi pesan agar bisa digunakan di dalam URL
        pesan = quote(self.buat_pesan(transaksi))

        return f"https://wa.me/{nomor}?text={pesan}"

    # membuka WhatsApp melalui browser menggunakan link yang sudah dibuat
    def kirim(self, transaksi):

        # membuat link WhatsApp berdasarkan data transaksi
        url = self.buat_url(transaksi)

        # membuka browser jika pengaturannya aktif
        if self.buka_browser:
            webbrowser.open(url)

        return url