"""utils untuk format angka dan tanggal."""

# mengambil fungsi untuk mengolah tanggal dan waktu
from datetime import date, datetime, timedelta


class Formatter:

# daftar nama bulan dalam bahasa indonesia
    BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
             "Agustus", "September", "Oktober", "November", "Desember"]

# mengubah angka menjadi format rupiah
    @staticmethod
    def rupiah(angka):

# menambahkan pemisah ribuan berupa titik
        return "Rp " + f"{int(round(float(angka))):,}".replace(",", ".")

# mengambil tanggal hari ini
    @staticmethod
    def hari_ini():
        return date.today().isoformat()

# menghitung tanggal baru berdasarkan jumlah hari
    @staticmethod
    def tambah_hari(tanggal_iso, jumlah_hari):

# mengubah teks tanggal menjadi format tanggal
        tanggal = datetime.strptime(tanggal_iso, "%Y-%m-%d").date()

# menambahkan jumlah hari lalu mengembalikan format tanggal
        return (tanggal + timedelta(days=int(jumlah_hari))).isoformat()

# mengubah format tanggal menjadi lebih mudah dibaca
    @staticmethod
    def tanggal(tanggal_iso):

# mengambil data tanggal, bulan, dan tahun
        tanggal = datetime.strptime(tanggal_iso, "%Y-%m-%d").date()

# menampilkan tanggal dengan nama bulan dalam bahasa indonesia
        return f"{tanggal.day} {Formatter.BULAN[tanggal.month - 1]} {tanggal.year}"