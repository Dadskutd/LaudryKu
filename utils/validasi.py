"""utils untuk mengecek data sebelum diproses aplikasi."""

# digunakan untuk memeriksa dan mencocokkan pola teks
import re

# error khusus yang muncul ketika input tidak sesuai aturan
class ValidasiError(Exception):
    pass


class Validasi:

# memastikan kolom wajib sudah diisi
    @staticmethod
    def wajib_isi(nilai, nama_kolom):
        teks = str(nilai or "").strip()

        if not teks:
            raise ValidasiError(f"{nama_kolom} wajib diisi.")

        return teks

# memeriksa format nomor hp pelanggan
    @staticmethod
    def nomor_hp(nilai):

# menghapus spasi dan tanda hubung dari nomor hp
        bersih = re.sub(r"[\s-]", "", str(nilai or ""))

# menerima format nomor lokal, 62, atau +62
        if not re.fullmatch(r"(?:\+62|62|0)8\d{8,11}", bersih):
            raise ValidasiError("Nomor HP tidak valid. Contoh: 081234567890")

        return bersih

# memastikan nilai yang dimasukkan berupa angka lebih dari 0
    @staticmethod
    def bilangan_positif(nilai, nama_kolom):
        try:

# mengubah input menjadi angka dan menerima koma sebagai desimal
            angka = float(str(nilai).strip().replace(",", "."))

        except (TypeError, ValueError):
            raise ValidasiError(f"{nama_kolom} harus berupa angka.")

# menolak angka nol atau angka negatif
        if angka <= 0:
            raise ValidasiError(f"{nama_kolom} harus lebih dari 0.")

        return angka

# memastikan pilihan sesuai dengan daftar yang sudah ditentukan
    @staticmethod
    def pilihan(nilai, daftar, nama_kolom):
        if nilai not in daftar:
            raise ValidasiError(f"{nama_kolom} harus salah satu dari: {', '.join(daftar)}.")

        return nilai